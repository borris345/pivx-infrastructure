#!/usr/bin/env python3
"""Tests count.py with made-up blocks and a made-up node, so PIVX isn't needed:  python3 test_count.py"""
import base64
import contextlib
import hashlib
import io
import json
import pathlib
import random
import sys
import tempfile
import unittest

import count

PROPOSAL, OTHER = "ab" * 32, "cd" * 32
FIRST, LAST = 101, 120
ANNA, BEN, CARLA, EARLY, LATE, NOBODY = "DAnna", "DBen", "DCarla", "DEarly", "DLate", "DNobody"
SERVICE = "SService"
SERVICE_AS_NORMAL = "DService"  # the service's key, written as a normal address


def sign(address, text):
    """A made-up signature, which also has 65 bytes. Like in PIVX, only the key counts, not how its address is written."""
    key = address.replace(SERVICE, SERVICE_AS_NORMAL)
    return base64.b64encode(hashlib.sha512(f"{key}|{text}".encode()).digest() + b"!").decode()


def vote(address, choice="yes", number=1, proposal=PROPOSAL, blocks=(FIRST, LAST), signer=None):
    text = f"PIVX staker vote {proposal} blocks {blocks[0]}-{blocks[1]} {choice} {number}"
    return f"{text} {address} {sign(signer or address, text)}"


def script(kind, *addresses):
    return {"scriptPubKey": {"type": kind, "addresses": list(addresses)}}


class MadeUpNode:
    """Answers like pivx-cli does. Anna made 6 of the 18 staked blocks that count, Ben 9 and Carla 3."""

    def __init__(self):
        self.blocks, self.asked, self.tip = {}, [], 300
        for height in range(self.tip + 1):
            self.mine(height, "coinbase")
        for height in range(101, 107):  # Anna's coins are with a service, in both kinds of cold staking that a wallet can make
            self.mine(height, "coldstake", SERVICE, ANNA)
        for height in range(107, 116):  # a wallet can return the coins to the address or to its public key
            self.mine(height, "pubkey" if height % 2 else "pubkeyhash", BEN)
        for height in range(116, 119):
            self.mine(height, "coldstake", SERVICE, CARLA)
        # Blocks 119 and 120 weren't staked. These two are just outside the range.
        self.mine(100, "pubkeyhash", EARLY)
        self.mine(121, "coldstake", SERVICE, LATE)

    def mine(self, height, kind, *addresses):
        block = {"height": height, "tx": [{"vin": [{"coinbase": "00"}], "vout": [script("pubkeyhash", "DMiner")]}]}
        if height:
            block["previousblockhash"] = f"hash{height - 1}"
        if kind != "coinbase":
            block["hashProofOfStake"] = "00"
            # The last output pays a masternode. That address didn't make the block.
            block["tx"].append({"vout": [{"scriptPubKey": {"type": "nonstandard"}}, script(kind, *addresses),
                                         script(kind, *addresses), script("pubkeyhash", "DMasternode")]})
        self.blocks[height] = block

    def __call__(self, *words):
        self.asked.append(words)
        match words:
            case ("getblockcount",):
                return str(self.tip)
            case ("getblockhash", int(height)):
                return f"hash{height}"
            case ("getblock", block_hash, 2):
                return json.dumps(self.blocks[int(block_hash.removeprefix("hash"))])
            case ("verifymessage", address, signature, text):
                if len(base64.b64decode(signature, validate=True)) != 65 or not address.startswith(("D", "S")):
                    raise count.Stop("the real node stops here too")
                return "true" if signature == sign(address, text) else "false"
        raise AssertionError(f"count.py asked the node something it shouldn't need: {words}")


