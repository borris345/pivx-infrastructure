#!/bin/sh
# Runs every 5 minutes. If the node hasn't answered three times in a row, it gets restarted.
# It also gets one restart when the first download has finished, because it keeps gigabytes of memory it no longer needs.
# While it's starting up it answers with error 28, which is fine.
systemctl is-active --quiet pivxd || exit 0
count=/run/pivx-node-check
timeout "${1:-60}" /usr/local/bin/pivx-node getblockcount > /dev/null 2>&1
case $? in
  0)
    rm -f "$count"
    finished=/etc/pivx/first-download-done
    if [ ! -e "$finished" ] && /usr/local/bin/pivx-node getblockchaininfo | grep -q '"initial_block_downloading": false'; then
      touch "$finished"
      echo "The first download has finished. Restarting the node once, to free the memory it no longer needs"
      systemctl restart --no-block pivxd
    fi
    exit 0 ;;
  28) rm -f "$count"; exit 0 ;;
esac
failed=$(($(cat "$count" 2> /dev/null || echo 0) + 1))
echo "The node didn't answer ($failed of 3)"
echo "$failed" > "$count"
[ "$failed" -ge 3 ] || exit 0
rm -f "$count"
echo "Restarting the node"
systemctl restart --no-block pivxd
