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

He rules in two sittings: batch 1 first, since question 1.1 bears on 1.2 and question 1.4 on 3.1, then batches 2 to 5 together. The first sitting was held on Wed 30 Dec 2026: he ruled 1.2, 1.3 and 1.4 at 13:10, and 1.1, asked again with reconciled options, at 13:33. The second sitting was held on the same day: he ruled 2.1, 2.2, 3.1 and 4.1 at 14:17, 4.2 to 4.5 at 14:30, and 4.6, 5.1 and 5.2 at 14:35, where F6's notice was also shown; every item is now ruled, and the ten items of batches 4 and 5 are applied.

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

### Contracts

Each of the seventeen contracts, with its invariant ids and its Version as the contract's text has them, and the study or studies that weigh its part. A coupling's studies are those of the two parts it joins (`couplings.md`, the matrix). The checks of `tests/scripts/test_trade_studies.py` read this table against the contracts.

| Contract | Invariants | Version | Study |
|---|---|---|---|
| C-P1 | C-P1.1 to C-P1.12 | 0.5 | S1 |
| C-P2 | C-P2.1 to C-P2.10 | 0.5 | S2 |
| C-P3 | C-P3.1 to C-P3.8 | 0.2 | S3 |
| C-P4 | C-P4.1 to C-P4.6 | 0.3 | S5, S11 |
| C-P5 | C-P5.1 to C-P5.6 | 0.2 | S4 |
| C-P6 | C-P6.1 to C-P6.8 | 0.1 | S6 |
| C-K1 | C-K1.1 to C-K1.8 | 0.2 | S2, S4 |
| C-K2 | C-K2.1 to C-K2.10 | 0.4 | S1, S2 |
| C-K3 | C-K3.1 to C-K3.8 | 0.3 | S1, S3 |
| C-K4 | C-K4.1 to C-K4.9 | 0.3 | S2, S3 |
| C-K5 | C-K5.1 to C-K5.8 | 0.2 | S2, S5 |
| C-K6 | C-K6.1 to C-K6.8 | 0.2 | S1, S5 |
| C-B1 | C-B1.1 to C-B1.14 | 0.5 | S8, S9 |
| C-B2 | C-B2.1 to C-B2.8 | 0.2 | S10 |
| C-B3 | C-B3.1 to C-B3.17 | 0.5 | S5, S11 |
| C-B4 | C-B4.1 to C-B4.8 | 0.1 | S4 |
| C-B5 | C-B5.1 to C-B5.27 | 0.8 | S4, S6, S9, S12, S13 |

### Studies

The thirteen studies of `trade-studies/`. The Part cell is the file's name without its extension. The recommendation, its place and the ACE's call are filled as each study is made and called.

| Study | Part | Recommendation | Place | The ACE's call |
|---|---|---|---|---|
| S1 | `world-model` | | | |
| S2 | `rules` | | | |
| S3 | `metrics` | | | |
| S4 | `roles` | | | |
| S5 | `ledger` | | | |
| S6 | `playbooks` | | | |
| S7 | `coupling-slot` | | | |
| S8 | `sensor` | | | |
| S9 | `actuator` | | | |
| S10 | `oracle` | | | |
| S11 | `logs-interface` | | | |
| S12 | `mcp-cli-adapter` | | | |
| S13 | `image` | | | |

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

A contract found wrong, incomplete or missing is recorded here and sent to him as a request; none is edited by the studies.

| Id | Finding | Study | Request | Ruling |
|---|---|---|---|---|

### Items for his sight

Every line of `work-packages/*-decisions.md` that says `his sight`, with where it is and whether he has seen it.

