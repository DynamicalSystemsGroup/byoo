#!/usr/bin/env bash
# The one check: tests, lint, format, lock agreement, attribution rule. Stops at the first failure
# and names the step. Needs only uv and git. Run from anywhere:
#   ./scripts/check.sh         the fast tier: byoo's own checks, including the contracts check and the architecture trace check (minutes, not the full suite)
#   ./scripts/check.sh --full  the fast tier plus SCAT's full suite and its own lint (over six
#                              minutes); this is what CI and the PM's merge gate run.
#                              --full sets BYOO_FULL=1; slow tests (over about 20 seconds) skip unless it is set
#   ./scripts/check.sh --checks  the fast tier's checks without its tests (lint, format, lock, attribution,
#                              contracts, architecture trace, vocabulary): CI's checks job and the sharded gate
#   ./scripts/check.sh --scat    SCAT's full suite and its own lint and format only: CI's SCAT job
# The uv run steps are --frozen so that only the lock step touches or checks the lock.
set -u
cd "$(dirname "$0")/.." || exit 1

full=0 checks=0 scat=0
case "${1-}" in
  "") ;;
  --checks) checks=1 ;;
  --scat) scat=1 ;;
  --scat-judge) # test hook: judge a saved pytest output file against the baseline, and stop
    [ "$#" -eq 2 ] && [ -f "$2" ] || { echo "usage: scripts/check.sh --scat-judge FILE" >&2; exit 2; }
    SCAT_JUDGE_ONLY=1 ;;
  --full) full=1; export BYOO_FULL=1 ;;
  *)
    echo "usage: scripts/check.sh [--full|--checks|--scat]" >&2
    exit 2
    ;;
esac
[ -n "${SCAT_JUDGE_ONLY-}" ] || [ "$#" -le 1 ] || {
  echo "usage: scripts/check.sh [--full|--checks|--scat]" >&2
  exit 2
}

# Files that quote the rule's own wording and would match the scan. Only files that match today are
# listed; every other file is scanned. Adding a file needs a reason in the commit message.
ATTRIBUTION_EXCLUDE=(
  work-packages/WP0-scope-of-work.md # quotes the rule's patterns (R-5, default 5)
  work-packages/WP0-decisions.md     # quotes the approval amendment that restates the rule
  work-packages/WP0-review.md        # records the attribution trial strings it was reviewed with
)

# Which phases a tier runs: the tests (the fast and full tiers), the checks (all but --scat), SCAT's suite and
# lint (--full and --scat, below). A step outside its tier's phases is skipped.
phase=tests
in_tier() {
  case "$phase" in
    tests) [ "$checks" -eq 0 ] && [ "$scat" -eq 0 ] ;;
    checks) [ "$scat" -eq 0 ] ;;
    *) return 0 ;;
  esac
}
step() {
  local name=$1
  shift
  in_tier || return 0
  echo "==> $name"
  if ! "$@"; then
    echo "FAILED: $name" >&2
    exit 1
  fi
}

# Patterns are built from fragments so this script does not match itself.
attribution() {
  local trailer="co-authored""-by:"
  local gen="generated"" (by|with)"
  local tools="(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\\b)"
  local range=HEAD bad=0 f hits
  if git rev-parse --verify --quiet origin/main >/dev/null; then
    range=origin/main..HEAD
  fi
  if git log --format=%B "$range" | grep -iE "^[[:space:]]*$trailer"; then
    echo "commit message carries a trailer (range $range)" >&2
    bad=1
  fi
  if git log --format=%B "$range" | grep -iE "$gen.*$tools"; then
    echo "commit message carries an AI-attribution line (range $range)" >&2
    bad=1
  fi
  while IFS= read -r f; do
    case " ${ATTRIBUTION_EXCLUDE[*]} " in *" $f "*) continue ;; esac
    [ -f "$f" ] || continue
    if hits=$(grep -IniE "$gen.*$tools" -- "$f"); then
      echo "$f: $hits" >&2
      bad=1
    fi
  done < <(git ls-files)
  return $bad
}

