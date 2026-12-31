# WP31 — Scope of work: request 6's rulings applied (6.1, 6.7, 6.14) and the potentials reworded (D-6)

| | |
|---|---|
| **Status** | DRAFT for the ACE (Thu 31 Dec 2026, 08:35, by PM14; revised 08:39 after a fresh drift review and 08:43 after a delta review). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP31-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP31-decisions.md`. His review of the text (R-15) is a gate inside the package, recorded in `MISSION-3-decisions.md` |
| **Mission** | `MISSION-3.md`: phase 3, D-6, G4, R-15, R-18. `WP28-decisions.md`, Thu 31 Dec 2026: 05:15 (WP28's R-10: an applying package before the design acceptance), 07:57 and 08:09 (6.1 (c)), 08:17 (6.7 (b)), 08:28 (6.14's mapping), 08:32 (item 2 reopened); `notes/inputs/sequencing-engine.md`. `WP30-decisions.md`, 08:33. Request 6 as sent: `4ad2f97e7` |

## Purpose

He has ruled three of request 6's questions and reopened one completed change. 6.1 (c): the state check refuses a value of the wrong kind. 6.7 (b): the coupling slot gets a contract, interface and core. 6.14: *signal* and *verdict* join the glossary and *answer* is kept for an oracle's. Item 2: the base lets a game's designer configure one or more potentials and declare admissibility rules on a move's expected change in each; a game may use none. This package writes the text for his review, checks that such a rule is expressible and enforceable, then makes the executable contract in `spec/` (R-18). WP28's acceptance waits for this package and WP30.

## Goals and non-goals

- **G1. The text, reviewed first (R-15).** One diff of contract and glossary text; his review is recorded before any `spec/`, pin or check change lands.
- **G2. The potentials checked.** A test shows whether the rule is expressible and enforceable; a gap goes to him as a finding, not an edit.
- **G3. The executable contract.** The kind check, the coupling slot and the retired *answer* in `spec/`, each invariant tested.
- **G4. The records.** S1 F1, S7 F1 and V2 read applied; the sight table brought up to date.
- **Not:** the questions folded into WP30 (6.2 to 6.6, 6.8 to 6.13); 6.7 (c)'s text form and revision comparison; closing a gap G2 finds; base code, dependencies, or S7's evaluator (phase 4); sending the text and recording his review (the ACE's); merges to `main` (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The text**, one diff, with a trace table, ruling to clause, marking each default that writes text as the ACE's reading. 6.1: C-K2.3 and C-B5.9 gain the check and the reading; C-P1 says the world model leaves the check to the state check. 6.7: a new contract for the slot (default 3), C-P2.5 and C-B2.5 where the slot bears on them, and the README's table. 6.14: *signal* and *verdict* in the glossary (default 6); section 9's *answer* line says the word is an oracle's (it already does; the trace says so, and the line changes only if the new entries require it); C-B5.14's "an adapter's answer" becomes "the adapter's reply" and C-B5.25's "an answer of an adapter and a guard" becomes "a guard's verdict" and "the adapter's reply"; C-B5's Version raised. Item 2: the glossary's introduction, *metric*, *potential* and *unquantified* lines, and the crosswalk. Each touched Version raised | G1 |
| D-2 | **The potentials check**: a fixture with two configured potentials and actions whose rules admit a move only on a nonpositive expected change, or a strictly negative one with a coefficient; its result; any gap as a question (default 5) | G2 |
| D-3 | **The executable contract**: the shape C-P1 declares, read by the state check (6.1); the slot's declaration and checks (6.7); the retired *answer* replaced in the docstrings and names of the four files 6.14 (b) lists, with no new symbol for *signal*; planted tests in `tests/contract_examples/` | G3 |
| D-4 | **The records**: the three Findings rows applied; the ten sight-table rows sent at 05:42 marked seen on 31 Dec 2026, WP26's 14:40 row reopened and pointing here; WP31's own his-sight rows indexed in the same push; a Batches row for any D-2 question; the examples record citing new tests | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The text.** Each changed clause has its trace and test form (contracts README, section 2); the new contract has the five fields. Nothing goes beyond the rulings except the defaults | The diff; a fresh review against the rows of 07:57, 08:09, 08:17, 08:28 and 08:32 |
| R-2 | **The gate.** Nothing under `spec/`, `tests/contract_examples/`, `tests/scripts/` or `scripts/` lands before his review, except D-2's result as a record. The text merges as reviewed, his changes re-reviewed fresh; the vocabulary checks merge with the text (default 7). Where WP30 shares a clause or entry, this text lands first | `git log --first-parent dev -- spec tests/contract_examples tests/scripts scripts`: no commit of this package before the review row; `git diff <reviewed> <merged> -- notes/mission-2/architecture/contracts docs/vocabulary` shows only his changes |
| R-3 | **6.1.** A move whose posterior holds a value of the wrong shape for its kind of fact is refused as not admissible; such an observation reads as cannot be determined with that reason; each names the fact and the shape found. A forbidden combination is a guard on the posterior (default 2) | Planted cases: wrong-shape move, wrong-shape observation, right-shape value, and in `spec/` an example game with no shape declared |
| R-4 | **6.7.** The contract states: facts in, each by a declared name; one answer out, true, false or cannot be determined, an unknown fact never false; a declared schema for each fact and the answer; a typed refusal; one coupling's failure not stopping the others; no reach to an actuator; whether the six joins are instances (default 4) | One planted test per invariant, red before green |
| R-5 | **6.14.** *signal* (excluding a player's request) and *verdict* are entries in the glossary's form; *answer* names only an oracle's reply. The vocabulary check flags the retired use, as 6.14 (b) says. The other uses of the verb in the contracts (C-P2.5, C-B1.10, C-B1.14, C-B3.13, C-B5.2, C-B5.16, C-B5.24's test form, and the Interfaces of C-B1 and C-B5) are listed in the trace table and change only as he asks (default 8) | `tests/scripts/test_glossary_rulings.py`, exactly two new entry names; planted "a guard's answer" and "an adapter's answer" fail the check; `scripts/check.sh` |
| R-6 | **Item 2.** The four glossary lines and the crosswalk say a game may have one or more potentials, configured by its designer, and need have none; nothing else changes for item 2 | The diff; a fresh review against 08:32 |
| R-7 | **The check.** D-2 runs through `spec/` against C-P3.5 and `spec/logical/oracles.py::rule_holds` and states, for each rule, expressible and enforced, or the gap with clause and symbol | The test, rerun by a reviewer; any question in the request form |
| R-8 | **Bounds and method.** As D-4 for the records; `uv.lock` unchanged; the glossary's words; test first, red before green; units of about 600 hand lines or fewer, each reviewed fresh; no AI attribution | `tests/scripts/test_design_record.py`, `test_examples_record.py`; `uv lock --check`; `scripts/check.sh`; the units' runs |

## Definitions

- **Good:** he finds his four answers in one diff and no more: values checked where moves are admitted, a coupling with a contract, one word per kind of reply, potentials a designer may configure and rules can enforce.
- **Good enough:** his review of D-1 recorded; R-2's log clean; D-2's result stated and any gap sent; R-3 to R-5's tests green; two new glossary entries; D-4 done; a fresh review bounded to R-1 to R-8 finds no open defect; `scripts/check.sh --full` and CI on `dev` green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units and blast radius (the PM's call)

U1 the text (D-1), with U2 (D-2 in a scratch fixture) beside it so its result reaches him with D-1; after his review, U3 6.14 in `spec/`, U4 6.1, U5 6.7; U6 the records and the closing review. Writes: the contracts (`parts.md`, `couplings.md`, `adapter.md`, `README.md`; `bindings.md` only for C-B2.5 (6.7) and by default 8); the glossary and crosswalk; `tests/scripts/test_glossary_rulings.py` and the vocabulary scripts' lists; `spec/logical/`, `spec/functional/`; `tests/contract_examples/`; `notes/mission-3/design/`, `notes/mission-3/examples/README.md`; the PM's records. Not: `notes/mission-3/research/sequencing/`, `MISSION-3.md`, `pyproject.toml`, `uv.lock`, `.github/`.

## Agent's defaults (approved or changed as one decision)

1. The state check reads the shape C-P1 already declares for each kind of fact; `GameDeclaration` gains only that shape, optional in `spec/` so existing examples run unchanged; S1 F2's full kinds stay a phase 4 input.
2. A forbidden combination is a guard on the posterior (WP26's 1.2); shown to him in the trace.
3. The slot's contract goes in `couplings.md`, with the next free id.
4. The six joins are said not to be instances unless the text shows one is; shown to him in the trace.
5. A D-2 gap is one question in the request form, with the next free number in the Batches table, sent with D-1.
6. *signal* goes in section 4 (between the game and the world) and *verdict* in section 3 (playing).
7. The vocabulary checks merge with the text in U1 (WP29's default 7); the retired use's hits in `spec/` are held by transitional rows of `scripts/vocabulary-allow.txt`, which U3 removes with its edits.
8. The verb's other contract uses stay unless he asks; the trace lists each with its word by the mapping (*verdict*, *reading* or *receipt*).

## Open decisions

None. Defaults 1, 2, 4 and 8 go to him in D-1's trace table.
