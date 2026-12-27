# WP18: the pruning list

What WP18 deletes from the tree, where each part can be read, and what stays. Scope: `WP18-scope-of-work.md` (D-2). Skeleton written by unit U0 on Sun 27 Dec 2026, 16:41 (New York); later units add rows.

PRUNING IN PROGRESS

The line above is the marker. While it stands, the list may be missing rows, and the check that every file deleted since P falls under a row (`tests/scripts/test_pruning_list.py`) is skipped. The last unit (U4) removes the marker once the rows are complete.

**How to read a deleted file.** Every deleted file is at P: `git show <P>:<path>` prints it, and `git ls-tree -r --name-only <P> -- <folder>` lists a deleted folder (`<P>` is the full hash below). To read the engine as the first mission accepted it, use the same commands at `b19acf7a`.

**How a row is written.** One row per deleted group, in the table under Deleted groups.

- Paths: each in backticks, separated by `;`; a folder ends in a slash. The first path is the one the row's checks read.
- Removing commit: one commit in backticks, on `dev`, a descendant of P, whose diff against its first parent deletes the first path.
- Files and lines: the count of files under the paths at P, and the newline count of their text files (`git grep -I -c ''` at P, summed).
- Disposition: the inventory's word (`notes/mission-3/code-inventory.md`: reuse, learn from, move, delete), then the reason.
- Read at P: the command that prints the first path at P.

## Reference commits

| Name | Commit | What it is |
|---|---|---|
| The M5 merge | `b19acf7acd0160bd306f2b196932e102cd6e3462` | The last state of the engine as Mission 2 accepted it, on `main` |
| The pre-pruning commit (P) | `f2d8fcec7685da32d13b4e9c71a55967916e4546` | The `dev` head before the first pruning commit: the last state of everything deleted and of the pages edited. Its code paths equal those at the M5 merge |

## Code paths at P against the M5 merge

The code paths are `src packages spec tests scripts deploy docs spikes baselines pyproject.toml uv.lock .github`. At P, `git diff --stat b19acf7a f2d8fcec -- <code paths>` is empty (WP18 R-1; the whole-tree difference is documents only, 36 files). A difference would be listed here with its reason, and none is.

| Path | Reason |
|---|---|

## Deleted groups

No row yet: no deletion has happened. Rows are added by the unit that deletes the group.

| Group | Paths | Files | Lines | Removing commit | Disposition and reason | Read at P |
|---|---|---|---|---|---|---|

## Kept because a kept file reads it

Paths that would be deleted by the scope's table but stay because a kept file reads them. Each row names the reader. None yet.

| Group | Kept path | Reader | Reason |
|---|---|---|---|

## The kept set

Copied from the scope's table (What is deleted, what is kept); anything else is deleted. Each path below must exist at the head of dev; a pattern must match at least one path.

| Group | Kept |
|---|---|
| The engine and what ships with it | none |
| Their tests: the specification's | `tests/functional/`; `tests/logical/`; `tests/physical/`; `tests/scripts/`; `tests/conftest.py` |
| Their tests: of what stays | `tests/test_check_refs_sh.py`; `tests/test_check_sh_full_env.py`; `tests/test_unique_test_basenames.py`; `tests/test_no_state_at_import.py`; `tests/test_module_state_given_back.py`; `tests/test_check_vocabulary.py`; `tests/test_check_sh.py` |
| Scripts | `scripts/check.sh`; `scripts/check-refs.sh`; `scripts/count_core.py`; `scripts/check_vocabulary.py` |
| Documents | `docs/images/`; `MISSION-2*.md`; `MISSION-3.md`; `work-packages/MISSION-decisions.md` |
| The first mission's records: indexes and logs | `work-packages/INDEX.md`; `work-packages/README.md`; `work-packages/board.md`; `work-packages/driver-log.md` |
| The first mission's records: the missions' decisions | `work-packages/MISSION-decisions.md`; `work-packages/MISSION-2-*`; `work-packages/MISSION-3-decisions.md` |
| Mission 2's packages (WP10 to WP15) | `work-packages/WP1[0-5]*` |
| Briefs that stay | `work-packages/briefs/BRIEF-TEMPLATE.txt`; `work-packages/briefs/gate.md`; `work-packages/briefs/ace-orders.md`; `work-packages/briefs/morning-2026-12-27.md`; `work-packages/briefs/pm-handover.md`; `work-packages/briefs/pm-mission-3.md`; `work-packages/briefs/WP14d-common.md`; `work-packages/briefs/WP15-common.md`; `work-packages/briefs/WP15-rulings.md`; `work-packages/briefs/scope-agent-m2-brief.txt`; `work-packages/briefs/wp10-*`; `work-packages/briefs/wp12-*`; `work-packages/briefs/wp13/`; `work-packages/briefs/wp14/` |
| Kept whole | `spec/`; `notes/mission-2/`; `notes/inputs/`; `notes/directions/`; `notes/mission-3/`; `notes/architecture-practice.md`; `MISSION-2-primer.md`; `MISSION-2-prior-art.md`; `ORG.md`; `AGENTS.md`; `README.md`; `LICENSE`; `NOTICE`; `.claude/`; `.github/` |
| Also kept, not named in the scope's table (U0's addition, flagged to the PM) | `CLAUDE.md`; `pyproject.toml`; `uv.lock`; `.gitignore`; `.python-version`; `work-packages/WP18-*`; `work-packages/briefs/wp18-*` |

## Totals

Counted at P with the commands below. The after column is filled by U4 from the head of `dev`, and the deleted-set line from `git diff --shortstat P HEAD` for the deleted set.

- Files: `git ls-tree -r --name-only <P> | wc -l`.
- Lines: `git grep -I -c '' <P> | awk -F: '{s+=$NF} END{print s}'` (the newline count of every text file).

| Measure | At P | After the pruning |
|---|---:|---|
| Tracked files | 2,603 | to be filled by U4 |
| Lines in text files | 456,604 | to be filled by U4 |
| Lines of `src/byoo` (inventory: 15,029) | 15,029 | none |
| Files and lines of the deleted set | not applicable | to be filled by U4 |

## Baseline at P

The kept battery (`tests/functional`, `tests/logical`, `tests/physical`, `tests/scripts`) at P: 1,879 collected ids, saved in `work-packages/WP18-kept-battery-ids.txt` (365, 1,122, 333 and 59 in the four folders). `uv run --frozen pytest -q` on the four folders at P: 1,873 passed, 6 xfailed, in 30.6 s. `scripts/check.sh --checks` at P: 11.6 s. After the pruning the same four folders collect the same ids, except those this list names as edited and the ids of the new `tests/scripts/test_pruning_list.py` (R-5).
