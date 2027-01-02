# WP36 — Scope of work: the closure of the design's choices, shown working on an extended fishery

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 02:27, by PM15). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP36-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP36-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3, R-15, R-18; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 02:21 (phase 3 extended: the closure on an extended fishery; the design acceptance waits on it; R-18 read with the extension; MISSION-3 amended as text for him) and 02:22 (new gaps researched and traded; past trades reopened on evidence until the design lock); 31 Dec 2026, 19:33 (adopt over invent). Inputs: the design record's thirteen studies (`notes/mission-3/design/README.md`, S1 to S13) and the contracts (`notes/mission-2/architecture/contracts/`, C-P1 to C-P6, C-K1 to C-K7, C-B1 to C-B5); WP32's engine call and WP33's round trip (`notes/mission-3/research/reuse/`); WP35's coverage and mitigations; WP34's hookup recommendation |

## Purpose

Phase 3 now ends with a closure: for every part the design record names, one working component, provisional and replaceable behind its contract, and all of them running together. This package makes the table of those parts and their components, fills every gap in it, and runs an extended fishery that exercises every part end to end through the CometBFT engine, with tests, compared with the base where `spec/` covers it. It shows the architecture works. It locks no component in, and its code is proof at phase 3, not the base.

## Goals and non-goals

- **G1. The closure table.** One row per part: the part, its contract, its provisional component, the trade or reason behind it, and its status (working, stand-in, or missing). The table closes when no row reads missing.
- **G2. The extended fishery.** The fishery extended so that every part in the table, except the image and PC3's named parts (defaults 4 and 5), is exercised, through the node, by tests.
- **G3. End to end, compared.** Each run compared line by line with the base where `spec/` covers the part, in WP33's form; where it does not, the expected outcome is stated from the contract and tested.
- **G4. Gaps traded, not deferred.** A gap the closure finds is researched, its alternatives identified and traded in the design record's form; a past trade is reopened where the closure's evidence bears on it (02:22).
- **G5. The mission's amendment, as text.** A short amendment to `MISSION-3.md`'s phase 3 row and output, synthesizing his words and citing 02:21, for the ACE to put to him.
- **Not:**
  - a change to a contract's meaning (R-15), to `spec/`, `tests/`, the glossary, `pyproject.toml` or `uv.lock`; a needed change is proposed text for his review;
  - editing `MISSION-3.md`: the amendment is text for him;
  - the base or the examples of phases 4 and 5 (R-18, as 02:21 reads it): the closure's code lives outside `spec/` and any `src/`, marked as phase 3 proof;
  - any binary beyond CometBFT v0.38.17; any address beyond 127.0.0.1; a live platform workspace or credential (the hookups run against emulated platforms); building or pushing a container image;
  - an outward act.

## Deliverables

