#!/usr/bin/env python3
"""Times a first sync of the main network, from other nodes on the internet.   whole.py PIVXD MINUTES

It stops when it has caught up, or after this many minutes. See .github/workflows/whole-sync.yml."""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

program, minutes = sys.argv[1], int(sys.argv[2])
folder, step = "/tmp/whole", 250_000
os.makedirs(folder)
with urllib.request.urlopen(urllib.request.Request("https://explorer.pivx.org/api/v2", headers={"User-Agent": "pivx-sync-timing"}), timeout=30) as r:
    newest = json.loads(r.read())["blockbook"]["bestHeight"]
node = subprocess.Popen([program, "-testnet=0", f"-datadir={folder}", "-paramsdir=/opt/pivx/share/pivx", "-listen=0",
                         "-disablewallet", "-dbcache=4000"], stdout=subprocess.DEVNULL)
start, blocks, rows = time.time(), 0, []


def processor_minutes():
    with open(f"/proc/{node.pid}/stat") as f:
        user, system = f.read().rpartition(")")[2].split()[11:13]
    return (int(user) + int(system)) / os.sysconf("SC_CLK_TCK") / 60


while blocks < newest and time.time() - start < minutes * 60 and shutil.disk_usage("/tmp").free > 5e9 and node.poll() is None:
    time.sleep(20)
    answer = subprocess.run(["/tmp/pivx-cli", "-testnet=0", f"-datadir={folder}", "-rpcclienttimeout=600", "getblockcount"], capture_output=True, text=True)
    if answer.returncode:
        continue
    before, blocks = blocks, int(answer.stdout)
    if blocks // step > before // step or blocks >= newest:
        rows.append((blocks, (time.time() - start) / 60, processor_minutes()))
        print(f"{rows[-1][1]:.0f} minutes: block {blocks:,}", flush=True)
if not rows or rows[-1][0] != blocks:
    rows.append((blocks, (time.time() - start) / 60, processor_minutes()))
size = sum(os.path.getsize(os.path.join(d, f)) for d, _, files in os.walk(folder) for f in files) / 1e9
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
    f.write("| Block | Minutes since the start | Minutes of processor time |\n|---|---|---|\n")
    f.writelines(f"| {b:,} | {m:.0f} | {p:.0f} |\n" for b, m, p in rows)
    f.write(f"\n{'It caught up' if blocks >= newest else f'It stopped at block {blocks:,} of {newest:,}'}, and used {size:.1f} GB of disk space.\n")
print(open(os.environ["GITHUB_STEP_SUMMARY"]).read())
subprocess.run(["/tmp/pivx-cli", "-testnet=0", f"-datadir={folder}", "stop"], check=False)
node.wait(timeout=900)
