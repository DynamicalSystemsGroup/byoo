# WP20 — Scope of work: the vocabulary applied to the specification and the records

| | |
|---|---|
| **Status** | DRAFT (28 Dec 2026, 01:41, by the PM). Approved only by the recorded act below. Nothing in this package is executed before then, and its work starts only after WP19 is accepted |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP20-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP20-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP20-decisions.md`. The chief engineer's own act is his merge of milestone M6's pull request, which closes phase 0 |
| **Mission** | `MISSION-3.md`: G3, D-3, R-3; the glossary's sections 8 and 9 (`notes/mission-2/glossary-draft.md`); the closing plan's WP20 row (`work-packages/MISSION-2-closing-plan.md`); what WP19 hands over (`work-packages/WP19-carve-list.md`, at its lines on `binding`, `crew-stations.md`, `seat` and `knob`, and the leftover test words) and the ACE's call of 28 Dec 2026, 01:32 (`MISSION-3-decisions.md`) |

## Purpose

The glossary is byoo's vocabulary from Mission 3 on (approved 27 Dec 2026, 15:25), yet the specification, its tests and Mission 2's design records still speak the older words: a game's resolving of a move is `step`, an actuation is `land`, a reading is `observe`, a move's result is an `Outcome`, a game's declaration is a `ClassDecl`, the emulated world is a `Plant`, and the avoid list's words run through the prose. Phase 1's research and phase 3's design should start from a design that says what it means in the words the documentation will use, and R-3 asks for a check that keeps it so. This package applies the glossary's words to the specification, its tests and the design records, in place and without a change of behaviour, and adds the check that fails on a retired code identifier. It also settles what WP19 handed over: a `binding` term the records' glossaries lack, the 'Draft' status lines of six design records, and the moved code that kept its old names.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| Q2 | the `dev` head when the first unit branches, after WP19's acceptance (`WP19-decisions.md`); fixed by unit W0 and written in the rename list | The last state of the specification, tests and records before the renaming. The ids the kept battery collects at Q2 are saved as the baseline, as WP19's were. The design set (51 files at WP19's start) is recomputed at Q2, since WP19's last unit renames and rewords some |

## Goals

- **G1. The specification and its tests speak the glossary.** Each retired code name of the glossary's section 9 is replaced in `spec/` and `tests/`, in place, across identifiers (modules, classes, functions, parameters, attributes, fields, constants), file names, test names and the data the code reads (yaml keys, ids, figures' sources); and the avoid list's words (section 8) in names, strings and docstrings where they carry the sense the glossary retires. Behaviour is unchanged.
- **G2. The design records speak the glossary.** The 51-file design set that WP19's carve list classes as design (`notes/mission-2/` functional, logical and physical records, `architecture/README.md`, `architecture/contracts/*` and `architecture/glossary.md` among them) and its Mermaid figures use the glossary's words: a retired name or an avoided word is replaced where it carries the retired sense, and kept, with a row giving the glossary's reason, where the glossary keeps it in another sense. Records of history (dated reviews, sprint and trade-study records, audits, research notes, decisions files, drafts) are not edited.
- **G3. A check keeps it so.** A check fails on a retired code identifier, in the sense of mission R-3: `step`, `land`, `observe`, `Outcome`, `ClassDecl`, `Plant`, `.logging`, and the rest of section 9's retired-in-every-sense code names. It runs in `scripts/check.sh` (so in CI's checks job), and has a table of what it allows, each place with its reason.
- **G4. The glossaries are whole.** Every word the renamed code and records now use, that no glossary defines, is defined in the records' glossaries (`notes/mission-2/functional/glossary.yaml` and `logical/glossary.yaml`, with their `.md`) or is put to the chief engineer as a proposal for the approved glossary. `binding` comes first: there is `fitting` and `emulated world`, but no `binding`. The approved glossary itself is not edited.
- **G5. The six records say what they are.** The design records whose status line reads 'Draft' (`spec.md`, `board.md`, `FA-1.md`, `placement.md`, `crew-stations.md`, `test-design.md`) say what the decisions files record: accepted, by which package and when.
- **G6. Nothing lost, nothing weakened.** Each renamed name and each renamed test id has a row in a list, with the old form, the new and the commit that did it; every test keeps its assertions; every requirement keeps its id and status, with its `verified_by` re-pointed to the new test ids.

## Non-goals

- Changing the glossary. A word it does not decide goes to the ACE as a call (see "Calls W0 puts to the ACE"), and a new word goes to the chief engineer as a proposal (G4).
- Changing behaviour, contracts, the architecture's structure or its trade studies' outcomes. A rename that would change what a test asserts or what a contract says is not made: the name stays and the list says why.
- Records of history, the decisions files, `terminology-proposal.md`, the crosswalk and the glossary drafts: not edited. `MISSION-2.md` and `MISSION-2-primer.md` are closed; they are read as history and not amended (default 7).
- Documentation, `README.md`, `AGENTS.md` and the three figures of `docs/images/` (the site is phases 5 and 6; the front doors are phase 7's D-11): the check takes their paths when they are written, and R-3's fresh vocabulary review runs at those gates. Until then the mission's R-3 holds for the specification, tests and design records, and the draft says so openly.
- Moving the glossary and its crosswalk to the documentation source, which is WP21's last unit (`WP21-scope-of-work.md`, D-3), and rebuilding the crosswalk (its source is its own Turtle file).
- The other stale status lines (PD-1 to PD-10 read `proposed`, the architecture records read 'a proposal for review at M5'): they wait for the chief engineer's architecture review.
- Names that are neither retired nor on the avoid list, and any new feature, rewrite or tidying.
- Merges to `main`, tags, releases and settings: the chief engineer's.

## What is renamed, and what stays

The glossary's section 9 is the table of what changes, and section 8 the avoid list. Unit W0 turns both into one rename table with a replacement identifier for each row, fixed before any unit applies it. Every tracked file outside `spec/` and `tests/` is also sorted in W0, as design, history or "deferred to the gate that writes it" (for example `notes/architecture-practice.md`, `notes/directions/`, `notes/mission-3/`, the other `notes/mission-2/` records, `ORG.md`), so that no file is left unsorted.

| Kind of name | Rule |
|---|---|
| **Retired as a code name, in every sense** (`step`, `land`, `observe`, `ClassDecl`, `pairing`, `waiver`, `tolerance`, `processor`, `domain ontology`, `process ontology`, `event log`, `tracking`, `plant` as a code name; `Outcome` for a move's result) | The identifier is replaced everywhere it appears in code and data. In prose the hit is sorted by sense: the glossary itself uses *observe* and *step* as ordinary verbs and nouns, and those are kept, with a row |
| **Retired in one sense only** (answer, outcome, oracle, query, class, instance, logging, loss, surface, permit, finding, proposal, tier) | Each hit is sorted against the glossary's note: *renamed* where it carries the retired sense, *kept* where the glossary keeps the word (an oracle's answer, the world's outcome, a query inside the game, the custodian's logs, the governance surface), with a row for each kept kind. No word is renamed by pattern alone. A hit that the glossary does not decide is a call, settled before the unit that applies it, never left doubtful |
| **The picture's words** (`seat`, `knob`, `panel`, `instrument`, `interlock`) | Retired as code names: replaced in `spec/` and `tests/` (seat: a role at a stage, whose view is the listing; knob: action). In `crew-stations.md`, whose subject is the picture and which WP19 kept for it, they stay as the analogy's named rows; they are kept rows of the sorted search, not entries of the check, which scans only `spec/` and `tests/` |
| **The avoid list** (cause, effect, policy, ontology, protocol, control, institution, operator, socket, port, measurement, game form, skill, model, system, cooperative, optimise, maximise, win, score, gamify, autonomous, simulation mode, production mode) | Replaced where the glossary names the word to say instead; kept where the glossary defines or keeps the word (a player's *policy*, MCP's *protocol*, a *control system*, *measure* against *measurement*, *world model*, the ontology the user brings), or where an outside interface names it (the standard library's `logging`, pytest's `ids`): each a row |
| **Words that are neither** (`block`, `slot`, `hookup`, `role`) | Left |
| **History** | Not edited; the check does not scan it |

Identifiers get the glossary's word in code form (`step` becomes a name built on *resolving a move*, `land` one on *actuation*; the table fixes each). A glossary phrase that is not one identifier is settled by the ACE in W0, recorded in `WP20-decisions.md` before the unit that applies it.

### Calls W0 puts to the ACE

These are decided before their unit and recorded; none is decided by pattern. Any the ACE thinks the chief engineer should rule on becomes an open decision of this scope.

1. **`Port`** (`spec/functional/model.py:108`, and the `Block.inputs` and `Block.outputs` that hold it) and `socket`: the glossary says *port, socket → slot* for an interface to a store and a network port, and `slot` is a different thing in byoo (`spec/logical/slots.py`). Whether a block's port keeps its name as a different, structural sense, or takes another, is not decided by the glossary.
2. **`operator`** in `figures.py` and `crew-stations.md`: *participant* or *player*, by who is meant.
3. **`tier`**: the glossary says "none: a guard's strength (MUST, SHOULD)". The requirements' `tier` field is renamed by the call, or kept as a data field with its reason.
4. **`seat`, `knob`, `panel`, `instrument`** in `crew-stations.md`: kept as the picture's rows (as above), or renamed.
5. Any row of the table whose glossary phrase is not one identifier.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The rename list**, `work-packages/WP20-rename-list.md`: the table of names (old, new, the glossary row), the sorted search at Q2 over every tracked file and then over `spec/`, `tests/` and the design set (every hit with its kind: *renamed* or *kept* with the glossary's reason), each test id's old and new form, the disposition of each record, WP19's hand-over rows (`crew-stations.md`'s words, `sim_bound` and "simulator" if C6 leaves any, `binding`), and the totals; checked by `tests/scripts/test_rename_list.py`. It carries the marker `RENAME IN PROGRESS` until the last unit | G1, G2, G6 |
| D-2 | **The specification and its tests renamed**: `spec/` (functional, logical, physical) and `tests/`, files and data included | G1, G6 |
| D-3 | **The design records renamed**: the 51-file design set and its Mermaid figures (sources edited, renderings regenerated where the repository does so), the requirements yamls, and the component map and trace regenerated | G2, G6 |
| D-4 | **The vocabulary check**: a new identifier extractor (parameters, attributes, keyword arguments, fields, imports, module and file names, test names, yaml keys) on top of `scripts/check_vocabulary.py`'s machinery and its `--terms` file, with its terms file and allow table, a step in `scripts/check.sh` | G3 |
| D-5 | **The glossaries whole**: `binding` and any other gap the rename found defined in the records' glossaries, in the glossary's words, and `work-packages/WP20-glossary-proposals.md` putting to the chief engineer those that belong in the approved glossary | G4 |
| D-6 | **The status lines**: the six records' status lines restated from the decisions files | G5 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | No retired-in-every-sense code identifier (the terms file: those of G3 and the rename table's other such rows) remains in `spec/` or `tests/` in any kind of name (module, class, function, parameter, attribute, field, constant, file, test, yaml key). The allow table lists each place by file, term and count, with its reason (a kept sense, a quotation, an outside interface's own name), and each entry is still a hit of its own term | The vocabulary check run on the tree; a test that every allow entry is a live hit; a test that no transitional entry (an unrenamed file) remains |
| R-2 | The retired-in-one-sense words and the avoid list's words are absent from `spec/`, `tests/` and the design set in the retired sense, and every kept hit is a row of the list | The sorted search at the head, with an embedded script that prints "N hits, every one a kept row", run for each unit's files and once over the whole set |
| R-3 | Behaviour is unchanged and nothing is lost: the ids collected at the head are the baseline's ids as the list's rows map them, with none missing and none added without a row (the ids of this package's own checkers and tests are exempt, as WP19's were); every test body at the head equals its body at Q2 with the rename table applied, or differs in a listed way | The id comparison against `WP20-baseline-ids.txt` through the rows; an AST comparison of test bodies (the table applied to Q2's, against the head's); the full suite; `scripts/check.sh --full` |
| R-4 | The records agree with the code: each `verified_by` id exists, each name a record cites exists, the component map and trace are regenerated and byte-equal under `--check`, and the glossary and crosswalk checks pass | The generators' `--check`; the requirements module's own check; `scripts/check.sh` |
| R-5 | The check fails on a planted retired identifier of each kind (a function, a class, a parameter, an attribute, a keyword argument, a file name, a test name, a yaml key) and passes the tree; the existing `tests/test_check_vocabulary.py` still passes | Tests planting each, red first, in `tests/scripts/` |
| R-6 | Each replacement term of the rename table that no glossary defines is defined in a records' glossary or has a row in the proposals note; `binding` is defined | A test reading the table's replacement terms against the approved glossary's terms and the two `glossary.yaml` files; the proposals note |
| R-7 | The six status lines say accepted, by which package, when, and where the decisions files record it, with no 'Draft'; the records' own supersession statements are kept | A search of the six status lines; the lines against the decisions files |
| R-8 | The method holds as in WP19: units of about 600 lines or fewer (a rename made by script from the table is counted by the script and the table, and reviewed by sampling and by the id and body comparisons, not by the line), test first with the red and green runs pasted, each reviewed fresh, a `ci/<unit>` branch run green before merge to `dev` and `dev` green after, no merged worktree or unit branch left, no package or unit id in added source lines, no `Co-Authored-By` or 'generated by' line | `git log` and the units' reports; `scripts/check.sh`, `--full` at each gate; CI |
| R-9 | New prose in this package's documents uses the glossary's words, and a fresh vocabulary review by sense, of the specification, tests and design set at the head, finds no retired name or avoided word in the retired sense | The review's table of senses, one row per kind; a hit it finds is fixed before acceptance |

## Definition of good

- The specification, its tests and the design records read in one vocabulary, so that phase 1 and phase 3 are written in the words the documentation will carry, and a reader of the tests meets the names a reader of the glossary meets.
- The check is cheap and exact: it names file, line and term, and its allow table is short, each entry a kept sense.
- Where a retired word is kept for one sense, the reader can tell which, and the glossary says so.

## Definition of good enough

- D-1 to D-6 delivered; R-1 to R-9 met with the evidence listed.
- `WP20-rename-list.md` has no `RENAME IN PROGRESS` marker and no doubtful kind.
- `scripts/check.sh --full` and CI on `dev` green.
- A fresh review of the whole package, bounded to R-1 to R-9, finds no open defect.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. The package then waits for milestone M6, the chief engineer's merge.

## Suggested units (the PM's call after approval; not a requirement)

Test first; `dev` green at each merge. `spec/logical/step.py` and the other modules are read across all three folders, so the renames are cut by name, not by folder: a unit renames one retired name (or a few small ones) everywhere in the code, with its module, its tests' ids and the data files, and the records follow in later units. Script-made renames are reviewed as R-8 says.

- **W0**: Q2; the baseline ids; the rename table from sections 8 and 9 with each row's identifier (the ACE's calls above); the sorted search at Q2 over every tracked file; the rename list's skeleton and its checker; the design set recomputed at Q2.
- **W1**: the check (D-4): the extractor test first against planted names; the terms file; the allow table seeded with each not-yet-renamed file by path and term, each unit deleting the entries of what it renames, a test that none remains at the end; the `check.sh` step.
- **W2 and after, by name**: `step`, `land`, `observe`, `Outcome`, `ClassDecl`, `Plant` and the emulated world's names in `tests/support/`, `.logging`, then the other retired-in-every-sense names, then the one-sense words each by sense (answer, oracle, query, class, instance, loss, surface, permit, finding, proposal, tier), then the picture's words.
- **Records by folder**: functional, logical, physical (the component map and trace regenerated), architecture records and figures; the requirements yamls with the new test ids.
- **Glossaries and status lines** (D-5, D-6).
- **Last**: the list's totals, the hand-over, the final searches (R-2, R-9) and the package check.

Whole-word counts of the core names in `spec/` and `tests/` at the draft are `step` 916 lines in 97 files, `land` 276 in 61, `observe` 214 in 54, `ClassDecl` 155, `Plant` 110, `Outcome` 60, and the records add about 1,200 more for the core words, so the PM expects at least 14 units, and re-cuts them as WP19's grew from 8 to 15.

## Blast radius

Owned: `spec/`, `tests/`, the design set of `notes/mission-2/` and its figures' sources, `scripts/check_vocabulary.py`, its terms file and `scripts/check.sh` (CI runs `check.sh --checks`, so the workflow file is untouched), and `work-packages/` for this package's own records (the rename list, baseline, decisions, progress, board, briefs, the glossary proposals note). Not owned: the history records, the approved glossary, the crosswalk, other packages' decisions files, `MISSION-2*.md`, `docs/`, `README.md`, `AGENTS.md`, and anything outside the repository.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Q2** is the `dev` head when W0 branches, after WP19's acceptance, and the baseline is that head's collected ids (R-3).
2. **The rename table's identifiers** are chosen by W0 from the glossary's own entries (for example, a name built on *resolving a move* for `step`, on *actuation* for `land`, on *reading* or *observation* for `observe`); a row the glossary does not settle is a call to the ACE, recorded before its unit.
3. **Test ids and files are renamed with the names they carry**, by script from the table, each old and new id a row, so that R-3's comparison is mechanical. A test whose name has no retired word keeps its name.
4. **A hit is kept** where the glossary defines or keeps the word in the same row of section 8 or 9, or where an outside interface names it; the glossary's note is the row's reason. The retired meaning wins where a hit is doubtful, and the doubt is closed by a call.
5. **The check** extracts identifiers by Python's syntax tree (a new extractor: the existing script reads whole words from text, and its tree use covers only declared names of ordinary words), takes file and test names from paths and yaml keys from a loader walk, and reads the terms file `scripts/vocabulary-terms.txt` and the allow table beside it, which keys its entries by file, term and count, never by line. It scans `spec/` and `tests/` and takes the documentation's paths when they exist. The prose of the design records is checked by the sorted search and the fresh review (R-2, R-9), because a word kept in another sense is ordinary English that a script cannot tell apart.
6. **Moved code** (WP19's `tests/support/`, the seat views, `emulated_bind`) is renamed like the rest where a retired name remains, and the checks name it; `Plant` as the emulated world in test support is settled by the rename table, not by an exemption.
7. **`MISSION-2.md` is not amended.** The closing plan's WP20 row says it is, but Mission 2 closed at phase 3 by A-14 and is read as history; this is a departure from that row, stated here for the ACE. Likewise the row's "a check fails on any retired term in the renamed files" is met for identifiers by the check, and for prose by the sorted search and the review.
8. **The six status lines** say 'accepted' with the package and time the decisions files record (WP14c: the chief engineer's acceptance, 26 Dec 2026, 21:21; WP14d and WP15: 27 Dec 2026, 16:27, with A-14), keep the record's supersession statements, and are not otherwise edited.
9. **`binding`** is defined in the records' glossaries in the glossary's words (how a game's slots are filled: its hookups bound; `bind`; one binding whatever fills them; see *fitting* and *emulated world*); the proposals note puts it, and any other gap, to the chief engineer as an approved-glossary entry (term, meaning, aka, overlaps) for his ruling at his review.
10. **Requirement ids, statuses and counts do not change**; a requirement's text is reworded only where it carries a retired name, and `verified_by` ids are re-pointed by script.
11. **Figures**: Mermaid sources are edited and renderings regenerated where the repository does so; the listing figures (formerly the seat-view figures) change only by the rename, their file names, title, labels and class (amended by W17's D3, see the decisions file), their expected digests taken from an independent mechanical edit of the old figures and reproduced byte for byte by the generator, and their header names the generator where it lives, until the documentation generator takes them over. A caption mapping old names to new for a rendered figure with no source applies to `docs/images/` when its figures are touched (phase 6).
12. **The package check** (R-1 to R-9) and a fresh review of the whole package are run before the package goes to the ACE; each unit is reviewed fresh by a separate reviewer, as in WP19. Progress and board are kept as WP19's are (`WP20-progress.md`, newest first; `board.md`), and briefs go under `work-packages/briefs/`.

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop *(the defaults above await the ACE's one approval; the calls W0 puts to the ACE are recorded as they are made)*.
