#!/usr/bin/env python3
# Copyright (c) 2026 The PIVX Core developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or https://www.opensource.org/licenses/mit-license.php .
"""Test the root of the Sapling tree in block headers.

Every block header has the root of the tree of shielded outputs, as it is after that block. Check that
- a wrong root is refused, for blocks with and without shielded outputs, and
- the stored root is right after each block, after undoing and redoing blocks, and after a restart.
"""

from decimal import Decimal

from test_framework.blocktools import create_block, create_coinbase
from test_framework.messages import hash256, uint256_from_str
from test_framework.test_framework import PivxTestFramework
from test_framework.util import assert_equal, assert_greater_than, hex_str_to_bytes

WRONG = "bad-sapling-root-in-block"
RANDOM_ROOT = "2b" * 32
FEE = Decimal("0.05")


class RawTx:
    """A transaction that goes into a block exactly as the node gave it."""
    def __init__(self, hex_string):
        self.raw = hex_str_to_bytes(hex_string)
        self.sha256 = uint256_from_str(hash256(self.raw))

    def calc_sha256(self):
        return self.sha256

    def serialize_without_witness(self):
        return self.raw


class SaplingBlockRootTest(PivxTestFramework):

    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True
        self.extra_args = [['-nuparams=v5_shield:1']]

    def tip(self):
        return self.nodes[0].getblock(self.nodes[0].getbestblockhash())

    def check_stored_root(self):
        assert_equal(self.nodes[0].getbestsaplinganchor(), self.tip()["finalsaplingroot"])

    def submit(self, root, txs=()):
        """Submits a new block with this root. Returns None if it was accepted, or else the reason."""
        tip = self.tip()
        block = create_block(int(tip["hash"], 16), create_coinbase(tip["height"] + 1), nTime=(tip["time"] // 15 + 1) * 15,
                             nVersion=tip["version"], hashFinalSaplingRoot=int(root, 16))
        block.vtx += [RawTx(tx) for tx in txs]
        block.hashMerkleRoot = block.calc_merkle_root()
        block.solve()
        answer = self.nodes[0].submitblock(block.serialize().hex())
        assert_equal(self.tip()["hash"], tip["hash"] if answer else block.hash)
        self.check_stored_root()
        self.nodes[0].syncwithvalidationinterfacequeue()
        return answer

    def run_test(self):
        node = self.nodes[0]
        node.generate(101)
        first = node.getblockcount() + 1
        empty_root = self.tip()["finalsaplingroot"]
        self.check_stored_root()

        self.log.info("No shielded outputs, and the tree is still empty")
        assert_equal(self.submit(RANDOM_ROOT), WRONG)
        assert_equal(self.submit(empty_root), None)

        self.log.info("A block with a shielded output")
        txid = node.shieldsendmany("from_transparent", [{"address": node.getnewshieldaddress(), "amount": 200}], 1, FEE)
        tx = node.getrawtransaction(txid)
        # Let the node make this block once, to find out the right root. Then undo it, and make it by hand.
        mined = node.generate(1)[0]
        root = self.tip()["finalsaplingroot"]
        assert root != empty_root
        self.check_stored_root()
        node.invalidateblock(mined)
        self.check_stored_root()
        assert_equal(self.submit(empty_root, [tx]), WRONG)  # the root from before this block
        assert_equal(self.submit(RANDOM_ROOT, [tx]), WRONG)
        assert_equal(self.submit(root, [tx]), None)

        self.log.info("No shielded outputs, and the tree isn't empty")
        assert_equal(self.submit(empty_root), WRONG)  # an old root
        assert_equal(self.submit(RANDOM_ROOT), WRONG)
        assert_equal(self.submit(root), None)

        self.log.info("A block with a shielded spend and no shielded outputs")
        # Spend all of it, so that there's no change.
        txid = node.shieldsendmany("from_shield", [{"address": node.getnewaddress(), "amount": 200 - FEE}], 1, FEE)
        decoded = node.getrawtransaction(txid, True)
        assert_greater_than(len(decoded["vShieldSpend"]), 0)
        assert_equal(len(decoded["vShieldOutput"]), 0)
        tx = node.getrawtransaction(txid)
        assert_equal(self.submit(empty_root, [tx]), WRONG)
        assert_equal(self.submit(root, [tx]), None)

        self.log.info("Undo all of these blocks, and redo them")
        last = self.tip()
        blocks = [node.getblockhash(height) for height in range(first, last["height"] + 1)]
        for blockhash in reversed(blocks):
            node.invalidateblock(blockhash)
            self.check_stored_root()
        assert_equal(node.getbestsaplinganchor(), empty_root)
        node.reconsiderblock(blocks[0])
        assert_equal(self.tip()["hash"], last["hash"])
        self.check_stored_root()

        self.log.info("The stored root is still right after a restart")
        self.restart_node(0, extra_args=self.extra_args[0])
        assert_equal(self.tip()["hash"], last["hash"])
        self.check_stored_root()
        node.generate(1)
        self.check_stored_root()


if __name__ == '__main__':
    SaplingBlockRootTest().main()
