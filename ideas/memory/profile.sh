#!/usr/bin/env bash
# Finds out what fills the memory around block 1.3 million, with a tool that remembers who asked for every piece.
#   profile.sh PIVXD
set -euo pipefail
d=/tmp/profile && mkdir -p $d /tmp/dumps
ask() { /tmp/pivx-cli -testnet=0 -datadir=$d -rpcclienttimeout=900 "$@"; }
upto() { while now=$(ask getblockcount 2> /dev/null || echo 0); [ "$now" -lt "$1" ]; do sleep 15; done; echo "reached block $now"; }
finish() { ask stop > /dev/null; while pgrep -f "pivxd.*datadir=$d" > /dev/null; do sleep 2; done; }
options="-testnet=0 -datadir=$d -paramsdir=/opt/pivx/share/pivx -listen=0 -disablewallet"
"$1" $options > /dev/null &
upto 1200000
finish
LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libtcmalloc.so.4 HEAPPROFILE=/tmp/dumps/p HEAP_PROFILE_ALLOCATION_INTERVAL=0 \
  HEAP_PROFILE_INUSE_INTERVAL=$((256 * 1024 * 1024)) "$1" $options > /dev/null &
timeout 7200 bash -c "$(declare -f ask upto); d=$d; upto 1330000" || echo "stopped after two hours"
ls -l /tmp/dumps | tail -3
biggest=$(for f in /tmp/dumps/*.heap; do echo "$(head -1 "$f" | sed -E 's/.*: *[0-9]+: *([0-9]+) \[.*/\1/') $f"; done | sort -n | tail -1)
echo "In use at the biggest moment: $((${biggest% *} / 1000000)) MB"
echo '```'
google-pprof --text "$1" "${biggest#* }" 2> /dev/null | head -25
echo
echo "With everything they called:"
google-pprof --text --cum "$1" "${biggest#* }" 2> /dev/null | head -60
echo '```'
finish || true
