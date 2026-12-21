# WP5c: review package

| | |
|---|---|
| **Scope of work** | `work-packages/WP5c-scope-of-work.md` (R-1 to R-30, G1 to G9, D-1 to D-9) |
| **Scope approval** | Recorded in `work-packages/WP5c-decisions.md`: "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 16:15, with OD1 to OD5 decided as recommended. |
| **Work reviewed** | `dev` at `fe6e4d11` (the merge of WP5c-U10, the last unit), against the pre-package commit `770df442` (the commit the build map and the golden captures were taken at). This branch (`WP5c-U11`) equals `dev` apart from this file and one appended block in `glossary.yaml`. |
| **Written by** | The technical writer of unit WP5c-U11. Every command below was run by the writer in the worktree `byoo-wt/WP5c-U11` on Mon 21 Dec 2026, from about 01:18 to 02:00 New York (the machine clock), with `BYOO_FULL` unset except where a line says otherwise. Dot-progress rows of pytest are omitted; everything else is as printed. Nothing was repaired while writing. |
| **Not done by the writer** | `scripts/check.sh --full` (the PM's merge gate runs it; see R-23). The fresh reviewer of U11 and the ACE's independent verification come after this file. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5c-decisions.md`. This file does not accept the work. |
| **Placeholders for the PM** | Two, marked `<!-- PM: ... -->`: the final `--full` result (R-23) and the WP5e-F1 result (the bridge, in "R-26"). Both are empty on purpose. |

## Summary

30 requirements: **22 met, 7 met with a note, 1 not met.** The one not met is **R-25**: the test it names, `tests/coupling/test_trace.py`, does not exist and no commit on any branch ever held it (output below). The glossary half of R-25 is done in this unit. The seven with a note are R-9, R-10, R-23, R-27, R-28, R-29 and R-30; each note says what it is. Nothing in this table was softened to read better: where a command's own wording differs from what exists (R-1, R-14), the difference is stated at the row.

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
| R-9 | met with note | `coupling-build.py --final` rc 0; no status literal compared in `checks/`; a remainder is listed (R-26) |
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
| R-23 | met with note | `check.sh` (fast) rc 0 pasted; the `--full` half is the PM's and is pending: two placeholders; baseline count verified by collection (5774) |
| R-24 | met | status-reader table tests 29 passed; `docs/domain-rules.py` and `coupling-build.py` rc 0; token hits 206 to 113, moved 93 |
| R-25 | **not met** | `tests/coupling/test_trace.py` does not exist (WP5c-U14 in flight; the ACE re-judges R-25 after it merges, 01:43 row); glossary block appended (this unit) |
| R-26 | met | the list is in "R-26" below; none built silently; judgements left to the ACE |
| R-27 | met with note | every file read against the tables; the out-of-table edits are listed in two tables (nine rows, 14 paths, then six rows below) with their authority or the lack of one |
| R-28 | met with note | no-coupling checks 9 passed, seeded cross reads 8 passed; the probe covers two planted reads only (U12 follow-ups F1 to F5, below) |
| R-29 | met with note | static checks 15 passed; the scan misses attribute access and non-literal imports (F2) |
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
| G8 behaviour preserved, boundary held | met with note | R-23 (`--full` pending) and R-27 notes |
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
| U11 | technical writer | this file | pending the fresh reviewer |

Units merged by WP5c on `dev`: U0 to U10, U12, U13, F1 to F3, U9b (the set the brief names). The decisions file has the PM's and the ACE's calls by time; this file quotes none of them beyond what a row needs.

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
statements.py:477:    if page.fields.get("status") == "done":
statements.py:548:    if page.fields.get("status") == "done":
draw.py:104:    return node["name"] if not status or status == "done" else f"{node['name']} ({status})"
ops/where_used.py:125:    done = [p.name for p in out if p.type == NARRATIVE and p.status == "done"]
process/readers.py:22:    done = sum(r.status == "done" for r in narratives)
$ (the same with the operands in the other order: '"done" ==' and the like)       0 hits
```

The scope of this grep was **widened**: my first run covered only `checks/`, `ops/`, `mcp_server/`, `process/`, `coupling.py`, `tbox.py` and `graph.py` and missed `statements.py` and `draw.py` (found by the fresh review of this file). The command above covers every `.py` file under `packages/scat-tools/src/scat_tools/`. The build map (`docs/coupling-build.md`) has no row for `statements.py` or `draw.py`: `docs/domain-rules.py` scans only the domain files, so neither is a reader there.

MET WITH NOTE. In `checks/` no module compares a status to a name. The remainder is: the two rows `left` in the build map (O-26, O-31); the five comparisons above (none in `checks/`; `ops/`, `process/`, `statements.py` and `draw.py` are not scanned by `docs/domain-rules.py`; `packages/scat-tools/src/scat_tools/process/readers.py:22` is SCAT's file, not the base's, and the `packages/scat-tools/src/scat_tools/process/readers.py` and `ops/where_used.py` comparisons go to WP5c-F4, `WP5c-decisions.md` 01:43 row (on `dev`); the `statements.py` and `draw.py` comparisons are found late and to be added to F4); and the prose in `ops/statement.py` and `statements.py`. All are in the R-26 list for the ACE.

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
4 passed in 0.20s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/process -k independence
2 passed, 169 deselected in 0.84s
```

MET.

### R-23: SCAT's behaviour is preserved at every unit's merge and at the end

**`scripts/check.sh` (fast), run by the writer on this branch** (the tree equals `dev` at `fe6e4d11` apart from this unit's two files; run twice, the second time on the commit that holds both files, Mon 21 Dec 01:38 to 01:41; the output below is the second run, and the first gave the same counts of passed and skipped, with 295 files formatted and 4:18 wall):

```
$ ./scripts/check.sh
==> tests
collected 1487 items
================= 1407 passed, 80 skipped in 164.29s (0:02:44) =================
==> lint
All checks passed!
==> format
296 files already formatted
==> lock
Resolved 76 packages in 19ms
==> attribution
==> contracts (docs/contracts/check.py)
ok   ... (the 13 lines shown under R-19)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
check passed
./scripts/check.sh  214.98s user 135.69s system 206% cpu 2:49.76 total
EXIT 0
```

The 80 skips are the slow tests that skip unless `BYOO_FULL=1` (decision "Slow tests", 18:35), all in four files (each run by the writer with `BYOO_FULL` unset): `tests/domain/test_differential.py` 35 passed, 71 skipped; `tests/domain/test_real_loader.py` 11 passed, 5 skipped; `tests/factors/test_exact_coupling.py` 23 passed, 3 skipped; `tests/records/test_load_measurement.py` 2 passed, 1 skipped. 71 + 5 + 3 + 1 = 80. Each skip reason names `--full`.

**`scripts/check.sh --full`: not run by the writer** (the PM's merge gate runs it). What the repository records of the gates, each "run by the PM at merge", with the merge hash: U3 `6b643f76` "merged-tree `--full` green, SCAT equals baseline"; F3 `ae26a6bb` "`--full` green"; U4 `f9333f99` "`--full` green (5747/26/5773)"; U5 `f6ec253c` "`--full` green"; U10 `fe6e4d11`: the PM's note records a merged-tree `--full` failure on SCAT's residue scan, fixed before the merge (process notes, b). The gate logs themselves are not in the repository; the board lines and the decisions rows are what I could read, and I did not rerun them. I did not check CI on `dev` (the row's "CI green on `dev`").

<!-- PM: paste final --full result -->

What the writer verified without `--full`:

```
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest --collect-only -q -p no:cacheprovider | tail -1)
5774 tests collected in 3.37s
```

5774 equals `Total:` of `baselines/scat-tools.md` (5748 passed plus 26 skipped). No SCAT test is deleted or turned into a skip:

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

The root tests above are WP5b's, not SCAT's; no `packages/scat-tools/tests` file other than the first changed. MET WITH NOTE: the fast command passes and is pasted; the end-of-package `--full` output is pending (the placeholder); the unit-level gate results are cited, not rerun.

### R-24: the status-reader table stays true

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_domain_rules_docs.py tests/domain/test_status_readers.py
29 passed in 1.25s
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

```
$ uv run --frozen --all-packages pytest tests/coupling/test_trace.py
ERROR: file or directory not found: tests/coupling/test_trace.py
no tests ran in 0.00s
rc=4
$ git log --all --oneline -- tests/coupling/test_trace.py | wc -l
0
```

**NOT MET.** WP5c-U14 is in flight to write it (`WP5c-decisions.md` 01:43 row, on `dev`); the status here is as of this tree and is re-judged after U14 merges. The test the row names was never written, by any unit, on any branch. The U11 row in the unit split does not list it either (U11's files are `work-packages/WP5c-*` and `glossary.yaml`), so it fell between units. The writer may not write tests; it is for the PM and the ACE to assign.

What can be said without the test, from a scratch script (not committed, not the R-25 test): over the function names and docstrings of the WP5c test directories (`tests/{coupling,tiers,assembly,pairings,factors}` and `tests/domain/test_completeness*.py`, 363 test functions) against the 73 element ids of the row (CC-1 to CC-10, PC-19, PC-28, PC-29, DC-11, AX-7 to AX-20, RR-26 to RR-28, RR-29 to RR-70 except RR-23), read the WP5a way (`tests/process/test_trace.py`: a function name or docstring names the id, hyphen optional):

```
not named by any test function name or docstring: CC-2 CC-3 CC-4 CC-5 CC-7 CC-8 PC-19 PC-28 PC-29 AX-7 to AX-20 (23 ids)
RR ids not named by a function name: none (all RR-26 to RR-70 are named by a test function name)
counting module docstrings and ranges ("AX-8 to AX-14"): all of them except PC-28
PC-28: named in `src/byoo/tiers/tierset.py` and in no test
```

So every assembly reason is traced as the row asks; the coupling, process and AX elements are named only in module docstrings or ranges, and PC-28 in no test file at all. Whether a module docstring counts as "a test marker" is the test's author's choice; the row's "fails on a missing id" cannot be shown without the test.

The glossary half of R-25 is done in this unit (below, "Glossary"). The module-docstring half, read by a second scratch script over the 18 modules of `src/byoo/{coupling,tiers,assembly}/` and `domain/completeness.py`: 15 name element ids in their docstring (for example `tiers/tierset.py` PC-28, `tiers/waiver.py` PC-29 and CC-10, `domain/completeness.py` DC-11, RR-45, RR-46, `assembly/pair.py` 14 ids); three name none, `coupling/__init__.py`, `tiers/ledger.py` and `tiers/memory.py`; `assembly/__init__.py` names CC-1 only. That also falls short of the row's "each new module states in its docstring the elements it holds".

### R-26: needs found outside these goals

See "R-26: the list" below. MET.

### R-27: the blast radius holds

Method: `git log --no-merges --name-only 770df442..HEAD --grep='^WP5c'` gives 108 distinct paths touched by WP5c commits (file kept in the scratch directory, not committed). Every path was read against the tables of the scope.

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

Reconciling the earlier count: this file first said "seven out-of-table edits"; that was a miscount (the table had nine rows). U6's `ops/edges.py`, `ops/status.py` and `docs/rule-form/*` are accepted by the ACE (`WP5c-decisions.md` 01:43 row, on `dev`).
**Shared-file hunks.** `registry.py`: U4 `f7d7a36f` (9 hunks, 17 insertions, 90 deletions: the status-behaviour parse removed, OD1(a)) and U7 `0048374e` (5 hunks, 9 insertions, 2 deletions: the completeness hunks, accepted 17:13). `src/byoo/domain/__init__.py`: U4, 4 deletions (`StatusBehaviour` exports). `baselines/scat-tools.md`: U4 `a0e11f3c` and U10 `726a0da2`. `pyproject.toml`, `uv.lock`: no WP5c commit. `glossary.yaml`: one appended block, by this unit. `board.md`, `INDEX.md`: none by a WP5c unit. `checks/rules.ini`: U4 only (the `status_*` keys removed; `tier = warning` to `error` for 11 graded rules, accepted 19:25 and 19:55). `checks/problem.py`: U4 only. `docs/domain-rules.*`: U4 to U6. WP5d's and WP5e's own files (`src/byoo/records/**`, `docs/rule-form/` aside): untouched by WP5c commits. Of WP5a-U6's files, `src/byoo/process/assembly.py` is the only one touched (above); `scripts/check_vocabulary.py`, `tests/process/test_assemble*`, `tests/process/test_trace.py` are not in the list.

MET WITH NOTE: the note is the two tables of rows outside the scope's tables. Rows with a decisions row or an ACE acceptance: ontology-sources, `conform.py`, `domain/__init__.py`, `process/assembly.py`, `byoo/__init__.py`, the contracts, `check.sh` and its test, and U6's `ops/` and `docs/rule-form` edits (01:43 row). Rows with no decisions row of their own, which follow from accepted unit work: `tests/test_import_alone.py`, the `tests/domain` changes, the two `scat.ttl` hunks and the `tbox.py` import. `driver-log.md` is the PM's record file, which the table said WP5c would not touch.

### R-28: mission R-11, no coupling

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k no_coupling
9 passed, 49 deselected in 0.54s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k seeded_cross_read
8 passed, 50 deselected in 1.41s
```

MET WITH NOTE. The tests do what the row says. The note is the U12 review's follow-up F1 (process notes, d): the seeded probe plants two cross reads (a domain rule reading a status; a process check reading a record). It does not plant reads in `completeness.check_coverage`, in `conform()`, nor in the process-side `StatusGate.guard`, `DetectRegistry`, `GuardRegistry` or `check_process`. The files under `tests/factors/` were not changed by any commit since U12's merge except U13's and U6's (`git log 926e781c..HEAD -- tests/factors/{factors_static,factors_probe,test_static_imports,test_no_coupling,test_seeded_cross_read}.py` is empty).

### R-29: mission R-11, static

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k static
15 passed, 43 deselected in 0.87s
```

and `tests/process -k independence` under R-22. MET WITH NOTE: follow-up F2 (the scan misses `import byoo; byoo.process.X`, `from byoo import *` and a non-literal `import_module`) is unchanged.

### R-30: mission R-11, with a coupling

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k exact_coupling
23 passed, 3 skipped, 32 deselected in 2.81s
SKIPPED [1] tests/factors/test_exact_coupling.py:439: slow (about 74 s): runs under scripts/check.sh --full, BYOO_FULL=1
SKIPPED [1] tests/factors/test_exact_coupling.py:453: slow (about 74 s): runs under scripts/check.sh --full, BYOO_FULL=1
SKIPPED [1] tests/factors/test_exact_coupling.py:464: slow (about 74 s): runs under scripts/check.sh --full, BYOO_FULL=1

$ BYOO_FULL=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/factors -k exact_coupling
26 passed, 32 deselected in 60.04s (0:01:00)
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
| D-8 | met with note | `WP5c-decisions.md`, this file; the changed-test list (R-23), the left-in-SCAT list (R-26), the glossary block; the status-reader rows follow (R-24). R-25's test is absent |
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

**The bridge.** Eleven of SCAT's 31 rules reach assembly under closed bridge kinds (`byoo.assembly.domain.BRIDGE_EXCEPTIONS = ('written-form', 'configuration', 'exception')`), each with its `rules.ini` reason shown in the outcome; the other 20 under their own DC-10 or DC-11 kind (reconciled by id, 00:30 row):

| Bridge kind | Rules | Count |
|---|---|---|
| written-form | SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT | 5 |
| configuration | SCAT-MODE-CONFIG, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE | 3 |
| exception | SCAT-BROADER, SCAT-CAP, SCAT-NARRATIVE-PARTS | 3 |

WP5e-F1 (in flight in parallel, not on `dev`) maps each of these 11 to a DC-10 or DC-11 kind where one fits. Where none fits (acyclicity, a vault-wide count bound, connectedness of one record's telling, configuration relays) the rule stays declared and the ACE receives a named list with a proposal; a change to DC-10 is a contract change the ACE decides (00:17 and 00:50 rows).

<!-- PM: WP5e-F1 result -->

**SCAT rules and places that cannot move without changing their text, or have not moved.** Stated as found in the tree, each with its honest status. The judgement is the ACE's.

| Place | What it is | Status and the reason on record |
|---|---|---|
| O-26 `checks/noedges.py:138` | the message of SCAT-NOEDGES ("the narrative is `done` and tells no edge: ...") | `left`. Reason in the build map: not a fix text (which is what R-10 names), and the rule has no ladder to declare wording per rung of; emitted byte for byte. The U6 reviewer: honest but weaker than R-10's wording; it could move |
| O-31 `checks/vaultwide.py:25` | `MODE_CHOICES`, the text of a vault attribution-mode choice, which says `done` | `left`. Reason in the build map: it is about the vault's attribution mode, not a coupling; emitted byte for byte. The U6 reviewer: it could move |
| `ops/statement.py:48-49` | a refusal that names `draft` and `done` in prose ("the coder sets it to `draft` first and to `done` again after") | **WP5c-F4 (in flight).** Untouched by U6, which moved the same remedy in `ops/edges.py`. The only reason on record was that it is "not among the three" (build map, flag 5): a statement, not a reason it cannot move |
| `ops/where_used.py:125` | `p.status == "done"`, a comparison | **WP5c-F4 (in flight).** `ops/` is not scanned by `docs/domain-rules.py`; no row and no reason on record |
| `checks/fixes.py:17`, `checks/text.py:94` | `set_status(...)` and `set_status_cmd(...)` keep an unused default status `"draft"` | **WP5c-F4 (in flight)** (U6 follow-up m3) |
| `packages/scat-tools/src/scat_tools/process/readers.py:22` | `r.status == "done"`, a comparison in SCAT's process instance reader (SCAT's file, not the base's) | **WP5c-F4 (in flight)**, `WP5c-decisions.md` 01:43 row. Found by the writer's first grep; in no earlier WP5c record |
| `statements.py:477` and `:548` | `page.fields.get("status") == "done"` in two statement operations; the refusals say "the narrative is `done`; set it to `draft` first, then to `done` again: that is the coder's step" (line 479) and "the narrative is `done`; changing it is the coder's step" (line 551) | **found late; to be added to F4.** Found by the fresh review of this file, outside the first grep's scope. No build-map row, no reason on record |
| `draw.py:104` | `status == "done"` in `_label`: a node's label omits the status when it is `done` | **found late; to be added to F4.** A label, not a refusal text; no build-map row, no reason on record |
| `mcp_server/prompts.py` (14 places, 19 hits) | role voice that names `stub` and `done` | listed `process` in the build map; WP5a's, not carved |

The `keep` rows of the build map (29 readers and 19 other-hit rows) are calls and names that hold no status literal and no law, or guide prose (O-33 to O-35 among them); each has its reason in `docs/coupling-build.md`.

**Other items in flight for the ACE:** the DC-10 proposals come with WP5e-F1 (above); the follow-ups of process notes (d). PC-27 is a signature element and sits under "signatures" in WP5f: no change to that row.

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

U12 review (the PM's notes):

| ID | Follow-up | Status as found |
|---|---|---|
| F1 | the probe misses planted status reads in `completeness.check_coverage` and `conform()`, and process-side `StatusGate.guard`, `DetectRegistry`, `GuardRegistry`, `check_process` | not done; `tests/factors` probe and seeded files unchanged since U12's merge. Dispositioned by the ACE (`WP5c-decisions.md` 01:44 row, on `dev`): unit **WP5c-U15** (`tests/factors` only; in flight) closes F1, F2 and F5 before WP5c acceptance; a real status read found by the stronger probe comes to the ACE as a finding |
| F2 | the static scan misses `import byoo; byoo.process.X`, `from byoo import *`, non-literal `import_module` (an `ast.Attribute` scan to add) | not done; `factors_static.py` unchanged. WP5c-U15 (in flight) |
| F3 | `byoo/__init__.py` did `from byoo import process`, so `byoo.domain` could not be imported alone | done in U10: `77ab98d0` (lazy `__getattr__`), tests in `tests/test_import_alone.py` (3 passed in the fast tier); ACE accepted (23:55 row, call 4) |
| F4 | `seeded_cross_read` tests took 163 s | **closed as not reproducing** (ACE, 01:44 row): `-k seeded_cross_read` is `8 passed in 1.41s` (R-28) against 163 s before; the fresh reviewer got 1.4 to 3 s. Not investigated why |
| F5 | the sample listing prints only under `-s` | not done; `test_no_coupling.py:12` still says "(`pytest -s`)". WP5c-U15 (in flight) |

U6 review (PM's notes; minor):

| ID | Follow-up | Status as found |
|---|---|---|
| m1 | `coupling.reopened()` needs every lock clear (conservative for per-action lifecycles) and is `@cache`d | unchanged (`coupling.py:303-304`); the docstring states the "none of the actions locked" rule. Goes to WP5f, with this note (ACE, 01:44 row): `reopened()` is conservative for per-action lifecycles, and cached |
| m2 | reordering the status lines in the words-*-status sections accepted silently; a missing `[steps]` form raised `KeyError` at use | done before the merge: `test_fix_text_status_words_in_the_wrong_order_are_refused_at_load` and `test_fix_text_a_missing_steps_form_is_refused_at_load` exist in `tests/coupling/test_scat_oracle.py` (inside the 65 passed); `d8e36d0c` |
| m3 | `ops/statement.py:48-49` still hard-codes `done` and `draft`; `ops/where_used.py:125` compares; unused defaults `"draft"` in `fixes.set_status` and `text.set_status_cmd`; the doc says only "not among the three" | not done; **closed by WP5c-F4 (in flight)** (01:44 row). The R-26 table lists the places |
| m4 | the fix-text scan listed the renamed `through_draft`; `around_lock` and `lock_steps` unscanned | done: `FIX_TEXT_PLACES["noedges.py"] = ["around_lock", "lock_steps", "uncoded"]` and `test_fix_text_scan_fails_on_a_status_literal_seeded_in_a_helper` (red on a `(draft)` literal in `around_lock`) |

Also in the notes: O-26 and O-31 (R-26 table); SCAT-END-NOPAGE wording was not triggered in the reviewer's byte comparison (`ends.py:177` gates on `by_status` only; no status wording); the U13 follow-up under R-30; the U9 follow-up (RR-67 and the aggregation half of RR-60), owed after U3, was done by U9b (`290ded32`); the U2 note-in-key reorder question is for the WP5d review.

**(e) Baseline history for WP5c.** See "Baseline note".

**Two observations on records (not edited: not this unit's files).** `WP5c-decisions.md` has rows whose times are out of order or later than the commits that record them: "Mon 21 Dec 2026, 23:48" (the U10 contract calls, commit `e8007292` dated Sun 20 Dec 23:48) and "Mon 21 Dec 2026, 00:20" listed before 00:17 and 00:50. `board.md` has no rows for U9 as accepted, U10 or U11 and still shows WP5c-U6 as `active`, rebasing; U6 merged at `8958f406`. For the PM.

## Baseline note

`baselines/scat-tools.md` as it stands on `dev`: `Passed: 5748`, `Skipped: 26`, `Total: 5774`, `Environment-skips: 7`, `Failed: 0`. The collected count at this tree is 5774 (R-23). Two WP5c files raised it, each by one guard case (the rule of `WP5a-decisions.md`, 14:12: a new file of a suffix in `SUFFIXES` under `packages/scat-tools/src/scat_tools/`):

| Dated line | Commit | File that caused it | Passed | Total |
|---|---|---|---|---|
| Sun 20 Dec 2026, WP5c-U4 | `a0e11f3c` (U4) | `scat_tools/coupling.py` | 5746 to 5747 | 5772 to 5773 |
| Sun 20 Dec 2026, WP5c-U10 | `726a0da2` (U10) | `scat_tools/pairing.py` | 5747 to 5748 | 5773 to 5774 |

`coupling.ini` is the third new file under `scat_tools/` (WP5c adds exactly three: `coupling.py`, `coupling.ini`, `pairing.py`, from `git diff --name-status 770df442 HEAD`); its suffix `.ini` is not scanned and adds no case. `Skipped`, `Environment-skips` and `Failed` were unchanged by WP5c. The earlier lines (WP5a-U2 +4, WP5a-U3 +1) are not WP5c's. This review edits no baseline file (`baselines/scat-tools.md` is not this unit's).

## Glossary

One block is appended to `glossary.yaml` (28 lines with the blank line before it, under the header "WP5c: terms the base's coupling, tiers and assembly code ... uses"): **coupling declaration, ladder, tier set, waiver, ledger, hypothetical status, completeness rule, pairing bundle**, each one sentence in the file's style, with the element ids the code gives it (checked by a regular-expression count of sentence ends: 1 each). The *pairing bundle* entry says in its one sentence that the bundle is wider than the glossary's *pairing* (one process-ontology instance with one domain-ontology instance). That the name is a default and a later amendment may fold the tier set into the process ontology is in the scope's "Agent's defaults", not in the entry.

```
$ for each of the eight terms: grep -c "^<term>:" glossary.yaml          1 top-level key each
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_glossary.py
3 passed in 0.01s
$ uv run --frozen docs/contracts/check.py        (R-11 line: ok, proposed glossary additions; flagged section last; rc 0, under R-19)
```

`tests/records/test_glossary.py` is WP5d's and tests only its five terms; no test asserts the WP5c eight (R-25's missing test would). The writer checked that each of the eight appears once as a top-level key and that the file parses as YAML (51 keys).

## Status readers (R-24, D-6)

```
$ uv run --frozen --all-packages python docs/domain-rules.py     rc 0   (output under R-24)
$ uv run --frozen --all-packages python docs/coupling-build.py --final     rc 0   (output under R-9)
```

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-30 met, each with its command output | not yet | 22 met, 7 met with a note, 1 not met (R-25) |
| The golden captures of U0 match at every SCAT unit; every status reader moved or listed; the F10 places each moved or listed | met | R-7, R-9, R-10; 74 readers (37 moved, 29 keep, 8 process), 9 of 9 F10 places moved; `--final` rc 0 |
| Every reason RR-26 to RR-70 except RR-23 has a passing broken-instance test; SCAT's pairing is accepted | met | R-18, R-20; all named by function name (R-25 probe) |
| The ledger contract suite exists and the in-memory ledger passes it; WP5d's store named as the next consumer | met | R-14; WP5d's store already passes it (37) |
| `scripts/check.sh --full` is green at each unit and at the end, with the baseline counts; every changed SCAT test listed | pending | the end-of-package `--full` is the PM's (placeholder); the changed tests are listed (R-23) |

## What the writer could not verify

- The final `check.sh --full` and the unit-level gate logs (not run by the writer; not in the repository). CI on `dev`.
- The reviewers' own reports (not in the repository); what is cited is the decisions, the board and the PM's notes.
- Why the seeded cross-read tests now take 1.4 s and not 163 s (follow-up F4).
- The clock disagreement in process note (b).
- The result of WP5e-F1 (a placeholder).

## Recommendation

The writer's reading: R-1 to R-24, R-26 and R-28 to R-30 are met with run evidence (seven of them with a note that is stated at the row); **R-25 is not met** and needs a small unit to write `tests/coupling/test_trace.py` (the WP5a pattern, `tests/process/test_trace.py`), which would also decide whether a module docstring counts and would name PC-28 in a test. The ACE's calls this package leaves open: O-26 and O-31; the `ops/` and `process/` remainder of R-26; the U12 follow-ups F1, F2 and F5; the DC-10 proposals from WP5e-F1. Acceptance is the ACE's act on its own independent verification, then the supervisor's by merging the milestone PR. This file does not accept the work.
