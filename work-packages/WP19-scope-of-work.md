# WP19 — Scope of work: the carve-back

| | |
|---|---|
| **Status** | DRAFT (27 Dec 2026, 19:10, by the PM). Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP19-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP19-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP19-decisions.md`. The chief engineer's own act is his merge of milestone M6's pull request, which closes phase 0 |
| **Mission** | `MISSION-3.md`: G2, D-2, R-2, and the core-size reckoning restated (the scope's D-5); the closing plan's section 1 (concepts 1, 3, 10), section 3 (what Mission 2's own design added) and its WP19 row (`work-packages/MISSION-2-closing-plan.md`) |

## Purpose

byoo does not know whether the world behind a game is real or emulated, and does not need to: "an ML pipeline doesn't" (27 Dec 2026, 08:46). Mission 2's design and executable specification nonetheless carry that context of use as code: a binding with a mode and a seal, an emulated world and its faults shipped beside the binding, seat views that picture the game as a flight simulator, and a verbose mode, an on and off switch on what is the custodian's log. This package carves them out, so that phase 1's research and phase 3's design start from a design with one binding, and so that what is a way of using byoo moves to the documentation, where a user meets it as practice. Nothing is redesigned: the architecture keeps its structure, and the contracts are corrected later, by play.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| Q | the `dev` head when unit C0 branches (`f20257fd` as this scope is drafted; the scope, its approval and its records add documents only) | The last state of the specification, tests and records before the carve. Fixed by C0 and written in the carve list. The 1,899 ids the kept battery collects at Q are saved as the baseline |

## Goals

- **G1. One binding.** A game's declarations are the same whatever it is bound to. The binding has no mode, no seal and no flag that tells a test from a fieldsite, and accepts any filling that meets its slot's contract (mission G2 and R-2).
- **G2. The emulated world is test support.** The emulated world, its sensors and actuator, and its faults and drift leave the specification: they live only under test support and in the examples (mission R-2).
- **G3. What is practice leaves the design.** The seat views (the crew-station picture) and the verbose switch are no longer part of the specification or of its design records. Each is handed to the documentation by name (the closing plan's section 1, concepts 1, 3 and 10). The verbose mode is re-cast, as the closing plan says, as the custodian's event log: the step always hands its events and entries to the custodian's persisting hookup, and whether, how much and where the custodian keeps them is the custodian's. The step's structure is unchanged.
- **G4. The records follow the specification.** The requirements, the design records, the proposed physical decisions PD-1, PD-5, PD-6 and PD-8, the component map and the core-size reckoning say what the carved specification says, with the architecture's structure unchanged.
- **G5. Nothing lost, nothing weakened.** Each carved item has a row in a list, with where it was, what it became and the commit that did it; each test that goes or moves is named; every behaviour that stays keeps its tests and their assertions.

## Non-goals

- Correcting or adding slot and hookup contracts, designing the custodian's log, and choosing among tools: phases 1 to 3. The log's form (PD-4's partitioned JSON Lines, the log-store binding C-B3) is left as it stands. Where the kit's behaviour has no counterpart in a general filling, the carve keeps it as an optional capability a filling may have and records it for phase 3; no contract is added or changed here.
- Applying the glossary's words to existing code and records (WP20). Moved code keeps its names; WP20 renames it in place. New prose in this package uses the glossary's words, and the list may quote the old names it removes.
- The documentation site and its generator (WP21 scopes; phase 6 builds). This package only hands over: it records what goes there and from which record.
- The base, the examples and any new behaviour (phases 4 and 5). Nothing is added to the specification except the check of R-2 and what a move requires.
- Moving the glossary and its crosswalk, redrawing the architecture or its diagrams, and changing the trade studies' outcomes. The step keeps its twenty blocks and their wires: only the verbose switch leaves. Records of history (dated reviews, sprint and trade-study records, audits, research notes, decisions files, `terminology-proposal.md`, the crosswalk and the glossary drafts) are not edited.
- The contexts of use are not forbidden to byoo's users. A game may be played in a test, in training or in operation; byoo cannot tell, and no code of byoo needs to.
- Merges to `main`, tags, releases and settings: the chief engineer's.

## What is carved, and what stays

The first column is the target; the inventory unit C0 builds the exact rows, with line ranges at Q.

| Item at Q | Carved to | Stays |
|---|---|---|
| **The mode and the seal**: `Bound.mode`, `MODES`, the seal and `_SEAL`, `RealSource`, `assert_simulator`; `bind`'s flight path and its refusals for a mode, a marker or a plant (`spec/logical/binding.py`); the battery helpers that mark and assert a simulator (`tests/logical/conftest.py` `simulator_bind`, `tests/physical/phys_kit.py`) |  Folded into one `bind` that assembles the board from any fillings, with no check of a filling's type or origin. What the kit provides beyond reading and writing (the copy that lets the listing read apart, the actuator's clock exclusion) stays as optional capabilities a filling may have, found by what it offers | `bind` itself; the board it assembles; the checks of the declarations; `observe` as the binding's read |
| **The emulated world**: `Plant`, `emulated_world`, `Sensor`, `Actuator`, the kit-type checks in `bind`, and the faults and drift (`Stuck`, `Bias`, `Dropout`, `Noise`, `drifting`, `departing`; `spec/logical/faults.py`) | `tests/support/`, importable as `support`, with the tests that exercise them. `Key`, which `clock.py` imports from `faults`, and any other name the spec keeps, stay in the specification. The harness's helper binds only emulated fillings and asserts it, so that the guarantee `assert_simulator` gave (no test reaches a real system) lives in the test harness | The examples' own definitions under `spec/*/examples/`; the clock sensor and the custodian's stamper |
| **The seat views**: `spec/logical/seats.py`, its figures' generator and the seat-view figures' check | `tests/support/` as listing views, until the documentation generator (phase 6) takes them. The figures under `notes/mission-2/logical/figures/seat-view-*.mmd` stay byte-equal, and the figure folder's check of the specification leaves them to the generator's own check. `crew-stations.md`, the picture's record, stays in place with a note at its head that the seat views are documentation, and its checks move with the seat views | The listing (`spec/logical/listing.py`): what a player may do now, and why |
| **The verbose switch**: the instance setting χ and its on and off, in the functional and logical specifications (`minimal(verbose=...)` and the like), their requirements and the component map | Removed. The block `verbose persistence` always runs, and the store `S_χ` (`verbose_store`) is the custodian's event log; the custodian's persisting hookup stays | The twenty blocks and their wires; the events and entries the step raises; the custodian's hookup; the ledger (`logging rules`, `logging pipeline`), which is a slot, not a mode |
| **The records**: requirements that state the context of use (FR-11, 16, 35, 36, 62 and 63, and LR-6c, 21, 26, 31b, 33, 35 to 38 and 40 to 42, to be confirmed by C0; the requirements that only cite the block or its tests (FR-12, 33, 34, 39, 40b, 46, 47, 64, 66, 68, 70; LR-22, 27, 30, 34) change only their test references); the design records that state it; PD-6 where it rests on the flight and simulator split, and PD-1, PD-5 and PD-8 where the closing plan has them keep adapters and stores as extras; the component map, trace and reckoning | Reworded to what remains, ids kept; PD premises edited, status kept (`proposed`); the map regenerated where it is generated | Every record's structure and ids; the diagrams, but for the labels the verbose switch and the seat views carried |

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The carve list**, `work-packages/WP19-carve-list.md`: Q and the baseline ids; one row per carved item (what, where it was with lines, what it became, the commit, the requirement ids touched, the tests removed, moved or added, by id); the records classed as design (carved) or history (kept, with the reason from the record's own status line); the hand-off to the documentation (each concept of the closing plan's section 1 that the carve touched, the record it left, and the page that will carry it) | G5, G3 |
| D-2 | **The specification carved**: one `bind`; the emulated world, faults and seat views in `tests/support/`; no verbose switch; the examples and tests that used them follow | G1, G2, G3 |
| D-3 | **The check of one binding**: a test that fails on any mode, seal or flag, on any import of the emulated world from `spec/`, and on emulated hookups outside `tests/` and the examples | G1, G2 |
| D-4 | **The records carved**: requirements (`requirements.yaml` and their rendering), the design records of the functional, logical, physical and architecture folders, PD-1, PD-5, PD-6 and PD-8, the component map and trace regenerated where they are generated | G3, G4 |
| D-5 | **The core-size reckoning restated** in the component map's decision lines: the core's estimate after the carve, the extras' shown apart, each against the limit (mission R-12: 14,998 lines at `5dc1b1a0`), with the baseline label saying the first mission's engine is read at `b19acf7a`, and no ruling invented | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Q is a commit on `dev` that is an ancestor of every carve commit, written in the list with the baseline ids (`WP19-baseline-ids.txt`) of `tests/functional`, `tests/logical`, `tests/physical` and `tests/scripts` at Q | `git merge-base --is-ancestor Q HEAD`; a fresh collection at Q equals the file |
| R-2 | There is one binding: no name of the mode, the seal, a real-source marker or the simulator assertion remains in `spec/` or `tests/` outside the check's own table, and `bind` checks no filling's type or origin: a hand-written sensor and actuator that are not the emulated world's are bound, the game runs and its listing reads. The table of retired names is fixed by C0 from the inventory and shown in C0's report; a word with another sense (a listing's "mode" in prose) is excluded by naming the file and the line | A search for each name in the table over `spec/` and `tests/`; a new test with a stand-in filling |
| R-3 | The emulated world is only test support: no module under `spec/` imports `support` or anything under `tests/`; the emulated world, sensors, actuator and faults are defined only under `tests/support/` and, where an example needs its own, under `spec/*/examples/` | An import-graph test (D-3), shown red against a planted import and a planted mode flag |
| R-4 | The emulated world, faults and seat views behave as before: the moved code is unchanged but for its imports (each moved definition's syntax tree equals its source's, but for imports, checked by script or `git diff --color-moved`; every difference is listed), and the tests that exercise them move with them and pass with the same assertions | The reviewer's comparison of each moved definition with its source at Q; the moved tests' ids in the list |
| R-5 | The verbose switch is gone from the specifications and records: no instance setting χ and no `verbose` argument in `spec/` or `tests/`; the step still has its twenty blocks and 47 wires (`tests/functional/test_byoo_step.py`, `tests/logical/test_logical_core.py` unchanged in what they assert), and the block always persists through the custodian's hookup; the tests of what the step raises pass as before, and each test of the switched-off case (nothing persisted) is removed with the behaviour, by id | A search for the setting and the argument; the unchanged shape tests; the list's rows |
| R-6 | The battery is the baseline, less and plus what the list names: the collected ids at head equal the baseline's except each id the list names as removed (with the carve item that removed the behaviour it tested), moved (with the new id) or added; all pass. No test or assertion is weakened: an edited test keeps its assertions, with changed inputs only where a mode or verbose argument, a helper name or an import path moved | `pytest --collect-only -q` at Q and at head, compared by script with the list, over the four folders and `tests/support/`; the reviewer reads each edited test's diff |
| R-7 | The requirements follow: every requirement that stated the context of use is reworded to what remains, in the list, with its reason; ids are kept and none is dropped or withdrawn (the requirements' statuses are not extended; a requirement that cannot be reworded goes to the ACE); each requirement names tests that exist; the requirements' rendering equals what its generator makes from the yaml | `tests/logical/test_logical_requirements_glossary.py` and its functional counterparts; the list's rows against the yaml's `git diff` |
| R-8 | The design records and the proposed decisions follow: a search of the design set (the functional, logical, physical and architecture folders of `notes/mission-2/`, less the history set above) for the retired names returns only lines the list names as kept, with the reason; PD-6 is edited where it rests on the split, PD-1, PD-5 and PD-8 only to state what ships in the core and what is an extra, as the closing plan has it, and PD-4 only where its text names the switch; their status stays `proposed`, and no tool, version or score is changed by this package | The reviewer's search, built from the list; `git diff Q HEAD` of each PD file read against its row |
| R-9 | The component map and the trace are regenerated from the specification where they are generated, and byte-equal to their generators; the hand-written decision lines restate the reckoning (D-5), showing the core's estimate and the extras apart and naming the limit | `uv run` of the generators; `tests/physical`'s byte-equality tests |
| R-10 | What leaves the design is handed over: the list's hand-off names, for each concept of the closing plan's section 1 that the carve touched (concepts 1, 3 and 10 at least), the record it left and the page that will carry it | The reviewer compares the hand-off with the carve's removed text |
| R-11 | `scripts/check.sh`, `check.sh --full` and `check.sh --checks` pass at every merge and at the end; the crosswalk check passes; CI on `dev` is green on Linux at every merge and at the end | The three runs, output pasted; `gh run list --branch dev` |
| R-12 | Each unit is about 600 lines or fewer of edited and added lines (moved lines count as added), is test first for what it changes, and is reviewed fresh before it merges into `dev`. No `--amend`, no reset, no AI attribution; no worktree or unit branch left after the package | `git log`; the board; `git worktree list`; `check.sh`'s attribution step |
| R-13 | New prose in this package's records uses the glossary's words (`notes/mission-2/glossary-draft.md`, section 8's avoid list) and names no unit or work-package id in source | A fresh review of the diff for the avoided words; `grep` of `spec/` and `tests/support/` for package ids |

## Definition of good

- A designer reading the specification meets one binding and the contracts of the slots, and nothing in it says where a game will be played. The emulated world is plainly a test aid, next to the tests that use it. What the design no longer says about contexts of use, about the crew's seats and about a verbose switch is written down where it goes. The specification is smaller by what it did not need, and the carve list lets a reader find any removed line at Q in one command.

## Definition of good enough

- R-1 to R-13 met, with each check's output in the package's review; D-1 to D-5 delivered; CI on `dev` green at the head, on Linux; no unit open, and no worktree or branch left.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. The package then waits for milestone M6, the chief engineer's merge.

## Suggested units (the PM's call after approval; not a requirement)

Test first, about 600 edited and added lines each; `dev` green at each merge. The units that edit the same files go in sequence.

- **C0**: Q, the baseline ids, the carve list's skeleton with its rows found by search at Q (the inventory: every cross-import the move breaks, among them `Key` from `faults` into `clock.py`, the `bd.` re-exports in about 20 test files, and the two tests that read `faults.py` by path), the class of each record (design or history), the table of retired names, and the check of one binding written with a "not yet carved" set that each later unit shrinks (the check fails if a listed module is already clean, so the set cannot be left behind).
- **C1**: one `bind`: the mode, seal, marker, assertion and kit-type checks out, the kit's extra behaviour kept as optional capabilities, the harness helper that binds only emulated fillings; the requirements that marked a simulator reworded. The kit stays in `spec/` until C2.
- **C2**: the emulated world, sensors, actuator, faults and drift to `tests/support/`, with their tests and the cross-imports C0 listed.
- **C3**: the seat views to `tests/support/`, the figure folder's check, the listing's own tests, `crew-stations.md`'s note.
- **C4**: the verbose switch out of the functional and logical specifications, their tests and requirements (it may split by level).
- **C5**: the design records, PD-1, PD-4 (where it names the switch), PD-5, PD-6 and PD-8, the component map and trace regenerated, the reckoning restated.
- **C6**: the list's totals, the hand-off, the final search; the "not yet carved" set empty.

C1 and C2 go in that order: `bind` stops using the kit before the kit leaves. C1 and C2 may split by file (the moved part of `test_logical_binding.py` is large).

C3 and C4 touch different files from C1 and C2 and can start once C0 is in, but each merges in turn, and C4 waits for C1 where they share `tests/logical/conftest.py`.

## Blast radius

Owned: the files the carve list names, within `spec/` (`logical/`, `functional/`, `physical/`), `tests/` (`functional/`, `logical/`, `physical/`, the new `support/`), and the design records of `notes/mission-2/` that the list classes as design; `work-packages/WP19-carve-list.md` and `WP19-baseline-ids.txt`. Nothing else: not `pyproject.toml` (no dependency changes), the history set, `notes/inputs/`, `notes/directions/`, `notes/mission-3/`, `ORG.md`, the decisions files, `driver-log.md`, `.claude/`, nor the pages `README.md` and `AGENTS.md`.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Q** is the `dev` head when C0 branches, and the baseline is that head's collected ids (R-1).
2. **The emulated world's home** is `tests/support/` (importable as `support`, since `tests` is on the pytest path); its own tests sit beside it. `tests/` already holds the specification's battery, and `spec/` must not import from it (R-3).
3. **The seat views go to `tests/support/` for now**, as listing views, and the documentation generator (phase 6) takes them over. The seat-view figures are kept byte-equal; the specification's figure folder check ignores `seat-view-*.mmd`, and the generator's own check compares them. `crew-stations.md` stays with a note at its head.
4. **Moved code keeps its names**, the retired `Plant`, `step` and `Outcome` among them; WP20 renames in place. Moves are checked as renames of at least 90% similarity.
5. **The verbose mode is re-cast as the custodian's event log, as the closing plan's WP19 row says** (the PM's reading, put to the ACE with this list). The switch χ and its two settings go; the block `verbose persistence` stays and always hands the raw events and entries to the custodian's persisting hookup, and `S_χ` is read as the custodian's log. The twenty blocks, their wires, the custodian's hookup and the figures' structure are unchanged. The functional examples that read the persisted record keep reading it, through an emulated log in test support. No log hookup is designed here (mission R-17 and PD-4 are phase 1 and 3's).
6. **Requirements keep their ids and none is withdrawn.** A requirement the carve changes is reworded to what remains, and the list says why; the yaml's statuses are not extended.
7. **The design and history sets.** A record is history when its own status line says it is a dated review, sprint, trade-study record, audit, research note, decisions file or draft: not edited. The rest of the functional, logical, physical and architecture folders is design, and edited where it states the context of use. C0 classes each file, and the reviewer checks the class against the file.
8. **PD premises only.** PD-6 is edited where it rests on the flight and simulator split (the single bind); PD-1, PD-5 and PD-8 only to state what ships in the core and what is an extra (SQLite held state behind an in-memory default; the lazy-import split going with the representation library), as the closing plan's WP19 row says; PD-4 only where it names the switch. Their tools, versions and scores are not touched, and they stay `proposed` for the phase-3 review (mission R-15).
9. **The check of one binding is a test** in the logical battery, not a new `check.sh` step, with the retired names and the allowed places in one table; it reuses the import scanner of `tests/physical/test_phys_unit_import_graph.py`. Files under `tests/support/` keep basenames unique across `tests/` (`tests/test_unique_test_basenames.py`).
10. **A test goes only with the behaviour it tests.** It is removed with the carve item and requirement that removed the behaviour, by id in the list, never to make a run green.
11. **The extras are counted apart** in the restated reckoning, as the glossary's "such tools are components' own dependencies" and G7 of the mission read; the chief engineer's ruling on the count (WP15's open item) is not invented.
12. **Closing-plan figures** (about 95 lines for the mode and seal, 35 for the kit checks, 430 for the emulated world, 378 for the seat views, 330 for the separate flight path) are the starting estimates of the inventory, not requirements. The `bind` that remains is described in the list: its one signature, and what became of the kit-dependent copy for reading apart.

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop *(the defaults above await the ACE's one approval)*.
