#!/usr/bin/env bash
# Check the WP4 import of scat-tools against the read-only reference clone (work-packages/references.md):
# R-1 history, R-2 tree equality, R-3 excluded paths, R-4 count (optional), R-6/R-7/R-8/R-10.
# Not part of scripts/check.sh or CI: the reference clone is outside the repository.
#   scripts/check-scat-import.sh [pytest-output-file]
# With a file holding the output of a full SCAT run (scripts/check.sh --full prints it), R-4 compares
# it to baselines/scat-tools.md by the rule of scripts/check.sh --scat-judge. Writes nothing in the repository or the reference.
set -u
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root" || exit 1
REF=${SCAT_REF:-/Users/z/Documents/GitHub/byoo-refs/scat-tools}
SRC=ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4
P=packages/scat-tools
MAP=work-packages/WP4-import-commit-map.txt
BASELINE=baselines/scat-tools.md
LOG=${1-}

# The excluded paths, and the carve-outs (OD1 option a): files the suite reads, kept in the tree.
EXCLUDED=(work-packages decisions acceptance .github .claude CLAUDE.md ORG.md MISSION.md)
CARVED=(
  work-packages/check_metrics.py work-packages/metrics.jsonl decisions/log.md
  acceptance/release/evidence.md acceptance/probes/plan.md acceptance/walkthrough-chat.md
  acceptance/residue-sweep.md MISSION.md
)

fail=0
ok() { echo "ok   $*"; }
bad() { echo "FAIL $*"; fail=1; }
tmp=$(mktemp -d) || exit 1
trap 'rm -rf "$tmp"' EXIT

[ "$(git -C "$REF" rev-parse HEAD)" = "$SRC" ] || bad "reference HEAD is not $SRC"
join=${JOIN:-$(git log --merges --format=%H -n1 --grep='^WP4-U1: join scat-tools')}
if [ -z "$join" ]; then echo "FAIL no join commit found"; exit 1; fi
tip=$(git rev-parse "$join^2") || exit 1
[ "$(git rev-list --parents -n1 "$join" | wc -w)" -eq 3 ] && ok "R-1 join $join has two parents (second parent $tip)" ||
  bad "R-1 $join is not a two-parent merge"

# R-1: count, the map, and per-commit identity (author, committer, dates, message), in source order.
src_n=$(git -C "$REF" rev-list --count "$SRC")
imp_n=$(git rev-list --count "$tip")
[ "$src_n" = "$imp_n" ] && ok "R-1 commit count $imp_n equals source $src_n" || bad "R-1 count $imp_n vs $src_n"
[ "$(wc -l <"$MAP" | tr -d ' ')" = "$src_n" ] && ok "R-1 commit map has $src_n lines" || bad "R-1 map length"
git -C "$REF" rev-list "$SRC" | sort >"$tmp/src.sorted"
awk '{print $1}' "$MAP" | sort >"$tmp/map.old"
cmp -s "$tmp/src.sorted" "$tmp/map.old" && ok "R-1 map's old hashes are exactly the source's commits" ||
  bad "R-1 map old hashes differ from the source's"
git rev-list "$tip" | sort >"$tmp/imp.sorted"
awk '{print $2}' "$MAP" | sort >"$tmp/map.new"
cmp -s "$tmp/imp.sorted" "$tmp/map.new" && ok "R-1 map's new hashes are exactly the second-parent lineage" ||
  bad "R-1 map new hashes differ from the lineage"
fmt='%H%n%an|%ae|%aI|%cn|%ce|%cI%n%B%x00'
awk '{print $1}' "$MAP" | git -C "$REF" log --no-walk=unsorted --stdin --format="$fmt" |
  sed 's/^[0-9a-f]\{40\}$/H/' >"$tmp/a"
awk '{print $2}' "$MAP" | git log --no-walk=unsorted --stdin --format="$fmt" |
  sed 's/^[0-9a-f]\{40\}$/H/' >"$tmp/b"
cmp -s "$tmp/a" "$tmp/b" && ok "R-1 authors, committers, dates and messages equal, commit by commit" ||
  bad "R-1 commit metadata differs (diff -a $tmp/a $tmp/b)"
mod=$P/src/scat_tools/cli.py
pre=$(git log --follow --format=%H -- "$mod" | grep -cFf "$tmp/map.new")
[ "$pre" -ge 2 ] && ok "R-1 git log --follow $mod shows $pre commits from before the import" ||
  bad "R-1 --follow shows $pre imported commits"

# R-2: the tree at the second parent is the source's tree itself; the tree at HEAD is the source's
# minus the excluded paths with the carve-outs back, byte for byte, with modes.
[ "$(git rev-parse "$tip:$P")" = "$(git -C "$REF" rev-parse "$SRC^{tree}")" ] &&
  ok "R-2 $tip:$P is the source's tree object" || bad "R-2 the imported tip's tree is not the source's tree"
printf '%s\n' "${EXCLUDED[@]}" >"$tmp/excluded.lst"
printf '%s\n' "${CARVED[@]}" >"$tmp/carved.lst"
git -C "$REF" ls-tree -r "$SRC" | awk -F'\t' '
  FILENAME == ARGV[1] { E[++n] = $0; next }
  FILENAME == ARGV[2] { C[$0] = 1; next }
  { path = $2; keep = 1
    for (i = 1; i <= n; i++) if (path == E[i] || index(path, E[i] "/") == 1) keep = 0
    if (path in C) keep = 1
    if (keep) print }' "$tmp/excluded.lst" "$tmp/carved.lst" - | sort -t$'\t' -k2 >"$tmp/expect.tree"
