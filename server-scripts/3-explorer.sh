#!/usr/bin/env bash
# STEP 3 (explorer): a block explorer, using rusty-blox by Liquid369 (MIT licence).
#
#   sudo bash 3-explorer.sh explorer2.example.org
#
# First run steps 1 and 2, wait until the node has caught up, and point the domain at this server.
# Needs 16 GB of memory (swap counts), because the first import is heavy. Liquid369 wrote the
# explorer, so please get them to check this script.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=https://github.com/Liquid369/rusty-blox
COMMIT=e9fd3e70c89d3921a2124a3bcdec4d86db5370a4 # 26 December 2026. Only this exact code is used.
# Node.js is only used to build the web pages, then deleted. Checksums from nodejs.org.
NODE=v22.24.0
case $(uname -m) in
  x86_64) node_arch=x64 node_sum=d97f6cf3dcda8aac8401ffc168b0e6b6debb387a10816752e40e4bc88de33fa2 ;;
  aarch64) node_arch=arm64 node_sum=2c80687029b236cb3db838be270e061391b6cee0bf32ac9aa303a3f15c405152 ;;
  *) echo "STOPPED: this type of server is not supported" >&2; exit 1 ;;
esac

fail() { echo "STOPPED: $*" >&2; exit 1; }
[ "$(id -u)" -eq 0 ] || fail "run this with sudo, or as root"
domain=${1:-}
[[ $domain =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]] ||
  fail "give the domain, for example: sudo bash 3-explorer.sh explorer2.example.org"
[ -f /etc/pivx/rpc.env ] || fail "run 2-install-node.sh first"
pivx-node getblockchaininfo | grep -q '"initial_block_downloading": false' ||
  fail "the PIVX node hasn't caught up yet. Try again when it has."
touch /etc/pivx/first-download-done # or pivx-node-check could restart the node in the middle of the import

[ "$(awk '/^(MemTotal|SwapTotal)/ {kb += $2} END {print int(kb / 1048576)}' /proc/meminfo)" -ge 14 ] ||
  fail "this needs 16 GB of memory, and swap counts. With less, the first import gets killed part way"
# Stopping the first import leaves gaps that the explorer doesn't notice, so never interrupt it.
if systemctl is-active --quiet rustyblox; then
  health=$(curl -fsS http://127.0.0.1:3005/api/v2/health || true)
  [[ $health == *'"address_index_complete":true'* ]] ||
    fail "the explorer's first import is still running. Try again when it has finished"
fi

echo "== 1. Build it as a user with no rights (takes a while)"
apt-get update -q
apt-get install -q -y git build-essential clang libclang-dev cmake pkg-config libssl-dev rustup \
  xz-utils nginx certbot python3-certbot-nginx
id pivxbuild >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin pivxbuild
tmp=$(mktemp -d /var/tmp/explorer.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
curl -fL --proto '=https' -o "$tmp/node.tar.xz" "https://nodejs.org/dist/$NODE/node-$NODE-linux-$node_arch.tar.xz"
echo "$node_sum  $tmp/node.tar.xz" | sha256sum -c - || fail "the Node.js download doesn't match its checksum"
mkdir "$tmp/node"
tar -xJf "$tmp/node.tar.xz" -C "$tmp/node" --strip-components=1 --no-same-owner
chown pivxbuild "$tmp"
# env -i: the build sees none of root's settings, and can't pick up anything private.
runuser -u pivxbuild -- env -i HOME="$tmp" PATH="$tmp/node/bin:/usr/bin:/bin" RUSTUP_HOME="$tmp/rustup" CARGO_HOME="$tmp/cargo" \
  sh -ec 'cd "$HOME"; git clone -q "$1" src; cd src; git checkout -q "$2"
          test "$(git rev-parse HEAD)" = "$2"
          (cd frontend && npm ci && npm run build); cargo build --release --locked --bin rustyblox' build "$REPO" "$COMMIT"

echo "== 2. Install it"
systemctl stop rustyblox 2>/dev/null || true
install -D -m 755 "$tmp/src/target/release/rustyblox" /opt/rustyblox/rustyblox
rm -rf /opt/rustyblox/frontend
cp -r "$tmp/src/frontend/dist" /opt/rustyblox/frontend
chown -R root:root /opt/rustyblox
. /etc/pivx/rpc.env
(umask 077; sed \
  -e 's|^db_path = .*|db_path = "/var/lib/rustyblox/blocks.db"|' \
  -e 's|^blk_dir = .*|blk_dir = "/var/lib/pivx/blocks"|' \
  -e 's|^pivx_data_dir = .*|pivx_data_dir = "/var/lib/pivx"|' \
  -e 's|^block_index_copy_dir = .*|block_index_copy_dir = "/var/lib/rustyblox/block-index"|' \
  -e 's|^chainstate_copy_dir = .*|chainstate_copy_dir = "/var/lib/rustyblox/chainstate"|' \
  -e 's|^frontend_dist = .*|frontend_dist = "/opt/rustyblox/frontend"|' \
  -e "s|^parallel_files = .*|parallel_files = $(nproc)|" \
  -e "s|^user = .*|user = \"$NODE_USER\"|" -e "s|^pass = .*|pass = \"$NODE_PASSWORD\"|" \
  "$tmp/src/config.toml.example" > /opt/rustyblox/config.toml)
if grep -qE '/path/to/|your_(rpc|secure)' /opt/rustyblox/config.toml; then fail "some settings were not filled in"; fi
chown root:pivx /opt/rustyblox/config.toml
chmod 640 /opt/rustyblox/config.toml
cp "$here/files/rustyblox.service" /etc/systemd/system/rustyblox.service
systemctl daemon-reload

echo "== 3. nginx, with the settings Liquid369 provides, and an HTTPS certificate"
install -D -m 644 "$tmp/src/ops/cloudflare-realip.conf" /etc/nginx/snippets/cloudflare-realip.conf
if [ ! -f /etc/nginx/sites-available/rustyblox ]; then
  sed "s/explorer\.yourdomain\.com/$domain/g" "$tmp/src/ops/nginx-rustyblox.conf" > /etc/nginx/sites-available/rustyblox
fi
[ -e /proc/net/if_inet6 ] || sed -i '/\[::\]/d' /etc/nginx/sites-available/rustyblox
ln -sf /etc/nginx/sites-available/rustyblox /etc/nginx/sites-enabled/rustyblox
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl reload nginx
ufw allow 80/tcp comment 'explorer'
ufw allow 443/tcp comment 'explorer'
certbot --nginx -d "$domain" --redirect

# Last, so that nothing above can interrupt the first import.
echo "== 4. Start it"
# Updates can restart the server or the explorer, so pause them for two days.
systemctl stop apt-daily-upgrade.timer
shutdown -c 2>/dev/null || true
systemd-run --quiet --on-active=2d systemctl start apt-daily-upgrade.timer
systemctl enable --now rustyblox
sleep 10
systemctl is-active --quiet rustyblox || {
  journalctl -u rustyblox -n 20 --no-pager
  fail "the explorer didn't start. The reason should be above"
}

echo
echo "Done. It now reads the whole blockchain, which can take a few hours. DON'T restart it until then."
echo "https://$domain opens straight away, but it isn't complete until this says \"address_index_complete\":true"
echo "  curl -s http://127.0.0.1:3005/api/v2/health"
echo "If the first import gets interrupted, start it again from the beginning:"
echo "  sudo systemctl stop rustyblox; sudo rm -rf /var/lib/rustyblox/blocks.db; sudo systemctl start rustyblox"
echo "Never delete gov.db in the same folder. It holds voting history that can't be rebuilt."