All paths are under `notes/mission-3/closure/` unless named otherwise.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The closure table**, `README.md`: one row per part (each of S1 to S13; the engine; the ledger's evidence-grade profile (PC3); each contract's slot or hookup, C-P1 to C-P6, C-K1 to C-K7, C-B1 to C-B5; the hookups for Slack, GitHub and Google Drive), with its contract, provisional component, trade or reason, status, and the test that shows it | G1 |
| D-2 | **The extended fishery**, `fishery/`: the game's declaration extended (more actors and cases, couplings, an estimate through the oracle, potentials and their rules, an execute job with its bound, sensors and an actuator through hookups, playbooks, roles and authority), its application over WP33's bindings, and its sequences | G2 |
| D-3 | **The tests and the comparison**, `fishery/tests/` and `fishery/compare.py`: every part exercised through the node; each line compared with the base where `spec/` covers it; one command that runs them, and the output pasted whole in `fishery/README.md` | G2, G3 |
| D-4 | **The trades**, `trades/`: one page per gap the closure finds or past trade it reopens, in the design record's form (options, criteria traced, scores, sweeps); each flipped recommendation marked for the packet | G4 |
| D-5 | **The amendment**, `mission-amendment.md`: the proposed text for `MISSION-3.md`'s phase 3 row and output, with the row it cites | G5 |
| D-6 | **The records**: `work-packages/WP36-decisions.md`, `work-packages/WP36-progress.md`, one trace per unit, `work-packages/board.md`, and WP36's row in `work-packages/INDEX.md` | G1–G5 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Every part has a row.** D-1 lists every part the design record and the contracts name | A reviewer's cross-check of D-1 against the design README's S1 to S13 rows, the contracts README's id table, and WP32's and WP34's calls |
| R-2 | **Statuses are honest.** *Working*: exercised by a named test of the extended fishery through the node, its output pasted. *Stand-in*: a substitute behind the same contract, named as one, with what the real component needs and the test it passes. *Missing*: no component. At close no row reads missing | D-1 against D-3's pasted output; a fresh review |
| R-3 | **End to end through the engine.** Every part except the image and PC3's named parts is exercised in at least one test whose requests pass through the CometBFT node. The image has a static test (the Containerfile parses and names the pinned engine release; nothing is built), and each of PC3's named parts reads stand-in with its reason | D-3's tests; the one command's output |
| R-4 | **Compared with the base.** Where `spec/` covers a part, its lines are compared with the base in WP33's form (read from the node's committed results, one altered outcome making only its line differ); elsewhere the expected outcome is stated from the contract's clause | D-3; a fresh review |
| R-5 | **Components from the trades.** Each component cites its trade study or the reason it has none; a new runtime library enters only from a recorded trade (R-18), pinned through `uv run --with`, with `uv.lock` and `pyproject.toml` unchanged | D-1's citations; `git diff --exit-code <merge base> -- uv.lock pyproject.toml`, where `<merge base>` is `git merge-base origin/dev HEAD` |
| R-6 | **Gaps traded, not deferred (02:22).** Each gap found, here or handed over by WP35, is a D-4 page before the package closes; a past trade on which the closure's evidence bears is reopened, naming the evidence, rescored, with its old table kept as the record; a flip is marked for the packet; a re-trade that changes a contract's meaning, and any new binary, are his (R-15) | D-4 against the findings in D-1 and the traces |
| R-7 | **Contracts untouched.** A needed change of meaning is proposed text, marked for his review (R-15) | `git diff --exit-code <merge base> -- notes/mission-2 notes/mission-3/design spec tests scripts docs/vocabulary MISSION-3.md` passes |
| R-8 | **The allowed machinery only.** CometBFT v0.38.17 from WP33's cache; 127.0.0.1; emulated platforms; no credential; no image built | The traces; `grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}' notes/mission-3/closure \| grep -v '127\.0\.0\.1'` is empty, and `grep -rnoE 'v0\.[0-9]+\.[0-9]+' notes/mission-3/closure \| grep -v 'v0\.38\.17'` is empty; a fresh review |
| R-9 | **Proof, not base.** The code lives under `notes/mission-3/closure/`, says in its README that it is phase 3 proof (02:21), and imports WP33's harness rather than copying it | The README; a fresh review |
| R-10 | **Method.** Test first; units of about 600 lines or fewer, reviewed fresh; glossary words; no AI attribution; record times from `date`; writers run targeted tests and the full suite runs at each gate | The units' reviews; `ruff format --check` and `ruff check --no-force-exclude` on the package's folder; `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt` on it; `tests/scripts/test_no_local_paths.py` |

## Definitions

- **Good:** he reads one table and one pasted run, and sees every part of byoo working together on the engine, which components are stand-ins and what would replace them, and what the closure changed in the trades.
- **Good enough:**
  - D-1 to D-6 are written;
  - R-1 to R-10 hold;
  - no row of D-1 reads missing;
  - a fresh review bounded to R-1 to R-10 finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| K1 | the closure table (D-1) as it stands, with each row's status and the gaps it shows; the amendment (D-5) | about 250 lines |
| E1 | the extended declaration and its application over WP33's bindings: world model, rules, metrics, roles and authority, several actors and cases | about 450 |
| E2 | couplings, the estimate through the oracle, potentials and their rules, playbooks | about 450 |
| E3 | the execute job with its bound; the hookups, sensors and an actuator, through the worker on emulated platforms, as WP34 recommends | about 450 |
| E4 | the ledger (the chain over the committed blocks, its check, export) and the logs; WP35's mitigations the closure needs, taken in | about 400 |
| E5 | the operations interface: the MCP and command-line adapter over the node (S12); the image's Containerfile written and checked, not built (S13) | about 400 |
| T | trades for the gaps found (D-4), as many units of about 300 lines as they need | about 300 each |
| K2 | the table closed, the one command and its pasted run, the records (D-6) and the closing review | about 200 |

K1 may start on approval: it is documents only and touches no node. E1 to E5 start after WP35's coverage gate, so the two never run nodes on the same harness at once; E1 first, then E2 to E5 as the load allows, each gated. E4 takes in a mitigation only once its WP35 unit is merged; a mitigation not yet designed is a T page here (02:22) or a row that reads stand-in, citing its WP35 page. A T unit starts when a gap is found. K2 follows all. WP34's recommendation feeds E3; if it is not yet accepted when E3 starts, E3 uses its leading call and the row reads stand-in until it is. If WP34's accepted recommendation differs from the leading call, the hookup rows are run again on it, and the change is a D-4 page (a reopened trade, 02:22).

**Blast radius.** Writes: `notes/mission-3/closure/`; `work-packages/WP36-*.md`, `work-packages/board.md`, `work-packages/briefs/`, `work-packages/INDEX.md` (WP36's row only). Outside the repository: WP33's cache and per-run temporary folders. Not: `MISSION-3.md`, WP33's harness files (imported, not edited), `spec/`, `tests/`, `scripts/`, `docs/vocabulary/`, the contracts, the design record (`notes/mission-3/design/`; a flipped trade goes to the packet through the ACE), `.github/`, `pyproject.toml`, `uv.lock`.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The closure lives in its own folder, `notes/mission-3/closure/`, beside `design/` and `research/`, since it is neither a study nor research.
2. A part's component is the design record's recommendation where one exists; WP32's engine; WP34's leading call for the hookups; and for a part with no trade, own code as the smallest thing that meets the contract, with a T page if that choice is contested.
3. The hookups run against emulated platforms in the closure's folder, shaped by the platforms' documented calls; their rows read stand-in for the platform and working for byoo's side.
4. The ledger's evidence-grade profile (PC3, `notes/mission-3/design/whole-design-review.md`, section 2) is a stand-in at phase 3: the chain and its check run; the Merkle tree, signed head and trusted time are named, not built, unless a T page shows they need no new dependency or binary.
5. The image (S13) is written and checked, not built, since building needs a builder binary; its row reads stand-in, and its test is R-3's static check.
6. The MCP and command-line adapter uses the `mcp` SDK and Click, as S12 chose, pinned through `uv run --with`.
7. The extended fishery keeps the fishery's fixed sequence as its first ten calls, so WP33's comparison still holds inside it.
8. A gap found in WP35 after its S begins comes here (02:22) and is traded in a T unit.

## The amendment, first draft (D-5; K1 carries it into `mission-amendment.md`)

Phase 3's row, the Work cell, gains at its end: "; then the closure: for every part, one working component, provisional and replaceable behind its contract and taken from the trades, all run together on an extended fishery through the engine, with tests, to show the architecture works without locking its components in (`MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21)". Its Gate cell reads: "**His review** of each contract change; the ACE accepts the design once the closure holds". In `MISSION-3.md`'s deliverables table, the row D-6 (design record) gains: "; the closure table and the extended fishery's run, proof of the architecture at phase 3 and not the base (R-18)".

## Open decisions

None. Every item was resolved through the decision loop.
