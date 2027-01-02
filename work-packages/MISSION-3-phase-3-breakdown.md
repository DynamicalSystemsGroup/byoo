# Mission 3, phase 3: the breakdown (the design sprint, D-6)

| | |
|---|---|
| **Status** | Approved by the ACE, Wed 30 Dec 2026, 10:46 (`work-packages/MISSION-3-decisions.md`), with WP25's open decision taken as (a): the typed result of a move is a twentieth item. Drafted 10:35 by the scope agent for PM12, revised 10:42 after a fresh drift review; counts applied by the PM as that approval directs. A plan, not a contract: only WP25 is firm, and the rest is revisited at each acceptance |
| **Phase** | `MISSION-3.md`, the phase table's row 3 (feeding rows 4 and 5); D-6; G4, G5, G6, G10; R-15, R-17, R-18 |
| **Inputs** | `MISSION-3-decisions.md` (30 Dec, 10:27); `WP24-decisions.md` (10:27); `WP22-decisions.md` (00:36); `notes/mission-3/examples/README.md`; `notes/mission-3/research/README.md`; the contracts in `notes/mission-2/architecture/contracts/` and `spec/`, at `e98f3eb8` on `dev` |

## The twenty items

Kinds: **change**, to an existing slot or hookup contract (his review, R-15); **new**, a contract where none exists (R-15); **ruling**, a design question his ruling settles before any contract text, which may need the glossary; **none**, no contract change, with why. X1 to X7 are the examples record's discoveries, in its table's order. Items that share a question are merged.

