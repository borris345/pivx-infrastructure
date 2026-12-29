#!/usr/bin/env python3
"""Counts a vote where masternodes, stakers and people paid from the budget all have a say. It's only advice.

  everyone.py snapshot PROPOSAL LIST                  saves the masternodes and their votes in the new file LIST
  everyone.py count PROPOSAL FIRST LAST LIST VOTES    gives the result

PROPOSAL and VOTES are the same as for count.py, and so is the text to sign: the same signed votes work for both.
FIRST and LAST have to be one whole budget cycle: FIRST is a multiple of 43200, and LAST is FIRST + 43199.
It asks your own node, through pivx-cli. To use another pivx-cli, or to give it options, put that after "--":
  everyone.py count PROPOSAL FIRST LAST LIST VOTES -- /opt/pivx/bin/pivx-cli -datadir=/data/pivx
On a test network a cycle has another length. Say so before the "--", for example with: --cycle 144

How many votes everybody has:
  - A masternode has 1, if its deposit was made before block FIRST and wasn't moved up to block LAST. Otherwise 0.
  - An address has 1 for every 20 blocks that its coins made, and 1 for every 10,000 PIV that the budget paid it, both
    from FIRST to LAST. Parts of a vote count too. If the proposal pays this same address, the payment gives no votes.
    It also gives none if the block doesn't clearly show who was paid, or if nobody can sign with that kind of address.
It would pass if yes minus no is more than 10% of all possible votes.

Masternode votes are messages between nodes, and aren't in the chain. A node only knows how they are now, not how they
were. So they have to be saved at the block that was announced, by at least two people, who compare their files.
Everything else is read from the chain. It never needs a private key or an unlocked wallet.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from decimal import Decimal

from count import INVISIBLE, SAFE_DEPTH, Stop, count_votes, pivx_cli, read_blocks, read_votes, result

# These are choices, not facts. Whoever wants another rule only has to change them here.
BLOCKS_PER_VOTE = 20
PIV_PER_VOTE = 10_000
PERCENT_TO_PASS = 10
PERCENT_TURNOUT = 20  # if fewer of the staked blocks voted, the result says so
CYCLE = 43_200  # blocks in one budget cycle of the real network, about a month

# These are facts about PIVX.
PAYMENT_BLOCKS = 100  # the budget only pays in the first 100 blocks of a cycle (MAX_PROPOSALS_PER_CYCLE)
COIN = 100_000_000  # the smallest units in one PIV
REWARD = 10 * COIN  # all new coins in a block without a budget payment (GetBlockValue)

# Votes are counted in whole numbers, so nothing is rounded: one vote is as many units as 10,000 PIV has.
VOTE = PIV_PER_VOTE * COIN
BLOCK = VOTE // BLOCKS_PER_VOTE
NO_BLOCKS = "this address made no blocks in this range"  # what count.py says


def units(piv):
    return int(piv * COIN)


def show(amount, one=VOTE):
    """Two decimals, and half goes up."""
    cents = (200 * abs(amount) + one) // (2 * one)
    return f"{'-' if amount < 0 and cents else ''}{cents // 100}.{cents % 100:02}"


# Saving the masternodes and their votes

def snapshot(ask, proposal):
    """Returns the text for the file. Everybody who saves it at the same block should get the same text."""
    if json.loads(ask("mnsync", "status"))["RequestedMasternodeAssets"] != 999:
        raise Stop("your node is still asking others for the masternodes and their votes. Please try again later")
    height = int(ask("getblockcount"))
    block_hash = ask("getblockhash", height)
    # Asking without a name also makes the node check again which votes are valid.
    names = [entry["Name"] for entry in json.loads(ask("getbudgetinfo")) if entry["Hash"] == proposal]
    if not names:
        raise Stop("your node doesn't know this proposal, or it isn't valid any more")
    [info] = json.loads(ask("getbudgetinfo", names[0]))
    if info["Hash"] != proposal:
        raise Stop("your node shows another proposal with the same name, so it can't show the votes for this one")
    votes = [{key: vote[key] for key in ("mnId", "Vote", "fValid")} for vote in json.loads(ask("getbudgetvotes", names[0]))]
    masternodes = []
    for entry in json.loads(ask("listmasternodes")):
        # The new kind of masternode, from PIVX 6.0 on, has other names for its deposit.
        tx, output = ("txhash", "outidx") if entry.get("type") == "legacy" else ("collateralHash", "collateralIndex")
        if not {tx, output, "status"} <= entry.keys():
            raise Stop("your node describes a masternode in a way that this script doesn't know")
        masternodes.append({"deposit": f"{entry[tx]}-{entry[output]}", "status": entry["status"]})
    valid = Counter(vote["Vote"] for vote in votes if vote["fValid"])
    if ask("getbestblockhash") != block_hash or (valid["YES"], valid["NO"]) != (info["Yeas"], info["Nays"]):
        raise Stop("a new block or a new vote came in while saving. Please try again")
    return json.dumps({"height": height, "hash": block_hash, "proposal": proposal, "pays": info["PaymentAddress"],
                       "masternodes": sorted(masternodes, key=lambda entry: entry["deposit"]),
                       "votes": sorted(votes, key=lambda vote: vote["mnId"])}, indent=1) + "\n"


def read_list(path, proposal, last):
    """Returns what snapshot() saved, and the file's SHA-256. Somebody else may have made the file, so check everything."""
    try:
        with open(path, "rb") as file:
            data = file.read()
    except OSError as error:
        raise Stop(f"can't read {path}: {error.strerror}")
    try:
        saved = json.loads(data)
        deposits = [entry["deposit"] for entry in saved["masternodes"]]
        voters = [vote["mnId"] for vote in saved["votes"]]
        good = (type(saved["height"]) is int and re.fullmatch("[0-9a-f]{64}", saved["hash"])
                and re.fullmatch("[0-9A-Za-z]{1,100}", saved["pays"]) and isinstance(saved["proposal"], str)
                and all(re.fullmatch("[0-9a-f]{64}-(0|[1-9][0-9]{0,9})", name) for name in deposits + voters)
                and all(isinstance(entry["status"], str) for entry in saved["masternodes"])
                and all(vote["Vote"] in ("YES", "NO", "ABSTAIN") and type(vote["fValid"]) is bool for vote in saved["votes"]))
    except (ValueError, TypeError, KeyError, RecursionError):
        good = False
    if not good:
        raise Stop(f"{path} isn't a complete list of masternodes from this script")
    if len(set(deposits)) < len(deposits) or len(set(voters)) < len(voters):
        raise Stop(f"the same masternode is in {path} twice")
    if saved["proposal"] != proposal:
        raise Stop(f"{path} is for another proposal")
    if saved["height"] < last:
        raise Stop(f"{path} was saved at block {saved['height']}, and that's before the last block that counts")
    return saved, hashlib.sha256(data).hexdigest()


