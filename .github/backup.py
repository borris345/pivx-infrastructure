#!/usr/bin/env python3
"""Saves what a copy on GitHub leaves out: each project's newest downloads, its issues and comments, its wiki,
and the code of every pull request.

    backup.py            save everything in FORKS.md
    backup.py --try A/B  only show what would be saved for project A/B

It's kept in hidden drafts under this repository's releases, so that nobody takes them for the official downloads.
Nothing is ever replaced or deleted. If a project disappears, what was saved before stays."""
import datetime
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = os.environ.get("GITHUB_REPOSITORY", "")
MONTH = f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m}"
trying = sys.argv[1:2] == ["--try"]
drafts = {}


def run(*command):
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8")


def ask(path, every_page=False):
    """GitHub gives up on a page that takes it more than about 10 seconds. Then this asks again, for shorter pages."""
    for size in (100, 50, 20):
        r = run("gh", "api", *(["--paginate", "--slurp"] if every_page else []), path.replace("per_page=100", f"per_page={size}"))
        if "(HTTP 5" not in r.stderr:
            break
        time.sleep(15)
    if r.returncode:
        raise LookupError(r.stderr.strip()[:200])
    found = json.loads(r.stdout)
    return [x for page in found for x in page] if every_page else found


def save(draft, title, file):
    """Adds a file to a hidden draft, unless it's already there."""
    if trying:
        return print(f"  would save {file.name}, {file.stat().st_size / 1e6:.1f} MB")
    if draft not in drafts:
        subprocess.run(["gh", "release", "create", draft, "-R", HERE, "--draft", "--title", title, "--notes", "A hidden safety copy. Not an official download."], check=True)
        drafts[draft] = set()
    if file.name not in drafts[draft]:
        subprocess.run(["gh", "release", "upload", draft, str(file), "-R", HERE], check=True)
        drafts[draft].add(file.name)


def downloads(project, folder):
    releases = [r for r in ask(f"repos/{project}/releases?per_page=100") if not r["draft"]]
    newest = releases[:1] + [r for r in releases if not r["prerelease"]][:1]
    for release in {r["id"]: r for r in newest if r["assets"]}.values():
        name = f"backup-{project.replace('/', '-')}-{release['tag_name']}"
        if trying:
            print(f"  would save {len(release['assets'])} downloads of {release['tag_name']}")
            continue
        for a in release["assets"]:
            if a["name"] in drafts.get(name, ()):
                continue
            file = folder / a["name"]
            subprocess.run(["gh", "release", "download", release["tag_name"], "-R", project, "-p", a["name"], "-D", str(folder)], check=True)
            assert file.stat().st_size == a["size"], f"{a['name']} is incomplete"
            save(name, f"Safety copy: {project} {release['tag_name']}", file)
            file.unlink()


def talk(project, folder):
    everything = {what: ask(f"repos/{project}/{what}per_page=100", True)
                  for what in ("issues?state=all&", "issues/comments?", "pulls/comments?")}
    if any(everything.values()):
        file = folder / f"{project.replace('/', '-')}-talk-{MONTH}.json.gz"
        with gzip.open(file, "wt", encoding="utf-8") as f:
            json.dump({k.split("?")[0]: v for k, v in everything.items()}, f)
        save(f"backup-talk-{MONTH}", f"Safety copy: issues, comments and wikis, {MONTH}", file)


def wiki(project, folder):
    where, file = folder / "wiki", folder / f"{project.replace('/', '-')}-wiki-{MONTH}.bundle"
    got = run("git", "clone", "-q", "--mirror", f"https://github.com/{project}.wiki.git", str(where))
    if got.returncode and re.search("not found|could not read Username", got.stderr, re.I):
        return  # it has no wiki
    if got.returncode or run("git", "-C", str(where), "bundle", "create", str(file), "--all").returncode:
        raise LookupError(got.stderr.strip()[:200] or "it couldn't be packed")
    save(f"backup-talk-{MONTH}", f"Safety copy: issues, comments and wikis, {MONTH}", file)


def code(project, folder):
    """All branches, tags and pull requests in one file. Only saved again when something has changed."""
    listed = run("git", "ls-remote", f"https://github.com/{project}.git")
    if listed.returncode:
        raise LookupError(listed.stderr.strip()[:200])
    lines = [line for line in listed.stdout.splitlines() if not line.endswith("/merge")]  # GitHub changes those all the time
    if not lines:
        return  # an empty project
    mark = hashlib.sha256("\n".join(lines).encode()).hexdigest()[:10]
    where, file = folder / "code", folder / f"{project.replace('/', '-')}-code-{mark}.bundle"
    if any(file.name in files for files in drafts.values()):
        return
    subprocess.run(["git", "clone", "-q", "--mirror", f"https://github.com/{project}.git", str(where)], check=True)
    subprocess.run(["git", "-C", str(where), "bundle", "create", "-q", str(file), "--exclude=refs/pull/*/merge", "--all"], check=True)
    save(f"backup-code-{MONTH}", f"Safety copy: code and every pull request, {MONTH}", file)


def main():
    listed = Path(__file__).resolve().parents[1] / "FORKS.md"
    projects = sys.argv[2:] or re.findall(r"^\| \[([\w.-]+/[\w.-]+)\]", listed.read_text(encoding="utf-8"), re.M)
    if not trying:
        drafts.update({r["tag_name"]: {a["name"] for a in r["assets"]} for r in ask(f"repos/{HERE}/releases?per_page=100", True) if r["draft"]})
    failed = []
    for project in projects:
        print(project, flush=True)
        for part in (downloads, talk, wiki, code):
            with tempfile.TemporaryDirectory() as folder:
                try:
                    part(project, Path(folder))
                except Exception as problem:  # one broken project must never stop the others
                    failed.append(f"{project}: {part.__name__}: {problem}")
    print(f"{len(projects)} projects, {len(failed)} problems", *failed, sep="\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
