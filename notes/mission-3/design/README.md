# The design record

## What this record is

This is D-6, phase 3's design record. It was opened by the first five requests to the chief engineer (R-15), one per batch, that put each design question and notice of the phase to him in plain options, with the pinned test that shows today's behaviour and what each ruling would change; three requests followed (6 to 8: the studies' findings, the potentials and the sequencing engine), and the Batches table lists all eight. Later packages extend it: the packages that apply his rulings keep this index, and the trade studies close it. This index lists the twenty items of the first five batches (the Items table; the questions of batches 6 to 8 are outside them, in the Findings table and the Batches table), where each stands, and the form that every request keeps; the check `tests/scripts/test_design_record.py` reads that form. The record fixes no contract. It cites a contract by its id and Version and the specification by path and symbol, never by line.

## The kinds

Each item has one kind.

- **change**: a change to an existing slot or hookup contract. It goes to his review.
- **new**: a contract where none exists. It goes to his review.
- **ruling**: a design question that his ruling settles before any contract text is written, and which may need the glossary.
- **none**: no contract changes. A notice in the batch's request gives the reason and shows him each edit to the specification that phase 3 will make.

## The sittings

He rules the first five batches in two sittings: batch 1 first, since question 1.1 bears on 1.2 and question 1.4 on 3.1, then batches 2 to 5 together. The first sitting was held on Wed 30 Dec 2026: he ruled 1.2, 1.3 and 1.4 at 13:10, and 1.1, asked again with reconciled options, at 13:33. The second sitting was held on the same day: he ruled 2.1, 2.2, 3.1 and 4.1 at 14:17, 4.2 to 4.5 at 14:30, and 4.6, 5.1 and 5.2 at 14:35, where F6's notice was also shown; every item is now ruled, and the ten items of batches 4 and 5 are applied.

## Items

Ids F1 to F6, Q1 to Q9 and X1 to X7 are the examples and research records' own; RK is the typed result of a move. The ruling cell is `asked` until he rules, then the time of the ruling; the status is `asked`, `ruled` or `applied`.

| id | name | source | kind | contract touched | question | ruling | status |
|---|---|---|---|---|---|---|---|
| Q1 | the laws of motion have no owner | examples record | change | C-P1 (Version 0.3); C-K2 (Version 0.3) (C-K2.5, C-K2.7); C-B1 (Version 0.3); `spec/logical/declarations.py::GameDeclaration`, `spec/logical/declarations.py::Action` | 1.1 | Wed 30 Dec 2026, 13:33 | applied |
| X7 | a guard cannot read the move's parameters | examples record (discovery) | change | C-P2 (Version 0.4); C-B5 (Version 0.4) (C-B5.4, C-B5.6, C-B5.9); `spec/functional/base.py::Belief` | 1.2 | Wed 30 Dec 2026, 13:10 | applied |
| F1 | a rule's guard may be undetermined | examples record and research record | change | C-P2 (Version 0.4) (C-P2.5); C-K2 (Version 0.3) (C-K2.3, C-K2.4, C-K2.8); C-B5 (Version 0.4) (C-B5.9); `spec/logical/declarations.py::Condition`, `spec/logical/components.py::state_check` | 1.3 | Wed 30 Dec 2026, 13:10 | applied |
| Q8 | why a coupling cannot be determined | examples record | new | none for the coupling slot, which no contract declares (Mission 2's contracts for couplings join two parts); C-P2 (Version 0.4) (C-P2.5); C-K2 (Version 0.3) (C-K2.3, C-K2.4, C-K2.8: C-K2 declares the condition a rule's guard names and gives it three readings); C-B5 (Version 0.4) (C-B5.9: refuses a reading that cannot be determined); `spec/logical/declarations.py::Condition` | 1.3 | Wed 30 Dec 2026, 13:10 | applied |
| F2 | a grant names a stage | examples record and research record | change | C-K1 (Version 0.2) (C-K1.4: a grant names no stage); C-P5 (Version 0.2); `spec/logical/declarations.py::Roles`, `spec/logical/components.py::role_check` | 1.4 | Wed 30 Dec 2026, 13:10 | applied |
| F6 | a metric's range has a silent default | examples record and research record | none | none: C-P3 (Version 0.1) already requires a range and refuses its absence (C-P3.3); `spec/logical/declarations.py::Metric` departs from it | notice 2 | Wed 30 Dec 2026, 14:35 | ruled |
| X1 | the potential, exact or ordinal | examples record (discovery) | ruling | C-P3 (Version 0.1); the glossary's potential leaves it open | 2.1 | Wed 30 Dec 2026, 14:17 | ruled |
| X2 | a move that leaves the mover's cost unchanged is admitted | examples record (discovery) | change | C-P3 (Version 0.1) (C-P3.5, F-B18: a weighting that does not rise); C-K4 (Version 0.2) (C-K4.3, C-K4.4, C-K4.7); `spec/logical/oracles.py::rule_holds` | 2.2 | Wed 30 Dec 2026, 14:17 | ruled |
| X3 | the weights name a metric, not a mover | examples record (discovery) | change | C-P3 (Version 0.1) (C-P3.5); C-K4 (Version 0.2); `spec/logical/declarations.py::Rule` | 2.2 | Wed 30 Dec 2026, 14:17 | ruled |
| Q9 | what keys a playbook | examples record | new | C-P6 (Version 0.1) (the new playbook contract; no revision line: it began there); C-B5 (Version 0.5) (C-B5.3, the listing's guidance, with the plays a row meets); `spec/logical/listing.py` | 3.1 | Wed 30 Dec 2026, 14:17 | applied |
| F3 | a reading's how and when | examples record and research record | change | C-B1 (Version 0.4); `spec/functional/base.py::Read`, `spec/logical/binding.py::observation` | 4.1 | Wed 30 Dec 2026, 14:17 | applied |
| F4 | the source is a label, not a proof | examples record and research record | ruling | C-B1 (Version 0.4); `spec/functional/base.py::Read`, `spec/logical/binding.py::bind` | 4.2 | Wed 30 Dec 2026, 14:30 | applied |
| Q2 | a late or lost receipt, and a retry's identity | examples record and research record | change | C-B1 (Version 0.4) (the conditional write and its receipt); C-B5 (Version 0.6) (C-B5.14 to C-B5.16); `spec/functional/base.py::MoveResult`, `spec/logical/components.py::advance` | 4.3 | Wed 30 Dec 2026, 14:30 | applied |
| RK | the typed result of a move | phase 3 row of `MISSION-3.md`; `WP25-decisions.md` | change | C-B5 (Version 0.6) (the typed results); `spec/functional/base.py::MoveResult`, `spec/functional/base.py::Reply` | 4.4 | Wed 30 Dec 2026, 14:30 | applied |
| X4 | the second badge while a receipt is dropped | examples record (discovery) | change | C-B1 (Version 0.4); C-B5 (Version 0.6) (C-B5.14 to C-B5.16); `spec/functional/base.py::HeldState` | 4.5 | Wed 30 Dec 2026, 14:30 | applied |
| X5 | a late receipt has no input | examples record (discovery) | change | C-B1 (Version 0.4); C-B5 (Version 0.6) (C-B5.14 to C-B5.16); `spec/functional/base.py::MoveResult` | 4.5 | Wed 30 Dec 2026, 14:30 | applied |
| Q3 | an oracle never acts on the world | research record | ruling | C-B2 (Version 0.2); `spec/logical/oracles.py::execute` | 4.6 | Wed 30 Dec 2026, 14:35 | applied |
| Q7 | ledger integrity across entries | examples record and research record | change | C-P4 (Version 0.3); C-B3 (Version 0.5) (the envelope); `spec/functional/base.py::entry`, `spec/functional/base.py::intact`, `spec/logical/declarations.py::LogRule` | 5.1 | Wed 30 Dec 2026, 14:35 | applied |
| X6 | a chain check over several entries | examples record (discovery) | change | C-B3 (Version 0.5); C-P4 (Version 0.3) (C-P4.1, C-P4.4); `spec/functional/base.py::intact` | 5.1 | Wed 30 Dec 2026, 14:35 | applied |
| F5 | the logs' persistence binding | research record | change | C-B3 (Version 0.5); C-P4 (Version 0.3); `spec/logical/components.py::Custodian`, `spec/functional/byoo.py` | 5.2 | Wed 30 Dec 2026, 14:35 | applied |

## Batches

| batch | request | sitting | sent | contract area | questions | notices |
|---|---|---|---|---|---|---|
| 1 | 1-declaration.md | first | `af18d1ab` | the game's declaration: world model, rules, roles, couplings (C-P1, C-P2, C-P5, C-K1, a join titled a coupling; a new contract for the glossary's coupling) | 4 | 0 |
| 2 | 2-metrics.md | second | `e2bc5b4d` | metrics (C-P3, C-K4) | 2 | 1 |
| 3 | 3-playbooks.md | second | `e2bc5b4d` | playbooks (a new playbook contract; C-B5.3) | 1 | 0 |
| 4 | 4-hookups.md | second | `e2bc5b4d` | hookups: sensor, actuator, oracle (C-B1, C-B2, C-B5) | 6 | 0 |
| 5 | 5-ledger-and-logs.md | second | `e2bc5b4d` | the ledger and the logs (C-P4, C-B3) | 2 | 0 |
| 6 | 6-phase-3-findings.md | third | `4ad2f97e7` | the findings of the phase 3 studies and two glossary words (C-P1, C-P2, C-B1, C-B2, C-B3, C-B5, the glossary) | 14 | 0 |
| 7 | 7-potentials.md | fourth | `8ef8de21d` | rules on a move's expected change in potential: the potentials check's gaps (C-P3, C-K4) | 1 | 0 |
| 8 | 8-sequencing.md | fifth | `e3ef5c452` | the sequencing engine (C-P2, C-P4, C-B1, C-B3, C-B5) | 6 | 0 |

The `sent` cell is the short commit at which the batch's request was put to him, or `unsent`; the commit is named by a row of `work-packages/MISSION-3-decisions.md` whose title says sent. A request is a record of what he was asked: the check reads a sent request, and the index's contract cells for its items, at that commit, together with the contracts, `spec/` and the examples record as they stood there, so a later Version or test rename leaves it green. The live request may differ from the sent one only by one added `| **Ruled** |` row.

The requests are in `notes/mission-3/design/requests/`. Totals: fifteen questions and one notice; by kind, change 14, new 2, ruling 3, none 1. Items that share a question share its place: F1 with Q8 (1.3), X2 with X3 (2.2), X4 with X5 (4.5), Q7 with X6 (5.1). Batch 6 is outside the twenty items: its fourteen findings are the Findings table's rows whose Request cell names a question of request 6, each in exactly one question. Batch 6: 14 findings in 14 questions, no notice, put to him in a third sitting (his next session, with the items for his sight). Batch 7: 1 question, no notice, settling P1 and P2 of `potentials-check.md` (item 2, reopened Thu 31 Dec 2026, 08:32), put to him in a fourth sitting with the text that applies request 6's rulings; it is outside the twenty items and the Findings table. He ruled 7.1 at 09:51 in that sitting, and request 7's Ruled row says where the ruling lands. Batch 8: 6 questions, no notice, put to him in a fifth sitting with WP30's text (`notes/mission-3/design/sequencing.md`; the trace `work-packages/WP30-U3-trace.md`): six of the Findings rows in five questions (8.1 to 8.5), and one question outside the twenty items and the Findings table (8.6, WP31-decisions, 10:07); it closes with the points sent for his explicit sight that ask nothing. 8.1, which he did not rule (Thu 31 Dec 2026, 12:58), goes back to him with an option sheet, `notes/mission-3/design/sheets/8.1-chain-options.md`. 8.5, which he ruled at 14:46, leaves the ledger event's wrapper a new word, which goes to him with candidates, `notes/mission-3/design/sheets/8.5-wrapper-word.md`, and the three questions his rulings on 8.4 and 8.6 leave open with a sheet of their own, `notes/mission-3/design/sheets/8-followups.md`. Every question of batch 8 is now ruled: 8.2 and 8.3 at 12:58, 8.4, 8.5's option and 8.6 at 14:46 (8.4's *execute* read at 15:00), 8.1, 8.5's word and the three follow-ups in the sixth sitting (15:47), and the five points those rulings left in the seventh (17:16); the texts were approved as written at 12:58, 15:47, 17:16 and, in the eighth sitting, 18:23. Request 8's Ruled row says where each ruling lands.

## The form of a request

A request is one file, `requests/<batch>-<area>.md`, with a heading for each question and each notice. The check reads these rules.

A question has a heading `### n.m <name>`, where n is the file's batch, and six bold labels in this order, each written `**Label.**` at the start of a line.

- **Items.** The ids the question settles.
- **Contract.** Each contract id with its current Version, written `C-xx (Version n)` and equal to that contract's Version line, and the `spec/` symbols as `path::Symbol`. Where no contract applies it says none, and why. Mission 2's contract titles that use a word in another sense than the glossary's (C-B2 *Oracle* for the measures' interface; C-K1 to C-K6 *couplings* between parts) are cited as titles, with the difference said.
- **Question.** One sentence ending in a question mark, about what a game or the base must do, naming no tool or library.
- **Evidence.** At least one pinned test as `file::function`, each defined and cited for one of the question's ids in the examples record, with one sentence on what it shows today. For F5, Q3 and RK the research record's row or the code inventory's section, plus the `spec/` symbol, may stand in; RK may also cite the tests cited for Q2.
- **Options.** Two to four, lettered `(a)`, `(b)`, `(c)`, `(d)`, each one plain sentence. Where today's behaviour is coherent, one option keeps it and states it in the contract. The options carry no leaning.
- **What a ruling changes.** One line for each lettered option, in the same letter, naming the contract text and invariants edited, the `spec/` symbols, the pinned tests that turn from a pin of today into a check of the new behaviour, whether the glossary changes, and any other question it bears on.

A notice has a heading `### Notice: <id>` and four bold labels in this order: **Items**, **Contract**, **Evidence** and **What changes**. It has no Options and asks nothing; it shows him every edit to the specification that phase 3 will make for an item of kind none.

## Sources

The records this index and the requests rest on are `notes/mission-3/examples/README.md` and its five entries, `tests/contract_examples/`, `notes/mission-3/research/README.md`, `notes/mission-3/code-inventory.md`, the contracts in `notes/mission-2/architecture/contracts/`, the specification in `spec/`, and the glossary in `docs/vocabulary/glossary.md`. The scope is `work-packages/WP25-scope-of-work.md` and the breakdown `work-packages/MISSION-3-phase-3-breakdown.md`. Request 8 rests also on the engine's design, `notes/mission-3/design/sequencing.md`, its trace, `work-packages/WP30-U3-trace.md`, and the sequencing research record, `notes/mission-3/research/sequencing/README.md`.

No private source was read.

### Contracts

Each of the eighteen contracts, with its invariant ids and its Version as the contract's text has them, and the study or studies that weigh its part. A coupling's studies are those of the two parts it joins (`couplings.md`, the matrix). The checks of `tests/scripts/test_trade_studies.py` read this table against the contracts.

| Contract | Invariants | Version | Study |
|---|---|---|---|
| C-P1 | C-P1.1 to C-P1.13 | 0.8 | S1 |
| C-P2 | C-P2.1 to C-P2.11 | 0.11 | S2 |
| C-P3 | C-P3.1 to C-P3.8 | 0.8 | S3 |
| C-P4 | C-P4.1 to C-P4.13 | 0.11 | S5, S11 |
| C-P5 | C-P5.1 to C-P5.6 | 0.2 | S4 |
| C-P6 | C-P6.1 to C-P6.8 | 0.1 | S6 |
| C-K1 | C-K1.1 to C-K1.8 | 0.2 | S2, S4 |
| C-K2 | C-K2.1 to C-K2.10 | 0.7 | S1, S2 |
| C-K3 | C-K3.1 to C-K3.8 | 0.4 | S1, S3 |
| C-K4 | C-K4.1 to C-K4.9 | 0.8 | S2, S3 |
| C-K5 | C-K5.1 to C-K5.8 | 0.3 | S2, S5 |
| C-K6 | C-K6.1 to C-K6.8 | 0.3 | S1, S5 |
| C-K7 | C-K7.1 to C-K7.8 | 0.6 | S7 |
| C-B1 | C-B1.1 to C-B1.18 | 0.9 | S8, S9 |
| C-B2 | C-B2.1 to C-B2.8 | 0.9 | S10 |
| C-B3 | C-B3.1 to C-B3.18 | 0.11 | S5, S11 |
| C-B4 | C-B4.1 to C-B4.8 | 0.2 | S4 |
| C-B5 | C-B5.1 to C-B5.38 | 0.25 | S4, S6, S9, S12, S13 |

### Studies

The thirteen studies of `trade-studies/`. The Part cell is the file's name without its extension. The place is one of the five places of R-4 of `work-packages/WP28-scope-of-work.md`. The ACE's call is the `WP28-decisions.md` row that calls each study, one row for all thirteen, by its time and title. Where a summary there differs from the study, the study's text governs.

| Study | Part | Recommendation | Place | The ACE's call |
|---|---|---|---|---|
| S1 | `world-model` | Own code on the standard library: the declaration, the assembly checks, the updates and the version stay as `GameDeclaration` and `Action` show; a game binds a value-check tool as its own component's dependency. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S2 | `rules` | Own code (A): a case's position as stage, step and status, and each guard a named condition that answers true, false or cannot be determined with a reason; declared conditions as data (B) trail by 0.15. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S3 | `metrics` | Own code (M1) as the specification stands: a declaration of metrics with ranges, a check of values against ranges, the estimate and the improvement rules of C-P3.5; a view reads by emit, not pull. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S4 | `roles` | Own code (A1): a role membership test of (role, action, stage) in the grants, authority as a typed interface with three replies, the estimate not gated on the role check. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S5 | `ledger` | Own code (A): `Envelope`, `canonical`, `entry`, `intact` and `check_chain` on the standard library, with schema version 1's byte form and hash written down as C-B3's item (b). | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S6 | `playbooks` | Own code: plays stay values of the game's declaration, checked at assembly and returned with the rows that meet them; A (own code) and B (a loader outside the core) are not ranked. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S7 | `coupling-slot` | Own code (A): couplings as callables over declared facts with declared schemas, the base composing nothing (C-K7); a text form in the base would reopen as a new decision. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S8 | `sensor` | Own code, standard library only: `Read` and the sensor's form as `Read` and `observation` show, the time an ISO 8601 string with an offset beside the resolution's index. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S9 | `actuator` | Own code (B): the write conditional on tokens, the identity spent per actor and case, the receipt a typed input, and a frozen `HeldState` committed whole per resolution to a store behind an interface (in memory by default, SQLite outside the base). | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S10 | `oracle` | Own code (A): the oracle interface of C-B2 with its checks written by hand and no dependency; a call's bound, as C-B2.6 states it, is held in own code. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S11 | `logs` | Own code (A): `call_line` makes the one line (ASCII key=value, at most 480 characters) and hands it to a `sink` callable the caller gives, none by default; the destination is standard error. | the core | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S12 | `mcp-cli-adapter` | D: the `mcp` SDK behind a one-file seam, with Click for the command line, in the adapter; own wire (A) returns only if the point 17 spike fails a check. | the adapter or image build | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |
| S13 | `image` | A: byoo's own two-stage Containerfile, built locally by any builder that reads the format, from uv's published pattern; no tool enters the base. | the adapter or image build | Thu 31 Dec 2026, 04:49, **The ACE's call for each study (D-5)** |

The engine's study is not among the thirteen: it is WP32's trade, `notes/mission-3/research/reuse/recommendation.md`, made under mission R-18, and its call is to adopt CometBFT with ABCI++ as the sequencing engine's machinery, the game's rules its application in Python; since his ruling of 12:13 the engine is a slot, and CometBFT fills it for a game that needs its moves in one fixed order (C-P4, Version 0.9). Its place is the packet's L-8 (the CometBFT node in the image beside the game, the bindings own code behind the engine's interface, outside the thin core; `notes/mission-3/design/whole-design-review.md`), now carried for that filling in C-B5.23 (C-B5, Version 0.19). The ACE's call is the `WP32-decisions.md` row of Thu 31 Dec 2026, 20:39, **WP32 accepted (ACE, under the chief engineer's mandate)**, and it is conditional on the chief engineer's A1 (the packet's question: adopt subject to the round trip, hold the call, or weigh the trade again) and on the round trip, a Python ABCI++ application run through CometBFT. S5 (`ledger`), S12 (`mcp-cli-adapter`) and S13 (`image`) are re-read after the round trip, as the packet's V11 says, in the closing note "Re-read after the round trip (head `071d8b516`)" of each (`trade-studies/ledger.md`, `trade-studies/mcp-cli-adapter.md`, `trade-studies/image.md`); S5 and S12 stand with no cell moved, and S13 stands with four criteria rescored alike for options A to D, and E on I6 (A 3.95 against D 3.60, no flip), its Scores table kept. S9 (`actuator`) is re-read after the round trip and WP35-C8b (the actuation carrying the engine's write values, C-B1.15), in its closing note "Re-read after the round trip (head `32c3eea7b`)" (`trade-studies/actuator.md`), with G5b's and WP38-I4's proposals read as proposals; it stands with no cell moved (B 4.15 against A 3.75, as WP34 re-traded it), for the base filling. The table above and its check keep exactly S1 to S13.

