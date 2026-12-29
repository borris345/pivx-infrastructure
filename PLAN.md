# A proposal: nothing in PIVX should depend on one person

**This is only a proposal. Nothing is decided, nobody has been given a job, and nothing is being taken over.** PIVX's GitHub, website and servers stay with the people who run them now. Please say what you'd change.

**Your coins are safe and the blockchain keeps running either way.** This is about the services around it: how new wallets find the network, the servers behind two wallet tools, the website and the code.

Checked on 29 December 2026 against the public code and the live services. **?** means we don't know.

**We want Fuzzbawls to stay.** They've kept many of these services going for years, and what they run stays theirs. But PIVX shouldn't depend on any one person, so this looks at what would happen if somebody had to stop.

## What this would fix

**Today, parts of PIVX stop working when one person stops.** With this, somebody else could carry on the same day, whoever it is.

## A middle ground

Some people want masternode votes to decide everything. Others say that votes are only about money. PIVX has [argued about this for years](https://forum.pivx.org/threads/is-the-masternode-vote-the-final-vote.868/), and meanwhile many parts still have no backup. So this is what both sides could live with:

1. **Votes decide money,** as they do today.
2. **The people who do the work decide the rest.** What you look after, you keep. A vote can stop somebody's funding, but it can't take away their role, servers or access.
3. **A vote about anything else is advice.** If the people who do the work decide differently, it helps if they say why on the forum, within about 14 days.
4. **In return, there are three requests,** so that nothing depends on one person:
   - a second person for every part, who can step in the same day. [The job list](JOBS.md) shows which parts still need one
   - nothing new that everybody uses is in one person's own name. What somebody already owns stays theirs
   - 60 days' notice before anybody stops

**These are requests. Nobody has agreed to them yet.**

| | What they'd get | What they'd be asked for |
|---|---|---|
| **People who do the work** | They keep what they run, and decide how it's done | The three requests above |
| **Masternode owners** | The same votes about money as today, and services that don't disappear overnight | To see a vote about anything else as advice |
| **Stakers** | Nothing yet. But [a vote where everybody gets a say](../../blob/idea-staker-vote/ideas/governance.md) works in a private test network now. That page also has an idea for much later, where those votes would count for money too. It would need a network upgrade, and it isn't part of this proposal | To start with a vote that's only advice |

**What if somebody says no?** Then that's their choice. Nobody can be forced, and this proposal doesn't try to. Masternode owners can already ask about these things before they vote, and everybody decides for themselves. That needs no new rule.

**The weak spot:** it only works if people keep their word. If somebody doesn't want a second person, that's up to them. Anybody can still run another server next to theirs, as they can today.

Who decides what:

| Decision | Who decides |
|---|---|
| **Money** | Masternode vote, as today |
| **This project's own scripts and guides** | The automatic tests. A script from somebody new also needs a person who can read code |
| **A server** that somebody runs | Whoever runs it. The request is 60 days' notice before it stops |
| **PIVX's GitHub,** and what goes into the code | The people who own and maintain it, as today. A suggestion: a second person checks every change |
| **Moving** the code, the website or the downloads | The people who look after them, as today. A suggestion: talk about it in public first |
| **The chain's rules** | The developers write them, and everybody who runs a node decides by updating or not, as today |
| **An emergency,** such as a stolen login | Whoever runs that part, together with their second person. They tell everybody what happened |

**The same problem is in many places:** one person is away, or leaves without giving anybody else access, and something stops or gets locked.

| Part | Today | If they're away, or leave without giving access | The idea |
|---|---|---|---|
| **DNS seeders** | One person runs every one that works | New wallets struggle to connect | At least three, run by different people |
| **SPMT and PET4L servers** | One person runs all three | Both tools stop working with their built-in servers | At least two, run by different people |
| **The names they use** | One person owns them | Nobody can change or renew them, and a stranger can buy a name that has run out | Two people can change each new name, and the seeders use two different domains |
| **The monthly budget** | One person submits it every month | Nobody gets paid that month | A second person is ready every month |
| **PIVX Core on GitHub** | One person let in 27 of the 28 changes of the last two years. Fuzzbawls says it has had several owners for many years, so part of this may be covered | A change needs the checks and somebody's approval, so nothing goes in, not even an urgent fix. And nobody can let new people in | At least three people who can approve changes, and at least two owners who can give somebody access. Nobody approves their own change |
| **SPMT and PET4L on GitHub** | One person let in all 7 changes of the last two years | The same | The same |
| **Releases and packages** | One person signs for Mac, and is the only member of the team behind the Ubuntu packages | No new version for Mac or Ubuntu. A new account starts from zero, and people have to switch by hand | Two people can do each one |
| **Files needed to build Core** | Some come from one person's page | Nobody can build Core | Kept in at least two places. [Done](../../releases/tag/build-files) |
| **The main explorer** | Its program is in one person's own GitHub account | Nobody else can fix it there. There's a second explorer, run by other people | Somebody else who knows the program |
| **MyPIVXWallet** | Two people let changes in | It keeps going | **This is how it should be** |
| **The website, its domain, the forum and Discord** | We don't know. `pivx.org` is paid until December 2030 | Nobody can change, fix or renew them | A second person for each |
| **The network's switches (sporks)** | One key turns some of the network's features on and off | If the key is lost, nobody can use them | Several keys, held by people from different teams, and more than half of them have to agree. Dash already made this, and it can start with PIVX 6.0 |
| **This project** | One owner. **It has the same problem** | Nothing goes in, nobody else can get in, and nobody can open the hidden backups | Three to five owners from different teams, and two other people keep copies |

Who let changes in was counted on GitHub on 29 December 2026, over the last two years.

Anybody can always switch off their own server. So nothing may depend on only one.

## When somebody leaves

People stop for all kinds of reasons: no funding, no time, illness. **A failed funding proposal doesn't remove anybody.** There may simply not have been enough in the budget. They can carry on for as long as they want.

1. **They're asked for 60 days' notice,** also after a failed proposal, so that somebody else has time to set something up. It's a request, and nobody has to work without pay. Sometimes notice isn't possible, for example with an illness.
2. **The second person steps in straight away.** They already have their own working login, or run the second server. Any key that only one person had is replaced, and the new one is published.
3. **Then somebody new becomes the second person,** within about 30 days. Whoever looks after the part now picks them, in public. Anybody can put themselves forward on the forum.

Nobody new should look after more than two parts. What you look after today, you keep.

## What about people with a lot of masternodes?

They have the same say over money as today. They get no extra say over anything else, because there a vote is only advice. Votes count masternodes, not people, and nobody can see who owns which. So look at how many masternodes voted, and at what stakers say once they can vote too.

## What Fuzzbawls has said

On 28 December, [on the forum](https://forum.pivx.org/threads/core-devops-fuzz-q4-2026.3036/): if their proposal fails, the DNS seeders and the SPMT/PET4L servers will be shut down. They said they don't want this to happen, that they will keep their access to GitHub, and that it won't lead to unnecessary code changes. They have run these services for years, own the domains they use, and are free to stop.

On 29 December, in the same place: the GitHub has had several owners for many years, so its administration is already covered if somebody can't go on. Who owns it isn't decided by masternode votes, on purpose. The servers are their own property, and nobody can claim them. **This proposal doesn't try to.** The idea is only that other people could run new ones next to them.

Eric_Stanek, who doesn't want votes to decide more than money, wrote in the same place that a plan for when somebody suddenly can't go on is fair, and that every PIVX account should have one. They also wrote that this is something else than a hand-over plan after a failed vote, and they're against that. This proposal doesn't ask anybody to hand over what's theirs. It asks for a second person.

## What would break

| | What happens |
|---|---|
| **New wallets** | Struggle to connect. The only working DNS seeders are Fuzzbawls'. Most of the backup list inside Core no longer works. With a new seeder, [one line in the settings](SETUP-GUIDE.md#part-2-a-dns-seeder) fixes it |
| **Wallets and nodes already running** | Should carry on, because they remember other nodes |
| **SPMT and PET4L** | Lose their built-in servers. Users can add another by hand, or use their own node |
| **Monthly payouts** | Nobody gets paid if nobody submits the budget. Fuzzbawls has been doing it, but [anyone can](BUDGET-FINALIZATION.md) |
| **Later on** | Fuzzbawls also handles most code reviews, Mac releases, Ubuntu packages, the Snap package and translations. [Each could use a second person](JOBS.md#code-and-releases) |

## 1. Before 5 January

**These are suggestions. Each one needs somebody who wants to do it.**

1. **Submit the budget.** It opens at about 04:35 UTC on 5 January and pays out on 7 January. Fuzzbawls has been doing this. **A second person is needed** who checks at 12:00 UTC on 5 January, and does it if it's still missing. [How to do it](BUDGET-FINALIZATION.md)
2. **Try one new DNS seeder and one new wallet server,** next to the ones there are now. Both need somebody to run them. [Every step is here](SETUP-GUIDE.md)
3. **Get Liquid369's seeder answering again.** Its address is already inside Core 5.6.1, so it helps today's wallets without anybody doing anything.
4. **Save the files that building Core needs.** Some can only be downloaded from `depends.pivx.org` or from Fuzzbawls' personal GitHub page. **Done:** [a checked copy of every file](../../releases/tag/build-files) is refreshed each week.
5. **Ask the GitHub owners one question:** if one person stops, can changes still be checked, go in and get released? Yes or no is enough. Please don't post names.

## 2. New servers

The idea is to have at least three DNS seeders and two wallet servers next to the ones there are now, run by different people with different hosting companies. **[SETUP-GUIDE.md](SETUP-GUIDE.md) has every step** for wallet servers and DNS seeders. The servers that run now stay Fuzzbawls'.

- **Wallet servers** for SPMT and PET4L
- **DNS seeders** for mainnet, and at least one for testnet, which has no backup list at all
- **Explorers.** `explorer.pivx.org` and `explorer.pivxla.bz` both work and gave the same answers when compared, so this is less urgent

Use a domain that PIVX controls, with more than one person able to change it. Then a server can be replaced without everyone updating their wallet.

## 3. GitHub

**PIVX's GitHub stays where it is, with the owners it has.** Fuzzbawls says it has had several for many years, and that votes don't decide who they are. This proposal doesn't change that.

**The problem it's about:** a change only goes in after the checks and somebody's approval. If the people who can approve are away, nothing goes in, not even an urgent fix. If they leave without giving somebody else access, nobody can let new people in either. That can happen without anybody meaning harm, for example through an illness.

What it takes, so that one person being away never stops it:

- **At least three people who can approve changes,** because nobody approves their own
- **At least two owners** who can give somebody new access
- **At least two people who can make and sign a release**

Maybe that's already the case. It's up to today's owners, and nobody has to hand anything over. There's only one question to them: **if one person is away or leaves, can changes still go in and get released?** Yes or no is enough. Please don't post names.

The copies are only for an emergency, for example if nobody can get into PIVX's GitHub any more. Then these would be the steps:

1. Every repository already has a copy. [The list](FORKS.md)
2. PIVX's developers decide together, in public, where to carry on, with at least two owners from the start. Keep the licences and credit, and say openly what it is.
3. Require a second person to approve every change to Core, owners included.
4. Make the main copies stand on their own (*Settings > General > Leave fork network*) before anyone copies them or opens issues there. It deletes the copy's issues and pull requests, can't be undone, and only works for public copies under 1 GB that nobody has copied.
5. Turn on *Actions* and *Issues*, which GitHub usually leaves off in copies.

Copying a repository leaves out its issues, comments, wiki and downloads. We [save those separately](FORKS.md) once a month.

**Don't release a wallet from the copies until at least two developers can review Core changes.** A badly checked wallet can lose people's money.

## 4. Wallet updates

**These are suggestions for PIVX's developers. They decide if and when any of it happens.**

**Core.** Seeder addresses are built in, so new seeders only help once there's an update.

- Make a small update to the current version. The `5.6` branch is exactly 5.6.1, so start there. Don't make people wait for 6.0, but put the same changes in it.
- **Don't change any chain rules**, so old and new wallets stay on the same chain.

| Where in Core | What to change |
|---|---|
| `src/chainparams.cpp` (`vSeeds`) | Add the new seeders |
| `src/chainparamsseeds.h` | A fresh list of nodes. The new seeders can produce it |
| `master` branch: `contrib/install_db4.sh` | Downloads files from Fuzzbawls' personal GitHub page, and the automatic builds use it. Copy those files into the repository |
| `Cargo.toml`, `Cargo.lock`, `.cargo/config.offline` | Links to PIVX's GitHub, only if it ever has to move |
| `build-aux/snap`, `contrib/debian`, `doc/` | Contacts and links |
| `5.6` branch: `.github/workflows` | Asks for build machines GitHub has since retired. Use the newer settings from `master` |
| `5.6` branch: `depends/packages` | Boost, qrencode and zlib can only be downloaded from `depends.pivx.org` now. We [keep a second copy](../../releases/tag/build-files). The links still need updating |

Fuzzbawls' key stays in `contrib/gitian-keys`. It's needed to check releases.

**SPMT and PET4L.** Liquid369 has been refreshing both (the `2026_spmt_refresh` and `2026_pet4l_refresh` branches in their copies), so offer to help with that instead of starting again. The new wallet servers need adding to `src/constants.py`.

**Releases.** At least three people build the same version and compare results before anyone signs.

**6.0 is different.** It changes the network's rules, and every masternode has to upgrade. Two competing versions could split the chain, so it needs everyone's agreement, Fuzzbawls included.

## 5. The website

`pivx.org` is out of date, and it's where people get their wallet, so it matters as much as GitHub. It runs on WordPress and its code isn't public, so it can't simply be copied.

- [vampyren](https://forum.pivx.org/threads/vps_expenses_2027_jan-dec_-1.3055/) pays for the servers, and said in November they wouldn't mind somebody else doing it. Liquid369 and Jeffrey offered to look for cheaper servers, so ask them first.
- **A suggestion:** [ready-made changes](../../pull/7) for the site as it is now. Whoever looks after it can approve them one by one and paste them in. Later its text could move to GitHub, like the text of `docs.pivx.org`. Then every change is a pull request that only needs a click.
- It only goes on `pivx.org` if the people who look after the site want it. Everybody can say what they think first.
- The text of `docs.pivx.org` is already public, and has been copied.
- [PIVX Hub](https://forum.pivx.org/threads/pivx-hub-launch.3069/), a checked directory of PIVX links by m13727, covers part of this already. Work with them rather than repeating it.

## 6. What can't be copied

There's no copy of these, and they stay with the people who have them now. The only question to them is **whether each one has a trusted second person**:

- the `pivx.org` domain and its DNS
- the forum and Discord
- PIVX's social media accounts
- the spork key, which can switch some network rules on and off without an update

**Please don't post in public who holds what.** It tells scammers who to go after. "Yes, it has a backup" is enough.

## 7. If PIVX's GitHub ever had to move, what would people need to do?

| | What they need to do |
|---|---|
| **People with a normal wallet** | Nothing at first. Later, update from the address given on `pivx.org` |
| **SPMT and PET4L users** | Add a new server, or update when the new version is out |
| **Masternode owners** | Nothing at first. Update when the small release is out |
| **Exchanges and services** | Nothing urgent. It's the same coin on the same chain. They need to know where new versions will be and which keys sign them |
| **Other wallets, explorers and price sites** | Change their links |

Nothing is planned, so there's nothing to tell exchanges now. Telling them something too early could make an exchange remove PIVX for no reason. If there ever is something, Jeffrey might be the right person, if they want to.

A move would only be finished when `pivx.org`, exchanges and services point to the new place. So it would only make sense if the developers agree in public first. A masternode vote about it is advice.

## Other work going on

[Sovelo-dev](https://github.com/Sovelo-dev/pivx-core-upgrades) is building new features for Core with AI. Their notes call them test builds, "not for real wallets". It's separate from this proposal and doesn't replace any servers. They're welcome here, and useful fixes can be suggested one at a time and reviewed like anything else. This proposal doesn't include any changes to the chain's rules.

## The main risks

- **Two GitHubs.** PIVX's own GitHub is the real one, and the copies are only a backup. People could still mix them up, and scammers could use that. Publish the signing keys in several places first.
- **No reviewers.** Then the copies are only a backup.
- **A rushed move.** Exchanges could react badly. That's one more reason why this proposal doesn't move anything.
- **The same problem again.** Nobody should end up running everything, whoever it is.
