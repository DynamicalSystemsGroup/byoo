#!/usr/bin/env bash
# Verify the read-only reference checkouts recorded in a references table
# (default work-packages/references.md; an optional first argument names another).
# For each table row (path in column 3, hash in column 6; a relative path is read
# against the shared checkout's root, which is the repository root when run there
# and the checkout the worktrees share when run from one; an absolute one as it stands): HEAD equals the recorded
# hash and git status --porcelain is empty. Exits non-zero on any failure.
# The checkouts are read only: every git call uses --git-dir (and --work-tree),
# never -C, and status runs with optional locks off so it never rewrites the index.
set -u
root="$(cd "$(dirname "$0")/.." && pwd)"
shared="$(cd "$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)/.." && pwd)"
table="${1:-$root/work-packages/references.md}"
fail=0
n=0
while IFS='|' read -r _ name path _ _ hash _; do
  name="$(echo "$name" | xargs)"; path="$(echo "$path" | xargs)"; hash="$(echo "$hash" | xargs)"
  [[ ( "$path" == /* || "$path" == ./* || "$path" == ../* ) && "$hash" =~ ^[0-9a-f]{40}$ ]] || continue
  case "$path" in /*) ;; *) path="$shared/$path"; [ -d "$path" ] && path="$(cd "$path" && pwd)";; esac
  n=$((n + 1))
  if ! git --git-dir="$path/.git" rev-parse --git-dir >/dev/null 2>&1; then
    echo "FAIL $name: $path is not a git checkout"; fail=1; continue
  fi
  case "$path/" in "$root"/*|"$shared"/*) echo "FAIL $name: $path is inside the repository"; fail=1; continue;; esac
  head="$(git --git-dir="$path/.git" rev-parse --verify -q HEAD 2>/dev/null)"
  if [ "$head" != "$hash" ]; then
    echo "FAIL $name: HEAD is ${head:-unknown}, recorded $hash"; fail=1
  fi
  dirty="$(GIT_OPTIONAL_LOCKS=0 git --no-optional-locks --git-dir="$path/.git" --work-tree="$path" status --porcelain 2>&1)"
  if [ -n "$dirty" ]; then
    echo "FAIL $name: working tree not clean:"; echo "$dirty" | sed 's/^/  /'; fail=1
  fi
  [ "$fail" -eq 0 ] && echo "ok   $name $hash"
done < "$table"
if [ "$n" -lt 2 ]; then echo "FAIL: found $n reference rows in $table, expected at least 2"; exit 1; fi
exit "$fail"