Since his ruling that the engine is a slot (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 12:13), the engine is chosen in the rig's binding and known by what it does: any filling puts the moves in one fixed order, settles each write in its call or by a later receipt (a move whose receipt never comes stays queued, C-B5.16), and, from the same signals, replies and recorded answers (each estimate's, execute's and coupling's answer as the record holds it), gives the same order and results on every replay, which asks no oracle or coupling (C-B5.14, C-B5.34). The base filling, which settles a write in its call, and the CometBFT filling, which settles it by a later receipt, are the two known and tested, not a closed list (`work-packages/MISSION-3-decisions.md`, 16:07 and 16:08). The clause text, drafted in `notes/mission-3/design/proposals/engine-slot.md` (WP28-G7) and restated on his direction of 16:07, is carried in C-P4 (Version 0.9), the sequencing item and C-P4.7, and C-B5 (Version 0.19), C-B5.23, C-B5's Refusals and the reach of his yield of 31 Dec 2026, 19:51 on C-B5.14, C-B5.35 and C-B5.37, under his ruling in the wording of the ACE's call of 15:11, for his sight (`work-packages/WP39-trace.md`). Each requirement R-1 to R-21 is traced to its clauses and tests in `notes/mission-3/design/requirements-trace.md` (WP28-G6), and a designer's page for one simple game is `docs/guides/simple-game.md` (WP28-G5).

