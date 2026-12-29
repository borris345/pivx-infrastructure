# An example of a simple website

**The main idea is [the list of ready-made changes for pivx.org](CHANGES-FOR-PIVX-ORG.md),** which can be approved one by one. This page is about something for later: how a site could work where every change is a pull request that only needs a click. It's only an example, and nothing goes on pivx.org unless the people who look after it want it.

Today's site has 36 pages and about 250 news posts, its last news is from April 2026, and only a few people can change it. This one has five short pages. Anybody can suggest a change on GitHub, somebody else checks it, and then it goes live.

| Page | What it's for |
|---|---|
| [index.html](index.html) | What PIVX is, and how to start |
| [wallets.html](wallets.html) | Which wallet to use, and how to check a download |
| [earn.html](earn.html) | Staking, cold staking and masternodes |
| [dao.html](dao.html) | How decisions and payments work |
| [help.html](help.html) | Where to ask, and how to avoid scams |

**Safe by design.** There are no scripts, trackers, cookies or forms, and nothing is loaded from other websites. [check.py](check.py) looks for those in every change, and for links to places that aren't PIVX's own. It also tests that every link works. **It can't understand what a page says,** so somebody else still has to read every change before it goes live. A change to check.py itself needs an extra careful look, because it could switch the check off.

**The facts come from PIVX's code:** 10 PIV for each block with 6 for a masternode and 4 for the staker, one block a minute, 600 blocks before coins can stake, 10,000 PIV for a masternode, and a budget round every 43,200 blocks.

**To see it,** download this folder and open `index.html`. **To change it,** edit the text between the tags. The colours are at the top of [style.css](style.css).

## Still to do

- Someone who has the logo and the brand rules should check the look.
- Exchanges aren't listed, because the list goes out of date. Who can keep it right?
- The help page needs named people for reporting a security problem.
- Other languages.
- News: do we want it here, or only on the forum?
