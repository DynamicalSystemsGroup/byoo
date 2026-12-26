#!/usr/bin/env bash
# The sharded full gate (ACE, 22 Dec 23:25): the same checks as `scripts/check.sh --full`, as parallel
# real logs on one tree. Usage: gate-shards.sh <tree> <label> [workers] [shard...]
#   workers: BYOO_TEST_WORKERS, default 2 (more needs ALLOW_MORE_WORKERS=1).
#   shard...: run only these (ACE, 24 Dec 17:35): names from the tree's scripts/shards.py (the one list CI
#   reads too) and the gate's own stages fast, scat and coverage. None named: all of them. A partial
#   re-run has exactly the environment of a full one (BYOO_FULL=1 and the same workers).
# Logs: $S/<label>-<name>.log, each ending with its own `rc=<n>`; the verdict is $S/<label>-verdict.txt.
# A tree that is not a clean commit is refused (exit 2); an unknown name is refused (exit 2).
# GATE_DRY_RUN=1 prints the stages it would start (`start <name>: <environment> <command>`) and starts
# nothing, writes no log (it writes and removes the lock), and skips the clean-tree check, the load hold and the
# image (a test reads it).
# QUICK=1: the quick check as shards (BYOO_FULL unset, no SCAT suite, no SCAT lint); the coverage check stays.
# Nothing here edits the tree.
set -u
tree=$1; label=$2; shift 2
workers=2
case "${1-}" in '' | *[!0-9]*) ;; *) workers=$1; shift ;; esac
if [ "$workers" -gt 2 ] && [ "${ALLOW_MORE_WORKERS:-}" != 1 ]; then echo "gate-shards.sh: $workers workers per shard do not fit this machine (load 60 at g23, 23 Dec): using 2; set ALLOW_MORE_WORKERS=1 to override" >&2; workers=2; fi
S=${S:-/private/tmp/claude-501/s/028331487638/scratchpad}
dry=${GATE_DRY_RUN:-0}
cd "$tree" || exit 1
quick=${QUICK:-0}
shard_names=$(python3 scripts/shards.py names) || { echo "gate-shards: $tree has no readable scripts/shards.py" >&2; exit 2; }
stages="fast"; [ "$quick" = 1 ] || stages="$stages scat"; stages="$stages coverage"
all_names="$shard_names $stages"
if [ "$#" -gt 0 ]; then
  for n in "$@"; do
    case " $(echo $all_names) " in *" $n "*) ;; *) echo "gate-shards: no shard or stage '$n' (known: $(echo $all_names))" >&2; exit 2 ;; esac
  done
  wanted=" $* "
else
  wanted=" $(echo $all_names) "
fi
want() { case "$wanted" in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
# The lock: this script's PID while it runs (the gate guard acts only while the lock names a live PID). Its path
# is named in scripts/gate-lock-path, which the guard reads too; GATE_LOCK overrides it (tests).
# The lock holds the PID (line 1) and that process's start time (line 2, `ps -o lstart=`): a reused PID has
# another start time. While the lock names a live gate (PID alive, start time equal), a second gate refuses to
# start; a stale lock (a dead PID, or another start time) is overwritten.
GATE_LOCK=${GATE_LOCK:-$(cat scripts/gate-lock-path)}
started() { echo $(ps -o lstart= -p "$1" 2>/dev/null); }
if [ -f "$GATE_LOCK" ]; then
  lpid=$(sed -n 1p "$GATE_LOCK"); lstart=$(echo $(sed -n 2p "$GATE_LOCK"))
  case "$lpid" in '' | *[!0-9]*) ;; *)
    if [ "$lpid" != $$ ] && [ -n "$lstart" ] && [ "$(started "$lpid")" = "$lstart" ]; then
      echo "gate-shards: a gate is running (pid $lpid, started $lstart; lock $GATE_LOCK); nothing started" >&2; exit 2
    fi ;;
  esac
fi
echo $$ > "$GATE_LOCK" && started $$ >> "$GATE_LOCK" || { echo "gate-shards: cannot write the lock $GATE_LOCK; nothing started" >&2; exit 2; }
trap 'if [ "$(sed -n 1p "$GATE_LOCK" 2>/dev/null)" = "$$" ]; then rm -f "$GATE_LOCK"; fi' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
# No gate while an evaluator's disposable form is up (scripts/usertest/form.sh's lock): a gate may rebuild its
# image. Checked after this gate's own lock is written, as form.sh checks the gate's after writing its own.
FORM_LOCK=${BYOO_FORM_LOCK:-/tmp/byoo-surface-disposable.lock}
if [ -e "$FORM_LOCK" ]; then
  echo "gate-shards: a disposable form is up (lock $FORM_LOCK: $(tr '\n' ' ' < "$FORM_LOCK")); nothing started" >&2; exit 2
