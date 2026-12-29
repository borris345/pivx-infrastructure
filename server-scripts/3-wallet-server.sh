#!/usr/bin/env bash
# STEP 3 (wallet server): the public server that SPMT and PET4L connect to.
#
#   sudo bash 3-wallet-server.sh wallet1.example.org
#
#   SPMT/PET4L -> nginx (HTTPS, port 8080) -> rpc_filter.py (17 commands only) -> PIVX node
#
# First run steps 1 and 2, and point the domain at this server. If the domain is on Cloudflare,
# set the record to "DNS only" (grey cloud), or the tools can't connect.
# To try it without a domain, add SKIP_HTTPS=1. It will then only answer on this server itself.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

fail() { echo "STOPPED: $*" >&2; exit 1; }
[ "$(id -u)" -eq 0 ] || fail "run this with sudo, or as root"
domain=${1:-}
[[ $domain =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]] ||
  fail "give the domain, for example: sudo bash 3-wallet-server.sh wallet1.example.org"
[ -f /etc/pivx/rpc.env ] || fail "run 2-install-node.sh first"

echo "== 1. The filter that only lets safe commands through"
install -D -m 644 "$here/files/rpc_filter.py" /opt/pivx-rpc-filter/rpc_filter.py
if [ ! -f /etc/pivx/filter.env ]; then
  (umask 077; printf 'PUBLIC_USER=spmtUser\nPUBLIC_PASSWORD=%s\nLISTEN_PORT=8081\n' \
    "$(openssl rand -hex 10)" > /etc/pivx/filter.env)
fi
cp "$here/files/pivx-rpc-filter.service" /etc/systemd/system/pivx-rpc-filter.service
systemctl daemon-reload
systemctl enable pivx-rpc-filter
systemctl restart pivx-rpc-filter

if [ "${SKIP_HTTPS:-0}" != 1 ]; then
  echo "== 2. HTTPS certificate (asks for an email, and to accept the Let's Encrypt terms)"
  apt-get install -q -y nginx certbot python3-certbot-nginx
  rm -f /etc/nginx/sites-enabled/default
  ufw allow 80/tcp comment 'HTTPS certificate'
  ufw allow 8080/tcp comment 'SPMT and PET4L'
  if [ ! -d "/etc/letsencrypt/live/$domain" ]; then
    certbot certonly --nginx -d "$domain" --deploy-hook 'systemctl reload nginx'
  fi

  echo "== 3. nginx"
  site=/etc/nginx/sites-available/pivx-wallet-server
  sed "s/DOMAIN/$domain/g" "$here/files/wallet-server.nginx" > "$site"
  # Some servers have IPv6 turned off, and nginx won't start if asked to use it there.
  [ -e /proc/net/if_inet6 ] || sed -i '/\[::\]/d' "$site"
  ln -sf "$site" /etc/nginx/sites-enabled/pivx-wallet-server
  nginx -t
  install -d /etc/systemd/system/nginx.service.d
  printf '[Service]\nRestart=on-failure\nRestartSec=10\n' > /etc/systemd/system/nginx.service.d/pivx.conf
  systemctl daemon-reload
  systemctl reload nginx
fi

echo
echo "Done. When the node has caught up, add this server in SPMT or PET4L under"
echo "Setup > RPC Servers config:"
echo "  https   $domain:8080"
sed -n 's/^PUBLIC_USER=/  user:     /p; s/^PUBLIC_PASSWORD=/  password: /p' /etc/pivx/filter.env
echo "This login is meant to be shared. Never share anything from /etc/pivx/rpc.env."
