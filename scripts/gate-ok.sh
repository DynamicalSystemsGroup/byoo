#!/bin/sh
# usage: pm4-gate-ok.sh <gate log> <baselines/scat-tools.md of the MERGED tree>
# A gate passes only if the log's last line is exactly rc=0 AND SCAT's counts in the log equal the baseline file.
log="$1"; base="$2"
tail -1 "$log" | grep -qx 'rc=0' || { echo "NOT OK: last line is not exactly rc=0: $(tail -1 "$log")"; exit 1; }
line=$(grep -h '^scat-tools: ' "$log" | tail -1)
[ -n "$line" ] || { echo "NOT OK: no 'scat-tools:' counts line in the log"; exit 1; }
p=$(echo "$line" | sed -n 's/^scat-tools: \([0-9]*\) passed, \([0-9]*\) skipped, total \([0-9]*\).*/\1/p')
s=$(echo "$line" | sed -n 's/^scat-tools: \([0-9]*\) passed, \([0-9]*\) skipped, total \([0-9]*\).*/\2/p')
t=$(echo "$line" | sed -n 's/^scat-tools: \([0-9]*\) passed, \([0-9]*\) skipped, total \([0-9]*\).*/\3/p')
bp=$(sed -n 's/^Passed: \([0-9]*\)$/\1/p' "$base" | head -1)
bs=$(sed -n 's/^Skipped: \([0-9]*\)$/\1/p' "$base" | head -1)
bt=$(sed -n 's/^Total: \([0-9]*\)$/\1/p' "$base" | head -1)
[ "$p/$s/$t" = "$bp/$bs/$bt" ] || { echo "NOT OK: log $p/$s/$t != baseline $bp/$bs/$bt"; exit 1; }
echo "OK: rc=0 and SCAT $p passed/$s skipped/$t total equals the baseline"