| Id | Name | Kind | Contract touched | Batch, question |
|---|---|---|---|---|
| Q1 | the laws of motion have no owner | change | C-P1 (the world model slot, to which the laws of motion belong); `spec/logical/declarations.py::GameDeclaration` (`tau`, `Action.wr`) | 1, 1.1 |
| X7 | a guard cannot read the move's parameters | change | C-P2; `spec/functional/base.py::Belief` | 1, 1.2 |
| F1 | a rule's guard may be undetermined | change | C-P2; `spec/logical/declarations.py::Condition`, `spec/logical/components.py::state_check` | 1, 1.3 |
| Q8 | why a coupling cannot be determined | new | none for the coupling slot (C-K1 to C-K6 are Mission 2's couplings between parts); `spec/logical/declarations.py::Condition` | 1, 1.3 |
| F2 | a grant names a stage | change | C-K1.4 (a grant names no stage), C-P5; `spec/logical/declarations.py::Roles`, `spec/logical/components.py::role_check` | 1, 1.4 |
| F6 | a metric's range has a silent default | none | C-P3.3 already requires a range and refuses its absence; `spec/logical/declarations.py::Metric` departs from it | 2, notice |
| X1 | the potential, exact or ordinal | ruling | C-P3; the glossary's *potential* leaves it open | 2, 2.1 |
| X2 | a move that leaves the mover's cost unchanged is admitted | change | C-P3.5 (F-B18: a weighting that does not rise); `spec/logical/oracles.py::rule_holds` | 2, 2.2 |
| X3 | the weights name a metric, not a mover | change | C-P3.5, C-K4; `spec/logical/declarations.py::Rule` | 2, 2.2 |
| Q9 | what keys a playbook | new | none for playbooks; C-B5.3 (the listing's guidance); `spec/logical/listing.py` | 3, 3.1 |
| F3 | a reading's how and when | change | C-B1 (read); `spec/functional/base.py::Read`, `spec/logical/binding.py::observation` | 4, 4.1 |
| F4 | the source is a label, not a proof | ruling | C-B1; `spec/functional/base.py::Read`, `spec/logical/binding.py::bind` | 4, 4.2 |
| Q2 | a late or lost receipt, and a retry's identity | change | C-B1 (the conditional write and its receipt), C-B5.14 to C-B5.16; `spec/functional/base.py::MoveResult`, `spec/logical/components.py::advance` | 4, 4.3 |
| RK | the typed result of a move | change | C-B5 (the typed results); `spec/functional/base.py::MoveResult`, `::Reply`; the phase 3 row of `MISSION-3.md` names the result kinds (WP25's open decision, taken as (a)) | 4, 4.4 |
| X4 | the second badge while a receipt is dropped | change | C-B1, C-B5.14 to C-B5.16; `spec/functional/base.py::HeldState` | 4, 4.5 |
| X5 | a late receipt has no input | change | C-B1, C-B5.14 to C-B5.16; `spec/functional/base.py::MoveResult` | 4, 4.5 |
| Q3 | an oracle never acts on the world | ruling | C-B2; `spec/logical/oracles.py::execute` | 4, 4.6 |
| Q7 | ledger integrity across entries | change | C-P4, C-B3 (the envelope); `spec/functional/base.py::entry`, `::intact`; `spec/logical/declarations.py::LogRule` | 5, 5.1 |
| X6 | a chain check over several entries | change | C-B3; `spec/functional/base.py::intact` | 5, 5.1 |
| F5 | the logs' persistence binding | change | C-B3, C-P4; `spec/logical/components.py::Custodian`, `spec/functional/byoo.py` | 5, 5.2 |

Counts by kind: change 14, new 2, ruling 3, none 1.

- **Merged.** F1 with Q8 (1.3): both are today's `Condition`, a guard returning true, false or none; the question is where a third value may live, a rule's guard or a coupling, and what it carries. X2 with X3 (2.2): both ask what the improvement rule judges for the mover, whether improvement is strict and whose standing it reads. X4 with X5 (4.5): what the held state says after a receipt that is dropped or late. Q7 with X6 (5.1): the chain check is the part Q7 found missing.
- **Not merged.** X7 stays apart from F1: F1 is a guard's values, X7 its inputs. One answer to X7, a guard reading the state the move would produce, rests on 1.1, so the two sit in one batch. F2 is a question because C-K1.4 says a grant names no stage, while `spec/` makes a grant a role, an action and a stage, and the review desk needs the stage: whether to loosen C-K1.4 or tighten `spec/` is the question, and the departure is part of its options. F6 is a notice: C-P3.3 is unambiguous, and `spec/` departs from it.

## The batches

| Batch | Contract area | Contracts | Questions |
|---|---|---|---|
| 1 | the game's declaration: world model, rules, roles, couplings | C-P1, C-P2, C-P5, C-K1; a new coupling contract | 4 (1.1 to 1.4) |
| 2 | metrics | C-P3, C-K4 | 2 (2.1, 2.2), with F6's notice |
| 3 | playbooks | a new playbook contract; C-B5.3 | 1 (3.1) |
| 4 | hookups: sensor, actuator, oracle | C-B1, C-B2, C-B5 (C-B5.14 to C-B5.16) | 6 (4.1 to 4.6) |
| 5 | the ledger and the logs | C-P4, C-B3 | 2 (5.1, 5.2) |

He sees **fifteen questions in five requests**, and one notice, in two sittings: batch 1 first, then batches 2 to 5 together. Each question has one answer: plain options with no leaning, the test that pins today's behaviour (for F5 and Q3, which needed no example, the research record's row), and what a ruling changes. Batch 1 goes first because 1.1 bears on 1.2, and 1.4 on 3.1.

## The packages, in order

1. **WP25, the requests.** The five requests, the design record's index of the twenty and its form check; no contract changes. Fixes the questions, their evidence and what each ruling edits, so that a ruling is applied without re-reading phase 2.
2. **WP26, the declaration's contracts corrected.** Batches 1 to 3 applied as ruled: C-P1, C-P2, C-P3, C-P5, C-K1, C-K4, C-B5.3 and the new coupling and playbook contracts, with `spec/logical/` and `spec/functional/base.py`, each with its Version raised and each ruled item's pins turned into checks of the new behaviour. Fixes the slots' contracts for the studies and for phase 4.
3. **WP27, the hookups' and the records' contracts corrected.** Batches 4 and 5 the same way: C-B1, C-B2, C-B3, C-B5 (C-B5.14 to .16 only), C-P4, with the `spec/` symbols the batch 4 and 5 rows name. It may run beside WP26, with their units on shared `spec/` files in sequence. Fixes the hookup and ledger contracts.
4. **WP28, the trade studies, and the design record closed.** One study per part, in the house form of `notes/mission-2/architecture/trade-studies/`, from the research record's candidates and against the corrected contracts: an existing tool or own code, the alternatives, upkeep, and why a lighter tool or own code would not do (R-18, G10). The index then holds each contract's invariants and Version, and Q4's seam for phase 5. Ends at the ACE's acceptance of the design, phase 3's gate.

**Against the PM's shape.** Kept: requests first, each batch applied after its ruling, the studies after the contracts. Changed: two application packages by contract family, not one per batch, since five small gates add overhead and two give the ACE one judgement each over files that belong together; and no separate package for the design record, since WP25 opens its index, WP26 and WP27 keep it, and WP28 closes it with the studies.

**Against WP23.** WP23-U2c and U2d rename the design set's prose, U2d in `architecture/contracts/`. WP25 writes only new files, citing contracts by id and Version and `spec/` by symbol, so the renames leave its citations standing. WP26 and WP27 edit `contracts/` only after U2d merges. A glossary change a ruling needs goes to WP23 while it is open, otherwise to the applying package, by his ruling.

## What this fixes, and what is left

- **Fixed:** the kinds and merges; five batches, fifteen questions and two sittings; the order of requests, application, then studies; no contract text or `spec/` edit before its ruling (R-15), and no base code before the design is accepted (R-18).
- **Left to later gates:** his rulings, and with them the size of WP26 and WP27; whether studies of parts no question touches (the image definition, the MCP and command-line adapter) open before WP27's acceptance (the ACE's call at WP25's acceptance); Q4 (phase 5's template game). Phases 5 and 6's opening-sprint designs extend D-6 in those phases (`MISSION-3.md`) and are not planned here.
