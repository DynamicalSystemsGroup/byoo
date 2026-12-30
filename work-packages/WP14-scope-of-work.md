# WP14: Scope of work: the interface contracts and the architecture review package (phase 2, D-3)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below; nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP14-scope-of-work.md`, on `dev` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP14-decisions.md`: to be recorded by the ACE, after WP13's acceptance |
| **Acceptance record** | The ACE's acceptance, quoted with its time in the same file, on a fresh reviewer's report. The architecture review at M5 then follows; it and his decisions are his |
| **Governing documents** | `MISSION-2.md` governs (D-3, R-12, R-13, R-16, R-17, G1 to G9, OD-2); `work-packages/MISSION-2-breakdown.md` (phase 2, WP14) plans; WP13's records under `notes/mission-2/architecture/` are the architecture the contracts are written against |
| **Precondition** | WP13 accepted (`work-packages/WP13-decisions.md`) |

**Numbering.** G, D, R, OD and U ids are local to this document; "mission R-n", "mission D-3" and so on are `MISSION-2.md`'s. "F-", "LB", "OB", "LR" and "CA-" ids are WP13's records'; "rec 1 to 7" are the seven trade-study recommendations and "item (a) to (d)" the units' problem-level items, both logged at `WP13-decisions.md`, 26 Dec, 04:10. Terms are used in `MISSION-2.md`'s sense and `notes/mission-2/architecture/terms.md`.

## Purpose

WP13 fixed what the product must do and refuse and how its parts meet, as a proposal. Detailed design cannot start until the interfaces between the base, the five parts, the coupling policies and the outside are firm, each with its invariants and a version, so that the core, the adapters and the examples can be built and swapped against them. WP14 writes those contracts (mission D-3), checks the catalogue outlines against them (mission R-13), and prepares the chief engineer's architecture review (M5). The contracts hold WP13's recommendations, which are the ACE's calls held to M5; a change by him at M5 revises the contract it touches before the review closes (R-11).

## Goals

- **G1. The contracts inside a class.** Between the base and each of the five parts, and for each of the six coupling policies, including what each stage and step may write; each with invariants and a version, in a form a later test can check against code (mission R-17).
- **G2. The contracts at the instance's edge.** Between an instance and what lies outside: domain adapters to systems, oracles, log stores with the event schema, the identity and role authority, and the MCP surface.
- **G3. A change rule.** What a version means, which contracts rest on which recommendations, and what happens to a contract when the chief engineer changes one at M5 or any contract after it (mission R-13).
- **G4. The fit check.** The working set of eight outlines read against the contracts; each misfit resolved in a contract or declared out of scope (mission R-13).
- **G5. The review package.** What the chief engineer decides at M5, laid out so that he can decide: the cut, the seven recommendations, the items held to M5, the misfits declared out of scope, and what each choice changes in the contracts.
- **G6. The open points settled.** Each of the 21 points WP13 hands over has a verdict, a contract clause or a named home.

## Non-goals

- **Physical choices** (phase 3, D-4): libraries, formats, engines, the MCP SDK line, the canonical byte form, a statechart tool, the layout of a log. A contract states what the logical level needs from them.
- **Any code, test or dependency** (mission R-13): nothing under `src/`, `packages/`, `tests/`, `docs/` or `scripts/`, nor `pyproject.toml`, `uv.lock` or `glossary.yaml`. The contract suite is phase 4's; contracts state how a test would check them.
- **Changing `MISSION-2.md` or WP13's records.** A defect found in one is a finding for the ACE; a need to change the mission goes to him as a problem-level item.
- **New research or prototypes**; a gap is named. Prototypes are WP16's.
- **Running M5, or recording the chief engineer's decisions.** The scope ends at a prepared review. Future scope stays future: a richer role policy, glossary views, reporting, the mission twin.
- **Opening `dsg-ant-private`.**

## Inputs: what each feeds

