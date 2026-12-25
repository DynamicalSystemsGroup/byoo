#!/usr/bin/env bash
# The sharded full gate (ACE, 22 Dec 23:25): the same checks as `scripts/check.sh --full`, as parallel
# real logs on one tree. Usage: gate-shards.sh <tree> <label> [workers]   (workers: BYOO_TEST_WORKERS, default 2;
# 4 once the worker cap is in dev). Logs: $S/<label>-{fast,s1-locality,s2-domain,s3-surface,s4-rest,scat,collect-*}.log,
# a tree that is not a clean commit is refused (exit 2). Each log ends with its own `rc=<n>`; the verdict is $S/<label>-verdict.txt. Nothing here edits the tree.
set -u
tree=$1; label=$2; workers=${3:-2}
if [ "$workers" -gt 2 ] && [ "${ALLOW_MORE_WORKERS:-}" != 1 ]; then echo "gate-shards.sh: $workers workers per shard do not fit this machine (load 60 at g23, 23 Dec): using 2; set ALLOW_MORE_WORKERS=1 to override" >&2; workers=2; fi
S=${S:-/private/tmp/claude-501/s/028331487638/scratchpad}
cd "$tree" || exit 1
# Refuse a tree that is not a clean commit (an unmerged path, a conflict marker, an uncommitted change): ACE, 23 Dec.
if [ -n "$(git -C "$tree" status --porcelain)" ]; then echo "gate-shards: $tree is not a clean commit (git status --porcelain shows changes); nothing started" >&2; exit 2; fi
# QUICK=1: the quick check as shards (BYOO_FULL unset, no SCAT suite, no SCAT lint); the coverage check stays.
quick=${QUICK:-0}
if [ "$quick" = 1 ]; then unset BYOO_FULL; export BYOO_TEST_WORKERS=$workers; else export BYOO_FULL=1 BYOO_TEST_WORKERS=$workers; fi
# Start more work only while the 1-minute load is under HOLD (ACE: 15; 25 is the hard cap): wait up to 30 minutes, else exit 3.
HOLD=${HOLD:-15}; waited=0
while [ "$(uptime | sed 's/.*load averages*: //' | cut -d' ' -f1 | cut -d. -f1 | tr -d ,)" -ge "$HOLD" ]; do
  [ "$waited" -ge 1800 ] && { echo "gate-shards: load stayed at or above $HOLD for 30 minutes; nothing started" >&2; exit 3; }
  sleep 30; waited=$((waited + 30))