A trade found by G5's guide, whether a game that writes to no system of record must bind an actuator, is in `proposals/bare-game-actuator.md` (WP28-G5b): an actuator is required where the game writes a kind or its checks read an observation, and otherwise the base applies each move itself once it passes the stale test on its case's position and the index, with no receipt. Its clause text (a new C-B1.17, C-B5.16's second sentence and a row of C-B5.25) is carried in C-B1 (Version 0.8) and C-B5 (Version 0.22), under the ACE's call of 15:11 (`work-packages/MISSION-3-decisions.md`), for his sight (`work-packages/WP39-trace.md`); it supersedes the queued half of the reading in `work-packages/WP27-decisions.md`, 18:44 (`work-packages/WP28-decisions.md`, 12:45), and its `spec/` change is a phase 4 input.

The identity slot study, WP38, is in `notes/mission-3/identity/`: its cases, four trades (T1 to T4, with T1b and T1c), stubs that run the picks through the base, and `synthesis.md`, which takes each case and trade to its pick. Eight of its eleven picks need no contract text. Its clause text, C-B4.3's stable subject, a C-B3 actor sentence marked as no change of meaning, a change of meaning to C-B4.4 (no claims in any event, payload, line or working state) and a C-B5.21 sentence for a credential that signs its request, is carried in C-B3 (Version 0.11), C-B4 (Version 0.2) and C-B5 (Version 0.21), under the ACE's call of 15:11, for his sight (`work-packages/WP39-trace.md`). Its base departures (claims carried into the record, another actor's move on a spent identity refused, PD-7's `#` collision, no file authority built) are phase 4 inputs (`work-packages/WP38-decisions.md`).

### The research items

The fourteen items of `notes/mission-3/research/README.md`, each to a study or to out with its reason.

| Item | Study |
|---|---|
| world model | S1 |
| rules | S2 |
| roles | S4 |
| metrics | S3 |
| ledger | S5 |
| playbooks | S6 |
| couplings | S7 |
| sensor | S8 |
| actuator | S9 |
| oracle | S10 |
| the logs' interface | S11 |
| the image definition | S13 |
| CI/CD for games | out: phase 5's template game (D-13) and the custodian's tooling; only its seam is Q4's |
| CA/CP for games | out: phase 5's template game (D-13); only its seam is here, in Q4's seam |

### Findings

A contract found wrong, incomplete or missing is recorded here and sent to him as a request; none is edited by the studies. One row for each numbered finding of each study (S3, S11 and a few others also have a note the ACE sorted), as the closing re-read of each study left it. The Request cell is `request 6, 6.m` for a finding the decisions files send to him, naming the question of request 6 that puts it (it read `batch for his sitting` until the request was written), `none:` with the reason and time for one the ACE ruled, sent to phase 4 or fixed in WP27, and sorted by the Thu 31 Dec 2026, 04:54 row for the findings the studies left unsorted. For the eleven findings WP30 took in (6.2 to 6.6, 6.8 to 6.13), the Ruling cell says where each stands: settled in WP30's text, naming its clauses, with the sitting that approved the text where it came after the fifth, and the question of request 8 that put it where there was one (`work-packages/WP30-U3-trace.md`; request 8's Ruled row). For the three WP31 applied (6.1, 6.7, 6.14), the Ruling cell gives the time of his ruling and where it landed, in the text and in `spec/` (`work-packages/WP31-decisions.md`).

