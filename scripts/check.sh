#!/usr/bin/env bash
# The one check: tests, lint, format, lock agreement, attribution rule. Stops at the first failure
# and names the step. Needs only uv and git. Run from anywhere:
#   ./scripts/check.sh         the fast tier: byoo's own checks, including the contracts check (minutes, not the full suite)
#   ./scripts/check.sh --full  the same steps with BYOO_FULL=1 set, which is what CI and the PM's merge gate run:
#                              slow tests (over about 20 seconds) skip unless it is set
#   ./scripts/check.sh --checks  the fast tier's checks without its tests (lint, format, lock, attribution,
#                              crosswalk, contracts, vocabulary): CI's checks job
# The uv run steps are --frozen so that only the lock step touches or checks the lock.
set -u
cd "$(dirname "$0")/.." || exit 1

checks=0
case "${1-}" in
  "") ;;
  --checks) checks=1 ;;
  --full) export BYOO_FULL=1 ;;
  *)
    echo "usage: scripts/check.sh [--full|--checks]" >&2
    exit 2
    ;;
esac
[ "$#" -le 1 ] || {
  echo "usage: scripts/check.sh [--full|--checks]" >&2
  exit 2
}

# Files that quote the rule's own wording and would match the scan. Only files that match today are
# listed; every other file is scanned. Adding a file needs a reason in the commit message.
ATTRIBUTION_EXCLUDE=(
  work-packages/WP0-scope-of-work.md # quotes the rule's patterns (R-5, default 5)
  work-packages/WP0-decisions.md     # quotes the approval amendment that restates the rule
  work-packages/WP0-review.md        # records the attribution trial strings it was reviewed with
)

# Which phases a tier runs: the tests (the fast and full tiers) and the checks (every tier). --checks skips the
# tests phase; a step outside its tier's phases is skipped.
phase=tests
in_tier() {
  case "$phase" in
    tests) [ "$checks" -eq 0 ] ;;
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

phase=tests
step "tests" uv run --frozen pytest
phase=checks
step "lint" uv run --frozen ruff check .
step "format" uv run --frozen ruff format --check .
step "lock" uv lock --check
step "attribution" attribution
step "crosswalk (notes/mission-2/crosswalk/build.py)" uv run --frozen python notes/mission-2/crosswalk/build.py --check
step "contracts (docs/contracts/check.py)" uv run --frozen docs/contracts/check.py
step "vocabulary (scripts/check_vocabulary.py)" uv run --frozen python scripts/check_vocabulary.py
echo "check passed"
