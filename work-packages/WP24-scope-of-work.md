# WP24 — Scope of work: examples against the contracts (D-5), the first package

| | |
|---|---|
| **Status** | DRAFT (30 Dec 2026, 08:47, by the scope agent for PM12; revised 08:51 after a fresh review and the ACE's note of 08:50). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP24-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP24-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP24-decisions.md`. Phase 2's gate is the ACE's |
| **Mission** | `MISSION-3.md`: the phase 2 row, D-5, G6, G8, R-15, R-18, R-20; `MISSION-3-decisions.md` (30 Dec, 00:36); `WP22-decisions.md` (the acceptance row, 30 Dec, 00:36: where each discovery goes); `WP22-discoveries.md` and `notes/mission-3/research/README.md` (F1 to F6, Q1 to Q9); `WP24-decisions.md` (the ACE's note of 30 Dec, 08:50: 'not expressible' is a finding); the glossary and the 29 Dec rulings' words (`work-packages/briefs/wp23-glossary-draft.md`) |

## Purpose

Phase 3 corrects the contracts, each change to the chief engineer (R-15), and should correct them from play, not from reading. WP22's acceptance placed eleven discoveries in phase 2, each to be pressed by an example built to expose it: F1 guard conditions undetermined, F2 a grant names a stage, F3 a reading's how and when, F4 the source a label, F6 a metric range's silent default, Q1 the laws of motion's owner, Q2 a late or lost receipt, Q6 exact or ordinal potential, Q7 ledger integrity, Q8 why a coupling is undetermined, Q9 what keys a playbook. (F5 and Q3 need no example; Q4 is phase 5's; Q5 is WP23's.) This package plays five small example games, diverse in world model and rules, against the specification's contracts as they stand, and records for each row where a contract proved wrong or held. It is the closing plan's WP16, recast: examples built to find where the slot and hookup contracts are wrong, before the base exists. It changes no contract and writes no base code.

Phase 2's breakdown, for the ACE: WP24 (this); then, if the ACE wants it, WP25, examples for the contracts no discovery touches, scoped after WP24's results. Only WP24 is scoped here. A rename of an identifier is not a result.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| P24 | `bad878df`, the `dev` head this scope is written against | The specification and support the examples play against. WP23 renames words across `spec/` and `tests/` meanwhile, so each unit uses identifiers as they stand at its branch point and rebases onto `dev` before it merges; a rename is not a result |

## Goals

- **G1. Each of the eleven rows pressed (D-5; the WP22 acceptance row).** An example built to expose it is played, and the row has a recorded result.
- **G2. Diverse examples (R-20, G8).** Five games that differ pairwise in world model and in rules, recorded in one table with their game profile.
- **G3. The record D-5 asks for (G6).** Each example played, and each place a contract proved wrong or held, or could not be expressed or played at all; a row an example shows is not a fault is a result, recorded as such.
- **G4. Contracts untouched, new faults recorded (R-15).** Nothing under `spec/` changes. A fault or question an example finds beyond the eleven is a discovery with a proposed home, never fixed here.
- **G5. Results that phase 3 can use and phase 5 can start from.** Each example runs as a test and pins what the contract does today, so a phase 3 correction turns the row's test red knowingly, and phase 5 starts from games that already play.

## Non-goals

- Changing a contract, the glossary or anything under `spec/` that a contract states (R-15); fixing a fault or answering a question an example raises: phase 3's.
- Base code (R-18); a new dependency; any edit to `tests/support/`, which the examples read and bind.
- F5 and Q3 (no example needed), Q4 (phase 5's template game), Q5 (WP23).
- The preconfigured games, the template game and its CI/CD and CA/CP (phase 5: R-21, D-13), and the documentation site.
- Examples for contracts no discovery touches: the phase's next package, if the ACE calls it.
- The word renames of WP23, and merges to `main`, tags, releases and settings (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The five example games**, one module each under `tests/contract_examples/` (`fishery.py`, `review_desk.py`, `dock_gate.py`, `route_choice.py`, `sealed_tender.py`): declarations and slot content, bound with the specification's own `bind` to an emulated world | G1, G2 |
| D-2 | **The plays**, `tests/contract_examples/test_contract_<game>.py` for each game: each row's play is a test named for its id | G1, G3, G5 |
| D-3 | **The record**: `notes/mission-3/examples/<game>.md`, one entry per example, and `notes/mission-3/examples/README.md`, the index with the diversity table (each world model in one sentence saying how it differs from the nearest example under `spec/logical/examples/`), the results table of the eleven rows and the discoveries table | G2 to G4 |
| D-4 | **The record's check**, `tests/scripts/test_examples_record.py`: fails on a missing or repeated row id, a result outside the four kinds, a cited path or test that does not exist, a diversity table in which two games share both world model and rules, and a discoveries table without its columns | G1 to G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The results table has the eleven ids once each; each cites the example and the test that presses it. F1 and Q8 may share one example. No row is left without a result | D-4; fresh review for the rows |
| R-2 | The five games are those of the diversity table. Each plays through the specification's executable contracts as they stand (`logical.binding.bind`, `logical.components`, `logical.oracles`, `functional.base`) over an emulated world of `tests/support/` (a fault that support lacks lives in the example's own module); no `spec/` module is patched, wrapped or copied. Where a contract could not express or play a row (Q9: `spec/` has no playbook declaration, slot or contract), the test shows the attempt, for example guidance held in the example's own module, and the entry says what was tried. F3 has two plays, one asserting that `bind` refuses two sensors on one variable and one reading the stock under two variables, and the entry says which part of F3 each shows | `uv run pytest tests/contract_examples` green; fresh review by reading each play against the contract it names |
| R-3 | Diversity (R-20): the table gives each game's world model, rules and game profile; no two games share both world model and rules; no world model repeats one already under `spec/logical/examples/`, and its sentence says how it differs from the nearest (the fishery from `tank.py` and `sensing.py`; the review desk from `letters.py`, `game.py`, `eligibility.py` and `traceability.py`). The table gives all five profile slots (roles, metrics, ledger, playbooks, couplings) as filled or empty for every game | D-4 compares the cells as written, which is a form check; the review's reading of the games is the diversity check |
| R-4 | A result is one of four kinds: **wrong** (play contradicts the glossary or mission line the row is read against, or the contract is silent on what the example forces), **held**, **not a fault** (with why), **not expressible** (the contract could not express or play it: a finding, since phase 2 exists to find where contracts are wrong; the test shows the attempt, the closest declaration and what it lacks, and the entry names the missing part for phase 3). Each result cites the test, the contract path in `spec/` and the line it is read against, and names a proposed home (phase 3, or phase 5; for a held row, "none") | D-4 for kinds, paths and test names (a test function that exists in the cited file); fresh review for the content |
| R-5 | Each test asserts what the contract does now, and passes today. For each **wrong** row, a scratch change to the cited contract line, in a reviewer's worktree and never committed, turns that row's test red. A row that is wrong because the contract is silent is checked by the entry showing the unanswered question, and a **not expressible** row by its attempt in the test | Fresh review, run for each wrong row |
| R-6 | Beyond the eleven, each fault or question an example finds is a row of the discoveries table: kind (fault or question), name, date, item, evidence, proposed home; none is fixed. If none is found, the table says "None found." | D-4 for the table's columns; fresh review |
| R-7 | Words: the glossary's, in their senses, with the 29 Dec rulings' (rig, assessment, plugin, adapter, resolution, realisation, binding); none of section 8. The new files' prose and the names they define hold no whole-word *measurement* (the game's act), *fitting* or *trajectory* (of play); *deployment* only in the ruled sense (a rig on the custodian's facilities), each use listed in the entry; a specification identifier that carries one of the four is used as it stands and listed | `git grep -ciEw 'measurements?|fittings?|trajector(y|ies)|deployments?'` over the new paths: passes when every hit is a listed use or identifier; `scripts/check.sh` (vocabulary and identifier steps); a fresh vocabulary review |
| R-8 | Boundaries: each unit's `git diff --stat dev...<unit>` touches only the blast radius, and nothing under `spec/`, `tests/support/`, `pyproject.toml`, `uv.lock`, `mkdocs.yml`, `docs/` or `.github/`; no new dependency; units of about 600 lines or fewer, test first, each reviewed fresh; no AI attribution | The units' diffs; `uv lock --check`; `git log` |
| R-9 | The games are synthetic and abstracted; no private source is read or named; each example's entry says so | Fresh review |
| R-10 | D-4 is green on the record and has a planted case, red before green, for each fault it names | D-4's own cases; the units' pasted red and green runs |

## Definition of good

- Phase 3 can open each contract change at the row's entry and its test, without replaying the game, and a reader sees in one table which contracts held.
- Each game is small enough to read in one sitting and is a world a designer might meet; the five together make the diversity table a spread, not five variations.

## Definition of good enough

- Each of the eleven ids is pressed by a named example, with a result of one of the four kinds, each in the results table (D-4 green).
- Five examples played; the diversity table has five rows and no pair shares world model and rules.
- The discoveries table exists (rows, or "None found.").
- No file under `spec/` or `tests/support/` changed; `uv.lock` unchanged.
- A fresh review of the whole package bounded to R-1 to R-10 and a fresh vocabulary review find no open defect; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. The results then go to phase 3 as its first inputs; the ACE decides whether WP25 is scoped.

## Suggested units (the PM's call after approval; not a requirement)

- **U0**: the check (D-4), test first with its planted cases, and the index skeleton with the diversity table's five rows.
- **U1** (after U0): fishery (F3, F6, Q1). **U2**: review desk (F1, Q8, F2, Q9; the largest, so the PM may split it by rows after its first test file). **U3**: dock gate (F4, Q2). **U4**: route choice (Q6). **U5**: sealed tender (Q7). U1 to U5 own disjoint files and run in parallel.
- **U6** (last): the index's results and discoveries tables from the entries, the fresh reviews of R-1 to R-10 and of the vocabulary.

## Blast radius

Writes: `tests/contract_examples/` (new: `__init__.py`, five modules, five test files), `notes/mission-3/examples/` (new: `README.md` and five entries), `tests/scripts/test_examples_record.py`, and the PM's records `work-packages/WP24-*.md`, `board.md`, `INDEX.md` and `briefs/`. Reads only: `spec/`, `tests/support/`, the glossary, `MISSION-3.md`, the research record. No change to `spec/`, `tests/support/`, `pyproject.toml`, `uv.lock`, `mkdocs.yml`, `docs/`, `.github/` or WP23's files.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Where the examples live**: `tests/contract_examples/`. Not under `spec/` (R-15), not a top-level `examples/`, which phase 5's template game may take (D-13). **The record** is `notes/mission-3/examples/`, beside the research record. *(default)*
2. **How an example runs**: a test module per game, one test per row named for its id (`test_f6_...`), asserting what the contract does now and green today; a result is what the test shows, never `xfail`. *(default)*
3. **The record's form**: an entry per game with the bold labels **Game**, **Rows**, **Played**, **Results**; a result row is id, kind, test, contract path, read against, proposed home. The index holds the three tables. D-4 binds it as WP22's check bound its record: form, paths and test names, never content. *(default)*
4. **The five games and their rows** (slots filled; all others empty; no game fills playbooks, since `spec/` holds no playbook contract): fishery (a stock that regrows by its own law, two gauges, a quota guard; metrics; F3, F6, Q1); review desk (manuscripts through staged review, a full game short of playbooks: roles, metrics, ledger; F1, F2, and Q8 as a guard `Condition` in this game, whose result says that no coupling slot exists in the specification; Q9 attempted with guidance held in the example's module, which ends **not expressible** in today's specification, naming the missing playbook declaration for phase 3); dock gate (a gate, badges, an outside system of record that confirms; mutual exclusion; no slot beyond the required two: F4, Q2); route choice (loads on shared routes; a move is admitted only if it improves the mover's own cost; metrics: Q6, with an exact and an ordinal variant); sealed tender (sealed bids and an award; one bid each, the lowest valid bid is awarded; roles and ledger: Q7, played on `functional.base.entry` and its predecessor link, and on `LogRule` if it applies). Couplings: none in `spec/logical` is game-declared (they are wiring in `functional/byoo.py`), so no game fills the slot. The ACE may swap a game if the eleven rows and R-3 still hold. *(default)*
5. **F3 and the binding**: `logical/binding.py` refuses two sensors that claim one variable, so one play asserts the refusal and the other reads the stock under two variables from two gauges, as support's `Sensor` allows; the entry says which part of F3 (the how, the when) each shows. *(default)*
6. **Support is read, not edited**: `tests/support/` is bound as it is. Support's `Sensor(name=...)` already sets a reading's source, so F4 (a sensor naming another's source) uses it unchanged; only Q2's late or lost receipt needs an actuator in the example's own module. *(default)*
7. **A silent contract counts as wrong** when the example forces the question the contract does not answer (R-4); the entry names the question. *(default)*

## Open decisions (for the supervisor)

None. Every item is an *(default)* above or resolved through the decision loop.
