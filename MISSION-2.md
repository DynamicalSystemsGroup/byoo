# Mission 2: byoo as a machine-mediated standard operating procedure

| | |
|---|---|
| **Status** | **Approved** by the chief engineer, verbally, 25 Dec 2026, 13:44 (`work-packages/MISSION-2-decisions.md`). The approval covered this scope with its defaults, `MISSION-2-primer.md` (theory), `MISSION-2-prior-art.md` (sources and earlier attempts) and `work-packages/MISSION-2-breakdown.md` (phases 0 to 3; phase 3 refined after the architecture review). **Closed at phase 3** by A-14, approved 27 Dec 2026, 16:27. |
| **Supervisor (accountable)** | mzargham |
| **Records** | Approval: verbal, quoted with the time in `work-packages/MISSION-2-decisions.md`. Acceptance: his acceptance of WP14d and WP15 and of A-14, with M5's merge in place of the phase-7 PR (A-14) |
| **Home** | `DynamicalSystemsGroup/byoo` (public), from `main` after M4 |
| **Inputs** | The chief engineer's directions (`notes/inputs/next-mission-directions.md`); the first mission and its records |

## Intent

byoo turns a standard operating procedure (SOP) into a service that helps the people and agents who carry it out. It works at three levels:

- **byoo**, the abstract base class: the mechanism, with no policy.
- **A concrete class**: byoo equipped with five parts, joined by coupling policies.
  - A **domain ontology**: the state space, a model of the world whose facts live in systems byoo does not own.
  - A **process ontology**: lifecycle and AICC state machines that decide which actions are admissible in each state, with normative guidance. The check may also read any case's positions and, under a declared C-K4 condition read, the measured loss values (A-5; OD3, 10:23; 12:29; DEP-6).
  - A **metric vector**: losses that stand in for command's goals in the real world. It is optional (A-4).
  - Only the domain and process ontologies are required. Every other part and coupling may be null, and only an ill-formed class is refused (A-4; 10:43; 12:09; DEP-3, DEP-7, DEP-17).
  - A **logging policy**: what triggers a log, what is logged when the trigger fires, how and where. The logs themselves live outside byoo. It may be null, and a class without one states no triggers (A-9).
  - A **role policy**: the roles, and how the upstream identity and role authority's claims or groups map onto them: core role-based access control, orthogonal to the process ontology's state-based admissibility (G9). Its check reads the actor's roles and the case's stage (stage-named grants), and the two checks stay independent and commute (A-2; OD1, 10:21; DEP-10). Which role may take which action, at which stage, is its role–process coupling, which is optional: an empty role policy gives every verified actor the one role none (A-3; OD2, 10:23; DEP-4). The role policy may be null (A-9).
  - **Coupling policies**: six declarations, each joining two parts that must meet, so that no part refers to another (figure below; `notes/mission-2/architecture/coupling-hypothesis.md`).
- **A deployed instance**: a running MCP server of one class, embedded in one action situation. It is a data product that operators use to read the situation and coordinate. A class can have any number of instances.

The repository defines the base class, carries a few example classes, and shows how to write, instantiate and use one's own: bring your own ontology.

Mission 2 aims at a minimum viable product: one the chief engineer can use to instantiate MCP servers that serve as executable SOPs. What the first mission delivered is its starting point, not a constraint on its names or shape.

![The three levels: the abstract byoo base; a concrete class with its five parts; a deployed instance, a working MCP server in an action situation with operators and systems.](docs/images/abstraction-levels.svg)

![A concrete class's dependency structure: five independent parts joined by six coupling policies, all in the base's vocabulary.](docs/images/dependency-structure.svg)

An instance's action situation is its part of a wider **action arena**. The arena holds machine systems, which the instance reads, writes and calls through declared affordances, and the real world. The instance reaches the real world only through sensors and actuators or through operators' reports.

**Operators**, people and agents, are the primary beneficiaries. Together they use the instance to run the control loop that regulates the real world, and byoo's job is to make the right way the easy way. Two parties stay in the background:

- **Command** sets the goals, the SOPs and the authorities, and rescopes the metrics as real-world outcomes come in.
- **The custodian** provides and secures the systems everything runs on.

The primer gives the theory: the SOP is a protocol in the sense of *Protocols and Institutions*, meant to hold the metrics within a small error ball around zero.

