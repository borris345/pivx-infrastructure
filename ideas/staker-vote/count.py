#!/usr/bin/env python3
"""Counts a staker vote: every block that an address's coins made in the announced range is one vote. It's only advice.

  count.py PROPOSAL FIRST LAST VOTES     counts the votes in the file VOTES
  count.py PROPOSAL FIRST LAST           shows the texts to sign, and then how many blocks each address made

PROPOSAL is the proposal's full hash. FIRST and LAST are the numbers of the first and the last block that count.
It asks your own node, through pivx-cli. To use another pivx-cli, or to give it options, put that after "--":
  count.py PROPOSAL FIRST LAST VOTES -- /opt/pivx/bin/pivx-cli -testnet

Each line of VOTES is one vote: the text that was signed, the address, and the signature, with spaces in between.
The text has to be exactly this, with yes or no:
  PIVX staker vote PROPOSAL blocks FIRST-LAST yes 1

The number at the end is 1. Whoever changes their mind signs again with 2, then 3, up to 9999.
  - The highest number counts, and the others are ignored. The order of the lines never matters.
  - If an address signed both yes and no with its highest number, neither counts, and no older vote either.
  - The same vote twice counts once.
The proposal and the blocks are in the text, so a vote for something else can't be used here.

The result goes to the normal output, and is the same for everybody. Messages about progress go to the error output.
It never needs a private key, an unlocked wallet or an internet connection.
"""
import base64
import json
import re
import subprocess
import sys
from collections import Counter

SAFE_DEPTH = 100  # a node doesn't undo more blocks than this by itself (DEFAULT_MAX_REORG_DEPTH in PIVX)
INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u200e\u200f\u2060\ufeff"))  # websites can add these to a text


class Stop(Exception):
    """Something is wrong, so there is no result."""


def pivx_cli(command):
    """Makes a function that asks the node something. There's no shell in between, so special characters do nothing."""
    def ask(*words):
        try:
            answer = subprocess.run([*command, *map(str, words)], stdin=subprocess.DEVNULL, capture_output=True,
                                    encoding="utf-8", errors="replace")
        except OSError as error:
            raise Stop(f"can't start {command[0]}: {error.strerror}")
        if answer.returncode:
            raise Stop(f"the node couldn't answer {words[0]}: {' '.join(answer.stderr.split())}")
        return answer.stdout.strip()
    return ask


def first_vote(proposal, first, last, choice):
    return f"PIVX staker vote {proposal} blocks {first}-{last} {choice} 1"


def read_blocks(ask, first, last):
    """Returns how many blocks each owner's coins made, the addresses of cold staking services, and the last block's hash."""
    made, services = Counter(), set()
    last_hash = block_hash = ask("getblockhash", last)
    # Go back from block to block, so that all of them belong to the same chain.
    for height in range(last, first - 1, -1):
        block = json.loads(ask("getblock", block_hash, 2))
        if "hashProofOfStake" in block:  # only staked blocks have this
            # The second transaction stakes the coins. Its first output is empty, and its second one returns the coins.
            # With cold staking, PIVX only accepts the block if that goes back to the same service and owner.
            # A normal staker can choose another address there, but the block is still only one vote.
            script = block["tx"][1]["vout"][1]["scriptPubKey"]
            if script["type"] == "coldstake":
                service, owner = script["addresses"]
                services.add(service)
            elif script["type"] in ("pubkey", "pubkeyhash"):
                [owner] = script["addresses"]
            else:
                raise Stop(f"block {height} was staked in a way that this script doesn't know: {script['type']}")
            made[owner] += 1
        block_hash = block.get("previousblockhash")
        done = last - height + 1
        if done % 1000 == 0:
            print(f"{done} of {last - first + 1} blocks read", file=sys.stderr)
    if ask("getblockhash", last) != last_hash:
        raise Stop("the last blocks were replaced while counting. Please try again")
    if not made:
        raise Stop("there are no staked blocks in this range")
    return made, services, last_hash


