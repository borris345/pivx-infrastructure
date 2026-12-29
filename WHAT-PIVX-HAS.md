# What PIVX already has

**Look here before building anything.** PIVX has about 90 projects, and a lot of good work that few people know about.

*Written with AI by reading the code and project pages in December 2026, and not checked by the people who made them. If yours is described wrongly, please correct it.*

## Already solved

| If you need | Use this |
|---|---|
| A wallet that is ready quickly | [MyPIVXWallet](https://github.com/PIVX-Labs/MyPIVXWallet). It asks servers instead of checking the whole chain. An even smaller download is [written and waiting for testers](https://github.com/PIVX-Labs/MyPIVXWallet/pull/620) |
| Fast private sync in another wallet | [pivx-bridge](https://github.com/PIVX-Labs/pivx-bridge) and [pivx-shield](https://github.com/PIVX-Labs/pivx-shield). There is a newer copy of the bridge at [alexxiy/pivx-bridge](https://github.com/alexxiy/pivx-bridge) |
| Wallet parts for a new app | [pivx-wallet-kit](https://github.com/PIVX-Labs/pivx-wallet-kit) |
| An explorer, or voting history | [rusty-blox](https://github.com/Liquid369/rusty-blox) |
| A mobile wallet | [PIVXie](https://github.com/alexxiy/PIVXie) |
| Payments for a shop | [pivx-merchant-kit](https://github.com/PIVX-Labs/pivx-merchant-kit) |
| A status page, with alerts | [Labs-Pulse](https://github.com/PIVX-Labs/Labs-Pulse) and [Pulse-Notifier](https://github.com/Luke-Larsen/Pulse-Notifier) |
| Setting up test network servers | [pivx-ansible](https://github.com/Liquid369/pivx-ansible) |

## Not solved yet

- **A faster first sync for PIVX Core.** [Help has been wanted since 2019](https://github.com/PIVX-Project/PIVX/issues/972). There is [a first idea here](../../pull/3).
- **Unfinished work in PIVX Core.** There are [open pull requests](https://github.com/PIVX-Project/PIVX/pulls) worth finishing before starting something new.

## Every project


### PIVX-Project

| Project | What it does |
|---|---|
| [bitcoinjs-lib](https://github.com/PIVX-Project/bitcoinjs-lib) | A copy of the popular JavaScript Bitcoin library (version 7) with a PIVX add-on for addresses and network settings. |
| [bls-signatures](https://github.com/PIVX-Project/bls-signatures) | PIVX's copy of the Chia BLS signature library, which lets many signatures be joined into one and lets a group sign together. |
| [btchip-python](https://github.com/PIVX-Project/btchip-python) | A copy of Ledger's older Python library for talking to Ledger hardware wallets. |
| [electrumx](https://github.com/PIVX-Project/electrumx) | Server for Electrum-type wallets. The newer private-transaction work is in the `sapling_integration` branch and in Liquid369/electrumx-1. |
| [gitian.sigs](https://github.com/PIVX-Project/gitian.sigs) | Holds the signed statements of the people who build PIVX Core releases. |
| [librustzcash](https://github.com/PIVX-Project/librustzcash) | PIVX's copy of the Zcash Rust libraries that do the maths for private transactions, with the unneeded Orchard part removed from the main crate. |
| [Official-PIVX-Graphics](https://github.com/PIVX-Project/Official-PIVX-Graphics) | The official PIVX logos and brand guide from 2017, as files for print, screen, icons and one intro video. |
| [PET4L](https://github.com/PIVX-Project/PET4L) | Emergency desktop tool (Python, version 0.1.3a) that finds coins on a hardware wallet's addresses through a block explorer, signs on the device and broadcasts through a PIVX node. |
| [PIVX](https://github.com/PIVX-Project/PIVX) | PIVX Core: the full node, desktop wallet and command-line tools that define the network rules; everything else in PIVX depends on it. |
| [PIVX-Android](https://github.com/PIVX-Project/PIVX-Android) | Android wallet (version 3.1.4) built on the PIVX Java light wallet library. |
| [PIVX-BlockExplorer](https://github.com/PIVX-Project/PIVX-BlockExplorer) | PIVX version of Trezor's Blockbook: a block explorer website and data service written in Go, running beside a PIVX node. |
| [pivx-detached-sigs](https://github.com/PIVX-Project/pivx-detached-sigs) | Holds the separate code-signing files that are attached to PIVX Core apps after they are built. |
| [PIVX-Doc-Website-Content](https://github.com/PIVX-Project/PIVX-Doc-Website-Content) | The text and pictures of docs.pivx.org: user guides for wallets, staking, masternodes, proposals and the community, as Markdown pages for the Grav website system. |
| [PIVX-iOS](https://github.com/PIVX-Project/PIVX-iOS) | iPhone wallet, built from the Bread/Dash wallet code, that connects directly to PIVX nodes as a light wallet. |
| [PIVX-NGINX-Proxy](https://github.com/PIVX-Project/PIVX-NGINX-Proxy) | Small nginx script that lets a PIVX node answer remote requests while allowing or blocking chosen commands. |
| [PIVX-Paperwallet](https://github.com/PIVX-Project/PIVX-Paperwallet) | Single web page that creates printable PIVX paper wallets in the browser, with optional password protection (BIP38). |
| [PIVX-SPMT](https://github.com/PIVX-Project/PIVX-SPMT) | Desktop program (Python, version 0.7.0a) that starts and manages many masternodes and casts budget votes while the collateral keys stay on a Ledger or Trezor. |
| [PIVX-Wiki](https://github.com/PIVX-Project/PIVX-Wiki) | An old set of wiki pages with the cold staking design, a zPIV signature design, a list of node commands from version 3.0.6 and a few basic user pages. |
| [PIVXj](https://github.com/PIVX-Project/PIVXj) | A Java library for a light PIVX wallet that connects straight to the network without a full node, based on bitcoinj. |

### PIVX-Labs

| Project | What it does |
|---|---|
| [Batcher](https://github.com/PIVX-Labs/Batcher) | A command-line tool that makes batches of promo codes, can fill them with coins from the user's own node, and saves them to a spreadsheet file. |
| [cold-pool](https://github.com/PIVX-Labs/cold-pool) | A tiny helper for cold staking operators that automatically accepts every new delegation on their PIVX node and publishes simple totals. |
| [Labs-Pulse](https://github.com/PIVX-Labs/Labs-Pulse) | A status page that checks PIVX websites, explorers and wallet servers every minute and shows their uptime as bars. |
| [MPW-playbacks](https://github.com/PIVX-Labs/MPW-playbacks) | Recorded network traffic that lets MyPIVXWallet's automatic browser tests run without contacting live servers. |
| [MPW-Tauri](https://github.com/PIVX-Labs/MPW-Tauri) | An experimental desktop version of MyPIVXWallet that can download, start and use a real PIVX node on the user's own computer instead of public servers. |
| [MyPIVXWallet](https://github.com/PIVX-Labs/MyPIVXWallet) | The main PIVX light wallet: it runs entirely in the web browser, keeps keys on the user's device, and handles public and private (shield) PIV, staking, masternodes and budget votes. |
| [NodeChecker](https://github.com/PIVX-Labs/NodeChecker) | A helper that runs beside a PIVX node, disconnects peers that are far behind, prints a list of good peers, compares the node with public explorers and can email about errors. |
| [Oracle](https://github.com/PIVX-Labs/Oracle) | A price server that collects the PIV price from several sources, drops odd values, averages the rest and keeps a price history. |
| [pivx-agent-kit](https://github.com/PIVX-Labs/pivx-agent-kit) | A small command-line PIVX wallet that also works as a tool server for AI assistants, returning every answer as structured data. |
| [pivx-bridge](https://github.com/PIVX-Labs/pivx-bridge) | A Rust server that sits beside a PIVX node, collects all private transaction data, and hands it to light wallets quickly over the web. |
| [PIVX-Crawler](https://github.com/PIVX-Labs/PIVX-Crawler) | A command-line tool that contacts PIVX nodes directly to count the addresses on the network and warn on Discord when nodes appear to be on different chains. |
| [pivx-merchant-kit](https://github.com/PIVX-Labs/pivx-merchant-kit) | A self-hosted payment processor that creates PIV invoices, watches for payment and tells the shop's own system when it has been paid. |
| [pivx-mn-manager](https://github.com/PIVX-Labs/pivx-mn-manager) | An early desktop app for listing servers and masternodes; today it checks masternode status and exports the list, while its advertised automatic server setup and voting are not connected to the screen. |
| [PIVX-Promos](https://github.com/PIVX-Labs/PIVX-Promos) | A small JavaScript library that turns a promo code into a PIVX private key through millions of repeated calculations, so a code can carry coins. |
| [pivx-rpc-rs](https://github.com/PIVX-Labs/pivx-rpc-rs) | A Rust library that lets programs talk to a PIVX node with ready-made commands, typed answers, retries and request limits. |
| [pivx-shield](https://github.com/PIVX-Labs/pivx-shield) | The library that does PIVX private (shield) transactions in a web browser: it makes addresses, finds the user's private coins in blocks, and builds and proves private transactions. |
| [pivx-wallet-kit](https://github.com/PIVX-Labs/pivx-wallet-kit) | A shared Rust library with the core parts of a PIVX wallet, usable in native programs and in web browsers, with no networking or file storage of its own. |
| [PivxNodeController](https://github.com/PIVX-Labs/PivxNodeController) | The older Node.js server that gives light wallets safe-listed access to a PIVX node and a stream of private transaction data. |
| [PIVXPoker](https://github.com/PIVX-Labs/PIVXPoker) | A complete online poker site with player accounts, cash games, tournaments, chat, an admin dashboard and PIV deposits and withdrawals. |
| [Redeemer](https://github.com/PIVX-Labs/Redeemer) | A small website where someone enters a promo code and an address and the coins are sent to that address, for PIVX and several other coins. |
| [secp256k1-noble](https://github.com/PIVX-Labs/secp256k1-noble) | A drop-in replacement for a common JavaScript signing library, built on the @noble library instead of the older elliptic one. |
| [VanityGen](https://github.com/PIVX-Labs/VanityGen) | A fast command-line tool that searches for a PIVX address starting with chosen letters, and can also make batches of promo codes. |

### Liquid369

| Project | What it does |
|---|---|
| [btcpayserver-pivx-plugin](https://github.com/Liquid369/btcpayserver-pivx-plugin) | Plugin that lets a BTCPay Server shop accept PIVX to public or private addresses through a PIVX node. |
| [dnsseeder](https://github.com/Liquid369/dnsseeder) | Go program that crawls a coin's network and gives new nodes a list of working peers through DNS; this copy is set up for DogeCash, not PIVX. |
| [pivx-ansible](https://github.com/Liquid369/pivx-ansible) | Automated setup for a private PIVX v6 test network: the README describes 10 rented servers with 60 masternodes over IPv4, IPv6 and Tor, plus monitoring and planned failures. |
| [pivx-js-sdk](https://github.com/Liquid369/pivx-js-sdk) | JavaScript developer kit with a typed client for a PIVX node and a standalone wallet that holds its own keys and makes private transactions. |
| [pivx-rust-sdk](https://github.com/Liquid369/pivx-rust-sdk) | Rust version of the same developer kit: a typed node client plus a standalone wallet with private and public transactions. |
| [pivx-walletd](https://github.com/Liquid369/pivx-walletd) | Tiny web service that turns a view-only key into fresh private PIVX addresses, without holding spending keys or touching the chain. |
| [pivx_sapling_ffi](https://github.com/Liquid369/pivx_sapling_ffi) | Library that lets the Cake Wallet mobile app create private PIVX addresses, find incoming private coins and build private transactions. |
| [rusty-blox](https://github.com/Liquid369/rusty-blox) | PIVX block explorer in Rust that reads the node's own block files and serves a website, a Blockbook-compatible data service, charts and voting history. |

### Fuzzbawls

| Project | What it does |
|---|---|
| [bitcoin-seeder](https://github.com/Fuzzbawls/bitcoin-seeder) | A copy of the Bitcoin seeder, which crawls the network for good nodes and hands out their addresses through DNS. |
| [pivx-packaging](https://github.com/Fuzzbawls/pivx-packaging) | Recipes for packaging PIVX Core for Linux as Debian/Ubuntu, Fedora (RPM) and Snap packages. |
| [PIVX-ZKPM](https://github.com/Fuzzbawls/PIVX-ZKPM) | A small desktop app that downloads and checks the large parameter files needed for private transactions. |
| [rust-vendored-sources](https://github.com/Fuzzbawls/rust-vendored-sources) | A 2020 snapshot of the Rust libraries PIVX Core needed for shield, kept so it could be built without downloading them. |

### Luke-Larsen

| Project | What it does |
|---|---|
| [402-PIVX](https://github.com/Luke-Larsen/402-PIVX) | A TypeScript package (pivx-402) that makes an Express web route answer "402 Payment Required" until the caller has paid in PIV, normally or privately, plus a client helper that pays and retries. |
| [edge-wallet-pivx](https://github.com/Luke-Larsen/edge-wallet-pivx) | A staging workspace with the three parts needed to add PIVX, normal and private, to the Edge mobile wallet: a Rust layer over pivx-wallet-kit, a React Native library and an Edge plugin. |

### Duddino

| Project | What it does |
|---|---|
| [librustpivx](https://github.com/Duddino/librustpivx) | The Zcash Rust libraries adapted to PIVX: keys, addresses, private transaction building, proofs and note scanning. |

### PIVX-Name

| Project | What it does |
|---|---|
| [pivx-name-evm-anchor](https://github.com/PIVX-Name/pivx-name-evm-anchor) | A Solidity contract, used on BNB Smart Chain, that stores the current fingerprint of the PIVX name registry and accepts a new one only with a valid zero-knowledge proof. |
| [pivx-name-explorer](https://github.com/PIVX-Name/pivx-name-explorer) | A static website that shows every PIVX name, its owner, address and history, and checks each name's proof in the visitor's browser. |
| [pivx-name-front](https://github.com/PIVX-Name/pivx-name-front) | The website and browser app of PIVX Name Service, where people register, change, sell and buy readable names for private PIVX addresses. |
| [pivx-name-indexer](https://github.com/PIVX-Name/pivx-name-indexer) | A PHP server that reads private PIVX payments with a shared viewing key, rebuilds the whole name registry from their memos and serves it through a web API. |
| [pivx-name-prover](https://github.com/PIVX-Name/pivx-name-prover) | A Rust program that runs a batch of name changes inside the SP1 zero-knowledge machine and produces a short proof that every change followed the rules. |
| [pivx-name-rr-proxy](https://github.com/PIVX-Name/pivx-name-rr-proxy) | A small Rust service that keeps the name registry's Merkle tree in a RocksDB database and gives other programs reads, updates and proofs over a local socket. |

### Sovelo-dev

| Project | What it does |
|---|---|
| [pivx-core-upgrades](https://github.com/Sovelo-dev/pivx-core-upgrades) | A separate copy of the PIVX Core node, imported in late November 2026, with about 45 changes on top: bug fixes, more tests and measurements, and eight switches for planned rules that do nothing yet. |

### alexxiy

| Project | What it does |
|---|---|
| [PIVXie](https://github.com/alexxiy/PIVXie) | A full non-custodial PIVX wallet app in Flutter for Android, iOS and Linux, based on Stack Wallet, with private payments, cold staking, masternodes and voting. |

### osmium-labs

| Project | What it does |
|---|---|
| [seedcrystal](https://github.com/osmium-labs/seedcrystal) | A Rust DNS seeder for many coins that crawls a coin's network, scores the nodes and gives new nodes good addresses to connect to, with a ready preset for PIVX mainnet. |

### random-zebra

| Project | What it does |
|---|---|
| [pivx_quark_hash](https://github.com/random-zebra/pivx_quark_hash) | A small Python module in C that calculates the Quark hash used by PIVX's early blocks. |
