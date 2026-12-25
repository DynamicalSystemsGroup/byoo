# Mission 2 work breakdown (search strategy)

| | |
|---|---|
| **Status** | DRAFT, for approval with the three Mission 2 documents. A plan, not a contract: phases 0 to 2 are firm; phases 3 to 6 are broken down from the design review's outputs (`MISSION-2.md`, "High-level plan"). |
| **Planned by** | The ACE, under the mandate as it carries into Mission 2 (`MISSION-2.md`, agent's defaults) |
| **Run by** | The organisation in `MISSION-2.md`, "How the work is organised" |

## Milestones

Numbering continues from the first mission.

| Milestone | Closes | PR carries | Accepted by |
|---|---|---|---|
| **M4** | Mission 1 | WP6b-2, WP8 (TQ1), the parked defect units, CLI-NAME, WP9b | The chief engineer's merge |
| **M5** | Phase 2 | The research and design records, trade studies and draft contracts | The chief engineer's design review and merge |
| **M6** | Phase 4 | Contracts, refactored base, representations, examples | The chief engineer's merge |
| **M7** | Mission 2 | Operator surface, guides, WP6e and the rest of WP7, simplicity record | The chief engineer's acceptance and merge |

## Phase 0: close Mission 1; orient the repository

| WP | Goal | Depends on | Notes |
|---|---|---|---|
| **WP9a Mission 1 close-out** | Gate the six parked units (DEF-WALKER-BEARER, DEF-FORM-GUARD, WP6e-U6a, DEF-HARNESS-CHANNEL with its two follow-ups, DEF-MAKER-DIR, DEF-HARNESS-CLIENT) and CLI-NAME; the ACE's acceptance review of WP8 (TQ1); put the scat-tools licence (PC-30) to the chief engineer; open M4 on green CI with a reviewer's guide | The freeze lifted | Existing scopes and briefs (`pm-handover.md`, `cli-name-byoo.md`); no new scope. WP6b-2's acceptance needs the chief engineer's own run of `docs/guide/agentic.md` (`WP6b-2-review.md`, G-3), then his merge of M4 |
| **WP9b The repository's front doors** (D-11) | `AGENTS.md`, `README.md` and the PM-rotation line of `ORG.md` were drafted with the Mission 2 documents; WP9b checks them against the state at M4 and corrects them | Approval of the three documents | One writer, one fresh reviewer; read by the chief engineer in M4 |

## Phase 1: research spikes (D-1)

**WP10 Research spikes.** Read-only; each unit a short record under `notes/mission-2/research/`, sources cited, ending in "what byoo takes, what it leaves". Units run in parallel.

| Unit | Question |
|---|---|
| RS1 | Flexo MMS and SysML v2 tooling: reading, writing and versioning a model from Python; what an outside change looks like |
| RS2 | SQLite and MongoDB: access from Python, change detection, what a store interface must cover; the dependency cost of each |
| RS3 | Oracle interfaces: data-science pipeline conventions (batch in, row of losses out), type checks, conditioning maps as tradespace declares them |
| RS4 | Logging practice for large event logs: structured events, JSON Lines, columnar and table formats, partitioning, compaction, retention |
| RS5 | MCP servers: the SDK's server patterns, serving one concrete class, packaging as a container image with a local build |
| RS6 | The fit with DSG's mission-twin work (private sources read, never committed; the record abstracted): byoo as the SOP part of a twin |

## Phase 2: design spikes (D-2, D-3)

| WP | Goal | Depends on |
|---|---|---|
| **WP11 Concept audit** | Each concept of today's base kept, made a block, moved out, or removed, with its reason; the package layout and documentation checked against the Scientific Python Development Guide (D-2) | Approval (reads the base only) |
| **WP12 Catalogue outlines** | Each of the sixteen catalogued systems and the existing examples outlined as a concrete byoo class (domain, process, metric vector, logging policy), with its persistence points and surface; misfits recorded (R-13) | Approval |
| **WP13 Trade studies** | Declaring the blocks and the metric vector; the domain interface across RDF, SysML v2, SQLite and MongoDB; the oracle interface; the logging policy's form, event schema and stores; the relation to `gds-core`; the MCP server and image packaging (D-3) | WP10, WP11 |
| **WP14 Prototypes** | Throwaway, outside `src/`: cases, the operator's view, the rendered procedure, the metric vector with an error ball, and a logging policy, with two instances of one class side by side, on two or three catalogued systems (for example letters of support, a requirements trace and a DEER lifecycle) | WP12; WP13 in part |
| **WP15 Draft contracts and the design review** | The contracts drafted from WP11 to WP14; the design review package; M5 | WP11 to WP14 |

WP10, WP11 and WP12 start on approval, alongside phase 0; no code of the base changes before the design review (R-13). Design records go under `notes/mission-2/design/`.

## Phases 3 to 6

Broken down after the design review, from WP15's contracts: contracts and core (D-4, D-5), representations and examples (D-6, D-7), the operator surface and the guides' whole path from defining a concrete class to using its running instance, with WP6e's runs and the rest of WP7 (D-8, D-9), and the close (D-10, D-11's README refresh). Phase 3 also sets up the MkDocs documentation, adds the docstring lint to CI (R-15), and moves the first mission's build records out of `docs/` where nothing reads them.
