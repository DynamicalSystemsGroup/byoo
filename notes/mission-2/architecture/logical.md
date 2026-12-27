# Logical architecture: the parts, blocks and their relations, and the core boundary

> **Superseded.** WP13's candidate, superseded by WP14c's functional architecture (`notes/mission-2/functional/README.md`) and WP14d's logical architecture; read it as a crosswalk only; its revisions are those spec 7.3 lists.

| | |
|---|---|
| **Status** | WP13 unit U2 (deliverable D-2 of `work-packages/WP13-scope-of-work.md`; serves WP13 G2, G5), a record under mission D-2 (`MISSION-2.md`). Reviewed fresh and merged into dev at 3d7f3b11. D-2 is a proposal for the chief engineer's architecture review at M5. |
| **Level** | Logical: the structure that serves the functional architecture (`functional.md`), firm only where a function needs it; physical left free (`notes/architecture-practice.md`). |
| **Frame** | A minimum viable product that the chief engineer can use to instantiate MCP servers as executable SOPs; a core as small and simple as it can be made; examples as fixtures and demonstrations; Mission 2 supersedes Mission 1 (directions 55 to 57). |
| **Test for every block** | Outside the core package unless needed there (direction 57), the need stated for each block kept. |
| **Not here** | Trade studies (U3, U4); the coupling matrix and the order of checks (U5); the cut (U6); interface contracts and the catalogue fit check (WP14). |

**How to read it.** "F-n" are `functional.md`'s requirement ids (F-B base, F-C class, F-I instance). "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "direction n" is the chief engineer's, as recorded in `work-packages/MISSION-2-decisions.md`; "L1" to "L5" are the Lessons in `notes/mission-2/research/catalogue/summary.md` ("Lessons for WP13"); "WP13 R-n" and "WP13 default n" are the scope's own; "RS2", "RS4" and "RS5" are `notes/mission-2/research/RS2-sqlite-mongodb.md`, `RS4-event-logs.md` and `RS5-mcp-images.md`; "CN-n" are rows of `notes/mission-2/research/concept-audit.md`, a record of M3 (`5dc1b1a0`) that this file tests, never a constraint (direction 56). "LB" ids are this file's logical blocks, "OB" ids its outside bindings and packages, "LR" its logical requirements. Terms are used in `MISSION-2.md`'s sense.

**Names the mission itself uses**, cited as the mission's and not as choices: MCP and the MCP SDK (mission R-12, a question for U4); RDF, SysML v2, SQLite and MongoDB (OD-2's four representations); the container image (mission R-2); the command line (mission G6). Nothing else physical is named. The first mission's surface is not named: what Mission 2 delivers there takes byoo's own names, settled in D-5 (direction 55).

## 1. Structure across the three levels

### 1.1 The levels

| Level | What exists logically | In the core package? | Trace |
|---|---|---|---|
| **Base** (abstract class) | The mechanism: the declaration vocabulary, assembly, the two blocks, the guard and strengths, the case, the action pipeline, the metric mechanism, the event envelope, the role check, and the interfaces by which a class binds outside (LB1 to LB13 below) | Yes, and only this | mission Intent ("the mechanism, with no policy"), G1, G8; F-B1 to F-B40; direction 57 |
| **Concrete class** | The five parts and six coupling policies, declared in the base's vocabulary by a class author; data, not mechanism. A class lives in its author's package or in an example, never in the core | No | mission Intent, G1, G7; F-C1 to F-C17 |
| **Deployed instance** | One assembled class, its four outside bindings, and its cases; served as an MCP server and a command line | Only the operations interface (LB13) | mission Intent, R-2, R-14; F-I1 to F-I10 |

### 1.2 The logical blocks

Blocks inside the core package, each with the function that needs it. "Today" names the audit rows (M3) whose concept the block takes up; line counts are the audit's, not estimates (phase 7 measures).

