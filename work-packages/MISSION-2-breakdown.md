# Mission 2 work breakdown (search strategy)

| | |
|---|---|
| **Status** | **Approved** 25 Dec 2026, 13:44, together with the three Mission 2 documents. A plan, not a contract; phases as in `MISSION-2.md`, "High-level plan". |
| **Planned by** | The ACE, under the mandate as it carries into Mission 2 (`MISSION-2.md`, agent's defaults) |
| **Run by** | The organisation in `MISSION-2.md`, "How the work is organised" |

## Milestones

Numbering continues from the first mission.

| Milestone | Closes | PR carries | Accepted by |
|---|---|---|---|
| **M4** | Mission 1 | WP6b-2, WP8 (TQ1), the parked defect units, CLI-NAME, WP9b | The chief engineer's merge |
| **M5** | Phase 2 | The research record, the architecture record and the interface contracts | The chief engineer's architecture review and merge |
| **M6** | Phase 5 | Detailed design, refactored base, representations, examples | The chief engineer's merge |
| **M7** | Mission 2 | Operator surface, guides, simplicity record | The chief engineer's acceptance and merge |

## Phase 0: close Mission 1; orient the repository

| WP | Goal | Depends on | Notes |
|---|---|---|---|
| **WP9a Mission 1 close-out** | Gate the parked units, CLI-NAME and the defect units found on the way (the units and gates are on `board.md`); the ACE's acceptance review of WP8 (TQ1); put the scat-tools licence (PC-30) to the chief engineer; open M4 on green CI with a reviewer's guide | The freeze lifted | Existing scopes and briefs (`pm-handover.md`, `cli-name-byoo.md`); no new scope. WP6b-2 is accepted on tests (`WP6b-2-decisions.md`); his merge of M4 carries it |
| **WP9b The repository's front doors** (D-11) | `AGENTS.md`, `README.md` and the PM-rotation line of `ORG.md` were drafted with the Mission 2 documents; WP9b checks them against the state at M4 and corrects them | Approval of the three documents | One writer, one fresh reviewer; read by the chief engineer in M4 |

## Phase 1: research (D-1)

**WP10 Research spikes.** Read-only; each unit a short record under `notes/mission-2/research/`, sources cited, ending in "what byoo takes, what it leaves". Units run in parallel. D-1 is the RS records, WP11's audit and WP12's outlines, with a one-page index under `notes/mission-2/research/` written by the ACE.

| Unit | Question |
|---|---|
| RS1 | Flexo MMS and SysML v2 tooling: reading, writing and versioning a model from Python; what an outside change looks like |
| RS2 | SQLite and MongoDB: access from Python, change detection, what a store interface must cover; the dependency cost of each |
| RS3 | Oracle interfaces: data-science pipeline conventions (batch in, row of losses out), type checks, conditioning maps as tradespace declares them |
| RS4 | Logging practice for large event logs: structured events, JSON Lines, columnar and table formats, partitioning, compaction, retention |
| RS5 | MCP servers: the SDK's server patterns, serving one concrete class, packaging as a container image with a local build |
| RS6 | The fit with DSG's mission-twin work (private sources as listed in its brief, read and never committed; the record abstracted): byoo as the SOP part of a twin |
| RS7 | Role-based access control with identity and roles from an upstream authority: the NIST core model; the MCP authorization specification and the subject it provides; standard claims and groups for roles (OpenID Connect, SCIM); maintained Python libraries that implement core RBAC; what the first mission's bindings already do; what stands as the actor's credential over stdio and the command line |

| WP | Goal | Depends on |
|---|---|---|
| **WP11 Concept audit** | Each concept of today's base kept, made a block, moved out, or removed, with its reason; the package layout and documentation checked against the Scientific Python Development Guide; the R-12 count script; records under `notes/mission-2/research/` | Approval (reads the base only) |
| **WP12 Catalogue outlines** | Each of the sixteen catalogued systems and the existing examples outlined as a concrete byoo class (five parts and their coupling policies), with its persistence points and surface; abstracted, private systems by domain only, as in the prior-art index; records under `notes/mission-2/research/` | Approval |

## Phase 2: architecture and interface contracts (D-2, D-3)

Functional and logical architecture are pinned here; the physical design stays free until phase 3 (`notes/architecture-practice.md`).

| WP | Goal | Depends on |
|---|---|---|
| **WP13 Architecture** | The functional architecture (what the base, a class and an instance must do and refuse) and the logical architecture (parts, blocks and relations across the three levels), with D-2's architecture trade studies and the coupling analysis of the five parts, starting from `notes/mission-2/architecture/coupling-hypothesis.md` and the first mission's process-domain coupling work (`packages/scat-tools/src/scat_tools/coupling.ini`, `docs/coupling-build.md`) (D-2) | WP10, WP11, WP12 |
| **WP14 Interface contracts and the architecture review** | The contracts between the base and each part and each coupling policy, and between an instance and outside systems (domain adapters, oracles, log stores and the event schema, the identity and role authority, the MCP surface), each with invariants and a version; every catalogue outline checked for fit, misfits resolved or declared out (R-13); the review package; M5 (D-3) | WP13 |
| **WP14b Mathematical specification** | The functional architecture stated as a multi-agent dynamical system in the GDS formalism: the five parts and six couplings as maps and cross terms, one step and its trajectory, the class as a multi-agent influence diagram and its computation DAG, the correspondence to the records and to `gds-core`, and the differences from the chief engineer's frame; added on his direction of 26 Dec 09:05, inside M5 (`WP14b-decisions.md`) | WP14 |
| **WP14c Functional architecture candidate** | The functional architecture as a sub-mission: the conceptual architecture recorded; the functional architecture as mathematics, blocks and wiring rules, abstract and concrete separated; its reading as a canonical-form cooperative potential game; requirements tables traced to the conceptual architecture; diagrams; byoo's own encoding, checked by GDS, with a battery of conformance tests; the case to the chief engineer, whose acceptance gates the logical level. Added on his directions of 26 Dec 10:13 to 10:19 (`WP14c-decisions.md`) | WP14b |
| **WP14d Logical architecture** | The logical architecture serving WP14c: byoo provides the architecture out of the box, as a pre-soldered board with slots for sensors, actuators, processors and policies, which a user fills in for a simple action situation; simulator mode first, then flight; amendment FA-1 (read, write and execute); boundaries; generated figures; no governance machinery. Added on his direction of 26 Dec 18:28 (`WP14c-decisions.md`); its record is `WP14d-decisions.md` | WP14c |

## Phase 3: detailed design (D-4)

| WP | Goal | Depends on |
|---|---|---|
| **WP15 Physical architecture** (recast from component trade studies, 23:27; `WP15-scope-of-work.md`) | Physical choices inside the contracts: tools for SysML v2, SQLite and MongoDB; log formats and stores; other components the contracts leave open | M5 |
| **WP16 Prototypes** | Throwaway, outside `src/`: cases, the operator's view, the rendered procedure, the metric vector with an error ball, a logging policy and a role policy with two roles, with two instances of one class side by side, on two or three catalogued systems (for example letters of support, a requirements trace and a DEER lifecycle), each built against the contracts | M5; WP15 in part |
| **WP17 Detailed design** | Each component's design inside the contracts; the prototypes' findings; the ACE's acceptance. A finding that needs a contract changed goes back to the chief engineer (R-13) | WP15, WP16 |

WP10, WP11 and WP12 start once the ACE approves their scopes, alongside phase 0. No code of the base changes before the detailed design is accepted (R-13). Architecture records and contracts go under `notes/mission-2/architecture/`, design records under `notes/mission-2/design/`.

## Phases 4 to 7

Broken down after the detailed design: core, implementing the contracts (D-5), representations and examples (D-6, D-7), the operator surface and the guides' whole path from defining a concrete class to using its running instance (D-8), and the close (D-10, D-11's README refresh). Phase 4 also sets up the MkDocs documentation, adds the docstring lint to CI (R-15), and moves the first mission's build records out of `docs/` where nothing reads them.