| Input | Feeds |
|---|---|
| `notes/mission-2/architecture/`: `functional.md` (F-ids), `logical.md` (LB, OB, LR), `coupling-analysis.md` (CA-ids, the matrix, the order of checks) | Every contract: its interface, invariants and checks |
| `trade-studies/` (seven studies) and the README's recommendations table | The bindings' interfaces (domain adapter, oracle, store and envelope, authority, MCP surface); each contract's "rests on" line |
| `mvp-cut.md` | The fit check's working set and the review package's cut |
| `notes/mission-2/research/catalogue/` (summary and the eight outlines of the working set) | The fit check; the misfits it must dispose of |
| `WP13-decisions.md`, 04:10 and 05:00 | The calls the contracts are written against; items (a) to (d) |
| `notes/mission-2/architecture/terms.md`, `MISSION-2.md` | The words, and the requirements each invariant traces to |

## Carried into WP14

**The 21 open points** (`notes/mission-2/architecture/README.md`, "Open points handed to WP14"), each with its place; points in the first four rows get a verdict or a clause, recorded in the review package's table (U6):

| Points | Home |
|---|---|
| 5 (does a coupling label record the versions of its parts) | U2 |
| 2 (more than one role active in a call), 4 (how an ontology's version reaches the record), 13 (a verified identity that maps to no role) | U3 |
| 1 (the contract form of "stale", at landing), 7 (whether the judge refuses only findings an action introduced) | U4 |
| 3 (whether every read goes through an action), 6 (where a case's position lives, its logical need; the form is phase 3's), 14 (the estimate across a listing, and for a role-refused action; its cost is phase 3's) | U4 |
| 8 (deviation with an expiry), 9 (the tolerance gate), 10 (name map, strictness by state, level-dependent loss), 11 (approver as verified identity), 12 (nested lifecycles, per-field notice) | U5, the fit check |
| 15 (which fit-check set, representations and log store come first) | The chief engineer, at M5, in the review package (U6) |
| 16 to 21 (canonical byte form, chain size and anchor; SDK line; Flexo, MongoDB and RDF change notice; oracle check strength; statechart tool; finer permission) | Carried as named, phase 3 or future scope; a contract states only what the logical level needs (for 16, that a canonical form exists and is versioned with the envelope) |

**The ACE's calls of 04:10, carried as written:** (a) an identity that maps to no role is refused as not permitted to the role, and its contract form is WP14's (U3); (b) a canonical byte form for hashing exists and is versioned with the envelope, its form phase 3's (U3); (c) no chain can be added to a log's past, accepted, and it goes to the chief engineer with the cut (U6); (d) the cut's two departures, the fit check on 8 of 16 systems against mission D-3 and MongoDB later against OD-2, are his at M5 (U5, U6).

**The fit check's set.** The working set of `mvp-cut.md` option C: `ai-evaluation`, `requirements-traceability`, `letters-of-support`, `work-packages`, `policy-and-eligibility`, `technology-readiness-documentation`, `shared-pipelines`, `document-assurance`; 18 recorded misfits. Running on eight departs from mission D-3's text and is his decision (item (d)). The alternative, the full set, adds 11 outlines (the other 8 systems and the 3 first-mission pairings), about 41 KB of outline text, 24 recorded misfits and about 2 units; the sixteen systems without the pairings add 8 outlines, 6 misfits and about 1 unit (`mvp-cut.md` 1.1, 1.2). If he chooses a larger set at M5, the review stays open: the ACE records an amendment to this scope in `WP14-decisions.md` adding a fit-check addendum unit (U5b) over the outlines added, with the same checks (R-8); any contract it revises is revised before the review closes; his decision on any new out-of-scope misfit is taken then.

## Units and deliverables

| Unit | One concern | Starts after | Checked by |
|---|---|---|---|
| U1 | Conventions (contract ids, form, version rule, change rule) and the five part contracts | approval | A fresh reviewer against R-2, R-3, R-4, R-11 |
| U2 | The six coupling contracts, what each stage and step may write, the class-level matrix | U1 | A fresh reviewer against R-2 to R-5 |
| U3 | The outside-binding contracts: domain adapter, oracle, log store with the event schema, authority | U1 (beside U2, U4) | A fresh reviewer against R-2 to R-4, R-6 |
| U4 | The instance contract: the action contract (checks, order, landing, logging), the operations interface and the MCP surface | U1 (beside U2, U3) | A fresh reviewer against R-2 to R-4; mission R-16's tests read from it |
| U5 | The fit check on the working set: each misfit's disposition, and a revision table naming each contract clause a resolution needs | U2, U3, U4 | A fresh reviewer against R-8 |
| U5r | The contract revisions U5's table names, each with its version raised, in the files of U1 to U4 | U5 | A fresh reviewer against R-2 to R-4 for the revised clauses |
| U6 | The review package, with the contract index and the 21-point table | U5r | A fresh reviewer against R-1, R-6, R-7, R-9, R-10 |

Units run in the order shown; U2, U3 and U4 run in parallel on disjoint files, each citing the other contracts by the ids U1 fixes. Each unit is about 600 lines or fewer, records only. U5 writes only `fit-check.md`; the revisions its table names are U5r's, which may write a contract file only for a row of that table, with the version raised; no other unit writes another's file.

| ID | Deliverable, path *(default)*, under `notes/mission-2/architecture/` | Unit | Serves |
|---|---|---|---|
| D-1 | `contracts/README.md`: conventions and the change rule | U1 | G3 |
| D-2 | `contracts/parts.md`: the base and each of the five parts | U1 | G1 |
| D-3 | `contracts/couplings.md`: the six couplings and the matrix | U2 | G1 |
| D-4 | `contracts/bindings.md`: domain adapter, oracle, log store and event schema, authority | U3 | G2, G6 |
| D-5 | `contracts/surface.md`: C-B5, the MCP surface, covering the operations interface (LB13) and the action contract it exposes (checks, order, landing, logging) | U4 | G2, G6 |
| D-6 | `fit-check.md`: each outline's misfits and their dispositions, and the revision table (U5); the revised contract files carry U5r's changes | U5, U5r | G4, G6 |
| D-7 | `review-package.md`: the contract index, the points table, the M5 decisions, the change table | U6 | G3, G5, G6 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Every clause of mission D-3 has its contract: the base with each of the five parts (5); each coupling policy (6); an instance with domain adapters, oracles, log stores and the event schema, the authority, and the MCP surface (5; C-B5 covers the operations interface and the action contract it exposes, nothing beyond mission D-3): 16 in all | The reviewer's table, one row per contract, pointing to its heading |
| R-2 | Each contract states its interface, numbered invariants, a version, what it rests on (F-, LB, CA- ids; rec and item numbers), the refusal types it can produce, and for each invariant how a test would check it | A heading and field check over `contracts/`; each invariant has a test form |
| R-3 | Contracts stay functional or logical: no library, format, engine or SDK line is named unless a WP13 study chose it and says why; no canonical byte form is chosen | A search of `contracts/` for library and format names, each hit justified |
| R-4 | Each invariant traces to a mission G or R, an F-id or a recorded call; no contract adds a part, a coupling, a block or a term the architecture lacks (direction 57) | The trace column; the reviewer compares new terms against `terms.md` |
| R-5 | The class-level matrix keeps the form `coupling-analysis.md` 2.1 fixes (its header and ten rows, four columns read as data), and the four tests it describes are restated as contract checks (mission R-17) | A diff of the matrix's data columns against `coupling-analysis.md` 2.1; the four checks found |
| R-6 | Each of rec 1 to 7 and items (a) and (b) is the "rests on" of the contracts it shapes, and items (a) and (b) are written as contract clauses as the 04:10 row states | A search for each id in `contracts/`; the reviewer reads the two clauses against 04:10 |
| R-7 | Each of the 21 points has one row: verdict or clause (points 1 to 14), M5 (15), or the named home with the logical need (16 to 21) | The reviewer counts 21 rows and follows each pointer |
| R-8 | Each of the 18 recorded misfits of the eight outlines has a disposition, a clause that resolves it or a declared out-of-scope with its reason; the ten contract pressures of `mvp-cut.md` 1.2 each have a verdict, the three the set does not carry (deviation expiry, name map, per-audience view, the last already future scope) stated from the recorded misfits and marked as untested on an outline | Rows counted against the eight outlines' misfit lines; a revision table whose every entry names a raised version |
| R-9 | The review package states what the full set adds and how WP14 proceeds if he chooses it, as the section above says | The reviewer's read |
| R-10 | The review package lists each decision for M5 (the cut's three parts, rec 1 to 7, items (c) and (d), point 15, each misfit declared out of scope), each with the options, what each costs, the contracts it touches and the revision that follows a change, and the recommendation set apart; it records no decision | The reviewer's read against `mvp-cut.md`, the README's table and 04:10 |
| R-11 | Contracts carry versions, and a change rule: a contract change after M5 goes back to the chief engineer (mission R-13); a change by him at M5 to a recommendation re-opens the contracts the change table names, revised and re-reviewed before the review closes | The reviewer's read of D-1 and D-7; the change table covers all seven recommendations |
| R-12 | Records only: commits touch only the paths of D-1 to D-7; a defect found in a WP13 record or the mission is listed for the ACE, not edited; reference clones are read by file reads; `dsg-ant-private` is not opened | `git diff --stat` over the units' commits; each unit's report |

## Definition of good

A reader of D-3 can write the contract suite without reopening a question; each decision at M5 is seen with the contracts it touches; no contract carries more than its function needs; and the eight outlines show the contracts fit or say plainly where they do not.

## Definition of good enough

R-1 to R-12 met; D-1 to D-7 complete; each unit reviewed fresh and its findings fixed forward; `scripts/check.sh` green on the merged records and Linux CI green on `dev`; the package ready for M5 and stopping there.

## Definition of done

Good enough, no open item unresolved, and the ACE's acceptance quoted with its time in `work-packages/WP14-decisions.md`. The architecture review and merge at M5 are the chief engineer's, and recording his decisions is the ACE's act after them.

## Blast radius

**Writes:** under `notes/mission-2/architecture/`: `contracts/` (five files: README, parts, couplings, bindings, surface), `fit-check.md` and `review-package.md`, and nothing else. `work-packages/WP14-decisions.md` is the ACE's and `work-packages/WP14-review.md` the acceptance reviewer's; unit briefs belong to the PM's board. **Reads:** the repository, WP13's records, the research and catalogue, reference clones by file reads. **Never opened:** `dsg-ant-private`.

## Agent's defaults

1. **Paths and names** as the table gives them, under `notes/mission-2/architecture/`, where the breakdown puts contracts *(default)*.
2. **Contract ids and form.** U1 fixes the ids (parts C-P1 to C-P5, couplings C-K1 to C-K6, bindings and surface C-B1 to C-B5, C-B5 being the MCP surface with the operations interface and the action contract) and the field list of R-2; the other units cite them *(default)*.
3. **Version rule.** `major.minor`, starting at 0.1 as proposed; the ACE sets 1.0 on the review's close; a change that alters an invariant or an interface raises the major, a clarification the minor *(default)*.
4. **Seven units, ordered as above**, each about 600 lines or fewer, a contract about 30 to 60 lines *(default)*.
5. **The fit check runs on the eight**: the working set is `mvp-cut.md`'s proposal (part 1), logged as a recommendation held to M5; the departure from mission D-3 is his at M5 (04:10 (d)); WP14 runs on eight until he decides otherwise *(default)*.
6. **The tolerance gate (point 9).** The fit check recasts it as an observed-state gate unless the outlines show that cannot hold; a fourth improvement setting changes mission G4 and goes to M5 with its reasons *(default)*.
7. **A change at M5.** A revision unit per change, scoped to the contracts the change table names, recorded by the ACE as an amendment in `WP14-decisions.md`, and reviewed fresh before the review closes *(default)*.
8. **Reviews and models.** One fresh reviewer per unit; findings fixed forward once, a second round only against the requirements; Sonnet, Haiku for counts and greps *(default)*.
9. **Findings against WP13's records** go to the ACE in the unit's report and the review package's findings list *(default)*.

## Open decisions (for the supervisor)

None. The cut, the seven recommendations and the items held to M5 are the chief engineer's at the review by WP13's OD1, and the review package carries them; no problem-level question arises before.

The Agent's defaults list is approved or changed as one item with the scope.