# Reading the chain

def budget_payment(ask, block):
    """Returns how much the budget paid in this block, and to whom. That's None if it isn't clear, or if nobody can sign for it."""
    if "hashProofOfStake" not in block:
        return 0, None
    first, second = block["tx"][:2]
    [coin] = second["vin"]
    staked = json.loads(ask("getrawtransaction", coin["txid"], 1), parse_float=Decimal)["vout"][coin["vout"]]
    amount = sum(units(output["value"]) for output in first["vout"] + second["vout"]) - units(staked["value"]) - REWARD
    if amount <= 0:
        return 0, None
    # The second transaction makes the payment. From PIVX 6.0 on it's the first one, which pays nothing before that.
    outputs = first["vout"] if any(output["value"] for output in first["vout"]) else second["vout"]
    # PIVX makes sure that the payment is there, and it can't be smaller than this amount. But whoever makes the block can take
    # less than the reward, and add other outputs. So never guess: only one may be left, besides the coins that go back.
    scripts = [output["scriptPubKey"] for output in outputs if units(output["value"]) >= amount]
    payees = [script for script in scripts if script.get("addresses") != staked["scriptPubKey"].get("addresses")] or scripts[:1]
    if len(payees) == 1 and payees[0]["type"] in ("pubkeyhash", "pubkey"):
        return amount, payees[0]["addresses"][0]
    return amount, None


