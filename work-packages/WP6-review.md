# WP6: review package

| | |
|---|---|
| **Scope of work** | `work-packages/WP6-scope-of-work.md` (G1 to G7, D-1 to D-8, R-1 to R-15), approved by the ACE under the mandate, Mon 21 Dec 2026, 15:12 (`WP6-decisions.md`) |
| **Work reviewed** | WP6 as merged to `dev` at `2c9e1cd2`: U0 (`813b7a2c`), U2 (`3d9f2420`), U1 (`1489d0ba`), U3 on the branch `WP6-U1b` (`7f1a3dff`), U5 (`f4448091`), U5b (`2c3cd559`) and U4 (`d123fa71`). The package is `git diff a3384668..2c9e1cd2` over WP6's paths |
| **Base reference** | `a3384668`, the `dev` commit at which WP6-U0 branched (the merge of the approved scope; scope, "Precondition"). The `dev` commit just before U0 merged is `7efbe239`. Both diffs below were run and both are empty. No outcome (ii) was recorded, so the reference never moved |
| **Written by** | The test engineer of WP6-U6, in the worktree `byoo-wt/WP6-U6` (branch `WP6-U6` from `2c9e1cd2`), Tue 22 Dec 2026 from about 00:10 to 00:45 New York (machine clock), `BYOO_FULL` unset, at a load average of 12 to 16 from other sessions. Every command below was run by the writer unless it says otherwise. Nothing of another unit was repaired |
| **Not done by the writer** | `scripts/check.sh --full`: the PM runs the final gate on the merged tree. The ACE's own verification comes after this file |
| **Confidential repository** | `dsg-ant-private`: none opened by this review |
| **Acceptance** | The ACE's, quoted in `WP6-decisions.md`, then the supervisor's by merging the M3 milestone PR. This file makes no acceptance claim |

**R-16 and R-17.** The brief for this unit asked for R-1 to R-17. WP6's scope has **R-1 to R-15 only** (R-16 and R-17 are in WP5d, WP5e, WP5a, WP6d and other scopes, not here). Nothing is reported for them.

## Summary

