# WP5f: review package

| | |
|---|---|
| **Scope of work** | `work-packages/WP5f-scope-of-work.md` (R-1 to R-18; G1 to G7; D-1 to D-7), approved by the ACE under the mandate, Mon 21 Dec 2026, 08:54 (`WP5f-decisions.md`) |
| **Work reviewed** | WP5f as merged to `dev` at `53ac5a0e`: the units U0, U1, U2, U3 (at `0706e573`), U4, U6, U7 (at `b99e6b78`) and U8 (at `fab52c8c`), and the docs follow-ups C1, C2 and C3 (at `f10f7949`). "The package" below is everything from the scope's first draft (`db8751e5`) to that merge: `git diff db8751e5^..53ac5a0e`. The commands below were run by the writer on the U7 branch before its merge; the hashes they cite are of that branch. |
| **Written by** | The test engineer of unit WP5f-U7, in the worktree `byoo-wt/WP5f-U7`, Mon 21 Dec 2026 from about 11:50 to 13:00 New York (machine clock), `BYOO_FULL` unset, at a load average of 11 to 14 from other sessions. Every command below was run by the writer unless it says otherwise; nothing was repaired while writing. |
| **Not done by the writer** | `scripts/check.sh --full`, the PM's gate on the merged tree, pasted at R-1 and in "Final check" from the PM's record. The fresh reviewer and the ACE's own verification come after this file. |
| **Acceptance** | The ACE's, quoted in `WP5f-decisions.md`, then the supervisor's by merging the M3 milestone PR. This file makes no acceptance claim. |

## Summary

| Item | Writer's reading | One line |
|---|---|---|
| R-1 | met | SCAT's tests and baseline untouched (empty diffs); one existing base test edited (count only, ruled); the PM's final merged-tree `--full`: rc=0, root 2393 passed, 0 skipped; SCAT 5757/26/5783, equal to the baseline |
| R-2 | met | `test_action_declaration.py` 10 passed; `tests/process` 222 passed, one test file edited (R-1) |
| R-3 | met | `test_rr23.py` + `test_attachment_reasons.py` 18 passed; `docs/contracts/check.py` 13 of 13 ok |
| R-4 | met | `test_attachments.py` + `test_attachments_person_only.py` 23 passed |
| R-5 | met | `test_shapes.py` 26 passed, 0 skipped; U1's commit that adds the agentic shape touches no file under `src/byoo/` |
| R-6 | met | `test_signature.py` 7 passed; `test_records_port_append_only.py` in `tests/step` (97 passed) |
| R-7 | met | `test_trial.py` 9 passed |
| R-8 | met | `test_land.py` 12 passed, on the in-memory port and the records-store port |
| R-9 | met | `test_coupling_on_trial.py` 3 passed |
| R-10 | met | `test_trajectory.py` 5 passed |
| R-11 | met | `test_locality_declaration.py` 31 passed; `docs/domain-rules.py` rc 0 (record 9, neighbourhood 18, global 5) |
| R-12 | met with note | the file is `tests/step/test_region_use.py` (8 passed), not the scope's `test_region.py` |
| R-13 | met | the corpus run ran in the PM's final `--full` (root tier 2393 passed, 0 skipped); in the fast tier: `test_locality.py` 39 passed, 1 skipped (the every-state corpus run, `BYOO_FULL`); seeds and neighbour seeds 70 passed |
| R-14 | met, and the result is against the hope | recorded in `docs/mechanics/locality.md`: **the region check is slower than the whole check on SCAT's corpus** (984 s against 658 s); not re-measured by the writer |
| R-15 | met | `check_vocabulary.py` rc 0 (102 terms); `tests/test_check_vocabulary.py` 42 passed |
| R-16 | met | `check_vocabulary.py --imports` rc 0 |
| R-17 | met with note | no line of SCAT's `ops/`, `mcp_server/`, `checks/*.py` changed; `test_scat_equality.py` 19 passed under SCAT's instance **as it is** (U8 declared the written types; no test-side replace); `test_scat_instance_trial.py` 69 passed at U8 head `fab52c8c`; 15 cases give 7 distinct touched path-sets |
| R-18 | met with note | per-merge file lists read against the blast table; nine out-of-table paths or regions listed below, each with its authority (U4's new `byoo.domain` modules accepted by the ACE as a blast-table addition after this file's first version) |

