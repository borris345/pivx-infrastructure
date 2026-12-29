#!/usr/bin/env bash
# STEP 3 (DNS seeder): helps new PIVX wallets find other nodes.
#
#   sudo bash 3-dns-seeder.sh seed1.example.org ns1.example.org you@example.org [testnet-seed1.example.org]
#                             the seeder        this server     contact         optional: testnet too
#
# First run step 1. A seeder doesn't need a PIVX node, so skip step 2.
# It uses Seedcrystal (MIT licence), which already has settings for PIVX. It is new and made by an
# outside team, so it should be read by PIVX developers before anyone relies on it.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=https://github.com/osmium-labs/seedcrystal
COMMIT=d7c80350d1dcd7b573dce317794c6ec4fb7af806 # version 0.2.0. Only this exact code is used.

fail() { echo "STOPPED: $*" >&2; exit 1; }
[ "$(id -u)" -eq 0 ] || fail "run this with sudo, or as root"
seed=${1:-} ns=${2:-} mail=${3:-} testnet_seed=${4:-}
[ -n "$mail" ] || fail "usage: sudo bash 3-dns-seeder.sh SEEDER-NAME THIS-SERVER-NAME YOUR-EMAIL [TESTNET-SEEDER-NAME]"
for name in "$ns" "$seed" ${testnet_seed:+"$testnet_seed"}; do
  [[ $name =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]] || fail "'$name' is not a domain name"
done
for name in "$seed" ${testnet_seed:+"$testnet_seed"}; do
  [[ $ns != "$name" && $ns != *".$name" ]] || fail "this server's own name can't be the same as $name, or inside it"
done
[[ $seed != "$testnet_seed" ]] || fail "the mainnet and testnet seeders need different names"
# The address becomes part of a DNS record, which can't hold every character an email can.
[[ $mail =~ ^[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$ ]] ||
  fail "'$mail' can't be used. Use a plain email address without a + in it"

# Listen on the server's own address. Ubuntu already uses port 53 internally.
listen="\"$(ip -4 route get 1.1.1.1 | sed -n 's/.* src \([0-9.]*\).*/\1/p'):53\""
ipv6=$(ip -6 route get 2606:4700:4700::1111 2>/dev/null | sed -n 's/.* src \([0-9a-f:]*\).*/\1/p' || true)
[ -z "$ipv6" ] || listen="$listen, \"[$ipv6]:53\""

echo "== 1. Build Seedcrystal as a user with no rights (takes several minutes)"
apt-get update -q
apt-get install -q -y git build-essential rustup
id seedcrystal >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin seedcrystal
tmp=$(mktemp -d /var/tmp/seeder.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
chown seedcrystal "$tmp"
# env -i: the build sees none of root's settings, and can't pick up anything private.
runuser -u seedcrystal -- env -i HOME="$tmp" PATH=/usr/bin:/bin RUSTUP_HOME="$tmp/rustup" CARGO_HOME="$tmp/cargo" \
  sh -ec 'cd "$HOME"; git clone -q "$1" src; cd src; git checkout -q "$2"
          test "$(git rev-parse HEAD)" = "$2"; cargo build --release --locked' build "$REPO" "$COMMIT"
install -m 755 "$tmp/src/target/release/seedcrystal" /usr/local/bin/seedcrystal
cp "$tmp/src/contrib/systemd/seedcrystal.service" /etc/systemd/system/seedcrystal.service

echo "== 2. Settings"
install -d -m 755 /etc/seedcrystal
cp "$here/files/pivx-testnet.toml" /etc/seedcrystal/pivx-testnet.toml
{
  cat <<EOF
[dns]
listen = [$listen]

[[network]]
preset = "pivx-mainnet"
seed = "$seed"
nameserver = "$ns"
mailbox = "$mail"
data_dir = "/var/lib/seedcrystal"
# Working nodes from the list inside PIVX Core, checked on 29 December 2026.
# They let it start even if every existing seeder is gone.
bootstrap = ["85.215.93.4:51472", "88.119.161.101:51472", "88.119.161.102:51472",
  "185.50.228.44:51472", "185.242.32.111:51472", "213.252.246.2:51472"]
EOF
  [ -z "$testnet_seed" ] || cat <<EOF

[[network]]
preset_file = "/etc/seedcrystal/pivx-testnet.toml"
seed = "$testnet_seed"
nameserver = "$ns"
mailbox = "$mail"
data_dir = "/var/lib/seedcrystal"
EOF
} > /etc/seedcrystal/seedcrystal.toml

echo "== 3. Start it"
ufw allow 53 comment 'DNS seeder'
systemctl daemon-reload
systemctl enable seedcrystal
systemctl restart seedcrystal
sleep 5
systemctl is-active --quiet seedcrystal || {
  journalctl -u seedcrystal -n 20 --no-pager
  fail "the seeder didn't start. The reason should be above"
}

echo
echo "Done. Whoever controls the domain now needs to add these DNS records:"
echo "  $ns   A    this server's public IP address"
for name in "$seed" ${testnet_seed:+"$testnet_seed"}; do echo "  $name   NS   $ns"; done
[ -z "$ipv6" ] || echo "  $ns   AAAA   $ipv6"
echo "On Cloudflare, set the A and AAAA records to 'DNS only' (grey cloud), or the seeder won't work."
echo "If your hosting company has its own firewall, open port 53 there too (UDP and TCP)."
echo "Give that an hour, then check it:"
echo "  sudo -u seedcrystal seedcrystal doctor --config /etc/seedcrystal/seedcrystal.toml"
