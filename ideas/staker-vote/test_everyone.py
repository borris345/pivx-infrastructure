#!/usr/bin/env python3
"""Tests everyone.py with made-up blocks and a made-up node, so PIVX isn't needed:  python3 test_everyone.py"""
import contextlib
import functools
import hashlib
import io
import json
import pathlib
import random
import re
import sys
import tempfile
import unittest
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from unittest import mock

import count
import everyone
import test_count
from test_count import OTHER, PROPOSAL, SERVICE, SERVICE_AS_NORMAL, sign

CYCLE = 144  # as in PIVX's private test mode, so that most tests only need a few blocks
FIRST, LAST = 5_659_200, 5_659_343
REAL_LAST = 5_702_399
ANNA, BEN, PAUL, ROSA, SILENT = "DAnna", "DBen", "DPaul", "DRosa", "DOther"
PASS, NOT = "As advice: would pass\n", "As advice: would not pass\n"
vote = functools.partial(test_count.vote, blocks=(FIRST, LAST))
real_vote = functools.partial(test_count.vote, blocks=(FIRST, REAL_LAST))


def script(kind, *addresses):
    return {"type": kind, "addresses": list(addresses)}


def hash_of(height):
    return f"{height:064x}"


def answer(data):
    """The node writes amounts with eight decimals, and without quotes."""
    return re.sub('"@([0-9.]+)"', r"\1", json.dumps(data, default=lambda amount: f"@{amount:.8f}"))


class MadeUpNode:
    """Answers like pivx-cli does. Blocks where nobody staked are empty."""

    def __init__(self, last=LAST):
        self.last, self.tip = last, last + 200
        self.staked, self.paid, self.spent, self.changed = {}, {}, {}, {}
        self.free = iter(range(FIRST, last + 1))
        self.deposits, self.masternodes, self.votes = {}, [], []
        self.pays, self.name, self.shown, self.synced = "DNobody", "an idea", PROPOSAL, 999
        self.new_kind = False  # PIVX 6.0

    # What happens on this made-up network

    def stake(self, address, blocks, kind="pubkeyhash"):
        for _ in range(blocks):
            self.staked[next(self.free)] = script(kind, *([SERVICE, address] if kind == "coldstake" else [address]))

    def pay(self, address, piv, height=None, kind="pubkeyhash"):
        """The budget pays in this block, or in the next one that doesn't pay yet. Somebody has to stake it."""
        height = height or max(self.paid, default=FIRST - 1) + 1
        self.paid[height] = script(kind, address), Decimal(piv)

    def masternode(self, says=None, made=FIRST - 1, status="ENABLED", valid=True, output=0):
        tx = f"{len(self.deposits) + 1:064x}"
        self.deposits[tx] = made
        entry = {"rank": 1, "type": "legacy", "txhash": tx, "outidx": output, "status": status, "lastseen": 1}
        if self.new_kind:
            entry = {"proTxHash": "f" * 64, "collateralHash": tx, "collateralIndex": output, "dmnstate": {},
                     "type": "deterministic", "txhash": "f" * 64, "status": status}
        self.masternodes.append(entry)
        if says:
            self.votes.append({"mnId": f"{tx}-{output}", "nHash": "00", "Vote": says, "nTime": 1, "fValid": valid})
        return f"{tx}-{output}"

    # What the node knows about it

    def info(self):
        valid = Counter(vote["Vote"] for vote in self.votes if vote["fValid"])
        return {"Name": self.name, "Hash": PROPOSAL, "PaymentAddress": self.pays, "Yeas": valid["YES"], "Nays": valid["NO"]}

    def block(self, height):
        block = {"height": height, "tx": [{"vin": [{"coinbase": "00"}], "vout": [{"value": Decimal(0), "scriptPubKey": {}}]}]}
        if height:
            block["previousblockhash"] = hash_of(height - 1)
        if height in self.staked:
            # The coins were 250 PIV. A block has 10 new PIV, and normally the masternode gets 6 of them.
            block["hashProofOfStake"] = "00"
            back, paid = Decimal(254), (script("pubkeyhash", "DMasternode"), Decimal(6))
            if height in self.paid:
                back, paid = Decimal(260), self.paid[height]
            paid = {"value": paid[1], "scriptPubKey": paid[0]}
            block["tx"].append({"vin": [{"txid": f"coins{height}", "vout": 1}], "vout": [
                {"value": Decimal(0), "scriptPubKey": {"type": "nonstandard"}}, {"value": back, "scriptPubKey": self.staked[height]}]})
            if self.new_kind:
                block["tx"][0]["vout"] = [paid]
            else:
                block["tx"][1]["vout"].append(paid)
        if height in self.spent:
            tx, output = self.spent[height].split("-")
            block["tx"].append({"vin": [{"txid": tx, "vout": int(output)}], "vout": []})
        self.changed.get(height, lambda block: None)(block)
        return block

    def __call__(self, *words):
        match words:
            case ("getblockcount",):
                return str(self.tip)
            case ("getbestblockhash",):
                return hash_of(self.tip)
            case ("getblockhash", int(height)):
                return hash_of(height)
            case ("getblock", block_hash, 2):
                return answer(self.block(int(block_hash, 16)))
            case ("getrawtransaction", str(tx), 1) if tx.startswith("coins"):
                owner = self.staked[int(tx.removeprefix("coins"))]
                return answer({"vout": [{"value": Decimal(1), "scriptPubKey": script("pubkeyhash", "DSender")},
                                        {"value": Decimal(250), "scriptPubKey": owner}]})
            case ("getrawtransaction", tx, 1) if tx in self.deposits:
                return json.dumps({"blockhash": hash_of(self.deposits[tx]), "confirmations": self.tip - self.deposits[tx] + 1})
            case ("getblockheader", block_hash):
                return json.dumps({"height": int(block_hash, 16)})
            case ("verifymessage", address, signature, text):
                if not address.startswith(("D", "S")):
                    raise count.Stop("the real node stops here too")
                return "true" if signature == sign(address, text) else "false"
            case ("mnsync", "status"):
                return json.dumps({"IsBlockchainSynced": True, "RequestedMasternodeAssets": self.synced})
            case ("getbudgetinfo",):
                return json.dumps([{"Name": "something else", "Hash": OTHER}, self.info()])
            case ("getbudgetinfo", self.name):
                return json.dumps([{**self.info(), "Hash": self.shown}])
            case ("getbudgetvotes", self.name):
                return json.dumps(self.votes)
            case ("listmasternodes",):
                return json.dumps(self.masternodes)
        raise count.Stop(f"the made-up node doesn't know {words}")


