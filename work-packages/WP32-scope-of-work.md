# WP32 — Scope of work: a reuse spike for the engine, and the ledger's evidentiary burden

| | |
|---|---|
| **Status** | DRAFT for the ACE (Thu 31 Dec 2026, 17:21, by PM14; revised after fresh drift and delta reviews). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP32-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP32-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3; `MISSION-3-decisions.md`, Thu 31 Dec 2026, 17:17 (low-level calls are preferred defaults) and 17:21 (a reuse spike for the engine; the ACE's placement); `notes/inputs/sequencing-engine.md`; `notes/architecture-practice.md` (reuse of stable tools). It starts from WP30's `notes/mission-3/research/sequencing/sources-ledgers.md` and `sources-blockscience.md`, cited by source id rather than repeated |

## Purpose

byoo's engine (admission, the sequencing engine, its state machine and the ledger) is load-bearing. Battle-tested tools may carry it better than code of our own, even if that revises low-level calls. This spike surveys them against byoo's contracts and ends with one recommendation. It also states, in requirements terms, what a ledger must hold to serve as evidence for highly autonomous corporate forms. His whole-design review waits for its findings. WP30-U13 and WP31 go on beside it.

## Goals and non-goals

- **G1. The survey.** Candidates in four families, each judged against byoo's slots and contracts.
- **G2. The recommendation.** A short ranked shortlist, and one call: adopt, wrap behind a slot, or build.
- **G3. The evidentiary burden.** What a ledger must hold to serve as evidence for highly autonomous corporate forms, as requirements, from public sources.
- **Not:**
  - changing a contract, `spec/` or `uv.lock`;
  - adopting a tool (D-2 recommends; any adoption is a later package);
  - a proof beyond the top one or two candidates;
  - legal advice for any jurisdiction;
  - naming or using any private source;
  - his design review (the ACE's to send);
  - merges to `main` (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The survey record**, `notes/mission-3/research/reuse/`. It holds one file per family, plus a README with the method, the criteria and an index:<br>(1) blockchain and replicated state machines: CometBFT/ABCI, Cosmos SDK, Hyperledger Fabric, Canton/Daml and similar;<br>(2) discrete-event simulation: DEVS frameworks, SimPy, salabim, cadCAD;<br>(3) production and safety-critical state machines: statecharts and SCXML (Sismic, python-statemachine, XState), synchronous languages (Lustre, SCADE, Esterel), IEC 61499, Ptolemy II, and verification tools (TLA+, P);<br>(4) where they fit, event sourcing (KurrentDB, Axon) and durable workflow (Temporal, Zeebe).<br>Each candidate gets one entry in a fixed form: what it is; its fit to byoo's engine; the contracts it meets as they stand (C-B1 to C-B5, C-P, C-K, the drop-in slots); the contracts it would change, naming each low-level call it revises; licence; maturity and liveness (last release, activity, users); Python reach; sources and the date read | G1 |
| D-2 | **The shortlist and recommendation**, `reuse/recommendation.md`: the shortlist ranked by fit and by the cost of the calls it revises, and one recommendation with its reason and the contracts it would revise. For the top one or two only, a small proof that drives one of the examples named in default 3 through the candidate, with its result | G2 |
| D-3 | **The evidentiary burden**, `reuse/evidence.md`. It covers integrity and timestamping (hash chains, RFC 3161, transparency logs), the authentication of electronic records, and retention. Each is stated as a requirement with its public source, and compared with C-B3 and C-P4 as they stand: met, not met, or not addressed | G3 |
| D-4 | **The records**: `WP32-decisions.md`, `WP32-progress.md`, the board, and a pointer to `reuse/README.md` from WP32's row in `work-packages/INDEX.md`. The research index, `notes/mission-3/research/README.md`, is not edited: its sections and its Items table (exactly the fourteen slot, hookup and gap items) are checked by `tests/scripts/test_research_record.py`, which this package does not change, and WP30's `sequencing/` is unindexed there for the same reason | G1–G3 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Coverage.** Every candidate named in D-1 has an entry, or a line saying why it was set aside. Each family names at least one candidate beyond the list, or says it found none and where it searched | A fresh review of D-1 against this list |
| R-2 | **Judged against the contracts.** Each entry names the contracts it meets and the ones it would change, by clause id, and the low-level calls it revises, by decisions row. Nothing is judged against a contract that does not exist | A fresh review, sampling clause ids against `notes/mission-2/architecture/contracts/` |
| R-3 | **Sources.** Public sources only, each linked with the date read. Read-only clones are read by file reads or with `git --git-dir=<repo>/.git show`, never with commands run inside them. No private source is named or quoted | A fresh review; `grep` for local paths outside the repo |
| R-4 | **The proof.** It is bounded to D-2's top one or two candidates. It lives under `reuse/proofs/` and is run with `uv run --with <package>`, or, for a tool that is not a Python package, from a pinned public release driven by a script there. Either way, `uv.lock` and `pyproject.toml` stay unchanged. It is not part of `scripts/check.sh`, and it does not touch `spec/` or `tests/` | `uv lock --check`; `git diff --stat` of the package |
| R-5 | **The recommendation.** It is exactly one of adopt, wrap behind a slot, or build. It gives its reason, the contracts it would revise, and what would change it. Each revision it names is marked either as a low-level call (a preferred default under 17:17) or as a change to a contract's meaning. Changes to a contract's meaning are marked for him | The ACE's reading of D-2 |
| R-6 | **The evidence.** Each requirement in D-3 cites a public standard, statute or guidance by name and section, and is compared with C-B3 and C-P4. It gives no legal advice | A fresh review of D-3 |
| R-7 | **Method.** Research units run in parallel. Each record has a fixed entry form, is reviewed fresh and is about 300 lines or fewer. Glossary words, with outside words glossed once in the README, as `research/sequencing/README.md` does; no AI attribution; record times from `date` | The units' reviews; `scripts/check.sh` (ruff on Markdown, the prose vocabulary check) |

## Definitions

- **Good:** he reads one page that says which tool, if any, should carry the engine, and why. Behind it, a survey shows the alternatives were weighed against byoo's own contracts, and a requirements list shows what the ledger must hold to stand as evidence.
- **Good enough:**
  - D-1 to D-4 are written;
  - R-1 to R-7 hold;
  - a fresh review bounded to them finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| U1 | blockchain and replicated state machines | about 250 lines |
| U2 | discrete-event simulation | about 200 |
| U3 | production and safety-critical state machines, and verification | about 300 |
| U4 | event sourcing and durable workflow | about 200 |
| U5 | the evidentiary burden | about 200 |
| U6 | the shortlist and recommendation, and `reuse/README.md` (method, criteria, index, glossed words), written after U1 to U4 | about 200 |
| U7 | the proof for the top one or two, after U6 | about 300 hand lines, under `reuse/proofs/` |
| U8 | the records and the closing review | — |

U1 to U5 run in parallel, with one research agent each. Each is reviewed fresh before it merges. Writes: `notes/mission-3/research/reuse/`, and the PM's records (D-4). Not: the contracts, `spec/`, `tests/`, `pyproject.toml`, `uv.lock`, `.github/`.

## Agent's defaults (approved or changed as one decision; each remains a preferred default under 17:17)

1. The four families are the ones the ACE named, plus anything a unit finds in the same niche.
2. A candidate's fit is read against the engine's functions as the contracts state them: admission (C-B5.6 to C-B5.14); the decision and move state machines (C-B5.25, C-B5.26); sequencing (C-B5.28 to C-B5.37, E-1 to E-12, and the ledger slot's rules C-P4.7 to C-P4.13); the ledger (C-B3, C-P4), the slots (C-P, C-K) and the bindings (C-B1, C-B2, C-B4).
3. The proof is a script that drives the fishery (`tests/contract_examples/fishery.py`) or the ticket desk (`tests/logical/test_logical_roles_metric_ledger.py`) through the candidate, and compares its outcomes with the base's, as `spec/` states them, on one fixed sequence of calls.
4. The evidentiary burden is stated without choosing a jurisdiction. Where sources differ, it gives the common core and names where they part.
5. The shortlist is ranked by fit, and then by the cost of the calls each candidate revises.
6. Where C-B3 and C-P4 partly meet a requirement in D-3, it is marked not met, with what is missing.

## Open decisions

None.