## The three shapes (R-5, D-2)

`uv run --frozen --all-packages pytest tests/mechanics/test_shapes.py -q` gives **26 passed** in 0.24 s, **no skip**: the "red until the API lands" skips of U1 are all live now that `byoo.process.Attachment` (U2) and `byoo.step` (U3) import. The 26 are the shape checks over four shapes (valid plain data, assembles, declarations carry what the shape means, scripted trajectory through the step), the three heavy checks of what the base refuses today, the stageless check over three shapes, the fourth shape's fresh name, the import-scan, and the API check. What they show, as `docs/mechanics/shapes.md` records it:

- **agentic**: the deciding action is refused without its justification, with only one of the two (the refusal names the other), with no actor, and with an attachment it does not declare; it lands with both, and both are appended to X_P. A machine role may supply them.
- **heavy**: the stage move and the status change are refused without a person's signature and with a machine role supplying it (`MACHINE_DECIDES_PERSON`); they land with the coder's signature; admissibility, the guard on `done`, permissions and the lock on a `done` page still refuse what they refused before.
- **light**: `ingest` is plan-mode-by-default: a trial returns the touched set, lists the confirmation as still to supply and applies nothing; a landing with no trial, or a second act by a machine role, is `PLAN_WITHOUT_PERSON`; the person's second act without the confirmation is `DECLARATION_UNMET`; with it, the candidates land and the confirmation is appended.
- **fourth**: an attachment named at random in the test (`att-` and 12 hex digits) is enforced (refused without it and with an extra one, lands with it), with no change to `src/byoo/`.

`git show --stat b576f2b1` (U1, the commit that adds `agentic.py`) lists 8 files, all under `tests/mechanics/` and `docs/mechanics/`; none under `src/byoo/`.

## Requirements

Commands are run from the worktree root; `pytest` is `uv run --frozen --all-packages pytest -q -p no:cacheprovider`.

### R-1: regression oracle

- `git diff db8751e5^..HEAD --stat -- packages/scat-tools/tests`: **empty**. `git diff db8751e5^..HEAD --stat -- baselines`: **empty**. `git diff db8751e5^..HEAD --name-only --diff-filter=A -- packages/scat-tools`: **empty** (no file added under `scat_tools/` or SCAT's tests, so no guard case and no baseline change: SCAT's counts stay 5757 / 26 / 5783; WP5f edited two existing SCAT files, `rules.ini` and `process/instance.py`, the latter by U2 and U8). Checked again after the U8 merge (`3f8e4228`): all three still empty.
- SCAT's guard tests by name, `cd packages/scat-tools && uv run --frozen --all-packages pytest tests/test_stakeholder_guard.py tests/docs/test_residue_patterns.py -q`: **666 passed, 13 skipped** in 2.1 s.
- The fast targeted run, `pytest tests/step tests/mechanics tests/process tests/domain tests/assembly tests/records tests/pairings tests/coupling -rs`: **1670 passed, 78 skipped** in 181 s (3:02 wall). Every skip is a `BYOO_FULL` skip naming `--full` (31 + 8 + 1 + 1 + 26 + 2 + 1 in `test_differential.py`, 5 in `test_real_loader.py`, 1 in `test_locality.py`, 1 in `test_load_measurement.py`); none is in `tests/step` or `tests/mechanics`.
- `tests/scat_records` with `tests/test_stakeholder_guard_data_files.py`: 232 passed in 210 s.
- `./scripts/check.sh` (fast, no argument): see "Final check" at the end.
- **The PM's gates (recorded by the PM, not run by the writer):** Final merged-tree --full gate (tree f014cf3b = dev 0e865eb5 + WP5f-U8 fab52c8c + WP5f-U7 b99e6b78; dev changed only records files since; merged tree equals the gated tree apart from work-packages/board.md): scripts/check.sh --full: rc=0, check passed; root tier 2393 passed, 0 skipped, 3 warnings in 26 min 4 s; SCAT 5757 passed, 26 skipped, 5783 in total (8 min), equal to baselines/scat-tools.md; pm4-gate-ok.sh printed OK. Earlier merged-tree --full gates, all rc=0 with SCAT 5757/26/5783: U0 (tree e51a3cf9), U1 (65f98134), dev tip 48a44edf = U4+U2+C2 (c95f7375; root 2200 passed, 4 skipped), U3 (dev 8359a73a + C3 + U3 0706e573; root 2305 passed, 0 skipped). The fast check on the merged tree after each merge passed (the PM's gate). The gate logs are not in the repository.

