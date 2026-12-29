#!/usr/bin/env python3
"""What grows on a node that has caught up with the main network and just keeps running?

    grow.py PIVXD HOURS wallet|no-wallet        see .github/workflows/memory-grow.yml

It syncs first, then restarts the node with a tool that remembers who asked for every piece of memory.
Every ten minutes it writes down the node's own memory, and the parts of its database files that Linux
counts as its memory too. At the end it compares the first list of the tool with the last one."""
import glob
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

program, hours, wallet = sys.argv[1], float(sys.argv[2]), sys.argv[3] == "wallet"
folder, begun = "/tmp/grow", time.time()
os.makedirs(folder)
os.makedirs("/tmp/lists")


def start(options=(), **settings):
    return subprocess.Popen([program, "-testnet=0", f"-datadir={folder}", "-paramsdir=/opt/pivx/share/pivx", "-listen=0", *options],
                            env={**os.environ, **settings}, stdout=subprocess.DEVNULL)


def ask(*question):
    r = subprocess.run(["/tmp/pivx-cli", "-testnet=0", f"-datadir={folder}", "-rpcclienttimeout=900", *question], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def newest():
    request = urllib.request.Request("https://explorer.pivx.org/api/v2", headers={"User-Agent": "pivx-memory-test"})
    with urllib.request.urlopen(request, timeout=30) as r:
        return json.loads(r.read())["blockbook"]["bestHeight"]


target = newest()
node = start(["-disablewallet", "-dbcache=4000"])  # only for a quick sync
while int(ask("getblockcount") or 0) < target:
    if node.poll() is not None:
        sys.exit("The node stopped by itself during the sync")
    time.sleep(30)
ask("stop")
node.wait(timeout=900)
print(f"The sync took {(time.time() - begun) / 60:.0f} minutes. From here on it runs with normal settings, {'with' if wallet else 'without'} a wallet.\n")

node = start([] if wallet else ["-disablewallet"], LD_PRELOAD="/usr/lib/x86_64-linux-gnu/libtcmalloc.so.4", HEAPPROFILE="/tmp/lists/m",
             HEAP_PROFILE_ALLOCATION_INTERVAL="0", HEAP_PROFILE_INUSE_INTERVAL="0", HEAP_PROFILE_TIME_INTERVAL="1200")
while not ask("getblockcount"):
    if node.poll() is not None:
        sys.exit("The node didn't start again")
    time.sleep(10)
print("| Running for | Block | Connections | Its own memory | Parts of its files | Together |\n|---|---|---|---|---|---|", flush=True)
running = time.time()
while time.time() - running < hours * 3600 and time.time() - begun < 5.55 * 3600 and node.poll() is None:
    with open(f"/proc/{node.pid}/status") as f:
        kb = {k: int(v) for k, v in re.findall(r"(RssAnon|RssFile|VmSwap):\s+(\d+)", f.read())}
    own, files = (kb["RssAnon"] + kb["VmSwap"]) / 1e6, kb["RssFile"] / 1e6
    print(f"| {(time.time() - running) / 60:.0f} min | {int(ask('getblockcount') or 0):,} | {ask('getconnectioncount')} | {own:.2f} GB | {files:.2f} GB | {own + files:.2f} GB |", flush=True)
    time.sleep(600)
lists = sorted(glob.glob("/tmp/lists/*.heap"))
for title, extra in (("What grew between the first list and the last one", [f"--base={lists[1]}"]), ("Everything it has at the end", [])):
    r = subprocess.run(["google-pprof", "--text", "--cum", *extra, program, lists[-1]], capture_output=True, text=True)
    print(f"\n**{title}**\n```\n" + "\n".join(r.stdout.splitlines()[:45]) + "\n```", flush=True)
ask("stop")
node.wait(timeout=900)
