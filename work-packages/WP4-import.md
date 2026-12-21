# WP4: the import record (D-2) and the layout note (D-6)

How scat-tools came into this repository, exactly, and how to repeat or check it. Terms as in `glossary.yaml`. Commit hashes are those of branch `WP4-U1` before the PM's merge to `dev` (a `--no-ff` merge keeps them).

## Source

| | |
|---|---|
| Repository | `github.com/DynamicalSystemsGroup/scat-tools`, branch `dev` |
| Commit | `ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4` (7 Dec 2026, "Merge pull request #38 from DynamicalSystemsGroup/narrative-not-account") |
| Read from | the read-only reference clone `/Users/z/Documents/GitHub/byoo-refs/scat-tools` (`work-packages/references.md`), never from the supervisor's own checkout |
| History size | 1533 commits reachable from the source commit; 975 tracked files |
| Tool | git-filter-repo `a40bce548d2c` (`git filter-repo --version`) |

## Commits on the branch

| Commit | What |
|---|---|
| `e0b140c7351037b953229a16ae9b83c04caaf7e9` | the import tip: SCAT's history, rewritten under `packages/scat-tools/` (second parent of the join) |
| `0ed307ac29dbd0ef070caa0bb82a2bf7b14507c1` | the join: `--no-ff` merge of the import tip into byoo's `dev` line at `2a0fea81` (two parents: `2a0fea81`, `e0b140c7`) |
| `15dcdf5ab831d9d8358f75ea9c910ac416698b1f` | the exclusion commit: the excluded paths `git rm`-ed, the carve-outs kept |
| `b00e7b494224abd2cc242a2037045ba0e52781af` | the workspace wiring: root `pyproject.toml`, `uv.lock` |
| `26c3a2820673ad8cf73d0298d6766c894dcf3319` | `scripts/check.sh --full`, CI, `scripts/check-scat-import.sh`, the commit map |

## Method and exact commands

Scratch work is outside the repository, in the session scratchpad (`$S`). Nothing is written to the reference clone or to the source repositories.

```
git clone --no-local /Users/z/Documents/GitHub/byoo-refs/scat-tools $S/scat-scratch
cd $S/scat-scratch
git checkout -b import ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4
git filter-repo --preserve-commit-hashes --to-subdirectory-filter packages/scat-tools --force
#   HEAD is e0b140c7351037b953229a16ae9b83c04caaf7e9; 1533 commits

cd /Users/z/Documents/GitHub/byoo-wt/WP4-U1        # worktree of branch WP4-U1, from dev at 2a0fea81
git fetch $S/scat-scratch import                   # FETCH_HEAD = e0b140c7...
git merge --allow-unrelated-histories --no-ff FETCH_HEAD   # message: "WP4-U1: join scat-tools (...)"
git rm -rq packages/scat-tools/{work-packages,decisions,acceptance,.github,.claude,CLAUDE.md,ORG.md,MISSION.md}
git checkout e0b140c7 -- packages/scat-tools/<each carve-out below>
git commit                                          # the exclusion commit
# root pyproject.toml: [tool.uv.workspace] members = ["packages/*"]; ruff extend-exclude += packages/scat-tools
uv lock                                             # adds the member to the root uv.lock
```

`--preserve-commit-hashes` is used because by default filter-repo rewrites any abbreviated commit hash it finds inside a commit message to the new hash; a first run without it changed 23 messages (for example "tools 1dbfee6" became "tools a203306"), which would break "messages equal the source's". With the option every message, author, committer and date is equal to the source's, commit by commit (R-1 check). Commit hashes are rewritten regardless, because the tree path changed.

The commit map `work-packages/WP4-import-commit-map.txt` has 1533 lines, `<source hash> <imported hash>`, in the source's `rev-list` order. It is the filter-repo map (`.git/filter-repo/commit-map`) restricted to the commits reachable from the import tip (the raw map also lists 16 commits of other refs of the clone, which are not imported).

## Excluded paths (not in the tree; kept in history)

The filter step does not prune: every commit of the imported history holds SCAT's real tree of the time under `packages/scat-tools/`, so `git show e0b140c7:packages/scat-tools/work-packages/board.md` works. The paths are removed from the tree by the exclusion commit.

| Path | Reason | Carve-outs (kept, OD1 option a) |
|---|---|---|
| `work-packages/` | SCAT's own work-package records; the ACE's instruction is that records are not carried | `work-packages/check_metrics.py`, `work-packages/metrics.jsonl` |
| `decisions/` | SCAT's decision records | `decisions/log.md` |
| `acceptance/` | SCAT's acceptance records | `acceptance/release/evidence.md`, `acceptance/probes/plan.md`, `acceptance/walkthrough-chat.md`, `acceptance/residue-sweep.md` |
| `.github/` | four workflows that would be inert at a subpath; byoo's CI runs the suite | none |
| `.claude/` | SCAT's agent definitions; a nested instruction file would be read as instructions for byoo | none |
| `CLAUDE.md`, `ORG.md` | SCAT's own project instructions, same reason | none |
| `MISSION.md` | SCAT's project instructions, same reason | `MISSION.md` (read by a test, see below; carried, so it is an exception to the scope's "excluded only if no test reads them") |

A carved-out file is a file only: it is carried as is, not as a record of byoo's. The closure run (the member suite on the tree with all excluded paths removed, `--continue-on-collection-errors`, then once more on the two failing files after adding back) found exactly these readers; nothing else from the excluded paths is carried.

