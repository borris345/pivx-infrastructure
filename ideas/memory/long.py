#!/usr/bin/env python3
"""Runs one node from the first block, and goes on after it has caught up. Writes down its memory every minute.

    long.py PIVXD MINUTES [NAME=VALUE for the program ...]        see .github/workflows/memory-long.yml"""
import csv
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

program, minutes = sys.argv[1], float(sys.argv[2])
settings = dict(a.split("=", 1) for a in sys.argv[3:])
folder = "/tmp/long"
os.makedirs(folder, exist_ok=True)


def start():
    return subprocess.Popen([program, "-testnet=0", f"-datadir={folder}", "-paramsdir=/opt/pivx/share/pivx", "-listen=0", "-disablewallet"],
                            env={**os.environ, **settings}, stdout=subprocess.DEVNULL)


def ask(*question):
    r = subprocess.run(["/tmp/pivx-cli", "-testnet=0", f"-datadir={folder}", "-rpcclienttimeout=300", *question], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def memory(node):
    """In MB: what counts as the node's memory, and with Linux's own memory manager also what it really uses."""
    with open(f"/proc/{node.pid}/status") as f:
        status = dict(re.findall(r"(RssAnon|VmSwap):\s+(\d+)", f.read()))
    total = (int(status["RssAnon"]) + int(status["VmSwap"])) / 1e3
    info = (ask("getmemoryinfo", "mallocinfo") or "").rpartition("</heap>")[2]
    size = {k: int(v) for k, v in re.findall(r'<(?:total|system) type="(fast|rest|mmap|current)".*? size="(\d+)"', info)}
    used = (size["current"] + size["mmap"] - size["fast"] - size["rest"]) / 1e6 if len(size) == 4 and "LD_PRELOAD" not in settings else None
    return total, used


def newest():
    request = urllib.request.Request("https://explorer.pivx.org/api/v2", headers={"User-Agent": "pivx-memory-test"})
    with urllib.request.urlopen(request, timeout=30) as r:
        return json.loads(r.read())["blockbook"]["bestHeight"]


target, node, begun, caught_up, rows = newest(), start(), time.time(), None, []
with open("/tmp/long.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["minutes", "blocks", "memory", "really used"])
    while (now := (time.time() - begun) / 60) < minutes and node.poll() is None:
        blocks = ask("getblockcount")
        if blocks:
            total, used = memory(node)
            rows.append((now, int(blocks), total, used))
            out.writerow([round(now, 1), blocks, round(total), "" if used is None else round(used)])
            f.flush()
            if caught_up is None and int(blocks) >= target:
                caught_up = now
        time.sleep(60)


def line(what, row):
    used = "" if row[3] is None else f"{row[3] / 1000:.2f} GB"
    return f"| {what} | {row[1]:,} | {row[2] / 1000:.2f} GB | {used} |"


print("| | Block | Memory | Really in use |\n|---|---|---|---|")
if rows:
    print(line("The most it ever had", max(rows, key=lambda r: r[2])))
    if caught_up:
        after = [r for r in rows if r[0] >= caught_up]
        print(line(f"When it caught up, after {caught_up:.0f} minutes", after[0]))
        for hours in range(1, 6):
            row = min(after, key=lambda r: abs(r[0] - caught_up - hours * 60))
            if abs(row[0] - caught_up - hours * 60) < 2:
                print(line(f"{hours} hour{'s' if hours > 1 else ''} later", row))
    print(line(f"At the end, after {rows[-1][0]:.0f} minutes", rows[-1]))
if node.poll() is not None:
    sys.exit(f"The node stopped by itself, with code {node.returncode}")
ask("stop")
node.wait(timeout=900)
node = start()
for _ in range(120):
    time.sleep(10)
    if ask("getblockcount"):
        break
time.sleep(300)
print(line("Five minutes after a restart", (0, int(ask("getblockcount") or 0), *memory(node))))
ask("stop")
node.wait(timeout=900)
