# WP5c: review package

| | |
|---|---|
| **Scope of work** | `work-packages/WP5c-scope-of-work.md` (R-1 to R-30, G1 to G9, D-1 to D-9) |
| **Scope approval** | Recorded in `work-packages/WP5c-decisions.md`: "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 16:15, with OD1 to OD5 decided as recommended. |
| **Work reviewed** | `dev` at `f79a7812` (after WP5c-U14 `15490688`, WP5c-F4 `7f5434fb`, WP5c-U15 `1b93cb14`, WP5e-F1 `709f51db`, WP5c-F5 `0fe5f361`, WP5c-U16 `c36b10b8` and WP5d-U10 `b9570728`), against the pre-package commit `770df442` (the commit the build map and the golden captures were taken at). This branch (`WP5c-U11`) is `dev` at `f79a7812` merged in (the latest merge commit, `git log --merges -1`) plus this file and one appended block in `glossary.yaml`. An earlier version of this file was written at `fe6e4d11`; every row below that changed since was rerun on the merged tree. |
| **Written by** | The technical writer of unit WP5c-U11. Every command below was run by the writer in the worktree `byoo-wt/WP5c-U11` on Mon 21 Dec 2026, from about 01:18 New York (the machine clock) until the last commit of this branch (see `git log`); this update from about 03:50 until its final commit, with `BYOO_FULL` unset except where a line says otherwise. Dot-progress rows of pytest are omitted; everything else is as printed. Nothing was repaired while writing. |
| **Not done by the writer** | `scripts/check.sh --full` (the PM's merge gate runs it; the PM's final run on the `dev` tip `9508d764` is pasted at R-23). The fresh reviewer of U11 and the ACE's independent verification come after this file. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5c-decisions.md`. This file does not accept the work. |
| **Placeholders for the PM** | None left. The one there was, marked `<!-- PM: paste final --full result -->` (R-23), is filled by the PM's paste of the final `--full` on the `dev` tip `9508d764` (R-23). (The WP5e-F1 result is filled below from the merge `709f51db` and the decisions row.) |

## Summary

30 requirements: **22 met, 8 met with a note, 0 not met.** In the first version of this file R-25 was not met (the test it names did not exist); WP5c-U14 wrote it and it is re-judged below as met with a note. The eight with a note are R-9, R-10, R-23, R-25, R-27, R-28, R-29 and R-30; each note says what it is. R-23's `--full` half, pending in the first version of this file, is closed by the PM's final `--full` on the `dev` tip `9508d764`, pasted at R-23 (root tests 1963 passed; SCAT 5757 passed, 26 skipped, total 5783 equal to the baseline; rc 0); R-23 stays met with a note, whose remaining part is that the unit-level gate results are cited from the board and the decisions, not rerun by the writer. Nothing in this table was softened to read better: where a command's own wording differs from what exists (R-1, R-14), the difference is stated at the row.

## Verdict table

