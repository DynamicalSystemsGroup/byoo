# WP25 — Scope of work: the requests for his review (D-6), phase 3's first package

| | |
|---|---|
| **Status** | DRAFT (Wed 30 Dec 2026, 10:35, by the scope agent for PM12; revised 10:42 after a fresh drift review). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP25-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP25-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP25-decisions.md`. Phase 3's gate is his review of each contract change and the ACE's acceptance of the design |
| **Mission** | `MISSION-3.md`: the phase 3 row, D-6, G4, G5, G6, G10, R-15, R-17, R-18; `MISSION-3-decisions.md` (30 Dec, 10:27: phase 3 takes the ten rows, the seven discoveries, F5 and Q3); `WP24-decisions.md` (the acceptance row, 10:27); `WP22-decisions.md` (the acceptance row, 00:36: F5 and Q3 need no example; Q4 is phase 5's); `work-packages/MISSION-3-phase-3-breakdown.md` |

## Purpose

Phase 3 corrects the slot and hookup contracts by what phases 1 and 2 found, and each change goes to the chief engineer (R-15). Nineteen items come in: the ten phase 2 rows other than Q6 (wrong: F1, F2, F3, F4, F6, Q2, Q7; not expressible: Q1, Q8, Q9), the seven discoveries of the examples record, and WP22's F5 and Q3. This package turns them into the requests he rules on: each item sorted by kind and merged where it shares a question, the questions batched by contract area into five requests, each question with one answer, plain options with no leaning, the played evidence and what a ruling changes. It opens the design record (D-6) with an index that the later packages extend. It changes no contract, writes no base code and adds no dependency.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| P25 | `e98f3eb8`, the `dev` head this scope is written against | The contracts, `spec/` and the pinned tests the requests cite. WP23-U2b to U2d rename words meanwhile (U2d in `architecture/contracts/`), so a request cites a contract by id and Version and `spec/` by path and symbol, never by line *(default)*, and the check reads them at the unit's own head |

## Goals

- **G1. Each of the nineteen sorted (D-6, G6; the 10:27 row).** Into one of four kinds, citing the contract it touches, and merged with the items it shares a question with.
- **G2. His review asked in few, well-formed questions (R-15; the phase 3 row).** One request per contract area, each question settling its items, with options he can choose among without opening the records.
- **G3. Contracts untouched until ruled (R-15, R-18).** No contract text, `spec/` module or pinned test changes in this package.
- **G4. A design record that phase 3 extends (D-6).** Its index records each item's kind, batch, question, ruling and status, in a form that the applying packages and the trade studies extend and a check binds.

## Non-goals

- Applying a ruling: editing a contract's text or Version, `spec/`, or a pinned test under `tests/contract_examples/` (WP26, WP27).
- The component trade studies (WP28); base code (R-18); any dependency.
- Sending the requests to him and recording his rulings: the ACE's acts, after acceptance.
- Any change to the glossary (his rulings; WP23 owns the vocabulary and its renames).
- Q4 (phase 5's template game; WP28 notes its seam), Q5 (WP23), and Q6's row (not a fault; its question returns as X1).
- New example games or new pins: F5 and Q3 needed no example and get none.
- Which trade studies open before WP27's acceptance (the ACE's call).
- Phases 5 and 6's opening-sprint designs, which extend D-6 in those phases.
- Merges to `main`, tags, releases and settings (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The five requests**, `notes/mission-3/design/requests/`: `1-declaration.md` (world model, rules, roles, couplings: 1.1 to 1.4), `2-metrics.md` (2.1, 2.2, and F6's notice), `3-playbooks.md` (3.1), `4-hookups.md` (4.1 to 4.5), `5-ledger-and-logs.md` (5.1, 5.2) | G1, G2 |
| D-2 | **The design record's index**, `notes/mission-3/design/README.md`: the nineteen rows (id, name, source, kind, contract touched, batch and question, ruling, status), the batches, and the counts | G1, G4 |
| D-3 | **The record's check**, `tests/scripts/test_design_record.py` | G1 to G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Kinds.** The index has the nineteen ids once each: F1, F2, F3, F4, F6, Q1, Q2, Q7, Q8, Q9; X1 to X7, the examples record's discoveries in its table's order; F5, Q3. Each has one kind: **change** (an existing slot or hookup contract), **new** (no contract exists), **ruling** (a design question settled before any contract text), **none** (no contract change, with why). Each cites what it touches: a contract id of `notes/mission-2/architecture/contracts/README.md`, a `spec/` path and symbol, or "none" with the reason | D-3: the ids, the kinds, and that ids, paths and symbols resolve; a fresh review against the examples and research records |
| R-2 | **Merges and batches.** Items sharing a question share its id; every id is in exactly one question or notice; each question is in one batch, and each batch is one request. The merges, batches and question count are the breakdown's (fourteen questions, one notice), and the index states the count; a change to them is an ACE note in `WP25-decisions.md` | D-3: every id placed once, and the counts in the index match the requests |
| R-3 | **A well-formed question.** A heading `### n.m <name>` and six bold labels in order. **Items:** its ids. **Contract:** each contract id with its current Version, and the `spec/` symbols. **Question:** one sentence ending in a question mark, about what a game or the base must do, naming no tool or library. **Evidence:** at least one pinned test as `file::function`, each with one sentence on what it shows today (F5 and Q3: the research record's row and the `spec/` symbol). **Options:** two to four, lettered, each one plain sentence; where today's behaviour is coherent, one option keeps it and states it in the contract. **What a ruling changes:** a line per option naming the contract text and invariants edited, the `spec/` symbols, the pinned tests that turn from a pin of today into a check of the new behaviour, whether the glossary changes, and any other question it bears on. A question has one answer, and its options carry no leaning | D-3: labels in order, two to four lettered options, a ruling line for each letter, each Version equal to its contract's Version line, each test function defined, the question line ending in `?`; a fresh review for one plain sentence, one answer, the problem level, no tool and no leaning |
| R-4 | **Played evidence.** Each cited test exists, passes at the unit's head, and is cited for that item in the examples record's results or discoveries table, so that a ruling knows the pin it turns | D-3: the test is defined and cited for that id; `uv run pytest tests/contract_examples` green |
| R-5 | **A notice for each item of kind none**, in its batch's request under `### Notice: <id>`, with **Items**, **Contract**, **Evidence** and **What changes**, and no options. It asks nothing; it shows him every `spec/` edit phase 3 will make | D-3; a fresh review of the reason |
| R-6 | **Contracts untouched.** The package's diff touches only the blast radius, and nothing under `spec/`, `notes/mission-2/`, `tests/contract_examples/`, `tests/support/`, `docs/`, `.github/`, `pyproject.toml` or `uv.lock` | Each unit's `git diff --stat dev...<unit>`; `uv lock --check` |
| R-7 | **Words.** The glossary's and the 29 Dec rulings' (rig, assessment, plugin, adapter, resolution, realisation, binding), in their senses; none of section 8. Mission 2's contract titles that use a word in a retired or other sense (C-B2 *Oracle* for the measures' interface; C-K1 to C-K6 *couplings* between parts) are cited as titles, and each request says where they differ from the glossary's sense *(default)* | `git grep -ciEw 'measurements?\|fittings?\|trajector(y\|ies)\|deployments?'` over the new paths, each hit a listed identifier or ruled use; `scripts/check.sh` (vocabulary and identifier steps); a fresh vocabulary review |
| R-8 | **Method.** Test first: the check has a planted case for each fault it names, red before green; units of about 600 lines or fewer, each reviewed fresh; no AI attribution; synthetic, with no private source; the chief engineer quoted nowhere | D-3's own cases and the units' pasted runs; `git log`; a fresh review |