**Every edit to an existing test across WP5f.** `git diff db8751e5^..HEAD --diff-filter=M --name-only -- tests packages/scat-tools/tests` lists two files, both read in full:

| File | Edit | Reason and authority |
|---|---|---|
| `tests/process/test_stage_engine.py` | `test_pc25_the_refusal_kinds_are_a_closed_set_of_nine` renamed `..._of_ten`, and `== 9` made `== 10`; nothing else (2 lines changed, `git diff db8751e5^..HEAD -- tests/process/test_stage_engine.py`) | count-only; follows from PC-25's tenth kind (`DECLARATION_UNMET`, OD6); ACE OK at 11:05 ("count-only change ... with every other assertion intact") |
| `tests/test_check_vocabulary.py` | 144 lines added, **0 removed**: tests of the agentic word list (U6) | additions to an existing file, no existing assertion touched; U6's file by the scope's units table (row U6) |

No SCAT test was changed, deleted or skipped.

### R-2: the action declaration

`pytest tests/process/test_action_declaration.py`: **10 passed**. `pytest tests/process`: **222 passed** (the one edited file above). The fields are `writes`, `attachments`, `supports_trial`, `trial_default` on `Action` (`src/byoo/process/ontology.py`); attribution is read as the actor attachment's requirement (PC-13, PC-32). The names `supports_trial`/`trial_default` avoid the scanned word "plan" (ACE 11:05).

### R-3: assembly refuses a malformed declaration