| Item | Reading | One line |
|---|---|---|
| R-1 | **partly** (the final gate is pending) | SCAT and baselines: empty diff from the base reference. Per-unit `--full` gates as the board records them, except **U5b, merged on a fast check only**, and no `--full` has yet run on a tree holding U5b. Root tests changed: listed below, one change not listed before this file |
| R-2 | met | `git diff --stat a3384668..HEAD -- src/byoo` empty (also from `7efbe239`); the needs list below |
| R-3 | met | `test_domain_entry.py` 51 passed; `docs/contracts/check.py` 13 of 13 ok, rc 0 |
| R-4 | met | `test_alignment.py` 11 passed; `alignment.tsv` 101 rows (49 carried, 34 mapped, 18 not carried) |
| R-5 | met | `test_oracle.py` 75 passed: equal on both cases, every allowed difference seeded and named |
| R-6 | met | `test_process_entry.py` 17 passed |
| R-7 | met | `test_shapes.py` 26 passed, 0 skipped; U2's merge touches no file under `src/byoo/` |
| R-8 | met | `test_attributes.py` 4 passed |
| R-9 | met | `test_assembly.py` 18 passed, one test per RR, named by it |
| R-10 | met | `test_cases.py` 52 passed |
| R-11 | met | `test_readings.py` 11 passed |
| R-12 | met, with a note | `tests/ant/test_locality_ant.py` 75 passed (the file is named `test_locality_ant.py`, not the scope's `test_locality.py`); need N-15 |
| R-13 | met | `check_vocabulary.py` rc 0 (173 terms); `test_check_vocabulary.py` 108 passed; the dropped-escape mutant is killed (5 cases red) |
| R-14 | **partly** | `test_provenance.py` 10 passed, 0 skipped (the clone is present); the clone's status now is empty and it has no `.venv`; **the "before" status is in no record**, so the before-and-after paste the requirement asks for cannot be made |
| R-15 | met, with notes | per-merge file lists read against the unit table; five out-of-table paths, all additions apart from one changed line, listed below. U1b is named in the ACE's rows of 23:09 and 23:22 (merge conditions); no ACE row approved U3 editing U1's files, or added U5b, until the "Record gaps closed" row of Tue 22 Dec 2026, 00:34, which records and accepts both |

## The commands

| Command | Result |
|---|---|
| `./scripts/check.sh` (fast tier, log at `/private/tmp/claude-501/s/028331487638/scratchpad/wp6-u6/check.log`) | see "Final check" |
| `uv run --frozen --all-packages pytest tests/ant tests/mechanics -q -rs` | **438 passed, 0 skipped**, rc 0, in 20 s. By directory: `tests/ant` 324, `tests/mechanics` **114** (`test_shapes.py` 26, `test_scat_equality.py` 19, `test_scat_instance_trial.py` 69). The brief's "114 passed" is the count of `tests/mechanics` alone |
| `tests/ant` by file (collected, all passed) | alignment 11, assembly 18, attributes 4, cases 52, domain_entry 51, locality_ant 75, oracle 75, process_entry 17, provenance 10, readings 11 |
| `git diff --stat a3384668..HEAD -- src/byoo packages/scat-tools baselines` | empty |
| `git diff --stat 7efbe239..HEAD -- src/byoo packages/scat-tools baselines` | empty |
| `uv run --frozen python docs/contracts/check.py` | 13 ok lines, rc 0 |
| `uv run --frozen --all-packages python scripts/check_vocabulary.py` | "no SCAT, ANT or agentic word ... (173 terms)"; "imports: none forbidden"; rc 0. Also rc 0 after the glossary block |
| `uv run --frozen --all-packages pytest tests/test_check_vocabulary.py` | 108 collected; passed in the targeted and the fast runs |
| `uv run --frozen --all-packages pytest tests/records/test_glossary.py` (after the glossary block) | 3 passed |
| The clone, read from outside: `git -C <clone> status --porcelain`, `git -C <clone> rev-parse --short HEAD`, `ls -a <clone>` | 0 lines; `d71b34e`; no `.venv`. These are read-only git commands pointed at the clone with `-C` from the worktree; no other command touched it. Stated so the ACE can judge them against "no command is run inside the clone" |

## Numbers checked against the data

Each number the records state was recomputed from the code (a scratch script outside the repository, run with `uv run --frozen --all-packages`):

| Number in the records | Where | Recomputed |
|---|---|---|
| hotel-keys 30 records, 0 hard, 3 soft (`ANT-PROGRAM-CARRIED` x2, `ANT-TRANSLATION-ANCHORED` x1) | `cases.md` | 30 records; `tier-2` 3; rules `ANT-PROGRAM-CARRIED`, `ANT-TRANSLATION-ANCHORED` |
| koi 54 records, 0 hard, 2 soft | `cases.md` | 54; `tier-2` 2; `ANT-TRANSLATION-ANCHORED` |
| retired words 25 = 13 + 12 | `vocabulary.md` | `git show a3384668:scripts/ant_terms.txt`: 25 words; `RETIRED` literal 25; `vocabulary.EXTRAS` 12 |
| vocabulary 173 terms | the script's output | 173 (ANT 96: record type 34, field 26, value 12, extra 12, role 4, action 4, tier 3, attachment 1) |
| alignment 101 rows | board, U1 row | 101 (49 carried, 34 mapped, 18 not carried) |
| WP6f candidate needs SN-1 to SN-16 | the brief | **SN-1 to SN-14** in `docs/surface/needs.md` on `dev` at `2c9e1cd2`; no SN-15 or SN-16 exists yet |
| rules 11 record, 7 neighbourhood 1, no global | `cases.md`, "Locality" | 18 rules in the table, as stated; R-12's test passes on them |

No contradiction between records was found in these numbers. The two stale numbers were in the brief, not in the records.

## Requirement by requirement

### R-1: regression oracle (partly)

- `git diff --stat a3384668..HEAD -- packages/scat-tools baselines`: empty. No SCAT test was deleted, changed or skipped.
- The `--full` gates, as `board.md` records them: U0 "gate OK (SCAT 5757/26/5783)", U1 "gate OK (SCAT 5757/26/5783)", U2 "gate OK", U3 "merged on gate OK", U4 "--full gate OK (base 990b7547)", U5 "gate OK on an older base, accepted for this case" (ACE 23:22), **U5b "reviewer PASS ... and a fast check"**. U4's gate base `990b7547` is before U5b's merge (`2c3cd559`), so no `--full` has run on a tree that holds U5b's change to `scripts/check_vocabulary.py`. The fast tier run here covers it except for slow tests; the PM's final `--full` closes it. The writer did not re-run the per-unit gates.
- **Changed root tests** (`git diff --name-status a3384668..HEAD -- tests/`, outside the new `tests/ant/`: two files):

| Test | Unit | Change | Listed with its reason? |
|---|---|---|---|
| `tests/mechanics/shapes/light.py` | U2 | the sketch replaced by the entry (R-7); one beat's written type `candidate` to `Actant` | yes, `docs/ant/process.md`, "Changed tests" |
| `tests/test_check_vocabulary.py::test_the_ant_terms_come_from_the_listed_file`, renamed `..._come_from_the_entry` | U5 | the data source, forced by R-13 | yes, `docs/ant/vocabulary.md`, "Changed tests" |
| `tests/test_check_vocabulary.py::test_a_planted_extra_from_the_entry_in_a_scratch_base_is_caught_and_named` | U5b (`ece36916`) | `assert len(hit) == 1 and "ANT extra" in hit[0]` became `assert len(hit) == len(twins) and all("ANT extra" in x for x in hit)`: once the pattern was right, a planted `ant-rdf` is named once for each spelling the entry lists (`ant-rdf`, `ant_rdf`) | **no, until this file.** The test was U5's (added in WP6), not a pre-WP6 test. The new assertion is exact (it counts the spellings), not looser. Proposed owner of the record: the PM, in `vocabulary.md`'s table, or accepted as listed here |

- New tests under `tests/ant/` were added, and `tests/ant/test_domain_entry.py` gained 19 lines from U3 (additions only, the N-11 test).

### R-2: the base is unchanged (met)

`git diff --stat a3384668..HEAD -- src/byoo` and `git diff --stat 7efbe239..HEAD -- src/byoo`: both empty. No per-unit merge lists a path under `src/byoo/` (the lists are under R-15). Every need is in "The needs table" below, each re-checked against `src/byoo` at `2c9e1cd2`. Outcomes are the ACE's to record. When this file was first written (`ef589f01`), no need had one. The ACE's row of Tue 22 Dec 2026, 00:34 ("The needs table decided") now gives each of the 17 an outcome, as "good enough" requires.

### R-3: ANT's domain in the domain contract (met)

`tests/ant/test_domain_entry.py`: 51 passed. It holds check 2's acceptance and each listed element (types and identity, fields and value sets including `hasStatus` and the roles, the characterization's typed references with roles and cardinality, edge types with end pairs, the two dimensions, the shareable actant, constraints with kind, tier, sense and locality, the cross-reference completeness rules, name and version, nothing of DC-13). `docs/contracts/check.py`: rc 0. Name and version sit beside the declaration, not in it (N-6). The DC-14 row of `assembly-checks.md` says so.

