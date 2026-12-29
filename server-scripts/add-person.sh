#!/usr/bin/env bash
# Gives a second person full access to this server, so that it never depends on one person.
#
#   sudo bash add-person.sh maria "ssh-ed25519 AAAA... maria"
#   sudo bash add-person.sh --remove maria
#
# Ask them for their PUBLIC key, the file that ends in .pub. Never ask for the other one.
set -euo pipefail

fail() { echo "STOPPED: $*" >&2; exit 1; }
[ "$(id -u)" -eq 0 ] || fail "run this with sudo, or as root"

if [ "${1:-}" = --remove ]; then
  name=${2:-}
  [ -n "$name" ] && [ -f "/etc/sudoers.d/90-$name" ] || fail "nobody called '$name' was added with this script"
  [ "$name" != "${SUDO_USER:-}" ] || fail "you can't remove yourself"
  rm "/etc/sudoers.d/90-$name"
  pkill -KILL -u "$name" || true
  userdel --remove "$name" 2>/dev/null || fail "could not remove $name completely. They no longer have admin rights"
  echo "Done. $name can't log in any more."
  exit
fi

name=${1:-} key=${2:-}
[[ $name =~ ^[a-z][a-z0-9]{1,30}$ ]] || fail "use a short name in small letters, for example maria"
[[ $key != *$'\n'* && $key =~ ^(ssh-|ecdsa-|sk-) ]] && ssh-keygen -l -f - <<<"$key" >/dev/null 2>&1 ||
  fail "that is not a public SSH key. It is one line that starts with ssh-ed25519 or ssh-rsa"
! id "$name" >/dev/null 2>&1 || fail "there is already a user called $name"

useradd --create-home --shell /bin/bash "$name"
install -d -m 700 -o "$name" -g "$name" "/home/$name/.ssh"
echo "$key" > "/home/$name/.ssh/authorized_keys"
chown "$name:$name" "/home/$name/.ssh/authorized_keys"
chmod 600 "/home/$name/.ssh/authorized_keys"
(umask 337; echo "$name ALL=(ALL) NOPASSWD:ALL" > "/etc/sudoers.d/90-$name")
visudo -cqf "/etc/sudoers.d/90-$name" || { rm "/etc/sudoers.d/90-$name"; fail "the new rights were not accepted, so they were removed again"; }

echo "Done. Ask $name to log in now, to make sure it works:  ssh $name@THIS-SERVER"
