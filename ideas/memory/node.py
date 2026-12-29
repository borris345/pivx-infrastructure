"""Starts a PIVX node for the measurements, asks it things, and reads how much memory it uses."""
import json
import os
import re
import shutil
import subprocess
import time


class Node:
    def __init__(self, name, program, *options, **environment):
        self.folder, self.options = f"/tmp/node-{name}", options
        shutil.rmtree(self.folder, ignore_errors=True)
        os.makedirs(self.folder)
        self.process = subprocess.Popen(
            [program, *options, f"-datadir={self.folder}", "-paramsdir=/opt/pivx/share/pivx", "-listen=0"],
            env={**os.environ, **environment}, stdout=subprocess.DEVNULL)
        for _ in range(120):
            if self.ask("getblockcount") is not None:
                return
            time.sleep(1)
        raise SystemExit(f"{name} didn't start")

    def ask(self, *question, seconds=600):
        try:
            r = subprocess.run(["/tmp/pivx-cli", *[o for o in self.options if o in ("-regtest", "-testnet") or o.startswith("-rpcport")],
                                f"-datadir={self.folder}", *map(str, question)], capture_output=True, text=True, timeout=seconds)
        except subprocess.TimeoutExpired:
            return None
        if r.returncode:
            return None
        try:
            return json.loads(r.stdout)
        except ValueError:
            return r.stdout.strip()

    def memory(self):
        """In MB: what the node really uses, what Linux holds for it, and what counts as its memory on this computer."""
        info = (self.ask("getmemoryinfo", "mallocinfo") or "").rpartition("</heap>")[2]
        if not info:
            return None
        size = {k: int(v) for k, v in re.findall(r'<(?:total|system) type="(fast|rest|mmap|current)".*? size="(\d+)"', info)}
        held = size["current"] + size["mmap"]
        status = open(f"/proc/{self.process.pid}/status").read()
        return {"in use": (held - size["fast"] - size["rest"]) / 1e6, "held": held / 1e6,
                "RssAnon": int(re.search(r"RssAnon:\s+(\d+)", status)[1]) / 1e3}

    def stop(self):
        self.ask("stop")
        self.process.wait(timeout=600)
