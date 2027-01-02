# WP41-F3: trace

N6 taken in (R-9) and default 4's sentence of D-7 (`work-packages/briefs/wp41-f3-brief.txt`). Worktree `../byoo-wt/WP41-F3`, branch `WP41-F3`, cut from `dev` at `e14f78476`, after gate pm15-46. Written Sat 02 Jan 2027, 10:48 (`TZ=America/New_York date`). With the inputs table the unit came to 762 lines, so PM15 split it (option (c)): the inputs table and its check (D-6, R-10) are WP41-F3b's, with their own trace.

## Read

The brief; `AGENTS.md`; `WP41-scope-of-work.md` (G4, D-7, R-9, defaults 4 and 11, the blast radius); `WP41-decisions.md` to 10:38; `WP41-F2-trace.md`; the closure table's nineteen *Not run* cells; C-K1.6's row.

## Changes

- `tests/conformance/test_conformance_n6.py`, R-9's frame: `not_run` reads each *Not run* cell of the closure table from the words "Not run" on, its ids by `expand` (so C-K2.6 to C-K2.10 is five), less C-K4.3 and C-B5.29, which the cells cite as run or as context. Shares that name no id are entered by hand, as data: S9's store behind `HeldState` against C-B5.16 (how a case's position is held and established after a restart), and the C-K1 row's "its confirm steps' grants" against C-K1.6 (every confirm step of an AICC loop has a role granted; the cell cites its deviation places as run). S5's pointer takes the C-B3 and C-P4 rows' ids. `n6_problems` compares each entry's N6 rows with the rows that name it.
- `tests/conformance/registry.yaml`: 72 entries gain their N6 rows, each with its share (`all` for the whole, default 11); the two C-B1 entries carry `n1` for what needs a live platform; a comment beside C-K1.6 quotes the cell for the review. The header's line on `n6` says the form.
- **C-B3.16 re-pointed from WP43 to WP45** (PM15's call on this unit's report): its test form runs a refused and an admitted call of each of the five operations, and the listing is WP45's, so by the rule the ACE approved for F2's re-points the later package closes it. No other status or closing package changed.
- `notes/mission-3/design/trade-studies/mcp-cli-adapter.md`, S12's Place sentence: "The adapter package, outside the core." The retired name is gone and the place is unchanged (default 4). PM15 writes the row in `WP41-decisions.md`.

## Runs

| Time | Run | Result |
|---|---|---|
| 10:45:10 | `test_conformance_n6.py`, the registry's `n6` all null | red: the real registry, 77 rows missing (74 cell citations, S9's one and S5's two), and one planted expectation corrected (S5 points at the emptied C-P4 cell, so both name no clause) |
| 10:45:16 | the same | red on the real registry only; the planted cases pass |
| 10:45:35 | `pytest -q tests/conformance` after the N6 rows | green |
| 10:46:55 | `tests/scripts/test_trade_studies.py` after S12's sentence | green: 61 passed |
| 10:50:03 | `test_conformance_n6.py` after C-K1.6's hand entry | red: the sample table had no C-K1 row, so the hand entry read as one with no *Not run* cell |
| 10:50:16 | the same, a C-K1 row in the sample | green: 8 passed |
| 10:50:24 | the suite command, the inputs files set aside; `test_vocabulary_renames.py` and `test_module_state_given_back.py`; ruff; the vocabulary steps | green, no XPASS; 34 passed; clean |

## N6

70 clause ids from 17 of the 19 *Not run* cells, C-B5.16 for S9's store and C-K1.6 for C-K1's confirm steps: 72 entries with N6 rows, 78 rows in all. A clause named by more than one row carries each: C-P1.9 (S1, S8), C-P5.5 and C-P5.6 (S4, C-P5), C-B3.16 (S11, C-B3, S5) and C-P4.10 (C-P4, S5). By closing package: WP42 28, WP44 7, WP45 23, WP46 8, WP47 2; and C-K7.2, C-K7.3, C-K7.5 and C-K7.8 are passing already, on F2's tests against `spec/`, which run the share the closure left unrun through the node.

**Finding:** the C-K1 row's "its confirm steps' grants" names no clause id, so no reading of the cell finds it. The ACE ruled it entered by hand against the clause its text names, C-K1.6, with the cell quoted beside it.

## The suite

`uv run --frozen pytest -q -rxs -m conformance tests` at 10:50 (summary lines):

```
================================= conformance ==================================
208 clauses
by status: failing 190, not runnable 7, passing 11
by closing package or phase: WP42 41, WP43 30, WP44 34, WP45 51, WP46 29, WP47 4, WP48 1, custodian 7
by subject: spec 208
72 passed, 7 skipped, 4317 deselected, 207 xfailed
```

No failure and no XPASS. 72 passed: F2's 64 and this unit's 8.

## The count

`uv run --frozen python scripts/count_core.py` on the working tree: `core_lines 19`, `thin_core_lines 18 of 14998`, outside the core `adapters 0`, `stores 1`, `engines 0`, `limit_lines 14998`, no dependencies.

## Reused (R-16)

`trade_study_checks`' `block`, `tables` and `expand` (the closure table's cells, runs of ids), loaded as F2's frame loads it; F2's registry. The first mission's engine: nothing fits, since it predates the contracts and the closure.
