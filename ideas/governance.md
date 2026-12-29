# Governance: a vote where everybody gets a say

**This is only an idea. The vote that's built here is only advice, and decides nothing.** Stakers, users, people who work for PIVX and masternode owners would all get a say. It starts from four designs that PIVX members wrote in 2017.

## What's wrong today

- Only masternodes vote. A *masternode* is a server backed by [10,000 PIV](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/chainparams.cpp#L236), with one vote. Other votes [are refused](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/budget/budgetmanager.cpp#L1135-L1140).
- *Staking* means your wallet helps secure the chain and sometimes makes a block (a new page in the chain). Stakers get paid, but have no vote. With *cold staking*, a service does it with your coins but can't spend them.
- In 2017 masternode owners voted to [work towards votes for the whole community](https://forum.pivx.org/threads/cdg-mno-approval.66/). [More than half](https://forum.pivx.org/threads/cdg-multiple-governance-categories.78/) said yes and [nobody said no](https://www.financemagnates.com/cryptocurrency/bloggers/pivx-masternodes-give-voting-rights-enable-true-decentralization/). In 2021 [the resources weren't there](https://forum.pivx.org/threads/how-does-the-dao-work.851/#post-1966).
- On 29 December 2026, members brought up [votes for stakers](https://forum.pivx.org/threads/core-devops-fuzz-q4-2026.3036/#post-8884) and [testing a voting plan](https://forum.pivx.org/threads/core-devops-fuzz-q4-2026.3036/#post-8890).

## Everybody gets a say

A PIVX member suggested this in a chat in December 2026. They aren't named here, because we don't know if they'd want that. Stakers, masternodes and people paid from the budget would all vote on a proposal together. It is only a proposal, nobody is in charge, and at first the result would only be advice.

Everything is counted over one full budget month ([43,200 blocks](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/chainparams.cpp#L230)). **20 blocks made by your coins are one vote, and so is 10,000 PIV paid to you from the budget.**

| Who | Votes |
|---|---|
| A masternode whose 10,000 PIV didn't move that month | 1 |
| 10,000 PIV staked all month | about 1 |
| 10,000 PIV staked for half the month | about ½ |
| 1,000 PIV staked all month | about 0.1 |
| Somebody paid 20,000 PIV from the budget | 2 |

That makes at most [3,340](https://pivx.org/proposals) votes for masternodes, 2,160 for stakers and about 43 for paid people. A proposal would pass if yes minus no is more than 10% of all possible votes.

**How long you stake** counts by itself, because twice as long makes about twice as many blocks.

**Fees give no votes.** This part of the suggestion doesn't work. In our samples, everybody's fees together were only about 10 to 170 PIV a month, less than $4. Anybody could pay that much and get half of a fee bonus. People who use PIV can get votes by staking some of it.

**Paid people** can't use their budget votes on a proposal that pays the same address.

**It's built, and it works in a private test network.** Four real PIVX nodes took part, and the result was exactly right. [The program, the test, and how to vote and count](staker-vote/README.md#everybody-gets-a-say).

Drawbacks:

- Holders who don't stake get no vote. About 1 in 7 stakers with 1,000 PIV make no block in a month.
- If few stakers vote, proposals are harder to pass than today.
- A new masternode has to wait for a full month before it counts here. Its official vote stays.
- Big owners stay strong, and one person can use several addresses.
- Votes are public, so they can be bought. People who sold their coins can still vote for that month.
- An exchange could vote with its customers' coins.
- Masternode votes aren't stored in the chain, so somebody has to save the list when voting closes.
- Nobody has used it on the real network yet.

## PIVX already has four designs

They're in PIVX's own project, [Community Designed Governance](https://github.com/PIVX-Project/CDG). None was built.

| Design | The idea | 1,000 staked PIV, next to one masternode | Needs | Against it |
|---|---|---|---|---|
| [Tango](https://github.com/PIVX-Project/CDG/blob/master/Tango.md), by turtleflax | What you earn from staking or a masternode is your vote | About 10%, with luck | Signed votes, counted from rewards | Holders who don't stake get no vote |
| [Votes-For-All](https://github.com/PIVX-Project/CDG/blob/master/Votes-For-All%20Consensus%20Proposal.md), by FusedHelios | 1 PIV is 1 vote, staked or not | 10% | A second chain for votes | That chain isn't designed yet |
| [Weighted Voting](https://github.com/PIVX-Project/CDG/blob/master/Weighted%20Voting%20System.md), by veramispotato | A PIV counts fully in a masternode, 80% or 65% if staked, 50% if held | 8% | A way to stop one coin voting twice | Its author says it favours big owners |
| [Pivmetheus](https://github.com/PIVX-Project/CDG/blob/master/Pivmetheus/PlainEnglishProposal.md), by mgshightech and 12 others | Three counts: one favours small owners, one big owners, one is like Tango. Each can block | About 35%, 2% and 10% | Tango first, then years of tuning | Hard to understand |

In all four, stakers vote next to masternodes, and more PIV means more weight. They differ on whether holding PIV is enough (only Tango says no), and on one count or three. The authors of Tango and Votes-For-All also helped with Pivmetheus, which calls Tango the short-term plan and itself the long-term one.

## How it could grow, step by step

Steps 1 and 2 are only advice. Step 3 is only about money. It's only a proposal, and nothing is decided.

One rule for every step, from Tango: **each block your coins made in the last budget month ([43,200 blocks](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/chainparams.cpp#L230)) is one vote.** Tango counts the PIV you earned, but every block pays its staker the same.

Tango can be tried first because it needs no change to PIVX, and one coin [can't vote twice](https://github.com/PIVX-Project/CDG/blob/master/Weighted%20Voting%20System.md#disadvantages), as Weighted Voting's author says. [Pivmetheus](https://github.com/PIVX-Project/CDG/blob/master/Pivmetheus/PlainEnglishProposal.md#onramp) starts with it too.

**Step 1: a trial, with Tango's signed votes.** In the desktop wallet you [sign a message](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/qt/pivx/settings/settingssignmessagewidgets.cpp#L135-L180) with the proposal, the blocks that count, and yes or no, once for each address that made blocks. No coins move. You post it publicly, and anybody can [check it](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/rpc/misc.cpp#L591-L607) and count.
- Can: show what some stakers want.
- Can't: decide anything, or reach web wallet users. We found no such screen there.

**The same votes could mostly be counted the other ways too,** but we haven't tried it. What an address earned and held is public, and so are [masternodes' votes](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/rpc/budget.cpp#L307-L336). So anybody could count by PIV held (Votes-For-All), roughly with Weighted Voting's percentages, or in Pivmetheus' three counts. But holders who made no block would have to sign too, shielded (private) coins stay out, and yes or no can't rank several options.

**Step 2: new wallet versions, with Votes-For-All's voting tab.** One button signs for all your addresses, also in the web wallet.
- Can: make voting easy.
- Can't: decide anything. Where to store votes is open: on a second chain (Votes-For-All) or outside the chain (Pivmetheus).

**Step 3: a network upgrade, so votes count.** Then stakers and masternodes vote together, for example with the simple rule of [everybody gets a say](#everybody-gets-a-say): 20 blocks are one vote, like one masternode. That's about the same for 10,000 PIV, staked or in a masternode. All stakers together get at most 2,160 votes, next to 3,340 from masternodes. Today's 10% rule stays, but for all votes: yes minus no has to be more than about 554, not [334](https://pivx.org/proposals).
- Can: help decide who gets paid, with another design if the trial favours one.
- Can't: come soon. Everybody has to switch together, and even PIVX 6.0 has [no start date](https://github.com/PIVX-Project/PIVX/blob/21415de22c8b85b784e1e080cd1a6f78a4aa9b3b/src/chainparams.cpp#L320-L321).

## Drawbacks of the whole idea

- Masternode owners would keep about 60% of all votes.
- Big stakers gain most, and holders who don't stake get nothing.
- About 1 in 7 stakers with 1,000 PIV make no block in a month.
- Public votes are easier to buy.
- An exchange that stakes customers' coins could vote with them, as [Huobi did on Steem](https://cointelegraph.com/news/huobi-withdraws-steem-votes-admits-to-mobilizing-customer-funds).
- A cold staking service can't vote for you, but could stop staking for you.
- Under 20% turnout, the advice says too little.
- Step 3 needs long testing. If few stakers vote, it makes proposals harder to pass.

## How it was checked

An AI assistant read the designs, PIVX's code and the forum. [The programs](staker-vote) for step 1 and for everybody passed their first tests, with four real PIVX nodes in a private test network. Nobody has used them on the real network yet. The percentages are estimates, with today's rewards and 21 to 24 million PIV staking, judged by [how hard blocks are to make](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/kernel.cpp#L60-L67). We named the accounts that uploaded the designs, didn't ask them, and found no vote on which should win.

## What we need from you

1. Which of the four designs should be tried first?
2. Should people who only hold PIV get a vote too?
3. Masternode owners: would you look at the stakers' result before you vote?
4. Authors and developers: what did we get wrong?