git ls-tree -r "HEAD:$P" | sort -t$'\t' -k2 >"$tmp/have.tree"
if cmp -s "$tmp/expect.tree" "$tmp/have.tree"; then
  ok "R-2 modes, blob ids and paths equal the source's, minus exclusions ($(wc -l <"$tmp/have.tree" | tr -d ' ') files)"
else bad "R-2 tree listing differs"; diff "$tmp/expect.tree" "$tmp/have.tree" | head -20; fi
mkdir "$tmp/a.d" "$tmp/b.d"
git -C "$REF" archive "$SRC" | tar -x -C "$tmp/a.d"
for e in "${EXCLUDED[@]}"; do rm -rf "${tmp:?}/a.d/$e"; done
for c in "${CARVED[@]}"; do
  mkdir -p "$tmp/a.d/$(dirname "$c")"
  git -C "$REF" show "$SRC:$c" >"$tmp/a.d/$c"
done
git archive "HEAD:$P" | tar -x -C "$tmp/b.d"
if diff -r "$tmp/a.d" "$tmp/b.d" >"$tmp/diff.out" 2>&1; then ok "R-2 diff -r of the source archive (exclusions applied) against HEAD:$P is empty"
else bad "R-2 diff -r not empty"; head -20 "$tmp/diff.out"; fi

# R-3: excluded paths are absent (except the carve-outs), and readable from the imported history.
for e in "${EXCLUDED[@]}"; do
  left=$(git ls-files "$P/$e" | sed "s|^$P/||" | grep -vxF -f <(printf '%s\n' "${CARVED[@]}") || true)
  [ -z "$left" ] && ok "R-3 $e: nothing tracked beyond the carve-outs" || bad "R-3 $e still tracked: $left"
  one=$(git ls-tree -r --name-only "$tip" -- "$P/$e" | head -1)
  if [ -n "$one" ] && git show "$tip:$one" >/dev/null 2>&1; then ok "R-3 $e: readable from history ($one)"
  else bad "R-3 $e: not readable from $tip"; fi
done

# R-4: a given run output meets the baseline by the same rule as scripts/check.sh --full (total,
# failures, skips within the recorded range; the passed count alone differs by platform).
want=$(sed -n 's/^Total: \([0-9][0-9]*\)$/\1/p' "$BASELINE" | head -1)
if [ -n "$LOG" ]; then
  if out=$(scripts/check.sh --scat-judge "$LOG" 2>&1); then ok "R-4 $out"; else bad "R-4 $out"; fi
else echo "skip R-4: no run output given (baseline total ${want:-none})"; fi

# R-6: nothing rewrote the member's files.
[ -z "$(git status --porcelain -- "$P")" ] && ok "R-6 member tree clean against HEAD" || bad "R-6 member tree has changes"

# R-7: member pyproject equals the source's; the root adds no dependency; the lock agrees.
git -C "$REF" show "$SRC:pyproject.toml" | cmp -s - "$P/pyproject.toml" &&
  ok "R-7 member pyproject.toml equals the source's" || bad "R-7 member pyproject.toml differs"
grep -q '^dependencies = \[\]$' pyproject.toml && ok "R-7 root dependencies still empty" || bad "R-7 root dependencies changed"
uv lock --check >/dev/null 2>&1 && ok "R-7 uv lock --check" || bad "R-7 uv lock --check"

# R-8: sources untouched.
scripts/check-refs.sh >/dev/null 2>&1 && ok "R-8 check-refs.sh" || bad "R-8 check-refs.sh"
[ -z "$(git -C "$REF" status --porcelain)" ] && ok "R-8 reference clean" || bad "R-8 reference not clean"
for r in /Users/z/Documents/GitHub/scat-tools /Users/z/Documents/GitHub/ant-rdf; do
  if git -C "$r" worktree list 2>/dev/null | grep -q byoo; then bad "R-8 $r lists a byoo worktree"
  else ok "R-8 $r lists no byoo worktree"; fi
done
if git remote -v | grep -E '(^|[[:space:]])(/|file:)' >/dev/null; then bad "R-8 a remote is a local path"
else ok "R-8 no remote names a local path"; fi

# R-10: attribution patterns over the imported lineage and tree.
t=$(git log --format=%B "$tip" | grep -ciE '^[[:space:]]*co-authored''-by' || true)
g=$(git log --format=%B "$tip" | grep -ciE 'generated'' (by|with).*(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\b)' || true)
f=$(git grep -IiE 'generated'' (by|with).*(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\b)' HEAD -- "$P" | wc -l | tr -d ' ')
[ "$t" = 0 ] && [ "$g" = 0 ] && [ "$f" = 0 ] && ok "R-10 matches: trailers $t, generated-lines $g, in tree $f" ||
  bad "R-10 matches: trailers $t, generated-lines $g, in tree $f"

[ "$fail" -eq 0 ] && echo "import check passed" || echo "import check FAILED"
exit "$fail"
