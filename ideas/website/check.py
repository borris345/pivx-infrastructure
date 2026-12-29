#!/usr/bin/env python3
"""Checks the website: every link works, and nothing on it can track or trick a visitor.   check.py

Only what's on these lists is allowed. That's safer than a list of what isn't."""
import concurrent.futures
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

TAGS = set("html head meta title link body p b a header nav main section article div h1 h2 ul ol li br table tr th td code footer svg path g circle".split())
ATTRIBUTES = set("lang charset name content rel href class id aria-label aria-current aria-hidden viewbox d cx cy r".split())
PLACES = re.compile(r"https://(((docs|forum|discord|explorer)\.)?pivx\.org(/[\w/.-]*)?|app\.mypivxwallet\.org/?"
                    r"|t\.me/PIVX_official|github\.com/PIVX-Project(/[\w/.-]*)?)")


class Page(HTMLParser):
    def __init__(self, file, problems):
        super().__init__()
        self.name, self.problems, self.links, self.ids = file.name, problems, [], set()
        self.feed(file.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        # If a tag has two links, a browser uses the first one and Python the last, so that's refused too.
        if tag not in TAGS or not a.keys() <= ATTRIBUTES or len(a) != len(attributes):
            self.problems.append(f"{self.name}: <{tag}> isn't allowed here, or not like this")
        if tag == "link" and a != {"rel": "stylesheet", "href": "style.css"}:
            self.problems.append(f"{self.name}: only style.css may be loaded")
        self.ids.add(a.get("id"))
        if "href" in a:
            self.links.append(a["href"] or "")


def look(folder):
    """Returns the problems in the files themselves, and every link to another website."""
    problems, outside = [], set()
    for f in folder.rglob("*"):
        if f.parent != folder or f.suffix not in (".html", ".css", ".py", ".md"):
            problems.append(f"{f.name} doesn't belong in this folder")
    pages = {f.name: Page(f, problems) for f in folder.glob("*.html")}
    for name, page in pages.items():
        for link in page.links:
            if link.startswith("https://"):
                outside.add(link)
                if not PLACES.fullmatch(link) or ".." in link:
                    problems.append(f"{name}: {link} isn't on the list of PIVX's own places")
                continue
            file, _, part = link.partition("#")
            if link != "style.css" and ((file or name) not in pages or part and part not in pages[file or name].ids):
                problems.append(f"{name}: {link} doesn't exist")
    if re.search(r"@import|url|image-set|//|\\", (folder / "style.css").read_text(encoding="utf-8")):
        problems.append("style.css loads something, or hides something")
    return problems, outside


def works(link):
    request = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0 (link check)"})
    for _ in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30):
                return True
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):  # it's there, but it doesn't like robots
                return True
        except OSError:
            pass
    return False


if __name__ == "__main__":
    problems, outside = look(Path(__file__).resolve().parent)
    with concurrent.futures.ThreadPoolExecutor(10) as pool:
        problems += [f"{link} doesn't work" for link, ok in zip(outside, pool.map(works, outside)) if not ok]
    print(f"{len(outside)} links to other websites checked, {len(problems)} problems", *problems, sep="\n")
    sys.exit(1 if problems else 0)