| Id | Finding | Study | Request | Ruling |
|---|---|---|---|---|
| S1 F1 | C-P1 has no invariant that a value of the wrong kind is refused and what the refusal names (incomplete) | S1 | request 6, 6.1 | ruled at Thu 31 Dec 2026, 07:57, option (c), the state check refuses (`work-packages/WP28-decisions.md`); applied in WP31's text, approved as written at 09:51 (C-P1.13, C-K2.3, C-B5.9), and in `spec/` by WP31-U4 (`4c6ad00c2`) |
| S1 F2 | `GameDeclaration` lacks the kinds of fact with authority, refused-confirm status, derived kinds and the world model's version (the spec lags C-P1) | S1 | none: phase 4 input (Wed 30 Dec 2026, 20:33) | a phase 4 input: the base implements the contract as written (Wed 30 Dec 2026, 20:33) |
| S2 F1 | Several guards bearing on one move: no clause says what the refusal carries (C-P2.5, C-B5.9; incomplete) | S2 | request 6, 6.2 | settled in WP30's text (C-P2.11; C-B5.29, C-B5.35) |
| S2 F2 (a), (b) | `state_check` let a guard's other exception escape and passed a malformed answer as met (the spec lags C-K2.3) | S2 | none: fixed by WP27-U5d | fixed at `51cc38f2` (Wed 30 Dec 2026, 22:45) |
| S2 F2 (c) | `GameDeclaration` has no lifecycle or loop block and none of the assembly refusals of C-P2.1, C-P2.2, C-P2.10 | S2 | none: phase 4 input (Thu 31 Dec 2026, 04:54) | a phase 4 input: a gap the spec leaves against complete contract text (Wed 30 Dec 2026, 22:45; Thu 31 Dec 2026, 04:54) |
| S2 F3 | The research record's F1 row said the glossary gives three values to a coupling alone (a records note) | S2 | none: records fix (Wed 30 Dec 2026, 22:46) | corrected in `notes/mission-3/research/README.md` (Wed 30 Dec 2026, 22:46) |
| S3 note | C-P3.1 names a version the vector carries; `Metrics` and `Assessment` carry none (the spec lags its contract) | S3 | none: phase 4 input (Wed 30 Dec 2026, 20:33) | a phase 4 input, not for his sight; the view reads the version from the envelope (Wed 30 Dec 2026, 20:33) |
| S4 F1 | C-B5.10 leaves open what C-B5.8 closes: whether the estimate may be gated on the role check | S4 | none: ruled by the ACE (Thu 31 Dec 2026, 01:59) | Thu 31 Dec 2026, 01:59: the estimate is not gated, so C-B5.8's commute holds in both stages and no contract changes |
| S4 F2 | A spent identity repeated by another actor is refused as the role check's, though the answer is a fact of the state of play (C-B5.26) | S4 | request 6, 6.3 | settled in WP30's text (C-B5.26, C-B5.36); the ACE ruled the refusal's type at Wed 30 Dec 2026, 20:09 and 20:14 |
| S4 F3 | `Roles` has no list of roles (the spec lags C-P5) | S4 | none: phase 4 input (Thu 31 Dec 2026, 01:59) | a phase 4 input (Thu 31 Dec 2026, 01:59) |
| S5 F1 (defect) | `Envelope` lacked the schema version and read the covered fields from the dataclass | S5 | none: fixed by WP27-U2b | fixed at `f1abacf59` and `1818d28b2` (Thu 31 Dec 2026, 02:44) |
| S5 F1 (remainder) | Whether C-B3's item (b) names the covered fields and their order for each version | S5 | request 6, 6.4 | settled in WP30's text (C-B3 item (b) and its table, C-B3.4, C-B3.14, C-B3.18) |
| S5 F2 | Which time the envelope carries and the hash covers | S5 | none: ruled by the ACE (Thu 31 Dec 2026, 03:26) | Thu 31 Dec 2026, 03:26: `time` is inside H, fixed when the entry is built; fixed by WP27-U2c at `eb3d85670` |
| S5 F3 | A retry after the head moved, and two appends on one head: C-B3.13's proposed sentence | S5 | request 6, 6.5 | settled in the text for 8.1 (b), approved in his seventh sitting (C-B3.8, C-B3.13; C-B5.33) |
| S5 F4 | Events with no case: whether they form one chain, one per kind, or none | S5 | request 6, 6.6 | settled in the text for 8.1 (b), approved in his seventh sitting, with the link of an event with no index approved in his eighth (C-B3.8; C-B5.16) |
| S5 F5 | The index's Q7 row cited old Versions of C-P4 and C-B3 (a records note) | S5 | none: records note | Q7's row cites C-P4 (Version 0.3) and C-B3 (Version 0.5) now |
| S6 F1 | C-P6's "its label" reads as the playbook part's own label; `GameDeclaration.playbook` carries none (a reading, no change) | S6 | none: ruled by the ACE (Thu 31 Dec 2026, 04:54) | Thu 31 Dec 2026, 04:54: no change; the label is the situation row's, which the declaration carries, so the study's reading stands |
| S6 F2 | No bound on a listing's size: every row carries every play it meets in full (C-P6.2, C-B5.3) | S6 | none: phase 4 input (Thu 31 Dec 2026, 04:54) | a phase 4 input: the bound is chosen beside S11's line bound (Thu 31 Dec 2026, 04:54) |
| S7 F1 | The coupling slot has no contract: six joins (C-K1 to C-K6) and none for the three-valued slot | S7 | request 6, 6.7 | ruled at Thu 31 Dec 2026, 08:17, option (b), interface and core (`work-packages/WP28-decisions.md`); applied as C-K7, approved as written at 09:51 with C-K7.5 to follow C-B2.5, that change approved as written at 11:32 (WP31-U7), and in `spec/` by WP31-U5 with U7 (`b4d0543ff`) |
| S8 F1 | C-B1.5 and the research entry disagree on whether a variable has one sensor or several kept apart | S8 | request 6, 6.8 | settled in the text for 8.2, approved in his sixth sitting (C-P1.9; C-B1.5; C-B5.34), after request 8, 8.2 (sorted Thu 31 Dec 2026, 04:54) |
| S9 F1 | How long a spent identity is remembered, and what a repeat after that answers (C-B5.26) | S9 | request 6, 6.9 | settled in WP30's text (C-P4.12; C-B5.16, C-B5.36) |
| S9 F2 | No clause says the actuation carries its player and time, or how a late receipt names a move with no identity (C-B1, C-B5.26, C-B5.27) | S9 | request 6, 6.10 | settled in WP30's text (C-B1's write, C-B1.15; C-B5.27, C-B5.34) |
| S9 F3 | C-B5.16's restart clause has no spec symbol and no test (the spec lags its contract) | S9 | none: phase 4 input (Thu 31 Dec 2026, 01:59) | a phase 4 input (Thu 31 Dec 2026, 01:59) |
| S9 F4 | PD-5's rows predate the queue and the spent identities (a records note) | S9 | none: phase 4 input (Thu 31 Dec 2026, 01:59) | a phase 4 input (Thu 31 Dec 2026, 01:59) |
| S10 F1 | A per-call deadline is an addition to C-B2.6, which states no bound and no field to declare one | S10 | request 6, 6.11 | settled in the text for 8.3, approved in his sixth sitting, with the bound on an execute's job approved in his eighth (C-B2.6; C-P4.11; C-B5.30), after request 8, 8.3 (sorted Thu 31 Dec 2026, 04:54) |
| S10 F2 | `metric_process` and the measures lag C-B2: no probe, no signature check, +inf passes, a wrong count raises `ValueError` | S10 | none: phase 4 input (Thu 31 Dec 2026, 01:59) | a phase 4 input (Thu 31 Dec 2026, 01:59) |
| S10 F3 | "Cannot be determined" has no oracle type in the spec (C-B2.5 is clear) | S10 | none: phase 4 input (Thu 31 Dec 2026, 01:59) | a phase 4 input (Thu 31 Dec 2026, 01:59) |
| S11 F1 | `KINDS` omitted two refusal kinds the contracts name (a spec defect) | S11 | none: fixed by WP27-U8b | fixed at `a90bc48c2` (Thu 31 Dec 2026, 02:37) |
| S11 F2 | Which clock the line shows (the 02:37 row calls it S11's F3) | S11 | none: ruled by the ACE (Thu 31 Dec 2026, 02:37) | Thu 31 Dec 2026, 02:37: the line shows the logical `instant(held.n)`; the sink adapter stamps the recorded time beside it |
| S11 note | `listed()` actuates nothing, so C-B5.18's guard does not apply to it (the 02:37 row calls it S11's F2) | S11 | none: ruled by the ACE (Thu 31 Dec 2026, 02:37) | Thu 31 Dec 2026, 02:37: not a defect; a one-line docstring reason by WP27-U8b |
| S12 F1 | C-B5.22 does not say what a tool is (an action or a row) nor that each `tools/list` costs a listing | S12 | request 6, 6.12 | settled in the text for 8.4 and Q1, approved in his sixth and seventh sittings, with a coupled guard's kept answer approved in his eighth (C-B5.22; C-B5.3, C-B5.4), after request 8, 8.4 (sorted Thu 31 Dec 2026, 04:54) |
| S12 F2 | The research record has no entry for the adapter (a records note) | S12 | none: records note (Wed 30 Dec 2026, 20:45) | kept as a records note (Wed 30 Dec 2026, 20:45) |
| V1 | *envelope* names two senses: a ledger event's wrapper and the glossary's acceptable range of play | WP27 vocabulary review | request 6, 6.13 | settled in the text for 8.5's *bundle*, approved in his seventh sitting (C-P4, C-B3, C-K5, C-K6; the glossary's *bundle* and section 9 row) |
| V2 | *answer* names two senses: a guard's reply and an adapter's reply | WP27 vocabulary review | request 6, 6.14 | ruled at Thu 31 Dec 2026, 08:28, the mapping approved (`work-packages/WP28-decisions.md`): the glossary's *signal* and *verdict*, *answer* an oracle's, and C-B5.14 and C-B5.25 reworded; applied in WP31's text, approved as written at 09:51, and in `spec/` by WP31-U3 (`ebb21f4df`) and U3c (`e856cb248`) |

