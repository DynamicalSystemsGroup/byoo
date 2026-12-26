# WP13: Scope of work: the architecture (phase 2, D-2)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below; nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP13-scope-of-work.md`, on `dev` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP13-decisions.md`: to be recorded by the ACE |
| **Acceptance record** | The ACE's acceptance, quoted with its time in the same file, on a fresh reviewer's report. D-2 then goes, with D-3, to the chief engineer's architecture review at M5 (WP14) |
| **Governing documents** | `MISSION-2.md` governs (D-2 and the requirements it serves); `work-packages/MISSION-2-breakdown.md` (phase 2, WP13) plans; directions 55 to 57 (`work-packages/MISSION-2-decisions.md`, 16:59 to 17:04) frame |
| **Precondition** | D-1 complete: WP10, WP11 and WP12 accepted (`MISSION-2-decisions.md`, 18:18) |

**Numbering.** G, D, R and OD ids below are local to this document; "mission R-n", "mission D-2" and so on are `MISSION-2.md`'s. Terms are used in `MISSION-2.md`'s sense.

## Purpose

Mission 2 refactors byoo into a minimum viable product that the chief engineer can use to instantiate MCP servers as executable SOPs. The refactor waits on an architecture: what the base, a class and an instance must do and refuse, the structure that serves that across the three levels, the trade studies behind the hard-to-undo choices, and how the five parts meet. WP13 writes that record (mission D-2). It is sized to the product: the core package as small and simple as it can be made, everything else in the parts' adapters, representation packages, examples or the surface, and the first mission's code, behaviours and names binding nothing (directions 55 to 57). WP13 trims nothing mission D-2 names; what the product might do without is proposed in the cut (OD1).

## Goals

- **G1. Functional architecture.** What the base, a concrete class and a deployed instance must do and must refuse, firm enough that WP14's contracts and the later tests are written against it.
- **G2. Logical architecture, with a small core.** The parts, blocks and their relations across the three levels, and a stated boundary of the core package: each block outside it unless it is needed there.
- **G3. Choices from evidence.** Mission D-2's architecture trade studies and its role-policy and authority-interface study, each starting from the research record (D-1) and deciding at the logical level only.
- **G4. The coupling analysis.** At class level, which parts must meet and the coupling policy that joins each pair; at instance level, what each part binds to outside and the order of the checks at action time. It tests and replaces `notes/mission-2/architecture/coupling-hypothesis.md`.
- **G5. Sized to the product.** The research and audit verdicts that directions 55 to 57 put in question re-decided, and the minimum-viable-product cut proposed for the chief engineer's decision (OD1).

## Non-goals

- **WP14's work:** the interface contracts (mission D-3) with their invariants and versions; the fit check of the catalogue outlines against the contracts (mission R-13), including the misfits the catalogue summary assigns to WP14 (the name map, strictness by process state, the level-dependent loss (domain–metric)); the review package and M5.
- **Physical design** (phase 3): tools for SysML v2, SQLite and MongoDB, log formats and stores, base images, libraries; prototypes. WP13 names a physical choice only where a logical interface needs it.
- **Any code or dependency** (mission R-13): no change under `src/`, `packages/`, `tests/`, `docs/` or `scripts/`, nor to `pyproject.toml`, `uv.lock` or `glossary.yaml`.
- **Changing `MISSION-2.md` or the D-1 records.** A finding that the mission should change goes to the ACE, and from there to the chief engineer if it changes the problem; the research records stay as dated records.
- **New research.** Where evidence is missing, the gap is reported; a spike runs only on the ACE's call.
- **Deciding the cut.** WP13 proposes it; the decision is the chief engineer's (OD1). Future scope stays future: a richer role policy, glossary views, reporting, the mission twin.
- **Opening `dsg-ant-private`.**

## Inputs: what each feeds