| Id | Block | What it is | Today (audit) | Serves |
|---|---|---|---|---|
| LB1 | Declaration vocabulary | The label (name and version) every part and class carries, and the one typed form in which any declaration enters the base: a name is text, a version is comparable; read once, at assembly, never again per module | CN-04, CN-67 | F-B1, F-B8, F-B30, F-B35; mission R-7, R-9 |
| LB2 | Assembly | The class declaration; the checks of each part's own declaration; the check of every coupling policy; the one evaluator and validity rule shared by all six couplings; refusal of an undeclared coupling, of a part that names another, of none or two authorities for a kind, of a malformed oracle, of a logging policy that names process or domain except through its couplings; the assembled class that an instance runs | CN-01, -02, -03, -05, -06, -07, -39, -45, -46a | F-B1 to F-B7; mission R-1, R-6, R-7, R-17 |
| LB3 | Refusals and findings | One closed set of typed refusals and findings (F-B20), each naming the check, the kind and the declared names involved; never the offending value (LR-6) | CN-26 | F-B8, F-B20; mission R-5, G1 |
| LB4 | Lifecycle block | Stages, transitions, re-entry, no final state required | CN-11 | F-B9, F-B11; mission G2, R-3 |
| LB5 | AICC block | Steps of a loop (ask, ingest, conform, confirm), each step's status, a move guarded by the strengths, the confirm step held by a role named in the role–process coupling; the loop sits inside a stage (LR-5) | CN-13, -14, -15 | F-B9, F-B11, F-B14; mission G2, R-3, R-4 |
| LB6 | Guard, strength, deviation, admissibility | The guard (a named condition that refuses), the three strengths (MUST and MUST NOT refuse; SHOULD and SHOULD NOT warn; MAY and MAY NOT guide), the declared deviation (checked: declared, to the named role, with a rationale; always logged; the role is granted in the role–process coupling, as LB5 says for the confirm step, so the process names no role, F-B2), and the table that keys admissibility to stage, step, observed state, affordance and, where required, the estimate | CN-20, -22, -42, -43 | F-B13, F-B15, F-B16, F-B34; mission G2, R-4, R-8 |
| LB7 | Case | One run of a class: its position in the blocks (stage and, inside it, step and step status), many at once, each instance with its own | new | F-B10, F-C15; mission R-3, R-14 |
| LB8 | Action pipeline | Intake of an action as plain values (one copy, one typing); identify; the process check and the role check, run separately; the estimate where required (the state check's second stage, as `coupling-analysis.md` §4 orders it, CA-28); landing through the domain adapter on the stale test; logging. Listed, not ordered: the order of the checks is U5's | CN-17a, -48, -49, -50, -52 | F-B12, F-B17, F-B19, F-B21, F-B24, F-B25; mission G2, R-4, R-5, R-16 |
| LB9 | Metric mechanism | The metric vector's version, the oracle interface and the run-time check of what it returns, the three improvement rules (elementwise, directional, inform only), and the estimate per proposed action | new (CN-23's call) | F-B6, F-B18, F-B29, F-B30; mission G4, R-7 |
| LB10 | Event envelope and store interface | The envelope every logged event carries (id from content, case, time, actor, schema version, content hash, provenance kind), and the store interface the base writes through; the base never updates or deletes an event | CN-30, CN-57 | F-B31 to F-B35; mission G5, R-8, R-9 |
| LB11 | Role check and authority interface | The role–process permission check; the typed interface to the identity and role authority (credential in, verified identity and roles out, or a typed refusal); no identities held | new (CN-27, -31 move to the role policy) | F-B12, F-B14, F-B36, F-B37; mission G9, R-16 |
| LB12 | Domain contract | The interface of a domain adapter (observe with a version token and source and time, write through a declared affordance with a stated refused-confirm outcome, conform, read as if an action had landed); the authority declared per kind of fact | new (CN-32, -54 keep only this) | F-B5, F-B22 to F-B28; mission G3, R-6 |
| LB13 | Operations interface | The protocol-free set of operations the core offers every surface: read the declarations, list what an operator's roles may do across cases with guidance and reasons, act, read a case, read an instance's state. The MCP server and the command line are adapters over it | new | F-B21, F-B39, F-I1, F-I6; mission R-2, R-4, G6 |

Outside the core, as logical kinds (each swaps on its own, F-B3):

| Id | Outside binding or package | What it holds | Trace |
|---|---|---|---|
| OB1 | Domain adapters, one package per representation (RDF, SysML v2, SQLite, MongoDB) | The representation's library, loader, rule engine, change detection and the declared-write mechanics; the conformance runner (CN-34) | mission R-2, G7, R-6; F-B4 |
| OB2 | Oracles | The class author's code, or an outside pipeline's, behind the oracle interface (LB9) | mission R-7; F-B29 |
| OB3 | Log stores | The default local append-only store and any other or remote one, behind the store interface (LB10) | mission R-9, G5; F-B32 |
| OB4 | Authority adapters | A file stand-in for tests and local use, and the real upstream authority's adapter, behind LB11's interface | mission R-16, G9; F-B36 |
| OB5 | The surface | The MCP server, the command line, rendering of the procedure and of an operator's view, and the image definition, all over LB13 | mission R-2, R-10, G6; F-B39, F-C13 |
| OB6 | Classes and examples | A class's five parts and its couplings as declarations; example classes as fixtures and demonstrations | mission G7, R-11, R-14; F-C14, F-C16 |

### 1.3 The five parts and the six coupling policies

The parts and couplings are the mission's (Intent); each is a declaration in the base's vocabulary (LB1), checked by LB2, and refers to nothing it is not allowed to refer to (F-B2). Which pairs must meet in every class, and the matrix a test checks against code, are U5's; the table places what each does at the logical level.

