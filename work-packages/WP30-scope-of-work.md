# WP30 — Scope of work: the sequencing engine, brought to design parity (D-6)

| | |
|---|---|
| **Status** | DRAFT for the ACE (Thu 31 Dec 2026, 08:19, by PM13; revised 08:24 after a fresh drift review, and again after 6.14's ruling at 08:28). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP30-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP30-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP30-decisions.md`. Inside the package, his review of the contract text (R-15) is a gate, recorded with its time in `MISSION-3-decisions.md` |
| **Mission** | `MISSION-3.md`: the phase 3 row, D-6, R-15, R-18. His direction in `notes/inputs/sequencing-engine.md`; `WP28-decisions.md`, Thu 31 Dec 2026: 07:57, 08:04, 08:09, 08:17, 08:18, 08:28 |

## Purpose

byoo's base must turn moves, observations and actuations that arrive asynchronously into one canonical sequence of events. Production blockchains and smart-contract systems solve this problem: pending transactions wait in a pool, oracles feed outside facts in, and blocks fix the order. Request 6 asked about these details one at a time (the ledger, move identities, pending moves, ordering), and he chose a step back instead. This package runs a spike, a research loop and a design loop. It brings the engine's design to the level of the rest of phase 3's design, so that he reviews the whole design at one level before WP28's acceptance. The engine is machinery. The rules it applies (ordering, block sizing and the like) are declared by the game through the ledger slot (C-P4).

## Goals

- **G1. The spike:** learn from a working sketch what the machinery needs from the slot.
- **G2. The research loop:** learn from production systems, BlockScience's and DSG's work and economic games as estimators; answer each folded question with evidence and options.
- **G3. The design loop:** functional and logical design with contract text at parity, for his review.
- **G4. The record kept:** each folded question traced from request 6 to its finding or clause.

## Non-goals

- Choosing ledger software, or whether existing blockchain software is used. Both are physical choices for phase 4.
- Going beyond parity, or overspecifying: no physical design and no trustless consensus. Players are permissioned (C-B4).
- Any edit under `spec/`, `tests/contract_examples/` or `scripts/`. The executable form follows his review (default 4).
- Request 6's ruled items: 6.1 (c), 6.7 (b) and 6.14. These go to the applying package below.
- Sending text to him and recording his review (the ACE's); merges to `main` (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The spike**: a short sketch and its record, `notes/mission-3/research/sequencing/spike/` (default 1) | G1 |
| D-2 | **The research record**: `notes/mission-3/research/sequencing/README.md`. It covers the sources by class, the comparison on R-2's dimensions, a finding for each folded question, and 6.4's trade study with the ACE's call | G2 |
| D-3 | **The design**: a functional section (the engine's functions and flows) and a logical section (the contract text, with invariants and test forms). The text lands as a new contract in `parts.md` or as clauses of existing ones, which the design loop chooses and the trace shows (default 2). Any glossary text, such as for 6.13, is included. A trace table runs from each folded question to its clause or open question | G3 |
| D-4 | **Request 7**, holding what the design cannot settle on its own, in the request form of `notes/mission-3/design/requests/` (default 3) | G3 |
| D-5 | **The records**: the design record's Findings rows for the folded questions point to WP30, and Batches row 7 is added | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The spike** runs one fixture of interleaved moves, observations and actuations to one canonical sequence under two different sequencing-rule declarations. It records what the machinery needed from the declaration (default 7) | A reviewer reruns it; the record lists the needs |
| R-2 | **The research.** Each source class is read: production permissioned ledgers and smart-contract systems; BlockScience's MAIDS, GDS and cadCAD post and what it cites; economic games as estimators; DSG's mechanism and market design via GDS and MAIDS. The comparison covers pending moves, ordering, block or batch sizing, how observations clear, identities and replay, finality and permissioning (default 5). Each of 6.2, 6.3, 6.4, 6.5, 6.6, 6.8, 6.9, 6.10, 6.11, 6.12 and 6.13 has a finding with evidence and options. The 6.2 ruling (c) is an input, reopened here; the 6.3 ruling, a move identity scoped by its actor, is an input | A fresh review against this list; the record cites only public sources |
| R-3 | **Machinery, not rules.** Every element of the design is tagged as the base's machinery or as a rule declared through the ledger slot. No ordering or sizing rule is fixed in the base. Observations clear before moves | The trace table; a fresh review |
| R-4 | **Parity.** The text uses the contracts README's form: five fields, each invariant with a trace and a test form, and Versions raised where clauses change. It goes level by level (`notes/architecture-practice.md`), with nothing physical. Each folded question is answered by a clause, by a question in request 7, or by a stated reason it lies beyond parity | The diff; a fresh review against the rest of the contracts |
| R-5 | **The gate.** The text merges as he reviewed it, with his changes re-reviewed fresh. No commit of this package touches a gated path | `git log --first-parent dev -- spec tests/contract_examples scripts`, which must show no commit of this package; `git diff <reviewed> <merged>` |
| R-6 | **The records.** Each folded question's Findings row points to WP30, and Batches row 7 exists if request 7 is written | `tests/scripts/test_design_record.py` |
| R-7 | **Bounds and method.** The glossary's words; `uv.lock` unchanged. No private source committed or named. The chief engineer is quoted only in `notes/inputs/` and approval records. Units of about 600 lines or fewer, each reviewed fresh; no AI attribution | `scripts/check.sh`; `tests/scripts/test_design_record.py`; `uv lock --check`; the reviews |

## Definition of good

- He reads one design and sees a small machine, not overspecified: rules from the game, observations first, one canonical sequence, at the depth of the rest.

## Definition of good enough

- R-1 to R-4 met; his review of D-3 and D-4 recorded with its time; R-5's log clean; a fresh review bounded to R-1 to R-7 finds no open defect; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above.

## Suggested units and blast radius

Units (the PM's call): U1 the spike; U2a to U2c the research by source class, ending in the findings and 6.4's study; U3 the design, trace and request 7, reviewed fresh and sent by the ACE; U4 his changes, re-reviewed fresh. Writes: `notes/mission-3/research/sequencing/`; the contracts the design touches (listed in U3's report); the glossary and crosswalk only for text he reviews; `notes/mission-3/design/` and `tests/scripts/test_design_record.py` if request 7 needs it; the PM's records. Not: `spec/`, `tests/contract_examples/`, `scripts/`, `pyproject.toml`, `uv.lock`, `.github/`, `MISSION-3.md`.

## The applying package

**WP31, request 6's rulings applied.** It covers 6.1 (c), where the state check refuses a value of the wrong kind, and 6.7 (b), a contract for the coupling slot as Interface plus core. It also covers 6.14 as approved at 08:28: *signal* and *verdict* added to the glossary, *answer* narrowed to an oracle's, the two contract edits that follow, and C-B5's Version raised. WP30's text uses these words, and WP31's glossary text lands first. Its text goes to him for review, then into `spec/`. The ACE scopes it separately. It may run beside WP30, since WP30 writes no `spec/`. Where both touch one clause (C-P2.5, for 6.2 and 6.7), WP31's text lands first (default 6). WP28's acceptance waits for both.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. The spike lives in the research folder, ruff-clean, imported by nothing, kept as evidence. 2. Where the engine's clauses land is the design loop's call, shown in the trace. 3. Open questions go to him as request 7, in the house form. 4. The executable form in `spec/` is scoped after his review, in WP31 or its own package, as the ACE decides. 5. R-2's comparison dimensions. 6. WP31's text lands before WP30's where they share a clause or a glossary entry. 7. R-1's fixture: one interleaved case under two sequencing-rule declarations.

## Open decisions (for the supervisor)

None. Placement, inputs and non-goals are his (08:09, 08:17) and the ACE's (08:18).