## Definition of good

- He rules each batch in one sitting from its request alone, choosing among plain options without opening the records.
- Each ruling maps to a known contract edit and a known pin to turn, so WP26 and WP27 apply it without asking again.

## Definition of good enough

- Five requests, with fourteen questions and one notice; each of the nineteen ids in exactly one of them (D-3 green).
- The index has nineteen rows with their ruling and status columns, each in one of the four kinds, the batches, and the counts stated (change 13, new 2, ruling 3, none 1; fourteen questions; or as amended by an ACE note).
- Every cited test is defined and `uv run pytest tests/contract_examples` is green; every cited Version matches its contract.
- No file outside the blast radius changed; `uv.lock` unchanged.
- A fresh review of the package bounded to R-1 to R-8, and a fresh vocabulary review, find no open defect; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. The ACE then sends the requests to the chief engineer and records his rulings in `MISSION-3-decisions.md`; WP26 and WP27 are scoped as the rulings arrive.

## Suggested units (the PM's call after approval; not a requirement)

- **U0**: the check (D-3), test first with its planted cases, and the index skeleton with the nineteen rows.
- **U1** (after U0): requests 1 to 3 (declaration, metrics, playbooks). **U2**: requests 4 and 5 (hookups, ledger and logs). U1 and U2 own disjoint files and run in parallel.
- **U3** (last): the index's counts and ruling column from the requests; the fresh reviews of R-1 to R-8 and of the vocabulary.

