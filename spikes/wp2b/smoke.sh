#!/usr/bin/env bash
# WP2b-U1 smoke test: runs the converter prototype on two vaults, twice, and checks what it can.
# Output goes to spikes/wp2b/out/ (git-ignored). Run from anywhere: spikes/wp2b/smoke.sh
set -eu
cd "$(dirname "$0")/../.."
S=packages/scat-tools
OUT=spikes/wp2b/out/smoke
rm -rf "$OUT"
mkdir -p "$OUT"
run() { uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/convert.py "$@"; }

check() { # name vault [records]
  local name=$1 vault=$2 recs=${3-}
  echo "=== $name: $vault"
  local extra=()
  [ -z "$recs" ] || extra=(--records "$recs")
  run roundtrip "$vault" "$OUT/$name/run1" ${extra[@]+"${extra[@]}"}
  run to-ttl "$vault" "$OUT/$name/run2.ttl" ${extra[@]+"${extra[@]}"} >/dev/null
  cmp "$OUT/$name/run1/store.ttl" "$OUT/$name/run2.ttl"
  echo "second run: identical bytes"
  uv run --frozen --package scat-tools --with rdflib==7.6.0 python -c "
import sys
from rdflib import Graph
g = Graph().parse(sys.argv[1], format='turtle')
print('rdflib parse ok:', len(g), 'triples')" "$OUT/$name/run1/store.ttl"
  echo "first lines of the store:"
  head -12 "$OUT/$name/run1/store.ttl"
}

check vault20 "$S/research/toolchain/spike/vault" spikes/wp2b/smoke_records.json
check contracts "$S/contracts/examples"
echo "smoke passed"
