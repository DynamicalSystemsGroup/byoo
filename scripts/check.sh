#!/usr/bin/env bash
# The one check: tests, lint, format, lock agreement, attribution rule. Stops at the first failure
# and names the step. Needs only uv and git. Run from anywhere: ./scripts/check.sh
# The uv run steps are --frozen so that only the lock step touches or checks the lock.
set -u
cd "$(dirname "$0")/.." || exit 1

# Files that state the attribution rule itself; the AI-attribution-line scan skips them.
# Adding a file here needs a reason in the commit message.
ATTRIBUTION_EXCLUDE=(
  AGENTS.md
  ORG.md
  work-packages/README.md
  work-packages/MISSION-decisions.md
  work-packages/WP0-scope-of-work.md
  work-packages/WP0-decisions.md
  work-packages/WP0-review.md
  work-packages/WP1-scope-of-work.md
  work-packages/WP1-decisions.md
  work-packages/driver-log.md
  .claude/agents/pm.md
  scripts/check.sh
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

step "tests" uv run --frozen pytest
step "lint" uv run --frozen ruff check .
step "format" uv run --frozen ruff format --check .
step "lock" uv lock --check
step "attribution" attribution
echo "check passed"
