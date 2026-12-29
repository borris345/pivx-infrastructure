#!/usr/bin/env bash
# Tests the change on GitHub, see .github/workflows/faster-sync.yml.
#   check.sh own-tests    PIVX's own tests: private payments, undoing blocks, and checking old blocks again
#   check.sh main|test    times real blocks with both versions, and compares every coin at the end
set -euo pipefail

if [ "$1" = own-tests ]; then
  mv /tmp/test_pivx ~/ # these tests make a folder with that name in /tmp
  ~/test_pivx --log_level=error --run_test='coins*,validation*,merkletree*,sapling*,pedersen*,txvalidation*,wallet_zkeys*,transaction_builder*'
  echo "- passed: the unit tests for coins, blocks and private payments"
  cp /tmp/pivxd-changed core/src/pivxd && cp /tmp/pivx-cli core/src/
  printf '[environment]\nSRCDIR=%s\nBUILDDIR=%s\nEXEEXT=\nRPCAUTH=%s/share/rpcauth/rpcauth.py\n[components]\nENABLE_WALLET=true\nENABLE_UTILS=true\nENABLE_BITCOIND=true\n' \
    "$PWD/core" "$PWD/core" "$PWD/core" > core/test/config.ini
  cp ideas/faster-sync/sapling_block_root.py core/test/functional/
  cd core/test/functional
  # The new test has to pass on both versions, and has to notice two mistakes that were made on purpose.
  for version in now changed; do
    cp "/tmp/pivxd-$version" ../../src/pivxd
    python3 sapling_block_root.py > /tmp/test.txt 2>&1 || { tail -40 /tmp/test.txt; echo "**FAILED: sapling_block_root.py with the version \"$version\"**"; exit 1; }
  done
  for mistake in no-check never-again; do
    cp "/tmp/pivxd-$mistake" ../../src/pivxd
    if python3 sapling_block_root.py > /tmp/test.txt 2>&1; then echo "**FAILED: the new test didn't notice the mistake \"$mistake\"**"; exit 1; fi
    grep -m1 -E 'AssertionError|JSONRPC' /tmp/test.txt >&2 || tail -5 /tmp/test.txt >&2
  done
  echo "- passed: the new test, sapling_block_root.py. It also noticed two mistakes that were made on purpose"
  cp /tmp/pivxd-changed ../../src/pivxd
  tests=$(ls sapling_*.py | grep -v block_root; ls feature_reindex.py mempool_reorg.py mining_pos_reorg.py rpc_invalidateblock.py rpc_blockchain.py wallet_reorgsrestore.py)
  failed=0
  for test in $tests; do
    # Some of these fail now and then on a busy computer, so a failed one gets a second chance.
    if python3 "$test" > /tmp/test.txt 2>&1 || python3 "$test" > /tmp/test.txt 2>&1; then
      echo "- passed: $test"
      continue
    fi
    tail -30 /tmp/test.txt >&2
    cp /tmp/pivxd-now ../../src/pivxd
    if python3 "$test" > /tmp/test.txt 2>&1; then
      echo "- **FAILED: $test**, and it passes without the change"
      failed=1
    else
      echo "- not counted: $test, because it fails without the change too"
    fi
    cp /tmp/pivxd-changed ../../src/pivxd
  done
  exit $failed
fi

network=$1
case $network in
  main) net=-testnet=0 blocks=300000 folder='' ;;
  test) net=-testnet blocks=180000 folder=/testnet6 ;;
esac
node() { v=$1 d=$2; shift 2; "/tmp/pivxd-$v" $net "-datadir=$d" -paramsdir=/opt/pivx/share/pivx -listen=0 -disablewallet "$@"; }
ask() { d=$1; shift; /tmp/pivx-cli $net "-datadir=$d" -rpcclienttimeout=3600 "$@"; }
ready() { for _ in $(seq 120); do ask "$1" getblockcount > /dev/null 2>&1 && return; sleep 2; done; echo "the node didn't start"; return 1; }
finish() { ask "$1" stop > /dev/null; while pgrep -f "pivxd.*datadir=$1" > /dev/null; do sleep 1; done; }

mkdir -p /tmp/net /tmp/blocks
node now /tmp/net -daemon -dbcache=4000 > /dev/null
while now=$(ask /tmp/net getblockcount 2> /dev/null || echo 0); [ "$now" -lt "$blocks" ]; do sleep 15; done
finish /tmp/net
mv "/tmp/net$folder/blocks"/blk*.dat /tmp/blocks/

for version in now changed changed now; do
  d=/tmp/run-$version
  rm -rf "$d" && mkdir -p "$d$folder/blocks" && cp /tmp/blocks/* "$d$folder/blocks/" && sync
  start=$(date +%s%N)
  node $version "$d" -reindex -connect=0 -dbcache=4000 -stopafterblockimport > /dev/null
  took=$((($(date +%s%N) - start) / 1000000))
  end=$(grep -o 'new best=[0-9a-f]* *height=[0-9]*' "$d$folder/debug.log" | tail -1)
  echo "$network $version $took ${end#new best=}" >> /tmp/result
done
python3 ideas/faster-sync/result.py /tmp/result

compare() { echo; python3 ideas/faster-sync/compare.py "/tmp/run-now$folder/chainstate" "/tmp/run-changed$folder/chainstate"; }
compare

# Now each version opens what the other one made, undoes many blocks, and does them again.
[ "$network" = test ] && back=10000 || back=1000
for made_by in now changed; do
  [ $made_by = now ] && opened_by=changed || opened_by=now
  d=/tmp/run-$made_by
  node $opened_by "$d" -daemon -connect=0 > /dev/null
  ready "$d"
  tip=$(ask "$d" getbestblockhash) height=$(ask "$d" getblockcount)
  from=$(ask "$d" getblockhash $((height - back + 1)))
  ask "$d" invalidateblock "$from"
  [ "$(ask "$d" getblockcount)" = $((height - back)) ] || { echo "undoing blocks failed"; exit 1; }
  if [ "$network" = test ]; then
    root=$(ask "$d" getblock "$(ask "$d" getbestblockhash)" | jq -r .finalsaplingroot)
    [ "$(ask "$d" getbestsaplinganchor)" = "$root" ] || { echo "the stored root is wrong after undoing blocks"; exit 1; }
  fi
  ask "$d" reconsiderblock "$from"
  [ "$(ask "$d" getbestblockhash)" = "$tip" ] || { echo "doing the blocks again failed"; exit 1; }
  finish "$d"
done
echo
echo "Each version undid and redid the last $back blocks that the other one had checked. After that:"
compare
