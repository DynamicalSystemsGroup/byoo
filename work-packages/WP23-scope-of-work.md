# WP23 — Scope of work: the vocabulary package

| | |
|---|---|
| **Status** | DRAFT (30 Dec 2026, 00:42; revised 00:53 after the fresh review and the ACE's calls, drafted for the PM). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Amended** | By the rows of `WP23-decisions.md`, read with this scope: 09:20 (his ruling) and 10:41 (the approved text) bring the four entries CI, CD, CA and CP into scope (so the non-goal, R-1, R-8 and good enough's fourth line hold for the eight words alone); 08:44 places the post-P removals in the citations record. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP23-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP23-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP23-decisions.md`; and, as a gate before the glossary text merges (R-4), the chief engineer's verbal approval of that text, quoted there with its time |
| **Mission** | `MISSION-3.md`: G3, D-3, R-3, R-15. `MISSION-3-decisions.md`, by time: the chief engineer's rulings of Tue 29 Dec 2026 at 19:41, 19:44, 19:48, 19:50, 19:51, 19:52 and 19:57; the ACE's rows of 22:13 and Wed 30 Dec 00:36. `WP22-decisions.md` (the 21:03 call and the acceptance row: Q5). `WP23-decisions.md` (the ACE's calls of 30 Dec 00:50). The glossary text's fixed base is `work-packages/briefs/wp23-glossary-draft.md`, the ACE's draft with his corrections; it is not a ruling |

## Purpose

The chief engineer ruled on seven glossary words on 29 Dec (binding, rig, assessment, adapter, plugin, resolution, realisation), on two rows of section 9, and on what to do with the records that cite a file renamed since. None is written yet: the approved glossary lacks the seven entries, its *ledger*, *memoryless*, *outcome* and *deployment* entries and two section 9 rows still say the old words, the specification's prose and the design records say *fitting*, *trajectory* and the game's *measurement* where the rulings say *plugin*, *realisation* and *assessment*, and 24 files name `contracts/surface.md`, now `contracts/adapter.md`. R-3 holds the records to the glossary's words, so the glossary goes first, then the records. Phase 1 also left a question no scope owns: the glossary has no entry for CI/CD or CA/CP (WP22's Q5), and the eight words that need no entry were put to him and not answered. This package writes his rulings into the glossary and the records, checks that they stay there, and puts what he has not ruled back to him as one request.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| Q23 | `b73dfa2e`, the `dev` head this scope is written against | The state the counts below are taken at. Each unit recomputes its counts when it branches, and its checks compare against its own branch point, not Q23, since phase 2 will edit `spec/` and `tests/` meanwhile |

Starting measure at Q23: whole-word lines and files, by `git grep -ciEw '<pattern>' -- <paths>` with the patterns `deployments?`, `measurements?`, `fittings?`, `trajector(y|ies)`, `steps?` and `realis?z?ations?` (an identifier such as `deployment_x` is not a hit: it is a code name). The design set is the four folders `functional/`, `logical/`, `physical/` and `architecture/` of `notes/mission-2/`, an upper bound for the files WP20's scope (G2, line 25) classes as design (the 51 files of the carve list, and what WP20 added), which D-3 lists by path; current records are the four files of the blast radius.

| Word (the ruling's sense) | `spec/` | `tests/` | Design set | Current records | Glossary and crosswalk |
|---|---|---|---|---|---|
| deployment (a rig that is not deployed becomes *rig*) | 107 / 28 | 134 / 27 | 295 / 35 | 12 / 1 | the *deployment* row: 1 |
| measurement (the game's own act becomes *assessment*) | 87 / 18 | 77 / 22 | 226 / 33 | 1 / 1 | the *outcome* row and the crosswalk's definition of it: 2 |
| fitting (becomes *plugin*, or *adapter* for a hookup) | 8 / 4 | 8 / 2 | 59 / 21 | 0 | 0 |
| trajectory (of play: *realisation*) | 16 / 3 | 89 / 8 | 24 / 8 | 1 / 1 | the *ledger* and *memoryless* rows and the crosswalk's two: 4 |
| step (one state update: *resolution*; an upper bound, most are ordinary English) | 34 / 16 | 171 / 8 | 301 / 52 | 11 / 3 | 0 |
| realisation (already in use: read by sense) | 3 / 1 | 0 | 4 / 4 | 0 | 0 |

The 24 files that name the old path: 2 decisions files, 1 test (data), 9 unit briefs, 2 design records under `notes/mission-2/architecture/`, 10 other records of `work-packages/`.

## Goals

- **G1. The glossary says what he ruled (mission R-3; rulings of 19:41 to 19:52).** The seven entries are in the approved glossary and its changed rows read as ruled, after he has approved the text.
- **G2. The records and the specification speak the new words (mission G3, D-3, R-3).** An undeployed *deployment* is *rig*, the game's own *measurement* is *assessment*, *fitting* is *plugin* (or *adapter* for a hookup), the *trajectory* of play is *realisation*, and one state update is a *resolution* where the text said *step*, in the files this package owns, by sense; and the code names section 9 then lists (`Measurement`, `fitting`) follow.
- **G3. No live record names the old contracts path (ruling of 19:57).** Each of the 24 files has one verdict: removed, reworded to `contracts/adapter.md`, or kept.
- **G4. What he has not ruled goes to him once (WP22's Q5; the 19:52 row).** CI/CD and CA/CP as a request for entries, and the eight words that need no entry, as open items; no entry is written for any of them.
- **G5. A check keeps each of these so (mission R-3's check).** The glossary's entries, the renamed words and the old path each have a check under `tests/scripts/` that fails on a planted fault.

## Non-goals

- Any change to a slot or hookup contract (mission R-15). The renames of `Measurement` and `fitting` are a change of name by his ruling, not of meaning; a rename that would change what a contract says is not made, and the rename record says why.
- Code names other than those section 9 lists, with the two rows the glossary text adds (`Measurement`, `fitting`).
- An entry for CI/CD, CA/CP or any of the eight words (`fault`, `certainty`, `mcp`, `analysis`, `mode`, `emulated`, `questions`, `case_state`): he rules first.
- The research record (`notes/mission-3/research/`), the code inventory (a dated snapshot), `MISSION-3.md`, `driver-log.md` and `notes/directions/`: not edited. D-3's search lists their hits for the ACE (15 lines in the research record, 9 in the inventory, 8 in `MISSION-3.md`, 4 in `notes/directions/`, *step* apart). `MISSION-3.md`'s '81 terms' and its 'emulated deployment' lines are the ACE's to amend, in his own commit.
- The decisions files, test data and the records of history (the audits, research, dated reviews, sprint and trade-study records of `notes/mission-2/`, and the `work-packages/` records not named in D-6): as they are (the ruling of 19:57).
- The vocabulary step's scan of a base that does not exist yet: phase 4's first unit (the ACE's call of 22:13).
- The documentation site, the front doors, a new package or a dependency. Merges to `main`, tags, releases and settings: the chief engineer's.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The glossary text**: `docs/vocabulary/glossary.md` with the seven entries and the changed rows (*outcome*, *ledger*, *memoryless*, *deployment*; section 9's `instance`, `tier, waiver` and `step` rows, and the two it adds, `Measurement` and `fitting`; section 8's *measurement* row kept); the same three definitions in `docs/vocabulary/crosswalk/crosswalk.ttl`, with `crosswalk.md` regenerated (default 5) | G1 |
| D-2 | **The glossary check**, `tests/scripts/test_glossary_rulings.py`: compares the entries against a snapshot of their names and sections; fails on a missing, extra or misplaced name, an entry without its four cells and a gap word, a changed row that still holds the old words, and an entry for any of the ten words of D-8 | G1, G4, G5 |
| D-3 | **The rename record**, `work-packages/WP23-rename-list.md`: the table of the renames (old sense, new word), the owned files by path (the design set fixed here), the sorted search at the branch point and at the head, and a kept row `file\|word\|count\|reason` for each remaining hit of *deployment*, *measurement*, *fitting* and *trajectory*; the unowned files' hits, listed only; the totals | G2 |
| D-4 | **The renames**, after his approval: the owned files edited to D-3, with the figures, the component map and the trace regenerated where the repository does so (as WP20's D-3, line 73); the code names `Measurement` (to `Assessment`) and `fitting` (to *plugin* where it fills a slot, *adapter* where it serves a hookup) and the names built on them; and, in one unit with the tests that read them, the yaml term ids for `fitting` in the design records | G2 |
| D-5 | **The rename check**, `tests/scripts/test_vocabulary_renames.py`: every whole-word hit of those four words in the owned files is a kept row; a stale row, an exceeded count and a row without a reason fail | G2, G5 |
| D-6 | **The 24 sorted**: `work-packages/WP23-surface-citations.md` (one verdict and its reason for each file), the removals with their rows in `work-packages/WP18-pruning-list.md`, the rewordings | G3 |
| D-7 | **The old-path check**, `tests/scripts/test_surface_path.py`: no tracked file names `contracts/surface.md` except the kept rows of D-6's table, each of which is still a live hit | G3, G5 |
| D-8 | **The request**, `work-packages/WP23-glossary-request.md`, open items only: the meaning of CI/CD and CA/CP in the mission, the candidates for entries and the question; the eight words, listed as open | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The glossary holds *binding* and *rig* (section 6), *adapter* and *plugin* (section 4), *resolution* and *realisation* (section 3) and *assessment* (section 5), each a row of four cells with a gap word, and no other new entry; the first column of sections 8 and 9 is unchanged except the two rows the text adds (`Measurement`, `fitting`), and section 9's `step` row names *resolution* in its right cell | D-2's test, with a planted fault for each missing entry, a misplaced one, a malformed row and an eighth entry |
| R-2 | The rows read as ruled: *outcome* says assessment pulls outcomes back; *ledger* and *memoryless* say *realisation*; *deployment* is a rig running on the custodian's facilities; `instance` reads *rig*, and a deployment where it runs at its fieldsite; the `tier, waiver` row reads `tier (for a guard's strength), waiver`; section 8's *measurement* row stays. None holds the old words | D-2's test, with a planted old phrase in each row |
| R-3 | Each entry and row traces to a ruling by time or to the ACE's call of 30 Dec 00:50; each place the text departs from the draft is listed with its reason, in U1's report; no entry uses a retired name of section 9 or an avoided word of section 8 in the retired sense | The report's trace table; a fresh vocabulary review of the text by sense |
| R-4 | The chief engineer has approved the glossary text, verbally, and the approval is quoted with its time in `WP23-decisions.md`; the glossary's commit on `dev` is later than that row, and a unit that applies the new words or renames the code names merges after it (default 3) | The row; `git log` of `docs/vocabulary/glossary.md` against it |
| R-5 | In each owned file, every remaining whole-word hit of *deployment*, *measurement*, *fitting* and *trajectory* is a kept row with its reason (a deployment that runs on the facilities, a sensor's output, a trajectory of states); a hit of an old sense is renamed. *Step* and *realisation* (about 500 lines, mostly ordinary English) are not rows: they are read by sense in the review | D-5's test; the sorted search for each unit's files and once over the whole set; a fresh vocabulary review by sense, with a table of senses for *step* and *realisation* |
| R-6 | Each unit's diff is only swaps among the old and new words of D-3's table: for each changed file under `spec/`, `tests/` and `notes/mission-2/architecture/contracts/`, every whole-word `a`, `an` or none before such a word, and its plural, is mapped onto one token in the file at the unit's branch point and in the head, and the two texts are equal (code and strings included). A name such as `deployment_x` is no whole-word hit, so only a section 9 name may change, and for those the rule matches by the identifier check's word-splitting. The generators' `--check` pass, so a `note=` string that no longer matches its generated document fails | The normalised comparison against each unit's branch point; `scripts/check.sh --full`; the generators' `--check` |
| R-7 | The 24 files each have a verdict. Removed files are gone and under a row of the pruning list; reworded files name `contracts/adapter.md` and no longer the old path; kept files are decisions files, test data, this package's own records, or lists and rows whose subject is the move itself (default 4), each a row with its reason. The decisions files and the test are unchanged | D-7's test; `tests/scripts/test_pruning_list.py`; `git diff` over the kept files |
| R-8 | The request holds its two parts, the glossary has no entry for CI/CD, CA/CP or the eight words, and each sentence of the request that says what CI/CD or CA/CP means cites a line of `MISSION-3.md` or an entry of `notes/mission-3/research/gaps.md`, with no definition added and no expansion of CA/CP asserted | D-2's test (no entry); a fresh reviewer's inspection against the cited lines |
| R-9 | No slot or hookup contract changes: no invariant id or status in `notes/mission-2/architecture/contracts/` moves, and the contract prose differs only by R-6's swaps | R-6's comparison over the contracts folder; the invariant ids against the branch point's |

## Definition of good

- A designer, a reviewer or an agent reading the glossary meets the words the records and the specification use, each in the sense he ruled, and a word kept in an old sense says so.
- The checks are cheap and exact: each names file and word, and each kept row is a sense a reader can see.
- The request to him is one page he can answer in one sitting.

## Definition of good enough

- The seven entries and the changed rows are present (D-2 green against its snapshot), and the chief engineer's approval of the glossary text is recorded with its time.
- No old-sense use of *deployment*, *measurement*, *fitting* or *trajectory* remains outside a kept row (D-5 green), a fresh review by sense finds none of *step* or *realisation*, and `Measurement` and `fitting` are renamed.
- No tracked file names `contracts/surface.md` outside the kept rows; the 24 are sorted (D-7 green; a pruning-list row for each removal).
- The request exists; no entry was written for CI/CD, CA/CP or the eight words.
- The method holds as in WP21: units of about 600 hand lines or fewer, test first with the red and green runs pasted, each reviewed fresh, a `ci/<unit>` branch green before the merge, the gate's diff-stat inside the blast radius, no package or unit id in added source lines, no `Co-Authored-By` or 'generated by' line. `scripts/check.sh --full` (with the vocabulary and identifier steps) and CI on `dev` are green, and each test or word list that moved is named in U1's report.
- R-1 to R-9 are met with the evidence listed, and a fresh review of the whole package, bounded to them, finds no open defect.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above.

## Suggested units (the PM's call after approval; not a requirement)

- **U1**: the glossary text (D-1) from the fixed base, the check first and red (D-2). Its report holds the trace table, the departures from the draft, and what moves over the changed glossary: `scripts/check_vocabulary.py`, the terms file, the allow table, `rename_list_checks.glossary_words`, `test_rename_list.py` (its every-word check needs a row for each section 9 row added) and `glossary_gaps.py`. The ACE sends the text to him; the unit merges to `dev` after his approval.
- **U2** (after the approval): the rename table and search (D-3), the check first (D-5), then the renames by script in batches: `spec/` and `tests/`; the design set by folder; the current records. A changed ruling is one edit of the table. **U2b**, beside it: the yaml term ids for `fitting` and the tests that read them, red then green; the code names `Measurement` and `fitting` in their own batch.
- **U3** (does not wait; before U2's architecture batch): the 24 sorted and the check first (D-7), the removals with pruning-list rows, the rewordings (D-6).
- **U4**: the request (D-8). **U5**: the package check and the fresh reviews.

## Blast radius

Owned: `docs/vocabulary/glossary.md` and, for three definitions, `docs/vocabulary/crosswalk/crosswalk.ttl` and `crosswalk.md`; `spec/` and `tests/` (prose, and the code names D-4 names); the design set of `notes/mission-2/` as D-3 lists it, with its figures, component map, trace and yaml; `notes/mission-3/documentation-scope.md`, `notes/architecture-practice.md`, `work-packages/README.md` and `work-packages/INDEX.md`; the files that cite the old path and are not kept (D-6); `work-packages/WP18-pruning-list.md` (new rows only); `scripts/check_vocabulary.py`, `scripts/vocabulary-terms.txt` and `scripts/vocabulary-allow.txt` where U1's report moves them; the three new tests under `tests/scripts/`; and `work-packages/` for this package's own records. Not owned: the decisions files, the records of history, `notes/mission-3/research/`, `notes/mission-3/code-inventory.md`, `notes/directions/`, `MISSION-3.md`, `driver-log.md`, any slot or hookup contract's meaning, `pyproject.toml`, `uv.lock`, and anything outside the repository.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Q23** is `b73dfa2e`; each unit recomputes the counts and compares against its own branch point. *(default)*
2. **Other identifiers** that carry an old word and that section 9 does not list stay as kept rows. The component map's `realisation` column and function keep their everyday sense (how a logical item is built), a kept row with that reason. *(default)*
3. **The gate's reading.** The glossary text goes to the chief engineer before the units that edit the glossary, apply its words or rename the code names merge to `dev`; the units that do not depend on it (U3, U4) merge when they pass. A change he makes to a word is one edit of D-3's table. *(default)*
4. **Kept classes of the 24**: decisions files, test data, this package's own records, and records whose subject is the move itself or whose table a test reads as data (the pruning, carve and rename lists, the board's row of the move), verified by running the tests. A finished unit's brief or progress log is not relevant and is removed, with a pruning-list row. A design record, or a record a live reader or a test still reads, is reworded. *(default)*
5. **The crosswalk** takes the same words in its three definitions of *ledger*, *memoryless* and *outcome*, which repeat the glossary's, and is regenerated. The seven new words get no crosswalk row (it maps to outside standards). The text goes to him with the glossary text. *(default)*
6. **The glossary's header** gains one sentence saying the 29 Dec rulings are recorded in `MISSION-3-decisions.md`. *(default)*
7. **Kept rows** are keyed by file, word and count, never by line, as the identifier check's allow table is (about 100 to 150 rows are expected); the three new tests live in `tests/scripts/` with their helpers beside them. *(default)*
8. **Sorting by sense.** *Step* is renamed only where it means one state update; a procedure's step and the lifecycle's are kept. *Trajectory* is renamed where it means one run of play as moves and resolutions; a trajectory of states is kept. *Deployment* is kept where a rig runs on the custodian's facilities. Of the three test classes `Rig`, two are rigs in the ruled sense and the third's docstring says 'the deployment', an undeployed use to rename. *(default)*

## Open decisions (for the supervisor)

None. The two calls the review raised (the code names `Measurement` and `fitting`; the yaml term ids and their tests) were decided by the ACE and are recorded in `WP23-decisions.md` (30 Dec 2026, 00:50). Every other item was resolved through the decision loop or is an *(default)* above.