def read_chain(ask, first, last, masternodes):
    """Returns what count.py finds in the blocks, how much the budget paid each address, the payments that give nobody votes
    (their blocks and amounts), and the deposits that count."""
    paid, unclear, moved = Counter(), {}, set()
    enabled = {entry["deposit"] for entry in masternodes if entry["status"] == "ENABLED"}

    def ask_and_look(*words):
        """count.py reads every block once. This looks at the same blocks on their way."""
        answer = ask(*words)
        if words[0] == "getblock":
            block = json.loads(answer, parse_float=Decimal)
            moved.update(enabled & {f"{coin.get('txid')}-{coin.get('vout')}" for tx in block["tx"] for coin in tx["vin"]})
            amount, address = budget_payment(ask, block) if block["height"] < first + PAYMENT_BLOCKS else (0, None)
            if address:
                paid[address] += amount
            elif amount:
                unclear[block["height"]] = amount
        return answer

    made, services, last_hash = read_blocks(ask_and_look, first, last)
    counting = set()
    for deposit in sorted(enabled - moved):
        tx = json.loads(ask("getrawtransaction", deposit.split("-")[0], 1))
        if tx.get("confirmations") and json.loads(ask("getblockheader", tx["blockhash"]))["height"] < first:
            counting.add(deposit)
    return made, services, last_hash, paid, unclear, counting


# Counting

def tally(votes, power):
    """Returns the units that said yes, that said no, that voted at all, and that could have voted."""
    said = Counter()
    for name in votes.keys() & power.keys():
        said[votes[name]] += power[name]
    return said["yes"], said["no"], said.total(), sum(power.values())


def verdict(yes, no, possible):
    """Yes minus no, the mark, and which side of it that is. Exactly the mark isn't enough, like in PIVX."""
    passes = 100 * (yes - no) > PERCENT_TO_PASS * possible
    return (f"yes minus no is {show(yes - no)}, and it has to be more than {show(PERCENT_TO_PASS * possible, 100 * VOTE)}",
            "would pass" if passes else "would not pass")


def count_everybody(ask, proposal, first, last, saved, list_sum, lines, chain, cycle=CYCLE):
    """The result as text."""
    made, services, last_hash, paid, unclear, counting = chain
    paid, own = dict(paid), saved["pays"]
    own_payment = paid.pop(own, 0)

    votes, refused = count_votes(lines, ask, proposal, first, last, {*made, *paid}, services)
    for i, (reason, line) in enumerate(refused):
        if reason == NO_BLOCKS and own_payment and line.split(" ")[8] == own:
            refused[i] = ("this address made no blocks in this range, and its budget payment is for this same proposal", line)
        elif reason == NO_BLOCKS:
            refused[i] = ("this address made no blocks and got no budget payment in this range", line)

    valid = {vote["mnId"]: vote["Vote"].lower() for vote in saved["votes"] if vote["fValid"]}
    enabled = sum(entry["status"] == "ENABLED" for entry in saved["masternodes"])
    blocks = {address: number * BLOCK for address, number in made.items()}
    groups = {"Masternodes": tally(valid, dict.fromkeys(counting, VOTE)),
              "Stakers": tally(votes, blocks),
              "Paid by the budget": tally(votes, paid)}
    groups["Together"] = yes, no, _, possible = [sum(column) for column in zip(*groups.values())]
    paid_yes, paid_no, _, paid_possible = groups["Paid by the budget"]
    comparison, advice = verdict(yes, no, possible)
    comparison_without, advice_without = verdict(yes - paid_yes, no - paid_no, possible - paid_possible)

    # The lines are sorted for this sum, so their order doesn't change it.
    clean = sorted({" ".join(line.translate(INVISIBLE).split()) for line in lines} - {""})
    votes_sum = hashlib.sha256("".join(line + "\n" for line in clean).encode()).hexdigest()
    out = [f"Proposal: {proposal}",
           f"Blocks: {first} to {last}. The last one is {last_hash}",
           *([f"This isn't the real network: a budget cycle has {cycle} blocks here"] if cycle != CYCLE else []),
           f"Masternodes: saved at block {saved['height']}, {saved['hash']}",
           f"SHA-256 of that file: {list_sum}",
           f"SHA-256 of the signed votes, sorted: {votes_sum}",
           f"The proposal pays {own}. The budget paid this address {show(own_payment, COIN)} PIV, which gives no votes here", ""]
    for name, (group_yes, group_no, voted, could) in groups.items():
        out.append(f"{name}: {show(group_yes)} yes, {show(group_no)} no, {show(could)} possible, "
                   f"turnout {show(100 * voted, could or 1)}%")
    if unclear:
        out.append("Budget payments without votes, because it isn't clear who got them or nobody can sign for the address: "
                   + ", ".join(f"{show(amount, COIN)} PIV in block {height}" for height, amount in sorted(unclear.items())))
    out += ["", f"Together, {comparison}", f"As advice: {advice}",
            f"Without the votes for budget payments, {comparison_without}: {advice_without}"]
    if 100 * groups["Stakers"][2] < PERCENT_TURNOUT * groups["Stakers"][3]:
        out.append("Too few stakers voted to say what stakers want.")

    # PIVX itself divides by ten and drops the rest.
    official = Counter(valid.values())
    out += ["", f"Today's official count: {official['yes']} yes, {official['no']} no. The difference is "
            f"{official['yes'] - official['no']}, and it has to be more than {enabled // 10}",
            f"Masternodes without a vote here, because their deposit is too new or was moved: {enabled - len(counting)}", "",
            "The addresses with the most votes:"]
    power = Counter(blocks) + Counter(paid)
    for address, amount in sorted(power.items(), key=lambda item: (-item[1], item[0]))[:10]:
        out.append(f"{show(amount):>8} {address} {votes.get(address, 'did not vote')}")
    # count.py already knows how to show refused votes safely.
    shown = result({}, sorted(refused), proposal, first, last, made, last_hash)
    out += ["", shown[shown.index("Refused votes:"):], "", "This is only advice. It decides nothing."]
    return "\n".join(out)


