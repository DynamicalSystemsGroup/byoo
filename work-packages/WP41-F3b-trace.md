# WP41-F3b: trace

The inputs table and its check (D-6, R-10; defaults 14 and 19), split from F3 by PM15 (option (c)) when F3 reached 762 lines. Worktree `../byoo-wt/WP41-F3`, branch `WP41-F3b`, cut from F3's commit `9da7521e6`. Written Sat 02 Jan 2027, 10:54 (`TZ=America/New_York date`).

## Changes

- `tests/conformance/inputs.yaml`: 67 rows, one per entry of the breakdown's table "Where each phase 4 input goes", every item of `candidate.md` section 4 among them. The rows are base defects 1 to 37, with 23 twice (WP44, and WP46 for its replay half); N1 to N6; the engine inputs (O-4, O-5, O-8, O-10, O-11, O-13, the clock item); the other inputs (G-N2, C-K4.3, M7d, F-4, O-21, C-B5.38 for the step bound's meter, C8h, the stuck oracle call's cap); and the table's own entries S1 F2, S2 F2, S3, S4, S9 F3, S6 F2, O-3 and O-15. Each row has its package, `open` or `closed` with its commit, and its line in section 4 (null for S9 F3 and S6 F2, which section 4 does not name).
- `tests/conformance/test_conformance_inputs.py`: the check reads section 4's numbering and its two paragraphs of inputs, and the breakdown's table and packages table. It fails on an item of section 4 with no row, an entry of the table with no row under its package, an item entered twice in a package, a row under a package the table does not give it, a row neither names, and a malformed row, each shown on the sample first. It reuses `trade_study_checks`' `table_in` and `plain` through F2's frame's loader (R-16); the first mission's engine has nothing that fits.

## Calls, as PM15 and the ACE settled them

1. **O-3 and O-15** each have a row *out of phase 4*, with the breakdown's reason ("accepted observations, not design gaps"), closed at this unit's commit (the ACE). The check reads an entry in a sentence of the table that says "not design gaps" as out of phase 4, so it keeps no exception list.
2. **C8h and C-B5.38**, which no cell of the table names, sit under WP46 and WP45, whose goals name them; the check requires the goal to name each.
3. **N6's row** cites F3's commit, `9da7521e6` (default 19). O-3's and O-15's rows cite this unit's commit, `eccfb43f2`, filled in by round A's follow-up, since a commit cannot hold its own hash.

## Runs

| Time | Run | Result |
|---|---|---|
| 10:43:43, 10:44:16 | the check before `inputs.yaml`, then with it (in F3, before the split) | red on the real files, the samples passing; then green |
| 10:53:20 | the trimmed check, one sample case per failure | red: a helper's argument clashed with a keyword it passes |
| 10:53:35 | the same | green: 3 passed; `inputs: 62 open in phase 4` |
| 10:53:42 | O-3's and O-15's rows removed | red: "O-15: in out of phase 4's row of the breakdown's table, with no row there", and O-3's; restored byte for byte |
| 10:53:48, 10:56:29 (after the trim) | the suite command; `test_vocabulary_renames.py` and `test_module_state_given_back.py`; ruff; the vocabulary steps | green, no XPASS; 34 passed; clean |

## Round A (the fresh review's fixes)

`test_conformance_n6.py` imports F2's `CHECKS` and `entries`, no copy. C-K4.3 and C-B5.29 are left out only in the C-K4 and C-B5 cells that cite them as run or as context (red at 11:08:25 under the old global exclusion, on a sample citing C-K4.3 in another cell). C-B1.1 and C-B1.15 are entered by hand for C-B1's cell, under the ACE's 10:49 ruling, each with a comment quoting the hookup rows (WP44 and WP46, unchanged). Slack's resend search names no clause and is not entered. O-3's and O-15's hash filled in. The conformance summary prints the open inputs by package. 11:08:32: tests/conformance 36 passed; the suite below; the renames and module-state tests 34 passed; ruff and the vocabulary steps clean.

67 rows: 62 open in phase 4 (WP42 10, WP43 5, WP44 11, WP45 24, WP46 11, WP48 1); N3, N4, O-3 and O-15 out of phase 4; N6 closed at `9da7521e6`. WP49 brings the 62 to zero.

## The suite and the count

`uv run --frozen pytest -q -rxs -m conformance tests` at 11:08, after round A, WP41's last summary (R-11):

```
================================= conformance ==================================
208 clauses
by status: failing 190, not runnable 7, passing 11
by closing package or phase: WP42 41, WP43 30, WP44 34, WP45 51, WP46 29, WP47 4, WP48 1, custodian 7
by subject: spec 208
by package, of the inputs open in phase 4 (R-10): WP42 10, WP43 5, WP44 11, WP45 24, WP46 11, WP48 1
75 passed, 7 skipped, 4317 deselected, 207 xfailed
```

No failure and no XPASS: F2's 64, F3's 8 and this unit's 3. `scripts/count_core.py`: `thin_core_lines 18 of 14998`, outside the core `stores 1`, no dependencies.