### Items for his sight

Every line of `work-packages/*-decisions.md` that says `his sight`, with where it is and whether he has seen it.

| Decisions file | Time | Item | Seen by him |
|---|---|---|---|
| WP26-decisions.md | Wed 30 Dec 2026, 14:37 | Six readings in WP26-U1's contract text, among them the third kind named observation and a forecast only where a condition asks | shown at 14:37, in his review of the text |
| WP26-decisions.md | Wed 30 Dec 2026, 14:38 | 'Skill file' (his word) written as a text, in the glossary entry for play | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP26-decisions.md | Wed 30 Dec 2026, 14:40 | Three glossary lines reworded so that no game is said to have a potential | seen Thu 31 Dec 2026 and reopened as item 2 of the ten changes (`work-packages/WP28-decisions.md`, 08:32): a game may have one or more potentials its designer configures; the four glossary lines and the crosswalk reworded by WP31, approved as written at 09:51 (`work-packages/WP31-decisions.md`) |
| WP26-decisions.md | Wed 30 Dec 2026, 17:38 | An estimator's belief carries between resolutions only through a move that writes it | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP26-decisions.md | Wed 30 Dec 2026, 18:32 | C-B5.24's wording fix: the retired word replaced by its glossary word | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP26-decisions.md | Wed 30 Dec 2026, 19:02 | WP26's acceptance restates C-B5.24's wording fix and the estimator's belief | not yet |
| WP27-decisions.md | Wed 30 Dec 2026, 14:59 | C-B3's retitle, and WP27's choices beyond the defaults (the write receipt done; a move of several writes; the caller gives the move identity) | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP27-decisions.md | Wed 30 Dec 2026, 15:06 | Consistency edits to the contracts for the log store, stale and actuated, listed in the trace table | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP27-decisions.md | Wed 30 Dec 2026, 20:09 | A repeat must come from the actor who spent the identity (C-B5.26, read as a security rule) | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP27-decisions.md | Wed 30 Dec 2026, 20:14 | The actor rides in the identification's verdict; a spent identity's first move records its player; with the same-actor repeat | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP27-decisions.md | Wed 30 Dec 2026, 23:37 | Nineteen blocks become twenty: the receipt is its own input block, `receipt input` (gds-core's DST-001), with the 18:05 exception extended to the edits it forces | seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32) |
| WP27-decisions.md | Thu 31 Dec 2026, 02:44 | The batch for his sitting from S5: whether C-B3 names the covered fields per version (S5 F1's remainder), a retry after the head moved (S5 F3), and events with no case (S5 F4) | not yet |
| WP27-decisions.md | Thu 31 Dec 2026, 03:53 | *outcome* for a write's declared status replaced by *status* in contract text (C-B5, C-B1, C-P4 and others) and spec, wording only, each touched contract's minor Version raised; and the two vocabulary items *envelope* and *answer* for the batch for his sitting (V1, V2) | the change to *status* seen Thu 31 Dec 2026: shown at 05:42 with request 6, one of the ten changes (`work-packages/WP28-decisions.md`, 05:42 and 08:32); *envelope* and *answer* put to him in request 6 (6.13, 6.14) |
| WP27-decisions.md | Thu 31 Dec 2026, 04:34 | WP27's acceptance; it restates that WP27's items already indexed above are shown to him with the design acceptance, and adds no new item | not for him |
| WP28-decisions.md | Wed 30 Dec 2026, 20:20 | The approval row says these items are shown to him with the design's acceptance | not yet |
| WP28-decisions.md | Wed 30 Dec 2026, 20:33 | S3's note that the spec lags C-P3.1 is marked not for his sight (a phase 4 input) | not for him |
| WP28-decisions.md | Thu 31 Dec 2026, 01:59 | S4 and S9's findings sorted; it names S4 F2, already indexed as WP27's 20:09 and 20:14 rows, and adds S9 F1 and S9 F2 to the batch for his sitting; S4 F3 and S9 F4 are phase 4 inputs | the batch items not yet; the phase 4 inputs not for him |
| WP31-decisions.md | Thu 31 Dec 2026, 09:17 | C-K7.5, marked for his explicit sight: a coupling's failure read as cannot be determined with a reason, a carve-out from C-B2.5's types | seen at 09:51, in his review of the text: C-K7.5 follows C-B2.5 (`work-packages/WP31-decisions.md`, 09:51), written by WP31-U7a and approved as written at 11:32 |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 12:13 | The engine is a slot (his ruling); the clause text for C-P4's sequencing sentence, C-B5.23 and the W-1 clauses' reach is drafted for his sight in the fresh packet | the ruling seen (it is his); the clause text, carried in C-P4 (Version 0.9) and C-B5 (Version 0.19) (WP39-C1), not yet: listed in the candidate's section 2 |
| WP28-decisions.md | Fri 01 Jan 2027, 12:14 | WP28's G-7: the slot's clause text (C-P4, C-B5.23, the W-1 clauses' reach) proposed for his sight | not yet: carried in C-P4 (Version 0.9) and C-B5 (Version 0.19) (WP39-C1), listed in the candidate's section 2 |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 12:21 | WP38, the identity slot study: proposed clause text for his sight, and one identity item in the fresh packet | not yet: the clause text carried in C-B3 (Version 0.11), C-B4 (Version 0.2) and C-B5 (Version 0.21) (WP39-C3), and the identity items listed in the candidate's section 2 |
| WP28-decisions.md | Fri 01 Jan 2027, 12:24 | G-5b: a bare game's actuator, traded now; the pick's contract text, if any, proposed for his sight | not yet: carried in C-B1 (Version 0.8) and C-B5 (Version 0.22) (WP39-C4), listed in the candidate's section 2 |
| WP28-decisions.md | Fri 01 Jan 2027, 12:45 | G-5b: a move that sends nothing settles at actuation once its stale test passes; proposed C-B5.25 text, in the packet's base-defect item | not yet: carried in C-B5 (Version 0.22) (WP39-C4), listed in the candidate's section 2 |
| WP38-decisions.md | Fri 01 Jan 2027, 12:52 | I2b: a change of authority mid-game, traded; any contract text proposed for his sight | not yet: I2b's pick, M, needs no contract text (`notes/mission-3/identity/synthesis.md`, section 8) and stays within C-B4.3's subject never reassigned only where its links are confirmed (section 3.1); C-B4.3 carried in C-B4 (Version 0.2) (WP39-C3), listed in the candidate's section 2 |
| WP38-decisions.md | Fri 01 Jan 2027, 13:28 | I5c: which verified claims reach the ledger; any contract text proposed for his sight | not yet: I5c's pick, A, carried in C-B3 (Version 0.11) and C-B4 (Version 0.2) (WP39-C3), listed in the candidate's section 2 |
| WP35-decisions.md | Fri 01 Jan 2027, 14:55 | O-21: the harness's game bounds its own span; C-B5.38, a deterministic step bound per call, remains for his sight as the contract's closure | not yet: carried in C-B5 (Version 0.22) (WP39-C4), listed in the candidate's section 2 |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 15:10 | The candidate re-cut: only problem-level questions to him; low-level contract text as defaults listed for his sight | not yet: the re-cut candidate |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 15:11 | The candidate's low-level items decided by the ACE as defaults and listed for his sight; the mission amendment's text stays his | not yet: the re-cut candidate; the items' text carried by WP39 in C-P3 (Version 0.7), C-P4 (Version 0.10), C-K3 (Version 0.4), C-B1 (Version 0.8), C-B3 (Version 0.11), C-B4 (Version 0.2) and C-B5 (Version 0.22), each item's clause in `work-packages/WP39-trace.md` |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 15:30 | The glossary's *base* and *guard* entries: his ruling, read with the mission amendment | seen and approved at 16:09, with the amendment (`work-packages/MISSION-3-decisions.md`); in the glossary's *Start here* by WP39-G1 |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 15:53 | The mission amendment (`mission-amendment.md`), for his read with *base* and *guard* | seen and approved at 16:09, with the two entries (`work-packages/MISSION-3-decisions.md`) |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 16:07 | The engine slot defined by what any filling must do; the base and CometBFT as two known fillings | the direction his; seen with the amendment's engine item, which says the same, approved at 16:09; its clause text, carried in C-P4 (Version 0.9) and C-B5 (Version 0.19) (WP39-C1), not yet |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 17:46 | The glossary's *role*, *identity*, *slot* and *integration* brought in line with C-P5.2 and R-10 | his word: option A |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 18:52 | WP40-T1: may a guard see who is moving (C-P2.6, C-B5.8, C-B5.9, C-K2.3, glossary *rules*) | his word: option A |
| WP40-decisions.md | Fri 01 Jan 2027, 18:59 | T2: the state of play's prior is observed, and a move records the posterior (the Kalman reading of WP26's 17:38 row) | seen: WP26's 17:38 row, left standing on 31 Dec at 08:32; the ACE puts nothing new to him |
| WP40-decisions.md | Fri 01 Jan 2027, 19:01 | The ACE withdraws the Kalman challenge. T5 words C-P1.9's silence on an update run only at actuation. The glossary's *world model*, *action* and *move* go to him together | seen: his word on *world model*, option A, at 19:03 (`MISSION-3-decisions.md`); *action* and *move* stand |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 19:02 | The glossary's *world model*: where a move's write holds (with *action* and *move* read together) | his word: option A; *action* and *move* stand |
| WP40-decisions.md | Fri 01 Jan 2027, 19:27 | T5's page gates as a proposal for his sight: always run a move's update at the decision, (a) | his word: (a) |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 19:27 | Packet: T5's (a); the oracle sweep's #3 (a listing reads the recorded coupling answer) and #4 (assembly checks without calling) | his word: all three as recommended |
| WP36-decisions.md | Fri 01 Jan 2027, 21:05 | C-B2.4 against C-K4.7: a malformed measure output is refused under inform only too; C-K4.7 gains a clarifying clause | not yet: in the design packet |
| WP37-decisions.md | Fri 01 Jan 2027, 22:02 | N9's disputes between the designer and the custodian: governance itself, or an arbiter role the governance game declares | his word: a role the governance game declares; governance supervises and does not rule inside a game |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 22:06 | The open-circuit check: assembly refuses a rig whose wiring doesn't close, naming the open end (a new assembly refusal) | his word: refuse both (a read nothing supplies, a stage not reachable); the two refusals carried in C-B1 (Version 0.9) (WP28-T5) |
| MISSION-3-decisions.md | Fri 01 Jan 2027, 22:19 | The design packet re-sorted: the C-K4.7 clause is the ACE's; H20, locking the pins and the open-circuit check's two new refusals are his | his word: H20 needs no rule (physical coupling decides), the candidate's H20 line and the packet's H20 row reworded (WP28-T5); the pins are the ACE's ("too in the weeds"); refuse both, carried in C-B1 (Version 0.9) (WP28-T5) |
| WP40-decisions.md | Fri 01 Jan 2027, 23:20 | C-K7.4 0.6: a fact its schema does not pass is given to a coupling as cannot be determined (fills a silence; the ACE's call) | not yet: for his sight |
| WP36-decisions.md | Fri 01 Jan 2027, 23:51 | What closed means for the fishery's table: no row missing; an in-part row names what is not run and cites its phase 4 item (revises the stricter 02:39 reading) | not yet: for his sight, in the design review |
| WP36-decisions.md | Fri 01 Jan 2027, 23:56 | N6: the contract test forms phase 3 did not run, cited by each in-part row with its exact list, for phase 4's conformance suite | not yet: for his sight, in the design review |
| WP40-decisions.md | Sat 02 Jan 2027, 00:00 | WP40 accepted; its zero cannot-be-said rests on the rule that keeps that kind for rungs 2 and 3, and C-K7.4 0.6 is the ACE's filled silence | not yet: for his sight, in the design review |

### Physical choices

Each line of the contracts that leaves a form to phase 3 (`phase 3's` or `physical choice`), by the marker that the line holds. A choice is `open` until a study answers it (`answered`, with the study) or the ACE records it as `left`. Open point 9 is `left` by the ACE's row of Thu 31 Dec 2026, 04:54.

| File | Marker | Choice | Status | Study |
|---|---|---|---|---|
| README.md | No physical choice | The canonical byte form for hashing, versioned with the bundle (S5) | answered | S5 |
| adapter.md | C-B5.10 | Whether the estimate may be gated on the role check (S4) | answered | S4 |
| adapter.md | C-B5.16 | How a case's position is held (S9) | answered | S9 |
| adapter.md | Where a case's position lives | Its form, and whether a read of the log by case may re-establish it (S9) | answered | S9 |
| adapter.md | The estimate across a listing | Whether the estimate may be gated on the role check, for a listing (S4) | answered | S4 |
| bindings.md | Clause, item (b) | The bundle's canonical byte form and its hash (S5) | answered | S5 |
| bindings.md | C-B3.16 | The bound and the byte form of the call's line (S11) | answered | S11 |
| couplings.md | Open point 9 | The acceptable-range gate's form, named in C-K4's rests-on (S3) | left | the ACE's row of Thu 31 Dec 2026, 04:54: a phase 4 input, chosen beside S3's emit route; C-K4 fixes what the gate decides and only its form is open |

### Q4's seam

The seam on which phase 5's template game builds the common operating picture (option (a) of `work-packages/WP28-decisions.md`): what the view reads, and that it is one read-only, continuous picture that reaches no check or move. One row for each numbered test of the CA/CP entry of `notes/mission-3/research/gaps.md`, with the answer and its source. The view reads by emit: metric values, flags and versions in force leave on an act's reply and in the ledger's entries, and the call's line goes to a sink the caller gives (`work-packages/WP28-decisions.md`, Wed 30 Dec 2026, 20:28). A pull that would need a sixth operation or a wider C-B5.5 goes to him as a request.

| Test | Answer | Source |
|---|---|---|
| 1 | Emit, not pull. A running deployment already holds the metrics with their ranges and the ledger's entries; they leave it on an act's reply (`spec/functional/base.py::Permissible`, field `metrics`), as an entry handed to the pipeline and as the call's line handed to a sink, all write-only, and nothing is read back, so the view adds no input to the game. In test the game is a rig and the sink an emulated one. | S3; S5's table, row 1; S11; the tests `tests/logical/test_logical_call_line.py::test_with_no_sink_bound_no_line_is_made` and `test_the_base_holds_no_line_after_a_run_against_the_sink` |
| 2 | For each metric: its name and acceptable range (`spec/logical/declarations.py::Metric`), its assessed value, whether it lies within the range, and the reads it relied on (`spec/functional/base.py::Assessment`: `values`, `within`, `reads`); the envelope is every metric within its range, which the view takes from `within`. A game with no metrics has none (C-P3.2): it shows the readings and has no envelope. | S3 |
| 3 | Each entry carries the actor and roles, the kind, the provenance, the versions in force, the case and the index, with a payload in the world model's or the rules' terms; the version in force for a move is read from the entry alone. What an entry says of why (the reads and the estimate) is the payload's, as the ledger slot declares it. | S5's table, row 3 (C-B3.1 to C-B3.3, C-P4.1) |
| 4 | Entries are in resolution order per case, by the index and the predecessor link; the custodian's `TimedEnvelope` carries `time` under the hash, so a series by clock time across cases is read from the entries' `time`. The call's lines are a time-ordered stream with the logical time and the receiver's stamp, and carry no readings, so a series of metric values comes from the ledger's entries, where a game's ledger rule records them (C-K5). | S5's table, row 4 as corrected after WP27-U2c; S11 (answer 1 and the test 4 line) |
| 5 | One picture because there is one emitted record: every reader runs the same check over the same entries and gets the same answer, and the same lines and replies reach every reader. A repeated read returns the same rows, values and tokens and consumes nothing. | S5's table, row 5 (C-B3.9); the test `tests/physical/test_phys_contract_world.py::test_a_listing_repeated_returns_the_same_rows_values_and_tokens_and_leaves_every_sensors_memory` |
| 6 | The chain check says whether the entries hold and link and names the position of a first failure, never the content. The sink is write-only; a failing sink changes no result but the label `cannot be determined` on the line's outcome (C-B5.18). Nothing the view holds reaches a check or a move. | S5's table, row 6 (C-B3.9); S11 (test 6 line); the tests `test_a_raising_sink_after_an_actuation_still_returns_the_result_with_the_line_said_cannot_be_determined` and `test_an_interrupt_in_the_sink_is_not_swallowed` in `tests/logical/test_logical_call_line.py` |
| 7 | The store and any log behind the pipeline run on the custodian's facilities; the sink is the adapter's, writing to standard error, and the base holds no tool: none of S5's D, E or F is in the core. The monitor, dashboards, cadence and layout are phase 5's opening sprint (option (a)). | S11 (test 7 line, answer 3); S5's table, row 7 (C-B3.17) |

No test needs a pull. Tests 1 to 7 are each met by emit, and S3 and S5 both find that no sixth operation and no wider C-B5.5 is needed (C-B5.5 returns working state only). Two limits are not a pull: a view reads a metric's version from the ledger's event `Envelope` and not from `Assessment`, whose lag behind C-P3.1 is a phase 4 input; and a series of metric values exists only where a game's ledger rule records them. So nothing from the seam goes to him as a request.

### How to read a study

A study is a file of `trade-studies/` whose first heading names it (`# Trade study S1: ...`) or whose name is its Part cell above. It has these headings, in this order: `Question`, `Sources`, `Alternatives`, `Criteria and weights`, `Scores`, `Robustness`, `Recommendation` and `Losing options and what would reopen them`. A contract is cited as `C-xx (Version n)`, a Version the contract has reached (its Version line or a revision line), and a symbol as `path::Symbol`, read as merged.

- **Weights.** A table with the columns Id, Criterion, Trace and Weight. The weights are decimals that sum to 1 or points that sum to 100; the two read alike.
- **Scores.** A table whose first column is the criterion's Id, one column for each option headed by its letter or id and its name, and cells of the form `n: reason` with n from 1 to 5. The last row, in bold, is the Total, the weighted mean to two decimals.
- **Robustness.** A method line stating the seed (default 4). The leader's single-weight sweep, as a table with the columns `Criterion (base)` and `Flip point of the leader (X)` holding `above n` or `below n` clauses, or as sentences reading `criterion k ... above n`; for each criterion the weight x runs across the whole range with the other weights scaled in proportion (w_j (1 - x) / (1 - w_k)), and each crossing in the range at which the leader changes is stated, in closed form, written as `above n, X leads` or `below n, X leads` (X the option that leads past it), or `none`; each figure is checked against the exact crossing within one unit of its own last digit, at any precision (three decimals for weights as fractions and two for points is the usual form). A tie at an end of the range (`at 100, A and B tie`) need be stated only where it changes the leader, and one that is stated must be true. If the base totals tie for the lead, the section says so in a sentence reading `A and B tie; not ranked.`, naming exactly the tied options, and the sweep is then not stated. Then the two distributions, each of 20,000 draws: `Random weights (20,000 draws, seed 4): A 36.9%, B 27.7%.` and `Cell shifts (20,000 draws, seed 4): ...`.
- **The draws, one generator.** Python's `random.Random(seed)`, reseeded before each distribution. Random weights: one `expovariate(1.0)` for each criterion in table order, normalised. Cell shifts: base weights; for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added to the score and clipped to 1 to 5. Totals are rounded to nine decimals, and a tie shares the draw equally. Shares are stated to one decimal, and pass within 0.1 points of the exact counts (count / 200, a tie sharing its draw as a fraction); totals pass within half a unit of their last digit, and a flip point within one unit of its last digit.