## Blast radius

Writes: `notes/mission-3/design/` (new: `README.md`, and `requests/` with five files), `tests/scripts/test_design_record.py`, and the PM's records (`work-packages/WP25-*.md`, `board.md`, `INDEX.md`, `briefs/`). Reads only: the contracts, `spec/`, `tests/contract_examples/`, the examples and research records, the glossary, `MISSION-3.md`. No change to `spec/`, `notes/mission-2/`, `tests/contract_examples/`, `tests/support/`, `docs/`, `.github/`, `pyproject.toml`, `uv.lock` or WP23's files.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Where:** the requests in `notes/mission-3/design/requests/`, one file per batch, numbered in the order he is asked; the index at `notes/mission-3/design/README.md`, beside the research and examples records; WP28's studies later in `notes/mission-3/design/trade-studies/`. *(default)*
2. **The kinds, merges and five batches** are the breakdown's; X1 to X7 number the examples record's discoveries in its table's order. *(default)*
3. **The question's form** (R-3) and **the notice's form** (R-5). *(default)*
4. **Citations** by contract id with its Version, and by `spec/` path and symbol; never by line. *(default)*
5. **Evidence for F5 and Q3** is the research record's row and the `spec/` symbol; no pin is written for them. *(default)*
6. **F6 is a notice, not a question:** C-P3.3 already requires an acceptable range and refuses its absence, and `Metric.eps`'s default departs from it. F2 is a question: C-K1.4 says a grant names no stage, while `spec/` (`Roles`, `role_check`) makes a grant a role, an action and a stage, and the review desk needs the stage; whether to loosen C-K1.4 or tighten `spec/` is the question, and the departure is part of its options. *(default)*
7. **The index's ruling column** reads "asked" until the ACE records his ruling in `MISSION-3-decisions.md`, then that row's time; status is asked, ruled or applied. WP26 to WP28 extend the index, and D-3 binds its form as WP22's and WP24's checks bound theirs: form, ids, paths, symbols, test names and Versions, never content. *(default)*
8. **No leaning:** a request gives plain options and no recommendation, as the decision loop requires. *(default)*
9. **Order of asking:** batch 1 first, since 1.1 bears on 1.2 and 1.4 on 3.1; the ACE may send all five at once. *(default)*
10. **Mission 2's titles** in a retired or other sense are cited as titles, with the difference said (R-7). *(default)*

## Open decisions (for the supervisor)

1. **The typed result of a move.** The phase 3 row of `MISSION-3.md` names the result kinds among the contracts to correct, and the code inventory's R-5 gap finds no "applied and actuated" and warnings on a permissible move only, but they are not among the nineteen. (a) Add them as a twentieth item, kind change, in batch 4 beside the receipt question 4.3. For (a): the mission's phase row names them, and WP22 tied a missing receipt to the result kinds (Q2). (b) Leave them to phase 4 as machinery with no contract change, and say so in the index. For (b): the ACE's nineteen do not include them, and phase 4 builds the result machinery. Choosing (a) changes the counts in the breakdown, R-2 and good enough together, to fifteen questions.
