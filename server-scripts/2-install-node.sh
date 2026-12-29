#!/usr/bin/env bash
# STEP 2, for wallet servers and explorers: install a PIVX node that only this server can talk to.
# (DNS seeders don't need it.)
#
#   sudo bash 2-install-node.sh
#
# The node has no wallet, so there are no coins or keys on this server to steal.
# Afterwards it downloads the whole blockchain, which takes many hours.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

fail() { echo "STOPPED: $*" >&2; exit 1; }
[ "$(id -u)" -eq 0 ] || fail "run this with sudo, or as root"

# The checksums are in the signed SHA256SUMS.asc of the official release. Check them yourself.
VERSION=5.6.1
case $(uname -m) in
  x86_64)
    file=pivx-$VERSION-x86_64-linux-gnu.tar.gz
    sum=6704625c63ff73da8c57f0fbb1dab6f1e4bd8f62c17467e05f52a64012a0ee2f ;;
  aarch64)
    file=pivx-$VERSION-aarch64-linux-gnu.tar.gz
    sum=8f1c0243f8a21da6cce51b96c5317c425b9c50e3de2949b2e838ead11426b447 ;;
  *) fail "there is no PIVX $VERSION download for this type of server" ;;
esac

echo "== 0. Enough memory for the first download"
# While it goes through the old blocks, a node needs up to 6 GB for a while. With less, Linux stops it halfway.
# Swap, which is disk space used as memory, covers that. MEMORY_GB is only there for the tests.
have=$(awk '/^(MemTotal|SwapTotal)/ {kb += $2} END {print int(kb / 1048576)}' /proc/meminfo)
need=${MEMORY_GB:-8}
if [ "$have" -lt $((need - 1)) ] && [ ! -e /swapfile-pivx ]; then
  rm -f /swapfile-pivx.new
  (umask 077 && dd if=/dev/zero of=/swapfile-pivx.new bs=1M count=$(((need - have) * 1024)) status=none)
  mkswap /swapfile-pivx.new > /dev/null
  mv /swapfile-pivx.new /swapfile-pivx
  echo '/swapfile-pivx none swap sw 0 0' >> /etc/fstab
  swapon /swapfile-pivx || fail "this server has too little memory and doesn't allow swap. Rent one with 8 GB"
  echo "Added $((need - have)) GB of swap."
fi

echo "== 1. PIVX Core $VERSION"
if [ ! -x "/opt/pivx-$VERSION/bin/pivxd" ]; then
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  curl -fL --proto '=https' -o "$tmp/$file" \
    "https://github.com/PIVX-Project/PIVX/releases/download/v$VERSION/$file"
  (cd "$tmp" && echo "$sum  $file" | sha256sum -c -) ||
    fail "the download doesn't match its checksum, so it was not installed"
  tar -xzf "$tmp/$file" -C "$tmp" --no-same-owner
  mv "$tmp/pivx-$VERSION" /opt/
fi
ln -sfn "/opt/pivx-$VERSION" /opt/pivx

echo "== 2. A separate user and a random password for the node"
id pivx >/dev/null 2>&1 || useradd --system --home-dir /var/lib/pivx --shell /usr/sbin/nologin pivx
mkdir -p /etc/pivx /var/lib/pivx
chown pivx:pivx /var/lib/pivx
chmod 700 /var/lib/pivx
if [ ! -f /etc/pivx/rpc.env ]; then
  password=$(openssl rand -hex 32)
  (
    umask 077
    cat > /etc/pivx/pivx.conf <<EOF
# Only this server can send the node commands.
server=1
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
rpcport=51473
rpcuser=local
rpcpassword=$password
# No wallet: nothing to steal.
disablewallet=1
# Needed to look up any transaction.
txindex=1
# Write the log to the system journal (journalctl -u pivxd).
printtoconsole=1
EOF
    printf 'NODE_USER=local\nNODE_PASSWORD=%s\nNODE_PORT=51473\n' "$password" > /etc/pivx/rpc.env
  )
fi
chown root:pivx /etc/pivx/pivx.conf
chmod 640 /etc/pivx/pivx.conf

echo "== 3. A shortcut for asking the node things"
cat > /usr/local/bin/pivx-node <<'EOF'
#!/bin/sh
# For example: sudo pivx-node getblockcount
exec runuser -u pivx -- /opt/pivx/bin/pivx-cli -conf=/etc/pivx/pivx.conf -datadir=/var/lib/pivx "$@"
EOF
chmod 755 /usr/local/bin/pivx-node

echo "== 4. Start it, and open the port other PIVX nodes use"
install -m 755 "$here/files/pivx-node-check.sh" /usr/local/sbin/pivx-node-check
cp "$here"/files/{pivxd.service,pivx-node-check.service,pivx-node-check.timer} /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now pivxd pivx-node-check.timer
ufw allow 51472/tcp comment 'PIVX nodes'

echo
echo "Done. The node is now downloading the blockchain. To see how far it is:"
echo "  sudo pivx-node getblockcount"
echo "It has caught up when that number matches https://explorer.pivx.org"