def whole_number(text):
    if not re.fullmatch("0|[1-9][0-9]{0,8}", text):
        raise Stop("the blocks and the length of a cycle have to be whole numbers")
    return int(text)


def main(arguments):
    split = arguments.index("--") if "--" in arguments else len(arguments)
    arguments, command = arguments[:split], arguments[split + 1:] or ["pivx-cli"]
    cycle = CYCLE
    if arguments[-2:-1] == ["--cycle"]:
        cycle = whole_number(arguments.pop())
        arguments.pop()
    if (arguments[:1], len(arguments)) not in ((["snapshot"], 3), (["count"], 6)):
        sys.exit(__doc__)
    proposal = arguments[1]
    if not re.fullmatch("[0-9a-f]{64}", proposal):
        raise Stop("the proposal's full hash has 64 characters: numbers and the small letters a to f")
    ask = pivx_cli(command)

    if arguments[0] == "snapshot":
        data = snapshot(ask, proposal).encode()
        try:
            with open(arguments[2], "xb") as file:  # never replaces an older file
                file.write(data)
        except OSError as error:
            raise Stop(f"can't save {arguments[2]}: {error.strerror}")
        print(f"Saved {arguments[2]}, at block {json.loads(data)['height']}. Its SHA-256 is {hashlib.sha256(data).hexdigest()}")
        return

    first, last = whole_number(arguments[2]), whole_number(arguments[3])
    if not cycle or first % cycle or last != first + cycle - 1:
        raise Stop(f"the blocks have to be one whole budget cycle: the first one is a multiple of {cycle}, "
                   f"and the last one is {cycle - 1} higher")
    saved, list_sum = read_list(arguments[4], proposal, last)
    lines = read_votes(arguments[5])
    height = int(ask("getblockcount"))
    if height < last:
        raise Stop(f"block {last} isn't there yet. Your node is at block {height}")
    chain = read_chain(ask, first, last, saved["masternodes"])
    print(count_everybody(ask, proposal, first, last, saved, list_sum, lines, chain, cycle))
    if height < last + SAFE_DEPTH:
        print(f"Careful: the last blocks can still be replaced. Count again after block {last + SAFE_DEPTH}.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Stop as problem:
        sys.exit(f"No result: {problem}")
