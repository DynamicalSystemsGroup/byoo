# WP18 progress (PM10)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Sun 27 Dec 2026, 19:04: all units merged; dev green; the package is with the ACE for acceptance

- **U0 to U4 merged** as `77b5b364` (U3 and U4 as one gate, accepted by the ACE); **U5** merged as `cf4932e1` (review PASS, `ci/WP18-U5` green); **U6** merged as `0b65cec6` (commits A to E: A deletions, B pointers, C list rows, D the ACE's three calls on the physical trace pin, `gate.md` and the history set, E three defects the package review found: licence line, baseline paragraph, brief template). `dev`'s own run on `0b65cec6`: `tests` and `checks` green; `origin/dev..origin/main` is 0.
- **Package review** (fresh reviewer, whole package at D, plus my recount at E): R-1 to R-13 PASS; the list recounted from git (2,196 files and 385,040 lines deleted, 417 files and 71,295 lines of text kept, 1,899 collected ids in the kept battery, differences named); no kept file deleted; no dead markdown link; the attribution check bites (planted lines caught).
- **U6 findings fixed forward in E:** README licence line; the list's baseline paragraph (1,899 ids, D's added trace test named); the brief template's first-mission standing rules.
- Open for the ACE: `work-packages/board.md` and a few prose mentions in kept Mission 2 records name deleted paths (history, by the ACE's call on the history set); `.claude/agents/pm.md` was updated by the ACE.
- Blockers: none. Rework: U1 once (vacuous guard), U6 once (three defects). Deferrals: none.

## Sun 27 Dec 2026, 18:23: U3a merged; U3 reviewed PASS; U4 running; combined U0-U2 in CI

- **U3a merged** into `dev` (cf524d4a) after its `ci/` run passed all nine jobs; `tests/close/` is gone.
- **U0, U1, U2 (count script)**: merged into scratch branch `ci/WP18-U012` (one CI run for three disjoint units; the ACE accepted this). CI running; they merge to `dev` in order when it is green.
- **U3** (A 18030c7e deletions: 834 files, about 218,000 lines; B 2984bb66 knock-on; C bb526220 list rows): fresh review PASS (deletion set equals the scope's, nothing kept deleted, fresh-clone sync and 1,995 tests pass, `check.sh` passes, mutations caught). Known red: `check.sh --scat` and CI's `scat` job, because scat-tools imports the deleted engine. **Call (PM, accepted by the ACE):** U3 and U4 merge to `dev` as one gate; U4 is cut from U3's tip and running.
- Next: U4's review and a `ci/` run on the U3+U4 tip; then merge U0 to U2, then U3 and U4; then U5 and U6.
- Blockers: none. Rework: U1 once. Deferrals: none.

## Sun 27 Dec 2026, 17:38: U0, U1, U2 and U3a reviewed PASS; waiting on U3a's Linux CI

- **U3a** (delete `tests/close/`, c3e80250): fresh review PASS (one deleted file; collected tests 29,367 to 29,358, the 9 of the file; shards coverage and the checks tier pass). CI run on `ci/WP18-U3a` in progress; it merges on green, then `dev` must be green.
- **U1** (db8cf897): re-review PASS after the push-back (mutation now caught in whole-file and directory runs).
- **U0** (55fee8f3): review PASS (22 tests, checks bite on planted false rows, baseline ids equal a fresh collection at P, 1,879 ids).
- **U2** (0c6d407c count script, 906df5b5 vocabulary check): review PASS for both, with 12 mutations all caught. The vocabulary commit fails 6 tests in `tests/records` and `tests/surface/test_vocabulary.py` (groups U3 deletes), so it merges with U3.
- **Merge order after U3a is green:** U0, U1, U2's count-script commit, each from a scratch merge on a `ci/` branch; then U3 branched from the result, folding in 906df5b5, and restoring the count-script cross-check in the component-map test (ACE's call).
- Blockers: none. Rework: U1 once. Deferrals: none.

## Sun 27 Dec 2026, 17:32: U1 pushed back; U2 reported; merge order changed

- **ACE call:** `dev` is red on the three `tests/close` tests, so nothing merges until it is green. New unit **U3a** (delete `tests/close/`, ahead of U3) is running; then it gets a fresh review and a `ci/` run, merges, and then U0 to U2 merge each on green.
- **U1 pushed back** (first time): the fresh reviewer found the guard test passes vacuously in a normal run (cached helper already filled by earlier tests; mutation not caught). Builder asked for a new commit with `cache_clear()` and a mutation shown caught in a full-file run. Everything else in U1 passed.
- **U2 reported** (branch WP18-U2: 0c6d407c count script, 906df5b5 vocabulary check). 110 tests pass in `tests/scripts` and `tests/test_check_vocabulary.py`; red and green runs pasted; both scripts run on a bare tree. A fresh reviewer is running now. **Problem found by the builder:** the vocabulary commit makes six tests fail in `tests/records` and `tests/surface/test_vocabulary.py`, which expect the old SCAT/ANT/agentic word lists. Those groups are deleted by U3. **Call (PM):** the count-script commit (0c6d407c) merges alone; the vocabulary commit (906df5b5) merges together with U3, whose branch will include it, so no merge to `dev` goes red. Recorded here for the ACE; no scope change.
- U0 still running. Blockers: none. Rework: U1 once. Deferrals: none.

## Sun 27 Dec 2026, 17:29: U1 built, in fresh review; dev's tests/close red until U3

- **U1** (R-6) reported at 269bb52d (branch only). Finding: the generator already read no engine path from disk; the whole dependence was in `tests/physical/test_physical_component_map.py`, now reading the engine at `b19acf7a` from git, with two new tests. Red and green runs pasted; 329 passed, 6 xfailed in `tests/physical`; the map regenerates byte-equal with `src/` and `packages/` removed in a clone. A fresh reviewer is running the checks now.
- **Flag, defect on `dev` found by U1:** `tests/close/test_d8_close_lists.py` has 3 failing tests at the head of `dev`, because `WP18-decisions.md`, `MISSION-3-decisions.md` and my WP18 board rows are not in the first mission's close records those tests read. The tests belong to the first mission's close, which U3 deletes: U3 fixes it forward by deletion. Until U3 merges, `dev`'s CI is red on those three tests only; U0 to U2 merge on their targeted gates plus `scripts/check.sh --checks`, and I say so in each gate result.
- **Process note:** the full suite is about 29,000 tests and took 49 minutes when three agents ran it together; units run their targeted tests and the checks tier, and the Linux CI run on a `ci/` branch is the full gate.
- U0 and U2 still running. Blockers: none. Rework: none. Deferrals: none.

## Sun 27 Dec 2026, 16:53: running

Scope approved by the ACE (16:35) with two edits, applied (1b2900bb). U0 (baseline and list skeleton), U1 (component map from git) and U2 (count script, vocabulary check) are running in worktrees; U3 to U6 are briefed and wait on them. Nothing is merged yet. Critical path: U0 to U2, then U3 (the engine), then U4 and U5, then U6. Blockers: none. Rework: none. Deferrals: none.
