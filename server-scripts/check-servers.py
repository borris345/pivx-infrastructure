#!/usr/bin/env python3
"""Checks that the public PIVX servers are up, in sync and locked down.

    python3 check-servers.py servers.json [--list FILE]

It prints one line per server and exits with 1 if anything is wrong. --list also writes the problems
to a file. Run it from a different place than the servers it checks. If the ALERT_WEBHOOK setting
holds a Discord webhook address, problems are posted there too. Needs nothing but Python.
"""
import argparse
import base64
import concurrent.futures
import datetime
import hashlib
import http.client
import json
import os
import random
import re
import socket
import ssl
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BLOCKS_BEHIND = 10
CERT_DAYS = 14
NETWORKS = {"mainnet": (bytes.fromhex("90c4fde9"), 51472), "testnet": (bytes.fromhex("f6e7d6cb"), 51474)}


class Problem(Exception):
    pass


def no_answer(error):
    error = getattr(error, "reason", error)
    return Problem(f"its HTTPS certificate is not valid ({error})" if isinstance(error, ssl.SSLError) else "not answering")


def fetch(url, body=None, login=None):
    headers = {"User-Agent": "pivx-check-servers", "Content-Type": "application/json"}
    if login:
        headers["Authorization"] = "Basic " + base64.b64encode(login.encode()).decode()
    data = None if body is None else json.dumps(body).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=20) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, None
    except (OSError, ValueError, http.client.HTTPException) as e:
        raise no_answer(e) from e


def cert_days_left(url):
    u = urllib.parse.urlsplit(url)
    with socket.create_connection((u.hostname, u.port or 443), timeout=15) as s:
        with ssl.create_default_context().wrap_socket(s, server_hostname=u.hostname) as tls:
            ends = ssl.cert_time_to_seconds(tls.getpeercert()["notAfter"])
    return int((ends - time.time()) / 86400)


def check_cert(url):
    if url.startswith("https:") and cert_days_left(url) < CERT_DAYS:
        raise Problem("its HTTPS certificate is about to run out")


def check_page(url):
    """Any answer will do, even "log in first", unless the page is gone or the server is broken."""
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "pivx-check-servers"})
        with urllib.request.urlopen(request, timeout=20) as r:
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    except (OSError, http.client.HTTPException) as e:
        raise no_answer(e) from e
    if status in (404, 410) or (status >= 500 and status != 501):  # 501: a wallet server that only takes commands
        raise Problem(f"gave error {status}")
    check_cert(url)


def check_wallet_server(server):
    """The node answers, and commands that aren't on the list are refused."""
    if "password" not in server:  # run by someone else, so only see if it's alive
        return check_page(server["url"])
    url, login = server["url"], f"{server['user']}:{server['password']}"

    def ask(method):
        return fetch(url, {"id": 1, "method": method, "params": []}, login)
    status, answer = ask("getblockcount")
    if status != 200:
        raise Problem(f"getblockcount gave error {status}")
    # A harmless command that must be blocked. If it isn't, the filter is missing.
    if ask("getnetworkinfo")[0] != 403:
        raise Problem("NOT LOCKED DOWN: it answers commands it should block. Take it offline")
    check_cert(url)
    return answer["result"]


def check_explorer(url):
    status, answer = fetch(url.rstrip("/") + "/api/v2")
    if status != 200 or not answer:
        raise Problem(f"gave error {status}")
    if not answer["blockbook"].get("inSync"):
        raise Problem("it is not in sync")
    check_cert(url)
    return answer["blockbook"]["bestHeight"]


def greet(ip, network):
    """Say hello to a node the way a wallet does. Returns its block height, or None."""
    magic, port = NETWORKS[network]
    address = struct.pack("<Q10x2s4xH", 0, b"\xff\xff", 0)
    hello = (struct.pack("<iQq", 70928, 0, int(time.time())) + address + address
             + struct.pack("<Q", random.getrandbits(64)) + b"\x00" + struct.pack("<i", 0) + b"\x00")
    check = hashlib.sha256(hashlib.sha256(hello).digest()).digest()[:4]
    try:
        with socket.create_connection((ip, port), timeout=8) as s, s.makefile("rb") as f:
            s.sendall(magic + b"version".ljust(12, b"\0") + struct.pack("<I", len(hello)) + check + hello)
            for _ in range(4):
                header = f.read(24)
                if len(header) < 24 or header[:4] != magic:
                    return None
                payload = f.read(min(struct.unpack("<I", header[16:20])[0], 100_000))
                if header[4:16].rstrip(b"\0") == b"version":
                    end = 81 + payload[80]
                    return struct.unpack("<i", payload[end:end + 4])[0]
    except (OSError, IndexError, struct.error):
        pass
    return None


def check_seeder(name, network):
    """It gives out addresses, and real PIVX nodes are behind them."""
    try:
        found = socket.getaddrinfo(name, None, socket.AF_INET, socket.SOCK_STREAM)
    except OSError as e:
        raise Problem("it gives out no addresses") from e
    ips = [a[4][0] for a in found]
    random.shuffle(ips)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        heights = [h for h in pool.map(lambda ip: greet(ip, network), ips[:8]) if h is not None]
    if not heights:
        raise Problem("none of the nodes it gives out are answering")
    return sorted(heights)[len(heights) // 2]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("servers")
    parser.add_argument("--list", metavar="FILE")
    args = parser.parse_args()
    with open(args.servers, encoding="utf-8") as f:
        servers = json.load(f)
    jobs = ([("wallet server", s["url"], "mainnet", check_wallet_server, (s,)) for s in servers.get("wallet_servers", [])]
            + [("explorer", u, n, check_explorer, (u,)) for n, key in (("mainnet", "explorers"), ("testnet", "testnet_explorers"))
               for u in servers.get(key, [])]
            + [("DNS seeder", s, n, check_seeder, (s, n)) for n, key in (("mainnet", "seeders"), ("testnet", "testnet_seeders"))
               for s in servers.get(key, [])]
            + [("page", u, None, check_page, (u,)) for u in servers.get("pages", [])])

    def run(job):
        try:
            return job[3](*job[4]), None
        except Problem as e:
            return None, str(e)
        except (OSError, KeyError, TypeError, ValueError) as e:
            return None, f"unexpected answer ({type(e).__name__}: {e})"
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        results = list(pool.map(run, jobs))
    best = {n: max((h for (h, _), j in zip(results, jobs) if h is not None and j[2] == n), default=0) for n in NETWORKS}

    problems = []
    for (kind, name, network, *_), (height, problem) in zip(jobs, results):
        if problem is None and height is not None and height < best[network] - BLOCKS_BEHIND:
            problem = f"it is {best[network] - height} blocks behind"
        if problem:
            # Some of this text comes from the server, so keep it plain.
            problem = re.sub(r"[^\w .,:()'/-]", "", problem)[:150]
            problems.append(f"{kind} {name}: {problem}")
        print(f"{'PROBLEM' if problem else 'ok     '}  {kind:13}  {name}  {problem or (f'block {height}' if height else 'answers')}")
    if args.list:
        with open(args.list, "w", encoding="utf-8") as f:
            f.writelines(f"- {p}\n" for p in problems)
    if problems and os.environ.get("ALERT_WEBHOOK"):
        when = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %H:%M UTC")
        fetch(os.environ["ALERT_WEBHOOK"] + "?wait=true", {"content": f"PIVX servers, {when}\n" + "\n".join(problems)[:1800]})
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