fi
echo "lock: $GATE_LOCK holds $$"
# Refuse a tree that is not a clean commit (an unmerged path, a conflict marker, an uncommitted change): ACE, 23 Dec.
if [ "$dry" != 1 ] && [ -n "$(git -C "$tree" status --porcelain)" ]; then echo "gate-shards: $tree is not a clean commit (git status --porcelain shows changes); nothing started" >&2; exit 2; fi
if [ "$quick" = 1 ]; then unset BYOO_FULL; export BYOO_TEST_WORKERS=$workers; else export BYOO_FULL=1 BYOO_TEST_WORKERS=$workers; fi
# Start more work only while the 1-minute load is under HOLD (ACE: 15; 25 is the hard cap): wait up to 30 minutes, else exit 3.
HOLD=${HOLD:-15}; waited=0
while [ "$dry" != 1 ] && [ "$(uptime | sed 's/.*load averages*: //' | cut -d' ' -f1 | cut -d. -f1 | tr -d ,)" -ge "$HOLD" ]; do
  [ "$waited" -ge 1800 ] && { echo "gate-shards: load stayed at or above $HOLD for 30 minutes; nothing started" >&2; exit 3; }
  sleep 30; waited=$((waited + 30))
done
py() { uv run --frozen --all-packages "$@"; }
started() { echo "start $1: BYOO_FULL=$(printenv BYOO_FULL || echo '<unset>') BYOO_TEST_WORKERS=$(printenv BYOO_TEST_WORKERS) $2"; }
run() { # name, command...: in the background, its output and its rc in $S/<label>-<name>.log
  local n=$1; shift
  if [ "$dry" = 1 ]; then started "$n" "$*"; return; fi
  ( "$@" > "$S/$label-$n.log" 2>&1; echo "rc=$?" >> "$S/$label-$n.log" ) &
}
# The disposable image (D7): rebuilt only when what the image COPIES (src, packages, deploy, the lock, pyproject,
# LICENSE, NOTICE) changed since the last tree it was built for (the ACE, 23 Dec: every rebuild caches the whole
# context); the choice and its reason are logged in $S/$label-image.log. A full gate only (the quick tier runs no D7).
if [ "$quick" != 1 ] && [ "$dry" != 1 ]; then
  imglog="$S/$label-image.log"; state="$S/image-built-commit"
  last=$(cat "$state" 2>/dev/null || true)
  if [ -n "$last" ] && git cat-file -e "$last^{commit}" 2>/dev/null; then
    changed=$(git diff --name-only "$last" HEAD -- src packages deploy uv.lock pyproject.toml LICENSE NOTICE)
    why="changed since $last"
  else
    changed="(no record of a built tree)"; why=""
  fi
  if [ -z "$changed" ]; then
    echo "image: NOT rebuilt: nothing the image copies changed since $last" > "$imglog"
  else
    { echo "image: REBUILT $why: $(echo "$changed" | head -8 | tr '\n' ' ')"; docker compose --file deploy/compose.yaml build 2>&1 | tail -3; } > "$imglog" 2>&1
    if grep -q "Built" "$imglog"; then git rev-parse HEAD > "$state"; else echo "image: BUILD FAILED, see log" >> "$imglog"; fi
  fi
  cat "$imglog"
fi
# (1) the fast stages: check.sh's checks without its tests (lint, format, lock, attribution, contracts,
# architecture trace, vocabulary)
want fast && run fast scripts/check.sh --checks
# (2) the test shards, each one pytest process, its selection from scripts/shards.py
for n in $shard_names; do
  want "$n" && run "$n" py pytest -q -p no:cacheprovider $(python3 scripts/shards.py args "$n")
done
# (3) SCAT's suite (judged in the verdict from its log), then its lint and format (member configuration)
scat_suite="uv run --frozen --package scat-tools pytest -q -p no:cacheprovider"
scat_lint="uv run --frozen --package scat-tools ruff check . && uv run --frozen --package scat-tools ruff format --check ."
if want scat && [ "$dry" = 1 ]; then
  started scat "cd packages/scat-tools && $scat_suite; $scat_lint"
elif want scat; then
  ( cd packages/scat-tools || exit 1
    $scat_suite > "$S/$label-scat.log" 2>&1; echo "rc=$?" >> "$S/$label-scat.log"
    bash -c "$scat_lint" > "$S/$label-scat-lint.log" 2>&1; echo "rc=$?" >> "$S/$label-scat-lint.log" ) &
fi
# (4) after the rest: the coverage check (the union of the shards' collected ids equals the whole tree's)
if [ "$dry" = 1 ]; then
  want coverage && run coverage py python scripts/shards.py coverage
  exit 0
fi
wait
if want coverage; then # its ids in no shard, or extra or twice, also go to $S/<label>-coverage.diff (empty when equal)
  run coverage py python scripts/shards.py coverage; wait
  grep -E '^  (in no shard|extra or twice): ' "$S/$label-coverage.log" > "$S/$label-coverage.diff"
fi
{
  for n in fast $shard_names scat scat-lint coverage; do
    [ -f "$S/$label-$n.log" ] && want "${n%-lint}" || continue
    echo "$n: $(tail -1 "$S/$label-$n.log")"
  done
  for n in $shard_names; do want "$n" && echo "$n: $(grep -E '^=+ .*(passed|failed).* in [0-9.]+s|^[0-9]+ (passed|failed).* in ' "$S/$label-$n.log" | tail -1)"; done
  want scat && SCAT_JUDGE_ONLY=1 scripts/check.sh --scat-judge "$S/$label-scat.log" 2>&1 | tail -1
  want coverage && grep -E '^coverage: ' "$S/$label-coverage.log" | tail -1
  echo DONE
} > "$S/$label-verdict.txt" 2>&1