### R-4: the alignment covers ant-rdf (met)

`tests/ant/test_alignment.py`: 11 passed (`test_every_core_term_has_one_row_of_its_kind`, `test_every_shape_of_the_three_files_has_one_row`, `test_every_term_the_cases_use_is_carried_or_mapped`, `test_no_row_names_a_term_ant_rdf_does_not_have` and others). `alignment.md` was read: the table's columns, what changed, and AD-1 to AD-6.

### R-5: findings agree with ant-rdf's own checks (met)

`tests/ant/test_oracle.py`: 75 passed. `test_the_oracle_is_equal_on_each_case` (no allowed difference occurs on the worked cases); `test_ant_rdf_side_reads_the_unmodified_shapes`; every rule has a seed and fires on it with the oracle equal; every allowed difference occurs on its seed and is named; four mutants of the comparison are seen. pySHACL runs from byoo's lock with `advanced=False`, and no command runs in the clone.

### R-6: the light process in the process contract (met)

`tests/ant/test_process_entry.py`: 17 passed (check 1 accepts; every writing action declares its types, with `waive` the declared ledger-only exception; the declarations equal the tables of `process.md`).

### R-7: the fixture is replaced (met)

`tests/mechanics/test_shapes.py`: 26 passed, 0 skipped. `git diff --name-only 3d9f2420^1 3d9f2420` lists no `src/byoo/` path. The changed beat is listed in `process.md`.