`pytest tests/process/test_rr23.py tests/process/test_attachment_reasons.py`: **18 passed** (RR-23, RR-8's attestation half, RR-76, RR-77). `uv run --frozen python docs/contracts/check.py`: **rc 0, 13 lines, all `ok`**.

### R-4: the base refuses an action whose declaration is not met

`pytest tests/process/test_attachments.py tests/process/test_attachments_person_only.py`: **23 passed**. `test_attachments_person_only.py` (U3, `d609b253`) kills the mutant that dropped `or a.attests` from the person-only condition (`src/byoo/process/attachments.py:92`), as the ACE required at 11:30.

### R-5: the three shapes

See the section above: **26 passed, 0 skipped**; U1's commit touches no file under `src/byoo/`.

### R-6 to R-10: the step

| Req | Command | Result |
|---|---|---|
| R-6 signatures | `pytest tests/step/test_signature.py` | 7 passed |
| R-6 append-only | in `pytest tests/step` (`test_records_port_append_only.py`) | part of 97 passed |
| R-7 plan mode | `pytest tests/step/test_trial.py` | 9 passed |
| R-8 atomic apply | `pytest tests/step/test_land.py` | 12 passed (the memory port and the records-store port each made to fail on the last write; a state changed between trial and land refused with `STATE_CHANGED`; a result outside X refused with its findings) |
| R-9 couplings on the trial | `pytest tests/step/test_coupling_on_trial.py` | 3 passed |
| R-10 trajectory | `pytest tests/step/test_trajectory.py` | 5 passed |
| land order, DC-16 | `pytest tests/step/test_state_space.py tests/step/test_order.py` | 22 passed |
| all | `pytest tests/step` | **97 passed** in 0.7 s |

### R-11: each rule states its locality

`pytest tests/domain/test_locality_declaration.py`: **31 passed**. `uv run --frozen --all-packages python docs/domain-rules.py`: **rc 0**, printing `locality: record 9, neighbourhood 18 (1 hop: 14, 2 hops: 4), global 5`. `pytest tests/assembly/test_rule_ids.py` (RR-79, a rule id declared twice): 7 passed.

### R-12: the trial judged over the checked region

`pytest tests/step/test_region_use.py`: **8 passed** (six changes, each equal to the whole judgement as multisets; the region is the touched set widened by reach; a finding outside it is carried; the state before is judged once). **Note:** the scope names `tests/step/test_region.py`; the file is `test_region_use.py` (`tests/domain/test_locality_region.py` is U4's helper test). Same requirement, different file name.

### R-13: local equals global on SCAT's rules

`pytest tests/domain/test_locality.py`: **39 passed, 1 skipped** in 16 s (the skip: the every-state corpus run, "slow (every state of the recorded corpus, minutes): runs under scripts/check.sh --full, BYOO_FULL=1"). The seeds and neighbour seeds, `pytest tests/domain/test_locality_seeds.py tests/domain/test_locality_neighbours.py tests/domain/test_locality_neighbour_seeds.py tests/domain/test_locality_focus.py tests/domain/test_locality_region.py tests/domain/test_locality_docs.py`: **70 passed** in 18 s. The corpus run itself (1690 of 1690 states equal, 3380 comparisons, in `locality.md`) was U4's and runs in the PM's `--full`; the writer did not rerun it.

### R-14: the saving is measured, not promised

Not re-measured by the writer. `docs/mechanics/locality.md` records, and this file says plainly: **on SCAT's corpus the region check is slower than the whole check**, 984 s against 658 s over 1690 states (median 0.41 s against 0.25 s), measured at a load of 50 to 70; a quieter 74-state sample puts the region run about 18 % slower. The reason is SCAT's graph: the vault record is next to every page (a hub), so a reach of 1 is most of the pages and a reach of 2 is all of them, and each reach group is a separate engine run on a built sub-graph. Only the 9 record rules save time. R-14 sets no ratio and none is claimed. The levers (reach along the predicates a rule reads, incremental forms for the global rules, the sub-graph's cost) go to WP6b (ACE, 10:01).

### R-15: no vocabulary, no policy

`uv run --frozen python scripts/check_vocabulary.py`: **rc 0**, `vocabulary: no SCAT, ANT or agentic word in .../src/byoo (102 terms)`. `pytest tests/test_check_vocabulary.py`: **42 passed** in 40 s (a planted agentic word in a scratch base is caught). The base holds no attachment name of a pairing, no plan-mode default and no locality: SCAT's live in its instance and `rules.ini`, the shapes' in `tests/mechanics/shapes/`. `ACTOR_ATTACHMENT = "actor"` names PC-23's actor, a base concept (ACE 11:05).

### R-16: process apart from domain

`uv run --frozen python scripts/check_vocabulary.py --imports`: **rc 0**, `imports: none forbidden in .../src/byoo`. The step is `byoo.step`, outside `byoo.process`.

### R-17: SCAT's runtime unchanged; merge and rename trials equal

- `git diff db8751e5^..HEAD --stat -- packages/scat-tools/src`: `checks/rules.ini` (+35, one `locality` key per rule section) and `process/instance.py` (+54 −1, declarations: U2's signature and trial support, U8's `WRITES` table). No line of `ops/`, `mcp_server/`, `checks/*.py`, `coupling.py`, `vault.py`. A grep of SCAT's `src` for `supports_trial`, `.attachments`, `SIGNATURE`, `SIGNED` outside `instance.py` finds none (one unrelated `_SIGNATURE` prose constant in `mcp_server/stage.py`, last changed at `4e41443d`, before WP5f): SCAT's runtime does not read the new declarations.
- `pytest tests/mechanics/test_scat_equality.py`: **19 passed** in 4.4 s (fast tier; no skip). How it is built:
  - **SCAT's side** is SCAT's own trial: `scat_tools.merge(a, b, plan=True)` and `scat_tools.rename(a, c, plan=True)` (built, written and judged in a temporary copy, nothing written). Its touched set is `changed ∪ removed ∪ created` for a merge and `changed ∪ moved` for a rename, as vault paths.
  - **The base's side** reads the same vault through SCAT's loading layer (`read_vault`, the reader of the domain adapter) into the step's records, one per page keyed by its path (type, name, status, body-link targets, a link page's `node`), plus one record per index file. The operation is written in the test over those records (links and link-page nodes to `a` pointed at `b` or `c`; a merge removes a's record and makes sure the index records exist, as SCAT's merge docstring says; a rename moves the record to the new path). `Step.trial` finds the touched set by comparison (OD4 (a)); the test never tells it.
  - **The process ontology** is SCAT's instance **as it is** (`scat_tools.process.instance.ontology()`), at the stage `synthesise`. No `dataclasses.replace` and no test-side bound: each base trial is asserted to be a `Trial`, not a refusal, so the touched records also stay inside SCAT's own declared writes.
  - **Cases**, all from SCAT's own tests (`packages/scat-tools/tests/ops/mergeutil.py`, `test_ops_merge.py`, `test_ops_rename.py`): the clean merge, the merge of a page with a body, the merge that joins two rows, each in the three node-page vaults (9); the range vault's clean merge (1); the link-page merge in the small vault SCAT's `test_a_link_page_of_a_follows_to_b` writes (1); the rename in the three vaults (3) and after SCAT's `link_page` makes a link page (1): 15 cases, plus 4 mutant tests. **The 15 give 7 distinct touched path-sets**, not 15: the three attribution vaults give identical touched sets for each operation (clean merge 2 paths, with-body merge 9, rows-joined merge 3, rename 3), and the range merge (2), the link-page merge (8, of which 5 index files) and the link-page rename (4) add one each. Rows-joined differs from clean only in which pages are touched, not in a different kind of edit at the path level (counted by the writer with a scratch script over the test's own cases). The equality compares touched **paths**, not the content of the touched records or pages.
  - **The oracle's limit.** The recorded corpus (`tests/domain/data/scat_corpus.json.gz`) records the vault states SCAT's checks were called on, not the operations, so it holds no merge or rename case as such; the equality rests on the cases of SCAT's own ops tests (their fixtures), which are what SCAT's own merge and rename tests run on. The link-page merge vault is rebuilt in the test from the text of SCAT's test (no SCAT file is read for it).
  - **Mutation check.** Kept in the file: an operation touching one record more, and one touching one record fewer, each for merge and rename, gives a touched set that differs from SCAT's by exactly one path (4 passed). Run by hand on a scratch copy of the test and restored (`cmp` clean): dropping the link-page `node` rewrite turns 2 tests red, dropping the index records 1, keeping a's record 13, touching b always 13, skipping the narratives in a rename 6.
  - **The written types, resolved by U8.** U7's first version found that SCAT's instance declared `writes=()` for merge and rename, so the step refused both trials with `DECLARATION_UNMET` (`write-undeclared`), and the test supplied the page types with `dataclasses.replace`. The ACE ruled a unit U8 (12:52 (1)), widened at 12:55 to every writing action (both rows in `work-packages/WP5f-decisions.md` on `dev`; the 12:55 row is line 26). U8 (`26373945` tests first, `0338274f`) adds a `WRITES` table to `packages/scat-tools/src/scat_tools/process/instance.py` declaring the record types of all twelve writing actions (`stub`, `stub_links`, `set_broader`, `link_page`, `index`, `set_status`, `record_edge`, `remove_edge`, `record_statement`, `remove_statement`, `merge`, `rename`): merge writes the four node types, the narrative, the link page and the index; rename the same without the index. Declarations only: SCAT's runtime does not read them (R-17). Its test, `tests/mechanics/test_scat_instance_trial.py` (new; 69 passed at U8 head `fab52c8c`, which adds a merge on a vault with a link page for merge's `link` type), assembles the unreplaced instance, trials merge and rename through the step on SCAT's node-page vault (with and without its index files, and with a link page), checks structurally that each of the twelve writing actions declares types (setting one back to nothing fails it), checks for every writing action that the declaration covers what SCAT's own operation touches in a scenario, refuses a rename that would make an index file, and keeps mutants (a declaration narrowed by one type refuses a trial that needs it; an operation writing outside it is refused). U7's equality test then dropped its `replace` (`82fd9cbf`); the 15 equalities hold unchanged, and the hand mutants give the same counts as before (2, 1, 13, 13, 6 red). The `.ttl` records SCAT appends under a records store (on `set_status`, merge, rename) are process records in X_P, not domain record types: the declared writes bound a trial's X_D changes, and X_P appends go through attachments and the trajectory.
  - **Not compared:** the findings, the refusals and the texts. The equality is of the touched set only; SCAT's trial judges the result with its own check and the base's trial here runs with no judge.

**SCAT's instance is met for status changes only.** It declares the signature on `set_status`; the stage move (`set_stage`) is a stage tool outside every stage's tool list and declares none. Declaring it would change four pinned admissibility tests for a declaration SCAT's runtime never reads (OD5). The heavy shape carries both, so R-5 tests the signed stage move there. ACE ruling, 11:05 (1) (b): the stage move belongs to whichever later package moves SCAT onto the base's step.

### R-18: the blast radius, and the amendments

`git diff --name-only <merge>^1 <merge>` for each unit's merge (U6 `6836be2f`, U0 `62b856f1`, U1 `1beab82e`, U4 `f74c4cb7`, C1 `dd8f52f1`, U2 `392a8a30`, C2 `8236c7a6`; then, merged with U7, C3 (`f10f7949`), U3 (`0706e573`) and U8 (`fab52c8c`), each first merged into the U7 branch at `8d52d659`, `d6d47b1f` and `3f8e4228`), read against the blast table. U8's two files are inside it: `process/instance.py` (declarations only, the table's row for that file) and `tests/mechanics/test_scat_instance_trial.py` (new, under `tests/mechanics/`); its merge also carries the PM's and the ACE's record rows (`WP5f-decisions.md`, `board.md`, `driver-log.md`). Inside the table, or ruled:

| Path outside the literal table | Unit | Authority |
|---|---|---|
| `src/byoo/assembly/domain.py`, `tests/assembly/test_rule_ids.py` | U4 | ACE 09:42, RR-79 (the blast table amended by that region) |
| `tests/process/test_stage_engine.py` | U2 | ACE 11:05 (2) |
| `tests/mechanics/shapes/_api.py` | U2 | U1's own design: "the one file U2 and U3 adjust" (`test_shapes.py` docstring) |
| `docs/architecture/logical.md` | U3 | ACE 09:27 (4) |
| `docs/records-store.md` | U3 | ACE 11:55 (4) |
| `docs/mechanics/shapes.md` | U3 (`ef5abcb4`) | U1's record; names `supports_trial` and `trial_default` after ACE 11:05 |
| `tests/process/test_attachments_person_only.py` | U3 | ACE 11:30 (the mutant's killing test, "in U3 or U7") |
| `src/byoo/process/__init__.py` | U2 | the exports of the new names; implied by D-1 |
| **`src/byoo/domain/region.py`, `src/byoo/domain/neighbourhood.py` (new), `src/byoo/domain/__init__.py`** | U4 | **accepted by the ACE as a blast-table addition**, 12:52 (2) (`work-packages/WP5f-decisions.md` on `dev`, after this review raised it). The table gave U4 the `Rule` region of `registry.py` and `conform.py`'s focus, and put "the checked region" under `src/byoo/step/`; U4 put the region helpers in `byoo.domain` (`8ca2a5ec`: "the region functions are exported by byoo.domain"), and U3's `RegionJudge` imports them |

Also in the package's range and not WP5f units: `notes/directions/*` (three "Direction" commits), `work-packages/INDEX.md` (`2ee8bfdc`, M2 records), `MISSION-decisions.md`, `board.md`, `driver-log.md` (the PM's and the ACE's records).

**The amendments made during WP5f (mission R-10).** None changes `MISSION.md`; all are contract changes inside the mission's goals, the ACE's under the mandate (OD6, WP3 C-10 precedent).

| Amendment | Where | Source |
|---|---|---|
| PC-13 extended: types written, attachments, plan-mode support and default | `process-contract.md` | OD6 (a), 08:54; U0 |
| PC-32 attachments (new element), RR-76 (an attachment named twice; actor-name collision), RR-77 (an attestation suppliable by a machine role), RR-8's attestation half, RR-23 | `process-contract.md`, `assembly-checks.md`, `traceability.md` | OD6 (a); U0; 09:27 (3) |
| The tenth PC-25 kind, widened to "the action's declaration is not met" (`DECLARATION_UNMET`): missing, undeclared or wrongly supplied attachment, undeclared write, a trial of an action without trial support | `process-contract.md` | 09:09 (1); 09:38 (B) |
| `MACHINE_DECIDES_PERSON` kept for an attestation from a machine role | `process-contract.md` | 09:09 (4) |
| DC-15 locality (new element), RR-78 and BI-81 for a malformed one | `domain-contract.md`, `assembly-checks.md` | OD6 (a); 09:09 (2) |
| RR-78's wording: refused at registry load, not at check 2 (C1) | `assembly-checks.md`, `domain-contract.md` | 10:28 |
| The checked region widens in the state before or after | DC-15 | 09:09 (3) |
| DC-16 refusal of a result outside the state space (`NOT_IN_STATE_SPACE`), the domain side's one kind; item 8 resolved | `domain-contract.md`, `traceability.md` | 09:21 |
| DC-16 counts only introduced hard findings | DC-16 | 09:27 (1); noted for the chief engineer's M3 review |
| DC-16 keys a finding by (kind, id, record) | DC-16 | 09:50 (b) |
| RR-79 unique rule ids, BI-82 | `assembly-checks.md` | 09:42 |
| RR-25 names an attachment's requirement beside attribution (C2) | `assembly-checks.md` | 11:30 (F2) |
| `STATE_CHANGED`, the base's own refusal kind under PC-31 (C3) | `process-contract.md`, `assembly-checks.md`, `traceability.md` | 11:55 (1) |
| The land order: second act, declaration, state unchanged, judgement | `docs/architecture/logical.md` (not the contracts) | 09:12 (iii), amended 09:14; 09:27 (4) |
| Attachments checked at land, listed in a trial | logical.md, step | 09:12 (i) |
| A plan-mode-by-default action lands only on a person's act on a trial of it; a trial of an action without support is `DECLARATION_UNMET` | PC-30 text | 09:38 (A), (B) |
| The stageless rule: unconditional admissibility entries for a stageless shape | U1, U3 | 09:38 |
| Neighbour seeds required for R-13; the sub-graph route accepted; the cost stands as found | `locality.md` | 10:01 |
| Per-action rulings: an attachment supplied where "none" is declared is `DECLARATION_UNMET`; an attestation with no actor is `ACTOR_MISSING`; admissibility asks every named record's status | step | 09:27 (3); 11:55 (2), (3) |
| SCAT's instance declares the signature on the status change only | `instance.py` | 11:05 (1) (b) |
| PC-30's second act stays "a person"; option (b), a declared role, noted for the chief engineer's M3 review, not built | — | 08:54 OD6 |
| The records-store port's optional `SignOff` fields (`action`, `name`, `version`, `seq`) and the new kinds `Attached` and `Landed`, accepted on three conditions: append-only, `docs/records-store.md` states them, no WP5d test changes | `src/byoo/step/records_port.py`, `docs/records-store.md` | 11:55 (4) (`WP5f-decisions.md`, row "Mon 21 Dec 2026, 11:55", "U3's open choices (ACE)") |
| The actor travels in the request's own field (an `actor` key among the attachments is undeclared); the person-only mutant gets a killing test | step; `tests/process/test_attachments_person_only.py` | 11:30 (F1, mutant) |
| SCAT's instance declares the record types merge and rename write (unit U8); the equality uses the instance as it is; the corpus limit stated | `instance.py` | 12:52 (1) |
| U4's `byoo.domain` region modules: an accepted blast-table addition | blast table | 12:52 (2) |
| U8 widened (b): written types declared for all twelve writing actions, with a structural test that a writing action declares some; assembly refusing a writing action with no declared types (a new RR) is a WP6b candidate (R2) | `instance.py`, `test_scat_instance_trial.py` | 12:55 (`WP5f-decisions.md` on `dev`, line 26) |

## The m1 note

m1 is SCAT's `coupling.reopened()` (`packages/scat-tools/src/scat_tools/coupling.py:303-304`, `@cache`): the status a page at the top status is set back to, the nearest one below at which none of the actions locked at the top is refused. It needs every lock clear, which is conservative for a process whose locks differ per action, and it is cached for the process life. None of SCAT's lifecycles has per-action locks, so nothing is wrong today. It is SCAT-side code and not a signature, a plan or an apply, so it was routed to WP6b (default 13; `WP5c-decisions.md` 01:44 and 07:20), where the agentic process is the first that might lock per action. **WP5f touched no line of it** (`git diff db8751e5^..HEAD -- packages/scat-tools/src/scat_tools/coupling.py` is empty).

## Open, and routed to WP6b

- m1, above.
- A locality for couplings: couplings are judged whole on the trial copy in WP5f (09:27 (2)).
- The agentic word list (`scripts/agentic_terms.txt`) is hand-seeded; WP6b replaces it with a reading of the agentic instance.
- A graph without a vault hub, to show the saving of local checks (R-14 found none on SCAT's graph); reach along the predicates a rule reads; incremental forms for the global rules (10:01).
- The SCAT equality is of touched paths on SCAT's test fixtures (7 distinct path-sets); a switch of SCAT's runtime onto the step (OD5 (b)) would need its findings and texts compared too, and the stage-move declaration of SCAT's instance (R-17 note).
- An assembly reason refusing a writing action that declares no written types (a new RR): a WP6b candidate (ACE 12:55, R2).

## Known limits

- **Batch is all-or-nothing within one process only.** `src/byoo/records/batch.py` appends several records to one store whole or not at all: on a failure it takes away the files the call wrote. Its own docstring states the limit: "A reader in another process between two writes of one call could see part of it". It is not a cross-process transaction.
- **The records-store port reads the whole store per call**, O(n) in the store's records: `RecordsTrialPort.trajectory` and `process_records` each call `store.records()` and filter (`src/byoo/step/records_port.py`). Its X_D state is held in memory, as the in-memory port's.
- **Requested-trial design notes**: a trial is identified for its second act by action and parameters, and is stale when the state's version differs (`STATE_CHANGED`); the version is a hash of the whole state in the in-memory port.
- **Landing over SCAT's vault** is not built (OD3, OD5): the equality test runs trials only.
- R-13's corpus run and every `BYOO_FULL` test were not run by the writer.

## Glossary

One block appended to `glossary.yaml` ("WP5f: terms of the action declaration, the step and local checks"), in the style of WP5e's, each in the sense the code or the contracts give it: action declaration, attachment, signature, trial, land, touched set, locality, declared reach, checked region, introduced finding, not in the state space, declaration not met, state changed since the trial (13 terms). The file parses (75 keys); `pytest tests/records/test_glossary.py` 3 passed.

## Definition of good enough

| Item | Writer's reading |
|---|---|
| R-1 to R-18 met, each with its check run and the output here | met; R-12, R-17 and R-18 with notes; R-1's and R-13's `--full` parts met by the PM's final merged-tree gate (rc=0, root 2393 passed, 0 skipped; SCAT 5757/26/5783) |
| The three shapes pass with no change to `src/byoo/` in the unit that adds the agentic shape | met (26 passed; `b576f2b1` touches no `src/byoo/` file) |
| Every SCAT rule id states a locality, each global with its reason; equivalence on corpus and seeds; times recorded whatever they show | met (domain-rules.py rc 0; 70 + 39 passed fast; the corpus run in `--full`; the times show the region slower) |
| The approved contract amendments are in and `check.py` passes | met (13 of 13 ok); listed above |
| Every changed SCAT test listed (none expected); the ACE's own `--full` at the merge | none changed; the PM's final merged-tree `--full` at R-1 (rc=0, SCAT equal to the baseline) |

## Final check

The writer's last `./scripts/check.sh` (fast, no argument, `BYOO_FULL` unset), run on the U7 branch at `82fd9cbf` (after the first U8 merge, `3f8e4228`, and the equality test without `replace`), Mon 21 Dec about 13:40; the review edits after it are docs only, and U8's last commit (`fab52c8c`, one more test case) was checked with the targeted tests of R-17 (`tests/mechanics` 117 passed with the glossary test). An earlier run at `af0456d2`, before U8, gave 2243 passed, 81 skipped, EXIT 0.

```
$ ./scripts/check.sh
==> tests
=========== 2307 passed, 81 skipped, 3 warnings in 449.07s (0:07:29) ===========
==> lint
All checks passed!
==> format
375 files already formatted
==> lock
Resolved 76 packages in 15ms
==> attribution
==> contracts (docs/contracts/check.py)
ok   ... (13 lines, all ok)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT, ANT or agentic word in .../src/byoo (102 terms)
imports: none forbidden in .../src/byoo
check passed
./scripts/check.sh  530.49s user 363.02s system 193% cpu 7:40.95 total
EXIT 0
```

Final merged-tree --full gate (tree f014cf3b = dev 0e865eb5 + WP5f-U8 fab52c8c + WP5f-U7 b99e6b78; dev changed only records files since; merged tree equals the gated tree apart from work-packages/board.md): scripts/check.sh --full: rc=0, check passed; root tier 2393 passed, 0 skipped, 3 warnings in 26 min 4 s; SCAT 5757 passed, 26 skipped, 5783 in total (8 min), equal to baselines/scat-tools.md; pm4-gate-ok.sh printed OK. Earlier merged-tree --full gates, all rc=0 with SCAT 5757/26/5783: U0 (tree e51a3cf9), U1 (65f98134), dev tip 48a44edf = U4+U2+C2 (c95f7375; root 2200 passed, 4 skipped), U3 (dev 8359a73a + C3 + U3 0706e573; root 2305 passed, 0 skipped).

The fast check on the merged tree after each merge passed (the PM's gate).