| Item | Verdict | One line |
|---|---|---|
| R-1 | met | `scripts/check_vocabulary.py` clean on `src/byoo`; a SCAT term seeded in each new area is caught (the named test file was replaced by the script, as the row allows) |
| R-2 | met | `test_default.py` 7 passed |
| R-3 | met | `test_threshold.py -k "middle or degenerate or by_order"` 3 passed |
| R-4 | met | `test_compose.py` 10 passed |
| R-5 | met | `test_validate.py` 19 passed |
| R-6 | met | `test_hypothetical.py` 4 passed |
| R-7 | met | `test_scat_oracle.py` 65 passed against the goldens of U0; SCAT `tests/checks`, tbox tests 575 passed; one SCAT test changed (listed) |
| R-8 | met | `-k as_done` 1 passed; SCAT done tests 26 passed unchanged |
| R-9 | met with note | `coupling-build.py --final` rc 0; no status literal compared anywhere in `scat_tools/**/*.py` (WP5c-F4 moved the last ones); status names in SCAT's own help and gloss text are left, listed (R-26) |
| R-10 | met with note | nine places moved, 31 fix-text tests passed; O-26 and O-31 stay with reasons the U6 reviewer judged weaker than the row's wording: for the ACE |
| R-11 | met | `test_aggregate.py` 8 passed; SCAT `test_graph.py` 134 passed |
| R-12 | met | `test_tierset.py` 10 passed |
| R-13 | met | `test_waiver.py` 24 passed |
| R-14 | met | in-memory ledger and no-storage tests 37 passed; WP5d's store runs the contract suite (37 passed) |
| R-15 | met | `-k no_waiver` 4 passed; SCAT schema and golden tests 77 passed unchanged |
| R-16 | met | `test_completeness*.py` 25 passed |
| R-17 | met | `test_check2.py` 27 passed |
| R-18 | met | `test_check3.py`, `test_tiers_half.py` 58 passed; RR-23 not raised |
| R-19 | met | `test_compose.py` 21 passed; `docs/contracts/check.py` rc 0 |
| R-20 | met | `test_scat_pairing.py`, `test_worked_examples.py` 84 passed |
| R-21 | met | `tests/pairings -k test_pairing` 12 passed |
| R-22 | met | `test_independence.py` 4 passed; `tests/process -k independence` 2 passed |
| R-23 | met with note | `check.sh` (fast) rc 0 pasted; the final `--full` on the `dev` tip `9508d764` is pasted (PM's run: rc 0, root 1963 passed, SCAT 5757/26/5783 = baseline); the note is that the unit-level gates are cited from the board, not rerun; baseline count verified by collection (5775) |
| R-24 | met | status-reader table tests 29 passed; `docs/domain-rules.py` and `coupling-build.py` rc 0; token hits 206 to 113, moved 93 |
| R-25 | met with note | `tests/coupling/test_trace.py` now exists (WP5c-U14, `15490688`): 7 passed; the 23 ids that were unnamed each have a naming test, and 11 mutants of the base that I ran each turn a named test red; the module check is "at least one id" per module; CC-7(c) is WP5f's; the CC-5/PC-19 guards at `_admit` and `_grade` are each pinned by a test since WP5c-U16 (mutants re-run); glossary block appended (this unit) |
| R-26 | met | the list is in "R-26" below; none built silently; judgements left to the ACE |
| R-27 | met with note | every file read against the tables; the out-of-table edits are listed in three tables (nine rows, 14 paths; five rows, 9 paths or hunks; five rows for U14, F4, U15, F5 and U16, with WP5d-U10 noted) with their authority or the lack of one |
| R-28 | met with note | no-coupling checks 12 passed, seeded cross reads 32 passed; the probe plants reads in eight places on both pairs (WP5c-U15); the note is what a probe cannot see |
| R-29 | met with note | static checks 123 passed; the scan now reads attribute chains, star imports and non-constant imports; its Known limits are listed (WP5c-U15) |
| R-30 | met with note | 23 passed and 3 skipped in the fast tier; with `BYOO_FULL=1` 26 passed (the SCAT clause runs) |

| Goal | Verdict | Rests on |
|---|---|---|
| G1 coupling mechanism | met | R-2 to R-6, R-22 |
| G2 hypothetical status | met | R-6, R-8 |
| G3 SCAT's couplings run on it | met with note | R-7 to R-11; the remainder in R-26 is the note |
| G4 tiers and waivers | met | R-12 to R-15 |
| G5 completeness as data | met | R-16 |
| G6 the rest of assembly | met | R-17 to R-19 |
| G7 the test pairings | met | R-20, R-21 |
| G8 behaviour preserved, boundary held | met with note | R-23 (final `--full` pasted; the note is the unit-level gates cited, not rerun) and R-27 notes |
| G9 mission R-11 checked on the pair | met with note | R-28 to R-30 notes |

## Units, merges and the verdicts the record holds

Merge commits are those of `git log --merges --grep=WP5c` and, for units merged as a single named commit, the commit named below (`git log --first-parent`). The repository records a unit's review verdict only in `WP5c-decisions.md`, in `board.md` and in the PM's notes (`pm4-contract-notes.md`); the reviewers' own reports are not in the repository. The column says what those records say and nothing more.

| Unit | Role | Merge or commit | What the record says |
|---|---|---|---|
| U0 | systems analyst, test engineer | `5c71fc56` (Sun 20 Dec 16:55) | merged after fresh review; handover review row, 17:09 (R-9 judged on declarations; `scat.ttl:302` to be rewritten by U4) |
| U1 | Python developer | `92f99d92` (17:09) | merged after fresh review; handover review row: record-id rule asserted by the ledger contract suite (a mutation dropping `at` fails 4 tests) |
| U8 | Python developer | `6c261c1a` (17:09) | merged after fresh review; one reason type to be settled at U10 |
| U2 | Python developer | `fca26848` (17:10) | merged after fresh review; two review items decided by the ACE at 17:12 (second law of one kind; `HypotheticalRefused` code) |
| U7 | Python developer | `7db48d5d` (17:13) | merged after fresh review; five completeness-only hunks in `registry.py` read as in scope (17:13 row) |
| F1 | Python developer | `4404c0ac` (17:27) | merged without a fresh review, ACE accepted once (18:05 row) |
| U12 | test engineer | `926e781c` (17:41) | reviewed; follow-ups F1 to F5 in the PM's notes; no verdict word in the repository |
| F2 | release engineer | `431fe109` (18:19) | merged; `check.sh --full` exports `BYOO_FULL=1` (18:35 row) |
| U13 | test engineer | `5b0e178d` (18:33) | merged; the SCAT clause runs under `--full` after U4 (board row) |
| U9 | Python developer | `0af236c6` (18:37) | merged; no verdict in the repository beyond the board row; RR-67 and the aggregation half of RR-60 went to U9b |
| U3 | Python developer | `6b643f76` (18:57) | board: merged-tree `--full` green, SCAT equals baseline |
| F3 | Python test engineer | `ae26a6bb` (19:17) | board: fresh review PASS, `--full` green; ledger order is `(at, id)` (19:05 row) |
| U9b | Python developer | `290ded32` (19:20) | board: second commit checked by the PM (reviewer saw the content), ACE OK |
| U4 | Python developer | `f9333f99` (20:05) | board: review PASS, narrow re-review PASS, `--full` green (5747/26/5773); ACE review calls 19:25 and 19:55 |
| U5 | Python developer | `f6ec253c` (21:13) | board: review PASS, `--full` green; SR-23 moved here (process notes, c) |
| U6 | Python developer | `8958f406` (23:20) | board: review PASS (the board row still reads "active, rebasing"; the merge is on `dev`); follow-ups m1 to m4 (process notes, d) |
| U10 | Python developer, test engineer | `fe6e4d11` (Mon 21 Dec 01:13) | fresh review found the filter-and-relax defect; ACE call option A; reconciled 20 + 11; a merged-tree gate failure on the residue scan, fixed (process notes, a and b) |
| U14 | test engineer | `15490688` (Mon 21 Dec 03:15, committer clock) | the R-25 trace test and element names; ACE re-judges R-25 after it merges (01:43 row); re-judged here: met with a note (R-25). The review verdict is not in the repository (the board row, stale, says "review PASS with fixes, narrow check running") |
| F4 | Python developer | `7f5434fb` (03:43) | the remaining literal status reads in SCAT follow the process instance; widened by the ACE at 02:16 and 02:32; output byte-identical per the merge message (R-9) |
| U15 | test engineer | `1b93cb14` (03:46) | the stronger no-coupling probe and static scan (U12 F1, F2, F5; 01:44 row); R-28, R-29 |
| WP5e-F1 | (WP5e) | `709f51db` (02:17) | the 11 bridged rules judged against DC-10 (0 map); declared exceptions stand (R-26) |
| F5 | Python developer | `0fe5f361` (05:36, committer clock) | each declared exception shows its own reason per rule in the assembly outcome; a rule of an exception kind with no reason of its own is refused (RR-41). Asked by the ACE at the 03:51 row (a) of `WP5d-decisions.md`; the 04:06 row of `WP5c-decisions.md` accepts its fixture change; `tests/assembly/test_exception_reasons.py` and `test_scat_pairing.py`, `test_bridge_mapping.py` (now `test_declared_exceptions_mapping.py`): 115 passed (run now) |
| U16 | test engineer | `c36b10b8` (05:39) | tests only: the two-status-type fixture and the tests that the guard on a status of another type refuses (CC-5, PC-19); ACE 04:33 row; R-25 |
| WP5d-U10 | (WP5d) | `b9570728` (05:43) | tests only: R-11 on SCAT's real vaults and two real-vault clones adopting; listed because it is on `dev`, not WP5c's |
| U11 | technical writer | this file | pending the fresh reviewer |

Units merged by WP5c on `dev`: U0 to U10, U12 to U16, F1 to F5, U9b. WP5e-F1 is WP5e's and is listed because the bridge result in R-26 comes from it. The decisions file has the PM's and the ACE's calls by time; this file quotes none of them beyond what a row needs.

## Requirements

### R-1: no vocabulary of a pairing in the new base modules

The named test (`tests/coupling/test_no_vocabulary.py`) was never written: the row says it is replaced by WP5a's `scripts/check_vocabulary.py` when that lands, and it has landed (`check.sh` runs it).

```
$ uv run --frozen --all-packages python scripts/check_vocabulary.py
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
rc=0
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/test_check_vocabulary.py
22 passed in 48.14s
```

The script scans all of `src/byoo`, so it covers `coupling/`, `tiers/`, `assembly/` and `domain/completeness.py`. A scratch copy of `src/byoo` with one SCAT term appended in each of those areas:

```
$ uv run --frozen --all-packages python scripts/check_vocabulary.py --words --base <scratch copy>
vocabulary: 4 hit(s) of SCAT or ANT words in byoo
byoo/assembly/pair.py:301: 'coder' (SCAT role) in text: def coder_role():
byoo/coupling/evaluate.py:126: 'narrative' (SCAT record type) in string value: SEEDED = "narrative"
byoo/domain/completeness.py:168: 'done' (SCAT status) in string value: STATUS_NAME = "done"
byoo/tiers/waiver.py:147: 'stub' (SCAT status) in string value: X = "stub"
rc=1
```

Observation: the word list is read from SCAT's process instance. In an earlier trial of the same copy, `"claim"` and `# the codebook` and `"vault"` were not hit: they are not names in that instance (for example `claim_type` is a field key, not a record type). The script is as strong as the instance data, which is what the scope's "WP5b word-list pattern" is. MET.

### R-2: no coupling means two independent factors

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_default.py
7 passed in 0.02s
```

MET.

### R-3: a threshold is a position in the order

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_threshold.py -k "middle or degenerate or by_order"
3 passed, 1 deselected in 0.02s
```

MET.

### R-4: ladder and composition

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_compose.py
10 passed in 0.02s
```

MET.

### R-5: a declaration is validated

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_validate.py
19 passed in 0.03s
```

MET.

### R-6: evaluation under a hypothetical status

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_hypothetical.py
4 passed in 0.03s
```

MET.

### R-7: SCAT's thresholds and ladders are declarations; findings unchanged

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_scat_oracle.py
65 passed in 33.79s
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/checks tests/test_tbox.py tests/test_r7_tbox_equality.py
575 passed in 7.50s
```

The goldens are those of U0, taken at `770df442` with SCAT's check code unchanged (`tests/coupling/golden/manifest.json` holds their hashes). One SCAT test changed, `test_r7_tbox_equality.py`; it is listed under R-23 with its reason. MET.

### R-8: the as-done judgement is the base's evaluation

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_scat_oracle.py -k as_done
1 passed, 64 deselected in 31.86s
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/checks/test_done_check.py tests/ops/test_ops_done.py tests/ops/test_wp8_u1_set_status_check.py
26 passed in 0.36s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/coupling/test_scat_as_done.py
8 passed in 0.24s
```

The three SCAT test files are unchanged since `770df442` (`git diff --stat 770df442 HEAD -- packages/scat-tools/tests` shows one file, `test_r7_tbox_equality.py`). MET.

### R-9: SCAT's domain files carry no process state

```
$ uv run --frozen --all-packages python docs/coupling-build.py
readers in the map: 74 (move 0, moved 37, keep 29, left 0, process 8)
other-hit rows: 39 (move 0, moved 15, keep 19, left 2, process 3)
F10 places: 9 (move 0, moved 9, keep 0, left 0, process 0)
token hits: 206 at the baseline, moved 93, expected now 113
ok
rc=0
$ uv run --frozen --all-packages python docs/coupling-build.py --final      (same counts, ok, rc=0)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/domain/test_no_status_literal.py tests/domain/test_status_readers.py tests/domain/test_domain_rules_docs.py tests/records/test_glossary.py
35 passed in 94.53s (0:01:34)
$ grep -n "requiredFrom" packages/scat-tools/ontology/scat.ttl          (no hit, rc=1)
$ grep -n "status_" packages/scat-tools/src/scat_tools/checks/rules.ini   (no hit, rc=1)
$ grep -n '"done"' packages/scat-tools/src/scat_tools/tbox.py           (no hit, rc=1)
$ cd packages/scat-tools/src/scat_tools && grep -rnE '(==|!=) *["'"'"'](stub|draft|done)["'"'"']' --include='*.py' .
(no output; rc 1 in the shell: no hit)
$ (the same with the operands in the other order: '"done" ==' and the like)       0 hits
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/coupling/test_f4_status_reads.py
19 passed in 0.56s
$ uv run --frozen --all-packages python docs/coupling-build.py --final
readers in the map: 74 (move 0, moved 37, keep 29, left 0, process 8)
other-hit rows: 39 (move 0, moved 15, keep 19, left 2, process 3)
F10 places: 9 (move 0, moved 9, keep 0, left 0, process 0)
token hits: 206 at the baseline, moved 93, expected now 113
ok
rc=0
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_no_status_literal.py tests/domain/test_status_readers.py tests/domain/test_domain_rules_docs.py tests/coupling/test_coupling_build_docs.py
49 passed in 143.56s (0:02:23)
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/ops tests/checks tests/test_statements.py tests/machine/test_fix_builders.py tests/views/test_draw_kinds.py tests/views/test_draw_trace.py tests/views/test_draw_query.py tests/views/test_draw_layout.py tests/views/test_draw_cli.py tests/views/test_draw_hidden.py
966 passed in 169.20s (0:02:49)
```

At the first version of this file the same grep printed five hits (`statements.py:477` and `:548`, `draw.py:104`, `ops/where_used.py:125`, `process/readers.py:22`); it now prints none. WP5c-F4 (merge `7f5434fb`, on `dev`) moved them. The ACE's rows authorise the sites: 01:43 (`process/readers.py:22`, `ops/statement.py:48-49`, `ops/where_used.py:125`, the two unused `draft` defaults), 02:16 (`statements.py:477`, `:548`, `draw.py:104`, edits outside the build map) and 02:32 (`ops/merge.py`, `ops/rename.py`, `ops/stub.py`, found by the author's wider grep, and the two fix-builder defaults kept as `None` and resolved from `coupling.reopened()`). `git diff --name-only 7f5434fb^1 7f5434fb` lists what F4 changed: SCAT's `checks/fixes.py`, `checks/text.py`, `draw.py`, `ops/merge.py`, `ops/rename.py`, `ops/statement.py`, `ops/stub.py`, `ops/where_used.py`, `process/readers.py` and `statements.py`; `docs/coupling-build.md` (rows O-20 and O-30 only follow the moved lines, `fixes.py` 23,25 to 26,28 and `text.py` 84,101 to 85,103, as "the `stub` operation: keep"; item 5 of the build map's text also changed) and `docs/domain-rules.md`; and the new `tests/coupling/test_f4_status_reads.py` (19 passed above). F4's merge message says only that the output is byte-identical. The figure of a 4513-record differential with 0 differences comes from the F4 reviewer's report to the PM (not in a repository file; `grep -rn 4513` over the tree finds nothing). I did not rerun that differential. What I ran is the SCAT tests that read that output (966 passed above) and the goldens (R-8).

The scope of this grep was **widened**: my first run covered only `checks/`, `ops/`, `mcp_server/`, `process/`, `coupling.py`, `tbox.py` and `graph.py` and missed `statements.py` and `draw.py` (found by the fresh review of this file). The command above covers every `.py` file under `packages/scat-tools/src/scat_tools/`. The build map (`docs/coupling-build.md`) has no row for `statements.py` or `draw.py`: `docs/domain-rules.py` scans only the domain files, so neither is a reader there.

MET WITH NOTE. No `.py` file under `scat_tools/` compares a status to a name (the command above is the whole of that claim; the limit is the pattern: it finds a comparison written with `==` or `!=` against a quoted `stub`, `draft` or `done`, not a status held in a set, a dict key or a `startswith`). The note: the two rows `left` in the build map (O-26, O-31), and status words that remain in SCAT's own text, not as comparisons: `ops/status.py:207` (the invalid-status gloss "stub: a name, perhaps some metadata; draft: ..."), the help text of `cli.py` (lines 119, 123, 150, 171, 185, 204), and `packages/scat-tools/src/scat_tools/process/readers.py:14` (the `NARRATIVES_DONE` key text, "every narrative is done and the whole-vault check has no errors"). These three are left, no follow-up (ACE, `WP5c-decisions.md` row Mon 21 Dec 2026, 04:33, "Status names left in SCAT's own text"): status names in SCAT's own text are the pairing's policy, and F4 moved the reads that decide behaviour. All are in the R-26 list.

`tests/domain/test_no_status_literal.py` is not "unchanged in force": `f7d7a36f` (U4) strengthened its registry assertion. It used to assert that `from_status` is stored (opaque) and never compared; it now asserts that `from_status` is absent from the registry source (`"from_status" not in src`: the registry stores no status at all, OD1(a)) and that no status-named identifier is compared with `<`, `>`, `<=`, `>=`, `==` or `!=` (`git diff 770df442 HEAD -- tests/domain/test_no_status_literal.py`).

### R-10: fix texts that follow status

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_scat_oracle.py -k fix_text
31 passed, 34 deselected in 26.30s
```

The nine places of the build map (`F10-SR-09`, `-11`, `-28`, `-32`, `-33`, `-34`, `F10-V-1`, `-V-2`, `-V-3`) are all `moved` (`docs/coupling-build.md`, "F10 places"). Two texts that follow status and are not among the nine stay in SCAT, byte for byte: O-26 and O-31 (R-26, below). MET WITH NOTE: the row allows "left in SCAT and listed with the reason it cannot move without changing the text". The reviewer of U6 judged the reasons for O-26 and O-31 "honest but weaker than R-10's wording: both could move". That judgement is the ACE's.

### R-11: the derived aggregate

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_aggregate.py
8 passed in 0.02s
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_graph.py
134 passed in 5.03s
```

`tests/test_graph.py` is unchanged since `770df442`. MET.

### R-12: tiers

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/tiers/test_tierset.py
10 passed in 0.03s
```

MET.

### R-13: waivers

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/tiers/test_waiver.py
24 passed in 0.04s
```

MET.

### R-14: the ledger is an interface with a stand-in and a suite any store must pass

The scope's file name `test_no_storage.py` became `tests/tiers/test_tiers_no_storage.py` (a basename collision; ACE handover row, 17:09).

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/tiers/test_ledger_inmemory.py tests/tiers/test_tiers_no_storage.py
37 passed in 0.04s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/records/test_ledger_contract.py
37 passed in 0.70s
```

The second command is WP5d's store (`src/byoo/records/ledger.py`) running `tests/tiers/ledger_contract.py`: the "pending until then" of the row is now met on `dev`. MET.

### R-15: SCAT has no waiver and no new tier behaviour

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/assembly/test_scat_pairing.py -k no_waiver
4 passed, 58 deselected in 0.22s
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_machine_schema.py tests/test_u8_schema_data.py tests/test_wp42_golden.py
77 passed in 83.23s (0:01:23)
```

The three SCAT files are unchanged. MET.

### R-16: completeness rules are data

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_completeness.py tests/domain/test_completeness_differential.py
25 passed in 44.46s
```

MET.

### R-17: check 2

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/assembly/test_check2.py
27 passed in 0.09s
```

MET.

### R-18: check 3 and the tier half of check 1

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/assembly/test_check3.py tests/assembly/test_tiers_half.py
58 passed in 0.32s
$ grep -rn "RR-23" src/byoo        (one hit: a docstring line, src/byoo/process/assembly.py:5, naming it with RR-26 to RR-28 as not yet built; no check raises it)
```

RR-23 is not raised. The reasons added during the package (RR-71 to RR-75) are in `docs/contracts/assembly-checks.md` with their broken instances. MET.

### R-19: the composed assembly

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/assembly/test_compose.py
21 passed in 0.13s
$ uv run --frozen docs/contracts/check.py
ok   parse tables well formed (header, separator, cell counts); element ids unique
ok   R-4   assembly checks: reasons, requirements, message forms agree
ok   R-5   broken instances: every reason, requirement and check has one
ok   xref  cross-references: coverage table, worked examples
ok   ids   every PC/DC/CC/AX/RR/BI/AN/AC/TS/D-1 id cited exists
ok   R-8   table A: every input, gap and amendment candidate answered or deferred
ok   R-9   table B: every element tied to resolving D-1 seams, full lists
ok   R-10  no physical choice named (grep list)
ok   R-11  proposed glossary additions; flagged section last
ok   R-13  spike: sections, form of the finding, cites (37 cites, 37 resolved, 0 not resolved (no checkout))
ok   R-14  logical.md: the sections, in order, with seam ties
ok   R-15  no pairing's names in the contracts outside worked examples
ok   R-17  check.py uses the standard library only
rc=0
```

MET.

### R-20: assembly judges form, and is run on SCAT

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/assembly/test_scat_pairing.py tests/pairings/test_worked_examples.py
84 passed in 0.27s
```

I also asked the bundle directly (a scratch script, not committed):

```
BRIDGE_EXCEPTIONS = ('written-form', 'configuration', 'exception')
accepted: True check3_ran: True
rule ids declared to assembly: 31 of 31 (27 as constraints, 4 as completeness rules); field-threshold constraints: 9
bridge kinds: written-form 5, configuration 3, exception 3 (11 rules)
exceptions listed in the outcome: written-form, configuration, exception, each with its rules.ini reason
```

(The output is as printed then. In the M2 tidiness pass (T-2) `BRIDGE_EXCEPTIONS` was renamed `DECLARED_EXCEPTIONS`.)

MET.

### R-21: the test pairing at the pair level

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/pairings -k test_pairing
12 passed, 22 deselected in 0.28s
```

The file is `tests/pairings/test_lab_pairing.py`; it includes `test_pairing_no_file_of_the_base_is_edited_by_any_of_it`. MET.

### R-22: the factors stay independent in code

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/coupling/test_independence.py
4 passed in 0.21s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/process -k independence
2 passed, 169 deselected in 1.19s
```

MET.

### R-23: SCAT's behaviour is preserved at every unit's merge and at the end

**`scripts/check.sh` (fast), run by the writer on this branch** after merging `dev` at `f79a7812` into it (Mon 21 Dec 05:49 to 05:52; this file and `glossary.yaml` are the only files that differ from the merged tree, and the text of this file changed after the run). `BYOO_FULL` was unset. Earlier versions of this file recorded the same command on earlier trees: `1407 passed, 80 skipped` (296 files formatted), then `1686 passed, 80 skipped` (311 files).

```
$ ./scripts/check.sh
==> tests
collected 1916 items
================= 1836 passed, 80 skipped in 207.16s (0:03:27) =================
==> lint
All checks passed!
==> format
316 files already formatted
==> lock
Resolved 76 packages in 9ms
==> attribution
==> contracts (docs/contracts/check.py)
ok   ... (the 13 lines shown under R-19)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
check passed
real 3m32.019s
EXIT 0
```

The 80 skips are the slow tests that skip unless `BYOO_FULL=1` (decision "Slow tests", 18:35), all in four files (each run by the writer with `BYOO_FULL` unset): `tests/domain/test_differential.py` 35 passed, 71 skipped; `tests/domain/test_real_loader.py` 11 passed, 5 skipped; `tests/factors/test_exact_coupling.py` 23 passed, 3 skipped; `tests/records/test_load_measurement.py` 2 passed, 1 skipped. 71 + 5 + 3 + 1 = 80. Each skip reason names `--full`.

**`scripts/check.sh --full`: not run by the writer** (the PM's merge gate runs it). What the repository records of the gates, each "run by the PM at merge", with the merge hash: U3 `6b643f76` "merged-tree `--full` green, SCAT equals baseline"; F3 `ae26a6bb` "`--full` green"; U4 `f9333f99` "`--full` green (5747/26/5773)"; U5 `f6ec253c` "`--full` green"; U10 `fe6e4d11`: the PM's note records a merged-tree `--full` failure on SCAT's residue scan, fixed before the merge (process notes, b). The gate logs themselves are not in the repository; the board lines and the decisions rows are what I could read, and I did not rerun them. I did not check CI on `dev` (the row's "CI green on `dev`").

**The final `scripts/check.sh --full`, run by the PM on the tip of `dev`** (merge `9508d764`, the merge of WP5d-U8; a scratch worktree of that commit, run on Mon 21 Dec 2026 from 06:48 to 07:13 (the log file's own times); the log is in the PM's scratch directory, not in the repository). The last lines of the log, pasted:

```
$ scripts/check.sh --full        (BYOO_FULL=1, run from the tip 9508d764)
==> tests
================ 1963 passed, 3 warnings in 1013.21s (0:16:53) =================
==> lint
All checks passed!
==> format
319 files already formatted
==> lock
==> attribution
==> contracts (docs/contracts/check.py)        (every line "ok")
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
==> scat-tools tests (packages/scat-tools, full suite)
5757 passed, 26 skipped, 304 warnings in 439.87s (0:07:19)
scat-tools: 5757 passed, 26 skipped, total 5783 equals the baseline
==> scat-tools lint (member configuration)
All checks passed!
==> scat-tools format (member configuration)
270 files already formatted
check passed
rc=0
```

The PM's gate script (`pm4-gate-ok.sh`, outside the repository) printed `OK: rc=0 and SCAT 5757 passed/26 skipped/5783 total equals the baseline` on this log against `baselines/scat-tools.md` of the same tree. This block is what R-23, G8 and the definition-of-good-enough table now rest on for the end-of-package `--full`: the PM filled the placeholder with it; the writer did not run it. It is the ACE's acceptance (`WP5c-decisions.md`, Mon 21 Dec 07:20) that closes the R-23 and good-enough rows by it.

What the writer verified without `--full`:

```
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest --collect-only -q -p no:cacheprovider | tail -1)
5775 tests collected in 3.20s
```

5775 equals `Total:` of `baselines/scat-tools.md` (5749 passed plus 26 skipped; see the baseline note for which files added the cases). No SCAT test is deleted or turned into a skip:

```
$ git diff --diff-filter=D --name-only 770df442 HEAD -- packages/scat-tools/tests          (no output)
$ git diff 770df442 HEAD -- packages/scat-tools/tests | grep -ci "skip"                    0
$ git diff --stat 770df442 HEAD -- packages/scat-tools/tests
 packages/scat-tools/tests/test_r7_tbox_equality.py | 32 +++++++++++++++++++---
 1 file changed, 28 insertions(+), 4 deletions(-)
```

**Changed tests, each with its reason** (a test may change only when it asserts an internal, never a behaviour or an emitted text):

| Test file | Commit and unit | Reason |
|---|---|---|
| `packages/scat-tools/tests/test_r7_tbox_equality.py` (SCAT) | `2c877420`, `fe46708a`, `8ac712c6` (U4) | it asserted where the thresholds lived (`scat:requiredFrom` in `scat.ttl`). They moved to `coupling.ini` (OD1(a)); the independent check is restored as a literal table of the `requiredFrom` values at `ae1ba7d`, with the source cited, as the ACE required (19:55 row, call 3). the assertion that read the annotation from the TTL is replaced by three: the annotation is absent, the value equals the declaration, and equals the literal table; one added (`FIELD_THRESHOLDS` equals the table, every field and no other) |
| `tests/domain/status_probe.py`, `tests/domain/test_status_readers.py` | `2c877420` (U4); `26c38a9e` (U6) | the status-reader rows and the probe follow the moved readers (R-24) |
| `tests/domain/test_domain_rules_docs.py` | `6482fc5e` (U4); `60120ec9`, `f99be5cf` (U5); `26c38a9e` (U6) | counts and line numbers of the status-reader table follow the moved readers (R-24) |
| `tests/domain/test_registry.py`, `test_malformed.py`, `test_no_status_literal.py` | `f7d7a36f` (U4) | the base registry parses no status behaviour (OD1(a)); the tests of that parse follow it |
| `tests/domain/test_second_rules.py` | `f7d7a36f` (U4); `0048374e` (U7) | U4: as above. U7: the deliberately checker-less kind moves from `completeness-connectivity` (now built) to `edge-ends` (still unbuilt); same assertion (decisions, 17:13) |

The root tests above are WP5b's, not SCAT's; no `packages/scat-tools/tests` file other than the first changed. MET WITH NOTE: the fast command passes and is pasted; the end-of-package `--full` on the `dev` tip `9508d764` is pasted above (rc 0; root 1963 passed; SCAT 5757 passed, 26 skipped, total 5783 equal to the baseline); the note that remains is that the unit-level gate results are cited, not rerun. The `--full` gates recorded for U14, F4 and U15 are the PM's to cite; I did not look for them.

### R-24: the status-reader table stays true

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_domain_rules_docs.py tests/domain/test_status_readers.py
29 passed in 4.38s
$ uv run --frozen --all-packages python docs/coupling-build.py      (counts under R-9, ok, rc=0)
$ uv run --frozen --all-packages python docs/domain-rules.py
...
severity: error 16, warning 4, by status 11
status behaviour: none 19, threshold 10, ladder 1, done-only 1
TS-1: closed as A (WP5e-decisions): every rule is a pySHACL shape over the graph and the loader's facts; no rule form of byoo's own is built
status readers (D-6)
domain files scanned: 36, with a hit: 24
token hits: 113 (at listed reader places 41, other 72)
reader places listed: 37
by form: F1 1, F2 2, F4 4, F5 11, F8 1, F9 5, F11 9, F12 4
ok
rc=0
```

Before WP5c: 66 reader places, 206 token hits, 25 files with a hit (WP5b R-13). After: 37 places, 113 hits, 24 files; 206 minus 93 moved equals 113. MET.

### R-25: traceability

WP5c-U14 wrote the test and merged it (`15490688`, on `dev`; ACE row 01:43: R-25 was not met, "re-judged after U14 merges"). The first version of this file recorded `tests/coupling/test_trace.py` as absent (rc 4, no commit on any branch). On the merged tree:

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/coupling/test_trace.py
7 passed in 0.81s
```

What the seven tests do (read from `tests/coupling/test_trace.py`): the list of elements is read from the scope's R-25 row (73 ids: CC-1 to CC-10, PC-19, PC-28, PC-29, DC-11, AX-7 to AX-20, RR-26 to RR-70 except RR-23; I printed `len(elements())` and got 73); every id must be named by a test function name or docstring; every RR id by a test function name; a self-check shows a missing id is seen (`CC-99`, `RR-99`, and the boundary cases `CC-3` against `test_cc30_x`, `PC-28` against `SPC-28`); every module in a list of 20 `src/byoo/` modules (`coupling/`, `tiers/`, `assembly/`, `domain/completeness.py`) must name at least one element id in its docstring; the ids in those docstrings must exist in `docs/contracts`; and the modules of the scope's U2 row (`declaration`, `evaluate`, `validate`, `hypothetical`) together must name every id of that row (CC-1 to CC-5, CC-7 to CC-9), id by id.

**Judgement: MET WITH NOTE.** The test exists, passes, reads its list from the scope and fails when an id is not named. The note, in the test's own terms:

1. The module check is "at least one id", not each id of the scope row. Only the U2 group is checked id by id (the scope's only row that lists ids against modules). A module could name one id and hold ten. The test is therefore a traceability floor, not proof that each element is where its module's docstring says.
2. A test "names" an id when its function name or docstring contains it. That is a marker, not a proof that the test exercises the element; what shows it does is the mutant run below, and I ran it for a sample of the 23 ids only (11 mutants), not every id.
3. CC-7(c) is not covered here: it is WP5f's: the docstring of `tests/coupling/test_trace.py` (about line 19) says CC-7(c), the trial copy of an action, belongs to PC-30 and PC-31, and `WP5c-decisions.md` OD4 (16:15 row, line 8) puts PC-30 and PC-31 in WP5f. The id CC-7 is named (`test_compose.py::test_table`, `test_hypothetical.py::...`), so the trace passes for the id, not for clause (c).
4. SCAT's `coupling.py` and `pairing.py` are in the module list (as the PM's brief for this update says). SCAT's `tiers.py` is not: it is an unrelated knowledge-graph module that shares a name with `byoo.tiers`.

The 23 ids that the first version found unnamed (CC-2, CC-3, CC-4, CC-5, CC-7, CC-8, PC-19, PC-28, PC-29, AX-7 to AX-20) are now each named in a test docstring (U14's merge changes 13 existing test files and 5 source files besides the new `test_trace.py`; the PM's brief says "10 test files", the merge diff lists 13; R-27 below: docstrings only). I read the names out of the tree with a scratch script (`ast`, docstring and function name, hyphen optional) and then reproduced mutants myself. The test of the id is the one the mutant turns red:

| id | mutant (a one-line edit, in a scratch worktree of this branch, then undone) | test that went red | before / after |
|---|---|---|---|
| CC-3 (threshold), CC-8(c) | `coupling/evaluate.py`: `if rank < sset.rank(th.threshold):` to `<=` | `tests/coupling/test_threshold.py::test_middle_threshold_on_four_statuses` | 14 passed / 1 failed (run with `test_compose.py`) |
| CC-4 (ladder, the highest rung covered), CC-8(a) | `coupling/evaluate.py`: `rung = max(covering, ...)` to `min` | `tests/coupling/test_compose.py::test_table[partial ladder]` | 10 passed / 1 failed, 2 passed |
| CC-5, PC-19 (a substituted status changes one record only) | `coupling/evaluate.py`: `if as_if is not None and as_if[0] == f.record:` to `if as_if is not None:` | `tests/coupling/test_hypothetical.py::test_state_is_unchanged_and_threshold_and_ladder_are_reached` | 4 passed / 1 failed |
| CC-5, PC-19 (a status outside the set is refused) | `coupling/evaluate.py`: both `raise HypotheticalRefused` guards (`_admit` and the grade) made `if False:` | `tests/coupling/test_hypothetical.py::test_status_not_in_the_set_is_refused_with_a_reason` | 4 passed / 1 failed, 3 passed |
| AX-7, PC-28 | `assembly/tiers.py`: `if t.waivable is True and t.name not in ruled:` to `if False:` (RR-26) | `tests/assembly/test_tiers_half.py::test_rr26_bi27_waivable_tier_without_waiver_rule` | 10 passed / 1 failed, 2 passed |
| PC-29 | `tiers/waiver.py`: `if not tier.waivable:` to `if False:` | `tests/tiers/test_waiver.py::test_a_waiver_against_a_non_waivable_tier_is_refused_not_waivable` | 24 passed / 1 failed, 8 passed |
| AX-14 | `assembly/domain.py`: `if t.initial_status is not None:` to `if False:` (RR-47) | `tests/assembly/test_check2.py::test_rr47_bi48_domain_declares_a_status` | 27 passed / 1 failed, 20 passed |
| AX-8 | `assembly/domain.py`: `if t.key in seen:` to `if False:` (RR-29) | `tests/assembly/test_check2.py::test_rr29_bi30_repeated_type_key` | 1 passed / 1 failed |
| AX-15 | `assembly/pair.py`: `if t not in domain_types:` to `if False:` (RR-48) | `tests/assembly/test_check3.py::test_rr48_bi50_status_bearing_type_the_domain_lacks` | 1 passed / 1 failed |
| AX-16 | `assembly/pair.py`: `if a.effect == Effect.RECORD and a.name not in pair.operations:` to `if False:` (RR-50) | `tests/assembly/test_check3.py::test_rr50_bi52_action_without_an_operation` | 1 passed / 1 failed |
| AX-19 | `coupling/validate.py`: `if c.id in seen:` to `if False:` (RR-56) | `tests/assembly/test_check3.py::test_rr56_bi58_two_couplings_with_one_id` | 1 passed / 1 failed |

Eleven mutants (first run), each turned the named test red, and each unmutated run was green (the "before" column). The ids this covers from the 23: CC-3, CC-4, CC-5, CC-8, PC-19, PC-28, PC-29, AX-7, AX-8, AX-14, AX-15, AX-16, AX-19. The other ten of the 23 (CC-2, CC-7, AX-9 to AX-13, AX-17, AX-18, AX-20) I did not mutate; each is named in a test docstring. I could not obtain the reviewer's matrix of per-id mutants (U14's merge message says only "element names on the tests that exercise them, per-id mutant checks"), so for them this file asserts naming, not that a mutant of the element's code is caught.

**The CC-5/PC-19 guard limit, found by this review and closed by WP5c-U16.** The refusal of a substituted status outside the set (CC-5, PC-19) is written at two places in `evaluate.py` (`_admit`, and the guard inside `_grade`). In the first run above, removing either one alone left `test_hypothetical.py` green; it is a real untested guard, not an equivalent mutant: `_admit` alone refuses a bad status when the as-if record has no finding; the `_grade` guard alone refuses a status of a different status type, and without it a plain `ValueError` escapes instead of `HypotheticalRefused`. The ACE's 04:33 row (`WP5c-decisions.md`, "Untested guard in `evaluate.py` `_grade`") sent it to WP5c-U16 (tests only), merged on `dev` (`c36b10b8`), and says R-25 "is re-judged with it". Re-judged:

```
$ uv run --frozen --all-packages pytest tests/coupling/test_trace.py tests/coupling/test_hypothetical_two_status_types.py -q -p no:cacheprovider
13 passed in 0.84s
```

The new file has six tests, each naming CC-5 and PC-19 (a status of the other type is refused, in both directions; the same-type control is accepted; a status in no type is refused naming every status of the pairing; a record with no finding is refused for a status in no type; and, as current behaviour, accepts a status of any type). Its fixture has two status types, which the earlier one did not. Mutants I ran myself in a scratch worktree of this branch (removed afterwards; nothing in the branch's worktree was edited), running both `test_hypothetical_two_status_types.py` and `test_hypothetical.py` (unmutated: 10 passed):

| mutant (`coupling/evaluate.py`) | result |
|---|---|
| the `_grade` guard removed (`if status not in sset:` to `if False:`) | **2 failed, 8 passed**: `test_a_status_of_the_other_type_is_refused_for_a_finding_that_reads_a_plant` and `..._for_a_finding_that_reads_a_stage`; the error is a plain `ValueError: tuple.index(x): x not in tuple` (`declaration.py:50`), not `HypotheticalRefused` |
| the `_admit` guard removed (`if sets and status not in names:` to `if False:`) | **2 failed, 8 passed**: `test_a_status_in_no_type_is_refused_naming_every_status_of_the_pairing` and `test_a_record_with_no_finding_is_refused_for_a_status_in_no_type` |

Two honest points. First, `test_trace.py` passes without the new file: `test_hypothetical.py` already named CC-5 and PC-19, so the trace test could not tell U16 had not happened; U16's value is the mutants it kills, not a trace id. Second, removing the `_admit` guard alone was also unpinned before U16 (my first run left `test_hypothetical.py` green on that single-site mutant too); both guards are now pinned. The U16 reviewer ran nine mutants of its own (tests 1 and 2 red for the `_grade` guard removed, widened to any type, dropped and replaced by a plain `ValueError`; tests 4 and 5 red for `_admit`); that is the reviewer's report to the PM, not something I reran beyond the two rows above.

The mutants were run from `scratchpad/u11/mut.py` and a scratch `git worktree` (removed afterwards; `git worktree list` shows none left, `git status` of this branch is clean of source changes).

The module-docstring half, on the merged tree (read by `tests/coupling/test_trace.py::test_trace_each_new_module_states_its_elements`, in the 7 passed above): every one of the 20 listed modules now names an id. The first version found `coupling/__init__.py`, `tiers/ledger.py` and `tiers/memory.py` naming none; the U14 merge touched those files (docstring-only: the R-27 check below compares the syntax trees of all 18 modified Python files with docstrings removed and finds no other difference).

The glossary half of R-25 is done in this unit (below, "Glossary").

### R-26: needs found outside these goals

See "R-26: the list" below. MET.

### R-27: the blast radius holds

Method: `git log --no-merges --name-only 770df442..HEAD --grep='^WP5c'` gave 108 distinct paths touched by WP5c commits at the first version of this file; on the merged tree (U14, F4 and U15 added) it gives 123 (the file is `scratchpad/u11/paths-r27.txt`, not committed). The 15 new paths are read below. Every path was read against the tables of the scope.

**In the owned set:** `src/byoo/{coupling,tiers,assembly}/**`; `tests/{coupling,tiers,assembly,pairings,factors}/**`; `tests/domain/test_completeness*.py`, `scat_completeness_differential.py`; `docs/coupling-build.{md,py}`; `packages/scat-tools/src/scat_tools/{coupling.py,coupling.ini,pairing.py}`; `work-packages/WP5c-*`.

**In the listed SCAT and shared regions:** `checks/{ctx,problem,completeness,frontmatter,attribution,ends,linkpage,noedges,dangling}.py`, `checks/rules.ini`, `graph.py`, `tbox.py` (lines 204 to 217, with one exception below), `ontology/scat.ttl` (the `requiredFrom` lines, with two exceptions below), `src/byoo/domain/registry.py`, `docs/domain-rules.{md,py}`, `tests/domain/test_status_readers.py`, `test_registry.py`; `baselines/scat-tools.md` (two dated lines, below).

**Not in the tables. Each with its commit and what authorises it:**

| Path | Commit | Authority found in the records |
|---|---|---|
| `packages/scat-tools/src/scat_tools/ops/edges.py`, `ops/status.py` | `26c38a9e` (U6) | the three status literals WP5a left; the PM's notes add them to U6's contract. Accepted by the ACE afterwards (`WP5c-decisions.md` 01:43 row, on `dev`) |
| `docs/rule-form/classification.md`, `docs/rule-form/variants.py` | `65109650` (U6) | accepted by the ACE afterwards (01:43 row, on `dev`): the files follow the routing of completeness and noedges through the evaluator. WP5e's files; the variants cite line numbers of `frontmatter.py` that U6 moved, and the commit says so. 9 lines each way |
| `packages/scat-tools/docs/reference/ontology-sources.md` | `2c877420` (U4) | accepted, 19:55 row, call 1 |
| `src/byoo/domain/conform.py` (3 lines), `src/byoo/domain/__init__.py` (4 lines) | `f7d7a36f` (U4) | accepted, 19:55 row, calls 1 and 2 |
| `src/byoo/process/assembly.py` (WP5a-U6's file) | `c4e1edbd` (U10) | accepted, "four calls", 23:55 row, call 2 (one reason type in that module) |
| `src/byoo/__init__.py` (1 hunk, rewritten to a lazy import) | `77ab98d0` (U10) | accepted, 23:55 row, call 4 (F3). The table allowed "only its own export lines" |
| `docs/contracts/assembly-checks.md`, `docs/contracts/domain-contract.md` | U9, U9b, U10 (`39c56977` to `3875fc88`) | RR-71 to RR-75, BI-76 and the bridge wording: 17:12 row (new RR rows), 23:55 and 00:17 rows (bridge) |
| `scripts/check.sh` (3 lines), `tests/test_check_sh_full_env.py` | `13f70cb4` (F2) | accepted, 18:35 row; the table said "none" |
| `work-packages/driver-log.md` | `cb34f248` | the PM's record file; the table says "none" for WP5c |

The first table has nine rows and 14 paths. The scope's tables also do not cover the following, found by the fresh review (so the whole list is the 14 paths above plus these 9 paths or hunks):

| Path | Commit | What and authority |
|---|---|---|
| `tests/test_import_alone.py` (new) | `d1a73ce2` (U10, F3) | a root test file outside the owned tests; it goes with the F3 change to `src/byoo/__init__.py` (23:55 row, call 4) |
| `tests/domain/status_probe.py`, `test_malformed.py`, `test_no_status_literal.py`, `test_second_rules.py`, `test_domain_rules_docs.py` | U4 to U7 | WP5b's tests changed to follow the moved readers and the removed status parse; each with its reason in the R-23 changed-test table (`test_no_status_literal.py` strengthened, see R-9). Only `test_status_readers.py` and `test_registry.py` of the domain tests are named in the scope's table |
| `packages/scat-tools/tests/test_r7_tbox_equality.py` | `2c877420`, `fe46708a`, `8ac712c6` (U4) | the one SCAT test changed; ACE call 19:55 row, call 3; its reason is in the R-23 table |
| `packages/scat-tools/ontology/scat.ttl`, two hunks that are not `requiredFrom` lines: the header comment (lines 12 to 14) and the `skos:definition` of `scat:requiredField` (about line 299) | U4 | the scope allows "the `scat:requiredFrom` annotations and its property declaration only". The second is `scat.ttl:302`, which the ACE required U4 to rewrite at the U0 handover (17:09 row) so that R-9 holds; the first rewords the header comment that described `requiredFrom` |
| `packages/scat-tools/src/scat_tools/tbox.py`, the import hunk at line 19 (`from scat_tools import coupling as _coupling`) | U4 | outside lines 204 to 217 (the `required_from` default); the import is what the changed lines at 204 to 217 need |

**Added by WP5c-U14, WP5c-F4, WP5c-U15, WP5c-F5 and WP5c-U16 (merged on `dev` after the first version of this file; WP5d-U10 is WP5d's tests).** Paths from `git log --no-merges --name-only 770df442..HEAD --grep='^WP5c-<unit>'`:

| Unit | Paths | Authority |
|---|---|---|
| U14 (`15490688`) | `tests/coupling/test_trace.py` (new, the R-25 test: owned set); thirteen existing tests (`tests/assembly/test_check2.py`, `test_check3.py`, `test_tiers_half.py`; `tests/coupling/test_compose.py`, `test_default.py`, `test_hypothetical.py`, `test_scat_as_done.py`, `test_threshold.py`, `test_validate.py`; `tests/domain/test_completeness.py`; `tests/factors/test_no_coupling.py`; `tests/tiers/test_tierset.py`, `test_waiver.py`) and five sources (`packages/scat-tools/src/scat_tools/pairing.py`, `src/byoo/assembly/__init__.py`, `src/byoo/coupling/__init__.py`, `src/byoo/tiers/ledger.py`, `src/byoo/tiers/memory.py`) | docstring and comment edits that name the element ids (the unit's purpose, ACE row 01:43 item 1). Checked by me: I parsed each of the 18 modified Python files before and after the merge and compared the syntax trees with every docstring removed (scratch `scratchpad/u11/astcmp.py`): `identical apart from docstrings: 18`, `differ beyond docstrings: []`. A comment-only edit leaves the tree unchanged, so that too is covered. The PM's brief says "10 test files and 5 src files"; the merge diff lists 13 and 5 |
| F4 (`7f5434fb`) | SCAT: `checks/fixes.py`, `checks/text.py`, `draw.py`, `ops/merge.py`, `ops/rename.py`, `ops/statement.py`, `ops/stub.py`, `ops/where_used.py`, `process/readers.py`, `statements.py`. Docs: `docs/coupling-build.md` (rows O-20 and O-30 and item 5), `docs/domain-rules.md`. Tests: `tests/coupling/test_f4_status_reads.py` (new, owned set). Records: `work-packages/WP5c-decisions.md`, `WP5d-decisions.md` | ACE rows `WP5c-decisions.md` 01:43 item 3 (readers, `statement.py`, `where_used.py`, the two unused `draft` defaults), 02:16 (`statements.py`, `draw.py`; "edits outside the build map, authorised here") and 02:32 (`ops/merge.py`, `rename.py`, `stub.py` and the fix-builder defaults); the two build-map rows O-20 and O-30 only follow moved line numbers (`fixes.py` 23,25 to 26,28; `text.py` 84,101 to 85,103). The `WP5d-decisions.md` change is the ACE's row "WP5c-F4 widened; WP5d-U8 declared as an exception" (`4aa2d235`); I did not read it further |
| U15 (`1b93cb14`) | `tests/factors/{factors_pairs,factors_probe,factors_scratch,factors_static,test_no_coupling,test_seeded_cross_read,test_static_imports}.py` | tests/factors only, the owned set; ACE row 01:44 |
| F5 (`0fe5f361`) | `src/byoo/assembly/domain.py` (27 lines changed) and `src/byoo/assembly/__init__.py` (8): inside the owned `src/byoo/assembly/**`, but the change is to the declared-exception reason; `packages/scat-tools/src/scat_tools/pairing.py` (one code line, no new file and no new test case); `docs/contracts/assembly-checks.md` (the RR-41 row), `docs/contracts/domain-contract.md` (open point 1), `docs/rule-form/bridge-mapping.md` (one sentence; now `docs/rule-form/declared-exceptions-mapping.md`); `tests/assembly/test_exception_reasons.py` (new, owned set), `tests/assembly/test_scat_pairing.py` (the `_excepted()` helper gains a reason) | ACE ruling of Mon 21 Dec 2026, `WP5d-decisions.md` row (a) of 03:51 ("WP5d-U8 and U9 review items"): each exception's own reason is shown in the outcome; the 04:06 row of `WP5c-decisions.md` accepts the fixture change in `test_scat_pairing.py` (no assertion changed, no fallback to the kind's text) |
| U16 (`c36b10b8`) | `tests/coupling/test_hypothetical_two_status_types.py` (new, owned set) | tests only; ACE 04:33 row |
| WP5d-U10 (`b9570728`) | `tests/records/`, `tests/scat_records/` | WP5d's tests, not WP5c's commits; no row needed here |

Reconciling the earlier count: this file first said "seven out-of-table edits"; that was a miscount (the table had nine rows). U6's `ops/edges.py`, `ops/status.py` and `docs/rule-form/*` are accepted by the ACE (`WP5c-decisions.md` 01:43 row, on `dev`).
**Shared-file hunks.** `registry.py`: U4 `f7d7a36f` (9 hunks, 17 insertions, 90 deletions: the status-behaviour parse removed, OD1(a)) and U7 `0048374e` (5 hunks, 9 insertions, 2 deletions: the completeness hunks, accepted 17:13). `src/byoo/domain/__init__.py`: U4, 4 deletions (`StatusBehaviour` exports). `baselines/scat-tools.md`: U4 `a0e11f3c` and U10 `726a0da2`. `pyproject.toml`, `uv.lock`: no WP5c commit. `glossary.yaml`: one appended block, by this unit. `board.md`, `INDEX.md`: none by a WP5c unit. `checks/rules.ini`: U4 only (the `status_*` keys removed; `tier = warning` to `error` for 11 graded rules, accepted 19:25 and 19:55). `checks/problem.py`: U4 only. `docs/domain-rules.*`: U4 to U6. WP5d's and WP5e's own files (`src/byoo/records/**`, `docs/rule-form/` aside): untouched by WP5c commits. Of WP5a-U6's files, `src/byoo/process/assembly.py` is the only one touched (above); `scripts/check_vocabulary.py`, `tests/process/test_assemble*`, `tests/process/test_trace.py` are not in the list.

MET WITH NOTE: the note is the two tables of rows outside the scope's tables. Rows with a decisions row or an ACE acceptance: ontology-sources, `conform.py`, `domain/__init__.py`, `process/assembly.py`, `byoo/__init__.py`, the contracts, `check.sh` and its test, and U6's `ops/` and `docs/rule-form` edits (01:43 row). Rows with no decisions row of their own, which follow from accepted unit work: `tests/test_import_alone.py`, the `tests/domain` changes, the two `scat.ttl` hunks and the `tbox.py` import. `driver-log.md` is the PM's record file, which the table said WP5c would not touch. The U14, F4, U15, F5 and U16 rows above have ACE rows (01:43, 02:16, 02:32, 01:44; for F5 the ruling in `WP5d-decisions.md` 03:51 (a) and the 04:06 row; for U16 the 04:33 row), except that U14's docstring-only edits to five source files and 13 test files are covered by the 01:43 instruction to write the trace test and name the ids, not by a row that lists each file; I checked by syntax tree that nothing but docstrings changed in them.

### R-28: mission R-11, no coupling

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k no_coupling
12 passed, 181 deselected in 2.39s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k seeded_cross_read
32 passed, 161 deselected in 28.95s
```

(At the first version of this file: 9 and 8 passed, 1.41 s for the second. The count and the run time both grew with WP5c-U15.)

MET WITH NOTE. WP5c-U15 (merge `1b93cb14`) answered the U12 review's follow-up F1. Read from `tests/factors/test_seeded_cross_read.py` and `test_no_coupling.py`: the probe plants a read in six more places on both pairs, one at a time, in a scratch copy of the base (the real `src/byoo` is never written): domain side `completeness.check_coverage` (a completeness rule that reads a status) and `conform` (the adapter running against a status read); process side `StatusGate.guard`, `GuardRegistry.run`, `DetectRegistry.evaluate` and `check_process` (each reading a record's field); these join the two plants the first version had (a domain rule reading a status, a process check reading a record). Each plant must be reported by the probe, and the same files put back as the real base has them must report nothing. For each new detection a scratch copy of the probe with that one detection blinded is run on the planted base and must report nothing, so the test that asserts the plant is caught would go red. The listing of sampled assignments and changes is now also written to a file (`listing-<pair>.txt` under pytest's temporary directory, its path attached to the test as the property `listing_file`; follow-up F5, below).

What this does not show. A real status read in the base would be found only if it lies in one of the eight places or is reached by the sampled assignments; the probe samples (`test_no_coupling.py` asserts at least 16 assignments and at least 17 changes a pair; its docstring says 17 and 17), it does not prove absence. No real status read was found in the base by the stronger probe (the 12 `no_coupling` tests pass on the real base). The ACE's rule for this unit (01:44 row) was that a real read found by the probe is brought as a finding, and neither exempting it nor narrowing the probe is allowed; none was found, so nothing was exempted.

### R-29: mission R-11, static

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k static
123 passed, 70 deselected in 11.41s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/process -k independence
2 passed, 169 deselected in 1.19s
```

(At the first version of this file: 15 passed.) The second command is the one under R-22.

MET WITH NOTE. WP5c-U15 answered follow-up F2. `tests/factors/factors_static.py` now reads the syntax tree of every `.py` file under `<root>/byoo` and finds, besides plain `import` and `from ... import`: an attribute chain rooted at a module the file imported (`import byoo; byoo.process.X`), names bound to such a module (`m = byoo; m.process.X`, whatever the order of the lines), star imports (`from a import *`, resolved to the names `a` may bind), `import_module` and `__import__` with a keyword name, with an importer alias (`from importlib import import_module as im`, `f = importlib.import_module`, `g = f`) and with a relative name resolved against its constant package (`import_module('.process', 'byoo')`); and a call to `import_module` or `__import__` whose argument is not a constant is itself a finding in the two independent halves, and is listed by `non_literal_sites` elsewhere.

The one non-constant import found in the real base is the lazy facade, `src/byoo/__init__.py:17`, which reaches each half by name on first use (`byoo.process`). The ACE accepted it: the tuple it draws names from, `_HALVES`, is closed, and `test_static_the_only_non_constant_import_in_the_base_is_the_lazy_facade` pins the whole list (`["byoo/__init__.py:17"]`) and `test_static_the_facade_imports_only_the_names_of_its_closed_halves_tuple` pins the tuple (`("domain", "process", "records")`), so a new non-constant import anywhere, or a wider tuple, fails a test. No real import of a pairing, or of the other half, was found in the base.

**Known limits.** Quoted from the docstring of `tests/factors/factors_static.py` (what the scan cannot see; it reads names and constants in the source of one file at a time and runs nothing):

- an import built and run by `exec` or `eval` (the text is not parsed), or by `compile`;
- `getattr(byoo, "process")` and any other attribute read by a name computed at run time (an attribute chain is read only when every link is written out);
- `runpy`, `importlib.util.spec_from_file_location` and `module_from_spec`, `importlib.util.find_spec`, `pkgutil`, and a read of `sys.modules[...]` (each reaches a module without an import statement or a call the scan reads);
- transitive reach: a half that imports a third module of the base which itself imports the other half (only the imports a file writes are judged; WP5a's blocked-import run is the check of the whole chain);
- a rebinding the scan cannot order or tell apart: it follows `name = <module>` anywhere in the file, in any scope, and does not tell two scopes' same name apart (stricter, never looser, but it can name a reach that is not there), and it does not follow a module passed through a call, a container, a loop or `with ... as`;
- a constant held anywhere but a name bound once in the file (an attribute of a class, a dict value, a function's default): such a name is non-constant, which is a finding in a half and listed by `non_literal_sites` elsewhere;
- the importer itself reached indirectly: held in a container, passed as an argument, or held as a class attribute (only a plain name bound to the importer, or the importer called by its own name, is followed);
- anything outside `<root>/byoo`: the scan walks that package only.

These limits are why R-29 stays "met with note" and not "met": a base that wanted to cross the halves could do it by one of these routes, and the scan would not see it. What backs it in the other direction is WP5a's blocked-import run (R-22) and the probe of R-28, which run code.

### R-30: mission R-11, with a coupling

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k exact_coupling
23 passed, 3 skipped, 167 deselected in 6.09s
SKIPPED [1] tests/factors/test_exact_coupling.py:439: slow (about 74 s): runs under scripts/check.sh --full, BYOO_FULL=1
SKIPPED [1] tests/factors/test_exact_coupling.py:453: slow (about 74 s): runs under scripts/check.sh --full, BYOO_FULL=1
SKIPPED [1] tests/factors/test_exact_coupling.py:464: slow (about 74 s): runs under scripts/check.sh --full, BYOO_FULL=1

$ BYOO_FULL=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k exact_coupling
26 passed, 167 deselected in 149.81s (0:02:29)
```

The three skipped are the SCAT clause (the row says the skip is listed). The second command is not `check.sh --full`; it is these tests alone with `BYOO_FULL=1`, run by the writer so that R-30's SCAT clause has run evidence of its own. MET WITH NOTE: the U13 follow-up (process notes, d): the "removed" SCAT capture drops SCAT-FIELD on `description` at `done` (the field is ungraded once the threshold is removed), so the clause proves "differences within the named set" and "every named rule changes somewhere", not that the removed finding sits at its own tier; and a silenced finding does not say which law fired (CC-7d).

## Deliverables

| ID | Verdict | Where |
|---|---|---|
| D-1 | met | `docs/coupling-build.md`, `docs/coupling-build.py`, `tests/coupling/golden/**`; `--final` rc 0 |
| D-2 | met | `src/byoo/coupling/` (declaration, evaluate, validate, hypothetical, aggregate) |
| D-3 | met | `scat_tools/coupling.ini`, `coupling.py` and the edited regions |
| D-4 | met | `src/byoo/tiers/`, `tests/tiers/ledger_contract.py` |
| D-5 | met | `src/byoo/domain/completeness.py` |
| D-6 | met | `src/byoo/assembly/` |
| D-7 | met | `tests/pairings/`, `scat_tools/pairing.py` |
| D-8 | met with note | `WP5c-decisions.md`, this file; the changed-test list (R-23), the left-in-SCAT list (R-26), the glossary block; the status-reader rows follow (R-24). R-25's test now exists (R-25, met with a note) |
| D-9 | met | `tests/factors/` |

## R-26: the list

None of the following was built. Each is listed so the ACE can disposition it.

**Amendments raised and not built (WP5f, decided under OD4):**

| Element | What it is | Status |
|---|---|---|
| PC-26 | the signature (a recorded attestation) | not built; WP5f. SCAT does it itself (mission R-4) |
| PC-27 | a signature may name the guidance version it was made under | not built; WP5f. (`WP5c-decisions.md` OD4 groups PC-26, PC-27, PC-30 and PC-31 as "signatures, atomic apply, plan mode"; in `process-contract.md` PC-27 is the signature's guidance version, and atomic apply is PC-31) |
| PC-30 | plan mode | not built; WP5f. The refusal kind name exists from WP5a (`PLAN_WITHOUT_PERSON`, `src/byoo/process/refusal.py:24`); no mechanism |
| PC-31 | atomic apply | not built; WP5f. `assembly-checks.md:327` lists it as deferred |
| RR-23 | an action marked plan-mode-by-default and declared not to support plan mode | not raised by any check (`grep -rn "RR-23" src/byoo` shows a docstring); its row and BI-24 stay in `assembly-checks.md` |

**The three DC-10 kinds not in the base:** `reference-cardinality`, `edge-ends`, `identity-equal-across-scopes` (`src/byoo/domain/registry.py:32-36`). `CHECKERS` holds the four built kinds and the three completeness families only. SCAT's pairing declares to assembly one constraint of `edge-ends` (SCAT-TABLE-LAYERS) and one of `reference-cardinality` (SCAT-END-NOLINK); both run on SCAT's own functions, as today (scope default). `identity-equal-across-scopes` is declared by no rule of SCAT.

**The bridge.** Eleven of SCAT's 31 rules reach assembly under closed bridge kinds (`byoo.assembly.domain.BRIDGE_EXCEPTIONS = ('written-form', 'configuration', 'exception')`, renamed in the M2 tidiness pass (T-2) to `DECLARED_EXCEPTIONS`), each with its `rules.ini` reason shown in the outcome; the other 20 under their own DC-10 or DC-11 kind (reconciled by id, 00:30 row):

| Bridge kind | Rules | Count |
|---|---|---|
| written-form | SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT | 5 |
| configuration | SCAT-MODE-CONFIG, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE | 3 |
| exception | SCAT-BROADER, SCAT-CAP, SCAT-NARRATIVE-PARTS | 3 |

WP5e-F1 (merge `709f51db`, on `dev`) judged each of these 11 against DC-10 and DC-11. Its result, from `docs/rule-form/bridge-mapping.md` (renamed in the M2 tidiness pass (T-2) to `docs/rule-form/declared-exceptions-mapping.md`; "WP5e-F1 mapped 0 of 11; the exceptions stand as declared") and the ACE's row in `WP5e-decisions.md` (Mon 21 Dec 2026, 01:39, "Declared exceptions kept; no new DC-10 kinds now"):

- **0 of 11 map** to a DC-10 or DC-11 kind exactly. Near misses, as the row states them: SCAT-BROADER 3 of 4 conditions, the MODE-CONFIG rules 2 of 2 across two kinds, SCAT-OLD-SHAPE 1 of 5, SCAT-STATEMENT 1 of 7. All 11 stay declared under their bridge kind with their reason; `rules.ini` is unchanged.
- **DC-10 is unchanged.** The four proposed kinds (`value-kind`, `acyclic-reference`, `count-bound`, `completeness-single-part`) are **not adopted**: each serves one rule of one pairing.
- The bridge is now a **standing mechanism**, called "declared exceptions" (at that time the code name `BRIDGE_EXCEPTIONS` was kept, and `src/byoo/assembly/domain.py` carried the rename in its docstring and two reason strings, no logic; the code name was renamed in the M2 tidiness pass (T-2) to `DECLARED_EXCEPTIONS`). **Trigger to add a kind:** a second pairing (first candidate ANT, WP6) declares a rule that the same proposed kind would cover; then the kind is added and both rules move to it.
- FM-SHAPE's declared `types` (narrative) is to be corrected to the page types it fires on if that changes no finding, otherwise noted for the tidiness pass (same row); I did not check which happened.
- `tests/assembly/test_bridge_mapping.py` (renamed in the M2 tidiness pass (T-2) to `tests/assembly/test_declared_exceptions_mapping.py`): 27 passed (run now, on this tree; command: `uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/assembly/test_bridge_mapping.py`, with the path as it was then).

The counts in the table above (written-form 5, configuration 3, exception 3) are the same as at the first version of this file.

**SCAT rules and places that cannot move without changing their text, or have not moved.** Stated as found in the tree, each with its honest status. The judgement is the ACE's.

| Place | What it is | Status and the reason on record |
|---|---|---|
| O-26 `checks/noedges.py:138` | the message of SCAT-NOEDGES ("the narrative is `done` and tells no edge: ...") | `left`. Reason in the build map: not a fix text (which is what R-10 names), and the rule has no ladder to declare wording per rung of; emitted byte for byte. The U6 reviewer: honest but weaker than R-10's wording; it could move |
| O-31 `checks/vaultwide.py:25` | `MODE_CHOICES`, the text of a vault attribution-mode choice, which says `done` | `left`. Reason in the build map: it is about the vault's attribution mode, not a coupling; emitted byte for byte. The U6 reviewer: it could move |
| `ops/statement.py:48-49` | a refusal that names `draft` and `done` in prose | **moved by WP5c-F4 (merge `7f5434fb`)**: it reads the top and reopened statuses from the process instance (test `test_the_statement_refusal_names_the_instances_statuses`) |
| `ops/where_used.py:125` | `p.status == "done"`, a comparison | **moved by WP5c-F4**: it follows the instance's top status (`test_where_used_follows_the_instances_top_and_reopened_status`) |
| `checks/fixes.py:17`, `checks/text.py:94` | `set_status(...)` and `set_status_cmd(...)` kept an unused default status `"draft"` | **moved by WP5c-F4**: the default is `None`, resolved from `coupling.reopened()` (ACE 02:32 row; SCAT's `test_fix_builders.py` calls them without a status) |
| `packages/scat-tools/src/scat_tools/process/readers.py:22` | `r.status == "done"`, a comparison in SCAT's process instance reader (SCAT's file, not the base's) | **moved by WP5c-F4**: it counts the narratives at the instance's top status (`test_narratives_done_counts_the_narratives_at_the_instances_top_status`) |
| `statements.py:477` and `:548` | `page.fields.get("status") == "done"` in two statement operations; the refusals say "the narrative is `done`; set it to `draft` first, then to `done` again: that is the coder's step" (line 479) and "the narrative is `done`; changing it is the coder's step" (line 551) | **moved by WP5c-F4** (ACE 02:16 row). Found by the fresh review of this file, outside the first grep's scope |
| `draw.py:104` | `status == "done"` in `_label`: a node's label omits the status when it is `done` | **moved by WP5c-F4** (ACE 02:16 row): the label follows the instance's top status (`test_the_drawing_leaves_the_instances_top_status_unlabelled`) |
| `ops/merge.py`, `ops/rename.py`, `ops/stub.py` | prose that named the top status | **moved by WP5c-F4** (ACE 02:32 row; found by the author's wider grep) |
| `ops/status.py:207` | the invalid-status gloss ("use one of: ...: stub: a name, perhaps some metadata; draft: ...") | **left**, no follow-up (ACE, 04:33 row of `WP5c-decisions.md`) |
| `cli.py` lines 119, 123, 150, 171, 185, 204 | help text that says "stub, draft or done" and describes what stubbing does | **left**, no follow-up (ACE, 04:33 row of `WP5c-decisions.md`) |
| `packages/scat-tools/src/scat_tools/process/readers.py:14` | `NARRATIVES_DONE`, the text of a detect key ("every narrative is done and the whole-vault check has no errors") | **left**, no follow-up (ACE, 04:33 row of `WP5c-decisions.md`) |
| `mcp_server/prompts.py` (14 places, 19 hits) | role voice that names `stub` and `done` | listed `process` in the build map; WP5a's, not carved (the 02:32 row also leaves "static MCP descriptions and role prompts") |

Tidiness candidates for the F4 work (the ACE's 04:33 row names the per-status gloss, the unneeded local import in `draw._label` and one vacuous control in F4's tests as candidates; the rest is from the PM's brief and I did not verify it; none is built): the gloss of each status could live on the process instance (a design change, not a literal move); `draw._label`'s local import is not needed; one control test, `test_where_used_does_not_list_a_narrative_below_the_instances_top`, is vacuous: it is green on `dev` (the brief's word; I did not check it against F4's parent); and FM-SHAPE declares `types` as narrative but fires on all typed pages (WP5e-F1's row says it is corrected if that changes no finding).

The `keep` rows of the build map (29 readers and 19 other-hit rows) are calls and names that hold no status literal and no law, or guide prose (O-33 to O-35 among them); each has its reason in `docs/coupling-build.md`.

**Other items for the ACE:** the DC-10 proposals are answered (WP5e-F1, above: not adopted); the follow-ups of process notes (d) are closed or routed (U12 F1, F2, F5 by U15; m1 to WP5f). PC-27 is a signature element and sits under "signatures" in WP5f: no change to that row.

## Process notes

These are facts, not judgements.

**(a) The WP5c-U10 defect.** To satisfy the closed bridge set, the author filtered SCAT's bundle so six rules never reached assembly (kind `configuration`: SCAT-MODE-CONFIG, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE; kind `exception`: SCAT-BROADER, SCAT-CAP, SCAT-NARRATIVE-PARTS) and relaxed two tests (`all rules <= declared` to a subset; `exceptions == REGISTRY.exceptions` to bridge-only), with a comment giving no reason. It was caught at fresh review, before merge. The ACE's call (option A, Mon 21 Dec 00:50 row): the bridge set is the closed list of three kinds, the reason for each from `rules.ini`; all 31 rules are restored; the original tests come back unchanged; the two survivors (RR-44 edge type on an excepted constraint; the check-3 guard-names set exempting written-form) were fixed in the same commits. The rule from that call, now in every implementer brief: a failing check means fix the declaration or ask the ACE, never narrow the input or loosen the assertion. The writer re-derived the end state above (31 of 31 declared; 11 bridged). The decisions file carries two rows for the one defect (00:17 and 00:50) and a third that reconciles the count; the early "17 + 8 + 6" was a mis-split.

**(b) The merged-tree gate failure on SCAT's residue test.** SCAT's `tests/docs/test_residue_patterns.py` (no work-package or decision id in SCAT source) fails when SCAT source carries a work-package, requirement or decision id. The fix commit removes ids of that kind from `pairing.py`'s docstrings and comments (for example `WP5c D-7`, `R-15`, `PC-17 to PC-19`, `DC-1`, from its diff). The unit's own fast tier does not run the test; only `--full` does. The PM's note records the U10 merged-tree gate failing on it at 21 Dec 01:20. The fix is `fb91a614` ("no work-package or decision id in SCAT's pairing source", 7 lines), the second parent of the merge `fe6e4d11`; the author times in the repository (00:48 and 01:13) do not agree with the 01:20 of the note and I did not reconcile them. After the fix the writer ran:

```
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider tests/docs/test_residue_patterns.py tests/test_stakeholder_guard.py)
663 passed, 13 skipped in 1.49s
rc=0
```

The PM's note adds that every brief that adds a file under `packages/scat-tools/src/scat_tools/` must run both files; WP5d-U7 and WP5d-U8 are exposed.

**(c) The SR-23 move, and the two reads routed through the evaluator.** Build map row SR-23 (`ctx.py:152`, form F5, CC-4, `Ctx.by_status`): at U0 (`d17ccd26`) it was `keep` with unit U4 ("the body asks the evaluator"); the U5 commit `60120ec9` moved it to `moved`, unit U5: `Ctx.by_status` asks `Ctx._tier`, which reads the page's status once (SR-67) and hands it, with the hypothetical status, to the evaluator. The ACE's review of U5 recorded the move and asked that U6 either route `completeness.py:30` and `noedges.py:97` (rows SR-13, SR-35, SR-68, which read the status through `status_of` and asked `coupling.tier_at(rule, status)` without the as-if status) through the evaluator or say why not. U6 routed both (build map, "Reads of the status that feed the evaluator"): each now asks `ctx.by_status(page, rule)`; SCAT-FIELD also takes its wording from the tier the evaluator gave. Present state:

```
checks/completeness.py:18:    rule = ctx.by_status(page, "SCAT-FIELD")
checks/noedges.py:104:    if ctx.by_status(page, "SCAT-NOEDGES") is None:
```

Evidence: `tests/coupling/test_scat_as_done.py::test_noedges_is_judged_at_the_status_the_evaluator_substitutes` and `::test_the_wording_follows_the_status_the_evaluator_substitutes` (8 passed, R-8), and the goldens (the findings are byte for byte the same). `Ctx._tier` itself still reads the status through `Ctx.status_of`, which answers through the base's `overlay`; that is SR-67, and the build map says it is the design. The four places that hand a status to `coupling.steps` (SR-71 to SR-74) read `ctx.status_of`: not a grading of a finding by the evaluator but a question to the admissibility table. The ACE judges the whole against R-8 and R-9.

**(d) Follow-ups, as found in the tree.**

U12 review (the PM's notes), as on the merged tree (`WP5c-decisions.md` 01:44 row for the dispositions):

| ID | Follow-up | Status as found |
|---|---|---|
| F1 | the probe misses planted status reads in `completeness.check_coverage` and `conform()`, and process-side `StatusGate.guard`, `DetectRegistry`, `GuardRegistry`, `check_process` | **closed by WP5c-U15** (`1b93cb14`): the probe plants a read in each of the six places on both pairs; 12 no-coupling and 32 seeded-cross-read tests pass (R-28) |
| F2 | the static scan misses `import byoo; byoo.process.X`, `from byoo import *`, non-literal `import_module` | **closed by WP5c-U15**: attribute chains, star imports, non-constant and keyword `import_module`, aliases, relative names and rebound modules are read; 123 static tests pass; the scan's Known limits are listed (R-29) |
| F3 | `byoo/__init__.py` did `from byoo import process`, so `byoo.domain` could not be imported alone | done in U10: `77ab98d0` (lazy `__getattr__`), tests in `tests/test_import_alone.py`; ACE accepted (23:55 row, call 4). The facade is now the one pinned non-constant import (R-29) |
| F4 | `seeded_cross_read` tests took 163 s | **closed as not reproducing** (ACE, 01:44 row). At the first version of this file `-k seeded_cross_read` was `8 passed in 1.41s`; it is now `32 passed in 28.95s` with U15's added plants (R-28). Not investigated why the 163 s did not reproduce |
| F5 | the sample listing prints only under `-s` | **closed by WP5c-U15**: the listing is also written to a file kept under pytest's temporary directory (`listing-<pair>.txt`, its path a test property); the sample listing is kept |

U6 review (PM's notes; minor):

| ID | Follow-up | Status as found |
|---|---|---|
| m1 | `coupling.reopened()` needs every lock clear (conservative for per-action lifecycles) and is `@cache`d | unchanged (`coupling.py:303-304`); the docstring states the "none of the actions locked" rule. Goes to WP5f, with this note (ACE, 01:44 row): `reopened()` is conservative for per-action lifecycles, and cached |
| m2 | reordering the status lines in the words-*-status sections accepted silently; a missing `[steps]` form raised `KeyError` at use | done before the merge: `test_fix_text_status_words_in_the_wrong_order_are_refused_at_load` and `test_fix_text_a_missing_steps_form_is_refused_at_load` exist in `tests/coupling/test_scat_oracle.py` (inside the 65 passed); `d8e36d0c` |
| m3 | `ops/statement.py:48-49` still hard-codes `done` and `draft`; `ops/where_used.py:125` compares; unused defaults `"draft"` in `fixes.set_status` and `text.set_status_cmd`; the doc says only "not among the three" | **closed by WP5c-F4** (merge `7f5434fb`; 01:44 row): `ops/statement.py`, `ops/where_used.py` and the two defaults follow the process instance now (R-9). What is left is in the R-26 table |
| m4 | the fix-text scan listed the renamed `through_draft`; `around_lock` and `lock_steps` unscanned | done: `FIX_TEXT_PLACES["noedges.py"] = ["around_lock", "lock_steps", "uncoded"]` and `test_fix_text_scan_fails_on_a_status_literal_seeded_in_a_helper` (red on a `(draft)` literal in `around_lock`) |

Also in the notes: O-26 and O-31 (R-26 table); SCAT-END-NOPAGE wording was not triggered in the reviewer's byte comparison (`ends.py:177` gates on `by_status` only; no status wording); the U13 follow-up under R-30; the U9 follow-up (RR-67 and the aggregation half of RR-60), owed after U3, was done by U9b (`290ded32`); the U2 note-in-key reorder question is for the WP5d review.

**(e) Baseline history for WP5c.** See "Baseline note".

**Two observations on records (not edited: not this unit's files).** `WP5c-decisions.md` has rows whose times are out of order or later than the commits that record them: "Mon 21 Dec 2026, 23:48" (the U10 contract calls, commit `e8007292` dated Sun 20 Dec 23:48) and "Mon 21 Dec 2026, 00:20" listed before 00:17 and 00:50. `board.md` has no rows for U9 as accepted, U10 or U11 and still shows WP5c-U6 as `active`, rebasing; U6 merged at `8958f406`. For the PM.

## Baseline note

`baselines/scat-tools.md` as it stands on `dev` (`f79a7812`, merged into this branch): `Passed: 5749`, `Skipped: 26`, `Total: 5775`, `Environment-skips: 7`, `Failed: 0`. The first version of this file recorded 5748, 26 and 5774. The collected count at this tree is 5775 (command and output under R-23: `5775 tests collected in 3.20s` on this tree; it equals `Total:`). Of the +1 since, which is WP5c's and which is not:

| Dated line | Commit | File that caused it | Passed | Total | WP5c's? |
|---|---|---|---|---|---|
| Sun 20 Dec 2026, WP5c-U4 | `a0e11f3c` (U4) | `scat_tools/coupling.py` | 5746 to 5747 | 5772 to 5773 | yes |
| Sun 20 Dec 2026, WP5c-U10 | `726a0da2` (U10) | `scat_tools/pairing.py` | 5747 to 5748 | 5773 to 5774 | yes |
| Mon 21 Dec 2026, WP5d-U7 | `11cd0cfb` (WP5d-U7) | `scat_tools/records.py` | 5748 to 5749 | 5774 to 5775 | **no**: WP5d's file, SCAT's adapter to the records base |

So WP5c contributed two guard cases (`coupling.py` +1, `pairing.py` +1: the rule of `WP5a-decisions.md`, 14:12, a new file of a suffix in `SUFFIXES` under `packages/scat-tools/src/scat_tools/`); the third, `records.py`, is WP5d-U7's. Checked on the merged tree: `git diff --name-status 770df442 HEAD -- packages/scat-tools/src | grep '^A'` lists four added files, `coupling.ini`, `coupling.py`, `pairing.py`, `records.py`; `coupling.ini` has a suffix that is not scanned and adds no case. WP5c-U14, WP5c-F4, WP5c-U15, WP5c-F5 and WP5c-U16 add no file under `scat_tools/` (F4, F5 and U14 only change existing SCAT files; F5 one code line of `pairing.py`) and no SCAT test, so none moved the baseline. Collect-only on the merged tree at `f79a7812`: `5775 tests collected in 3.25s`, still equal to `Total:`. `Skipped`, `Environment-skips` and `Failed` were unchanged by WP5c. The earlier lines (WP5a-U2 +4, WP5a-U3 +1) are not WP5c's. This review edits no baseline file (`baselines/scat-tools.md` is not this unit's).

## Glossary

One block is appended to `glossary.yaml` (28 lines with the blank line before it, under the header "WP5c: terms the base's coupling, tiers and assembly code ... uses"): **coupling declaration, ladder, tier set, waiver, ledger, hypothetical status, completeness rule, pairing bundle**, each one sentence in the file's style, with the element ids the code gives it (checked by a regular-expression count of sentence ends: 1 each). The *pairing bundle* entry says in its one sentence that the bundle is wider than the glossary's *pairing* (one process-ontology instance with one domain-ontology instance). That the name is a default and a later amendment may fold the tier set into the process ontology is in the scope's "Agent's defaults", not in the entry.

```
$ for each of the eight terms: grep -c "^<term>:" glossary.yaml          1 top-level key each
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_glossary.py
3 passed in 0.02s
$ uv run --frozen docs/contracts/check.py        (R-11 line: ok, proposed glossary additions; flagged section last; rc 0, under R-19)
```

`tests/records/test_glossary.py` is WP5d's and tests only its five terms; no test asserts the WP5c eight (`tests/coupling/test_trace.py` reads element ids, not glossary terms). The writer checked that each of the eight appears once as a top-level key and that the file parses as YAML (62 keys on the merged tree, after the WP5e block that `dev` appended; the first version said 51; the merge kept both blocks).

## Status readers (R-24, D-6)

```
$ uv run --frozen --all-packages python docs/domain-rules.py     rc 0   (output under R-24)
$ uv run --frozen --all-packages python docs/coupling-build.py --final     rc 0   (output under R-9)
```

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-30 met, each with its command output | met: the final `--full` is pasted at R-23 | 22 met, 8 met with a note, 0 not met; the notes are R-9, R-10, R-23, R-25, R-27, R-28, R-29, R-30 |
| The golden captures of U0 match at every SCAT unit; every status reader moved or listed; the F10 places each moved or listed | met | R-7, R-9, R-10; 74 readers (37 moved, 29 keep, 8 process), 9 of 9 F10 places moved; `--final` rc 0 |
| Every reason RR-26 to RR-70 except RR-23 has a passing broken-instance test; SCAT's pairing is accepted | met | R-18, R-20; all named by function name (`tests/coupling/test_trace.py`, R-25) |
| The ledger contract suite exists and the in-memory ledger passes it; WP5d's store named as the next consumer | met | R-14; WP5d's store already passes it (37) |
| `scripts/check.sh --full` is green at each unit and at the end, with the baseline counts; every changed SCAT test listed | met | the end-of-package `--full` on the `dev` tip `9508d764` is pasted at R-23 (rc 0; SCAT 5757/26/5783 equal to the baseline); the unit-level gates are cited from the board and the decisions, not rerun; the changed tests are listed (R-23) |

## What the writer could not verify

- The final `check.sh --full` and the unit-level gate logs (not run by the writer; not in the repository). CI on `dev`.
- The reviewers' own reports (not in the repository); what is cited is the decisions, the board and the PM's notes.
- Why the seeded cross-read tests took 163 s once and take 1.4 s to 29 s now (follow-up F4; they run longer since U15's added plants).
- The reviewers' per-id mutant matrix for R-25 (I ran 11 mutants of my own choosing, not the unit's), the F4 4513-record differential (the reviewer's report to the PM, not a repository file) and the CC-7(c) coverage (WP5f).
- The clock disagreement in process note (b).

## Recommendation

The writer's reading: R-1 to R-30 are met with run evidence, eight of them with a note that is stated at the row (R-9, R-10, R-23, R-25, R-27, R-28, R-29, R-30); none is not met. R-25 is met with a note since WP5c-U14: the trace test exists and passes, 11 mutants I ran turn named tests red (and, since WP5c-U16, the two CC-5/PC-19 guards are each pinned: 2 further mutants re-run), and its module check is "at least one id"; the earlier CC-5/PC-19 limit is closed. The ACE's calls this package leaves open: O-26 and O-31; the status words left in SCAT's own text (`ops/status.py:207`, `cli.py` help, `process/readers.py:14`: left, no follow-up; ACE, 04:33 row of `WP5c-decisions.md`); the follow-ups of U12 are closed (F1, F2, F5 by U15, F4 by the ACE) or routed (m1 to WP5f). The DC-10 proposals are not adopted (WP5e-F1). The final `--full` on the `dev` tip `9508d764` is pasted at R-23 and is green. Acceptance is the ACE's act on its own independent verification, then the supervisor's by merging the milestone PR. This file does not accept the work.