| Part | Declared in | The base's side (core) | Binds outside through | Trace |
|---|---|---|---|---|
| Domain ontology | its kinds of fact, shapes, one authority each, the events its facts undergo, the refused-confirm outcome of each write | LB12 (the contract), LB2 (the checks) | Domain adapters (OB1) | F-C1; mission G3, R-6 |
| Process ontology | lifecycles and AICC loops built from LB4 and LB5, with guards, strengths and guidance (LB6) and the events it emits; named conditions, never their definitions | LB4, LB5, LB6, LB7, LB8 | Nothing outside; it runs in the base (hypothesis; U5 tests it) | F-C2; mission G2, R-3, R-4 |
| Metric vector | the losses, a typed oracle and tolerance for each, a version; possibly empty | LB9 | Oracles (OB2) | F-C3; mission G4, R-7 |
| Logging policy | triggers, what is logged when each fires, how and where, retention | LB10 | Log stores (OB3) | F-C4; mission G5, R-9 |
| Role policy | roles and the mapping from the authority's claims or groups; at least one role | LB11 | The authority (OB4) | F-C5; mission G9, R-16 |

| Coupling policy | Joins | What it declares (F-C7 to F-C12) | Evaluated by | Trace |
|---|---|---|---|---|
| Role–process | role policy, process ontology | which roles take which actions | LB11, in LB8 | mission R-16 |
| Process–domain | process ontology, domain ontology | which facts each named condition observes; which kinds each stage and step may write (a gate on observed state is declared here, L1) | LB6 and LB8, through LB12 | mission R-4, R-6 |
| Domain–metric | domain ontology, metric vector | which domain state each oracle evaluates | LB9, through LB12 | mission R-7 |
| Process–metric | process ontology, metric vector | which actions need an estimate, under which rule | LB9, in LB8 | mission R-7, G4 |
| Process–logging | process ontology, logging policy | which process events trigger a log, and what process state is logged | LB10 | mission R-9 |
| Domain–logging | domain ontology, logging policy | which domain events trigger a log, and what facts are logged | LB10 | mission R-9 |

All six couplings share LB2's one evaluator and one validity rule (CN-46a): the structure is the same, the declarations differ. No block is added for a seventh pair (a pair of parts meets only through a declared coupling, F-B2; the core is held to what is needed, F-B40 and direction 57; the mission's Scope at a glance lists the richer role policy, glossary views and reporting as future scope).

### 1.4 The shape

```mermaid
flowchart TB
  subgraph Core["core package (the base)"]
    LB13["LB13 operations interface"]
    LB8["LB8 action pipeline"]
    LB2["LB2 assembly (all couplings)"]
    LB4["LB4 lifecycle"] --- LB5["LB5 AICC"]
    LB6["LB6 guard, strength, deviation"]
    LB7["LB7 case"]
    LB9["LB9 metric mechanism"]
    LB10["LB10 envelope, store interface"]
    LB11["LB11 role check, authority interface"]
    LB12["LB12 domain contract"]
    LB1["LB1 declarations"] --- LB3["LB3 refusals"]
  end
  OB5["OB5 surface: MCP, command line, rendering, image"] --> LB13
  LB13 --> LB8
  LB8 --> LB6 & LB7 & LB9 & LB10 & LB11 & LB12
  LB6 --> LB4 & LB5
  LB12 -.-> OB1["OB1 domain adapters"]
  LB9 -.-> OB2["OB2 oracles"]
  LB10 -.-> OB3["OB3 log stores"]
  LB11 -.-> OB4["OB4 authority adapters"]
  OB6["OB6 classes, examples"] -.declare.-> LB2
```

Solid arrows are calls inside the instance; dashed arrows are the four drop-in bindings. A class (OB6) is declared to assembly and runs in the base; nothing in it calls an adapter, and no adapter calls a part.

## 2. Lessons held as logical requirements

Cited to `notes/mission-2/research/catalogue/summary.md`, "Lessons for WP13". L1, L3 and L4 are held in `functional.md` (F-B16, F-B23, F-B25), and L1's tolerance gate is U5's.

