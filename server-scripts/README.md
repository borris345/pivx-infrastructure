# Server scripts

These set up a PIVX service on a fresh Ubuntu 24.04 server. Each step is short, so you can read it before you run it. **Please do.**

**Never set up a server before?** Follow the [setup guide](../SETUP-GUIDE.md) instead. It has every step.

| Step | Script | Wallet server | Explorer | DNS seeder |
|---|---|:-:|:-:|:-:|
| 1. Secure the server | [1-secure-server.sh](1-secure-server.sh) | yes | yes | yes |
| 2. Install a PIVX node | [2-install-node.sh](2-install-node.sh) | yes | yes | no |
| 3. Set up the service | pick one | [3-wallet-server.sh](3-wallet-server.sh) | [3-explorer.sh](3-explorer.sh) | [3-dns-seeder.sh](3-dns-seeder.sh) |

[add-person.sh](add-person.sh) gives a second person access to any of them. Every server should have two.

Put a DNS seeder on its own server. A wallet server and an explorer can share one, if it's big enough.

## You need

- A server with Ubuntu 24.04 that you can log in to **with an SSH key**. Step 1 turns password logins off.
- A domain name, or someone who can add records for you. Use one that PIVX controls, not your own, so the service can be moved without everyone having to update.
- For a wallet server or explorer, enough disk space for the whole blockchain, which was about 25 GB in December 2026, plus an index of every transaction. The explorer needs room for its own copy too, and 16 GB of memory (swap counts).

## Running them

ADDRESS is what you get from the green **Code** button on [this project's page](../../..).

```
git clone ADDRESS
cd pivx-infrastructure/server-scripts
sudo bash 1-secure-server.sh
```

Then log in from a second window to make sure you still can, and carry on with the next step. Each script says how to use it at the top. You can run any of them again. Passwords are kept, but the seeder and explorer scripts write their settings files again, so give the same names as before.

## How a wallet server stays safe

```
SPMT / PET4L  ->  nginx  ->  rpc_filter.py  ->  PIVX node
                  HTTPS,     17 commands,       no wallet, only
                  rate limit nothing else       this server can reach it
```

- There are no coins or keys on the server.
- None of the 17 commands can move coins or read a key. Two could be misused with odd values, so only the exact values the tools send are allowed.
- It keeps no record of who asked what. But whoever runs a server *could* change that and see your IP address, which masternodes you look up, and what you vote for or send. That's true of today's servers too. If you don't want that, use your own node.

## When something goes wrong

**On a server,** a service that stops is started again, a node that freezes is restarted within about half an hour, and security updates install themselves. If the whole system crashes, it restarts after 10 seconds, and `sudo journalctl -b -1 -e` shows why.

**In this project,** the [tests](../../../actions) run every day and after every change. One that fails is run again on another machine. Every hour, [Watch](../.github/watch.sh) checks the public servers in [servers.json](servers.json) from GitHub's computers. If something stays broken it opens [an issue](../../../labels/automatic), and closes it when it's fixed. It can't change any code, so a person still makes the fix.

**To check the servers yourself,** run `python3 check-servers.py servers.json`. Add your own wallet server with its `user` and `password`, and it also makes sure that blocked commands are refused.

## What has been tested

| | On clean Ubuntu 24.04 servers, [automatically](../../../actions) | On a real VPS |
|---|---|---|
| Securing the server | Passes | Not yet |
| Giving a second person access, and removing it | Passes | Not yet |
| PIVX node and wallet server | Passes with a real PIVX node: it has all 17 allowed commands, blocked ones are refused, and a frozen node is restarted. Only `getblockcount` has been used for real, the rest against a pretend node | Not yet, including HTTPS with a real domain |
| DNS seeder | Passes on a small server, with all the existing seeders switched off: it gives out real nodes for mainnet and testnet, and a new 5.6.1 wallet finds the network through it | Not yet |
| Explorer | Only that it builds. **Wait for Liquid369 to check this one before using it** | Not yet |
| Filter | 16 tests against a pretend node, including broken and unexpected requests | |
| Monitoring | Runs every hour against the live servers | |

Things worth a careful look: the SSH and firewall parts of step 1, the command list in [rpc_filter.py](files/rpc_filter.py), and the outside software used by the [seeder](https://github.com/osmium-labs/seedcrystal), which is new and not made by PIVX developers.