# SCAT's full suite, run from the member directory (its tests find fixtures by paths relative to the
# member's root). The judgement (WP4 R-4) is on the pytest summary line, against baselines/scat-tools.md:
#   - no failures and no errors (pytest's exit status, and the summary line itself);
#   - passed + skipped equals `Total:` (a lower total means a test was lost; a higher one means the
#     baseline needs a new record);
#   - skipped equals exactly `Skipped:` on macOS (Darwin) and exactly `Skipped:` plus
#     `Environment-skips:` on Linux (the tests that skip off macOS, see the baseline); any other
#     platform fails. A passed count is never judged alone: it differs by platform.
#     With --scat-judge only, SCAT_JUDGE_PLATFORM overrides `uname -s` so both can be tested on one machine.
SCAT_BASELINE=baselines/scat-tools.md
baseline_value() { sed -n "s/^$1: \([0-9][0-9]*\)\$/\1/p" "$SCAT_BASELINE" 2>/dev/null | head -1; }
scat_judge() { # $1: file holding pytest's output
  local line passed skipped total base_skips env_skips plat want
  plat=$(uname -s)
  [ -z "${SCAT_JUDGE_ONLY-}" ] || plat=${SCAT_JUDGE_PLATFORM:-$plat}
  line=$(grep -E '^(=+ )?([0-9]+ [a-z]+(, )?)+ .*in [0-9.]+s' "$1" | tail -1)
  passed=$(echo "$line" | grep -Eo '[0-9]+ passed' | cut -d' ' -f1)
  skipped=$(echo "$line" | grep -Eo '[0-9]+ skipped' | cut -d' ' -f1)
  total=$(baseline_value Total)
  base_skips=$(baseline_value Skipped)
  env_skips=$(baseline_value Environment-skips)
  if [ -z "$total" ] || [ -z "$base_skips" ] || [ -z "$env_skips" ]; then
    echo "need 'Total:', 'Skipped:' and 'Environment-skips:' lines in $SCAT_BASELINE" >&2
    return 1
  fi
  passed=${passed:-0}
  skipped=${skipped:-0}
  if echo "$line" | grep -Eq '[0-9]+ (failed|error)'; then
    echo "scat-tools has failures or errors: $line" >&2
    return 1
  fi
  if [ $((passed + skipped)) -ne "$total" ]; then
    echo "scat-tools ran $((passed + skipped)) tests ($passed passed, $skipped skipped), baseline total is $total ($SCAT_BASELINE)" >&2
    return 1
  fi
  case "$plat" in
    Darwin) want=$base_skips ;;
    Linux) want=$((base_skips + env_skips)) ;;
    *)
      echo "scat-tools baseline has no skip count for platform '$plat' (only Darwin and Linux)" >&2
      return 1
      ;;
  esac
  if [ "$skipped" -ne "$want" ]; then
    echo "scat-tools skipped $skipped tests, baseline requires exactly $want on $plat ($SCAT_BASELINE)" >&2
    return 1
  fi
  echo "scat-tools: $passed passed, $skipped skipped, total $total equals the baseline"
}
scat_suite() {
  local log rc
  log=$(mktemp) || return 1
  (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider) |
    tee "$log"
  rc=${PIPESTATUS[0]}
  if [ "$rc" -ne 0 ]; then
    rm -f "$log"
    return "$rc"
  fi
  scat_judge "$log"
  rc=$?
  rm -f "$log"
  return "$rc"
}

if [ -n "${SCAT_JUDGE_ONLY-}" ]; then
  scat_judge "$2"
  exit $?
fi

# --all-packages installs the workspace members (scat-tools), which the root tests import.
phase=tests
step "tests" uv run --frozen --all-packages pytest
phase=checks
step "lint" uv run --frozen ruff check .
step "format" uv run --frozen ruff format --check .
step "lock" uv lock --check
step "attribution" attribution
step "contracts (docs/contracts/check.py)" uv run --frozen docs/contracts/check.py
step "architecture trace (docs/architecture/check.py)" uv run --frozen docs/architecture/check.py
step "vocabulary (scripts/check_vocabulary.py)" uv run --frozen --all-packages python scripts/check_vocabulary.py
phase=scat
if [ "$full" -eq 1 ] || [ "$scat" -eq 1 ]; then
  step "scat-tools tests (packages/scat-tools, full suite)" scat_suite
  step "scat-tools lint (member configuration)" bash -c \
    'cd packages/scat-tools && uv run --frozen --package scat-tools ruff check .'
  step "scat-tools format (member configuration)" bash -c \
    'cd packages/scat-tools && uv run --frozen --package scat-tools ruff format --check .'
fi
echo "check passed"