| Id | Requirement | Trace |
|---|---|---|
| LR-1 | **One domain ontology, many adapters (L2).** A class holds exactly one domain ontology. The systems that hold its facts are reached through any number of domain adapters (OB1), each serving one system; several systems are never several ontologies, and a view for one audience is a derived fact or future scope, not a second ontology. | L2; F-C1; mission G3 |
| LR-2 | **One authority per kind of fact (L2).** Every kind in the domain ontology names exactly one authority, a binding to one adapter. A system that merely holds a copy is not an authority: a fact reaches it only by the declared action that moves it. | L2; F-B5, F-B24; mission G3, R-6 |
| LR-3 | **Assembly refuses none or two authorities (L2).** LB2 counts the authorities declared for each kind and refuses the class where the count is not one, naming the kind and the fault (a typed conformance finding, LB3). This is the check mission R-6 names; it needs no adapter, since it reads declarations only. | L2; F-B1, F-B5; mission R-6, R-1 |
| LR-4 | **No concept for an adapter's grain.** The grain of outside-change notice (per fact, per kind, per commit) is the adapter's and U3's domain-interface study's. LB12 requires only that an observation carry a version token, a source and a time, so that the pipeline's stale test and the notice of outside change work for any grain. | L3; F-B22, F-B23, F-B19 |
| LR-5 | **AICC loops inside lifecycle stages (L5).** A stage of a lifecycle (LB4) may contain AICC loops (LB5). An AICC step is not a stage, has its own status, and moves only by a guarded move. A case's position is therefore a stage and, inside it, a loop step with its status; no per-record status exists in the base (decision in section 4, CN-14). Whether one lifecycle may nest inside a step of another (the misfit `ai-evaluation` raises) is the blocks-declaration study's (`notes/mission-2/architecture/trade-studies/blocks-and-metrics.md`, U3): this file keeps the position type open to it and decides nothing. | L5; F-B9, F-B11; mission G2, R-3 |
| LR-6 | **Refusals name, never copy.** A refusal or finding names the check, the kind and the declared names; it never carries the offending value. This is a design decision under direction 57, not a requirement of F-B20 or mission R-5: what a refusal shows is bounded by construction and the base needs no text-bounding block (section 3, CN-65). It fits F-B21, whose reasons for a refusal are the checks that failed and the names involved; an operator who needs the value reads it in the system that holds it. | F-B20, F-B21; mission R-5, G6; direction 57 |
| LR-7 | **The core serves through one interface.** Every surface (MCP, command line, any later one) is an adapter over LB13; no surface reaches inside the core, and the core knows no surface. | F-B4, F-B39, F-I1; mission R-2, G1 |

## 3. The core boundary

The test is direction 57's: outside the core unless needed there. "Core" below means the block sits in the core package; "core (folded)" means its need is real but it has no module of its own, being a rule inside the named block. The audit's verdicts were written before the direction; each row here is judged anew and the audit stays as written (WP13 default 4).

### 3.1 The audit's 20 block rows

