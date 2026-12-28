# WP19 — Scope of work: the carve-back

| | |
|---|---|
| **Status** | DRAFT (27 Dec 2026, 19:10, by the PM). Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP19-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP19-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP19-decisions.md`. The chief engineer's own act is his merge of milestone M6's pull request, which closes phase 0 |
| **Mission** | `MISSION-3.md`: G2, D-2, R-2, and R-12's reckoning restated (the scope's R-9); the closing plan's section 1 (concepts 1, 3, 10), section 3 (what Mission 2's own design added) and its WP19 row (`work-packages/MISSION-2-closing-plan.md`) |

## Purpose

byoo does not know whether the world behind a game is real or emulated, and does not need to: "an ML pipeline doesn't" (27 Dec 2026, 08:46). Mission 2's design and executable specification nonetheless carry that context of use as code: a binding with a mode and a seal, an emulated world and its faults shipped beside the binding, seat views that picture the game as a flight simulator, and a verbose mode that is the custodian's log by another name. This package carves them out, so that phase 1's research and phase 3's design start from a design with one binding, and so that what is a way of using byoo moves to the documentation, where a user meets it as practice. Nothing is redesigned: the architecture keeps its structure, and the contracts are corrected later, by play.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| Q | the `dev` head when unit C0 branches (`f20257fd` as this scope is drafted; the scope, its approval and its records add documents only) | The last state of the specification, tests and records before the carve. Fixed by C0 and written in the carve list. The 1,899 ids the kept battery collects at Q are saved as the baseline |

## Goals

- **G1. One binding.** A game's declarations are the same whatever it is bound to. The binding has no mode, no seal and no flag that tells a test from a fieldsite, and accepts any filling that meets its slot's contract (mission G2 and R-2).
- **G2. The emulated world is test support.** The emulated world, its sensors and actuator, and its faults and drift leave the specification: they live only under test support and in the examples (mission R-2).
- **G3. What is practice leaves the design.** The seat views (the crew-station picture) and the verbose mode (the custodian's log) are no longer part of the specification or of its design records. Each is handed to the documentation by name (the closing plan's section 1, concepts 1, 3 and 10), and the custodian's log is what the step already raises, not a store byoo models.
- **G4. The records follow the specification.** The requirements, the design records, the proposed physical decisions PD-1, PD-5, PD-6 and PD-8, the component map and the core-size reckoning say what the carved specification says, with the architecture's structure unchanged.
- **G5. Nothing lost, nothing weakened.** Each carved item has a row in a list, with where it was, what it became and the commit that did it; each test that goes or moves is named; every behaviour that stays keeps its tests and their assertions.

## Non-goals

- Correcting the slot and hookup contracts, designing the log hookup or the custodian's log, and choosing among tools: phases 1 to 3. The log's form (PD-4's partitioned JSON Lines, the log-store binding C-B3) is left as it stands and flagged as touched by the carve.
- Applying the glossary's words to existing code and records (WP20). Moved code keeps its names; WP20 renames it in place. New prose in this package uses the glossary's words, and the list may quote the old names it removes.
- The documentation site and its generator (WP21 scopes; phase 6 builds). This package only hands over: it records what goes there and from which record.
- The base, the examples and any new behaviour (phases 4 and 5). Nothing is added to the specification except the check of R-2 and what a move requires.
- Moving the glossary and its crosswalk, redrawing the architecture or its diagrams, and changing the trade studies' outcomes. Records of history (dated reviews, sprint and trade-study records, audits, research notes, decisions files, `terminology-proposal.md`, the crosswalk and the glossary drafts) are not edited.
- The contexts of use are not forbidden to byoo's users. A game may be played in a test, in training or in operation; byoo cannot tell, and no code of byoo needs to.
- Merges to `main`, tags, releases and settings: the chief engineer's.

## What is carved, and what stays

The first column is the target; the inventory unit C0 builds the exact rows, with line ranges at Q.

| Item at Q | Carved to | Stays |
|---|---|---|
| **The mode and the seal**: `Bound.mode`, `MODES`, the seal and `_SEAL`, `RealSource`, `assert_simulator`; `bind`'s flight path and its refusals for a mode, a marker or a plant (`spec/logical/binding.py`); the battery helpers that mark and assert a simulator (`tests/logical/conftest.py`, `tests/physical/phys_kit.py`) | Folded into one `bind` that assembles the board from any fillings that meet their slots' contracts, and refuses one that does not, naming the slot and the fault | `bind` itself; the structural checks of each filling; `observe` as the binding's read |
| **The emulated world**: `Plant`, `emulated_world`, `Sensor`, `Actuator`, the kit-type checks in `bind`, and the faults and drift (`Stuck`, `Bias`, `Dropout`, `Noise`, `drifting`, `departing`; `spec/logical/faults.py`) | `tests/support/`, importable as `support`, with the tests that exercise them | The Protocols the slots state; the examples' own definitions under `spec/*/examples/` |
| **The seat views**: `spec/logical/seats.py`, its figures' generator and the seat-view figures' check | `tests/support/` as listing views, until the documentation generator (phase 6) takes them. The figures under `notes/mission-2/logical/figures/seat-view-*.mmd` stay and stay byte-equal | The listing (`spec/logical/listing.py`): what a player may do now, and why |
| **The verbose mode**: the instance setting χ, the block `verbose persistence`, the store `S_χ` / `verbose_store`, in the functional and logical specifications, their requirements and the component map | Removed. The step raises the same events and entries as before; they are what the custodian's log receives | The events and entries the step raises; the ledger (`logging rules`, `logging pipeline`), which is a slot, not a mode |
| **The records**: requirements that state the context of use (the functional requirements that name the verbose mode, FR-11, 12, 16, 33 to 36, 39, 40b, 46, 47, 62 to 64, 66, 68 and 70, and the logical ones LR-21, 22, 26, 27, 30, 31b, 33 to 38, 40 to 42, to be confirmed by C0); the design records that state it; PD-1, PD-5, PD-6 and PD-8 where they rest on the flight and simulator split or on the verbose store; the component map, trace and reckoning | Reworded, merged or withdrawn with the reason, ids kept; PD premises edited, status kept (`proposed`); the map regenerated | Every record's structure, ids and diagrams |

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The carve list**, `work-packages/WP19-carve-list.md`: Q and the baseline ids; one row per carved item (what, where it was with lines, what it became, the commit, the requirement ids touched, the tests removed, moved or added, by id); the records classed as design (carved) or history (kept, with the reason from the record's own status line); the hand-off to the documentation (each concept of the closing plan's section 1 that the carve touched, the record it left, and the page that will carry it) | G5, G3 |
| D-2 | **The specification carved**: one `bind`; the emulated world, faults and seat views in `tests/support/`; no verbose mode; the examples and tests that used them follow | G1, G2, G3 |
| D-3 | **The check of one binding**: a test that fails on any mode, seal or flag, on any import of the emulated world from `spec/`, and on emulated hookups outside `tests/` and the examples | G1, G2 |
| D-4 | **The records carved**: requirements (`requirements.yaml` and their rendering), the design records of the functional, logical, physical and architecture folders, PD-1, PD-5, PD-6 and PD-8, the component map and trace regenerated | G4 |
| D-5 | **The core-size reckoning restated** in the component map: the core's estimate after the carve, the extras' shown apart, each against the limit (mission R-12: 14,998 lines at `5dc1b1a0`), with no ruling invented | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Q is a commit on `dev` that is an ancestor of every carve commit, written in the list with the baseline ids (`WP19-baseline-ids.txt`) of `tests/functional`, `tests/logical`, `tests/physical` and `tests/scripts` at Q | `git merge-base --is-ancestor Q HEAD`; a fresh collection at Q equals the file |
| R-2 | There is one binding: no name of the mode, the seal, a real-source marker or the simulator assertion remains in `spec/` or `tests/` outside the list's quotations and the check's own table, and `bind` takes any filling that meets its slot's contract: a hand-written sensor and actuator that are not the emulated world's are bound and the game runs; one that lacks a contract method is refused naming the slot and the fault | A search for each retired name over `spec/` and `tests/`; two new tests, one for each half |
| R-3 | The emulated world is only test support: no module under `spec/` imports `support` or anything under `tests/`; the emulated world, sensors, actuator and faults are defined only under `tests/support/` and, where an example needs its own, under `spec/*/examples/` | An import-graph test (D-3), shown red against a planted import and a planted mode flag |
| R-4 | The emulated world, faults and seat views behave as before: the moved code is unchanged but for its imports (each moved file is a rename of at least 90% similarity in `git diff -M`, or its differences are listed), and the tests that exercise them move with them and pass with the same assertions | `git diff -M --stat Q HEAD` for the moved files; the moved tests' ids in the list |
| R-5 | The verbose mode is gone from the specifications and records: no setting χ, no `verbose persistence` block, no `S_χ` or `verbose_store` in `spec/`, the requirements, the design records or the component map; the step's events and entries are unchanged: the tests of what the step raises pass as before, and each test of persistence under the mode is removed with its requirement, by id | A search for the retired names; the unchanged step tests; the list's rows |
| R-6 | The battery is the baseline, less and plus what the list names: the collected ids at head equal the baseline's except each id the list names as removed (with the carve item that removed the behaviour it tested), moved (with the new id) or added; all pass. No test or assertion is weakened: an edited test keeps its assertions, with changed inputs only where a mode argument, a helper name or an import path moved | `pytest --collect-only -q` at Q and at head, compared by script with the list; the reviewer reads each edited test's diff |
| R-7 | The requirements follow: every requirement that stated the context of use is reworded, merged or withdrawn, in the list, with its reason; ids are kept and none is dropped silently; each requirement names tests that exist; the requirements' rendering equals what its generator makes from the yaml | `tests/logical/test_logical_requirements_glossary.py` and its functional counterparts; the list's rows against the yaml's `git diff` |
| R-8 | The design records and the proposed decisions follow: a search of the design set (the functional, logical, physical and architecture folders of `notes/mission-2/`, less the history set above) for the retired names returns only lines the list names as kept, with the reason; PD-1, PD-5, PD-6 and PD-8 are edited only where they rest on the split or the verbose store, their status stays `proposed`, and no scored choice is changed by this package | The reviewer's search, built from the list; `git diff Q HEAD` of each PD file read against its row |
| R-9 | The component map and the trace are regenerated from the specification and byte-equal to their generators; the reckoning restated (D-5) shows the core's estimate and the extras apart, and names the limit | `uv run` of the generators; `tests/physical`'s byte-equality tests |
| R-10 | What leaves the design is handed over: the list's hand-off names, for each concept of the closing plan's section 1 that the carve touched (concepts 1, 3 and 10 at least), the record it left and the page that will carry it | The reviewer compares the hand-off with the carve's removed text |
| R-11 | `scripts/check.sh`, `check.sh --full` and `check.sh --checks` pass at every merge and at the end; the crosswalk check passes; CI on `dev` is green on Linux at every merge and at the end | The three runs, output pasted; `gh run list --branch dev` |
| R-12 | Each unit is about 600 lines or fewer of edited and added lines (moved lines count as added), is test first for what it changes, and is reviewed fresh before it merges into `dev`. No `--amend`, no reset, no AI attribution; no worktree or unit branch left after the package | `git log`; the board; `git worktree list`; `check.sh`'s attribution step |
| R-13 | New prose in this package's records uses the glossary's words (`notes/mission-2/glossary-draft.md`, section 8's avoid list) and names no unit or work-package id in source | A fresh review of the diff for the avoided words; `grep` of `spec/` and `tests/support/` for package ids |

## Definition of good

- A designer reading the specification meets one binding and the contracts of the slots, and nothing in it says where a game will be played. The emulated world is plainly a test aid, next to the tests that use it. What the design no longer says about contexts of use, and about the crew's seats, is written down where it goes. The specification is smaller by what it did not need, and the carve list lets a reader find any removed line at Q in one command.

## Definition of good enough

- R-1 to R-13 met, with each check's output in the package's review; D-1 to D-5 delivered; CI on `dev` green at the head, on Linux; no unit open, and no worktree or branch left.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. The package then waits for milestone M6, the chief engineer's merge.

## Suggested units (the PM's call after approval; not a requirement)

Test first, about 600 edited and added lines each; `dev` green at each merge. The units that edit the same files go in sequence.

- **C0**: Q, the baseline ids, the carve list's skeleton with its rows found by search at Q (the inventory), the class of each record (design or history), and the check of one binding written with a "not yet carved" set that each later unit shrinks (the check fails if a listed module is already clean, so the set cannot be left behind).
- **C1**: the emulated world, sensors, actuator, faults and drift to `tests/support/`, with their tests; `bind` unchanged.
- **C2**: one `bind`: the mode, seal, marker, assertion and kit-type checks out; the battery helpers and the requirements that marked a simulator reworded.
- **C3**: the seat views to `tests/support/`; the listing keeps its own tests; the figures' check follows.
- **C4**: the verbose mode out of the functional and logical specifications, their tests and requirements (the largest in test edits; it may split by level).
- **C5**: the design records, PD-1, PD-5, PD-6 and PD-8, the component map and trace regenerated, the reckoning restated.
- **C6**: the list's totals, the hand-off, the final search; the "not yet carved" set empty.

C3 and C4 touch different files from C1 and C2 and can start once C0 is in, but each merges in turn.

## Blast radius

Owned: the files the carve list names, within `spec/` (`logical/`, `functional/`, `physical/`), `tests/` (`functional/`, `logical/`, `physical/`, the new `support/`), and the design records of `notes/mission-2/` that the list classes as design; `work-packages/WP19-carve-list.md` and `WP19-baseline-ids.txt`. Nothing else: not `pyproject.toml` (no dependency changes), the history set, `notes/inputs/`, `notes/directions/`, `notes/mission-3/`, `ORG.md`, the decisions files, `driver-log.md`, `.claude/`, nor the pages `README.md` and `AGENTS.md`.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Q** is the `dev` head when C0 branches, and the baseline is that head's collected ids (R-1).
2. **The emulated world's home** is `tests/support/` (importable as `support`, since `tests` is on the pytest path); its own tests sit beside it. `tests/` already holds the specification's battery, and `spec/` must not import from it (R-3).
3. **The seat views go to `tests/support/` for now**, as listing views, and the documentation generator (phase 6) takes them over. The seat-view figures are kept byte-equal, and their check moves with the generator.
4. **Moved code keeps its names**, the retired `Plant`, `step` and `Outcome` among them; WP20 renames in place. Moves are checked as renames of at least 90% similarity.
5. **The verbose mode is removed, not replaced.** The step's events and entries are the custodian's log; no log hookup is designed here (mission R-17 and PD-4 are phase 1 and 3's), and PD-4 is flagged in the list as touched.
6. **Requirements keep their ids.** A requirement the carve empties is withdrawn with its reason in the list and marked in the yaml; it is not renumbered or deleted silently.
7. **The design and history sets.** A record is history when its own status line says it is a dated review, sprint, trade-study record, audit, research note, decisions file or draft: not edited. The rest of the functional, logical, physical and architecture folders is design, and edited where it states the context of use. C0 classes each file, and the reviewer checks the class against the file.
8. **PD premises only.** PD-1, PD-5, PD-6 and PD-8 are edited where they rest on the flight and simulator split or the verbose store (adapters and stores as extras; the single bind); their tools, versions and scores are not touched, and they stay `proposed` for the phase-3 review (mission R-15).
9. **The check of one binding is a test** in the logical battery, not a new `check.sh` step, with the retired names and the allowed places in one table.
10. **A test goes only with the behaviour it tests.** It is removed with the carve item and requirement that removed the behaviour, by id in the list, never to make a run green.
11. **The extras are counted apart** in the restated reckoning, as the glossary's "such tools are components' own dependencies" and G7 of the mission read; the chief engineer's ruling on the count (WP15's open item) is not invented.
12. **Closing-plan figures** (about 95 lines for the mode and seal, 35 for the kit checks, 430 for the emulated world, 378 for the seat views, 330 for the separate flight path) are the starting estimates of the inventory, not requirements.

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop *(the defaults above await the ACE's one approval)*.