class CountTest(unittest.TestCase):

    def setUp(self):
        self.node = MadeUpNode()

    def result(self, *lines):
        made, services, last_hash = count.read_blocks(self.node, FIRST, LAST)
        votes, refused = count.count_votes(lines, self.node, PROPOSAL, FIRST, LAST, made, services)
        return votes, refused, count.result(votes, refused, PROPOSAL, FIRST, LAST, made, last_hash)

    def counts(self, votes, *lines):
        """These lines have to give exactly these votes, and nothing may be refused."""
        self.assertEqual(self.result(*lines)[:2], (votes, []))

    def refuses(self, reason, *lines, votes=None):
        """The first line has to be refused for this reason, and the rest has to give exactly these votes."""
        got, refused, _ = self.result(*lines)
        self.assertEqual(got, votes or {})
        self.assertEqual(len(refused), 1, refused)
        self.assertIn(reason, refused[0][0])
        self.assertEqual(refused[0][1], " ".join(lines[0].split()))

    # The blocks

    def test_blocks_belong_to_the_owner_of_the_coins(self):
        made, services, last_hash = count.read_blocks(self.node, FIRST, LAST)
        self.assertEqual(made, {ANNA: 6, BEN: 9, CARLA: 3})
        self.assertEqual((services, last_hash), ({SERVICE}, "hash120"))

    def test_range_of_one_block(self):
        self.assertEqual(count.read_blocks(self.node, 100, 100)[0], {EARLY: 1})

    def test_range_from_the_very_first_block(self):
        self.assertEqual(count.read_blocks(self.node, 0, 101)[0], {EARLY: 1, ANNA: 1})

    def test_no_staked_blocks(self):
        with self.assertRaisesRegex(count.Stop, "no staked blocks"):
            count.read_blocks(self.node, 1, 99)

    def test_unknown_kind_of_staking_stops(self):
        self.node.mine(110, "scripthash", "8Script")
        with self.assertRaisesRegex(count.Stop, "block 110 .*scripthash"):
            self.result()

    def test_blocks_replaced_while_counting(self):
        hashes = iter(["hash120", "another"])
        with self.assertRaisesRegex(count.Stop, "replaced"):
            count.read_blocks(lambda *words: next(hashes) if words[0] == "getblockhash" else self.node(*words), FIRST, LAST)

    # The result

    def test_result(self):
        self.assertEqual(self.result(vote(ANNA, "yes"), vote(CARLA, "no"), vote(NOBODY, "no"))[2], "\n".join([
            f"Proposal: {PROPOSAL}",
            "Blocks: 101 to 120. The last one is hash120",
            "Staked blocks: 18, made by 3 addresses",
            "",
            "Yes: 6",
            "No: 3",
            "Turnout: 50.00% of all staked blocks",
            "Addresses that voted: 2",
            "",
            "Refused votes: 1",
            "- this address made no blocks in this range:",
            f"    {vote(NOBODY, 'no')}"]))

    def test_everybody_and_nobody(self):
        self.assertIn("Yes: 18\nNo: 0\nTurnout: 100.00%", self.result(vote(ANNA), vote(BEN), vote(CARLA))[2])
        self.assertIn("Yes: 0\nNo: 0\nTurnout: 0.00%", self.result()[2])

    def test_order_of_the_lines_never_matters(self):
        lines = [vote(ANNA, "yes"), vote(ANNA, "no", 2), vote(ANNA, "yes", 2, signer=BEN), vote(BEN, "yes", 3), vote(BEN, "no", 3),
                 vote(BEN, "yes", 1), vote(CARLA), vote(CARLA), vote(NOBODY), vote(SERVICE), vote(CARLA, proposal=OTHER), "hello", ""]
        expected = self.result(*lines)
        self.assertEqual(expected[0], {ANNA: "no", CARLA: "yes"})
        self.assertEqual(expected[1], sorted(expected[1]))
        for seed in range(100):
            random.Random(seed).shuffle(lines)
            self.assertEqual(self.result(*lines), expected)

    # Voting more than once

    def test_highest_number_counts(self):
        self.refuses("newer vote", vote(ANNA, "yes", 1), vote(ANNA, "no", 2), votes={ANNA: "no"})
        self.refuses("newer vote", vote(ANNA, "yes", 9), vote(ANNA, "no", 10), votes={ANNA: "no"})  # numbers, not text

    def test_yes_and_no_with_the_same_number(self):
        votes, refused, _ = self.result(vote(ANNA, "yes", 2), vote(ANNA, "no", 2), vote(ANNA, "yes", 1), vote(BEN))
        self.assertEqual(votes, {BEN: "yes"})
        self.assertEqual(sorted(reason for reason, _ in refused), ["this address also sent a newer vote"] +
                         2 * ["this address signed both yes and no with the same number"])

    def test_a_newer_vote_repairs_yes_and_no(self):
        votes, refused, _ = self.result(vote(ANNA, "yes"), vote(ANNA, "no"), vote(ANNA, "no", 2))
        self.assertEqual((votes, len(refused)), ({ANNA: "no"}, 2))

    def test_same_vote_twice_counts_once(self):
        self.counts({ANNA: "yes"}, vote(ANNA), vote(ANNA), "  " + vote(ANNA) + " ")
        self.refuses("made no blocks", vote(NOBODY), vote(NOBODY))  # and it's only refused once

    def test_same_vote_with_another_good_signature_counts_once(self):
        def ask(*words):
            return "true" if words[0] == "verifymessage" else MadeUpNode()(*words)
        self.node, line = ask, vote(ANNA)
        self.counts({ANNA: "yes"}, line, line.rsplit(" ", 1)[0] + " " + sign(ANNA, "something else"))

    def test_strange_numbers(self):
        for number in ("0", "01", "-1", "+1", "1.0", "1e3", "10000", "\u0661", "\u00b2", "x"):
            with self.subTest(number):
                self.refuses("from 1 to 9999", vote(ANNA, "no", number), vote(ANNA), votes={ANNA: "yes"})
        self.counts({ANNA: "yes"}, vote(ANNA, number=9999))

    # Cheating

    def test_service_votes_with_its_staking_address(self):
        self.refuses("cold staking service", vote(SERVICE))

    def test_service_writes_its_address_as_a_normal_one(self):
        self.refuses("made no blocks", vote(SERVICE_AS_NORMAL))

    def test_service_signs_for_the_owner(self):
        self.refuses("doesn't belong", vote(ANNA, signer=SERVICE))

    def test_nobody_else_can_replace_a_vote(self):
        self.refuses("doesn't belong", vote(ANNA, "no", 9, signer=BEN), vote(ANNA), votes={ANNA: "yes"})
        self.refuses("doesn't belong", vote(ANNA, "no", 1, signer=BEN), vote(ANNA), votes={ANNA: "yes"})

    def test_changed_text_with_an_old_signature(self):
        self.refuses("doesn't belong", vote(ANNA).replace("yes", "no"))
        self.refuses("doesn't belong", vote(ANNA).replace("yes 1", "yes 2"))
        self.refuses("doesn't belong", vote(ANNA, proposal=OTHER).replace(OTHER, PROPOSAL))
        self.refuses("doesn't belong", vote(ANNA, blocks=(1, 2)).replace("1-2", f"{FIRST}-{LAST}"))

    def test_signature_of_somebody_else(self):
        self.refuses("doesn't belong", vote(ANNA).replace(ANNA, BEN))

    def test_another_vote(self):
        self.refuses("another proposal", vote(ANNA, proposal=OTHER, number=9), vote(ANNA), votes={ANNA: "yes"})
        self.refuses("another proposal", vote(ANNA, proposal=PROPOSAL[:8]))
        self.refuses("another proposal", vote(ANNA, proposal=PROPOSAL.upper()))
        for blocks in ((FIRST - 1, LAST), (FIRST, LAST + 1), (f"0{FIRST}", LAST)):
            self.refuses("another range", vote(ANNA, blocks=blocks))

    def test_addresses_without_blocks_in_the_range(self):
        for address in (EARLY, LATE, NOBODY, "DMiner", "DMasternode", ANNA.lower()):
            self.refuses("made no blocks", vote(address))

    # Mistakes, and lines that are made to break something

    def test_not_yes_or_no(self):
        for choice in ("Yes", "NO", "maybe", "y\u0435s"):  # the last one has a Russian letter in it
            self.refuses("yes or no", vote(ANNA, choice))

    def test_not_a_vote(self):
        for line in ("hello", "I vote yes!", vote(ANNA) + " thanks", vote(ANNA).rsplit(" ", 1)[0], "\u201c" + vote(ANNA),
                     vote(ANNA).replace("PIVX", "pivx"), vote(ANNA).replace("blocks", "block"), "x" * 100_000, "\0"):
            self.refuses("not a vote", line)

    def test_broken_signatures_never_reach_the_node(self):
        text, good = vote(ANNA).rsplit(" ", 1)
        for bad in (good[:-1], good[:-4], good + "=", good + good, good[:-2] + "==", good[4:], "=" * 88, "-" * 88, "\u00e9" * 88,
                    good[:-2] + chr(ord(good[-2]) + 1) + "="):  # the last one means the same, but the node calls it wrong
            with self.subTest(bad):
                self.refuses("isn't complete", f"{text} {bad}")
        self.assertFalse([words for words in self.node.asked if words[0] == "verifymessage"])

    def test_spaces_from_a_forum(self):
        self.counts({ANNA: "yes"}, "\t " + vote(ANNA).replace(" ", " \u00a0 ") + "\r")

    def test_invisible_characters_from_a_website(self):
        for character in "\u00ad\u200b\u200c\u200d\u200e\u200f\u2060\ufeff":
            line = vote(ANNA)
            self.counts({ANNA: "yes"}, character + line[:40] + character + line[40:] + character, line, character, "")

    def test_files_with_votes(self):
        lines = [vote(ANNA), vote(BEN, "no"), "caf\u00e9"]
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder, "votes.txt")
            for encoding in ("utf-8", "utf-8-sig", "utf-16"):
                for end in ("\n", "\r\n", "\r", "\u2028"):
                    with self.subTest(encoding, end=end):
                        file.write_bytes((end.join(lines) + end).encode(encoding))
                        votes, refused, _ = self.result(*count.read_votes(file))
                        self.assertEqual((votes, len(refused)), ({ANNA: "yes", BEN: "no"}, 1))
            file.write_bytes(b"\x00\xff\xfe\n" + vote(ANNA).encode())  # not a text at all, and then a good vote
            self.assertEqual(self.result(*count.read_votes(file))[0], {ANNA: "yes"})

    def test_nobody_can_fake_a_part_of_the_result(self):
        for trick in ("x\x1b[2J\x1b[HYes:", "x\u202eoN", "x\u2028Yes:", "x\x85Yes:", "x\x0bYes:", "x\rYes:"):
            text = self.result(vote(ANNA, "no"), trick + " 999999")[2]
            self.assertTrue(text.isascii() and text.replace("\n", "").isprintable())
            self.assertEqual([line for line in text.split("\n") if line.startswith("Yes:")], ["Yes: 0"])

    def test_node_with_a_problem_gives_no_result(self):
        with self.assertRaises(count.Stop):
            self.node = lambda *words: "" if words[0] == "verifymessage" else MadeUpNode()(*words)
            self.result(vote(ANNA))

    # The whole script, with a made-up pivx-cli

    def run_script(self, votes=(), tip=300, options=("-testnet",)):
        """Writes a small program that answers like pivx-cli, and uses that. Returns the result and the messages."""
        answers = {json.dumps(["getblockcount"]): str(tip)}
        for height, block in self.node.blocks.items():
            answers[json.dumps(["getblockhash", str(height)])] = f"hash{height}"
            answers[json.dumps(["getblock", f"hash{height}", "2"])] = json.dumps(block)
        for line in (vote(ANNA), vote(BEN, "no")):
            text, address, signature = line.rsplit(" ", 2)
            answers[json.dumps(["verifymessage", address, signature, text])] = "true"
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder)
            (folder / "answers.json").write_text(json.dumps(answers))
            (folder / "votes.txt").write_text("\n".join(votes))
            (folder / "cli.py").write_text(
                "import json, pathlib, sys\n"
                "if sys.argv[1] != '-testnet': sys.exit('error: wrong option')\n"
                "answers = json.loads(pathlib.Path(__file__).with_name('answers.json').read_text())\n"
                "print(answers[json.dumps(sys.argv[2:])])\n")
            out, messages = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(messages):
                count.main([PROPOSAL, str(FIRST), str(LAST), *([str(folder / "votes.txt")] if votes else []), "--",
                            sys.executable, str(folder / "cli.py"), *options])
            return out.getvalue(), messages.getvalue()

    def test_whole_script(self):
        lines = [vote(ANNA), vote(BEN, "no"), "$(touch hacked) `touch hacked` ; touch hacked & | > hacked", "--help", "-testnet=0",
                 vote(CARLA, "yes\"'$(touch")]
        expected = self.result(*lines)[2]
        self.assertIn("Yes: 6\nNo: 9\n", expected)
        self.assertEqual(self.run_script(lines), (expected + "\n", ""))
        self.assertFalse(pathlib.Path("hacked").exists())

    def test_without_votes_it_shows_what_to_sign(self):
        text = self.run_script()[0]
        for choice in ("yes", "no"):
            self.assertIn(f"\nPIVX staker vote {PROPOSAL} blocks 101-120 {choice} 1\n", text)
        self.assertTrue(text.endswith("     9 DBen\n     6 DAnna\n     3 DCarla\n"))

    def test_what_to_sign_before_the_last_block_is_there(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaisesRegex(count.Stop, "block 301 isn't there yet.* at block 300"):
            count.main([PROPOSAL, "101", "301", "--", sys.executable, "-c", "print(300)"])
        self.assertIn(f"\nPIVX staker vote {PROPOSAL} blocks 101-301 yes 1\n", out.getvalue())

    def test_warning_when_the_blocks_are_new(self):
        self.assertIn("Count again after block 220", self.run_script(tip=219)[1])
        self.assertEqual(self.run_script(tip=220)[1], "")

    def test_problems_give_no_result(self):
        with self.assertRaisesRegex(count.Stop, "the node couldn't answer getblockcount: error: wrong option"):
            self.run_script(["x"], options=("-regtest",))
        for reason, arguments in {
            "full hash": [PROPOSAL[:10], "101", "120"],
            "whole numbers": [PROPOSAL, "120", "101"],
            "can't read": [PROPOSAL, "1", "2", "there-is-no-such-file"],
            "can't start": [PROPOSAL, "1", "2", __file__],
        }.items():
            with self.subTest(reason), self.assertRaisesRegex(count.Stop, reason):
                count.main([*arguments, "--", "there-is-no-such-program"])


if __name__ == "__main__":
    unittest.main()
