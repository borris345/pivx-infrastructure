#!/usr/bin/env bash
# STEP 1, for every server: lock down a fresh Ubuntu 24.04 VPS.
#
#   sudo bash 1-secure-server.sh
#
# What it does:
#   1. Stops unless you have an SSH key set up, so it can't lock you out
#   2. Installs all updates and turns on automatic security updates
#   3. Turns off password logins, so only SSH keys work
#   4. Closes every port except SSH
#   5. Makes it restart by itself after a crash, and keep the reason
#
# The server may restart itself at 04:00 UTC to finish an update. Give each server a different time,
# so they are never all down together:
#   sudo REBOOT_TIME=05:30 bash 1-secure-server.sh
set -euo pipefail

fail() { echo "STOPPED: $*" >&2; exit 1; }
[ "$(id -u)" -eq 0 ] || fail "run this with sudo, or as root"
grep -q '^VERSION_ID="24.04"' /etc/os-release || fail "this was written for Ubuntu 24.04"
! grep -qs OracleCloud /sys/class/dmi/id/chassis_asset_tag ||
  fail "Oracle Cloud servers may not start again with this firewall. Please use another hosting company"
REBOOT_TIME=${REBOOT_TIME:-04:00}
[[ $REBOOT_TIME =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || fail "REBOOT_TIME must look like 04:00"

echo "== 1. Checking for an SSH key"
user=${SUDO_USER:-root}
keys=$(getent passwd "$user" | cut -d: -f6)/.ssh/authorized_keys
ssh-keygen -l -f "$keys" >/dev/null 2>&1 ||
  fail "'$user' has no SSH key in $keys. Add yours, log in with it, then run this again."

echo "== 2. Updates"
export DEBIAN_FRONTEND=noninteractive
timedatectl set-timezone UTC
cat > /etc/apt/apt.conf.d/52pivx-updates <<EOF
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "$REBOOT_TIME";
DPkg::Lock::Timeout "600";
Acquire::Retries "3";
EOF
tries=0
until apt-get update -q; do
  tries=$((tries + 1))
  [ "$tries" -lt 30 ] || fail "couldn't get the list of updates. Check the internet connection and run this again"
  echo "Not ready yet. A new server is often busy with its own updates. Trying again in 10 seconds."
  sleep 10
done
apt-get upgrade -q -y
apt-get install -q -y openssh-server ufw unattended-upgrades rasdaemon

echo "== 3. SSH keys only"
# Root can only log in with a key, and not at all if you have your own user.
root_login=prohibit-password
[ "$user" = root ] || root_login=no
settings=/etc/ssh/sshd_config.d/00-pivx.conf # 00, because SSH keeps the first value it reads
cat > "$settings" <<EOF
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin $root_login
EOF
mkdir -p /run/sshd
if ! sshd -t; then
  rm -f "$settings"
  fail "SSH rejected the new settings, so they were removed again. Nothing was locked."
fi
active=$(sshd -T)
for line in "passwordauthentication no" "kbdinteractiveauthentication no"; do
  grep -qx "$line" <<<"$active" || fail "SSH is not using '$line'. Look for a setting that overrides $settings"
done
systemctl try-reload-or-restart ssh

echo "== 4. Firewall"
ufw default deny incoming
ufw default allow outgoing
for port in $(awk '$1 == "port" {print $2}' <<<"$active"); do
  ufw allow "$port/tcp" comment SSH
done
ufw --force enable

echo "== 5. Restart after a crash, and keep the reason"
cat > /etc/sysctl.d/60-pivx-crash.conf <<EOF
# If the system crashes, restart after 10 seconds.
kernel.panic = 10
kernel.panic_on_oops = 1
kernel.hardlockup_panic = 1
EOF
sysctl -q -e -p /etc/sysctl.d/60-pivx-crash.conf
mkdir -p /var/log/journal
systemctl enable -q systemd-pstore || true
systemctl enable -q --now rasdaemon || echo "This server can't record hardware faults, which is normal for a VPS."

echo
echo "Done. KEEP THIS WINDOW OPEN and log in from a second one to check it works."
echo "Only close this one when the second login has worked."
echo "If the server ever restarts by itself, this shows why:  sudo journalctl -b -1 -e"