| Id | Concept (audit) | Place | Need, or why outside | Serves |
|---|---|---|---|---|
| CN-04 | Name and version label | Core (LB1) | Assembly must compare versions and record the versions in force; every part carries one label. One small shared type | F-B30, F-B35; mission R-7, R-9 |
| CN-11 | Stage machine | Core (LB4) | The base provides the lifecycle block: re-entry, no final state. A process cannot be built without it | F-B9; mission G2, R-3 |
| CN-13 | Person predicate and decider | Core, folded (LB5) | The confirm step of an AICC loop, held by the role the role–process coupling names; not a block of its own | F-B9, F-B14; mission R-4 |
| CN-14 | Status scheme | Core, folded (LB5) | Becomes the status of an AICC step; no per-record status in the base (section 4) | F-B9, F-B13; mission R-3 |
| CN-15 | Status change with decider, guard, gate | Core, folded (LB5, LB6) | Becomes the guarded move of an AICC step | F-B9, F-B15; mission G2 |
| CN-18 | Attachments | Outside (a class's process ontology) | Evidence and a sign-off's content are parameters the class declares on an action and payload carried in an event; the base reads no content. The need is met by LB8's plain-value intake and LB10's payload, so a carrier block earns no place | F-B34; mission R-8; direction 57 |
| CN-19 | Signature | Outside (an event kind the class defines) | An attributed, versioned attestation is an event kind of the process ontology; the base's need (actor, version, time) is the envelope's (LB10), and the verified identity is LB11's | F-B34, F-B35; mission R-8, R-9 |
| CN-22 | Guard hook and registry | Core (LB6) | MUST and MUST NOT are the base's own semantics: a named condition that refuses | F-B15, F-B16; mission G2 |
| CN-23 | Evaluation under a hypothetical status | Outside (domain adapters, OB1) | The core needs the call (estimate before landing) and has it in LB8 and LB9; building the state as if an action had landed is representation work, since only the adapter holds the state. LB12 names the call | F-B18; mission R-7 |
| CN-30 | Attribution | Core, folded (LB10) | The actor is one field of the envelope; the per-action switch goes | F-B32; mission R-8, R-9 |
| CN-34 | Rule registry and runner | Outside (OB1) | The base needs the typed finding (LB3) and the call "conform" on the domain contract (LB12); running rules is the representation's (a rule engine over a graph, a query over a table). 938 lines at M3 for what the contract states in one call. If U3's study finds a runner several representations share, it sits in a representation-support package, not in the core | F-B8; mission G1, R-2, R-5 |
| CN-42 | Tier set | Core, folded (LB6) | The three strengths are the base's semantics (refuse, warn, guide); three values, not a registry | F-B15; mission G2, R-5 |
| CN-43 | Waiver | Core, minimal (LB6) | The base must refuse an undeclared deviation and always log a declared one (F-B34): a check of declaration, role and rationale, then an event. The ledger, the expiry and the route do not stay (CN-44 is removed); a time condition on a deviation is a misfit for WP14 | F-B34; mission R-8 |
| CN-46a | Coupling evaluator and validity rules | Core (LB2) | Mission R-17 has assembly check every coupling; one evaluator serves all six | F-B2, F-B7; mission R-17 |
| CN-57 | Process record kinds, the envelope | Core (LB10) | Every event carries id from content, case, time, actor, schema version and hash (F-B32); the event kinds are the parts' to define, so only the envelope is the base's | F-B32; mission R-9 |
| CN-58 | Append-only store | Outside (OB3) | Decided in section 3.4: the core needs the store interface and its invariants; an implementation is a physical choice, replaceable behind it | F-B32, F-B33; mission R-9, G5 |
| CN-62 | Reconcile | Outside (OB1) | The core needs the stale test on a version token (LB8, LB12); detecting outside change is per representation (RS2: no hook in SQLite's standard library, change streams only on some MongoDB deployments). The page-specific part is SCAT's | F-B19, F-B23; mission G3, R-6 |
| CN-65 | Bounded, safe text | Outside (the surface) | Refusals name and never copy (LR-6, a design decision under direction 57), so what they show is bounded by construction; the surface limits what it sends. 1,150 lines at M3 for a need the rule removes | F-B20, F-B21; mission R-5, G6; direction 57 |
| CN-67 | Kind readers | Core, folded (LB1, LB2) | A declaration is typed once, as assembly reads it, so a malformed one is a conformance finding (F-B1, F-B8). One rule, not four copies in four modules | F-B1, F-B8; mission G1, R-12 |
| CN-68 | Canonical plain copy of parameters | Core, folded (LB8) | An action's checks, estimate and landing must see one value: intake takes one copy of plain values (text, numbers, booleans, lists, mappings) and refuses anything else as a conformance finding (F-B20's first kind; F-B8; the exact kind is WP14's). The budget, depth and width machinery of M3 does not stay: values arrive from the surface as plain data | F-B8, F-B20; mission G1, R-5 |

**Count: 20 block rows; 13 core (CN-04, -11, -13, -14, -15, -22, -30, -42, -43, -46a, -57, -67, -68; 7 of them folded into another block's rule and one minimal) and 7 outside (CN-18, -19, -23, -34, -58, -62, -65).** Today's lines (the audit's first cut, not estimates): the 7 outside rows hold 3,066 of the 6,390 lines of the block rows; the 13 core rows hold 3,324, and the audit says kept and block lines are rewritten, so phase 7 measures.

### 3.2 Concepts the design adds (the audit leaves them to WP13)

| Concept | Place | Need, or why outside | Serves |
|---|---|---|---|
| Metric vector and oracles | Core: the version, the interface and the run-time check (LB9). Outside: the oracles (OB2) | The base must refuse a malformed oracle at assembly and bad output at run time (F-B6, F-B29) and name the version a computation used; the oracles are the author's code | mission G4, R-7 |
| Improvement rule | Core (LB9) | The base applies it (F-B18): three rules over a vector it holds the declaration of; a class cannot supply one without the base defining what "no loss rises" means | mission G4, R-7 |
| Authority interface | Core: the interface and the role check (LB11). Outside: the adapters (OB4) | F-B36: the base checks the credential through a typed drop-in interface and keeps no identities; the stand-in file and the real authority are bindings | mission G9, R-16 |
| AICC block | Core (LB5) | The second of the two blocks (F-B9) | mission G2, R-3 |
| Case | Core (LB7) | Many cases at once, each with its position, are the base's function (F-B10); a case is first-class and has no counterpart at M3 (CN-38's scope values move to the domain) | mission R-3, R-14 |
| Authority per kind of fact | Core: the check (LB2) and the declaration slot (LB12). Content: the class's domain ontology | LR-2, LR-3: only the base can refuse none or two | mission R-6 |
| Event envelope | Core (LB10) | Section 3.1, CN-57 | mission R-9 |
| Operations interface | Core (LB13) | Mission R-2 makes the command line an adapter over the same interface as the MCP server, so one protocol-free interface must exist, and only the core can state it for every surface; it is a set of operations, not a server | mission R-2, G6, R-4; F-B21, F-B39 |
| MCP server | Outside (OB5), over the core's operations interface (LB13) | The core states what an instance does and offers it as LB13; it needs no protocol to do so (LR-7). Whether the core needs the MCP SDK is U4's (`trade-studies/mcp-image.md`, U4; mission R-12). The logical need found here is none: no function of F-B1 to F-B38 needs a protocol library. The dependency verdict is U4's and may differ for a physical reason this file does not see | mission R-2, R-12, G6; F-B4, F-B39 |

### 3.3 The audit's other rows, by destination

The 18 kept rows are the core's mechanism already and the audit sizes them. The 35 moved-out rows keep their destinations (a part, a coupling policy, a representation package, the surface, or an example) except where section 4 re-decides them; the 10 removed rows stay removed. No kept row is re-opened here except under direction 57's test, which they pass as mechanism (assembly, the pipeline, refusals, the no-coupling default, mechanism apart from policy); their size is phase 3's.

### 3.4 The default log store (CN-58; WP13 default 5)

**Decision: outside the core.** The mission's defaults describe the default store as local append-only files, partitioned by date and case, standard library only, and ask WP13 whether it sits in the core (the 17:04 record). Under the block test:

- **What the core needs.** Writing every event through a store interface (F-B32), refusing any rewrite (the base issues no update or delete), computing the envelope and its hash (LB10), and keeping working state flat (F-B33). RS4 shows the interface can be stated without an implementation: append, read by case and time range, verify, list partitions, declare and apply retention, refuse rewrite or delete outside retention. That is LB10.
- **What it does not need.** An implementation. The format, the hash chain, the layout and the single-writer rule are physical choices that RS4 leaves to D-2's logging-form study and phase 3 (D-4); the mission puts the log stores outside byoo (Intent: "the logs themselves live outside byoo"). A store behind the interface swaps on its own (F-B3).
- **Where it goes.** A small stdlib-only log-store package beside the core (OB3), shipped with the surface so that an instance logs out of the box. It adds no dependency to the core and, by mission R-12, is reported beside the core's count, not in it.
- **What this costs.** The core alone does not log to disk; the core's own contract tests use a test stand-in behind the interface, and the examples use the package. The cost is one more package in the repository, small by RS4's probe (standard library only). How much of this store is built for the product is the cut's (U6, OD1, third part): this verdict says only where it sits.
- **What would reopen it.** A finding in the logging-form study that the invariants (append-only, hashing, partitioning) cannot be held by the interface and need the store's code in the base.

## 4. Re-decisions carried into WP13

Under directions 55 to 57, judged by "outside the core unless needed there". These are recorded here, not in the audit (WP13 default 4). Direction 56 dropped SCAT preservation from mission R-11 and D-9; direction 57 asks for the smallest core.

### 4.1 G-4: SCAT preservation dropped

Question: does each verdict stand on its other grounds, and is the planned restatement for SCAT still needed? For all five the answer to the second is **no**: mission R-11 no longer requires SCAT's behaviour kept, so none of the planned restatements is made.

| Row | Verdict | Reason |
|---|---|---|
| CN-21 Exemption | Removed, stands | Lifecycles re-enter stages and AICC loops repeat (mission R-3), so a rewrite inside a step is an ordinary admissible action. The restatement of SCAT's one exemption as an admissible action is not needed |
| CN-28 Permission rules | Moved out to the role–process coupling, stands; stage and status keys dropped | Mission R-16 and R-4 require the role check and the process check independent, neither reading the other's inputs, so a rule keyed by stage or status has no place. The action split planned for SCAT's two rules is not needed |
| CN-41 SCAT-shaped rule vocabulary | Moved out, stands; narrowed | The vocabulary describes how rules sit over RDF: it belongs to the RDF package (mission R-2) and only if a class needs it. Its SCAT half has a home only if the cut builds a SCAT example; otherwise it stays in `packages/scat-tools/` as history |
| CN-51 Atomic apply | Moved out, stands | Mission R-6: a write lands through the authoritative system's affordance and declares what a refused confirm leaves (deferred, staged or compensated); a whole-state replace in the base cannot promise that. SCAT's local all-or-nothing adapter and the tests relying on it are not planned for |
| CN-60 Status history, fork rule | Moved out of the base, stands; destination narrowed to an example only if one is built | The mission's logs are partitioned and append-only and state lives in its authoritative system, so the fork rule has no use in the core; no example is planned that needs it |

### 4.2 G-5: D-9 dropped; examples only where the product needs them

| Row | Verdict | Reason |
|---|---|---|
| CN-75 User-testing method | Removed from the mission; outside the core in any case | Its home was D-9, which direction 56 dropped. The records stay as the first mission's history; mission R-14's guides-as-tests are the guides' (D-8), not the method's |
| CN-40 Page, vault, telling | Outside the core; no destination unless a SCAT or vault example is built | They are that domain's own terms. If no such example is built, they stay in `packages/scat-tools/` as history, which `AGENTS.md` keeps while its tests read them |
| CN-41 | As in 4.1 | |
| CN-60 | As in 4.1 | |
| CN-74 Example entries and worked cases | Moved out to example classes, stands; which are built is the cut's | The core carries nothing of any entry. F-C16 asks for examples that serve as fixtures and demonstrations, drawn from existing processes and domains where the product needs them (G7); the catalogue's outlines and the pattern examples (OB-CAIE, DEER) are candidates, chosen in U6 and WP14's fit check |

**Answer to the question.** If no SCAT or vault example class is built, their content goes nowhere new: it stays where it is, outside the core, as history; the core's contracts carry no trace of it, and the core is not the poorer for it (F-B40).

### 4.3 G-6: the place of blocks

Every block row is placed in section 3.1. The scope names these first, with CN-66, CN-34 and CN-58:

| Row | Verdict | Reason |
|---|---|---|
| CN-65 Bounded text | Outside (the surface); the rule LR-6 replaces the block | Section 3.1 |
| CN-67 Kind readers | Core, folded into assembly: one typing at the boundary | Section 3.1. The audit's open call ("remove, type once at the boundary, or keep") is answered: type once |
| CN-68 Canonical copy | Core, folded into the pipeline's intake: one copy of plain values | Section 3.1. The 377-line machinery is not kept |
| CN-66 Producer registry | Removed, stands | It was scaffolding for a test over CN-65; with CN-65 outside the core and LR-6 in place there is nothing for it to drive |
| CN-34 Rule registry and runner | Outside (OB1) | Section 3.1 |
| CN-58 Default store | Outside the core, in a log-store package beside it | Section 3.4 |

**CN-14 and the per-record status** (left open by the audit for WP13). No per-record status survives in the base. The process's state is a case's stage, step and step status (LR-5); a status that a domain system holds (a page's draft or done, a document's state) is an observed fact, read through a named condition by the process–domain coupling (F-B13, F-B16) and never process state. This resolves the strain `pairing-scat` shows (status as a page field) in the base's terms; the catalogue fit check is WP14's.

### 4.4 G-7: the process-entry table of mission R-12

A recommendation for phase 7's one change to `scripts/count_core.py`, which keeps its table of process modules in one place; no script is changed here.

| Entry (M3 lines) | Counterpart? | Recommendation |
|---|---|---|
| Agentic (258) | Yes, if the agentic-glossary outline is built as an example class, as a pattern the product shows | Keep in the comparison |
| Light (255) | Yes, if the ANT outline is built as an example class | Keep in the comparison |
| Heavy (358, the SCAT process) | None unless a SCAT example is built; direction 56 no longer requires it | Take it out of the comparison; keep it reported as the M3 baseline so the figure is not lost |

Mission R-12 already reads "where one exists"; the recommendation is that the script's one table carry, for each entry, whether it has a counterpart, and compare only those that do. Which examples exist is U6's cut; this table moves with it.

## 5. The core package: boundary and layout

### 5.1 Boundary

The core is LB1 to LB13 and nothing else. Anything that holds a representation, a protocol, a store, a rule engine, a class or an example is outside (OB1 to OB6). In particular:

| Question | Logical answer | Source |
|---|---|---|
| Representation libraries in the core | None. The core imports the library of no representation and no surface | F-B4; mission R-2 |
| Core runtime dependencies | The logical need is none beyond the language's standard library. At M3 the core had two (`pyshacl`, `rdflib`), both the RDF representation's; RS2 finds SQLite costs none (standard library) and MongoDB two (PyMongo, `dnspython`), both outside the core. A dependency the physical design finds the core needs (phase 3) must keep the count at or below M3's two and add no new one but the MCP SDK where D-2 finds it needed; this file finds no such need | RS2; mission R-12 |
| The MCP SDK | No logical need (section 3.2); U4's verdict | mission R-12; RS5 |
| Files outside the core | The default log store (OB3), the representations (OB1), the surface (OB5), classes and examples (OB6). All are reported beside the core's count, as mission R-12 says | mission R-12, G8 |
| Contract suite | Sits with the core's tests; runs on the examples as fixtures | F-C16; mission R-11 |

### 5.2 Layout, as far as the logical architecture fixes it

`spdg-check.md` finds the layout met and five of its criteria otherwise open; its fixes stay phase 4's. The logical architecture fixes one thing the checks depend on, which `spdg-check.md` makes the first of its ordered gaps (GAP-2): **what the public API is.**

| Public API (the contracts a class author and an adapter writer meet) | Private (block internals) |
|---|---|
| The declaration vocabulary (LB1), assembly and its entry (LB2), the typed refusals and findings (LB3), the four binding interfaces (LB9 oracle, LB10 store, LB11 authority, LB12 domain), the two blocks' declaration forms (LB4, LB5), the strengths (LB6), and the operations interface (LB13) | The evaluator, the pipeline's stages, the case's bookkeeping, the intake's copy, the improvement rules' arithmetic |

A `src` layout with a public API apart from private modules and NumPy-style docstrings on the public set (mission R-15) are then achievable by phase 4 from this partition; the fixes GAP-1 to GAP-9 (metadata, docstrings, lint, documentation build, type checking) are physical and phase 4's. The packages beside the core (OB1, OB3, OB5) follow the same layout; whether R-15 reaches them is the question `spdg-check.md` leaves to the scope and phase 4. Package names are D-5's (direction 55).

## 6. Trace tables

### 6.1 Mission requirements

| ID | Served by (or not bearing, with the reason) |
|---|---|
| R-1 | LB2 (assembly refuses an inconsistent class, naming part or coupling and fault); LB12 and LB13 (an instance is readable; a declared write to another system) |
| R-2 | The core boundary (section 5.1); LB13 (LR-7: the command line and MCP are adapters over one interface); OB5; the image definition, an OB5 item |
| R-3 | LB4, LB5, LB7 (re-entry, repeating loops, many cases) |
| R-4 | LB6 and LB8 (admissibility from stage, step, observed state, affordance, estimate); LB11 (the role check, separate); LB13 (the operator's view across cases) |
| R-5 | LB3 (the closed set of typed refusals and findings); LB6 (strengths: warnings never block); LR-6 |
| R-6 | LB12 and LR-1 to LR-3 (one authority per kind, none or two refused; source and time on observations; outside change noticed; refused-confirm outcome declared); LB8 (stale test, declared moves only) |
| R-7 | LB9 (oracle interface, per-trial estimate, rules, version); LB2 (a malformed oracle refused at assembly); LB1 (versions) |
| R-8 | LB10 (kinds of event distinguished by provenance, attribution); LB6 (declared deviation, always logged) |
| R-9 | LB10 (envelope, store interface, append-only, flat working state); LB2 (a logging policy names the process and domain only through its couplings); OB3 (the stores) |
| R-10 | Does not bear on the core's blocks beyond LB13 offering the declarations to read; rendering the procedure is OB5's, from the declarations alone (F-C13) |
| R-11 | OB6 (examples as fixtures); the core's contract suite (section 5.1). Pattern examples add nothing to the core (F-C16) |
| R-12 | Sections 3 and 5.1: the 20 block rows placed (13 core, 7 outside), the dependency count, the log store outside (3.4), the process-entry table (4.4) |
| R-13 | Does not bear on the logical blocks. "No change to `src/byoo` before detailed design" is a process rule; this file is records only. The catalogue fit check is WP14's (F-C17) |
| R-14 | LB7 and LB2 (two instances of one class, separate state, cases, logs); OB6 (a class outside the repository, written against the public API of section 5.2); OB5 (the guides run through the command and MCP) |
| R-15 | Section 5.2 fixes the public API partition; layout, metadata, docstrings and the documentation build are physical and phase 4's (`spdg-check.md`) |
| R-16 | LB11 (the role check and authority interface, no identities held); LB8 (the role check and the process check run separately); LB3 (the three role and authority refusals) |
| R-17 | LB2 (parts refer to nothing; couplings refer only to parts; one evaluator for all six; an undeclared coupling refused); section 1.3; the four bindings of section 1.2, each swapping on its own |

### 6.2 Mission goals

| Goal | Served by |
|---|---|
| G1 | LB1, LB2, LB3; the four binding interfaces; LR-7 |
| G2 | LB4, LB5, LB6, LB8 |
| G3 | LB12; LR-1 to LR-4 |
| G4 | LB9 |
| G5 | LB10; OB3; section 3.4 |
| G6 | LB13; OB5 |
| G7 | OB6 |
| G8 | Sections 3 and 5; direction 57 |
| G9 | LB11; OB4 |

### 6.3 Directions 55 to 57

| Direction | Where it bears |
|---|---|
| 55 (the name dropped; a minimum viable product) | The frame; the first mission's surface is not named and OB5 carries no name (D-5's); the product is an MCP server per class through LB13 |
| 56 (Mission 2 supersedes Mission 1) | Section 4: the five SCAT restatements are not made; CN-75 removed; the heavy entry out of the comparison; no audit verdict is a constraint, each is re-judged in section 3 |
| 57 (a small core; examples that do double duty) | Section 3: seven of twenty block rows placed outside, seven of the thirteen kept folded into another block's rule, one minimal; the log store outside (3.4); examples as fixtures (OB6) |

## 7. Open points, named and not filled

| Point | Where it goes |
|---|---|
| Whether one lifecycle may nest inside a step of another (LR-5) | Answered by `trade-studies/blocks-and-metrics.md`, Recommendation (A1: no nesting; nested procedures are two classes) |
| The MCP SDK's place and line, and per-instance process or multi-class server | Answered by `trade-studies/mcp-image.md`, Recommendation (SDK in the surface, never the core; one process per instance; the line is D-4's) |
| The logging form: envelope fields, hash chain or none, what the store interface must cover beyond RS4's list | Answered by `trade-studies/logging-form.md`, Alternatives and Recommendation |
| The domain interface across four representations, and any runner several share (CN-34) | The interface is answered by `trade-studies/domain-interface.md`, Recommendation (D1); whether representations share a runner stays open (the study does not treat it; CN-34 is outside the core, section 3.1) |
| The order of checks in LB8 and each part's binding at instance level | Answered by `coupling-analysis.md`, sections 4 and 3 |
| Where a case's position lives and how it survives a restart: the base must not assume the full state persisted (F-B28), and no record yet says whether positions are rebuilt from the log (RS4's read by case and time range) or held in working state | WP14 and phase 3 |
| Whether the pipeline's judge refuses only findings introduced by an action (CN-50's closure idea), a behaviour not required by a mission requirement | WP14 |
| A deviation with an expiry (a time condition beyond mission R-8) | WP14, with the catalogue fit check |
| Which examples are built, and how much of the log store | U6 (the cut) |
