#!/usr/bin/env python3
"""How much memory does auto-combine lose?   leak.py <name> <pivxd>

On a private test network: 500 addresses with one small coin each, and auto-combine checking at every block.
There is nothing to combine, so the memory in use should stay the same."""
import json
import sys
import time

from node import Node

ADDRESSES, BLOCKS = 500, 1000
name, program = sys.argv[1:]
node = Node(name, program, "-regtest")
node.ask("generate", 110)
coins = {node.ask("getnewaddress"): 1 for _ in range(ADDRESSES)}
assert node.ask("sendmany", "", json.dumps(coins)), "couldn't send the small coins"
node.ask("generate", 1)
assert node.ask("setautocombinethreshold", "true", 2, 1)["enabled"]


def mine(count):
    for _ in range(count // 50):
        assert node.ask("generate", 50), "mining stopped"
    time.sleep(5)
    return node.memory()["in use"]


before = mine(100)
after = mine(BLOCKS)
print(f"{name}: {before:.1f} MB in use, and {after:.1f} MB after {BLOCKS} more blocks: {after - before:+.1f} MB")
print(json.dumps({"name": name, "grew": after - before}), file=open(f"/tmp/leak-{name}.json", "w"))
node.stop()
