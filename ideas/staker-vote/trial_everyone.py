#!/usr/bin/env python3
"""A trial of the vote for everybody with real PIVX nodes, in PIVX's private test mode (regtest).

It uses PIVX's own test framework and trial.py. So copy this file, trial.py, count.py and everyone.py to test/functional
in PIVX's code, and start it there. A budget cycle has 144 blocks in this mode, and a masternode's deposit is 100 PIV.
  node 0 stakes its own coins, owns the three masternodes and makes the three proposals
  node 1 is a cold staking service, and runs masternode "one"
  node 2 is Anna. She stakes some coins herself and some with the service. It also runs masternode "two"
  node 3 is Ben, the same. It also has the addresses of Paul and Rosa, and runs masternode "new"
The budget pays Paul, Anna and Rosa, and then everybody votes on Paul's proposal for a second month.
The test writes down whose coins made each block, what the budget paid and which masternodes are old enough. everyone.py
only asks a node. Both have to give exactly the same result.
"""
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP

from trial import ANNA, BEN, SERVICE, STAKER, StakerVoteTrial  # has to come first: PIVX's test files only load in this order
from test_framework.authproxy import JSONRPCException
from test_framework.util import assert_equal, p2p_port, wait_until

CYCLE = 144


def decimals(number):
    """Two decimals. This test counts with Decimal, and everyone.py with whole numbers."""
    return f"{Decimal(number).quantize(Decimal('0.01'), ROUND_HALF_UP) + 0:.2f}"