def read_votes(path):
    """Returns the lines of the file with votes. Windows can save it as UTF-16, which starts with one of these two marks."""
    try:
        with open(path, "rb") as file:
            data = file.read()
    except OSError as error:
        raise Stop(f"can't read {path}: {error.strerror}")
    return data.decode("utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "replace").splitlines()


def is_signature(word):
    """PIVX's signatures are 65 bytes, written as 88 characters. The node stops with an error if it gets something else."""
    try:
        raw = base64.b64decode(word)
    except ValueError:
        return False
    return len(raw) == 65 and base64.b64encode(raw).decode() == word


def why_refused(line, ask, proposal, first, last, made, services):
    """Returns what's wrong with one vote, or None if it's good."""
    words = line.split(" ")
    if len(words) != 10 or words[:3] != ["PIVX", "staker", "vote"] or words[4] != "blocks":
        return "not a vote: it has to be the text, the address and the signature on one line"
    text, choice, number, address, signature = " ".join(words[:8]), *words[6:]
    if words[3] != proposal:
        return "for another proposal"
    if words[5] != f"{first}-{last}":
        return "for another range of blocks"
    if choice not in ("yes", "no"):
        return "it has to say yes or no, in small letters"
    if not re.fullmatch("[1-9][0-9]{0,3}", number):
        return "the number at the end has to be from 1 to 9999"
    if address in services:
        return "this is the address of a cold staking service, and only the owner of the coins can vote"
    if address not in made:
        return "this address made no blocks in this range"
    if not is_signature(signature):
        return "the signature isn't complete, or isn't a signature"
    answer = ask("verifymessage", address, signature, text)
    if answer not in ("true", "false"):
        raise Stop("the node gave a strange answer about a signature")
    return None if answer == "true" else "the signature doesn't belong to this text and this address"


def count_votes(lines, ask, proposal, first, last, made, services):
    """Returns the choice of each address, and the refused votes with the reason."""
    signed, refused = {}, []
    for line in {" ".join(line.translate(INVISIBLE).split()) for line in lines} - {""}:
        reason = why_refused(line, ask, proposal, first, last, made, services)
        if reason:
            refused.append((reason, line))
        else:
            choice, number, address = line.split(" ")[6:9]
            signed.setdefault(address, []).append((int(number), choice, line))
    votes = {}
    for address, all_votes in signed.items():
        newest = max(number for number, _, _ in all_votes)
        choices = {choice for number, choice, _ in all_votes if number == newest}
        if len(choices) == 1:
            [votes[address]] = choices
        for number, _, line in all_votes:
            if number < newest:
                refused.append(("this address also sent a newer vote", line))
            elif len(choices) > 1:
                refused.append(("this address signed both yes and no with the same number", line))
    return votes, sorted(refused)


def result(votes, refused, proposal, first, last, made, last_hash):
    """The result as text."""
    total = sum(made.values())
    out = [f"Proposal: {proposal}",
           f"Blocks: {first} to {last}. The last one is {last_hash}",
           f"Staked blocks: {total}, made by {len(made)} addresses", ""]
    voted = 0
    for choice in ("yes", "no"):
        blocks = sum(made[address] for address in votes if votes[address] == choice)
        voted += blocks
        out.append(f"{choice.capitalize()}: {blocks}")
    out += [f"Turnout: {100 * voted / total:.2f}% of all staked blocks",
            f"Addresses that voted: {len(votes)}", "",
            f"Refused votes: {len(refused)}"]
    for reason, line in refused:
        # ascii() shows invisible and special characters as codes, so nobody can fake a part of this result.
        shown = ascii(line)[1:-1]
        out.append(f"- {reason}:\n    {shown[:300]}{'...' if len(shown) > 300 else ''}")
    return "\n".join(out)


def main(arguments):
    split = arguments.index("--") if "--" in arguments else len(arguments)
    arguments, command = arguments[:split], arguments[split + 1:] or ["pivx-cli"]
    if len(arguments) not in (3, 4):
        sys.exit(__doc__)
    proposal, first, last, *votes_file = arguments
    if not re.fullmatch("[0-9a-f]{64}", proposal):
        raise Stop("the proposal's full hash has 64 characters: numbers and the small letters a to f")
    if not all(re.fullmatch("0|[1-9][0-9]{0,8}", number) for number in (first, last)) or int(first) > int(last):
        raise Stop("the first and the last block have to be whole numbers, lowest first")
    first, last = int(first), int(last)
    if votes_file:
        lines = read_votes(votes_file[0])
    else:
        print("Text to sign:", first_vote(proposal, first, last, "yes"), "or:", first_vote(proposal, first, last, "no"), "",
              sep="\n", flush=True)

    ask = pivx_cli(command)
    height = int(ask("getblockcount"))
    if height < last:
        raise Stop(f"block {last} isn't there yet. Your node is at block {height}")
    made, services, last_hash = read_blocks(ask, first, last)
    if votes_file:
        votes, refused = count_votes(lines, ask, proposal, first, last, made, services)
        print(result(votes, refused, proposal, first, last, made, last_hash))
    else:
        print("Blocks made by each address:")
        for address, blocks in sorted(made.items(), key=lambda item: (-item[1], item[0])):
            print(f"{blocks:6} {address}")
    if int(ask("getblockcount")) < last + SAFE_DEPTH:
        print(f"Careful: the last blocks can still be replaced. Count again after block {last + SAFE_DEPTH}.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Stop as problem:
        sys.exit(f"No result: {problem}")
