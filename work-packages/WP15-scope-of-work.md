# WP15: Scope of work: the physical architecture

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below; nothing is executed before then. |
| **Supervisor (accountable)** | mzargham (the chief engineer) |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev` |
| **Approval record** | The ACE's verbal approval under the chief engineer's mandate (`AGENTS.md`), quoted with its time in `work-packages/WP15-decisions.md` |
| **Acceptance record** | The ACE's verbal acceptance, quoted with its time in the same file. The chief engineer reviews the package in a milestone PR and may revert it (23:27) |
| **Inputs** | `MISSION-2.md`; `notes/architecture-practice.md`; the WP14d candidate (`notes/mission-2/logical/`, `spec/logical/`); spec 7.3 (`notes/mission-2/functional/spec.md`); the research record (`notes/mission-2/research/`); WP13's trade studies; `MISSION-2-decisions.md`, 23:03, 23:27 and 23:28 |
| **Precondition** | WP14d at good enough, with its extra round of fresh reviews closed (`MISSION-2-decisions.md`, 23:27). WP15 then builds on the WP14d candidate at risk until he accepts WP14d |

G, D and R ids are local; "mission R-n" is `MISSION-2.md`'s.

## Purpose

The physical architecture is the fourth level, after the conceptual, functional and logical ones. For each logical component it says what byoo imports and what byoo writes, and how a running instance is deployed. The critical path to a release runs logical, then physical, then testing, example cases and documentation (23:03). The code stays thin and the dependencies few, and byoo imports what it would otherwise reinvent. So the package runs research sprints, records each choice that is hard to undo as a decision (`architecture-practice.md`, "How a physical choice is made"), and designs and starts the test cases. Every piece of it can be reverted on its own (23:27).

**Relation to the breakdown's phase 3.** This package takes over the old WP15's component trade studies: SysML v2 tools, SQLite and MongoDB, log formats and stores, and the rest the contracts leave open. Its records are part of mission D-4. WP16 (prototypes) stays in place. WP17 stays too: WP15 decides how each component is realised, and WP17 designs the internals (a default; D-8 proposes the fold).

## Goals

- **G1. Every logical component realised.** Each block, slot, fitting and FA-1 addition is either imported (which library, at what version range, and why) or written as thin code, with a size estimate.
- **G2. Import before write, and add few dependencies.** Each choice that is hard to undo gets a research sprint and a decision record. Small or easily reversed choices are defaults, noted in the map.
- **G3. A deployment shape.** It covers the MCP server process, the stores, the adapters, and where each of the four boundaries is hosted.
- **G4. Test cases.** The cases are designed by level, and a first set is executable. The example cases show byoo's expressivity as a set: small cases that together cover the parts, the couplings and FA-1's kinds, none of them elaborate. byoo is the structure of a pattern; one class built on it may be complex, but no example need be (23:28).
- **G5. Handed-on items closed.** Every item that the logical level or WP13 left to the physical level is settled, or carried forward with a reason.
- **G6. Good records and revertible work** (23:27). D-8 ends with a morning brief of a page or less.

## Non-goals

- Edits under `src/`, which are phase 4's core work.
- A new runtime dependency in `pyproject.toml`. The one exception is a recorded, test-only spike, where a trade study needs evidence.
- A release, a tag, a published image, or the documentation site (phase 4).
- Governance features, and the internals of command and the custodian (WP14d's non-goals).
- Edits to the functional or logical records, the contracts or `MISSION-2.md`. A finding that needs one goes to D-8 as a proposed revision.
- Redoing recorded research. A sprint cites the RS records, the catalogue and WP13's studies, and adds only what is missing or stale.
- WP16's throwaway prototypes: the operator's view, the rendered procedure, and two instances side by side.

## Deliverables

Records go in `notes/mission-2/physical/` *(default)*. Code comes in units of about 600 lines or fewer, each reviewed fresh before it is merged.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `component-map.md`: one row for each logical component or slot. Each row gives the realisation (an import with library, version range, licence and reason, or thin code with its line estimate), where it lives (core, surface, representation package, test group), and its decision record or default. It ends in a machine-readable table | G1, G2 |
| D-2 | `sprints/`: one research sprint for each open choice. Each compares at most three candidates, including reuse as is and, where honest, build. The criteria come from the contracts, the logical requirements and the minimal-dependency rule, with weights and a robustness check | G2 |
| D-3 | `decisions/`: a decision record for each choice, in the note's format: the call, the losing options, and what would reopen them. Each call is also logged in `WP15-decisions.md` | G2 |
| D-4 | `deployment.md`: the MCP server process and its transports; the command line; the stores (held state, the verbose and logging stores, processor jobs); the adapters; and how each boundary is hosted physically. **Operators**: the MCP surface. **World**: the sensor and actuator adapters. **Command**: the medium for declarations, and the read-only views, served only as read actions over MCP and the command line (the mission's non-goal: no other surfaces). **Custodian**: authority, storage, processor host, clock sensor and image | G3 |
| D-5 | `test-design.md`. It sets out the cases by level: unit, contract (one suite per boundary and adapter), and scenario (simulator-bound runs). It also sets out the example cases, as a coverage matrix of small cases against the five parts, couplings C-K1 to C-K6, the write, read and execute kinds (considering and a long-running job among them), simulator binding and a rebinding, and time salience. It reuses `spec/logical/examples/` where they fit. Example cases are designed here as test scenarios and built out in phase 5 | G4 |
| D-6 | `tests/physical/`: the first set of D-5's cases as executable tests, run against `spec/logical/` where possible | G4 |
| D-7 | `trace.md`: each physical item traced to a logical item or a handed-on item, with each handed-on item's disposition | G1, G5 |
| D-8 | `work-packages/WP15-review.md`: a fresh review, the ACE's recommendation, and proposed revisions to other records, among them folding WP17 into WP15 (for the chief engineer). It ends with a morning brief of a page or less | all |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Every logical component is realised. Each of the twenty blocks in `notes/mission-2/logical/board.md` and its section 6 yaml, listing evaluation, every bound fitting and store in `boundaries.md` section 6, and every item on FA-1's additions list has one row in D-1 | Test comparing D-1's table with `spec/logical/` and the boundaries yaml |
| R-2 | Every dependency, whether kept, added, moved or used only in tests, is justified by a D-3 record. The core runtime dependencies D-1 plans number no more than mission R-12's limit, two as at M3, with no new one except the MCP SDK where the core needs it | Test reading `pyproject.toml` against D-1; reviewer |
| R-3 | The code is thin. Each thin-code row says why no import does the job. The core rows' estimates sum to fewer than mission R-12's 14,998 lines | Test summing D-1; reviewer |
| R-4 | Each sprint keeps to its D-2 form, cites the research it reuses, and repeats none | Fresh reviewer |
| R-5 | Every handed-on item is settled, or carried forward with its reason and a named later package. That covers mission D-2's open items (`notes/mission-2/logical/boundaries.md` section 7: the predecessor link, the wire format and encoding, the hash's byte form, the storage keys, indexes and retention, the transport of declarations, batching, job tickets, command's views), WP14d's R-6 list, spec 7.3 rows 4 and 9, and WP13's items left to D-4 (the MCP SDK line, the envelope) | Test over D-7's dispositions; fresh reviewer |
| R-6 | Every physical item in D-1, D-3 and D-4 traces to a logical item or a handed-on item, and none is orphaned | Test |
| R-7 | D-5's example cases cover every column of its matrix, and each case stays within the size bound *(default)* | Test over the matrix; reviewer |
| R-8 | D-6's tests pass | `uv run pytest tests/physical`; a spike's tests with `uv run --group <spike> pytest tests/physical/spikes` |
| R-9 | `scripts/check.sh --full` passes, and Linux CI is green on `dev` | Both outputs, cited in D-8 |
| R-10 | Nothing under `src/` is touched | `git diff --name-only <base>..HEAD -- src/` is empty |
| R-11 | The package can be reverted alone. Every WP15 commit's subject starts `WP15` and touches only WP15's paths: the physical folder, `tests/physical/`, `work-packages/WP15-*`, and `pyproject.toml` and `uv.lock` only for a recorded spike group. Updates to `INDEX.md`, `board.md` and `driver-log.md` are excluded and go in unprefixed commits. Reverting the set from the base leaves the check green | `git log` from the base; a trial revert in a scratch worktree |
| R-12 | D-8 ends with a morning brief of a page or less: what was decided, imported, written and tested, and what is carried | Reviewer |

## Definition of good

A reader sees, socket by socket, what byoo imports and what it writes, and why. The core is visibly small. Phase 4 can build against D-1, D-4 and D-6 without inventing anything.

## Definition of good enough

- D-1 to D-8 exist.
- R-1 to R-12 hold on a fresh review and the tests.
- Every finding is fixed, or ruled out of scope with a reason, and the ACE recommends acceptance in D-8.

## Definition of done

Good enough is met, no open item remains unresolved, and the ACE has accepted the package by the record above.

## Agent's defaults

- *(default)* The paths above. The breakdown named `notes/mission-2/design/`; `physical/` follows the level's name.
- *(default)* The base commit is the head of `dev` at approval, recorded in `WP15-decisions.md`.
- *(default)* The first sprints. Each may close as a default if it turns out easy to reverse.
  - The MCP SDK and its line.
  - The data standard and wire format: stdlib dataclasses, pydantic or another. pydantic comes with the SDK in the surface, but in the core it would be a new runtime dependency, which mission R-12 forbids unless the MCP SDK itself enters the core.
  - The canonical encoding for the content hash.
  - The log store and envelope, bounded by the mission's non-goal of no data platform for the logs.
  - The held-state and job stores.
  - The adapters for RDF, SysML v2, SQLite and MongoDB.
  - The role policy: direct or a library.
  - Credential verification behind the authority interface.
  - Whether rdflib and pySHACL stay in the core.
  - The image's base.
- *(default)* WP13's trade studies are inherited. A sprint re-scores one only where the logical level changed a criterion.
- *(default)* A spike's dependency goes in a separate dependency group, and its code under `tests/physical/spikes/`. Its decision removes it or keeps it.
- *(default)* The size bound for an example case: at most four stages, six actions and three roles, and about 100 lines of declarations.
- *(default)* The chief engineer's review comes in the next milestone PR open when the package is accepted (M5 if still open, else M6). The ACE accepts the detailed design, as the mission's defaults say.
- *(default)* WP17 stays in place: WP15 decides how each component is realised, and WP17 designs the internals. Folding WP17 into WP15 is carried as a proposed revision in D-8, for the chief engineer.
- *(default)* Reference repositories are read only by file reads. Public package metadata (releases, licences) may be consulted online.

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop.
