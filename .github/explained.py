#!/usr/bin/env python3
"""Does a pull request explain itself, so that people who don't write code can follow it? Used by workflows/explained.yml."""
import os
import re
import sys

PARTS = ("What's wrong today", "What this changes", "Drawbacks", "How it was tested")


def missing(description):
    """The headings that aren't there, or have nothing under them."""
    text = re.sub(r"<!--.*?-->", "", (description or "").replace("\r", "").replace("\u2019", "'"), flags=re.S)
    found = {}
    for part in re.split(r"(?m)^#{1,4} +", text)[1:]:
        title, _, words = part.partition("\n")
        found[title.strip(" *:?#").lower()] = words.strip()
    return [p for p in PARTS if len(found.get(p.lower(), "")) < 15]


if __name__ == "__main__":
    gone = missing(os.environ.get("BODY"))
    if gone:
        print("Please press Edit next to the title, and explain this in plain words in the description. These parts are missing or empty:")
        print(*(f"  ## {p}" for p in gone), sep="\n")
        sys.exit(1)
    print("This pull request explains itself.")