| Carved-out file | Test that reads it |
|---|---|
| `work-packages/check_metrics.py` | `tests/scripts/test_check_metrics.py` (loads it as a module) |
| `work-packages/metrics.jsonl` | `tests/scripts/test_check_metrics.py::test__u8__the_real_log_passes_the_check` (the script's default log) |
| `decisions/log.md` | `tests/test_wp37_names.py::test_the_history_paths_exist_and_keep_their_old_names` (needs a tracked file under `decisions/` that carries an old name; `log.md` is the only file under `decisions/`) |
| `acceptance/release/evidence.md` | `tests/docs/test_release_evidence.py` |
| `acceptance/probes/plan.md` | `tests/skills/test_wp31_probes.py` |
| `acceptance/walkthrough-chat.md` | `tests/docs/test_chat_guides.py` |
| `acceptance/residue-sweep.md` | `tests/docs/test_residue_patterns.py` |
| `MISSION.md` | `tests/docs/test_release_evidence.py` (`test_requirements_are_the_missions_words`) |

The first closure run (excluded paths removed, five carve-outs known from sizing plus `decisions/log.md`) gave 2 failed, 5739 passed, 26 skipped: `test_release_evidence.py::test_requirements_are_the_missions_words` (reads `MISSION.md`) and `test_check_metrics.py::test__u8__the_real_log_passes_the_check` (reads `work-packages/metrics.jsonl`). The two files were added back and both tests pass; the full run after that is the baseline (`baselines/scat-tools.md`: 5741 passed, 26 skipped; the extra two passed are those two).

The excluded `ORG.md` and `CLAUDE.md` are still named in text of carried files (for example SCAT's `docs/`); that is carried text, unchanged.

## Attribution scan (R-10)

`scripts/check.sh`'s attribution step is not edited and passes over the imported range (it scans `origin/main..HEAD`). Matches in the imported history and tree: `Co-Authored-By` trailers 0; "generated by/with" lines naming an assistant 0 (in commit messages) and 0 (in the tree under `packages/scat-tools`). Recomputed by `scripts/check-scat-import.sh`.

## Checking it again

`scripts/check-scat-import.sh [output-of-a-full-run]` (not part of `scripts/check.sh` or CI): R-1 (two-parent join, 1533 commits, map equals the source's and the lineage's commit sets, author/committer/date/message equal commit by commit through the map, `git log --follow` reaches pre-import commits), R-2 (the second parent's `packages/scat-tools` tree object is the source's tree object; `ls-tree -r` of the member at HEAD equals the source's minus exclusions with modes and blob ids; `diff -r` of the source archive against the member archive), R-3, R-4 (when given a run's output), R-6, R-7, R-8, R-10. A deliberate change of one imported file, committed, makes it fail at R-2.

## Layout note (D-6)

```
byoo/
  pyproject.toml            root project `byoo`; [tool.uv.workspace] members = ["packages/*"]; ruff excludes packages/scat-tools
  uv.lock                   the one lock that counts; includes scat-tools as a member
  src/byoo/                 the base (WP5 moves code here)
  tests/                    the base's tests (root testpaths = ["tests"])
  packages/scat-tools/      workspace member `scat-tools`: pyproject.toml (SCAT's, byte for byte), uv.lock (SCAT's own, carried for tree equality, not used), src/scat_tools/, tests/, ontology/, ...
  scripts/check.sh          fast tier (byoo only); --full adds the member's suite and lint
```

- The member's suite runs with `packages/scat-tools/` as the working directory (its tests find fixtures by `Path(__file__).parents[n]` and by repository-relative paths) as `uv run --frozen --package scat-tools pytest -q`. Its lint runs `ruff check .` and `ruff format --check .` there under the member's configuration (line length 100, excludes `research` and `*.md`). The root ruff does not look at the member (R-6).
- `scripts/check.sh --full` fails on any failure or error, if passed plus skipped differs from `Total:` in `baselines/scat-tools.md`, or if skipped is outside `Skipped:` to `Skipped:` plus `Environment-skips:` (7 tests skip off macOS; the passed count alone differs by platform).
- Rule for WP5: move a module by moving the file from `packages/scat-tools/src/scat_tools/` to `src/byoo/`, leaving an import shim (or editing the imports) in the member; delete from the member only; keep the member's `pyproject.toml` until its last module is gone. A move needs no change to the root `pyproject.toml`, `uv.lock` or `scripts/check.sh`, with this limit: the member declares no dependency on byoo (its `pyproject.toml` must stay SCAT's, byte for byte, R-7). A shim `from byoo.x import ...` therefore works only when byoo is in the environment. That holds in `scripts/check.sh --full` and in CI, because the root step runs first and installs byoo. A fresh `uv run --package scat-tools pytest` alone fails at collection. WP5 must keep that order or add the dependency to the member, which conflicts with R-7: flagged as a decision for WP5's scope. What is claimed for R-12 is no further than: root suite, tests/machine and tests/contracts green after such a move. If the moved module needs a dependency the root does not declare, adding it to the root `pyproject.toml` and the lock is also a WP5 decision.
- `packages/scat-tools/MISSION.md` is SCAT's, not byoo's mission; it is carried only because a test reads it.
- Reading history of a moved file: `git log --follow` follows renames across the move, and the imported commits stay under `packages/scat-tools/`.

## Verification tiers (ACE amendment of 20 Dec 2026, 08:15)

`scripts/check.sh` is the fast tier (about 2 s). `scripts/check.sh --full` adds SCAT's full suite (about 7.5 minutes here) and its lint, and is what CI (`.github/workflows/ci.yml`) and the PM's merge gate run. R-4, R-5 and R-11 read against `--full`. An unknown argument exits 2.
