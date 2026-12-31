# Ready-made changes for pivx.org

These are only suggestions for the people who look after pivx.org. Nothing goes on the site unless you want it. Just say which numbers are OK, and paste the new text. Checked on 29 December 2026.

### 1

[Unstable release](https://pivx.org/wallets/unstable), first paragraph

**Now:** "Participate in testing the latest PIVX Core Wallet unstable release"

**New:** Add this above it, and link "Release Notes" to [this version](https://github.com/PIVX-Project/PIVX/releases/tag/v6.0.0-alpha.0) instead of 5.6.1.

```
For testing only. This version is for the PIVX test network. Start it with -testnet, and don't use it with real PIV. For your real coins, use the stable release.
```

**Why:** [The release itself](https://github.com/PIVX-Project/PIVX/releases/tag/v6.0.0-alpha.0) says so.

### 2

[Avoiding scams](https://pivx.org/avoiding-scams), "Discord", last point

**Now:** "ever dump your privkey and share with a 3rd party"

**New:**

```
Do NOT, under ANY CONDITION, share your seed phrase, your private key or your wallet.dat file with anybody. Nobody from PIVX will ever need them.
```

**Why:** The seed phrase and [the wallet file](https://forum.pivx.org/threads/pivx-best-practices.750/) are missing.

### 3

[Avoiding scams](https://pivx.org/avoiding-scams), "Wallets", first two points

**Now:** "Only download wallets from the official PIVX GitHub repository" and "is signed"

**New:**

```
Only download PIVX Core from the official PIVX GitHub repository. Open MyPIVXWallet only at https://mypivxwallet.org or https://app.mypivxwallet.org
```

```
Before you install PIVX Core, compare the SHA-256 checksum of your file with the one in SHA256SUMS.asc on the same release page. If they're different, don't open the file.
```

**Why:** MyPIVXWallet isn't in that repository, and the Windows installer is [called "unsigned"](https://github.com/PIVX-Project/PIVX/releases/tag/v5.6.1).

### 4

[Cold staking](https://pivx.org/cold-staking), "Hardware Wallet Tool PET4L", first sentence

**Now:** "developed by the PIVX core developers for Ledger and Trezor"

**New:**

```
PET4L is a tool from PIVX developers for Ledger hardware wallets. Please don't use a Trezor for PIVX, because Trezor no longer supports it. Never use a Trezor address for cold staking: you may not be able to get the coins back out.
```

**Why:** [Trezor removed PIVX](https://github.com/trezor/trezor-firmware/commit/c6e78e525a2b6d34b321891f88f29fd2b0372381), and [the Ledger guide](https://forum.pivx.org/threads/how-to-setup-cold-staking-with-ledger-hardware-wallet.650/) has this warning too.

### 5

[User guides](https://pivx.org/user-guides) and [Masternodes](https://pivx.org/masternodes), the card "Masternode Hosting"

**Now:** "How to host a PIVX masternode if you are using Linux - CLI"

**New:** Link it to `https://docs.pivx.org/masternodes/masternodes`. On Masternodes you can remove it: the card beside it opens the same guide.

**Why:** [The old guide](https://forum.pivx.org/threads/how-to-host-a-pivx-masternode-if-you-are-using-linux-cli.707/) installs 5.5.0, but [5.6.0 was mandatory](https://github.com/PIVX-Project/PIVX/blob/v5.6.1/doc/release-notes/release-notes-5.6.0.md).

### 6

[Proof of Stake](https://pivx.org/proof-of-stake) and [User guides](https://pivx.org/user-guides), "How can I receive PIVs as the rewards..."

**Now:** "move coins to your wallet, hold, and unlock your wallet for staking"

**New:**

```
Send PIV to a normal address in your PIVX Core wallet (it starts with D) and wait for 600 confirmations, which takes about 10 hours. Then click the padlock. If your wallet has no password yet, it asks you to set one first. Write it down, because without it you lose your coins. Click the padlock again, choose "Staking Only", and leave the wallet open and online. Don't choose "Unlock Wallet" for this, because then anybody at your computer could send your coins. Coins on a SHIELD address don't stake. The more coins you stake, the more often you're likely to get a reward, but rewards aren't guaranteed.
```

**Why:** The [600 confirmations](https://pivx.org/coin-specs) are missing, and SHIELD staking is [still to come](https://pivx.org/roadmap).

### 7

The same two pages, "What is Staking?"

**Now:** "locking your coins for any time period set by you"

**New:**

```
Staking means leaving your wallet open, online and unlocked for staking, so that your coins help to create new blocks. When your wallet creates a block, you get 4 PIV. Your coins aren't locked, and you can spend them whenever you want. Only the coins that just won a block have to wait for 100 confirmations, which takes a bit under two hours.
```

**Why:** The only waiting times are the ones in [Coin Specs](https://pivx.org/coin-specs).

### 8

[SHIELD](https://pivx.org/privacy-protocol), "Complete Privacy Where It Matters"

**Now:** "both the sender and receiver's data and the transaction value are hidden"

**New:**

```
When you pay from one SHIELD address to another, the sender, the receiver and the amount are hidden. If a normal address is involved, at least part of the payment is public.
```

**Why:** [The same page](https://pivx.org/privacy-protocol) says that normal payments are public.

### 9

[Home](https://pivx.org/), second and third slide

**Now:** "Instant Transactions" and "Earn rewards securely with SHIELD"

**New:**

```
Fast and Secure
A new block arrives about every minute, so most payments are confirmed quickly. Fees are very small.
```

```
Secure the Network and Earn Rewards
Earn rewards by staking your PIV or running a masternode, and help to keep the network safe.
```

**Why:** [Instant payments (SwiftX) were removed](https://github.com/PIVX-Project/PIVX/blob/v5.6.1/doc/release-notes/release-notes-5.0.0.md#swiftx-removed), and SHIELD coins [can't stake yet](https://pivx.org/roadmap).

### 10

[Why PIVX](https://pivx.org/why-pivx), "Fast & Low-Cost Transactions", and [Economics](https://pivx.org/economics) and [User guides](https://pivx.org/user-guides), "How Fast Is A PIVX Transaction?"

**Now:** "in less than a second" and "after 6 confirmations"

**New:**

```
Send and receive PIV for a tiny fraction of a PIV. A payment usually shows up within seconds, and a new block arrives about every minute.
```

```
A payment usually shows up within seconds, and a new block arrives about every minute. In PIVX Core you can spend the coins after 1 confirmation, or after 5 on a SHIELD address. Exchanges and shops may ask for more.
```

**Why:** It's 1 in [Coin Specs](https://pivx.org/coin-specs), and 1 or 5 in [the code](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/qt/walletmodel.cpp#L643).

### 11

[Masternodes](https://pivx.org/masternodes), "Third Party Masternode Services", first paragraph

**Now:** "maintain a hot wallet to service your cold staking"

**New:**

```
If you don't want to run a server yourself, there are third-party services that can host your masternode for you. Your 10,000 PIV always stay in your own wallet. Never send them to a hosting service.
```

**Why:** It's the text from [Cold staking](https://pivx.org/cold-staking).

### 12

[Masternodes](https://pivx.org/masternodes), "Decentralized Governance", and [Governance](https://pivx.org/governance), "Decentralized Voting", second sentence

**Now:** "The voting process is decentralized and anonymous"

**New:**

```
Everybody can see how each masternode voted, but the blockchain doesn't say who owns it.
```

**Why:** [PIVX Core](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/rpc/budget.cpp#L320) shows every vote with its masternode.

### 13

[Governance](https://pivx.org/governance), "Community Treasury", first sentence, and [Proposals](https://pivx.org/proposals), before the number under the list

**Now:** "compared to 'No' votes (10%)" and "Positive votes required to pass:"

**New:**

```
Every month, up to 432,000 PIV can go to proposals. A proposal passes when its Yes votes minus its No votes are more than 10% of all masternodes.
```

```
To pass, Yes votes minus No votes must be more than:
```

**Why:** [The code](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/budget/budgetproposal.cpp#L211) counts it like that.

### 14

[Masternodes](https://pivx.org/masternodes), [User guides](https://pivx.org/user-guides) and [Cold staking](https://pivx.org/cold-staking), "Minimum Hardware Requirements"

**Now:** "only ~18GB" and "30 GB of storage space"

**New:** On Cold staking, change 30 GB to 50 GB. On the others, replace the sentence:

```
PIVX Core needs at least 25 GB of free space for the blockchain, and it keeps growing, so 50 GB is a safer choice.
```

**Why:** [PIVX Core](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/qt/intro.cpp#L26) asks for 25 GB, and [the docs](https://docs.pivx.org/masternodes/masternodes) for 50 GB.

### 15

[Economics](https://pivx.org/economics), "Inflation Model" and "PIVX Supply Inflation"

**Now:** "around 12.68%" (twice) and "approximately 20 years to double"

**New:** `of at most 9.6% (as of December 2026)` in both places. Instead of the two sentences about doubling:

```
If every monthly budget were paid out in full, it would take a little more than 10 years to double today's supply. With no budget payments at all, it would take about 21 years. Burned fees make it slower still.
```

**Why:** The page's own 10,512,000 PIV a year, divided by [today's 109,453,880](https://explorer.pivxla.bz/api/v2).

### 16

[Coin Specs](https://pivx.org/coin-specs), "Time to ENABLE" and its note

**Now:** "600 minutes" and "every 5 minutes for 10 hrs"

**New:** `10 minutes` and

```
A new masternode sends a heartbeat every 5 minutes, and is enabled after about 10 minutes.
```

**Why:** [The code](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/masternode.cpp#L21) says 600 seconds.

### 17

[Coin Specs](https://pivx.org/coin-specs), "User Data Protection", first two numbers

**Now:** "512 B" and "60"

**New:** `About 2.4 KB` and `About 5`

**Why:** [A real SHIELD payment](https://explorer.pivxla.bz/tx/658560bb9ff5bd4029835d2fc382bf9bcbb2ddb52ed772470e1fc877ed319638) has 2,365 bytes, and [a block fits 750,000](https://github.com/PIVX-Project/PIVX/blob/af60f19642c6356061049df253e8036e81879f4e/src/consensus/consensus.h#L21).

### 18

[Wallets](https://pivx.org/wallets) and [Unstable release](https://pivx.org/wallets/unstable), under the macOS downloads

**Now:** "Supported macOS versions are 10.10 and higher."

**New:** `Supported macOS versions are 10.12 and higher.`

**Why:** [Changed in 5.3](https://github.com/PIVX-Project/PIVX/blob/v5.6.1/doc/release-notes/release-notes-5.3.0.md).

### 19

[User guides](https://pivx.org/user-guides), the cards "What is PIVX?" and "Android"

**Now:** "PIVX short breakdown" and "How to setup the PIVX wallet on Android"

**New:** Link the first to `https://pivx.org/why-pivx`, and the second to `https://mypivxwallet.org/` with this text:

```
On your phone
MyPIVXWallet works in the browser of your phone
```

**Why:** [The first](https://forum.pivx.org/threads/what-is-pivx.786/) says PIVX isn't private yet. The [Android wallet](https://github.com/PIVX-Project/PIVX-Android/commits) was last changed in January 2020.

### 20

[Ambassador Program](https://pivx.org/ambassador-program)

**Now:** "Apply now", "View details" (4 times), "Talents & Skills" and "Rewards & Recognition"

**New:** Link "Apply now" to `https://discord.pivx.org/`, and remove the other six links.

**Why:** People apply on Discord, and the [contact form](https://pivx.org/contact-us) isn't ready. The other six [open the same page again](https://pivx.org/ambassador-program/rewards).

### 21

[Roadmap, Wallets](https://pivx.org/roadmap/wallets) and [Community](https://pivx.org/roadmap/community)

**Now:** "PIVX is planning to add", "by 2026" and "in 2022"

**New:** Remove the two dates. On Wallets:

```
MyPIVXWallet, the PIVX web wallet, supports SHIELD. You can send and receive private payments in your browser, without PIVX Core.
```

**Why:** [MyPIVXWallet](https://mypivxwallet.org/) already has SHIELD.

### 22

Spelling:

| Page | Now | New |
|---|---|---|
| [Home](https://pivx.org/) | contaning | `containing` |
| [Merchants](https://pivx.org/merchant-integration) | accomodations | `accommodations` |
| [Tipping](https://pivx.org/tip-pivx) | lower then | `lower than` |
| [Tipping](https://pivx.org/tip-pivx) | Open you | `Open your` |
| [Regulatory](https://pivx.org/regulatory) | an user | `a user` |
| [Team](https://pivx.org/team) | Teams main | `The team's main` |
| [Terms](https://pivx.org/terms-of-use) | not to agree | `not agree` |
| [Terms](https://pivx.org/terms-of-use) | interrupted | `uninterrupted` |

## How to say yes

Reply with the numbers in the pull request or on the forum.

## Later, if you like

The text of docs.pivx.org is [already on GitHub](https://github.com/PIVX-Project/PIVX-Doc-Website-Content). If the text of pivx.org was there too, every change could come as a pull request that you approve with one click. [A simple draft of such a site](README.md) is ready to look at.