| Decisions file | Time | Item | Seen by him |
|---|---|---|---|
| WP26-decisions.md | Wed 30 Dec 2026, 14:37 | Six readings in WP26-U1's contract text, among them the third kind named observation and a forecast only where a condition asks | shown at 14:37, in his review of the text |
| WP26-decisions.md | Wed 30 Dec 2026, 14:38 | 'Skill file' (his word) written as a text, in the glossary entry for play | not yet |
| WP26-decisions.md | Wed 30 Dec 2026, 14:40 | Three glossary lines reworded so that no game is said to have a potential | not yet |
| WP26-decisions.md | Wed 30 Dec 2026, 17:38 | An estimator's belief carries between resolutions only through a move that writes it | not yet |
| WP26-decisions.md | Wed 30 Dec 2026, 18:32 | C-B5.24's wording fix: the retired word replaced by its glossary word | not yet |
| WP26-decisions.md | Wed 30 Dec 2026, 19:02 | WP26's acceptance restates C-B5.24's wording fix and the estimator's belief | not yet |
| WP27-decisions.md | Wed 30 Dec 2026, 14:59 | C-B3's retitle, and WP27's choices beyond the defaults (the write receipt done; a move of several writes; the caller gives the move identity) | not yet |
| WP27-decisions.md | Wed 30 Dec 2026, 15:06 | Consistency edits to the contracts for the log store, stale and actuated, listed in the trace table | not yet |
| WP27-decisions.md | Wed 30 Dec 2026, 20:09 | A repeat must come from the actor who spent the identity (C-B5.26, read as a security rule) | not yet |
| WP27-decisions.md | Wed 30 Dec 2026, 20:14 | The actor rides in the identification's verdict; a spent identity's first move records its player; with the same-actor repeat | not yet |
| WP27-decisions.md | Wed 30 Dec 2026, 23:37 | Nineteen blocks become twenty: the receipt is its own input block, `receipt input` (gds-core's DST-001), with the 18:05 exception extended to the edits it forces | not yet |
| WP27-decisions.md | Thu 31 Dec 2026, 03:53 | *outcome* for a write's declared status replaced by *status* in contract text (C-B5, C-B1, C-P4 and others) and spec, wording only, each touched contract's minor Version raised | not yet |
| WP27-decisions.md | Thu 31 Dec 2026, 04:34 | WP27's acceptance; it restates that WP27's items already indexed above are shown to him with the design acceptance, and adds no new item | not for him |
| WP28-decisions.md | Wed 30 Dec 2026, 20:20 | The approval row says these items are shown to him with the design's acceptance | not yet |
| WP28-decisions.md | Wed 30 Dec 2026, 20:33 | S3's note that the spec lags C-P3.1 is marked not for his sight (a phase 4 input) | not for him |
| WP28-decisions.md | Thu 31 Dec 2026, 01:59 | S4 and S9's findings sorted; it names S4 F2, already indexed as WP27's 20:09 and 20:14 rows, and adds no new item | not for him |

### Physical choices

Each line of the contracts that leaves a form to phase 3 (`phase 3's` or `physical choice`), by the marker that the line holds. A choice is `open` until a study answers it (`answered`, with the study) or the ACE records it as `left`.

| File | Marker | Choice | Status | Study |
|---|---|---|---|---|
| README.md | No physical choice | The canonical byte form for hashing, versioned with the envelope (S5) | open | |
| adapter.md | C-B5.10 | Whether the estimate may be gated on the role check (S4) | open | |
| adapter.md | C-B5.16 | How a case's position is held (S9) | open | |
| adapter.md | Where a case's position lives | Its form, and whether a read of the log by case may re-establish it (S9) | open | |
| adapter.md | The estimate across a listing | Whether the estimate may be gated on the role check, for a listing (S4) | open | |
| bindings.md | Clause, item (b) | The envelope's canonical byte form and its hash (S5) | open | |
| bindings.md | C-B3.16 | The bound and the byte form of the call's line (S11) | open | |
| couplings.md | Open point 9 | The acceptable-range gate's form, named in C-K4's rests-on (S3) | open | |

### Q4's seam

The seam on which phase 5's template game builds the common operating picture (option (a) of `work-packages/WP28-decisions.md`): what the view reads, and that it is one read-only, continuous picture that reaches no check or move. One row for each numbered test of the CA/CP entry of `notes/mission-3/research/gaps.md`; the answer is written when the studies are made, with its source. A pull that would need a sixth operation or a wider C-B5.5 goes to him as a request.

| Test | Answer | Source |
|---|---|---|
| 1 | | S3, S5 |
| 2 | | S3 |
| 3 | | S5 |
| 4 | | S5, S11 |
| 5 | | the tests |
| 6 | | the tests, S11 |
| 7 | | S11 |

### How to read a study

A study is a file of `trade-studies/` whose first heading names it (`# Trade study S1: ...`) or whose name is its Part cell above. It has these headings, in this order: `Question`, `Sources`, `Alternatives`, `Criteria and weights`, `Scores`, `Robustness`, `Recommendation` and `Losing options and what would reopen them`. A contract is cited as `C-xx (Version n)`, a Version the contract has reached (its Version line or a revision line), and a symbol as `path::Symbol`, read as merged.

- **Weights.** A table with the columns Id, Criterion, Trace and Weight. The weights are decimals that sum to 1 or points that sum to 100; the two read alike.
- **Scores.** A table whose first column is the criterion's Id, one column for each option headed by its letter or id and its name, and cells of the form `n: reason` with n from 1 to 5. The last row, in bold, is the Total, the weighted mean to two decimals.
- **Robustness.** A method line stating the seed (default 4). The leader's single-weight sweep, as a table with the columns `Criterion (base)` and `Flip point of the leader (X)` holding `above n` or `below n` clauses, or as sentences reading `criterion k ... above n`; for each criterion the weight x runs across the whole range with the other weights scaled in proportion (w_j (1 - x) / (1 - w_k)), and each crossing in the range at which the leader changes is stated, in closed form, written as `above n, X leads` or `below n, X leads` (X the option that leads past it), or `none`; each figure is checked against the exact crossing within one unit of its own last digit, at any precision (three decimals for weights as fractions and two for points is the usual form). A tie at an end of the range (`at 100, A and B tie`) need be stated only where it changes the leader, and one that is stated must be true. If the base totals tie for the lead, the section says so in a sentence reading `A and B tie; not ranked.`, naming exactly the tied options, and the sweep is then not stated. Then the two distributions, each of 20,000 draws: `Random weights (20,000 draws, seed 4): A 36.9%, B 27.7%.` and `Cell shifts (20,000 draws, seed 4): ...`.
- **The draws, one generator.** Python's `random.Random(seed)`, reseeded before each distribution. Random weights: one `expovariate(1.0)` for each criterion in table order, normalised. Cell shifts: base weights; for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added to the score and clipped to 1 to 5. Totals are rounded to nine decimals, and a tie shares the draw equally. Shares are stated to one decimal, and pass within 0.1 points of the exact counts (count / 200, a tie sharing its draw as a fraction); totals pass within half a unit of their last digit, and a flip point within one unit of its last digit.