### R-8: the when-and-why attributes, provisionally (met)

`tests/ant/test_attributes.py`: 4 passed. No assembly refusal is built.

### R-9: assembly accepts the pairing and refuses broken instances (met)

`tests/ant/test_assembly.py`: 18 passed. Accepted with check 3 run and no coupling. Refused: RR-77 and RR-23 (check 1); RR-47, RR-39, RR-40 twice (check 2); RR-54, RR-55, RR-50 (check 3). Every broken copy of the default set of R-9 is present. RR-50 is added, and `test_the_entry_is_unchanged_by_the_broken_copies` holds the entry.

### R-10: the worked cases run through the step (met)

`tests/ant/test_cases.py`: 52 passed, on both cases and both ports. The beats 1 to 7 of `cases.md` are tests `test_1_...` to `test_7_...`. `test_the_trajectory_lands_once_and_every_refusal_leaves_the_hashes` hashes the state and the trajectory with X_P around each refusal.

### R-11: observer-relative readings survive (met)

`tests/ant/test_readings.py`: 11 passed. koi: shared actants are one record with equal label and description; role readings differ by network and practice and are present after the trajectory; a drifted label is one tier-1 finding, and through the step it is refused. hotel-keys: the fob's three readings from two practices, and the two opposed programs, hold after the trajectory.

### R-12: locality on ANT's rules (met, with a note)

