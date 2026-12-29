#!/usr/bin/env python3
"""Has somebody submitted the monthly budget?   check-budget.py FILE

Writes a line to FILE if it should have been done by now and wasn't, or nothing if all is well.
.github/watch.sh runs this every hour. How to submit it: BUDGET-FINALIZATION.md"""
import json
import sys
import urllib.request

PAYOUT_EVERY = 43200  # blocks
OPENS = 2880  # blocks before the payout
GRACE = 240  # blocks, about four hours, before anybody gets a message
EXPLORER = "https://explorer.pivx.org/api/v2"


def problem(height, budgets, masternodes):
    payout = (height // PAYOUT_EVERY + 1) * PAYOUT_EVERY
    if height < payout - OPENS + GRACE:
        return ""
    votes = [b["VoteCount"] for b in budgets.values() if b["BlockStart"] == payout]
    if not votes:
        return f"- The budget for block {payout:,}: nobody has submitted it yet\n"
    if max(votes) <= masternodes / 20:
        return f"- The budget for block {payout:,}: it has {max(votes)} votes and needs more than {masternodes // 20}\n"
    return ""


def read(page):
    request = urllib.request.Request(EXPLORER + page, headers={"User-Agent": "pivx-check-budget"})
    with urllib.request.urlopen(request, timeout=30) as r:
        return json.loads(r.read())


if __name__ == "__main__":
    line = problem(read("")["blockbook"]["bestHeight"], read("/finalizedbudgets"), read("/mncount")["total"])
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write(line)
    print(line or "Nothing to do for the budget right now.")
