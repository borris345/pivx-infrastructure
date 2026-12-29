# Setting up the servers, step by step

For anyone who wants to run one of the services PIVX could lose. You don't need to write code. If you can copy and paste, you can do this.

**This is an unofficial draft, written with Claude (AI).** The scripts pass automatic tests, but nobody has tried them on a real rented server yet. Please set one up and tell us what happens, but don't share it with users until [these checks](README.md#before-a-server-goes-live) are done. The seeder software is new and made outside PIVX, so PIVX developers still need to read it.

[Fuzzbawls has said](https://forum.pivx.org/threads/core-devops-fuzz-q4-2026.3036/) that if their proposal fails, the DNS seeders and the SPMT/PET4L servers will stop. They said the SPMT/PET4L servers can't be passed on, because they own the names. The seeder names are theirs too. So new ones would have to be set up from scratch, next to the ones there are now.

| What | Who would notice | What to set up | Your time |
|---|---|---|---|
| **DNS seeders** | New wallets struggle to find the network | [A DNS seeder](#part-2-a-dns-seeder) | About an hour |
| **SPMT and PET4L servers** | Masternode owners who use those tools | [A wallet server](#part-3-a-wallet-server) | About an hour, plus up to a day of waiting |
| **The monthly budget.** Fuzzbawls has been submitting it | Everyone with a passing proposal | [A wallet that can submit it](BUDGET-FINALIZATION.md) | About an hour, plus up to a day of waiting |

**Start with a DNS seeder.** New users notice that one straight away.

**Every service needs a second person who can step in.** The best way is a second server, run by somebody else with their own login. Sharing one new server is the exception, and [Part 4](#part-4-give-a-second-person-access) shows how. Nobody is asked to share a server they already run. To say what you're setting up, use the [sign-up issue](../../labels/sign-up) or the forum.

## What you need

| | DNS seeder | Wallet server |
|---|---|---|
| **Operating system** | Ubuntu 24.04, nothing else | Ubuntu 24.04, nothing else |
| **Memory** | 2 GB | 4 GB |
| **Disk** | 20 GB | 100 GB |
| **Names** | Two, for example `seed1.example.org` and `ns1.example.org` | One, for example `wallet1.example.org` |

**You pay for these yourself:** the server every month, and a domain every year if you don't have one. Nobody has agreed to pay you back.

**We measured it in December 2026.** The blockchain takes about 25 GB, and a wallet server also keeps an index of every transaction. While it goes through the old blocks for the first time, a node needs up to 6 GB of memory for a while. If your server has less, the script makes up for it with swap, which is disk space used as memory.

Pick a different hosting company from the other people running one, so that one problem can't take them all down.

**About the names.** You need a domain, such as `example.org`. You make up the first part (`seed1`, `ns1`, `wallet1`) yourself. Your own domain is fine for testing. Anything that gets built into a wallet needs a domain that at least two PIVX people can change, or we'd have the same problem again.

## Part 1: Rent a server and lock it

**1. Make a key on your own computer.** It replaces the password. Open PowerShell on Windows, or Terminal on a Mac or Linux, and type:

```
ssh-keygen -t ed25519
```

Press Enter at each question. Then show the public half, and copy the whole line:

| Windows | Mac or Linux |
|---|---|
| `type $env:USERPROFILE\.ssh\id_ed25519.pub` | `cat ~/.ssh/id_ed25519.pub` |

The other file, without `.pub` at the end, is secret. Never send it to anyone.

**2. Rent the server.** Before you pay, check that the company lets you add an SSH key when you order. Choose Ubuntu 24.04, and paste that line there. Don't use Oracle Cloud, because its servers may not start again with the firewall these scripts turn on.

**3. Log in.** The hosting company gives you the server's address. Some use another name instead of `root`, such as `ubuntu`.

```
ssh root@SERVER-ADDRESS
```

The first time, it asks if you're sure you want to connect. Type `yes` and press Enter.

**4. Get the scripts.** They are short, so please read them before you run them.

```
sudo apt-get update
sudo apt-get install -y git
```

Now open [this project's page](../..), press the green **Code** button and copy the address. On the server, type `git clone`, a space, and paste the address. Press Enter, and then type:

```
cd pivx-infrastructure/server-scripts
```

**5. Lock the server.**

```
sudo bash 1-secure-server.sh
```

It ends with `Done. KEEP THIS WINDOW OPEN`. Open a **second** window and log in again. If that works, you can close the first one.

From now on only your key gets in, every port except SSH is closed, and security updates install themselves.

**Each time you log in, type this first,** or the next commands won't be found:

```
cd ~/pivx-infrastructure/server-scripts
```

## Part 2: A DNS seeder

It tells new wallets where to find other PIVX nodes.

**1. Set it up.** Use your own names, and an email address you don't mind being public, because anyone can look it up. The last name is for testnet. You can leave it out, but testnet has no other backup.

```
sudo bash 3-dns-seeder.sh seed1.example.org ns1.example.org you@example.org testnet-seed1.example.org
```

This takes several minutes. It ends by showing the DNS records to add.

**2. Add the DNS records,** wherever your domain is managed:

| Name | Type | Value |
|---|---|---|
| `ns1.example.org` | A | your server's address |
| `seed1.example.org` | NS | `ns1.example.org` |
| `testnet-seed1.example.org` | NS | `ns1.example.org` |

Some websites add your domain by themselves. There, type only the first part as the name: `ns1`, not `ns1.example.org`. On Cloudflare, set the A record to *DNS only* (grey cloud).

**3. Open port 53** for UDP and TCP, if your hosting company has its own firewall. The script has already opened it on the server.

**4. Check it** after an hour, from your own computer:

```
nslookup seed1.example.org
```

You should see a list of addresses. They change, because it only gives out nodes that are working.

**5. Once it's listed ([Part 5](#part-5-keep-it-running)), tell people how to use it.** Wallets only ask the seeders that were built into them, so a new one won't help anybody by itself until a PIVX update includes it. Until then, a wallet that can't connect needs one extra line in its `pivx.conf` file, and a restart:

```
addnode=seed1.example.org
```

| Windows | Mac | Linux |
|---|---|---|
| `%APPDATA%\PIVX\pivx.conf` | `~/Library/Application Support/PIVX/pivx.conf` | `~/.pivx/pivx.conf` |

Our [tests](../../actions) do exactly this with a brand new 5.6.1 wallet. **Only add names that are listed in [servers.json](server-scripts/servers.json).** Never add a line that a stranger sends you, because some can run programs on your computer.

## Part 3: A wallet server

It lets SPMT and PET4L users look things up and send transactions without running a node of their own. There are no coins or keys on it.

**Use a different server from the DNS seeder,** and do [Part 1](#part-1-rent-a-server-and-lock-it) on it first.

**1. Point a name at the server.** Add an A record for `wallet1.example.org` with your server's address. On Cloudflare, set it to *DNS only*. If your hosting company has its own firewall, open ports 80, 8080 and 51472 (TCP) there.

**2. Install a PIVX node.**

```
sudo bash 2-install-node.sh
```

It then downloads and checks the whole blockchain, which can take from several hours to a day. To see how far it is:

```
sudo pivx-node getblockcount
```

It's ready when that matches the newest block on [explorer.pivx.org](https://explorer.pivx.org).

**3. Set up the service.**

```
sudo bash 3-wallet-server.sh wallet1.example.org
```

It asks for an email address for the HTTPS certificate, then two yes or no questions. Type `Y` to accept the terms, or it can't continue. The other one, about emails from a charity called EFF, is up to you.

It ends with the address, user name and password that people need. **That login is meant to be shared.** Only 17 commands work, and none of them can move coins.

**4. Test it.** In SPMT or PET4L, open *Setup > RPC Servers config* and click *Add RPC Server*. **Change `http` to `https`,** type the address with `:8080` at the end, then the user name and password, and save. Then choose it in the list at the top of the main window. If it says `Connected to PIVX Blockchain`, it works. Balances don't prove anything, because they come from a separate explorer.

**5. Share it, once it's listed ([Part 5](#part-5-keep-it-running)).** Post the address and login on the forum. Tell people to only add servers from [servers.json](server-scripts/servers.json), and to check the fee before they send. A bad server could suggest a very high fee, and can see which masternodes they look up.

New servers aren't built into SPMT and PET4L, so people add them by hand. The people who look after those tools decide if that changes.

## Part 4: Give a second person access

**This gives them full control of the server, so only add someone the community has known for a long time.** Ask them for their **public** key, made the same way as yours in Part 1, and check with them in a second place that it's really theirs. Then:

```
sudo bash add-person.sh maria "ssh-ed25519 AAAA... maria"
```

They can now log in as `maria` and do everything you can. To take it away again:

```
sudo bash add-person.sh --remove maria
```

This only removes their login. They had full control, so if you no longer trust them, set up a new server.

Give them a way to change the DNS records too, or they can't move the service if your server is lost. **Don't do this with a domain you use for your own website or email,** because they could take those over.

## Part 5: Keep it running

The server restarts anything that stops, installs its own security updates, and restarts after a crash.

- **Ask for it to be listed** in [servers.json](server-scripts/servers.json) and [JOBS.md](JOBS.md). Say its name, who runs it and who can step in, in the [sign-up issue](../../labels/sign-up) or on the forum. Someone else checks who runs it before it goes on the list. After that it's [checked every hour](server-scripts/README.md#when-something-goes-wrong).
- **Update PIVX when a new version comes out.** It doesn't update itself. When these scripts have the new version, run this on a wallet server:
  ```
  cd ~/pivx-infrastructure/server-scripts && git pull && sudo bash 2-install-node.sh && sudo systemctl restart pivxd
  ```
- **Give 60 days' notice** if you want to stop.
- **Be fair to the people who use it.** Keep as few records as you can and never share them, treat everyone the same, and don't sell it or hand it over without saying so.

## If something goes wrong

| What you see | What to do |
|---|---|
| `Permission denied (publickey)` | Check the user name, `root` or `ubuntu`. If the server is new and empty, delete it and order it again with your key. Adding the key on the website later often doesn't work |
| `No such file or directory` | Type `cd ~/pivx-infrastructure/server-scripts` first |
| `STOPPED:` and a message | Nothing is broken. Do what the message says, and run the same command again |
| `nslookup` shows an error, or no addresses | Wait, because new DNS records can take a day. Then check the NS record, and that port 53 is open for UDP and TCP |
| The block number has stopped | `sudo journalctl -u pivxd -n 50` shows what the node is doing |
| SPMT or PET4L won't connect | Check that the A record is right, that it isn't behind Cloudflare's orange cloud, and that your hosting company's firewall allows port 8080 |

Still stuck? Ask in [an issue](../../issues) or on the forum, and paste the message. **Never paste anything from `/etc/pivx/rpc.env`, or a private key.**

## The rest of Fuzzbawls' list

They look after a lot more: Mac signing, Ubuntu and Snap packages, translations, checking code and more. All of that stays theirs for as long as they want it. Each of those jobs could use a second person, and they're listed in [JOBS.md](JOBS.md).