![A byoo instance in its action arena: operators coordinate through its MCP server; machine systems on the left; sensors, actuators and the real world on the right; command and the custodian in the background.](docs/images/action-arena.svg)

DSG has built this pattern many times, each time bespoke; the prior-art index catalogues sixteen. Those systems were hard to read, learn and use, above all for operators. The first mission built a working base, but on RDF only, with a flat stage machine and more concepts than the idea needs. This mission refactors byoo to the idea and keeps it thin, aiming at a minimum viable product; it supersedes the first mission.

## Stakeholders

| Stakeholder | Stake | Needs |
|---|---|---|
| **Operators** (primary) | Carry out the procedure and produce its real-world outcomes | To see what is theirs to do across every running case, act where they already work, deviate with a recorded reason, and spend less effort than without byoo |
| **Command** (background) | Sets goals as metrics, provides SOPs, grants authorities; rescopes the metrics from outcomes | Declarations byoo enforces (the mandate: goals, authorities and losses); the unit's rolled-up outcomes against its goals (losses against tolerance, convergence, stability), seen at arm's length; a record it can trust (A-10) |
| **Custodian** (background) | Provides and secures the runtime, servers and log stores (DSG's governed-compute practice; prior-art index) | byoo to run on its systems through declared affordances and administer nothing; logs it can plan for |
| **Class authors** | Write an organisation's SOP as a concrete class | No byoo code beyond their oracles; a class that reads back as the SOP |
| **DSG** | Owns many bespoke systems of this kind | One thin tool to build them on |
| **The chief engineer** | Product owner | A package he can use, not an overbuilt one |

## What success looks like

An operator sees, across all running cases, what is theirs to do, what they may do and why, and how each action would move the metrics. They do it with less effort than before, and the record is one command can trust. Command judges, from outside the unit, whether its outcomes converge on the goals it set (A-10). An author writes a concrete class from a written SOP without changing byoo, and runs two instances of it side by side. The examples run on the new base with nothing added to its core. Each catalogued system is outlined as a concrete class, and byoo is smaller than at M3.

## Scope at a glance

| In scope | Out of scope |
|---|---|
| The base and the contracts for the five parts and their coupling policies | The arena's systems (git, Flexo MMS, databases, files), their administration, and the tools an instance calls |
| Mediation through the MCP server: admissible actions and guidance; MUST and MUST NOT refused; SHOULD and SHOULD NOT warned; writes through declared affordances; sensors read and actuators driven; outside change noticed | The real world, the sensors and actuators themselves, and operators' actions in the world (byoo records their reports) |
| Logging what the policy says, to the stores it names | The log stores, and analysis of the logs |
| Each concrete class served as an MCP server with a command line; its container image definition and local build | Hardware, registries, production deployment, hosting, security, and identity and role authorities: the custodian's |
| A minimal role policy (core role-based access control); checking credentials and role assignments with an upstream identity and role authority through a drop-in interface | A richer identity and role policy: hierarchies, constraints, attributes, delegation (future scope) |
| A few example classes, the guides, the rendered procedure | Organisations' own SOPs, which supply test cases; goals, policy and authorities, which are command's; writing oracles |
| | Future scope: glossary views of a domain (upstream) and reporting to other data products (downstream; `notes/directions/views-and-reporting.md`). Also out: being a mission twin (byoo could be its SOP part) |

## Goals

- **G1. Five loosely coupled parts behind contracts.** The contracts assume no representation and no surface. No part refers to another; where two must meet, a coupling policy joins them by name; each part that binds outside does so through its own drop-in interface; one part changes or swaps without touching another. Errors are typed, so that a conformance finding is never mistaken for a bug.
- **G2. Procedures from two loopy blocks.** Lifecycles, with AICC loops inside stages, run many cases at once.
  - Two checks are evaluated separately, and both must permit: the process's, by stage, step, observed state, affordance and, where required, the estimated change in the metrics; and the role policy's, by the actor's roles and the case's stage (G9; A-2). The process's check may also read any case's positions and, under a declared C-K4 condition read, the measured loss values (A-5).
  - MUST and MUST NOT are guards, and a violation is refused.
  - SHOULD and SHOULD NOT raise warnings.
  - MAY and MAY NOT are guidance.
- **G3. A domain over systems byoo does not own.** Each kind of fact has one authoritative system. Outside change is noticed and never overwritten. Facts move between systems only by declared actions. Another system can read an instance's state.
- **G4. The metric vector.** The metrics are surrogates for command's goals, held in a versioned declaration that command may rescope. Oracles are typed and drop in. The process estimates each action's effect and requires elementwise or directional improvement, or lets the metrics only inform. The loss is measured by an on-demand action that writes $y$ to byoo's state, and the process may require it; the estimate is held apart from the measurement and writes nothing (A-6; OD4, 10:26, 10:27; DEP-8). The aim is a declared tolerance around zero.
- **G5. The logging policy.** Each class that has a logging policy (A-9) states what triggers a log and what is logged when it fires, through its process–logging and domain–logging couplings, over the events those ontologies define and the base's own, and byoo logs exactly that, outside the instance, by established big-data practice. The full state is never assumed to be persisted.
- **G6. The operator first.** Each class renders as a readable procedure, and each operator gets a view of their own work. Each instance serves MCP and a command line. Guides cover the whole path, from writing a class to using an instance.
- **G7. Examples that test and teach.** A few instantiable example classes, each doing double duty: a test fixture for the base, and a demonstration of how to use byoo:
  - examples drawn from the existing processes and domains where the product needs them, over RDF, SysML v2, SQLite and MongoDB (OD-2);
  - the OB-CAIE and DEER patterns.

  The catalogue is outlined.
- **G8. Simpler and documented.** The core `byoo` package is as small and simple as it can be made (direction 57): smaller, clearer and leaner in dependencies than at M3, with everything else in the parts' adapters and representation packages, the examples or a separate surface package (named in D-5). Laid out and documented to scientific Python practice, so that standard tools generate the reference documentation from the code.
- **G9. Who may do what, kept minimal.** Identities and role assignments come from an upstream identity and role authority, consulted like an oracle; byoo owns neither. Through a typed, drop-in interface, byoo checks the actor's credential and binds the verified identity to roles. The role policy is core role-based access control; a richer identity and role policy is future scope.

## Non-goals

- Changing ontologies, metrics or authorities through byoo as governed actions; the versions in force are recorded *(default)*.
- A third building block, a workflow engine or a tradespace adapter *(default)*.
- Persisting or rebuilding the full state; a data platform for the logs *(default)*.
- Enforcing use, administering the systems byoo touches, or a synchronisation engine.
- Rebuilding the catalogued systems here; surfaces beyond MCP and the command line *(default)*.
- Publishing the documentation site (#32; the documentation builds locally), the PyPI release (#31), a hosted service (#34), a graphical interface, performance work.

## How the work is organised

The chief engineer is product owner; the ACE is product management, holding package scopes and acceptance under his mandate and opening milestone PRs *(default)*; a PM session, replaced at each phase boundary or when its context grows, runs delivery; specialised performer agents do the units. `ORG.md` holds the detail.

Every package has an explicit scope, approved before work and reviewed against after, per the supervisor's skills (`work-packages/README.md`). Work is test first and in small units. State lives in files: scopes, decisions, the driver log, the board and `work-packages/INDEX.md`.

## High-level plan

Research, then architecture and interface contracts, then detailed design, all before refactoring. The architecture phase pins down the functional and logical architecture and the interfaces between parts, in the sense of `notes/architecture-practice.md`; detailed design then works inside those contracts, choosing the physical design. Phases 0 to 3 are in the breakdown (phase 3 refined after the architecture review); phases 4 to 7 are broken down after the detailed design.

| Phase | Work | Output | Gate |
|---|---|---|---|
| 0. Close Mission 1 | Land the parked units and the `byoo` command; accept TQ1; WP6b-2 (accepted on tests, carried by M4); the scat-tools licence (PC-30) to him; check the front doors against M4 (WP9b) | M4; D-11 | His merge of M4 |
| 1. Research | Flexo MMS and SysML v2; SQLite and MongoDB; oracle interfaces; role-based access control and the identity and role authority; large event logs; MCP servers and images; the fit with DSG's mission-twin work; the concept audit; the catalogue outlined as classes | D-1 | ACE |
| 2. Architecture and interface contracts | Functional and logical architecture; architecture trade studies; the interface contracts | D-2, D-3 | **His architecture review**; M5 |
| 3. Detailed design | Physical design inside the contracts; component trade studies; throwaway prototypes | D-4 | ACE *(default)* |
| 4. Core | Contracts as code; base refactored and documented; the contract suite green on the examples | D-5 | Moved to Mission 3 (A-14) |
| 5. Representations and examples | Representations; examples (G7); pattern examples | D-6, D-7 | Moved to Mission 3 (A-14) |
| 6. Operator surface | Operator's view, rendered procedure, guides | D-8 | Moved to Mission 3 (A-14) |
| 7. Close | Simplicity record; README to the delivered state; fresh acceptance review | D-10, D-11 | Moved to Mission 3 (A-14) |

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Research record**: what byoo takes from each question, with sources; the concept audit (each concept of today's base kept, made a block, moved out or removed, with its reason); the catalogue outlined as classes | G1 to G9 |
| D-2 | **Architecture record**: the functional architecture (what the base, a class and an instance must do and refuse); the logical architecture (the parts, blocks and their relations across the three levels); the architecture trade studies: declaring the blocks and the metric vector, the domain interface across four representations, oracles, the logging policy's form, `gds-core`, MCP and image packaging; the role policy against role-based access control standards, and the identity and role authority interface; the **coupling analysis** of the five parts: at class level, which parts must meet and the coupling policy that joins each pair; at instance level, what each binds to outside and the order of the checks at action time | G1 to G6, G8, G9 |
| D-3 | **Interface contracts**: between the base and each part (domain, process, metric vector, logging policy, role policy) and each coupling policy (including what each stage and step may write) and between an instance and what lies outside it (systems through domain adapters, oracles, log stores and the event schema, the identity and role authority, the MCP surface); each with its invariants and version; every catalogue outline checked for fit | G1 to G6, G9 |
| D-4 | **Detailed design record**: each component's physical design inside the contracts; component trade studies (tools for SysML v2, SQLite and MongoDB; log formats and stores); the prototypes' findings | G1 to G9 |
| D-5 | **The refactored base**, implementing D-3's contracts as code and serving each class as an MCP server with a command line and an image definition | G1 to G6, G8, G9 |
| D-6 | **Four representations** (RDF, SysML v2, SQLite, MongoDB), each with an example, and one example spanning systems | G3, G7 |
| D-7 | **Example classes**: drawn from the existing processes and domains where the product needs them, and OB-CAIE and DEER; each a test fixture and a demonstration | G7 |
| D-8 | **Operator surface and documentation**: the operator's view; the rendered procedure; guides from writing a class to instantiating it (twice) and using it; the documentation source with its generated API reference | G6, G8 |
| D-9 | *Dropped* (direction 56): WP6e and the rest of WP7, moved here by OD-1, are superseded | — |
| D-10 | **Simplicity record** (M3 against the end) and the decisions log | G8 |
| D-11 | **Front doors**: `AGENTS.md` and `README.md`, below | G6 |

**Front doors (D-11).** `AGENTS.md` for agents and `README.md` for users: short, current, pointing to these documents rather than repeating them.

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | A class is assembled from the five parts and their coupling policies (only the domain and process ontologies are required; the metric vector, the logging policy and the role policy, and every coupling, may be null, and the role policy may hold one role; A-4, A-9; 10:43; 12:09; DEP-3, DEP-7, DEP-17); only an ill-formed class is refused, naming the part or coupling and the fault; the domain declares what may change outside byoo, and adapters report it (A-8; 10:05 (Δ-18); DEP-2); another system can read an instance's state, and an instance can write to another system by a declared action | Contract tests; a test client reads an instance; a declared write to a second system |
| R-2 | The core imports no library of a representation or surface; each class is served as an MCP server, with the command line an adapter over the same interface, from a container image | An import-graph test; each example's image built and run locally |
| R-3 | Processes are built from the blocks; lifecycles re-enter stages, AICC loops repeat, no final state is required; many cases run at once | A test cycling each block; three cases at different stages |
| R-4 | The process's admissibility depends only on stage, step, observed state, affordance and, where required, the estimated change in V, and the role policy's only on the actor's roles and the case's stage (A-2); the process may also read any case's positions and, under a declared C-K4 condition read, the measured loss values (A-5); each action carries its guidance; an operator's view lists, across cases, the actions their role holds now | Tests varying each input alone; two roles |
| R-5 | Refusals are typed and distinct: conformance finding, not permitted (MUST or MUST NOT broken, including a write beyond the stage and step), not afforded, stale, improvement rule broken, malformed oracle output, code failure, and the role and authority refusals of R-16; SHOULD and SHOULD NOT give typed warnings that never block | A contract test per representation planting each; a SHOULD departure that lands with its warning |
| R-6 | Each kind of fact has one declared authority; observations carry source and time, derived facts their inputs; outside change, which the domain declares may occur and adapters report (A-8), is detected and never overwritten; facts move only by declared actions; no contract assumes a local store; each write declares what a refused confirm leaves (deferred, staged or compensated) | Assembly refuses none or two authorities; outside-change and refused-confirm tests per representation; an undeclared move refused; a remote store passes the contract suite |
| R-7 | Oracles that break the interface are refused at assembly, and outputs that are not finite, non-negative vectors of the declared length at run time; outside-pipeline oracles drop in unchanged; V is measured by an on-demand action that writes $y$ to byoo's state, and the process may require it; the estimate is computed when the process calls for it, per trial, held apart from the measurement and written nowhere (A-6); and the declared improvement rule applied; V is never summed unless declared; each loss has a tolerance it is reported against; the metric vector is versioned, a rescoped one needs no code change, and each computation names its version | Contract tests per malformed case; mixed effects under each rule; a loss inside and outside tolerance; a vector rescoped mid-run, with computations naming each version |
| R-8 | Logged events are attributed and distinguish what byoo landed, what it observed, what an operator reported doing in the world (with evidence) and deviations (allowed only where declared, to the named role, with a rationale, always logged); every landing is logged while the verbose mode is on or a rule names it, and with both off landings and deviations go unlogged and the systems' writes are the record; the measurement's event belongs to no case (A-7; 09:52; OD6, 10:47, 10:48; DEP-9, DEP-20) | One of each logged and read back; an undeclared deviation refused |
| R-9 | Each class's logging policy, where it has one (A-9), states its triggers (event kinds its process and domain ontologies define, and the base's own events such as refusals), what is logged when each fires (landings under the verbose mode or a rule that names them, per A-7), how and where, naming the process and domain only through its coupling policies; byoo logs exactly that, to those stores; events are append-only, immutable, schema-versioned, attributed by case, time and actor, content-hashed, partitioned by time and case, and written through a store interface; retention is declared; an instance's working state and response time do not grow with the logs | Two policies over one run log different things and nothing more; a long log keeps size and latency flat; a rewrite refused; partitions and retention checked |
| R-10 | Each class renders, from its declarations alone, a readable procedure: purpose, roles, stages and steps, checks, sign-offs, metrics, guidance | Each example's rendering, read by the chief engineer |
| R-11 | Each representation passes the shared contract suite and runs its example through MCP and the command line; each pattern example runs end to end with no code added to the core; the contract suite runs on the examples, and the guides teach with the same examples (G7) | The suites and end-to-end tests in CI; the guides' tests |
| R-12 | Simpler, measured (OD-3): fewer core lines than at M3 (14,998 in `src/byoo` at `5dc1b1a0`); no more core runtime dependencies than at M3, and no new one but the MCP SDK where D-2 finds the core needs it; each example's process entry shorter than its first-mission counterpart, where one exists (agentic 258, light 255, heavy 358) | A count script written in WP11 (`.py` lines under `src/byoo`; the entries' process modules) and the dependency lists, at M3 and at the end |
| R-13 | No change to `src/byoo` before the detailed design is accepted, except phase 0's units; after the architecture review, a change to an interface contract goes back to the chief engineer; hard-to-undo choices come from trade studies; every catalogued system is outlined as a class, and misfits are resolved in the contracts or declared out of scope | `git log` of `src/byoo` and of the contracts against the review records; D-1 to D-4 |
| R-14 | Bring your own: a user writes a class outside the repository with no change to byoo; any class runs as two instances side by side with separate state, cases and logs; the guides' path runs as written | A class in a temporary folder outside the repository; two instances of one example; the guides run as tests through the installed command and MCP |
| R-15 | The package follows the Scientific Python Development Guide: a src layout, metadata in `pyproject.toml`, and a public API kept apart from private modules; every public module, class, function and method has a NumPy-style docstring; the documentation, including an API reference generated from the docstrings, builds locally with a standard tool | A docstring lint (ruff's pydocstyle rules, NumPy convention) over the public API; a strict documentation build in CI |
| R-16 | The role policy permits an action when the role–process coupling, if declared (A-3), grants it to one of the actor's roles at the case's stage (A-2); with no coupling, every verified actor holds the one role none; it and the process's admissibility (R-4) are evaluated independently and commute, and the base permits an action only when both do; identities and role assignments come from a declared upstream authority through a typed, drop-in interface: byoo checks the actor's credential with it, binds the verified identity to roles, and keeps no identities or assignments of its own; refusals are typed apart: not permitted to the role, credential not verified, and authority unreachable (cannot be determined) | Tests varying role alone and state alone, each check run with the other stubbed; an action allowed by state and refused by role, and the reverse; one stub authority swapped for another with no code change; an invalid credential and an unreachable authority each refused with its own type; D-2 traces the terms to the standard |
| R-17 | No part refers to another; each pair of parts that must meet is joined by a coupling policy naming both, as D-2 declares; parts refer to nothing and couplings only to parts, which assembly checks; no part's code calls another's; a part, its outside binding (domain adapters, oracles, log stores, the authority) or a coupling policy can be swapped, revising only the coupling policies that name what changed | An assembly test refusing a part that names another, or an undeclared coupling; one swap test per part, the other parts unchanged; the coupling matrix in D-2 checked against the code by a test |

## Definitions

- **Good:** operators carry out procedures through byoo with less effort than without it; command trusts the record and sees, at arm's length, whether the unit's outcomes converge on its goals (A-10); each catalogued system could be rebuilt on byoo as a short class instead of a bespoke tool; byoo is smaller and clearer than before.
- **Good enough:** as restated by A-14: D-1 to D-4 complete, the architecture review passed, and the approved glossary in hand; the rest is superseded by Mission 3. (Before A-14: R-1 to R-17 met, D-1 to D-11 complete (D-9 dropped), the architecture review passed before detailed design, and the detailed design accepted before phase 4.)
- **Done:** good enough, no open item, and his acceptance by the record above.

## Agent's defaults

- His mandate of 20 Dec carries over: the ACE holds package scopes and acceptance, except the architecture review, which is his; the ACE accepts the detailed design; milestone PRs after phases 0 and 2 (M4 and M5); M6 and M7 are not used, and Mission 3 numbers on from M6 (A-14).
- Command and the custodian stand outside the process ontology: their acts arrive as versioned declarations and as systems with affordances; a process's actors are operators.
- Authority is declared per kind of fact; research may refine the grain.
- Oracles follow the data-science pipeline convention (a batch of states in, a row of losses per state out, with names) and need no pipeline library; one that cannot evaluate a state returns a typed "cannot be determined".
- R-12 counts the core only; the representation packages are reported beside it. The MCP SDK sits in the surface package (named in D-5) unless the architecture (D-2) finds the core needs it. The R-12 count script lives under `scripts/`.
- byoo provides each class's image definition and a local build; publishing images and the hardware are the custodian's.
- The default log store is local append-only files, partitioned by date and case, using only the standard library; other formats and remote stores come from D-4, outside the core.
- SQLite and MongoDB are tested against real local stores; `gds-core` is a test-time dependency of the executable specification and its battery, never a runtime one, and SysML v2 tools and `tradespace` may be used as tooling only (A-1; Δ-6, 10:18; 10:33; 10:34); other tools come from D-4.
- Example classes are synthetic and borrow structure only.
- The role policy is core role-based access control as NIST defines it (prior-art index), implemented directly or by a maintained library outside the core (R-12). The authority interface reuses existing standards, such as the authenticated subject under the MCP authorization specification, with roles from its claims or groups; for tests and local use a file stands in, as the first mission's bindings do. byoo authenticates no one by itself.
- The non-goals marked *(default)*.
- The documentation follows DSG's house style, as in `tradespace` and `knowledgecomplex`: MkDocs with the Material theme, mkdocstrings' Python handler reading NumPy-style docstrings, and strict builds; it is organised as tutorials, how-to guides, explanation and reference. `docs/` holds the documentation source; the first mission's build records move out of it where nothing reads them, and Mission 2's research and design records go under `notes/mission-2/`.

## Decisions

- **OD-1** (25 Dec, 09:51): the first mission closes without WP6e's runs; WP6e and the rest of WP7 moved here, later dropped (D-9).
- **OD-2** (25 Dec, 09:58): RDF, SysML v2, MongoDB and SQLite, all usable; stores may be remote; permissions by state and role; identity deferred, later refined by directions 48 and 49 (G9).
- **OD-3** (25 Dec, 09:58): a measured simplicity bar (R-12).
- **The command is `byoo`** (25 Dec, 08:54; `WP7-decisions.md`).
- **Mission 2 supersedes Mission 1** (25 Dec, 17:01; direction 56): the first mission's open items and behaviours bind nothing here. M4 closes it as delivered; after that, its code, tests and records are Mission 2's starting point, kept only where the product needs them.
- **No `byoo-surface`** (25 Dec, 16:59; direction 55): the first mission's name is not kept. The package, command, image, MCP server and settings Mission 2 delivers carry byoo's own names.
- **Approval** (25 Dec, 13:44): the scope, its defaults, the primer, the prior-art index and the breakdown; the freeze lifted.

## Amendment log

On 26 Dec 2026 at 21:21 the chief engineer accepted WP14c, which approved amendments A-1 to A-13 (`work-packages/WP14c-decisions.md`; the proposals are in `work-packages/WP14c-review.md`). The ACE applied them as a records unit. Each edit above cites its amendment.

- **A-1**: `gds-core` is a test-time dependency of the executable specification and its battery, never a runtime one; SysML v2 tools and `tradespace` are tooling only.
- **A-2**: the role check reads the actor's roles and the case's stage; the two checks stay independent and commute.
- **A-3**: the role–process coupling is optional; an empty role policy gives every verified actor the one role none.
- **A-4**: only the domain and process are required; every other part and coupling may be null; only an ill-formed class is refused.
- **A-5**: process admissibility may also read any case's positions and, under a declared C-K4 condition read, the measured loss values.
- **A-6**: the loss is measured by an on-demand action that writes $y$ to byoo's state; the estimate is held apart and writes nothing.
- **A-7**: landings are logged under the verbose mode or a named rule; with both off the systems' writes are the record; the measurement's event belongs to no case.
- **A-8**: the domain declares what may change outside byoo, and adapters report it.
- **A-9**: the logging and role policies may be null too; a class without a logging policy states no triggers (applied here to R-1, R-9, G5; the prior-art rule is in `MISSION-2-prior-art.md`).
- **A-10**: command's needs are the mandate in and the unit's rolled-up outcomes out, with a trusted record; success and Good gain the outward view.
- **A-11**: the primer's operator row: operators choose among the admissible actions, shown with each one's estimated effect (applied in `MISSION-2-primer.md`).
- **A-12**: the prior-art catalogue's metrics as losses (applied in `MISSION-2-prior-art.md`).
- **A-13**: "machines verify, humans validate" is a class's choice, not byoo's principle (applied in `MISSION-2-prior-art.md`).

### A-14, Mission 2 closes at phase 3 (approved 27 Dec 2026, 16:27, and applied)

Following his rulings of 27 Dec 2026 (`work-packages/MISSION-2-decisions.md`), proposed with Mission 3's draft and approved with it (`MISSION-3.md`):
- **Mission 2 closes at phase 3**, with what is on `main` (his merge of milestone M5, PR #36, `b19acf7a`). Phases 4 to 7 move to Mission 3, as do WP16 and WP17 and the closing plan's WP18 to WP21, which open it.
- **Good enough, restated:** D-1 to D-4 complete, the architecture review passed, and the approved glossary in hand. D-5 to D-8, D-10 and D-11, and R-1 to R-12 and R-14 to R-17, are superseded by Mission 3's deliverables and requirements; R-13 lapses, since Mission 3's pruning deletes `src/byoo`.
- **Acceptance, restated:** his acceptance of WP14d and WP15, and of this amendment. M5's merge stands in for the phase-7 PR.
- **Milestones:** Mission 2's M6 and M7 are not used; Mission 3 numbers on from M6.
- **When applied**, the status and records lines, the phase table, *Good enough* and the defaults' milestone line are edited to match, each citing A-14.
