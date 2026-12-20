#!/usr/bin/env bash
# WP2b: re-run every measure script on the sample set (scope R-1) and exit non-zero if any script fails.
# Scripts run in parallel into a scratch directory; their output is then printed in a fixed order, each under
# the command that produced it. Output of the scripts is also under spikes/wp2b/out/ (git-ignored).
# About 2 to 3 minutes (the round trip dominates). Run from anywhere: spikes/wp2b/run_all.sh
set -u
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
RD=rdflib==7.6.0
cmds=(
  "uv run --frozen --package scat-tools --with $RD python spikes/wp2b/roundtrip.py"
  "uv run --frozen --package scat-tools --with $RD python spikes/wp2b/determinism.py"
  "uv run --frozen --package scat-tools --with $RD python spikes/wp2b/losses.py"
  "uv run --frozen --package scat-tools --with $RD python spikes/wp2b/nary.py"
  "uv run --with $RD --with pydantic --with pyyaml python spikes/wp2b/reuse.py"
)
i=0
for c in "${cmds[@]}"; do
  ( $c >"$tmp/$i.out" 2>&1; echo $? >"$tmp/$i.rc" ) &
  i=$((i + 1))
done
wait
echo "WP2b run_all: $(git rev-parse --short HEAD), $(date +%Y-%m-%d), sample set of scope R-1 (the scripts print their page counts)"
fail=0
i=0
for c in "${cmds[@]}"; do
  rc=$(cat "$tmp/$i.rc")
  echo
  echo "##### \$ $c"
  cat "$tmp/$i.out"
  echo "##### exit $rc"
  [ "$rc" -eq 0 ] || fail=1
  i=$((i + 1))
done
echo
if [ "$fail" -eq 0 ]; then echo "run_all: all scripts exited 0"; else echo "run_all: FAILED (see exit lines above)"; fi
exit "$fail"
