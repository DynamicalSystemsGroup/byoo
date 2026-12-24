#!/usr/bin/env bash
# Verify the read-only reference checkouts recorded in work-packages/references.md.
# For each table row (path in column 3, hash in column 6): git status --porcelain is
# empty and HEAD equals the recorded hash. Exits non-zero on any failure.
set -u
root="$(cd "$(dirname "$0")/.." && pwd)"
table="${1:-$root/work-packages/references.md}"
fail=0
n=0
while IFS='|' read -r _ name path _ _ hash _; do
  name="$(echo "$name" | xargs)"; path="$(echo "$path" | xargs)"; hash="$(echo "$hash" | xargs)"
  [[ "$path" == /* && "$hash" =~ ^[0-9a-f]{40}$ ]] || continue
  n=$((n + 1))
  if [ ! -d "$path/.git" ] && ! git -C "$path" rev-parse --git-dir >/dev/null 2>&1; then
    echo "FAIL $name: $path is not a git checkout"; fail=1; continue
  fi
  case "$path/" in "$root"/*) echo "FAIL $name: $path is inside the repository"; fail=1; continue;; esac
  head="$(git -C "$path" rev-parse HEAD 2>/dev/null)"
  if [ "$head" != "$hash" ]; then
    echo "FAIL $name: HEAD is ${head:-unknown}, recorded $hash"; fail=1
  fi
  dirty="$(git -C "$path" status --porcelain 2>&1)"
  if [ -n "$dirty" ]; then
    echo "FAIL $name: working tree not clean:"; echo "$dirty" | sed 's/^/  /'; fail=1
  fi
  [ "$fail" -eq 0 ] && echo "ok   $name $hash"
done < "$table"
if [ "$n" -lt 2 ]; then echo "FAIL: found $n reference rows in $table, expected at least 2"; exit 1; fi
exit "$fail"