class EveryoneTest(unittest.TestCase):

    def setUp(self):
        self.node = MadeUpNode()
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.list = pathlib.Path(self.folder.name, "list.json")

    def result(self, *lines, saved=None):
        """Saves the list, reads the blocks and counts. Returns the text."""
        self.list.write_text(saved or everyone.snapshot(self.node, PROPOSAL), encoding="utf-8", newline="\n")
        listed, list_sum = everyone.read_list(self.list, PROPOSAL, self.node.last)
        chain = everyone.read_chain(self.node, FIRST, self.node.last, listed["masternodes"])
        return everyone.count_everybody(self.node, PROPOSAL, FIRST, self.node.last, listed, list_sum, lines, chain, CYCLE)

    def check(self, text, group, yes, no, possible, turnout=None):
        """One of the four lines has to have exactly these numbers."""
        [line] = [line for line in text.split("\n") if re.match(f"{group}: .* possible", line)]
        self.assertTrue(line.startswith(f"{group}: {yes} yes, {no} no, {possible} possible, turnout {turnout or ''}"), line)

    def stops(self, reason, *lines, **more):
        with self.assertRaisesRegex(count.Stop, reason):
            self.result(*lines, **more)

    # The test cases of the design, with the same numbers

    def test_01_one_masternode(self):
        self.node.masternode("YES")
        self.node.stake(SILENT, 20)
        text = self.result()
        self.check(text, "Together", "1.00", "0.00", "2.00", "50.00%")
        self.assertIn("yes minus no is 1.00, and it has to be more than 0.20\n" + PASS, text)

    def test_02_one_staker(self):
        self.node.masternode()
        self.node.stake(ANNA, 20)
        text = self.result(vote(ANNA))
        self.check(text, "Stakers", "1.00", "0.00", "1.00", "100.00%")
        self.check(text, "Together", "1.00", "0.00", "2.00")
        self.assertIn(PASS, text)

    def test_03_one_block(self):
        self.node.masternode()
        self.node.stake(ANNA, 1)
        self.node.stake(SILENT, 19)
        text = self.result(vote(ANNA))
        self.check(text, "Together", "0.05", "0.00", "2.00", "2.50%")
        self.assertIn("more than 0.20\n" + NOT, text)

    def test_04_paid_and_no_blocks(self):
        self.node.stake(SILENT, 20)
        self.node.pay(PAUL, 20_000)
        text = self.result(vote(PAUL))
        self.check(text, "Paid by the budget", "2.00", "0.00", "2.00", "100.00%")
        self.check(text, "Together", "2.00", "0.00", "3.00")
        self.assertIn(PASS, text)
        self.assertIn("Without the votes for budget payments, yes minus no is 0.00, and it has to be more than 0.10: would not pass", text)

    def test_05_the_proposal_pays_the_same_address(self):
        self.node.pays = PAUL
        self.node.stake(PAUL, 3)
        self.node.stake(SILENT, 20)
        self.node.pay(PAUL, 20_000)
        text = self.result(vote(PAUL))
        self.check(text, "Paid by the budget", "0.00", "0.00", "0.00", "0.00%")
        self.check(text, "Together", "0.15", "0.00", "1.15")
        self.assertIn("more than 0.12\n" + PASS, text)
        self.assertIn("The proposal pays DPaul. The budget paid this address 20000.00 PIV, which gives no votes here", text)

    def test_06_blocks_and_a_payment(self):
        self.node.stake(PAUL, 7)
        self.node.pay(PAUL, 6_675)
        text = self.result(vote(PAUL, "no"))
        self.check(text, "Stakers", "0.00", "0.35", "0.35")
        self.check(text, "Paid by the budget", "0.00", "0.67", "0.67")
        self.check(text, "Together", "0.00", "1.02", "1.02")
        self.assertIn("yes minus no is -1.02,", text)
        self.assertIn("\n    1.02 DPaul no\n", text)

    def test_07_when_the_deposit_was_made(self):
        for made, possible in ((FIRST - 1, "1.00"), (FIRST, "0.00"), (LAST, "0.00")):
            with self.subTest(made):
                self.setUp()
                self.node.stake(SILENT, 1)
                self.node.masternode("YES", made=made)
                text = self.result()
                self.check(text, "Masternodes", possible, "0.00", possible)
                self.assertIn(f"too new or was moved: {0 if possible == '1.00' else 1}\n", text)

    def test_08_when_the_deposit_was_moved(self):
        for moved, possible in ((FIRST, "0.00"), (LAST, "0.00"), (LAST + 1, "1.00")):
            with self.subTest(moved):
                self.setUp()
                self.node.stake(SILENT, 1)
                self.node.spent[moved] = self.node.masternode("YES", made=1000)
                self.check(self.result(), "Masternodes", possible, "0.00", possible)

    def test_09_splitting_coins_gains_nothing(self):
        for addresses in (1, 20):
            with self.subTest(addresses):
                self.setUp()
                for i in range(addresses):
                    self.node.stake(f"D{i}", 20 // addresses)
                self.check(self.result(*(vote(f"D{i}") for i in range(addresses))), "Together", "1.00", "0.00", "1.00")

    def test_10_exactly_the_mark_is_not_enough(self):
        for i in range(98):
            self.node.masternode("YES" if i < 10 else None)
        self.node.stake(ANNA, 1)
        self.node.stake(SILENT, 39)
        text = self.result()
        self.check(text, "Together", "10.00", "0.00", "100.00")
        self.assertIn("yes minus no is 10.00, and it has to be more than 10.00\n" + NOT, text)
        text = self.result(vote(ANNA))
        self.check(text, "Together", "10.05", "0.00", "100.00")
        self.assertIn(PASS, text)

    def test_11_to_14_a_whole_real_cycle(self):
        """All 43,200 blocks. They are only read once, and then counted with different votes."""
        node = self.node = MadeUpNode(REAL_LAST)
        for address, blocks in ((ANNA, 8_913), (BEN, 1), (ROSA, 6_000), (PAUL, 2_000), (SILENT, 26_286)):
            node.stake(address, blocks)
        payments = [39_000] * 7 + [4_250, 4_250, 5_250, 145_250]  # made-up amounts, 432,000 PIV together
        for i, amount in enumerate(payments):
            node.pay(f"DPaid{i}", amount)
        # One more masternode for each border of the cycle. The three that are too new or were moved don't count.
        ids = [node.masternode() for _ in range(3_338)] + [node.masternode(made=made) for made in (FIRST - 1, FIRST, REAL_LAST)]
        node.spent[REAL_LAST] = node.masternode()
        node.spent[REAL_LAST + 1] = ids[-1] = node.masternode()
        saved = json.loads(everyone.snapshot(node, PROPOSAL))
        with contextlib.redirect_stderr(io.StringIO()):
            chain = everyone.read_chain(node, FIRST, REAL_LAST, saved["masternodes"])

        def result(yes, no, *lines):
            saved["votes"] = [{"mnId": name, "Vote": "YES" if i < yes else "NO", "fValid": True} for i, name in enumerate(ids[:yes + no])]
            return everyone.count_everybody(node, PROPOSAL, FIRST, REAL_LAST, saved, "", lines, chain)

        paid = [real_vote(f"DPaid{i}") for i in range(len(payments))]
        text = result(0, 0, *paid)
        self.check(text, "Together", "43.20", "0.00", "5543.20")
        self.check(text, "Masternodes", "0.00", "0.00", "3340.00")
        self.check(text, "Stakers", "0.00", "0.00", "2160.00")
        self.check(text, "Paid by the budget", "43.20", "0.00", "43.20", "100.00%")
        self.assertIn("more than 554.32\n" + NOT, text)
        self.assertIn("\n   14.53 DPaid10 yes\n", text)  # exactly 14.525, and half goes up
        self.assertIn("too new or was moved: 3\n", text)
        self.assertNotIn("real network", text)

        text = result(1_427, 1_053)
        self.assertIn("yes minus no is 374.00, and it has to be more than 554.32\n" + NOT, text)
        self.assertIn("official count: 1427 yes, 1053 no. The difference is 374, and it has to be more than 334\n", text)
        self.assertIn("Too few stakers voted", text)

        text = result(1_427, 1_053, real_vote(ROSA), real_vote(PAUL, "no"))
        self.check(text, "Together", "1727.00", "1153.00", "5543.20", "51.96%")
        self.assertIn("yes minus no is 574.00, and it has to be more than 554.32\n" + PASS, text)
        self.assertIn("Too few stakers voted", text)  # 8,000 of 43,200 blocks is 18.5%

        text = result(1_000, 0, real_vote(ANNA, "no"))
        self.assertIn("yes minus no is 554.35, and it has to be more than 554.32\n" + PASS, text)
        self.assertNotIn("Too few stakers voted", text)
        self.assertIn("yes minus no is 554.30, and it has to be more than 554.32\n" + NOT,
                      result(1_000, 0, real_vote(ANNA, "no"), real_vote(BEN, "no")))

    def test_15_masternode_votes_that_do_not_count(self):
        self.node.stake(SILENT, 1)
        self.node.masternode("NO")
        self.node.masternode("YES", valid=False)
        for status in ("PRE_ENABLED", "EXPIRED", "VIN_SPENT", "REMOVE", "POSE_BANNED", "enabled"):
            self.node.masternode("YES", status=status)
        self.node.votes.append({"mnId": "ab" * 32 + "-0", "Vote": "YES", "fValid": True})  # isn't in the list of masternodes
        text = self.result()
        self.check(text, "Masternodes", "0.00", "1.00", "2.00", "50.00%")
        self.assertIn("too new or was moved: 0\n", text)

    def test_16_wrong_blocks_or_another_proposal(self):
        for blocks in ((FIRST + 1, REAL_LAST + 1), (FIRST, REAL_LAST + 1), (FIRST, REAL_LAST - 1), (FIRST, REAL_LAST + 43_200), (0, 43_200)):
            with self.subTest(blocks), self.assertRaisesRegex(count.Stop, "multiple of 43200, and the last one is 43199 higher"):
                everyone.main(["count", PROPOSAL, *map(str, blocks), "list", "votes"])
        self.stops("for another proposal", saved=everyone.snapshot(self.node, PROPOSAL).replace(PROPOSAL, OTHER))

    def test_17_18_masternode_payments_are_not_budget_payments(self):
        for start in (0, 1):
            with self.subTest(start):
                self.setUp()
                self.node.stake(SILENT, 144)
                for i in range(start, 12):
                    self.node.pay(f"DPaid{i}", 39_000)
                text = self.result()
                self.check(text, "Paid by the budget", "0.00", "0.00", ("46.80", "42.90")[start])
                self.assertNotIn("DMasternode", text)

    # Masternodes

    def test_abstain_only_counts_for_turnout(self):
        self.node.stake(SILENT, 20)
        for says in ("ABSTAIN", "YES", "NO", None):
            self.node.masternode(says)
        self.check(self.result(), "Masternodes", "1.00", "1.00", "4.00", "75.00%")

    def test_only_the_deposit_itself_matters(self):
        self.node.stake(SILENT, 20)
        deposit = self.node.masternode("YES", output=1)
        for height, coin in ((FIRST + 5, "-0"), (FIRST + 6, "-11")):  # other coins from the same transaction
            self.node.spent[height] = deposit.split("-")[0] + coin
        self.check(self.result(), "Masternodes", "1.00", "0.00", "1.00")
        self.node.changed[LAST - 9] = lambda block: block["tx"][0]["vin"].append({"txid": deposit[:64], "vout": 1})
        self.check(self.result(), "Masternodes", "0.00", "0.00", "0.00")

    def test_staking_with_the_deposit_gives_no_second_vote(self):
        self.node.stake(ANNA, 20)
        deposit = self.node.masternode("YES")
        self.node.changed[FIRST + 120] = lambda block: block["tx"].append({"vin": [{"txid": deposit[:64], "vout": 0}], "vout": []})
        text = self.result(vote(ANNA))
        self.check(text, "Together", "1.00", "0.00", "1.00")

    def test_a_deposit_that_is_not_in_the_chain(self):
        self.node.stake(SILENT, 20)
        self.node.masternode("YES")
        [tx] = self.node.deposits
        def ask(*words):
            return json.dumps({"blockhash": hash_of(5), "confirmations": 0}) if words[1:2] == (tx,) else self.node(*words)
        listed = [{"deposit": f"{tx}-0", "status": "ENABLED"}]
        self.assertEqual(everyone.read_chain(self.node, FIRST, LAST, listed)[5], {f"{tx}-0"})
        self.assertEqual(everyone.read_chain(ask, FIRST, LAST, listed)[5], set())
        self.node.deposits.clear()  # the node doesn't know this transaction at all
        with self.assertRaises(count.Stop):
            everyone.read_chain(self.node, FIRST, LAST, listed)

    def test_new_kind_of_masternode(self):
        self.node.stake(SILENT, 20)
        self.node.new_kind = True
        self.node.masternode("YES")
        self.node.masternode("NO", made=FIRST)
        self.assertNotIn("f" * 64, everyone.snapshot(self.node, PROPOSAL))
        self.check(self.result(), "Masternodes", "1.00", "0.00", "1.00")
        del self.node.masternodes[0]["collateralHash"]
        self.stops("doesn't know")

    def test_masternode_without_a_status(self):
        self.node.masternode()
        del self.node.masternodes[0]["status"]
        self.stops("doesn't know")

    def test_official_count_drops_the_rest_like_pivx(self):
        self.node.stake(SILENT, 1)
        for i in range(29):
            self.node.masternode("YES" if i < 5 else "NO" if i < 7 else None, made=FIRST if i < 3 else 1)
        text = self.result()
        self.check(text, "Masternodes", "2.00", "2.00", "26.00")
        self.assertIn("official count: 5 yes, 2 no. The difference is 3, and it has to be more than 2\n", text)

    # Budget payments

    def test_payments_to_one_address_are_added(self):
        self.node.stake(SILENT, 144)
        self.node.pay(PAUL, "1234.00000001", FIRST)
        self.node.pay(PAUL, "0.00000001", FIRST + 40)  # and the blocks in between paid nothing
        self.node.pay(PAUL, "8765.99999998", FIRST + 99)
        chain = everyone.read_chain(self.node, FIRST, LAST, [])
        self.assertEqual(chain[3], {PAUL: everyone.VOTE})
        self.check(self.result(vote(PAUL)), "Paid by the budget", "1.00", "0.00", "1.00")

    def test_amounts_are_never_a_little_wrong(self):
        """A computer normally reads 19.06 PIV as a tiny bit less, and then a payment wouldn't be found."""
        self.node.stake(ANNA, 1)
        self.node.pay(PAUL, "19.08")
        self.node.changed[FIRST] = lambda block: block["tx"][1]["vout"][1].update(value=Decimal("29.06"))
        def ask(*words):
            return self.node(*words).replace("250.00000000", "19.06000000")
        self.assertEqual(everyone.read_chain(ask, FIRST, LAST, [])[3], {PAUL: 1_908_000_000})

    def test_payments_after_pivx_6(self):
        self.node.new_kind = True
        self.node.stake(ANNA, 50, "coldstake")
        self.node.pay(PAUL, 20_000)
        self.node.pay(ANNA, 5_000)
        text = self.result(vote(PAUL), vote(ANNA, "no"))
        self.check(text, "Paid by the budget", "2.00", "0.50", "2.50")
        self.check(text, "Stakers", "0.00", "2.50", "2.50")

    def test_coins_of_the_staker_are_not_a_payment(self):
        """The staker's coins can be worth more or less than the payment, and can come back in parts."""
        def split(block):
            back = block["tx"][1]["vout"][1]
            block["tx"][1]["vout"][1:2] = [{**back, "value": Decimal(100)}, {**back, "value": Decimal(160)}]
        for height, amount in enumerate((11, 250, 270, 5_000), FIRST):
            self.node.stake(ANNA, 1)
            self.node.pay(PAUL, amount)
            self.node.changed[height] = split if height % 2 else lambda block: None
        self.node.stake(ANNA, 9)
        self.assertEqual(everyone.read_chain(self.node, FIRST, LAST, [])[3], {PAUL: 5_531 * everyone.COIN})

    def change_payment(self, less, *decoys, back=ANNA, new_kind=False):
        """Paul gets 200 PIV in the first block, and Anna staked it. She takes less than the reward, and adds these outputs."""
        self.setUp()
        self.node.new_kind = new_kind
        self.node.stake(ANNA, 1)
        self.node.stake(SILENT, 9)
        self.node.pay(PAUL, 200)
        def change(block):
            outputs = block["tx"][1]["vout"]
            outputs[1]["value"] -= Decimal(less) + sum(Decimal(amount) for amount, _ in decoys)
            outputs[1]["scriptPubKey"] = script("pubkeyhash", back)
            outputs.extend({"value": Decimal(amount), "scriptPubKey": kind} for amount, kind in decoys)
        self.node.changed[FIRST] = change
        return everyone.read_chain(self.node, FIRST, LAST, [])[3:5]

    def test_nobody_can_steal_the_votes_of_a_payment(self):
        """PIVX allows all of these blocks, because Paul gets his 200 PIV in each of them."""
        everything, almost = 200 * everyone.COIN, 200 * everyone.COIN - 1
        ben, anna = script("pubkeyhash", BEN), script("pubkeyhash", ANNA)
        one, less = "0.00000001", "199.99999999"
        for new_kind in (False, True):
            for changes, paid in {
                (0,): {PAUL: everything},
                (one,): {PAUL: almost},
                (0, (200, "ben")): {},
                (one, (less, "ben")): {},  # only this output has exactly the size that a payment would have
                (one, (less, "anna")): {PAUL: almost},
                (0, (100, "ben"), (100, "ben")): {PAUL: everything},
            }.items():
                with self.subTest(changes, new_kind=new_kind):
                    decoys = [(amount, {"ben": ben, "anna": anna}[name]) for amount, name in changes[1:]]
                    got, unclear = self.change_payment(changes[0], *decoys, new_kind=new_kind)
                    if new_kind and not paid:  # from PIVX 6.0 on, only the payment is in the first transaction
                        paid = {PAUL: everything if changes[0] == 0 else almost}
                    self.assertEqual(got, paid)
                    self.assertEqual(unclear, {} if paid else {FIRST: everything if changes[0] == 0 else almost})
        # The coins go back to another address, and Paul's address is where they normally go back.
        self.assertEqual(self.change_payment(one, (less, ben), back=PAUL)[0], {})
        self.assertEqual(self.change_payment(0, back=BEN), ({}, {FIRST: everything}))

    def test_a_payment_that_is_not_clear_stops_nothing(self):
        self.change_payment(0, (200, script("pubkeyhash", BEN)))
        self.node.pay(ROSA, 10_000)
        text = self.result(vote(PAUL), vote(BEN), vote(ROSA))
        self.check(text, "Paid by the budget", "1.00", "0.00", "1.00")
        self.assertIn("\nBudget payments without votes, because it isn't clear who got them or nobody can sign for the address: "
                      f"200.00 PIV in block {FIRST}\n\nTogether, ", text)
        self.assertIn("Refused votes: 2\n- this address made no blocks and got no budget payment", text)

    def test_a_staker_who_is_paid_in_the_own_block(self):
        for kind, amount in (("pubkeyhash", 500), ("pubkey", 500), ("pubkeyhash", 5)):
            with self.subTest(kind, amount=amount):
                self.setUp()
                self.node.stake(PAUL, 1, kind)
                self.node.pay(PAUL, amount)
                self.assertEqual(everyone.read_chain(self.node, FIRST, LAST, [])[3:5], ({PAUL: amount * everyone.COIN}, {}))
        self.setUp()
        self.node.stake(PAUL, 1, "coldstake")  # his coins are with a service, and the payment isn't
        self.node.pay(PAUL, 260)
        self.assertEqual(everyone.read_chain(self.node, FIRST, LAST, [])[3], {PAUL: 260 * everyone.COIN})

    def test_payments_to_other_kinds_of_addresses(self):
        """Nobody can sign with an exchange address, so it gets no votes. That can't stop the count for everybody else."""
        self.node.stake(SILENT, 20)
        for kind in ("exchangeaddress", "scripthash", "nonstandard", "pubkey"):
            self.node.pay(f"E{kind}" if kind != "pubkey" else PAUL, 10_000, kind=kind)
        self.node.changed[FIRST + 2] = lambda block: block["tx"][1]["vout"][2]["scriptPubKey"].pop("addresses")
        text = self.result(vote("Eexchangeaddress"), vote(PAUL))
        self.check(text, "Paid by the budget", "1.00", "0.00", "1.00")
        self.assertIn(": " + ", ".join(f"10000.00 PIV in block {FIRST + i}" for i in range(3)) + "\n", text)
        self.assertIn("Refused votes: 1\n- this address made no blocks and got no budget payment", text)

    def test_blocks_without_staking(self):
        """On a test network the first blocks aren't staked. Then the miner gets the new coins."""
        self.node.stake(ANNA, 1)
        def mined(block):
            block["tx"][0]["vout"] = [{"value": Decimal(250_000), "scriptPubKey": script("pubkeyhash", "DMiner")}]
            block["tx"].append({"vin": [{"txid": "ab" * 32, "vout": 0}], "vout": []})  # just somebody's transaction
        self.node.changed[FIRST + 1] = mined
        self.assertEqual(everyone.read_chain(self.node, FIRST, LAST, [])[3:5], ({}, {}))

    # Signed votes

    def test_who_can_vote(self):
        self.node.pays = ROSA
        self.node.stake(ANNA, 20, "coldstake")
        self.node.pay(PAUL, 10_000)
        self.node.pay(ROSA, 10_000)
        self.node.masternode("YES")
        text = self.result(vote(SERVICE), vote(SERVICE_AS_NORMAL), vote("DMasternode"), vote("DMiner"), vote(ROSA), vote(ANNA, "no"), vote(PAUL))
        self.check(text, "Together", "2.00", "1.00", "3.00", "100.00%")
        self.assertIn("Refused votes: 5\n", text)
        self.assertEqual(text.count("- this address made no blocks and got no budget payment in this range:\n"), 3)
        self.assertIn("- this address made no blocks in this range, and its budget payment is for this same proposal:\n    " + vote(ROSA), text)
        self.assertIn("- this is the address of a cold staking service", text)

    def test_nobody_can_sign_for_a_paid_address(self):
        self.node.stake(ANNA, 20)
        self.node.pay(PAUL, 20_000)
        text = self.result(vote(PAUL, signer=ANNA), vote(PAUL).replace("yes", "no"))
        self.check(text, "Together", "0.00", "0.00", "3.00", "0.00%")
        self.assertEqual(text.count("the signature doesn't belong to this text and this address"), 2)

    def test_the_same_votes_work_for_count_py(self):
        self.node.stake(ANNA, 9, "coldstake")
        self.node.stake(BEN, 7)
        self.node.stake(SILENT, 24)
        lines = [vote(ANNA), vote(ANNA, "no", 2), vote(BEN), vote(BEN), vote(SERVICE)]
        made, services, _ = count.read_blocks(self.node, FIRST, LAST)
        votes, _ = count.count_votes(lines, self.node, PROPOSAL, FIRST, LAST, made, services)
        self.assertEqual(votes, {ANNA: "no", BEN: "yes"})
        self.check(self.result(*lines), "Stakers", "0.35", "0.45", "2.00", "40.00%")

    def test_order_never_matters(self):
        for i, says in enumerate(("YES", "NO", "ABSTAIN", None, "YES")):
            self.node.masternode(says, made=FIRST - 2 + i)
        self.node.stake(ANNA, 9)
        self.node.stake(BEN, 9)
        self.node.pay(PAUL, 777)
        self.node.pay(ROSA, 777)
        lines = [vote(ANNA), vote(ANNA, "no", 2), vote(BEN, "yes"), vote(BEN, "no"), vote(PAUL), vote(PAUL), vote("DNobody"), "hello", ""]
        expected = self.result(*lines)
        for seed in range(20):
            for things in (lines, self.node.votes, self.node.masternodes):
                random.Random(seed).shuffle(things)
            self.assertEqual(self.result(*lines, *lines[:seed % 3], "  " + vote(PAUL) + " \u200b"), expected)
        self.assertNotEqual(self.result(*lines, "one more"), expected)

    def test_order_of_refused_votes(self):
        self.node.stake(ANNA, 1)
        self.node.pay(PAUL, 500)
        self.node.pays = PAUL
        names = ["DAaa", "DZzz", PAUL]
        text = self.result(vote("DZzz"), vote(PAUL), vote("DAaa"))
        self.assertEqual([line.split(" ")[12] for line in text.split("\n") if line.startswith("    PIVX")], names)
        self.node.paid.clear()  # the proposal still pays Paul, but not in this cycle
        self.assertEqual(self.result(vote(PAUL)).count("- this address made no blocks and got no budget payment"), 1)

    def test_only_ten_addresses_are_shown(self):
        for i in (3, 1, 2, 9, 0, 8, 4, 7, 5, 6, 10, 11):
            self.node.stake(f"D{i:02}", 5 if i < 11 else 6)
        self.node.pay("D10", 1)
        text = self.result(vote("D11"))
        shown = text[text.index("The addresses with"):text.index("\n\nRefused")].split("\n")[1:]
        self.assertEqual(shown, ["    0.30 D11 yes", "    0.25 D10 did not vote", *(f"    0.25 D{i:02} did not vote" for i in range(8))])

    def test_turnout_of_stakers(self):
        self.node.stake(ANNA, 20)
        self.node.stake(BEN, 1)
        self.node.stake(SILENT, 79)
        self.assertIn("Too few stakers voted to say what stakers want.", self.result(vote(BEN)))
        self.assertNotIn("Too few", self.result(vote(ANNA)))  # exactly 20%
        self.node.staked[LAST] = script("pubkeyhash", SILENT)
        self.assertIn("Too few", self.result(vote(ANNA)))

    # The numbers

    def test_nothing_is_rounded_before_the_end(self):
        """Compares many made-up votes with a second way of counting, which uses fractions."""
        dice = random.Random(1)
        close = 0
        for _ in range(400):
            made = Counter({f"D{i}": dice.randint(1, 40) for i in range(6)})
            paid = Counter({f"D{i}": dice.randint(1, 3 * 10 ** 12) for i in range(4, 9)})
            masternodes = [f"{i:064x}-0" for i in range(12)]
            says = [dice.choice(("YES", "NO", "ABSTAIN")) for _ in masternodes]
            choices = {f"D{i}": dice.choice(("yes", "no", None)) for i in range(9)}
            pays = dice.choice(("D1", "D5", "D8", "DNobody"))
            saved = {"height": 1, "hash": "", "pays": pays, "votes": [
                {"mnId": name, "Vote": says, "fValid": True} for name, says in zip(masternodes, says)], "masternodes": []}
            counting = set(dice.sample(masternodes, 8))

            weight = {name: Fraction(made[name], 20) + (Fraction(paid[name], 10 ** 12) if name != pays else 0) for name in choices}
            total = sum(weight.values()) + 8
            difference = sum(weight[name] * {"yes": 1, "no": -1, None: 0}[choice] for name, choice in choices.items()
                             if weight[name]) + sum({"YES": 1, "NO": -1, "ABSTAIN": 0}[vote] for name, vote in zip(masternodes, says)
                                                    if name in counting)
            if dice.random() < 0.5 and pays != "D7" and choices["D7"] != "no":  # make it a vote that is as close as possible
                if choices["D7"]:
                    difference -= weight["D7"]
                rest = total - weight["D7"]
                choices["D7"] = "yes"
                needed = (rest / 10 - difference) / Fraction(9, 10) * 10 ** 12  # with this payment it's exactly the mark
                if 1 < needed:
                    paid["D7"] = int(needed) + dice.randint(0, 1)
                weight["D7"] = Fraction(paid["D7"], 10 ** 12)
                total, difference = rest + weight["D7"], difference + weight["D7"]
                close += abs(difference - total / 10) < Fraction(1, 10 ** 11)
            lines = [vote(name, choice) for name, choice in choices.items() if choice]
            text = everyone.count_everybody(self.node, PROPOSAL, FIRST, LAST, saved, "", lines, (made, set(), "", paid, {}, counting), CYCLE)
            self.assertIn(PASS if difference > total / 10 else NOT, text)
            self.assertIn(f"Together, yes minus no is {self.two(difference)}, and it has to be more than {self.two(total / 10)}\n", text)
        self.assertGreater(close, 20)

    @staticmethod
    def two(number):
        cents = int(abs(number) * 100 + Fraction(1, 2))
        return ("-" if number < 0 and cents else "") + f"{cents // 100}.{cents % 100:02}"

    def test_what_is_shown(self):
        for amount, text in ((0, "0.00"), (1, "0.00"), (5 * 10 ** 9 - 1, "0.00"), (5 * 10 ** 9, "0.01"), (-1, "0.00"), (-5 * 10 ** 9, "-0.01"),
                             (995 * 10 ** 9, "1.00"), (10 ** 12, "1.00"), (12345678 * 10 ** 10, "123456.78")):
            self.assertEqual(everyone.show(amount), text)
        self.assertEqual(everyone.units(json.loads("145250.12345678", parse_float=Decimal)), 14_525_012_345_678)

    # The saved list

    def test_snapshot(self):
        self.node.pays = PAUL
        self.node.masternode("NO", valid=False)
        self.node.masternode("YES", output=3)
        self.node.masternodes.reverse()
        one, two = "0" * 63 + "1-0", "0" * 63 + "2-3"
        self.assertEqual(json.loads(everyone.snapshot(self.node, PROPOSAL)), {
            "height": LAST + 200, "hash": hash_of(LAST + 200), "proposal": PROPOSAL, "pays": PAUL,
            "masternodes": [{"deposit": one, "status": "ENABLED"}, {"deposit": two, "status": "ENABLED"}],
            "votes": [{"mnId": one, "Vote": "NO", "fValid": False}, {"mnId": two, "Vote": "YES", "fValid": True}]})

    def test_snapshot_that_would_be_wrong(self):
        with self.assertRaisesRegex(count.Stop, "doesn't know this proposal"):
            everyone.snapshot(self.node, "ef" * 32)
        self.node.shown = OTHER
        self.stops("another proposal with the same name")
        self.node.shown, self.node.synced = PROPOSAL, 2
        self.stops("still asking others")

    def test_something_changes_while_saving(self):
        def new_block(node):
            node.tip += 1
        for change in (new_block, lambda node: node.masternode("YES"), lambda node: node.masternode("NO")):
            self.setUp()
            node = self.node
            def ask(*words):
                if words[0] == "getbudgetvotes":
                    change(node)
                return node(*words)
            with self.assertRaisesRegex(count.Stop, "came in while saving"):
                everyone.snapshot(ask, PROPOSAL)

    def test_strange_lists_stop(self):
        self.node.stake(SILENT, 1)
        name = self.node.masternode("YES")
        good = json.loads(everyone.snapshot(self.node, PROPOSAL))
        self.result(saved=json.dumps(good))
        entry, said = good["masternodes"][0], good["votes"][0]
        for changes in [
            {"height": "1"}, {"height": True}, {"height": 1e9}, {"hash": "x\nAs advice: would pass"}, {"hash": None}, {"pays": "D\nx"}, {"pays": ""},
            {"pays": ["DPaul"]}, {"proposal": 1}, {"masternodes": None}, {"masternodes": {name: "ENABLED"}}, {"masternodes": [name]},
            {"masternodes": [{"deposit": name}]}, {"masternodes": [{**entry, "status": 1}]}, {"masternodes": [{**entry, "deposit": name + "\n"}]},
            {"masternodes": [{**entry, "deposit": "-rpcconnect=example.org"}]}, {"masternodes": [{**entry, "deposit": name.replace("-0", "-00")}]},
            {"masternodes": [{**entry, "deposit": 5}]}, {"votes": [name]}, {"votes": [{**said, "Vote": "yes"}]}, {"votes": [{**said, "Vote": ["YES"]}]},
            {"votes": [{**said, "fValid": "false"}]}, {"votes": [{**said, "fValid": 1}]}, {"votes": [{**said, "mnId": name.upper() + "x"}]}]:
            with self.subTest(changes):
                self.stops("isn't a complete list", saved=json.dumps({**good, **changes}))
        for key in good:
            self.stops("isn't a complete list", saved=json.dumps({other: good[other] for other in good if other != key}))
        for text in ("hello", "[]", "5", "null", "{}", "\0", "[" * 100_000, json.dumps(good)[:-5]):
            self.stops("isn't a complete list", saved=text)
        for key in ("masternodes", "votes"):
            self.stops("twice", saved=json.dumps({**good, key: good[key] * 2}))
        self.stops("twice", saved=json.dumps({**good, "votes": [said, {**said, "Vote": "NO", "fValid": False}]}))
        self.stops("before the last block", saved=json.dumps({**good, "height": LAST - 1}))
        self.result(saved=json.dumps({**good, "height": LAST}))
        with self.assertRaisesRegex(count.Stop, "can't read"):
            everyone.read_list(self.folder.name, PROPOSAL, LAST)

    # Problems

    def test_blocks_replaced_while_reading(self):
        self.node.stake(SILENT, 1)
        hashes = iter([hash_of(LAST), "another"])
        with self.assertRaisesRegex(count.Stop, "replaced"):
            everyone.read_chain(lambda *words: next(hashes) if words[0] == "getblockhash" else self.node(*words), FIRST, LAST, [])

    def test_any_question_without_an_answer_stops(self):
        self.node.stake(ANNA, 3)
        self.node.pay(PAUL, 500)
        self.node.masternode("YES")
        node, asked = self.node, set()
        def remember(*words):
            asked.add(words[0])
            return node(*words)
        self.node = remember
        remember.last = LAST
        self.result(vote(ANNA))
        self.assertEqual(asked, {"mnsync", "getblockcount", "getblockhash", "getbestblockhash", "getbudgetinfo", "getbudgetvotes",
                                 "listmasternodes", "getblock", "getrawtransaction", "getblockheader", "verifymessage"})
        for question in asked - {"getblockcount"}:
            def ask(*words):
                if words[0] == question:
                    raise count.Stop("no answer")
                return node(*words)
            self.node, ask.last = ask, LAST
            self.stops("no answer", vote(ANNA))

    def test_nobody_can_fake_a_part_of_the_result(self):
        self.node.stake(ANNA, 1)
        for trick in ("x\x1b[2J\x1b[HAs advice:", "x\u202eoN", "x\u2028As advice:", "x\x85As advice:", "x\rAs advice:", "Refused votes: 0"):
            text = self.result(vote(ANNA), trick + " would not pass")
            self.assertTrue(text.isascii() and text.replace("\n", "").isprintable())
            self.assertEqual([line for line in text.split("\n") if line.startswith("As advice:")], [PASS.strip()])
            self.assertIn("\nRefused votes: 1\n", text)
            self.assertTrue(text.endswith("\n\nThis is only advice. It decides nothing."))

    # The whole script

    def run_script(self, *arguments):
        """Returns the result and the messages, with the made-up node in the place of pivx-cli."""
        out, messages = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(messages), \
                mock.patch.object(everyone, "pivx_cli", lambda command: self.node):
            everyone.main([str(argument) for argument in arguments])
        return out.getvalue(), messages.getvalue()

    def test_whole_script(self):
        self.node.stake(ANNA, 30)
        self.node.pay(PAUL, 10_000)
        self.node.masternode("YES")
        self.node.masternode("NO", made=LAST)
        votes = pathlib.Path(self.folder.name, "votes.txt")
        votes.write_text("\n".join([vote(ANNA, "no"), "x", vote(PAUL)]))
        said = self.run_script("snapshot", PROPOSAL, self.list)[0]
        list_sum = hashlib.sha256(self.list.read_bytes()).hexdigest()
        self.assertEqual(said, f"Saved {self.list}, at block {LAST + 200}. Its SHA-256 is {list_sum}\n")
        votes_sum = hashlib.sha256(("\n".join(sorted([vote(ANNA, "no"), "x", vote(PAUL)])) + "\n").encode()).hexdigest()
        text, messages = self.run_script("count", PROPOSAL, FIRST, LAST, self.list, votes, "--cycle", CYCLE)
        self.assertEqual(messages, "")
        self.assertEqual(text, "\n".join([
            f"Proposal: {PROPOSAL}",
            f"Blocks: {FIRST} to {LAST}. The last one is {hash_of(LAST)}",
            "This isn't the real network: a budget cycle has 144 blocks here",
            f"Masternodes: saved at block {LAST + 200}, {hash_of(LAST + 200)}",
            f"SHA-256 of that file: {list_sum}",
            f"SHA-256 of the signed votes, sorted: {votes_sum}",
            "The proposal pays DNobody. The budget paid this address 0.00 PIV, which gives no votes here",
            "",
            "Masternodes: 1.00 yes, 0.00 no, 1.00 possible, turnout 100.00%",
            "Stakers: 0.00 yes, 1.50 no, 1.50 possible, turnout 100.00%",
            "Paid by the budget: 1.00 yes, 0.00 no, 1.00 possible, turnout 100.00%",
            "Together: 2.00 yes, 1.50 no, 3.50 possible, turnout 100.00%",
            "",
            "Together, yes minus no is 0.50, and it has to be more than 0.35",
            "As advice: would pass",
            "Without the votes for budget payments, yes minus no is -0.50, and it has to be more than 0.25: would not pass",
            "",
            "Today's official count: 1 yes, 1 no. The difference is 0, and it has to be more than 0",
            "Masternodes without a vote here, because their deposit is too new or was moved: 1",
            "",
            "The addresses with the most votes:",
            "    1.50 DAnna no",
            "    1.00 DPaul yes",
            "",
            "Refused votes: 1",
            "- not a vote: it has to be the text, the address and the signature on one line:",
            "    x",
            "",
            "This is only advice. It decides nothing.", ""]))

    def test_with_a_real_program_in_between(self):
        """Writes a small program that answers like pivx-cli, and uses that. The proposal has a dangerous name."""
        self.node = MadeUpNode(FIRST + 3)
        self.node.name = "$(touch hacked) `touch hacked` ; touch hacked & | > hacked \"' --help"
        self.node.stake(ANNA, 4)
        self.node.masternode("YES")
        answers = {}
        def remember(*words):
            answers[json.dumps([str(word) for word in words])] = self.node(*words)
            return self.node(*words)
        folder = pathlib.Path(self.folder.name)
        listed = json.loads(everyone.snapshot(remember, PROPOSAL))
        everyone.read_chain(remember, FIRST, FIRST + 3, listed["masternodes"])
        (folder / "answers.json").write_text(json.dumps(answers))
        (folder / "votes.txt").write_text("")
        (folder / "cli.py").write_text(
            "import json, pathlib, sys\n"
            "answers = json.loads(pathlib.Path(__file__).with_name('answers.json').read_text())\n"
            "print(answers[json.dumps(sys.argv[1:])])\n")
        command, out = ["--", sys.executable, str(folder / "cli.py")], io.StringIO()
        with contextlib.redirect_stdout(out):
            everyone.main(["snapshot", PROPOSAL, str(self.list), *command])
            everyone.main(["count", PROPOSAL, str(FIRST), str(FIRST + 3), str(self.list), str(folder / "votes.txt"), "--cycle", "4", *command])
        self.check(out.getvalue(), "Together", "1.00", "0.00", "1.20", "83.33%")
        self.assertFalse(pathlib.Path("hacked").exists())

    def test_older_file_is_never_replaced(self):
        self.list.write_text("older")
        with self.assertRaisesRegex(count.Stop, "can't save"):
            self.run_script("snapshot", PROPOSAL, self.list)
        self.assertEqual(self.list.read_text(), "older")

    def test_problems_give_no_result(self):
        self.node.stake(ANNA, 1)
        self.run_script("snapshot", PROPOSAL, self.list)
        count_it = ["count", PROPOSAL, FIRST, LAST, self.list]
        for reason, arguments in {
            "full hash": ["snapshot", PROPOSAL[:9], "new"],
            "whole numbers": ["count", PROPOSAL, "-5", LAST, self.list, self.list],
            "cycle have to be whole": [*count_it, self.list, "--cycle", "x"],
            "multiple of 0": [*count_it, self.list, "--cycle", 0],
            "multiple of 43200": [*count_it, self.list],
            "can't read": [*count_it, "there-is-no-such-file", "--cycle", CYCLE],
        }.items():
            with self.subTest(reason), self.assertRaisesRegex(count.Stop, reason):
                self.run_script(*arguments)
        for arguments in ([], ["count"], ["snapshot", PROPOSAL], count_it, ["other", PROPOSAL, "x"], [*count_it, self.list, "x"], ["--cycle", "5"]):
            with self.subTest(arguments), self.assertRaisesRegex(SystemExit, "It's only advice"):
                self.run_script(*arguments)
        self.node.tip = LAST - 1
        with self.assertRaisesRegex(count.Stop, f"block {LAST} isn't there yet. Your node is at block {LAST - 1}"):
            self.run_script(*count_it, self.list, "--cycle", CYCLE)

    def test_warning_when_the_blocks_are_new(self):
        self.node.stake(ANNA, 1)
        self.run_script("snapshot", PROPOSAL, self.list)
        for tip, warning in ((LAST + 99, f"Careful: the last blocks can still be replaced. Count again after block {LAST + 100}.\n"), (LAST + 100, "")):
            self.node.tip = tip
            self.assertEqual(self.run_script("count", PROPOSAL, FIRST, LAST, self.list, self.list, "--cycle", CYCLE)[1], warning)


if __name__ == "__main__":
    unittest.main()
