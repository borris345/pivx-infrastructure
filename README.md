# PIVX shared infrastructure

A proposal, and the scripts to go with it, so that PIVX's servers, website and code never depend on one person.

**Your coins are safe. You don't need to move them or download anything.** Anyone who asks for your coins, recovery words or private key is a scammer. This is about the services around PIVX, not the coin or the blockchain.

**This is only a proposal. Nothing is decided, nobody has been given a job, and nothing is being taken over.** None of these servers are live, and everything needs checking. It was written with Claude (AI), and it isn't an official PIVX project. PIVX's own GitHub is the real one: https://github.com/PIVX-Project

PIVX is a DAO, so nobody is in charge here. The people who look after a part of PIVX today keep it. This is a safety net, in case part of it gets switched off, and a way for more people to join in.

## What's here

| | |
|---|---|
| [SETUP-GUIDE.md](SETUP-GUIDE.md) | **Start here to run a server.** Every step, for people who don't write code |
| [PLAN.md](PLAN.md) | **The proposal.** What could break, and what could be done about it |
| [The ideas](#the-ideas) | **Seven ideas to talk about,** each in its own pull request |
| [JOBS.md](JOBS.md) | What people do for PIVX, and where a second person is needed |
| [BUDGET-FINALIZATION.md](BUDGET-FINALIZATION.md) | **Urgent, needed from 5 January.** How to make sure proposals get paid |
| [server-scripts](server-scripts) | Scripts that secure a server and set up each service |
| [PROPOSAL.md](PROPOSAL.md) | Draft proposal for masternode owners |
| [FORKS.md](FORKS.md) | Backup copies of PIVX's repositories, in case an original is ever lost |

## The ideas

Each one is a pull request, so everybody can read it, comment on it and suggest changes. They're only ideas.

| | |
|---|---|
| **Governance** | [A vote where everybody gets a say](../../pull/6): stakers, users, people who work for PIVX, and masternodes. It works in a private test network. [How it works, and the four designs from 2017](../../blob/idea-staker-vote/ideas/governance.md) |
| **Working together** | [How people could work together](../../pull/2), with nobody in charge |
| **A faster first sync** | [Not repeating a slow calculation](../../pull/3) for every block |
| **Less memory** | [Where a node's memory goes, and what helps](../../pull/4) |
| **Improvements** | [Ideas from Bitcoin Core, Dash and Zcash](../../pull/5), and PIVX's own unfinished work |
| **The website** | [22 ready-made changes for pivx.org](../../pull/7) |
| **What's there already** | [What PIVX already has](../../pull/8), so that nobody builds things twice |

## How to help

- **Be a second person for something.** You don't need to be a developer for a lot of it. Look in [JOBS.md](JOBS.md), and say what you'd like to help with in the [sign-up issue](../../labels/sign-up), or on the [forum](https://forum.pivx.org) if you don't use GitHub. The people who do these jobs now keep them.
- **Check something.** Read a script or a page and tell us what's wrong: open an [issue](../../issues), or send a pull request with the fix.
- **Try a script** on a test server and say what happened, even if it worked.

**Found a security hole? Don't post it in public.** [Report it privately](SECURITY.md).

## How changes get in

- **Every pull request and every fix explains itself in plain words:** what's wrong today, what changes, the drawbacks, and how it was tested. An automatic check looks for all four.
- **Keeping PIVX running** (these server scripts and guides) goes in as soon as the automatic tests pass, because it's needed quickly. A script from somebody new also needs a person who can read code.
- **New ideas, and every change to a wallet or PIVX Core,** even an urgent one, wait as [pull requests](../../pulls?q=is%3Aopen+label%3Aidea) until someone else has checked them. Nobody approves their own.
- **This project has the problem it's about:** only one person can let changes in. If they're away, everything waits. So it needs more owners too.
- **A new name in [servers.json](server-scripts/servers.json)** waits until someone else has checked who runs it, because people trust that list.

## Before a server goes live

1. At least two people, not counting whoever wrote it, have read the script and run it on a test server.
2. Every service has one person running it and a second person who can step in.
3. No server holds coins, wallet keys or masternode keys.

The scripts and text here can be used by anyone, under the [MIT licence](LICENSE).
