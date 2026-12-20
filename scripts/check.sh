#!/usr/bin/env bash
# The one check: tests, lint, format, lock agreement, attribution rule. Stops at the first failure
# and names the step. Needs only uv and git. Run from anywhere:
#   ./scripts/check.sh         the fast tier: byoo's own checks (seconds)
#   ./scripts/check.sh --full  the fast tier plus SCAT's full suite and its own lint (over six
#                              minutes); this is what CI and the PM's merge gate run
# The uv run steps are --frozen so that only the lock step touches or checks the lock.
set -u
cd "$(dirname "$0")/.." || exit 1

full=0
case "${1-}" in
  "") ;;
  --full) full=1 ;;
  *)
    echo "usage: scripts/check.sh [--full]" >&2
    exit 2
    ;;
esac
[ "$#" -le 1 ] || {
  echo "usage: scripts/check.sh [--full]" >&2
  exit 2
}

# Files that quote the rule's own wording and would match the scan. Only files that match today are
# listed; every other file is scanned. Adding a file needs a reason in the commit message.
ATTRIBUTION_EXCLUDE=(
  work-packages/WP0-scope-of-work.md # quotes the rule's patterns (R-5, default 5)
  work-packages/WP0-decisions.md     # quotes the approval amendment that restates the rule
  work-packages/WP0-review.md        # records the attribution trial strings it was reviewed with
)

step() {
  local name=$1
  shift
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
# member's root). The passed count must equal the baseline in baselines/scat-tools.md (WP4 R-4): a
# lower count means a test was lost; a higher one means the baseline needs a new record.
SCAT_BASELINE=baselines/scat-tools.md
scat_suite() {
  local log rc passed want
  log=$(mktemp) || return 1
  (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider) |
    tee "$log"
  rc=${PIPESTATUS[0]}
  passed=$(grep -Eo '[0-9]+ passed' "$log" | tail -1 | cut -d' ' -f1)
  rm -f "$log"
  [ "$rc" -eq 0 ] || return "$rc"
  want=$(sed -n 's/^Passed: \([0-9][0-9]*\)$/\1/p' "$SCAT_BASELINE" 2>/dev/null | head -1)
  if [ -z "$want" ]; then
    echo "no 'Passed: N' line in $SCAT_BASELINE" >&2
    return 1
  fi
  if [ "${passed:-0}" -ne "$want" ]; then
    echo "scat-tools passed $passed tests, baseline is $want ($SCAT_BASELINE)" >&2
    return 1
  fi
  echo "scat-tools passed count $passed equals the baseline"
}

step "tests" uv run --frozen pytest
step "lint" uv run --frozen ruff check .
step "format" uv run --frozen ruff format --check .
step "lock" uv lock --check
step "attribution" attribution
if [ "$full" -eq 1 ]; then
  step "scat-tools tests (packages/scat-tools, full suite)" scat_suite
  step "scat-tools lint (member configuration)" bash -c \
    'cd packages/scat-tools && uv run --frozen --package scat-tools ruff check .'
  step "scat-tools format (member configuration)" bash -c \
    'cd packages/scat-tools && uv run --frozen --package scat-tools ruff format --check .'
fi
echo "check passed"