| Input (`notes/mission-2/research/` unless a path is given) | Feeds |
|---|---|
| RS1 (Flexo MMS, SysML v2), RS2 (SQLite, MongoDB) | The domain-interface study across the four representations; RS2 also the core's dependency count (mission R-12) |
| RS3 (oracle interfaces) | The oracle study and the declaration of the metric vector |
| RS4 (large event logs) | The logging-form study (envelope, hashing, what the store interface covers); the default log store's place |
| RS5 (MCP servers, images) | The MCP and image packaging study, including whether the core needs the MCP SDK (mission R-12) |
| RS6 (mission-twin fit) | The coupling analysis (no new coupling); the role study's granularity question |
| RS7 (RBAC and the authority) | The role-policy and authority-interface study |
| `concept-audit.md` and `work-packages/WP11-review.md` | The logical architecture: blocks, the core boundary, the re-decisions below |
| `spdg-check.md` | The core package's boundary and layout, as far as the logical architecture fixes them; its fixes stay phase 4's |
| `catalogue/` and `catalogue/summary.md` | The functional architecture and the coupling analysis: the Lessons below, and the grouped misfits as evidence |
| `notes/mission-2/architecture/coupling-hypothesis.md`; `packages/scat-tools/src/scat_tools/coupling.ini`, `docs/coupling-build.md` | The coupling analysis: the hypothesis tested, the first mission's process–domain declarations as its one built precedent |
| `gds-core` (reference clone, by file reads) | The `gds-core` study: surveyed, never a dependency |

The records predate directions 55 to 57; where a record's "takes" assumes the first mission's behaviour preserved or every example rebuilt, WP13 weighs it against them and says so.

## Carried into WP13

**WP11's G-4 to G-7** (accepted as WP13's to carry: `WP11-decisions.md`, 18:16, on `WP11-review.md`'s disposition). WP13 re-decides each under directions 55 to 57, with "outside the core package unless needed there" as the test for every block:

| Item | Concept-audit rows | Question WP13 answers |
|---|---|---|
| G-4: SCAT preservation dropped | CN-21, CN-28, CN-41, CN-51, CN-60 | Does each verdict stand on its other grounds, and is the planned restatement for SCAT still needed? |
| G-5: D-9 dropped; examples only where the product needs them | CN-75; CN-40, CN-41, CN-60, CN-74 | Where does content go if no SCAT or vault example class is built? |
| G-6: the place of blocks | CN-65, CN-67, CN-68 (with CN-66, removed), CN-34, CN-58 first; every block row (20) | Core or outside, the need stated where a block stays; with CN-58, whether the default log store sits in the core (17:04 row), decided in U2 *(default)* |
| G-7: mission R-12's process-entry table | the table (heavy, agentic, light) | Which entries get a counterpart; a recommendation only, for phase 7's one change to `scripts/count_core.py` *(default)* |

**The catalogue's Lessons for WP13** (`catalogue/summary.md`), each held as a requirement or a check:

| Lesson | WP13 holds it as |
|---|---|
| L1. A gate on observed state (zero, coverage, closure) is a MUST guard joined by process–domain; a gate on an estimated loss within tolerance is the process–metric misfit | A requirement in the functional architecture; the coupling analysis places each gate kind and says whether the tolerance gate becomes an improvement setting or stays a misfit for WP14's fit check |
| L2. Several systems are not several domain ontologies: one ontology spans systems, one authority per kind of fact | A logical-architecture requirement (one domain ontology, many adapters); a check that assembly refuses none or two authorities (mission R-6) |
| L3. Outside change is expected, noticed and never overwritten | A functional requirement on normal operation, not an error path; the grain of notice goes to the domain-interface study |
| L4. "Staged" and a trial are not missing concepts | A check that no concept is added for them: a refused confirm leaves deferred, staged or compensated (mission R-6); V is estimated per trial (mission R-7) |
| L5. AICC loops sit inside lifecycle stages | A logical-architecture requirement on the two blocks; nesting (a lifecycle inside a step) goes to the blocks-declaration study |

## Units and deliverables

