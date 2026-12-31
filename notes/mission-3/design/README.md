# The design record

## What this record is

This is D-6, phase 3's design record. It is opened by the requests to the chief engineer (R-15): five requests, one per batch, that put each design question and notice of the phase to him in plain options, with the pinned test that shows today's behaviour and what each ruling would change. Later packages extend it: the packages that apply his rulings keep this index, and the trade studies close it. This index lists the twenty items, where each stands, and the form that every request keeps; the check `tests/scripts/test_design_record.py` reads that form. The record fixes no contract. It cites a contract by its id and Version and the specification by path and symbol, never by line.

## The kinds

Each item has one kind.

- **change**: a change to an existing slot or hookup contract. It goes to his review.
- **new**: a contract where none exists. It goes to his review.
- **ruling**: a design question that his ruling settles before any contract text is written, and which may need the glossary.
- **none**: no contract changes. A notice in the batch's request gives the reason and shows him each edit to the specification that phase 3 will make.

## The sittings

He rules in two sittings: batch 1 first, since question 1.1 bears on 1.2 and question 1.4 on 3.1, then batches 2 to 5 together. The first sitting was held on Wed 30 Dec 2026: he ruled 1.2, 1.3 and 1.4 at 13:10, and 1.1, asked again with reconciled options, at 13:33. The second sitting was held on the same day: he ruled 2.1, 2.2, 3.1 and 4.1 at 14:17, 4.2 to 4.5 at 14:30, and 4.6, 5.1 and 5.2 at 14:35, where F6's notice was also shown; every item is now ruled.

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
| Q9 | what keys a playbook | examples record | new | the new playbook contract, at its own Version 0.1 (no revision line: it began there); C-B5 (Version 0.5) (C-B5.3, the listing's guidance, with the plays a row meets); `spec/logical/listing.py` | 3.1 | Wed 30 Dec 2026, 14:17 | applied |
| F3 | a reading's how and when | examples record and research record | change | C-B1 (Version 0.2); `spec/functional/base.py::Read`, `spec/logical/binding.py::observation` | 4.1 | Wed 30 Dec 2026, 14:17 | ruled |
| F4 | the source is a label, not a proof | examples record and research record | ruling | C-B1 (Version 0.2); `spec/functional/base.py::Read`, `spec/logical/binding.py::bind` | 4.2 | Wed 30 Dec 2026, 14:30 | ruled |
| Q2 | a late or lost receipt, and a retry's identity | examples record and research record | change | C-B1 (Version 0.2) (the conditional write and its receipt); C-B5 (Version 0.3) (C-B5.14 to C-B5.16); `spec/functional/base.py::MoveResult`, `spec/logical/components.py::advance` | 4.3 | Wed 30 Dec 2026, 14:30 | ruled |
| RK | the typed result of a move | phase 3 row of `MISSION-3.md`; `WP25-decisions.md` | change | C-B5 (Version 0.3) (the typed results); `spec/functional/base.py::MoveResult`, `spec/functional/base.py::Reply` | 4.4 | Wed 30 Dec 2026, 14:30 | ruled |
| X4 | the second badge while a receipt is dropped | examples record (discovery) | change | C-B1 (Version 0.2); C-B5 (Version 0.3) (C-B5.14 to C-B5.16); `spec/functional/base.py::HeldState` | 4.5 | Wed 30 Dec 2026, 14:30 | ruled |
| X5 | a late receipt has no input | examples record (discovery) | change | C-B1 (Version 0.2); C-B5 (Version 0.3) (C-B5.14 to C-B5.16); `spec/functional/base.py::MoveResult` | 4.5 | Wed 30 Dec 2026, 14:30 | ruled |
| Q3 | an oracle never acts on the world | research record | ruling | C-B2 (Version 0.2); `spec/logical/oracles.py::execute` | 4.6 | Wed 30 Dec 2026, 14:35 | applied |
| Q7 | ledger integrity across entries | examples record and research record | change | C-P4 (Version 0.2); C-B3 (Version 0.4) (the envelope); `spec/functional/base.py::entry`, `spec/functional/base.py::intact`, `spec/logical/declarations.py::LogRule` | 5.1 | Wed 30 Dec 2026, 14:35 | ruled |
| X6 | a chain check over several entries | examples record (discovery) | change | C-B3 (Version 0.4); C-P4 (Version 0.2) (C-P4.1, C-P4.4); `spec/functional/base.py::intact` | 5.1 | Wed 30 Dec 2026, 14:35 | ruled |
| F5 | the logs' persistence binding | research record | change | C-B3 (Version 0.4); C-P4 (Version 0.2); `spec/logical/components.py::Custodian`, `spec/functional/byoo.py` | 5.2 | Wed 30 Dec 2026, 14:35 | ruled |

## Batches

| batch | request | sitting | sent | contract area | questions | notices |
|---|---|---|---|---|---|---|
| 1 | 1-declaration.md | first | `af18d1ab` | the game's declaration: world model, rules, roles, couplings (C-P1, C-P2, C-P5, C-K1, a join titled a coupling; a new contract for the glossary's coupling) | 4 | 0 |
| 2 | 2-metrics.md | second | `e2bc5b4d` | metrics (C-P3, C-K4) | 2 | 1 |
| 3 | 3-playbooks.md | second | `e2bc5b4d` | playbooks (a new playbook contract; C-B5.3) | 1 | 0 |
| 4 | 4-hookups.md | second | `e2bc5b4d` | hookups: sensor, actuator, oracle (C-B1, C-B2, C-B5) | 6 | 0 |
| 5 | 5-ledger-and-logs.md | second | `e2bc5b4d` | the ledger and the logs (C-P4, C-B3) | 2 | 0 |

The `sent` cell is the short commit at which the batch's request was put to him, or `unsent`; the commit is named by a row of `work-packages/MISSION-3-decisions.md` whose title says sent. A request is a record of what he was asked: the check reads a sent request, and the index's contract cells for its items, at that commit, together with the contracts, `spec/` and the examples record as they stood there, so a later Version or test rename leaves it green. The live request may differ from the sent one only by one added `| **Ruled** |` row.

The requests are in `notes/mission-3/design/requests/`. Totals: fifteen questions and one notice; by kind, change 14, new 2, ruling 3, none 1. Items that share a question share its place: F1 with Q8 (1.3), X2 with X3 (2.2), X4 with X5 (4.5), Q7 with X6 (5.1).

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

The records this index and the requests rest on are `notes/mission-3/examples/README.md` and its five entries, `tests/contract_examples/`, `notes/mission-3/research/README.md`, `notes/mission-3/code-inventory.md`, the contracts in `notes/mission-2/architecture/contracts/`, the specification in `spec/`, and the glossary in `docs/vocabulary/glossary.md`. The scope is `work-packages/WP25-scope-of-work.md` and the breakdown `work-packages/MISSION-3-phase-3-breakdown.md`.

No private source was read.
