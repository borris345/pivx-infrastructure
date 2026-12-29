# Faster first sync: stop repeating a calculation that hasn't changed

**A new idea. It needs checking by PIVX Core developers before anyone uses it.** It doesn't change the chain's rules.

## The problem

PIVX keeps a running total (a *root*) for all private transactions. For every block, PIVX Core calculates it again from scratch, even when the block has no private transactions and the total can't have changed. One calculation takes 32 slow hashes, and from block 2,700,500 on it is done twice per block.

## The change

The total is already stored, so use it. Only calculate it again for a block that adds private transactions, and then only once. It is a few lines in `ConnectBlock`: [reuse-sapling-root.patch](reuse-sapling-root.patch).

## Is it faster?

**Yes, a lot.** On 29 December 2026, GitHub's computers checked the same real blocks twice with each version:

| Blocks | PIVX now | With the change | |
|---|---|---|---|
| Main network, the first 684,895 | 23.5 and 23.4 minutes | 4.4 and 4.4 minutes | **5 times faster** |
| Test network, all 182,017 | 12.8 and 11.8 minutes | 1.8 and 1.8 minutes | **7 times faster** |
| Again on a faster computer: main network, the first 305,151 | 6.6 and 6.6 minutes | 1.2 and 1.2 minutes | **6 times faster** |

Each calculation takes about 1 to 2 thousandths of a second. That sounds tiny, but there are 5.7 million blocks, and since block 2,700,500 it's done twice for each one. So for a whole first sync it adds up to hours.

**Please read these numbers with care:**

- This table is only the time to check blocks, not to download them.
- How much faster it gets depends on how full the blocks are. In the whole sync below it was 2 times faster between blocks 1 and 2 million, and 6 times faster between 3 and 3.75 million.
- Nodes that are already running won't notice a difference.

## A whole first sync: the base for later tests

On 29 December 2026, two of GitHub's computers each started a first sync of the main network at the same time. They downloaded from other nodes, and used a 4 GB cache:

| Done | PIVX now | With the change |
|---|---|---|
| 17% (block 1,000,000) | 46 minutes | 14 minutes |
| 35% (block 2,000,000) | 1 hour 59 minutes | 51 minutes |
| 52% (block 3,000,000) | 2 hours 52 minutes | 1 hour 2 minutes |
| **65% (block 3,750,000)** | **3 hours 49 minutes** | **1 hour 11 minutes** |
| **100% (block 5,733,204)** | stopped before 70% | **1 hour 47 minutes** |

When the version with the change was finished, PIVX as it is now had done 31%. We stopped it after 4 hours and 5 minutes, because the difference was clear by then. At that speed the rest would have taken about 2 and a half hours more, so over 6 hours in all. That last part is an estimate.

**Nobody has to run the slow version again.** Time a new version the same way, and compare it with this table. Each of these was only timed once, on two different computers, so small differences don't mean anything.

## Others did this too

**The Zcash Foundation did the same** in its own program in 2021, for the same reason. Their developer reported [13 hours before and 3.5 hours after](https://github.com/ZcashFoundation/zebra/pull/2584) for a whole sync. Zcash's original program still calculates it for every block.

## Is it safe?

This code decides which blocks are valid, so four AI reviewers each tried to break the change from a different side, and a fifth judged their work. None of them found a block that the two versions would treat differently. That was only reading, so these tests run on real machines:

- **The same result, record by record: passed.** Both versions checked the same real blocks, and then every record in both databases was compared. Main network, 305,151 blocks: 195,301 coins, all the same. Test network, 181,307 blocks: 460,064 coins, all the same.
- **Undoing blocks: passed.** Each version undid and redid blocks that the other one had checked, 10,000 on the test network and 1,000 on the main network. After that, every record was still the same.
- **A new test for PIVX: passed.** Until now, nothing tested that a block with a wrong root is refused. [sapling_block_root.py](sapling_block_root.py) covers blocks with private outputs, with only private spends, and with neither. It passes on both versions, and it noticed two mistakes that we made on purpose.
- **PIVX's own tests** for private payments and for undoing blocks: all 19 passed.

## What reviewers should know

- **Is the stored root always the root of the stored tree?** Yes, on a healthy computer. `PushAnchor` is the only code that stores a tree, and it always stores it under the root it has just calculated (`src/coins.cpp`, `AbstractPushAnchor`). Undoing a block goes back to the root in the previous block's header, which was compared with the tree when that block was added. Before the first private payment, both are the fixed empty root.
- **One accidental safety check goes away.** Today, a tree that was damaged on one computer, for example by faulty memory, is noticed at the next block. With this change it's noticed at the next block with a private output. It can't make a node accept a wrong block, because the root is calculated again as soon as the tree is really used. If PIVX wants, checking the tree once at every start would cover it. That would be a separate change.
- **The first table stops before private payments started on the main network,** at block 2,700,500. The test network checks the root at every block from block 500 on, but only one of those blocks has private outputs. So blocks with private outputs are tested by PIVX's own tests, by the new one, and by the whole first sync.

## Please check

- Did we miss a way for the stored root and the stored tree to be different?
- Would you time a first sync on an ordinary computer, with and without this? The first 1,000,000 blocks are enough to see the difference.
