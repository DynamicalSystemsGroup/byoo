#!/usr/bin/env bash
# The one check: tests, lint, format, lock agreement, attribution rule. Stops at the first failure
# and names the step. Needs only uv and git. Run from anywhere:
#   ./scripts/check.sh         the fast tier: byoo's own checks (minutes, not the full suite)
#   ./scripts/check.sh --full  the same steps with BYOO_FULL=1 set, which is what CI and the PM's merge gate run:
#                              slow tests (over about 20 seconds) skip unless it is set
#   ./scripts/check.sh --checks  the fast tier's checks without its tests (lint, format, lock, attribution,
#                              crosswalk, vocabulary, identifiers): CI's checks job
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
# listed; every other file is scanned. None does: the records that quoted the rule left with WP18's
# pruning. Adding a file needs a reason in the commit message.
ATTRIBUTION_EXCLUDE=()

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
    case " ${ATTRIBUTION_EXCLUDE[*]-} " in *" $f "*) continue ;; esac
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
# The notes/mission-3 tests on the lock alone (WP36-K0), with the round trip's locked pins (the roundtrip group,
# WP36-K4): a module needing mcp and click or the cached CometBFT binary skips with its needs named
# (notes/mission-3/conftest.py). They run in seconds, so both tiers run them.
step "notes tests (notes/mission-3, on the lock alone)" env BYOO_LOCK_ONLY=1 uv run --frozen --group roundtrip pytest -rs notes/mission-3
phase=checks
step "lint" uv run --frozen ruff check .
step "format" uv run --frozen ruff format --check .
# ruff's extend-exclude skips notes/; the notes/mission-3 folders whose tests the notes step runs are named
# past it (WP36-K0, round B). notes/inputs/ and the rest stay excluded.
NOTES_TESTED=(notes/mission-3/conftest.py notes/mission-3/closure notes/mission-3/games notes/mission-3/identity
  notes/mission-3/response-paths notes/mission-3/research/mitigations/proofs notes/mission-3/research/reuse/roundtrip)
step "lint (notes/mission-3's tested folders)" uv run --frozen ruff check --no-force-exclude "${NOTES_TESTED[@]}"
step "format (notes/mission-3's tested folders)" uv run --frozen ruff format --check --no-force-exclude "${NOTES_TESTED[@]}"
step "lock" uv lock --check
step "attribution" attribution
step "crosswalk (docs/vocabulary/crosswalk/build.py)" uv run --frozen python docs/vocabulary/crosswalk/build.py --check
step "vocabulary (scripts/check_vocabulary.py)" uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
step "identifiers (scripts/check_vocabulary.py --identifiers)" uv run --frozen python scripts/check_vocabulary.py --identifiers --terms scripts/vocabulary-terms.txt --allow scripts/vocabulary-allow.txt
# The core's lines and all of src/byoo's beside R-12's limit, and the runtime dependencies (WP41): reported, not gated.
step "count (scripts/count_core.py)" uv run --frozen python scripts/count_core.py
echo "check passed"