done
py() { uv run --frozen --all-packages "$@"; }
run() { # name, command...
  local n=$1; shift
  ( "$@" > "$S/$label-$n.log" 2>&1; echo "rc=$?" >> "$S/$label-$n.log" ) &
}
# (1) the fast stages: lint, format, lock, contracts, vocabulary, attribution
fast() {
  py ruff check . && py ruff format --check . && uv lock --check &&
  py docs/contracts/check.py && py python scripts/check_vocabulary.py || return 1
  local bad=0 f
  if git rev-parse --verify --quiet origin/main >/dev/null; then r=origin/main..HEAD; else r=HEAD; fi
  git log --format=%B "$r" | grep -iE "^[[:space:]]*co-authored-by:" && bad=1
  git log --format=%B "$r" | grep -iE "generated (by|with).*(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\b)" && bad=1
  while IFS= read -r f; do
    case "$f" in work-packages/WP0-scope-of-work.md|work-packages/WP0-decisions.md|work-packages/WP0-review.md) continue;; esac
    [ -f "$f" ] || continue
    grep -IniE "generated (by|with).*(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\b)" -- "$f" && bad=1
  done < <(git ls-files)
  return $bad
}
SHARD2="--ignore=tests/domain/test_locality.py tests/domain tests/ant tests/factors tests/coupling"
# tests/test_bounded_everywhere.py runs WITH the surface directory (after it): the surface registers its own drivers and hostile values
# in the registry the file reads, so alone it has 506 ids and after tests/surface 932 (g34, 23 Dec: 426 ids ran in no shard)
SHARD3="tests/surface"
SHARD3B="tests/test_bounded_everywhere.py"   # its own shard (G38): alone it peaks at 2.3 GB; after tests/surface in one process the watchdog stopped it at 6 GB
SHARD4=$(ls -d tests/*/ tests/*.py | grep -vE '^tests/(domain|ant|factors|coupling|surface|__pycache__)/?$|^tests/test_bounded_everywhere.py$|^tests/conftest.py$' | tr '\n' ' ')  # conftest.py is no test file: named on the command line, pytest collects it as one (g43)
# The disposable image (D7): rebuilt only when what the image COPIES (src, packages, deploy, the lock, pyproject,
# LICENSE, NOTICE) changed since the last tree it was built for (the ACE, 23 Dec: every rebuild caches the whole
# context); the choice and its reason are logged in $S/$label-image.log. A full gate only (the quick tier runs no D7).
if [ "$quick" != 1 ]; then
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
run fast fast
run s1-locality py pytest -q -p no:cacheprovider tests/domain/test_locality.py
run s2-domain py pytest -q -p no:cacheprovider $SHARD2
run s3-surface py pytest -q -p no:cacheprovider $SHARD3
run s3b-bounded py pytest -q -p no:cacheprovider $SHARD3B
run s4-rest py pytest -q -p no:cacheprovider $SHARD4
if [ "$quick" != 1 ]; then
  ( cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider > "$S/$label-scat.log" 2>&1; echo "rc=$?" >> "$S/$label-scat.log" ) &
fi
wait
# SCAT lint and format (member configuration) and the coverage check
if [ "$quick" != 1 ]; then
  ( cd packages/scat-tools && uv run --frozen --package scat-tools ruff check . && uv run --frozen --package scat-tools ruff format --check . ) > "$S/$label-scat-lint.log" 2>&1; echo "rc=$?" >> "$S/$label-scat-lint.log"
fi
py pytest --collect-only -q -p no:cacheprovider tests > "$S/$label-collect-all.log" 2>&1; echo "rc=$?" >> "$S/$label-collect-all.log"
{ py pytest --collect-only -q -p no:cacheprovider tests/domain/test_locality.py;   # one collection per shard: an --ignore applies to all paths of a run
  py pytest --collect-only -q -p no:cacheprovider $SHARD2; py pytest --collect-only -q -p no:cacheprovider $SHARD3; py pytest --collect-only -q -p no:cacheprovider $SHARD3B
  py pytest --collect-only -q -p no:cacheprovider $SHARD4; } > "$S/$label-collect-union.log" 2>&1; echo "rc=$?" >> "$S/$label-collect-union.log"
{
  for n in fast s1-locality s2-domain s3-surface s3b-bounded s4-rest scat scat-lint collect-all collect-union; do
    [ -f "$S/$label-$n.log" ] || continue
    echo "$n: $(tail -1 "$S/$label-$n.log")"
  done
  for n in s1-locality s2-domain s3-surface s3b-bounded s4-rest; do echo "$n: $(grep -E '^=+ .*(passed|failed).* in [0-9.]+s|^[0-9]+ (passed|failed).* in ' "$S/$label-$n.log" | tail -1)"; done
  [ "$quick" = 1 ] || SCAT_JUDGE_ONLY=1 scripts/check.sh --full "$S/$label-scat.log" 2>&1 | tail -1
  if diff <(grep '::' "$S/$label-collect-all.log" | sort) <(grep '::' "$S/$label-collect-union.log" | sort) > "$S/$label-coverage.diff"; then
    echo "coverage: the shards' test ids equal the whole tree's ($(grep -c '::' "$S/$label-collect-all.log") ids)"
  else
    echo "coverage: DIFFERS, see $S/$label-coverage.diff"
  fi
  echo DONE
} > "$S/$label-verdict.txt" 2>&1
