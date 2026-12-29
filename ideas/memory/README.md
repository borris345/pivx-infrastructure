# Why `pivxd` uses more and more memory

**The short answer:** during the first download, PIVX keeps up to 3 GB of old zPIV data that it doesn't need any more. After the download it needs about 3 GB, but Linux keeps nearly 6 GB for it until the node is restarted. There's also a small leak in auto-combine. We have a fix for each of these three. Why the memory slowly creeps back up after a restart is still an open question.

## What we measured

On 29 December 2026, four nodes ran side by side for four and a half hours. Two downloaded the main network and two followed the test network. The version was the code for PIVX 6.0.

| Main network | Really in use | Kept by Linux for the node |
|---|---|---|
| After 1 hour, block 1,081,192 | 2.1 GB | 2.3 GB |
| At the highest point, block 1,296,220 | **5.1 GB** | 5.3 GB |
| After 4.5 hours, block 3,784,178 | **2.2 GB** | **6.0 GB** |

- **Nearly 4 GB was no longer needed, and never came back.** That's what it looks like when memory only ever goes up.
- **The setting from PIVX's own guide made no difference.** [reduce-memory.md](https://github.com/PIVX-Project/PIVX/blob/master/doc/reduce-memory.md) says to try `MALLOC_ARENA_MAX=1`. The node with that setting ended at 6.1 GB, and the one without it at 6.0 GB.
- **A node that had caught up didn't grow in our tests.** On the test network it stayed at 0.34 GB for three and a half hours. On the main network it stayed at the same level for 40 minutes. But people do see it creep back up after a restart. So it takes longer than that, or it needs something that our nodes didn't have, such as a wallet or a masternode.
- **Part of it may be harmless.** PIVX keeps up to 1,000 files open for each of its databases. Linux counts every part it has read as the node's memory, although it takes that back as soon as something else needs it. In `/proc/$(pidof pivxd)/status` that part is called `RssFile`, and the node's own memory is `RssAnon`.

## What fills the memory during the first download

Around blocks 1.1 to 1.7 million, the memory goes up and down between 1 and 5 GB. That's far above the limit that PIVX sets itself. A memory profile of exactly those blocks showed why:

**PIVX remembers every old zPIV spend it has read, and only empties that list once every 50,000 blocks.** Each spend takes about 40 kB, so the list can grow to 3 GB. But a spend is only needed again while its own block is being checked. It's like keeping every receipt of the whole year on the counter, when you only need the one you're looking at.

[coinspend-cache.patch](coinspend-cache.patch) empties the list every 1,000 blocks. **It works:**

| The first 1,750,000 blocks | PIVX as it is now | With the change |
|---|---|---|
| The most it really used | 4.5 GB | **1.0 GB** |
| The most it held | 5.6 GB | **1.3 GB** |
| Blocks 1.1 to 1.5 million took | 14 minutes | 24 minutes |

**The last line is the price.** PIVX checks a block when it arrives, and again when it adds it to the chain. With a list that is emptied so often, it has to read many spends twice. The two versions ran on different computers, so part of the difference may come from that. Emptying the list every 5,000 blocks would probably cost less time, and need about 0.3 GB more. Nobody has tested that yet.

## Giving memory back after the first download

Three nodes did a whole first sync of the main network, and then ran normally for about 40 minutes. All three had the [faster sync](../../../../pull/3) in them:

| | The most it held | After the sync | Really in use |
|---|---|---|---|
| PIVX as it is now | 5.8 GB | **5.8 GB** | 3.1 GB |
| With [give-back.patch](give-back.patch) | 5.4 GB | **3.5 GB** | 3.1 GB |
| With another memory manager, jemalloc | 5.6 GB | **3.3 GB** | not measured |

So a small change is enough to give back nearly everything that isn't needed. We stopped these runs when the numbers didn't change any more.

## The leak in auto-combine

Each time auto-combine checks, it creates an object for every address with small coins. It only deletes the object when it really sent a payment. That's in 5.6.1 and in the code for 6.0.

We tested it with 500 small coins, each on its own address, and a check at every block:

| | Memory in use at the start | 1,000 blocks later | Grew by |
|---|---|---|---|
| PIVX as it is now | 135.1 MB | 198.2 MB | **63.1 MB** |
| With the fix | 117.5 MB | 122.2 MB | **4.7 MB** |

The last 4.7 MB are mostly the 1,000 new blocks and rewards themselves. PIVX's own test of auto-combine still passes.

**In real life this leak is small.** PIVX normally checks every 30 blocks, so 1,000 checks take about three weeks, and most people have far fewer than 500 addresses. It doesn't explain a node that grows by gigabytes.

## What you can do today, without any change to PIVX

1. **When the first download has finished, restart the node once.** It then starts again with only what it needs. This isn't a cure: the memory can slowly creep back up afterwards. We don't know why yet.
2. **Have at least 6 GB of memory for the first download.** Swap counts.
3. **Check auto-combine** with `pivx-cli getautocombinethreshold`. If you don't need it, switch it off with `pivx-cli setautocombinethreshold false` and restart the node.

## What this changes in PIVX

| File | What it does |
|---|---|
| [autocombine-leak.patch](autocombine-leak.patch) | The object now cleans itself up, whichever way the check ends |
| [memory-info.patch](memory-info.patch) | `pivx-cli getmemoryinfo mallocinfo` shows how much memory is really in use, and how much Linux is only keeping. Taken from [Bitcoin Core](https://github.com/bitcoin/bitcoin/pull/10038). PIVX already checks for it when it's built, but the command itself was never added |
| [give-back.patch](give-back.patch) | Gives memory back to Linux each time the node has emptied its cache. After the first sync that was 3.5 GB instead of 5.8 GB |
| [coinspend-cache.patch](coinspend-cache.patch) | Throws old zPIV spends away after 1,000 blocks instead of 50,000. The first sync then needs 1.0 GB at its worst point instead of 4.5 GB |

None of them changes a rule of the chain, what a node accepts, or what it sends to others.

## Please check

- Does anything still use the object after `CreateTransaction` returns?
- Is 1,000 blocks the right number, or is 5,000 a better balance between memory and time?
- Does anything need an old zPIV spend from the list more than 1,000 blocks later? If it isn't in the list any more, PIVX reads it from the block again.
- Does memory keep going up on your own node **after** it has caught up? Write down `grep Rss /proc/$(pidof pivxd)/status` once an hour for a week. Only a steady climb in `RssAnon` is a problem.