| Unit | One concern | Starts after | Checked by |
|---|---|---|---|
| U1 | Functional architecture | approval | A fresh reviewer against R-2, R-3, R-5 |
| U2 | Logical architecture and the core boundary, with the re-decisions above | U1 | A fresh reviewer against R-2, R-3, R-4; the block table counted against the audit's 20 block rows |
| U3 | Trade studies on declarations and the domain: the blocks and the metric vector, the domain interface across four representations, oracles, `gds-core` | U1 (beside U4) *(default)* | A fresh reviewer against R-6, each study's sources followed |
| U4 | Trade studies on the outside bindings: the logging policy's form, MCP and image packaging, the role policy against RBAC standards and the authority interface | U1 | A fresh reviewer against R-6 and R-8, each study's sources followed |
| U5 | The coupling analysis | U2, U3, U4 | A fresh reviewer against R-7 |
| U6 | The cut proposal, D-2's index and Mission 2's terms | U5 | A fresh reviewer against R-1, R-9, R-10 |

| ID | Deliverable, path *(default)* | Unit | Serves |
|---|---|---|---|
| D-1 | `notes/mission-2/architecture/functional.md` | U1 | G1, G5 |
| D-2 | `notes/mission-2/architecture/logical.md`, with the core-boundary table and the re-decisions of G-4 to G-7 | U2 | G2, G5 |
| D-3 | `notes/mission-2/architecture/trade-studies/`: one record per study (`blocks-and-metrics.md`, `domain-interface.md`, `oracles.md`, `gds-core.md`, `logging-form.md`, `mcp-image.md`, `role-policy-authority.md`) | U3, U4 | G3 |
| D-4 | `notes/mission-2/architecture/coupling-analysis.md`, and a one-line pointer to it at the head of the hypothesis | U5 | G4 |
| D-5 | `notes/mission-2/architecture/mvp-cut.md`: the cut proposed, its three parts with options and what each costs (OD1) | U6 | G5 |
| D-6 | `notes/mission-2/architecture/README.md`, D-2's one-page index, and `terms.md`, Mission 2's terms (as `AGENTS.md` says they come with D-2) | U6 | G1 to G5 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Every part of mission D-2 is present: functional architecture; logical architecture across the three levels; the trade studies it names; the role policy and the authority interface; the coupling analysis at class and instance level with the order of checks | The reviewer's table, one row per clause of mission D-2, each pointing to a section |
| R-2 | Functional statements are firm, logical ones only where the functional level needs them, and the physical level is left free: no library, format or engine is named as required unless a WP13 trade study chose it and says why (`notes/architecture-practice.md`) | The reviewer's read; a search of D-1 and D-2 for library and format names, each hit justified |
| R-3 | Every functional and logical statement traces to a mission G or R or to a direction; every mission requirement that bears on D-2 (R-1 to R-17) is traced or stated not to bear | The trace table in D-1 and D-2 |
| R-4 | Every row and item of "Carried into WP13" has a verdict with its reason under directions 55 to 57; every block has a place, core or outside, with the need stated for each block kept in the core | One table row per audit row named; 20 block rows counted |
| R-5 | Each Lesson L1 to L5 is held as the table says, cited to the summary | The reviewer finds each in D-1, D-2 or D-4 |
| R-6 | Each trade study follows `notes/architecture-practice.md`: sources cited, at least two real alternatives including reuse as is, criteria from the functional and logical requirements with weights, scores with reasons, a robustness check, a recommendation, and the losing options with what would reopen them; each cites the D-1 records the table above ties to it | A heading check over D-3; the reviewer follows each citation |
| R-7 | The coupling analysis tests each claim of the hypothesis and keeps, changes or drops it; gives the class-level matrix (which pairs meet, and the policy that joins each) in a form a later test can check against code (mission R-17); gives each part's outside binding and the order of checks at action time, keeping the role check and the state check independent (mission R-4, R-16); and answers the hypothesis's four open questions or names WP14 as their home | The reviewer's read against the hypothesis and mission R-4, R-16, R-17 |
| R-8 | The MCP and image study states whether the core needs the MCP SDK (mission R-12); the role study traces its terms to the NIST core model (mission R-16) | The reviewer's read |
| R-9 | Sized to the product: the first mission's surface package is named only where it is cited as that package (direction 55); no first-mission behaviour, test or name taken as a constraint; the core boundary justified against direction 57 | A search for the first mission's package name; the reviewer's read |
| R-10 | Under OD1 (a), the cut proposal gives for each of its three parts the options, what each costs (units, core lines and dependencies, requirements and goals affected) and what each leaves out, and the cut WP13 proposes, with its reasons, set apart from the options | The reviewer's read of D-5 |
| R-11 | Records only: the units' commits touch only `notes/mission-2/architecture/`; reference clones are read by file reads; `dsg-ant-private` is not opened | `git diff --stat` over the units' commits; each unit's report |

