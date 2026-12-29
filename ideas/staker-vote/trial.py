#!/usr/bin/env python3
"""A trial of the staker vote with real PIVX nodes, in PIVX's private test mode (regtest).

It uses PIVX's own test framework, so copy this file and count.py to test/functional in PIVX's code, and start it there.
  node 0 stakes its own coins, from many addresses
  node 1 is a cold staking service
  nodes 2 and 3 are owners, who let the service stake their coins
The test writes down whose coins it was for every block, by looking at which coins were staked. count.py looks at where
the coins went, and asks the node. Both have to give exactly the same result.
"""
import os
import random
import subprocess
import sys

from test_framework.test_framework import PivxTestFramework
from test_framework.util import assert_equal, assert_greater_than

STAKER, SERVICE, ANNA, BEN = range(4)
PROPOSAL, OTHER_PROPOSAL = "ab" * 32, "cd" * 32


class StakerVoteTrial(PivxTestFramework):

    def set_test_params(self):
        self.num_nodes = 4
        # The same options as PIVX's own test for cold staking, mining_pos_coldStaking.py.
        self.extra_args = [["-nuparams=v5_shield:201", "-whitelist=127.0.0.1"]] * self.num_nodes

    def setup_chain(self):
        super().setup_chain()  # when this has to make the first 200 blocks, it ends with the made-up clock turned off
        self.enable_mocktime()

    def stake(self, who, blocks=1):
        """Makes staked blocks, and writes down whose coins made each of them."""
        node = self.nodes[who]
        for _ in range(blocks):
            for coin in self.nodes[STAKER].listunspent():
                self.owner_of.setdefault(coin["txid"], coin["address"])
            self.mocktime = self.generate_pos(who, self.mocktime)
            coinstake = node.getblock(node.getbestblockhash(), 2)["tx"][1]
            owner = self.owner_of[coinstake["vin"][0]["txid"]]
            self.owner_of[coinstake["txid"]] = owner
            self.made_by[node.getblockcount()] = owner
        self.sync_blocks()
        for node in self.nodes:
            node.syncwithvalidationinterfacequeue()  # the wallets know about these blocks too

    def delegate(self, who, coins):
        """An owner lets the service stake some coins. Returns the owner's address."""
        owner = self.nodes[who].getnewaddress()
        for _ in range(coins):
            sent = self.nodes[who].delegatestake(self.service, 249, owner)
            assert_equal((sent["owner_address"], sent["staker_address"]), (owner, self.service))
            self.owner_of[sent["txid"]] = owner
        assert self.nodes[SERVICE].delegatoradd(owner)
        return owner

    def vote(self, who, address, choice="yes", number=1, proposal=PROPOSAL, first=None, signer=None):
        """A line for the file with votes. It has a real signature, which the node agrees with."""
        text = f"PIVX staker vote {proposal} blocks {first or self.first}-{self.last} {choice} {number}"
        signature = self.nodes[who].signmessage(signer or address, text)
        assert self.nodes[STAKER].verifymessage(signer or address, signature, text)
        return f"{text} {address} {signature}"

    def count(self, lines, node=STAKER):
        """Runs count.py, like anybody could."""
        votes = os.path.join(self.options.tmpdir, "votes.txt")
        with open(votes, "w", encoding="utf8") as file:
            file.write("\n".join(lines))
        script = os.path.join(os.path.dirname(os.path.realpath(__file__)), "count.py")
        answer = subprocess.run(
            [sys.executable, script, PROPOSAL, str(self.first), str(self.last), votes,
             "--", os.getenv("BITCOINCLI", "pivx-cli"), "-datadir=" + self.nodes[node].datadir],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        assert answer.returncode == 0, answer.stderr
        return answer.stdout

    def check(self, lines, votes, refused):
        """The result has to be exactly this: the choice of each address, and the reason for each refused line."""
        owners = [self.made_by[height] for height in range(self.first, self.last + 1)]
        yes = sum(votes.get(owner) == "yes" for owner in owners)
        no = sum(votes.get(owner) == "no" for owner in owners)
        expected = [f"Proposal: {PROPOSAL}",
                    f"Blocks: {self.first} to {self.last}. The last one is {self.nodes[STAKER].getblockhash(self.last)}",
                    f"Staked blocks: {len(owners)}, made by {len(set(owners))} addresses", "",
                    f"Yes: {yes}", f"No: {no}", f"Turnout: {100 * (yes + no) / len(owners):.2f}% of all staked blocks",
                    f"Addresses that voted: {len(votes)}", "", f"Refused votes: {len(refused)}"]
        for reason, line in sorted(refused):
            expected += [f"- {reason}:", f"    {line}"]
        text = self.count(lines)
        self.log.info("The result of count.py:\n%s", text)
        assert_equal(text, "\n".join(expected) + "\n")
        self.log.info("Another node, and the lines in another order: the same result")
        assert_equal(self.count(random.sample(lines, len(lines)), node=BEN), text)

    def run_test(self):
        nodes = self.nodes
        self.owner_of = {}  # the owner of the coins in each transaction
        self.made_by = {}   # the owner of the coins that made each block

        self.log.info("Mining the last blocks before staking starts")
        for _ in range(50):
            self.mocktime = self.generate_pow(STAKER, self.mocktime)
        self.sync_blocks()
        assert_equal(nodes[STAKER].getblockcount(), 250)

        self.log.info("The service puts its own coins aside, so that it only stakes for others")
        own = [{"txid": coin["txid"], "vout": coin["vout"]} for coin in nodes[SERVICE].listunspent()]
        assert nodes[SERVICE].lockunspent(False, True, own)
        assert_equal(nodes[SERVICE].getstakingstatus()["stakeablecoins"], 0)

        self.log.info("Five blocks that are too early to count, and then the owners delegate their coins")
        self.stake(STAKER, 5)
        self.service = nodes[SERVICE].getnewstakingaddress()
        # The service makes 15 blocks in the range, and can use each coin only once. So both owners make some.
        anna, ben = self.delegate(ANNA, 12), self.delegate(BEN, 8)
        self.sync_mempools()

        self.log.info("The range that counts: 41 staked blocks")
        self.first = nodes[STAKER].getblockcount() + 1
        self.last = self.first + 40
        self.stake(STAKER, 21)  # coins can only stake when they are at least 20 blocks old
        assert_equal(nodes[SERVICE].getstakingstatus()["stakeablecoins"], 20)
        for _ in range(5):
            self.stake(SERVICE, 3)
            self.stake(STAKER)
        assert_equal(nodes[STAKER].getblockcount(), self.last)

        self.log.info("Three blocks that are too late to count")
        self.stake(SERVICE, 2)
        self.stake(STAKER)

        counted = {self.made_by[height] for height in range(self.first, self.last + 1)}
        assert anna in counted and ben in counted
        stakers = sorted(counted - {anna, ben})
        assert_greater_than(len(stakers), 5)

        self.log.info("Everybody votes")
        votes = {anna: "yes", ben: "no"}
        votes.update({address: "no" if i % 3 else "yes" for i, address in enumerate(stakers)})
        wallet = {anna: ANNA, ben: BEN}
        self.check([self.vote(wallet.get(address, STAKER), address, choice) for address, choice in votes.items()], votes, [])

        self.log.info("Nobody votes")
        self.check([], {}, [])

        self.log.info("The tricks")
        early = self.made_by[self.first - 1]
        assert early not in counted
        both, other_vote, other_range, last_one = stakers[:4]
        good = [self.vote(ANNA, anna, "no", 2), self.vote(BEN, ben, "yes"), self.vote(STAKER, last_one, "no")]
        changed = self.vote(BEN, ben, "yes").replace(" yes 1 ", " no 2 ")
        refused = [
            ("this address also sent a newer vote", self.vote(ANNA, anna, "yes", 1)),
            ("this is the address of a cold staking service, and only the owner of the coins can vote",
             self.vote(SERVICE, self.service, "yes")),
            ("the signature doesn't belong to this text and this address",
             self.vote(SERVICE, anna, "yes", 9, signer=self.service)),
            ("the signature doesn't belong to this text and this address", changed),
            ("this address signed both yes and no with the same number", self.vote(STAKER, both, "yes")),
            ("this address signed both yes and no with the same number", self.vote(STAKER, both, "no")),
            ("for another proposal", self.vote(STAKER, other_vote, proposal=OTHER_PROPOSAL)),
            ("for another range of blocks", self.vote(STAKER, other_range, first=self.first - 1)),
            ("this address made no blocks in this range", self.vote(STAKER, nodes[STAKER].getnewaddress())),
            ("this address made no blocks in this range", self.vote(STAKER, early)),
        ]
        self.check(good + [line for _, line in refused], {anna: "no", ben: "yes", last_one: "no"}, refused)


if __name__ == "__main__":
    StakerVoteTrial().main()