class EveryoneVoteTrial(StakerVoteTrial):

    def set_test_params(self):
        super().set_test_params()
        # From block 251 on, a block has 10 new PIV like on the real network. PIVX's own tests for the budget do this too.
        self.extra_args = [["-nuparams=v5_shield:201", "-nuparams=PIVX_v5.5:250", "-whitelist=127.0.0.1"] for _ in range(self.num_nodes)]
        # This key only works in the private test mode. It's published in PIVX's code, for tests like this one.
        self.extra_args[STAKER].append("-sporkkey=932HEevBSujW2ud7RfB1YF91AFygbBRQj3de3LyaCRqNzKKgWXi")

    # Making blocks

    def ping(self):
        """In this test mode, a masternode is gone if it doesn't say every 12 minutes that it's still there."""
        for node in self.nodes[1:]:
            try:
                node.mnping()
            except JSONRPCException:
                pass  # this node doesn't run a masternode yet

    def stake(self, who, blocks=1):
        """Makes staked blocks, and writes down whose coins made each of them. The wallet knows whose coins it stakes."""
        node = self.nodes[who]
        for number in range(1, blocks + 1):
            if who == SERVICE:
                owners = {(coin["txid"], coin["txidn"]): coin["coin-owner"] for coin in node.listcoldutxos()}
            else:
                owners = {(coin["txid"], coin["vout"]): coin["address"] for coin in node.listunspent()}
                self.wallet_of.update(dict.fromkeys(owners.values(), who))
            self.mocktime = self.generate_pos(who, self.mocktime)
            [coin] = node.getblock(node.getbestblockhash(), 2)["tx"][1]["vin"]
            self.made_by[node.getblockcount()] = owners[coin["txid"], coin["vout"]]
            if number % 4 == 0 or number == blocks:
                self.sync_blocks(wait=0.2)
                for other in self.nodes:
                    other.syncwithvalidationinterfacequeue()  # the wallets know about these blocks too
                self.ping()

    def stake_and_sync(self, node_id, num_blocks):
        self.stake(node_id, num_blocks)  # PIVX's framework uses this when it makes a deposit

    # Masternodes and the budget

    def wait_until_mnsync_finished(self):
        """The masternode sync waits for time to pass. PIVX's own version of this moves the made-up clock on by only
        2 seconds at a time, and gives up too soon for four nodes that already have blocks."""
        for _ in range(50):
            state = [node.mnsync("status")["RequestedMasternodeAssets"] for node in self.nodes]
            if state == [999] * self.num_nodes:
                return
            self.advance_mocktime(10)
            time.sleep(2)
        raise AssertionError(f"the masternode sync didn't finish: {state}")

    def start_masternode(self, name, where):
        """Node 0 makes a deposit, and another node runs the masternode. Returns the deposit."""
        self.log.info("Starting masternode %s", name)
        owner = self.nodes[STAKER]
        key = owner.createmasternodekey()
        deposit = self.setupMasternode(owner, owner, name, os.path.join(owner.datadir, "regtest"), where, key)
        self.stake(STAKER)
        self.advance_mocktime(10)
        self.nodes[where].initmasternode(key, f"127.0.0.1:{p2p_port(where)}")
        self.stake(STAKER)
        self.wait_until_mnsync_finished()
        self.controller_start_masternode(owner, name)
        self.wait_until_mn_preenabled(deposit.hash, 40)
        self.advance_mocktime(30)
        self.ping()
        self.stake(STAKER)
        self.advance_mocktime(30)
        self.ping()
        self.wait_until_mn_enabled(deposit.hash, 120, self.nodes[1:])
        return f"{deposit.hash}-{deposit.n}"

    def masternode_vote(self, name, proposal, choice):
        answer = self.nodes[STAKER].mnbudgetvote("alias", proposal, choice, name)
        assert_equal(answer["detail"][0]["result"], "success")

    def everywhere(self, check):
        """Waits until this is true for all nodes."""
        wait_until(lambda: all(check(node) for node in self.nodes), timeout=60)

    def get_paid(self, payments):
        """Makes a proposal for each payment, and makes sure that they are paid at the start of the next cycle."""
        node = self.nodes[STAKER]
        self.log.info("Three proposals")
        ideas = {name: (name, f"https://example.org/{name}", 2, self.first, address, amount) for name, (address, amount) in payments.items()}
        fees = {name: node.preparebudget(*idea) for name, idea in ideas.items()}
        self.stake(STAKER, 3)
        proposals = {name: node.submitbudget(*idea, fees[name]) for name, idea in ideas.items()}
        self.everywhere(lambda node: len(node.getbudgetinfo()) == 3)
        self.stake(STAKER, 7)  # a proposal has to be five minutes old
        for name, proposal in proposals.items():
            self.masternode_vote("one", proposal, "yes")
            if name != "paul":
                self.masternode_vote("two", proposal, "yes")
        self.everywhere(lambda node: len(node.getbudgetprojection()) == 3)

        self.log.info("The masternodes agree on the whole budget. That's only possible in the last 8 blocks before the payments")
        self.stake(ANNA, 6)
        self.stake(BEN, self.first - 8 - node.getblockcount())
        assert node.mnfinalbudgetsuggest() is not None  # pays a fee, which has to be in the chain first
        self.sync_mempools()
        self.stake(STAKER, 4)
        budget = node.mnfinalbudgetsuggest()
        assert budget is not None
        self.everywhere(lambda node: len(node.mnfinalbudget("show")) == 1)
        node.mnfinalbudget("vote-many", budget)
        self.everywhere(lambda node: [final["VoteCount"] for final in node.mnfinalbudget("show").values()] == [2])
        self.stake(STAKER, self.first - 1 - node.getblockcount())
        return proposals

    # Counting

    def everyone(self, who, *arguments):
        """Runs everyone.py, like anybody could."""
        script = os.path.join(os.path.dirname(os.path.realpath(__file__)), "everyone.py")
        answer = subprocess.run(
            [sys.executable, script, *map(str, arguments), "--", os.getenv("BITCOINCLI", "pivx-cli"), "-datadir=" + self.nodes[who].datadir],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        assert answer.returncode == 0, answer.stderr
        return answer.stdout

    def snapshot(self, who, proposal):
        path = os.path.join(self.options.tmpdir, f"masternodes{who}.json")
        self.everyone(who, "snapshot", proposal, path)
        return path

    def expected(self, proposal, own, own_payment, saved_at, path, lines, votes, refused, paid, masternodes, enabled):
        """The whole result, only from what this test wrote down itself."""
        made = Counter(self.made_by[height] for height in range(self.first, self.last + 1))
        power = {"Masternodes": {name: Decimal(1) for name in masternodes},
                 "Stakers": {address: Decimal(blocks) / 20 for address, blocks in made.items()},
                 "Paid by the budget": {address: amount / 10_000 for address, amount in paid.items()}}
        rows = {}
        for group, voters in power.items():
            said = masternodes if group == "Masternodes" else votes
            rows[group] = [sum(voters[name] for name in voters if said.get(name) == choice) for choice in ("yes", "no")] + [sum(voters.values())]
        rows["Together"] = [sum(column) for column in zip(*rows.values())]
        with open(path, "rb") as file:
            list_sum = hashlib.sha256(file.read()).hexdigest()
        votes_sum = hashlib.sha256("".join(sorted(line + "\n" for line in lines)).encode()).hexdigest()

        def verdict(yes, no, possible):
            advice = "would pass" if yes - no > possible / 10 else "would not pass"
            return f"yes minus no is {decimals(yes - no)}, and it has to be more than {decimals(possible / 10)}", advice

        together, advice = verdict(*rows["Together"])
        unpaid, unpaid_advice = verdict(*[a - b for a, b in zip(rows["Together"], rows["Paid by the budget"])])
        says = Counter(enabled.values())
        out = [f"Proposal: {proposal}",
               f"Blocks: {self.first} to {self.last}. The last one is {self.nodes[STAKER].getblockhash(self.last)}",
               f"This isn't the real network: a budget cycle has {CYCLE} blocks here",
               f"Masternodes: saved at block {saved_at}, {self.nodes[STAKER].getblockhash(saved_at)}",
               f"SHA-256 of that file: {list_sum}",
               f"SHA-256 of the signed votes, sorted: {votes_sum}",
               f"The proposal pays {own}. The budget paid this address {decimals(own_payment)} PIV, which gives no votes here", ""]
        for group, (yes, no, possible) in rows.items():
            out.append(f"{group}: {decimals(yes)} yes, {decimals(no)} no, {decimals(possible)} possible, turnout {decimals(100 * (yes + no) / possible)}%")
        out += ["", f"Together, {together}", f"As advice: {advice}", f"Without the votes for budget payments, {unpaid}: {unpaid_advice}", "",
                f"Today's official count: {says['yes']} yes, {says['no']} no. The difference is {says['yes'] - says['no']}, "
                f"and it has to be more than {len(enabled) // 10}",
                f"Masternodes without a vote here, because their deposit is too new or was moved: {len(enabled) - len(masternodes)}", "",
                "The addresses with the most votes:"]
        everybody = {address: power["Stakers"].get(address, 0) + power["Paid by the budget"].get(address, 0) for address in {*made, *paid}}
        for address in sorted(everybody, key=lambda address: (-everybody[address], address))[:10]:
            out.append(f"{decimals(everybody[address]):>8} {address} {votes.get(address, 'did not vote')}")
        out += ["", f"Refused votes: {len(refused)}"]
        for reason, line in sorted(refused):
            out += [f"- {reason}:", f"    {line}"]
        return "\n".join([*out, "", "This is only advice. It decides nothing.", ""])

    def run_test(self):
        nodes = self.nodes
        self.owner_of = {}   # trial.py uses this for the coins that Anna and Ben delegate
        self.made_by = {}    # the owner of the coins that made each block
        self.wallet_of = {}  # the node that can sign for an address

        self.log.info("Mining the last blocks before staking starts")
        for _ in range(50):
            self.mocktime = self.generate_pow(STAKER, self.mocktime)
        self.sync_blocks()
        assert_equal(nodes[STAKER].getblockcount(), 250)
        self.first = nodes[STAKER].getnextsuperblock()
        self.last = self.first + CYCLE - 1
        assert_equal(self.first, 288)

        self.log.info("Anna and Ben let the service stake some of their coins")
        own_coins = [{"txid": coin["txid"], "vout": coin["vout"]} for coin in nodes[SERVICE].listunspent()]
        assert nodes[SERVICE].lockunspent(False, True, own_coins)  # the service only stakes for others
        self.service = nodes[SERVICE].getnewstakingaddress()
        anna, ben = self.delegate(ANNA, 12), self.delegate(BEN, 8)
        self.sync_mempools()

        first = self.start_masternode("one", SERVICE)
        second = self.start_masternode("two", ANNA)
        for spork in ("SPORK_8_MASTERNODE_PAYMENT_ENFORCEMENT", "SPORK_9_MASTERNODE_BUDGET_ENFORCEMENT", "SPORK_13_ENABLE_SUPERBLOCKS"):
            self.activate_spork(STAKER, spork)
            wait_until(lambda: all(self.is_spork_active(i, spork) for i in range(self.num_nodes)), timeout=60)

        paul, rosa = nodes[BEN].getnewaddress(), nodes[BEN].getnewaddress()
        self.wallet_of.update({anna: ANNA, ben: BEN, paul: BEN, rosa: BEN})
        payments = {"paul": (paul, Decimal("300")), "anna": (anna, Decimal("123.45678901")), "rosa": (rosa, Decimal("250.5"))}
        proposal = self.get_paid(payments)["paul"]

        self.log.info("The cycle that counts starts, and the budget pays")
        self.stake(STAKER, 3)
        for address, amount in (payments["paul"], payments["rosa"]):
            assert_equal(nodes[BEN].listreceivedbyaddress(0, False, False, address)[0]["amount"], amount)

        self.log.info("Masternode two votes no, and a new masternode votes yes. Its deposit is too new")
        self.masternode_vote("two", proposal, "no")
        new = self.start_masternode("new", BEN)
        self.masternode_vote("new", proposal, "yes")

        self.log.info("Everybody stakes, until the cycle is over")
        while nodes[STAKER].getblockcount() < self.last:
            # Coins from the budget can stake after 100 blocks. Paul and Rosa shouldn't make blocks, so Ben stops before that.
            third = BEN if nodes[STAKER].getblockcount() < self.first + 90 else STAKER
            for who, blocks in ((SERVICE, 1), (ANNA, 1), (third, 1), (STAKER, 5)):
                self.stake(who, min(blocks, self.last - nodes[STAKER].getblockcount()))
        self.stake(STAKER, 5)

        self.log.info("Two people save the masternodes at the same block, and get the same file")
        self.wait_until_mnsync_finished()  # a node starts this again when the made-up clock jumps by an hour
        self.everywhere(lambda node: len(node.getbudgetvotes("paul")) == 3)
        saved_at = nodes[STAKER].getblockcount()
        path = self.snapshot(STAKER, proposal)
        with open(path, "rb") as mine, open(self.snapshot(BEN, proposal), "rb") as other:
            text = mine.read()
            assert_equal(text, other.read())
        assert_equal({entry["deposit"]: entry["status"] for entry in json.loads(text)["masternodes"]},
                     dict.fromkeys((first, second, new), "ENABLED"))

        self.log.info("Everybody votes")
        made = {self.made_by[height] for height in range(self.first, self.last + 1)}
        assert anna in made and ben in made and paul not in made and rosa not in made
        votes = {address: "yes" if i % 3 else "no" for i, address in enumerate(sorted(made)) if i % 4}
        votes.update({anna: "yes", ben: "no", rosa: "no"})
        refused = [
            ("this address made no blocks in this range, and its budget payment is for this same proposal",
             self.vote(BEN, paul, proposal=proposal)),
            ("this address made no blocks and got no budget payment in this range",
             self.vote(STAKER, nodes[STAKER].getnewaddress(), proposal=proposal)),
            ("this is the address of a cold staking service, and only the owner of the coins can vote",
             self.vote(SERVICE, self.service, proposal=proposal)),
            ("the signature doesn't belong to this text and this address",
             self.vote(ANNA, rosa, "yes", 9, proposal=proposal, signer=anna)),
            ("this address also sent a newer vote", self.vote(ANNA, anna, "no", proposal=proposal)),
        ]
        lines = [self.vote(self.wallet_of[address], address, choice, 2, proposal=proposal) for address, choice in votes.items()]
        lines += [line for _, line in refused]
        expected = self.expected(
            proposal, paul, payments["paul"][1], saved_at, path, lines, votes, refused,
            paid={anna: payments["anna"][1], rosa: payments["rosa"][1]},
            masternodes={first: "yes", second: "no"}, enabled={first: "yes", second: "no", new: "yes"})

        votes_file = os.path.join(self.options.tmpdir, "votes.txt")
        for who in (STAKER, BEN):
            with open(votes_file, "w", encoding="utf8") as file:
                file.write("\n".join(lines))
            text = self.everyone(who, "count", proposal, self.first, self.last, path, votes_file, "--cycle", CYCLE)
            if who == STAKER:
                self.log.info("The result of everyone.py:\n%s", text)
            assert_equal(text, expected)
            random.shuffle(lines)
        self.log.info("Another node, with the votes in another order, gave the same result")


if __name__ == "__main__":
    EveryoneVoteTrial().main()