`tests/ant/test_locality_ant.py`: 75 passed. 18 rules, each with a locality (11 record, 7 neighbourhood 1, no global). Region equals whole in every comparison of `cases.md`'s table, including the 7 neighbour seeds, and each lowered locality is caught. The times are recorded with no ratio. **Note 1:** the file name differs from the scope's (as WP5f's R-12 did). **Note 2:** the equivalence holds only with the test running the five cross-reference rules over their region itself, because the base's `judge_region` does not (N-15). The test documents this, and no step judges by region today.

### R-13: vocabulary (met)

`check_vocabulary.py` rc 0 with 173 terms read from the entry. `scripts/ant_terms.txt` is deleted. A planted term in a scratch base is caught. The collisions table is pinned equal to `ANT_COLLISIONS`. Coverage did not shrink: the 25 retired words are frozen in the test (ACE 21:38).

**The dropped-escape mutant (ACE request, WP6-U5b's loose end).** In a scratch worktree (`/private/tmp/claude-501/s/028331487638/scratchpad/w6u6mut`, branch `w6u6mut` from `WP6-U6` at `2c9e1cd2`), `_word` in `scripts/check_vocabulary.py` was mutated from `... else re.escape(c) for c in term` to `... else c for c in term`. `uv run --frozen --all-packages pytest tests/test_check_vocabulary.py -q` then gave **5 failed, 103 passed** (84 s). The failures were all five cases of `test_a_term_with_a_regex_special_character_matches_only_itself`: `[frob.nicate]`, `[c++]`, `[a(b)]`, `[x[1]]` and `[f?o|o]` (the last: the unescaped pattern found `fo`). **The mutant is killed.** The edit was reverted, and the worktree and branch were removed (`git worktree list` shows none). The session's permission classifier did not block it.

### R-14: provenance (partly)

`tests/ant/test_provenance.py`: 10 passed, 0 skipped (the clone is present, so the snapshot-equals-clone tests ran). The test reads the clone's files and `.git/HEAD` and runs nothing in it. The clone, now: `status --porcelain` empty, HEAD `d71b34e`, no `.venv`. **The "before" status was never recorded** (no WP6 record or commit message holds it), so the "before and after, pasted" half of the check cannot be made. Proposed owner: the ACE, who may accept "after" alone, since the clone is at `d71b34e` and clean. **A flag:** `test_provenance.py` names the clone by an absolute path on this machine (`/Users/z/Documents/GitHub/byoo-refs/ant-rdf`) in a public repository. It skips elsewhere, so CI is unaffected.

### R-15: the blast radius holds (met, with notes)

`git diff --name-only <merge>^1 <merge>` for each merge, read against the unit table:

| Unit (merge) | Paths | Against its row |
|---|---|---|
| U0 (`813b7a2c`) | `packages/ant-entry/{pyproject.toml, src/ant_entry/__init__.py, src/ant_entry/cases/**}` (licences, manifest, notice, the hotel-keys and koi case files, `practices.ttl`, the ontology and shapes), `tests/ant/test_provenance.py`, `uv.lock` | in. `uv.lock` adds only the workspace member `ant-entry`, which depends only on `byoo` (OD1 (a), the ACE's word) |
| U2 (`3d9f2420`) | `docs/ant/process.md`, the PC-27 rows of `docs/contracts/{assembly-checks,traceability}.md`, `docs/mechanics/shapes.md`, `ant_entry/{attributes,process}.py`, `tests/ant/test_{attributes,process_entry}.py`, `tests/mechanics/shapes/light.py` | in |
| U1 (`1489d0ba`) | `docs/ant/{alignment.md, alignment.tsv, needs.md}`, the DC-14 rows, `ant_entry/domain/**`, `tests/ant/{ant_reference,test_alignment,test_domain_entry,test_oracle}.py` | in. `needs.md` is not named in U1's row, but sits in WP6's `docs/ant/` and is the amendment process's note |
| U3, branch `WP6-U1b` (`7f1a3dff`) | `docs/ant/{cases.md, needs.md}`, `ant_entry/{cases,operations,pairing}.py`, `tests/ant/test_{assembly,cases,readings}.py`, **`ant_entry/domain/__init__.py` (+6 -1) and `tests/ant/test_domain_entry.py` (+19 -0)** | **two of U1's files**: the N-11 fix, which makes the domain entry's `findings` hand `conform` a copy of the shapes, and its test. Additions only, apart from one changed line in `__init__.py`. **Also `docs/ant/needs.md` (+14 -0)**, U3's section of needs (N-10 to N-14), outside U3's row. The board records "with the N-11 fix". U1b is named in the ACE's rows of 23:09 and 23:22 as merge conditions. No ACE row approved the edit of U1's files until 00:34 ("Record gaps closed", item 1: "accepted and recorded here") |
| U5 (`f4448091`) | `docs/ant/vocabulary.md`, `ant_entry/vocabulary.py`, `scripts/ant_terms.txt` (deleted), `scripts/check_vocabulary.py`, `tests/test_check_vocabulary.py` | in. `vocabulary.py` in the entry is by the ACE's ruling of 21:38 |
| U5b (`2c3cd559`) | `scripts/check_vocabulary.py`, `tests/test_check_vocabulary.py` | U5's zone. **U5b is not in the scope's unit table.** The ACE's row of 00:34 ("Record gaps closed", item 2) records it as a unit added by the ACE's instruction |
| U4 (`d123fa71`) | `docs/ant/cases.md` (the "Locality" section, +90 -0), **`docs/ant/needs.md` (+9 -0, N-15)**, `tests/ant/test_locality_ant.py` | `needs.md` is outside U4's row (additions only, the amendment note). `rules.ini` is unchanged: every locality was found as declared |

No WP6 merge touches `src/byoo/`, `packages/scat-tools/`, `baselines/`, `pyproject.toml`, `scripts/check.sh`, `.github/` or the records the ACE and PM own. WP6's own records in this unit: `glossary.yaml` (+14 -0, append-only), `docs/ant/needs.md` (the recommendations table, additions only) and this file.

Needs found outside the goals: none that needed a mission change (outcome (iii)).

## Goals

| Goal | Reading | Evidence |
|---|---|---|
| G1 ANT's domain as an entry | met | R-3, R-5, R-12 |
| G2 the alignment | met | R-4 |
| G3 ANT's light process as an entry | met | R-6, R-7, R-8 |
| G4 the pairing, assembled and run | met | R-9 (no coupling), R-10, R-11 on koi and hotel-keys |
| G5 assembly refuses broken ANT instances | met | R-9: at least one broken copy for each of checks 1, 2 and 3 |
| G6 the base is unchanged | met | R-2 empty; 17 needs listed with recommendations, each with the ACE's outcome (00:34 row) |
| G7 behaviour is preserved | partly until the final gate | R-1: SCAT diff empty; U5b has no `--full` on record |

## Deliverables

| Deliverable | Reading | Where |
|---|---|---|
| D-1 domain entry | met | `packages/ant-entry/src/ant_entry/domain/` (`ant.ttl`, `shapes/`, `rules.ini` with 18 localities, `NAME`, `VERSION`) |
| D-2 alignment | met | `docs/ant/alignment.md`, `alignment.tsv` |
| D-3 light process entry | met | `process.py`, `attributes.py`, `tests/mechanics/shapes/light.py`, `docs/ant/process.md` |
| D-4 pairing and worked cases | met | `pairing.py`, `cases.py`, `operations.py`, `cases/` with `MANIFEST.tsv` and notices, `docs/ant/cases.md` |
| D-5 broken instances | met | `tests/ant/test_assembly.py` |
| D-6 oracle and locality record | met | `tests/ant/test_oracle.py`; `tests/ant/test_locality_ant.py` and `cases.md`, "Locality" |
| D-7 vocabulary | met | `scripts/check_vocabulary.py` reads the entry; `ant_terms.txt` deleted; `docs/ant/vocabulary.md` |
| D-8 regression evidence and records | partly | the base-diff record, the changed tests, the needs and this file are here; the glossary block is `d1fc4287`; the needs' outcomes are the ACE's 00:34 row; **the final `--full` is pending** |

## The needs table

Every candidate need raised in WP6, in one table. Each was re-checked against `src/byoo` and the contracts at `2c9e1cd2`: **all are still true**. N-11 is closed on the entry side only. The recommendation is one of: fix in WP6, route to WP6b, route to WP6f, route to WP7 (D-13), amendment candidate AC (a base or contract change), or no action. The line between the two kinds used most: **route** means a package that already holds the lever; **AC** means the need first needs an amendment record. They were proposals. The ACE decided them in its row of Tue 22 Dec 2026, 00:34 ("The needs table decided"); its outcomes are in the table after the counts, and the recommendations below are left as proposed. P-1 and P-2 are the process entry's two needs (`process.md`, "NEEDS"). Its other two rows there are met (i) with nothing further.

| Id | Need (one line) | Evidence, re-checked at `2c9e1cd2` | Blocks / the entry's workaround | Recommendation, with reason |
|---|---|---|---|---|
| N-1 | DC-10 says the base checks reference cardinality, edge ends and identity across scopes; the base has no checker for them | `byoo.domain.registry.CHECKERS` holds field-presence, value-in-set, reference-resolves, identity-unique and the completeness families; `run` raises for a kind with none (`registry.py:428-459`) | none: the rules run through `conform` (OD7 (a)) | **AC**: a contract-to-base gap the ACE already named (OD7). The cheaper form is correcting DC-10 to name the conform route; the owner is WP6b or WP7, as OD7 says |
| N-2 | no record carries a scope value | `TypeDecl.scopes` declares dimensions; the step's records and `Record` carry none | none in WP6 (single-graph practice, default 8); blocks per-scope judging and WP6f's scoped read (SN-12) | **route to WP6b**: the registries and a second scoped user (the surface) meet it there first |
| N-3 | a dimension's members cannot be records of a type | `DomainDeclaration.dimensions: Mapping[str, tuple[str, ...]]` (`assembly/domain.py:109`) | dimensions declared with no members; no rule names one | **route to WP7 (D-13)**: no entry needs it, and it follows N-2 |
| N-4 | one type per record, no inheritance | DC-1; the loader's record has one type | flattened; AD-4; the two bare role shapes not carried | **no action**: ant-rdf validates direct types only, so no finding changes (R-5 equal) |
| N-5 | a reference names one target type, where DC-4 says one or more | `FieldDecl.target` holds one optional type name; so does the loader's `target_type` | the range class is the target; findings unchanged | **route to WP7 (D-13)**: no finding depends on it |
| N-6 | the domain declaration has no name or version (DC-14) | `DomainDeclaration` has neither | `NAME`, `VERSION` exported beside it | **route to WP6b**: entry versions are WP6b's, and WP6f's SN-7 extends it to the process ontology |
| N-7 | the Tier-3 lint judges the ontology's documentation, not records | check 2 has no such reason | not carried; the oracle does not need it | **route to WP7 (D-13)**: a new check-2 reason with one user |
| N-8 | an edge type has no symmetry slot (DC-6 lists it) | `EdgeTypeDecl` has no `symmetric` field (`loader.py:66-80`) | shapes list both directions, as ant-rdf's do | **route to WP7 (D-13)**: no inference is run, so nothing is lost |
| N-9 | a shape holds more than its kind | DC-10, one kind per rule | declared by its main kind; the note says the rest | **no action**: faithful, and named in the alignment |
| P-1 | no effect value for an action that only appends to X_P (the ledger-only `waive`) | `Effect` is read, record, status, stage (`process/ontology.py:40-45`) | `waive` declared `record` with no types and listed in `LEDGER_ONLY`; a structural test allows only it | **route to WP6b**: it has two users (SCAT's U8 rule and ANT), and WP5f already routed the matching assembly reason to WP6b |
| P-2 | the waiver desk does not read the `waive` action's declared attachments | `WaiverDesk.waive(role, finding, justification, by, at, expires)` reads no declaration (`tiers/waiver.py:104`) | justification enforced by `Waiver`; the person by the scribe's deny rule | **AC**: one amendment with N-14, SN-6 and SN-14 (a waiver rule naming its action and attachments, and the findings mapping) |
| N-10 | RR-47 does not see a waiver class declared as an ordinary type | RR-47 refuses status members, stages, signatures, roles, permissions and deciders only (`assembly/domain.py:372-389`) | the waiver class is not carried; the broken copy declares decider and signature | **no action**: DC-13 says the base infers nothing from a name, by design |
| N-11 | `conform` hands the caller's shapes graph to pySHACL, which adds two axioms to it | `conform.py:120` still passes `shacl_graph=shapes` uncopied | **closed on the entry side** by `63a027f9` (U3: the domain entry's `findings` judges over a copy), held by `test_judging_leaves_the_entrys_graphs_unchanged` | **AC** for the base side: a small base fix (validate over a copy). Any caller of `conform` that reuses its shapes graph meets it. The base side changes no contract: `conform` changing the caller's graph is a defect against its own interface, so on the line above it needs no amendment record and is better read as a route (a base fix, test first). The ACE's 00:34 row reads it so: routed to WP6b as a defect |
| N-12 | check 3 does not compare an action's written types with the domain's types | AX-15 in `pair.py` checks status-bearing types (RR-48) and process-state fields (RR-49) only | `cases.LOCAL` and `TYPE_NAME` map the names; a test asserts every written type has a domain type | **route to WP6b**, with P-1: both are assembly reasons about written types, which the registry's two real entries can test |
| N-13 | a record of the step carries no scope | as N-2 | the reader keeps the scope beside the fields | **no action**: met here; the base need is N-2 |
| N-14 | a `waive` landed on the step reads no tier; only the desk refuses a tier-1 waiver | the step does not read tiers or waivers (`step/step.py`); the desk does (`tiers/waiver.py:117`) | the cases waive through `ConcreteTool.waiver_desk` | **AC**, with P-2 |
| N-15 | the base's region route runs only shape-stated rules; a rule with a base checker and no shape is neither run nor carried | `judge_region`'s docstring says so (`domain/region.py:103-117`); true only for a rule declared global | the test runs the five cross-reference rules over their region itself; no step judges by region | **route to WP6b**: WP5f's locality levers already sit there |

**Counts by recommendation:** fix in WP6 0; route to WP6b 5 (N-2, N-6, P-1, N-12, N-15); route to WP6f 0; route to WP7 (D-13) 4 (N-3, N-5, N-7, N-8); amendment candidate AC 4 (N-1, P-2, N-11 base side, N-14); no action 4 (N-4, N-9, N-10, N-13). 17 rows.

**The ACE's outcomes** (`WP6-decisions.md`, Tue 22 Dec 2026, 00:34, "The needs table decided"; "Each has an outcome, as good enough requires"):

| Id | ACE outcome | Same as proposed? |
|---|---|---|
| N-2, N-6, P-1, N-12, N-15 | route to WP6b | yes |
| N-11 (base side) | route to WP6b, a defect (`conform` mutates the caller's shapes graph), not an amendment; fixed test first | no: proposed AC |
| P-2, N-14 | one amendment candidate for WP6b's scope to take through outcome (ii): the waiver rule names its action and attachments, and the step reads the tier (with WP6f's SN-6 and SN-14) | yes (AC), owner named as WP6b |
| N-1 | the cheaper form: correct DC-10 to name the conform route, owned by WP6b | yes (AC), owner named as WP6b |
| N-3, N-5, N-7, N-8 | route to WP7 as D-13 candidates | yes |
| N-4, N-9, N-10, N-13 | no action | yes |

**WP6f's candidate needs (pointer only).** SN-1 to SN-14 are in `docs/surface/needs.md` (on `dev` at `2c9e1cd2`; there is no SN-15 or SN-16 yet). They belong to WP6f's review. Three of them meet WP6's needs: SN-7 extends N-6, SN-12 carries N-2, and SN-6 and SN-14 join P-2 and N-14.

The same recommendations, by id, are appended to `docs/ant/needs.md` ("Recommendations for the ACE's acceptance").

## Glossary block

Appended at the end of `glossary.yaml` (`d1fc4287`, +14 -0): **entry**, **worked case**, **alignment**, in the scope's senses ("Terms"). ANT's process words were not added, because the scope adds them only "if the ACE wants them" and no ruling asks. Checks: each is a top-level key exactly once; YAML loads (98 keys); none of the three is a term of the vocabulary check (looked up in `build_terms()`); `check_vocabulary.py` rc 0; `tests/records/test_glossary.py` 3 passed.

## Tests added by this unit

None. Every requirement has its stated test, and each passed above. The two partly items (R-1, R-14) want a gate run and a record, not a test.

## Flags for the ACE

Each flag as first written at `ef589f01`, with what `WP6-decisions.md` records now:

1. **No need had an ACE outcome.** Closed: the 00:34 row "The needs table decided" gives each one.
2. **U5b has no `--full` on record** (R-1). The 00:34 "Record gaps closed" row says the ACE's acceptance `--full` on `dev` covers U5b and R-1. Still open until that run.
3. **R-14's "before" status of the clone is in no record.** Accepted as is (00:34, item 4). One difference from that row: it says the one command run inside the clone was the disclosed `ls`. This review also ran the read-only `git -C <clone> status --porcelain` and `git -C <clone> rev-parse --short HEAD` (see "The commands").
4. **No ACE row approved U3 editing U1's files, or added U5b.** U1b itself is named in the 23:09 and 23:22 rows as merge conditions. Closed: the 00:34 row (items 1 and 2) records and accepts both.
5. **One changed test assertion was not listed** (U5b, `ece36916`). It is listed above, and the 00:34 row (item 3) records it.
6. The brief's numbers "R-1 to R-17", "SN-1 to SN-16" and "114 passed" (for `tests/ant` and `tests/mechanics`) do not match the records: the scope has R-1 to R-15, `docs/surface/needs.md` has SN-1 to SN-14, and 114 is `tests/mechanics` alone (with `tests/ant`, 438).
7. `test_provenance.py` hard-codes this machine's path to the clone, in a public repository. The 00:34 row (item 5) orders the fix in WP6 before acceptance (unit U6b: the path comes from an environment variable).

## Final check

`./scripts/check.sh` (the fast tier), run by the writer in this worktree, started at `2c9e1cd2` (00:15 to 00:33): **rc 0**. Root tests **2702 passed, 81 skipped** (the skips are the slow tests, with `BYOO_FULL` unset), 3 warnings, 8 min 52 s at a load average of about 15. Then lint, format, lock, attribution, contracts and vocabulary all passed, and it printed `check passed`. The glossary block was appended while the run was in progress, after `tests/records/` had run, so its glossary and vocabulary checks were re-run on their own afterwards (3 passed; rc 0). The attribution step ran over this unit's commits.

`scripts/check.sh --full` was **not run** by the writer. The PM's final gate on the merged tree is R-1's last piece, and the first `--full` over U5b.
