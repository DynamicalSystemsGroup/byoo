# WP23 — Scope of work: the vocabulary package

| | |
|---|---|
| **Status** | DRAFT (30 Dec 2026, 00:42, drafted for the PM). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP23-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP23-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP23-decisions.md`; and, as a gate before the glossary text merges (R-4), the chief engineer's verbal approval of that text, quoted there with its time |
| **Mission** | `MISSION-3.md`: G3, D-3, R-3, R-15. `MISSION-3-decisions.md`, by time: the chief engineer's rulings of Tue 29 Dec 2026 at 19:41, 19:44, 19:48, 19:50, 19:51, 19:52 and 19:57; the ACE's rows of 22:13 and Wed 30 Dec 00:36. `WP22-decisions.md` (the 21:03 call and the acceptance row: Q5). The ACE's draft of the glossary text is the starting text, not a ruling |

## Purpose

The chief engineer ruled on seven glossary words on 29 Dec (binding, rig, assessment, adapter, plugin, resolution, realisation), on two rows of section 9, and on what to do with the records that cite a file renamed since. None is written yet: the approved glossary lacks the seven entries, its *ledger*, *memoryless*, *outcome* and *deployment* entries and two section 9 rows still say the old words, the specification's prose and the design records say *fitting*, *trajectory* and the game's *measurement* where the rulings say *plugin*, *realisation* and *assessment*, and 24 files name `contracts/surface.md`, now `contracts/adapter.md`. R-3 holds the records to the glossary's words, so the glossary goes first, then the records. Phase 1 also left one question that no scope owns: the glossary has no entry for CI/CD or CA/CP (WP22's Q5), and the eight words that need no entry were put to him and not answered. This package writes his rulings into the glossary and the records, checks that they stay there, and puts what he has not ruled back to him as one request.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| Q23 | `b73dfa2e`, the `dev` head this scope is written against | The state the counts below are taken at. Each unit recomputes its counts when it branches; the AST comparison (R-6) and the pruning list's rows read against Q23 |

Starting measure at Q23: whole-word lines and files (`git grep -ciEw '<word>' -- <paths>`; an identifier such as `deployment_x` is not a hit, because it is a code name). The design set is the four folders `functional/`, `logical/`, `physical/` and `architecture/` of `notes/mission-2/`, an upper bound that unit U2 narrows by WP20's design-set rule; current records are the four files of the blast radius.

| Word (the ruling's sense) | `spec/` | `tests/` | Design set | Current records | Glossary and crosswalk |
|---|---|---|---|---|---|
| deployment (a rig that is not deployed becomes *rig*) | 107 / 28 | 134 / 27 | 295 / 35 | 12 / 1 | the *deployment* row: 1 |
| measurement (the game's own act becomes *assessment*) | 87 / 18 | 77 / 22 | 226 / 33 | 1 / 1 | the *outcome* row and the crosswalk's definition of it: 2 |
| fitting (becomes *plugin*) | 8 / 4 | 8 / 2 | 59 / 21 | 0 | 0 |
| trajectory (of play: *realisation*) | 16 / 3 | 89 / 8 | 24 / 8 | 1 / 1 | the *ledger* and *memoryless* rows and the crosswalk's two: 4 |
| step (one state update: *resolution*; an upper bound, most are ordinary) | 34 / 16 | 171 / 8 | 301 / 52 | 11 / 3 | 0 |
| realisation (already used: read by sense, see default 2) | 3 / 1 | 0 | 7 / 5 (all of `notes/mission-2/`) | 0 | 0 |

The 24 files that name the old path: 2 decisions files, 1 test (data), 9 unit briefs, 2 design records under `notes/mission-2/architecture/`, 10 other records of `work-packages/`.

## Goals

- **G1. The glossary says what he ruled (mission R-3; rulings of 19:41 to 19:52).** The seven entries are in the approved glossary and its changed rows read as ruled, after he has approved the text.
- **G2. The records and the specification's prose speak the new words (mission G3, D-3, R-3).** An undeployed *deployment* is *rig*, the game's own *measurement* is *assessment*, *fitting* is *plugin*, the *trajectory* of play is *realisation*, and one state update is a *resolution* where the text said *step*, in the files this package owns, by sense, with every kept use a row.
- **G3. No live record names the old contracts path (ruling of 19:57).** Each of the 24 files has one verdict: removed, reworded to `contracts/adapter.md`, or kept.
- **G4. What he has not ruled goes to him once (WP22's Q5; the 19:52 row).** CI/CD and CA/CP as a request for entries, and the eight words that need no entry, as open items; no entry is written for any of them.
- **G5. A check keeps each of these so (mission R-3's check).** The glossary's entries and rows, the renamed words and the old path each have a check under `tests/scripts/` that fails on a planted fault.

## Non-goals

- Any change to a slot or hookup contract (mission R-15). A rename that would change what a contract says is not made, and the rename record says why.
- Code names, except those section 9 already lists. The identifiers that carry an old word and are not in section 9 stay as kept rows (default 2).
- An entry for CI/CD, CA/CP or any of the eight words (`fault`, `certainty`, `mcp`, `analysis`, `mode`, `emulated`, `questions`, `case_state`): he rules first.
- The research record (`notes/mission-3/research/`), the code inventory (a dated snapshot), `MISSION-3.md`, `driver-log.md` and `notes/directions/`: not edited. The survey lists, for the ACE, what in them departs from the new words.
- The decisions files, test data and the records of history: as they are (the ruling of 19:57).
- The vocabulary step's scan of a base that does not exist yet: phase 4's first unit (the ACE's call of 22:13).
- The documentation site, the front doors, a new package or a dependency. Merges to `main`, tags, releases and settings: the chief engineer's.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The glossary text**: `docs/vocabulary/glossary.md` with the seven entries and the changed rows (*outcome*, *ledger*, *memoryless*, *deployment*; section 9's `instance` and `tier, waiver` rows; section 8's *measurement* row kept as it is); the same three definitions in `docs/vocabulary/crosswalk/crosswalk.ttl`, with `crosswalk.md` regenerated (default 5) | G1 |
| D-2 | **The glossary check**, `tests/scripts/test_glossary_rulings.py`: reads the tables and fails on a missing entry, an entry outside its section or without its four cells and a gap word, a changed row that still holds the old words, an entry for any of the ten words of D-8 (CI/CD, CA/CP and the eight), and a count of entries other than 88 | G1, G4, G5 |
| D-3 | **The rename record**, `work-packages/WP23-rename-list.md`: the table of the five renames (old sense, new word) and of *realisation*, read by sense, the owned files, the sorted search at Q23 and at the head with each hit *renamed* or *kept* (a row `file\|word\|count\|reason`), the totals | G2 |
| D-4 | **The renames**: the owned files edited to D-3 | G2 |
| D-5 | **The rename check**, `tests/scripts/test_vocabulary_renames.py`: every whole-word hit of the five renamed words and of *realisation* in the owned files is a kept row; a stale row, a count that is exceeded, a row without a reason and a file edited outside the owned set fail | G2, G5 |
| D-6 | **The 24 sorted**: `work-packages/WP23-surface-citations.md` (one verdict and its reason for each file), the removals with their rows in `work-packages/WP18-pruning-list.md`, the rewordings | G3 |
| D-7 | **The old-path check**, `tests/scripts/test_surface_path.py`: no tracked file names `contracts/surface.md` except the kept rows of D-6's table, each of which is still a live hit | G3, G5 |
| D-8 | **The request**, `work-packages/WP23-glossary-request.md`: the ruling (by time) behind each entry and changed row, and where the text departs from the ACE's draft; the meaning of CI/CD and CA/CP in the mission, the candidates for entries, and the question; the eight words, listed as open | G1, G4 |
| D-9 | **The vocabulary checks' upkeep**: the readers of sections 8 and 9 (`scripts/check_vocabulary.py` with `scripts/vocabulary-terms.txt` and its allow table; `rename_list_checks.glossary_words` and `test_rename_list.py`; `tests/scripts/glossary_gaps.py`) run over the changed glossary, and each word list or test that must move moves, named in the unit's report | G5 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The glossary holds *binding* and *rig* (section 6), *adapter* and *plugin* (section 4), *resolution* and *realisation* (section 3) and *assessment* (section 5), each a row of the glossary's four cells with a gap word, and no other new entry; the first column of sections 8 and 9 is unchanged | D-2's test, with a planted fault for each missing entry, a misplaced one, a malformed row and a ninth entry |
| R-2 | The rows read as ruled: *outcome* says assessment pulls outcomes back; *ledger* and *memoryless* say *realisation*; *deployment* is a rig running on the custodian's facilities; `instance` reads *rig*, and a deployment where it runs at its fieldsite; the `tier, waiver` row reads `tier (for a guard's strength), waiver`; section 8's *measurement* row stays. None holds the old words | D-2's test, with a planted old phrase in each row |
| R-3 | Each entry and row traces to a ruling by time; each place the text departs from the ACE's draft is listed with its reason; no entry uses a retired name of section 9 or an avoided word of section 8 in the retired sense | D-8's trace table; a fresh vocabulary review of the glossary text by sense |
| R-4 | The chief engineer has approved the glossary text, verbally, and the approval is quoted with its time in `WP23-decisions.md`; the glossary's commit on `dev` is later than that row, and a unit that applies the new words merges after it (default 3) | The row; `git log` of `docs/vocabulary/glossary.md` against it |
| R-5 | In each owned file, every whole-word hit of *deployment*, *measurement*, *fitting*, *trajectory*, *step* and *realisation* is a kept row of D-3 with its reason (a deployment that runs on the facilities, a sensor's output, an everyday step, a trajectory of states); a hit of an old sense is renamed. The count of old-sense uses outside kept rows is zero | D-5's test; the sorted search run for each unit's files and once over the whole set; a fresh vocabulary review by sense |
| R-6 | Behaviour is unchanged: the syntax trees of every `.py` file under `spec/` and `tests/` equal Q23's with docstrings dropped, except each string constant that is prose (a `note=`, a message) and each section 9 name, which are rows of D-3; the generators' `--check` pass; the requirements' ids and statuses equal Q23's | An AST comparison against Q23 (the method of WP20's R-3); `scripts/check.sh --full`; the requirements modules' check |
| R-7 | The 24 files each have a verdict. Removed files are gone and under a row of the pruning list; reworded files name `contracts/adapter.md` and no longer the old path; kept files are decisions files, test data, this package's own records, or lists and rows whose subject is the move itself (default 4), each a row with its reason. The decisions files and the test are unchanged | D-7's test; `tests/scripts/test_pruning_list.py`; `git diff Q23` over the kept files |
| R-8 | The request holds the three parts, the glossary has no entry for CI/CD, CA/CP or the eight words, and each sentence of the request that says what CI/CD or CA/CP means cites a line of `MISSION-3.md` or an entry of `notes/mission-3/research/gaps.md`, with no definition added and no expansion of CA/CP asserted | D-2's test (no entry); inspection of the request by a fresh reviewer against the cited lines |
| R-9 | No slot or hookup contract changes: no contract invariant's id, status or meaning moves, and `spec/` has no change beyond R-6's rows | R-6's comparison; the invariant ids of `notes/mission-2/architecture/contracts/` compared with Q23's |
| R-10 | `scripts/check.sh --full` is green, with the vocabulary and identifier steps, over the changed glossary; each test or word list that moved is named | The check, in the gate worktree; CI on `dev` |
| R-11 | The method holds as in WP21: units of about 600 hand lines or fewer, test first with the red and green runs pasted, each reviewed fresh, a `ci/<unit>` branch run green before the merge to `dev`, no merged worktree or unit branch left, no package or unit id in added source lines, no `Co-Authored-By` or 'generated by' line | `git log` and the units' reports; `scripts/check.sh`; CI |

## Definition of good

- A designer, a reviewer or an agent reading the glossary meets the words the records and the specification use, each in the sense he ruled, and a word that is kept in an old sense says so.
- The checks are cheap and exact: each names file and word, and each kept row is a sense a reader can see.
- The request to him is one page he can answer in one sitting.

## Definition of good enough

- The seven entries and the changed rows are present (D-2 green, 88 entries), and the chief engineer's approval of the glossary text is recorded with its time.
- The count of old-sense uses of the five words in the owned files is zero outside kept rows (D-5 green), and each kept row has a reason.
- No tracked file names `contracts/surface.md` outside the kept rows; the 24 are sorted, each with one verdict (D-7 green; the pruning list has a row for each removal).
- The request exists with its three parts; no entry was written for CI/CD, CA/CP or the eight words.
- `scripts/check.sh --full` and CI on `dev` green; R-1 to R-11 met with the evidence listed.
- A fresh vocabulary review of the glossary text and the owned files, by sense, and a fresh review of the whole package bounded to R-1 to R-11, find no open defect.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above.

## Suggested units (the PM's call after approval; not a requirement)

- **U1**: the glossary text (D-1), the check first and red (D-2), the trace table and departures (the first part of D-8), D-9. The ACE sends the text to him; the unit merges to `dev` after his approval.
- **U2** (after the approval): the rename table and the sorted search (D-3), the check first (D-5), then the renames by script from the table in batches of files: `spec/` and `tests/` prose; the design set by folder; the current records. A changed ruling is one edit of the table.
- **U3** (does not wait for the approval; before U2's architecture batch): the 24 sorted and the check first (D-7), the removals with their pruning-list rows, the rewordings (D-6).
- **U4**: the request (the rest of D-8): the meaning of CI/CD and CA/CP from the mission and the research record, the candidates, the question, the eight words.
- **U5**: the package check, the fresh vocabulary review and the fresh whole-package review.

## Blast radius

Owned: `docs/vocabulary/glossary.md` and, for three definitions, `docs/vocabulary/crosswalk/crosswalk.ttl` and `crosswalk.md`; prose (docstrings, comments, prose strings) of `spec/` and `tests/`; the design set of `notes/mission-2/`; `notes/mission-3/documentation-scope.md`, `notes/architecture-practice.md`, `work-packages/README.md` and `work-packages/INDEX.md`; the files that cite the old path and are not kept (D-6); `work-packages/WP18-pruning-list.md` (new rows only); `scripts/check_vocabulary.py`, `scripts/vocabulary-terms.txt` and `scripts/vocabulary-allow.txt` where D-9 moves them; the new tests under `tests/scripts/`; and `work-packages/` for this package's own records. Not owned: the decisions files, the records of history, `notes/mission-3/research/`, `notes/mission-3/code-inventory.md`, `notes/directions/`, `MISSION-3.md`, `driver-log.md`, any slot or hookup contract's meaning, `pyproject.toml`, `uv.lock`, and anything outside the repository.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Q23** is `b73dfa2e`; the counts are whole-word lines at Q23, recomputed by each unit.
2. **Prose, not code names.** A rename covers docstrings, comments, prose strings and records; an identifier changes only where section 9 lists it. Identifiers that carry an old word and are not in section 9 are kept rows, and the rename record lists them for the ACE: the `Measurement` class and the tests named from it, the component map's `fitting` basis and `realisation` column, and the test class `Rig` (a custodian's identity fixture, another sense). *(default)*
3. **The gate's reading.** The glossary text goes to the chief engineer before the units that edit the glossary or apply its words merge to `dev`; the units that do not depend on it (U3, U4) merge when they pass. A change he makes to a word is then one edit of D-3's table. *(default)*
4. **Kept classes of the 24**: decisions files, test data, this package's own records, and records whose subject is the move itself or whose table a test reads as data (the pruning, carve and rename lists, the board's row of the move), verified by running the tests. A finished unit's brief or progress log is not relevant and is removed, with a pruning-list row. A design record, or a record a live reader or a test still reads, is reworded. *(default)*
5. **The crosswalk** takes the same words in its three definitions of *ledger*, *memoryless* and *outcome*, which repeat the glossary's, and is regenerated. The seven new words get no crosswalk row (it maps to outside standards). The text goes to him with the glossary text. *(default)*
6. **The glossary's header** gains one sentence saying the 29 Dec rulings are recorded in `MISSION-3-decisions.md`. *(default)*
7. **Kept rows** are keyed by file, word and count, never by line, as the identifier check's allow table is; the three new tests live in `tests/scripts/` with their helpers beside them, as the house practice is. *(default)*
8. **Sorting by sense.** *Step* is renamed only where it means one state update; a procedure's step and the lifecycle's step are kept. *Trajectory* is renamed where it means one run of play as moves and resolutions; a trajectory of states is kept. *Deployment* is kept where a rig runs on the custodian's facilities. *(default)*

## Open decisions (for the supervisor)

None. The gate on the glossary text is declared above (R-4), and his answer to the request (D-8) is an input to a later package. Every other item was resolved through the decision loop or is an *(default)* above.
