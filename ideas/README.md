# Ideas to improve PIVX

This is what we found by reading PIVX's own code and open pull requests, and comparing them with Bitcoin Core, Dash, Zcash and other staking coins. It was written with Claude (AI), and other AI reviewers checked it, but only by reading. **Nothing here goes into PIVX until its developers have checked it.**

**Want to do one of these?** Say so in a comment on this pull request, or [sign up here](../../../issues/1). Ask on the linked page first, and send PIVX one thing at a time.

## 1. Things one person shouldn't control alone

| What | Today | Better | First step |
|---|---|---|---|
| **The network's switches,** called sporks | Whoever holds one secret key can switch off budget payouts, cold staking or new private transactions for everybody, because every copy of PIVX obeys that key. If it's lost, nobody can use the switches | Several keys, and more than half have to agree, as Dash [made it in 2018](https://github.com/dashpay/dash/pull/2288). People from different teams hold them. Later the switches could be fixed for good, so nobody has this power | Try Dash's change in PIVX's private test mode with three keys. It can only start with 6.0 |
| **Budget money for a team** | It can only be paid to an address that one key controls | An address where, for example, two of three people have to sign: [PIVX #2830](https://github.com/PIVX-Project/PIVX/pull/2830) | Bring it up to date, and drop the check that refuses normal web links. It can only start with 6.0 |
| **Proving that a download is real** | One person signs each release | Everybody who built it signs, as [Bitcoin Core](https://github.com/bitcoin/bitcoin/blob/v22.0/doc/release-process.md) does | Change PIVX's release guide |
| **Reporting a weakness** | The only contact link goes to a public chat | A page with at least three private contacts. [Bitcoin Core's](https://github.com/bitcoin/bitcoin/blob/master/SECURITY.md) has a private email address and the keys of two developers | Ask three developers if they want to be named |
| **The wallet's spare list of nodes** | It comes from one person's file. 112 of its 322 entries are an old Tor type that PIVX ignores | A list made from several people's nodes | Update the [script](https://github.com/PIVX-Project/PIVX/blob/master/contrib/seeds/makeseeds.py), which only accepts PIVX 4.0 and 4.1 |
| **[Governance: a say for everybody](../../../blob/idea-staker-vote/ideas/governance.md)** | Only masternodes can vote | Stakers, masternodes and people paid from the budget vote together. Stakers count by the blocks their coins made, and the owner of the coins signs, not the staking service | [It works](../../../pull/6) in a private test network, with signed messages from the desktop wallet. Now somebody else has to try to break it. It's only advice, and PIVX doesn't have to change |
| **Servers for SPMT and PET4L,** the hardware wallet tools | All three built-in servers belong to one person | Servers from at least two other people | Let the list hold more than three |

## 2. Already written, and waiting for somebody to test it

| What it fixes | Where | Needs |
|---|---|---|
| Sending a transaction that the node already has | [PIVX #2990](https://github.com/PIVX-Project/PIVX/pull/2990) | One more approval |
| Private viewing keys are forgotten after a restart | [PIVX #2988](https://github.com/PIVX-Project/PIVX/pull/2988) | Its first review |
| The Linux install guide unpacks the wrong file | [Docs #17](https://github.com/PIVX-Project/PIVX-Doc-Website-Content/pull/17) | A few small corrections and a review. No coding needed |
| PIVX starts half set up after a mistake in the masternode file | [PIVX #2756](https://github.com/PIVX-Project/PIVX/pull/2756) | An update. It has two approvals from February 2023 |
| The list of blocks takes a lot of memory | [PIVX #2794](https://github.com/PIVX-Project/PIVX/pull/2794) | Somebody to finish it |
| Commands for the new 6.0 masternodes | [PIVX #2815](https://github.com/PIVX-Project/PIVX/pull/2815), and the fuller [#2997](https://github.com/PIVX-Project/PIVX/pull/2997), which was closed | A decision on which one to use |
| PET4L wrongly says its server can't be reached | [PET4L #30](https://github.com/PIVX-Project/PET4L/pull/30) | A review, then a release |
| A smaller download for private payments in MyPIVXWallet | [MyPIVXWallet #620](https://github.com/PIVX-Labs/MyPIVXWallet/pull/620) | Its test list finished |
| Recovery words for the main wallet | [PIVX #2785](https://github.com/PIVX-Project/PIVX/pull/2785), closed unfinished | Splitting into small parts |

**A small 5.6.2 update** would bring finished work to everybody sooner, and let several people practise making a release.

## 3. Small, and worth doing

| What | Today | Better |
|---|---|---|
| **Staking balance** | Shown wrongly for some people [since 2021](https://github.com/PIVX-Project/PIVX/issues/2652) | Add up the same coins that really stake, and say in plain words why a wallet isn't staking |
| **Unlocking for staking** | If you first unlock for a set time, that timer can still lock the wallet later and stop staking | Cancel the old timer, as [Bitcoin Core](https://github.com/bitcoin/bitcoin/pull/18487) does |
| **The passphrase on a server** | It has to be typed where it stays in the command history | [Hidden typing](https://github.com/bitcoin/bitcoin/pull/13716), from Bitcoin Core |
| **Private payments** | The wallet unlocks every one you ever received before each send, which is slow | Skip the spent ones first |
| **First start on Linux** | It stops until you run [an extra script](https://github.com/PIVX-Project/PIVX/issues/2813), although the download already has the files | Look in its own folder too |
| **Your own masternode file** | Creating or removing a masternode [moves it away](https://github.com/PIVX-Project/PIVX/issues/2927) | Save to the file you chose. **Until then, keep a copy of `old_masternode.conf`,** because the next change deletes it |
| **The built-in trusted block** | About two million blocks old | A newer one with each release, confirmed by people who checked the whole chain themselves |

## 4. Measure first, then decide

- **Faster sync:** PIVX repeats one slow calculation for every block, even when nothing changed. [Our change and its timing](../../../pull/3).
- **Memory that keeps growing:** [one leak found](../../../pull/4), but only with auto-combine switched on. A fix is written and tested, and PIVX's developers still have to check it. The rest is being measured.
- **Bigger database files,** which made syncing quicker for some [Bitcoin Core testers](https://github.com/bitcoin/bitcoin/pull/30039). It's a two-line change.
- **A second table of every block** that's only used in one rare case. Leaving it out could save roughly 400 MB of memory. Dash's newer code shows how.

## 5. Before 6.0 goes live

- **Screens for the new masternodes.** They exist in one very big pull request, [#2804](https://github.com/PIVX-Project/PIVX/pull/2804). A first part that only shows them would already help.
- **The monthly budget without a volunteer.** Today a PIVX wallet can already send it by itself, but only if somebody leaves it unlocked and pays 5 PIV ([how](../BUDGET-FINALIZATION.md)). In Dash, the [masternodes submit it themselves](https://github.com/dashpay/dash/pull/5525). That changes the network's rules, so the developers have to agree, and everybody who runs a node has to update.

## Quantum computers

PIVX isn't quantum resistant today. On 3 December 2026 the American standards institute [asked everybody to speed up](https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security). Real protection needs every node to upgrade, so the first step is a written plan. A group of Bitcoin developers [hope to publish theirs](https://bitcoinops.org/en/newsletters/2026/12/18/) by the end of January 2027, and PIVX can learn from it.

**What you can do now:** use a new address for each payment. An address you have never spent from hides its key. Staking from an address shows its key, and so does using it for a masternode's 10,000 PIV.