## Definition of good

A reader of D-2 alone knows what the product must do and refuse, where each concept sits and why, which choices were made on what evidence, and how the parts meet; WP14 can write the contracts from it without reopening a question, and the core it implies is visibly smaller than at M3.

## Definition of good enough

R-1 to R-11 met; D-1 to D-6 complete (D-5 as OD1's answer leaves it); each unit reviewed fresh and its findings fixed forward; `scripts/check.sh` green on the merged records, and Linux CI green on `dev`.

## Definition of done

Good enough, no open item unresolved, and the ACE's acceptance quoted with its time in `work-packages/WP13-decisions.md`. The architecture review at M5 is WP14's gate, not this package's.

## Blast radius

**Writes:** `notes/mission-2/architecture/` only (the paths above, and the one-line pointer in `coupling-hypothesis.md`). `work-packages/WP13-decisions.md` is the ACE's and `work-packages/WP13-review.md` the acceptance reviewer's; unit briefs belong to the PM's board. **Reads:** the repository, the D-1 records, the reference clones by file reads. **Never opened:** `dsg-ant-private`.

## Agent's defaults

1. **Paths and file names** under `notes/mission-2/architecture/`, as the breakdown places architecture records *(default)*.
2. **Six units, ordered as above;** U3 and U4 run in parallel after U1; each unit about 600 lines or fewer, a trade study about 60 to 120 lines *(default)*.
3. **Trade-study outcomes.** Each ends in a recommendation logged as an ACE call in `WP13-decisions.md`, held until the chief engineer's review at M5; one that would change the mission goes to the ACE as a problem-level item *(default)*.
4. **Re-decisions are recorded in D-2, not in the audit,** which stays as written; R-12's entry table is a recommendation, and the script change stays phase 7's *(default)*.
5. **The default log store's place** (core or outside) is decided in U2 under the block test, with RS4 as its evidence *(default)*.
6. **The hypothesis stays** as a dated record with a pointer to the analysis *(default)*.
7. **Mission 2's terms** go in `terms.md` as a Markdown table; `glossary.yaml` stays the first mission's *(default)*.
8. **Reviews.** One fresh reviewer per unit; findings fixed forward once, a second round only against the requirements *(default)*.
9. **Models and clones.** Units run on the models `ORG.md` sets (Sonnet; Haiku for mechanical work); `gds-core` and the other clones are read by file reads only *(default)*.

## Open decisions (for the supervisor)

- **OD1. The minimum-viable-product cut** (awaiting the chief engineer's answer; put to him in the 17:04 row of `MISSION-2-decisions.md` and not re-asked by the agents). Its three parts: (i) how many catalogued systems the contracts are checked against in WP14's fit check (mission R-13); (ii) which of OD-2's representations (RDF, SysML v2, SQLite, MongoDB) come first; (iii) how much of mission R-9's log store is in. As drafted, WP13 proposes the cut, for his decision at the architecture review: D-5 is a written proposal with options and their costs, decided by him at M5. Options:
  - (a) WP13 proposes the cut and he decides at the review (as drafted);
  - (b) he sets the cut now, before WP13 starts; D-5 is dropped and WP13 sizes D-2 to his cut;
  - (c) no cut: D-2 covers the full scope as `MISSION-2.md` states it, and D-5 is dropped.

The Agent's defaults list is approved or changed as one item with the scope.
