"""Tests watch.sh against a pretend GitHub:  python3 .github/tests/test_watch.py"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = re.search(r"^VERSION=(.+)$", (ROOT / "server-scripts/2-install-node.sh").read_text(), re.M).group(1)
SEEDER = "- DNS seeder seed.example.org: it gives out no addresses\n"
EXPLORER = "- explorer https://explorer.example.org: not answering (timed out)\n"

# Stands in for the gh command, and keeps the issues in a file.
GH = """
import json, os, sys
a = sys.argv[1:]
s = json.load(open(os.environ["STATE"]))
cmd = " ".join(a[:2])
def opt(name):
    return a[a.index(name) + 1]
if cmd == "issue list":
    print(json.dumps([{"number": i["number"], "title": i["title"]} for i in s["issues"] if i["open"]]))
elif cmd == "issue create":
    s["issues"].append({"number": len(s["issues"]) + 1, "title": opt("--title"), "body": opt("--body"), "open": True})
elif cmd == "issue view":
    print(s["issues"][int(a[2]) - 1]["body"])
elif cmd == "issue edit":
    s["issues"][int(a[2]) - 1]["body"] = opt("--body")
elif cmd == "issue close":
    s["issues"][int(a[2]) - 1]["open"] = False
elif cmd == "issue comment":
    s["comments"].append(opt("--body"))
elif cmd == "run list":
    print(json.dumps(s["runs"].get(opt("--workflow"), [])))
elif a[0] == "api":
    if not s["newest"]:
        sys.exit(1)
    print(s["newest"])
elif cmd != "label create":
    sys.exit("unexpected: " + " ".join(a))
json.dump(s, open(os.environ["STATE"], "w"))
"""
# Stands in for check-servers.py and check-budget.py. The last value it is given is the file to write.
CHECK = """#!/bin/bash
case "$1" in *check-budget.py)
  [ "$BUDGET" != crash ] || exit 1
  printf %s "$BUDGET" > "${@: -1}"; exit 0 ;;
esac
[ "$PROBLEMS" != crash ] || exit 1
printf %s "$PROBLEMS" > "${@: -1}"
[ -z "$PROBLEMS" ]
"""


class WatchTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        programs = Path(folder.name, "bin")
        programs.mkdir()
        for name, text in (("gh", f"#!{sys.executable}\n{GH}"), ("python3", CHECK), ("sleep", "#!/bin/sh\n")):
            (programs / name).write_text(text)
            (programs / name).chmod(0o755)
        self.state = Path(folder.name, "state.json")
        self.state.write_text(json.dumps({"issues": [], "comments": [], "runs": {}, "newest": VERSION}))
        self.env = {**os.environ, "PATH": f"{programs}:{os.environ['PATH']}", "STATE": str(self.state),
                    "GITHUB_REPOSITORY_OWNER": "someone", "GITHUB_REPOSITORY": "someone/project", "BUDGET": ""}

    def github(self, **changes):
        state = json.loads(self.state.read_text())
        if changes:
            state.update(changes)
            self.state.write_text(json.dumps(state))
        return state

    def watch(self, problems="", works=True):
        done = subprocess.run(["bash", str(ROOT / ".github/watch.sh")], env={**self.env, "PROBLEMS": problems},
                              capture_output=True, text=True)
        self.assertEqual(done.returncode == 0, works, done.stdout + done.stderr)
        state = self.github()
        return [i for i in state["issues"] if i["open"]], state["comments"]

    def test_nothing_wrong_means_no_issue(self):
        self.assertEqual(self.watch(), ([], []))

    def test_one_issue_that_closes_itself(self):
        for _ in range(3):
            issues, comments = self.watch(SEEDER)
            self.assertEqual((len(issues), comments), (1, []))
        self.assertIn(SEEDER.strip(), issues[0]["body"])
        self.assertNotIn("@", issues[0]["body"])  # nobody is in charge, so the warning tags nobody
        self.assertEqual(self.watch(), ([], []))
        self.assertEqual(len(self.watch(SEEDER)[0]), 1)

    def test_only_a_new_or_fixed_problem_sends_a_message(self):
        self.watch(EXPLORER)
        issues, comments = self.watch(EXPLORER.replace("timed out", "refused"))
        self.assertEqual((len(issues), comments), (1, []))
        self.assertIn("refused", issues[0]["body"])
        issues, comments = self.watch(EXPLORER + SEEDER)
        self.assertEqual((len(issues), len(comments)), (1, 1))
        self.assertIn(SEEDER.strip(), comments[0])

    def test_a_broken_checker_is_not_taken_for_good_news(self):
        self.watch(SEEDER)
        self.assertEqual(len(self.watch("crash", works=False)[0]), 1)

    def test_a_test_counts_once_it_has_failed_twice(self):
        def run(result, attempt):
            return {"workflowName": "Test the scripts", "conclusion": result, "attempt": attempt, "url": "https://example.org/1"}
        self.github(runs={"test.yml": [run("failure", 1)]})
        self.assertEqual(self.watch()[0], [])
        self.github(runs={"test.yml": [run("cancelled", 1), run("failure", 2), run("success", 1)]})
        self.assertIn("Test the scripts: failed twice", self.watch()[0][0]["body"])
        self.github(runs={"test.yml": [run("success", 1), run("failure", 2)]})
        self.assertEqual(self.watch()[0], [])

    def test_a_late_budget_is_reported_until_it_is_done(self):
        self.env["BUDGET"] = "- The budget for block 5,745,600: nobody has submitted it yet\n"
        issues, _ = self.watch()
        self.assertEqual(issues[0]["title"], "The monthly budget needs somebody")
        self.assertIn("someone/project/blob/main/BUDGET-FINALIZATION.md", issues[0]["body"])
        self.env["BUDGET"] = "crash"  # not knowing is not the same as done
        self.assertEqual(len(self.watch()[0]), 1)
        self.env["BUDGET"] = ""
        self.assertEqual(self.watch()[0], [])

    def test_a_new_or_missing_pivx_release_is_reported(self):
        for newest, text in (("99.0", "version 99.0 is out"), ("", "can't be found")):
            self.github(newest=newest)
            self.assertIn(text, self.watch()[0][0]["body"])


if __name__ == "__main__":
    unittest.main()
