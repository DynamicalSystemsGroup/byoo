# WP18 progress (PM10)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Sun 27 Dec 2026, 17:29: U1 built, in fresh review; dev's tests/close red until U3

- **U1** (R-6) reported at 269bb52d (branch only). Finding: the generator already read no engine path from disk; the whole dependence was in `tests/physical/test_physical_component_map.py`, now reading the engine at `b19acf7a` from git, with two new tests. Red and green runs pasted; 329 passed, 6 xfailed in `tests/physical`; the map regenerates byte-equal with `src/` and `packages/` removed in a clone. A fresh reviewer is running the checks now.
- **Flag, defect on `dev` found by U1:** `tests/close/test_d8_close_lists.py` has 3 failing tests at the head of `dev`, because `WP18-decisions.md`, `MISSION-3-decisions.md` and my WP18 board rows are not in the first mission's close records those tests read. The tests belong to the first mission's close, which U3 deletes: U3 fixes it forward by deletion. Until U3 merges, `dev`'s CI is red on those three tests only; U0 to U2 merge on their targeted gates plus `scripts/check.sh --checks`, and I say so in each gate result.
- **Process note:** the full suite is about 29,000 tests and took 49 minutes when three agents ran it together; units run their targeted tests and the checks tier, and the Linux CI run on a `ci/` branch is the full gate.
- U0 and U2 still running. Blockers: none. Rework: none. Deferrals: none.

## Sun 27 Dec 2026, 16:53: running

Scope approved by the ACE (16:35) with two edits, applied (1b2900bb). U0 (baseline and list skeleton), U1 (component map from git) and U2 (count script, vocabulary check) are running in worktrees; U3 to U6 are briefed and wait on them. Nothing is merged yet. Critical path: U0 to U2, then U3 (the engine), then U4 and U5, then U6. Blockers: none. Rework: none. Deferrals: none.
