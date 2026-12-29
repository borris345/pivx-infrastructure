# A trial vote for stakers

Staking means that your coins help to make new blocks in PIVX's chain, about one block a minute. This is a way to ask stakers what they think of a proposal, without changing PIVX.

**It's only advice. It decides nothing, and nobody has agreed to use it.**

## What's wrong today

Only masternodes can vote. A masternode needs 10,000 PIV, so most stakers have no say, not even as advice.

## What this changes

Nothing in PIVX. These are two things that anybody can use:

- **A rule from 2017.** Every block that your coins made in a fixed range is one vote. It follows [Tango](https://github.com/PIVX-Project/CDG/blob/master/Tango.md) by turtleflax, one of [four designs](../../../../blob/idea-list/ideas/staker-votes.md) that PIVX members wrote back then. The range is announced beforehand, and is normally 43,200 blocks, about a month.
- **A small new script that counts,** [count.py](count.py). Anybody with a PIVX node can run it on the same list of votes and get the same result.

You vote by signing a text with your address. That proves the address is yours, without moving any coins. With cold staking, a service makes the blocks with your coins, but **you** vote. The service can't.

## Drawbacks

- **Your vote is public.** Everybody sees which addresses are yours and what they hold. If you vote with several addresses, everybody can also guess that they belong together.
- **Big stakers weigh more,** and small stakers need luck. With few coins, you may not make a single block in a month.
- **An exchange or company that holds other people's coins could vote with them,** if it stakes them itself.
- **Somebody has to collect the votes,** and could leave some out. So the list has to be public, and you should check that your vote is on it.
- **A signature doesn't show when it was made.** The list has to be closed and published at a time that was announced.
- **It counts blocks from the past.** Somebody who has sold their coins since then can still vote.
- Private (shielded) coins can't stake, so they get no vote. Masternodes get none here either, because they have their own.
- A cold staking service can't vote for you, but it could stop making blocks with your coins if it doesn't like your opinion.
- With few voters, the result says little. Always look at the turnout too.

## How it was tested

- **With made-up blocks and votes:** [test_count.py](test_count.py) has 36 tests, and all of them passed on 29 December 2026. They try to cheat in many ways: voting for somebody else, voting twice, changing the text, or using a vote from another proposal. We also made 54 mistakes in the script on purpose, and the tests noticed all of them.
- **With real PIVX nodes:** [trial.py](trial.py) [passed](../../../../actions/workflows/staker-vote.yml) on 29 December 2026. Four PIVX 5.6.1 nodes made 41 staked blocks that count, in a private test network, with normal staking and cold staking. 28 addresses voted, and the script's result was exactly the same as the test's own count. Another node, with the votes in another order, got the same result. Ten tricks were all refused, such as voting twice, a staking service that votes for the owner, a changed text, and a vote for another proposal.
- It hasn't been used on the real network yet.

An AI assistant wrote this. A second one tried to break it, compared it with PIVX's code and fixed what it found. No person has checked it yet.

## How to vote

These steps are for the PIVX desktop wallet, version 5.6.1. The announcement gives you the exact text to sign and the closing time.

**1. Find your addresses that made blocks.** There are two ways:

- Whoever announces the vote can publish a list of all addresses that made blocks. Look for yours. The list is only complete after the last block of the range.
- In the wallet, go to **Settings**, **Wallet Data**, **Export Accounting**. Under **Export Transaction History**, press **Select folder...** and save the file. Open it as a spreadsheet, and look at the column **Type** for the dates of the range. **PIV Stake** is a block you made yourself. **PIV Cold Stake** is a block that a service made with your coins. The column **Address** shows the address to vote with.

**2. Sign.** Go to **Settings**, **Tools**, **Sign/Verify Message**, and choose **Sign**.

- Paste your address at the top. You can paste an old one too.
- Paste the text into **Message**. It looks like this, but with the real hash and block numbers:

      PIVX staker vote 4f0c...the whole hash...a91e blocks 5690001-5733200 yes 1

- Change nothing except `yes` or `no`. Don't leave a space or an empty line after it.
- Press **SIGN**, and enter your wallet's password if it asks for it.

**3. Post one line,** where the announcement says. First the text, then your address, then the signature, with a space between them:

    PIVX staker vote 4f0c...a91e blocks 5690001-5733200 yes 1 D...your address... H...the signature...=

**4. Do this for each of your addresses that made blocks.** Each address only votes with its own blocks.

**Changed your mind?** Sign again with a 2 at the end instead of the 1, then a 3, and so on. The highest number counts. If you sign both yes and no with the same number, neither counts.

**Stay safe.** Never give anybody your password, private key or recovery words. No vote needs them. Only sign a text that you understand.

## How to count it yourself

You need Python 3.10 or newer, and a PIVX node that has the whole chain. The script never needs your wallet's password or keys, and it only talks to your own node.

1. Start `pivxd`. The desktop wallet works too, if there's a line `server=1` in `pivx.conf`.
2. Put the published votes in a file, `votes.txt`, with one vote per line. The order doesn't matter.
3. Run this, with the proposal's hash and the first and last block from the announcement:

       python3 count.py HASH 5690001 5733200 votes.txt

If it can't find `pivx-cli`, which is part of the official download, add where it is. You can add its options there too:

    python3 count.py HASH 5690001 5733200 votes.txt -- /opt/pivx/bin/pivx-cli -testnet

It reads every block in the range, so a whole month takes a while. Then it shows yes, no, the turnout, the number of addresses that voted, and every refused vote with the reason. Do you and somebody else get a different result? First compare the hash of the last block, then your lists of votes.

Wait until there are 100 newer blocks. Before that, the last blocks can still be replaced, and the script warns you.

**Are you announcing a vote?** Leave out `votes.txt`. The script then shows the two texts to sign, also when the last block isn't there yet. Announce the hash, the range, the two texts and the closing time. After the last block, run it again: now it also shows how many blocks each address made, and you can publish that. When the vote is closed, publish the whole list of votes.

**For developers:** the exact rules are at the top of [count.py](count.py). The node needs its transaction index, which is on by default (`txindex=1`). To run the trial, see [staker-vote.yml](../../.github/workflows/staker-vote.yml).

## Everybody gets a say

A PIVX member suggested this in a chat in December 2026. They aren't named here, because we don't know if they'd want that. It's only a proposal and only advice. Nobody is in charge, and the official vote doesn't change.

It counts masternodes, stakers and people paid from the budget together, over one budget cycle: 43,200 blocks, about a month.

| Who | Votes |
|---|---|
| A masternode | 1, if its deposit was made before the cycle and didn't move until the end |
| An address whose coins made blocks | 1 for every 20 blocks |
| An address that the budget paid | 1 for every 10,000 PIV, but 0 if the proposal pays this address |

Parts of a vote count too. 10,000 PIV that stake all month make about 20 blocks, so they count about as much as a masternode. A proposal would pass if yes minus no is more than 10% of all possible votes.

**How to count it.** Stakers and paid people sign the same text as above. Masternodes sign nothing: their normal votes are used. The script is [everyone.py](everyone.py).

1. At an announced block, about 10 days after the cycle, at least two people save the masternodes and their votes, compare their files and publish one:

       python3 everyone.py snapshot HASH masternodes.json

2. Then anybody can count:

       python3 everyone.py count HASH 5659200 5702399 masternodes.json votes.txt

**What it can't do**

- Holders who don't stake get no vote, and small stakers need luck.
- Masternode votes aren't in the chain, so the saved file has to be trusted or compared.
- It can't see that one person has several addresses, or sold their vote.
- If a block doesn't clearly show who got a payment, nobody gets its votes.
- A new masternode has to wait a whole cycle.
- People paid from the budget could support each other. So the result is also shown without them.
- If few people vote, almost nothing would pass.

**Why fees give no votes.** All fees of a month are very small, so somebody could buy most of those votes cheaply.

**How it was tested**

- **With made-up blocks, payments and votes:** [test_everyone.py](test_everyone.py) has 51 tests, and all of them passed on 29 December 2026. We also made 96 mistakes in the script on purpose, and the tests noticed all of them.
- **With real PIVX nodes:** [trial_everyone.py](trial_everyone.py) [passed](../../../../actions/workflows/staker-vote.yml) on 29 December 2026, with four PIVX 5.6.1 nodes in a private test network. A budget cycle has 144 blocks there. Masternodes, stakers and people paid from the budget voted on one proposal together, and the script's result was exactly the same as the test's own count. Two people saved the masternodes and got the same file. Another node, with the votes in another order, got the same result.
- **What didn't count, as it should be:** a masternode whose deposit was too new, and five votes. For example one from the address that the proposal pays, and one from a staking service.
- It hasn't been used on the real network yet.

An AI assistant wrote this part too. A second one found a real way to cheat with a budget payment, and closed it. No person has checked it yet.
