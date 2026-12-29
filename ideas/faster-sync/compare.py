#!/usr/bin/env python3
"""Compares every record in the coin databases of two nodes that are switched off.   compare.py CHAINSTATE CHAINSTATE"""
import collections
import itertools
import shutil
import sys
import tempfile

import plyvel

NAMES = {b"C": "coins", b"Z": "trees of private payments", b"S": "spent private payments"}
count = collections.Counter()
with tempfile.TemporaryDirectory(dir="/tmp") as copies:
    # Only opening a database already changes its files a little, and PIVX can't read them after that. So use copies.
    databases = [plyvel.DB(shutil.copytree(folder, f"{copies}/{i}")) for i, folder in enumerate(sys.argv[1:])]
    for a, b in itertools.zip_longest(*databases):
        if a != b:
            sys.exit(f"The databases are different: {a} and {b}")
        count[NAMES.get(a[0][:1], "other records")] += 1
print("Every record in both databases is the same. " + ", ".join(f"{name}: {n:,}" for name, n in sorted(count.items())))
