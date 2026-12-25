# Mission 2: byoo as a machine-mediated standard operating procedure

| | |
|---|---|
| **Status** | DRAFT. One of three documents approved together, with the phase 0 to 2 breakdown (`work-packages/MISSION-2-breakdown.md`), before Mission 2 starts: this scope, `MISSION-2-primer.md` (the theory primer) and `MISSION-2-prior-art.md` (the prior-art index). Approved only by the recorded act below; nothing in this mission is executed before all are approved. |
| **Supervisor (accountable)** | mzargham |
| **Approval / acceptance record** | Approval: verbal, quoted verbatim with the time in `work-packages/MISSION-2-decisions.md`, as for the first mission. Acceptance: the chief engineer's merge of the phase-6 milestone PR, quoted there |
| **Home** | `DynamicalSystemsGroup/byoo` (public); starts from `main` after phase 0's milestone (M4) |
| **Inputs** | `notes/inputs/next-mission-directions.md` (the chief engineer's words, 1 to 41); the first mission and its records. The theory is in the primer; sources and DSG's earlier attempts are in the prior-art index |

## Intent

An organisation runs on standard operating procedures, and its people and agents enact them in an **action arena**: a theatre of machine systems they read from, write to and call tools on, and the real world where outcomes happen. Operators act on the world and report to the byoo instance; machines reach it only through sensors and actuators, which the instance reads and drives through its MCP server. byoo is to make a procedure **machine-mediated**: written as a concrete byoo class whose instances help one or more actors adhere to it within that arena, not only a text that describes it. The procedure is a protocol in the sense of *Protocols and Institutions*, provided to drive the system into a small error ball around zero in the space of its conditioned measures. Each concrete byoo class is instantiated as a working **MCP server**. Its purpose is to make the right way the easy way for operators, the primary beneficiaries, who use it collectively to coordinate the control loop that regulates the real world; command (objectives, authorities and the SOPs themselves) and the custodian (providing and securing the system) are in the background.

![A byoo instance in its action arena: operators, the primary beneficiaries, use its MCP server to coordinate the control loop that regulates the real world; machine systems on the left, sensors, actuators and the real world on the right; command and the custodian in the background.](docs/images/action-arena.svg)

byoo has three levels of abstraction (primer §4): **byoo** itself, the abstract base for a family of MCP servers that serve the SOP role within an organisation; a **concrete byoo class**, the base equipped with four parts; and an **instance**, a working MCP server embedded in a concrete action situation, a data product that operators use to interpret the situation and coordinate in furtherance of the goals. In machine-learning terms, byoo is an abstract family, each concrete class a concrete family, and each instance a data product in production; a concrete class may be instantiated any number of times. byoo is bring your own ontology: it defines the abstract pattern, makes it easy to define concrete classes, and makes it easy to instantiate them and use the services in real life. The repository carries a few example classes, which anyone can instantiate, but they are examples: users are expected to write their own. A concrete class's four parts are a **domain ontology** (the state space, whose facts live in systems byoo does not own), a **process ontology** (the protocol, built from two loopy blocks, lifecycle and AICC), a **metric vector** (losses to drive towards zero, possibly none: surrogates for command's goals in the real world, which command has the authority to rescope) and a **logging policy** (what to log, when, where and how). The policy is part of the class; the logs are not: they live in stores outside it. The primer gives the theory behind them, *Protocols and Institutions* over generalised dynamical systems (primer §1–3), the three parties and how a written procedure maps onto a concrete class (§4); this mission makes it a tool, not a theory paper.

![The three levels: the abstract byoo base; a concrete byoo class, the base equipped with a domain ontology, a process ontology, a logging policy and a metric vector; and an instance, a working MCP server embedded in an action situation with operators and systems.](docs/images/abstraction-levels.svg)

DSG has built this pattern many times, each time bespoke, inside one application (the prior-art index, "Ad hoc instances of the pattern", catalogues sixteen). They struggled for lack of legibility, familiarity and ease of use, above all for the operators who had to work in them. The first mission built a working base, but on RDF only, with a flat stage machine and more concepts than the idea needs. This mission refactors byoo to the idea, keeps it thin, and makes each catalogued system expressible as a concrete byoo class. It comes before the documentation site (#32) and the PyPI release (#31).

## Stakeholders

| Stakeholder | Their stake | What they need from this mission |
|---|---|---|
| **Operators** (people and agents; the primary beneficiaries) | Produce the real-world outcomes the instance only represents, coordinating through its MCP server as one control loop | To see what is theirs to do across every running case, act where they already work, deviate with a recorded reason, and spend less effort than without byoo |
| **Command** (abstract, backgrounded) | Higher-level goal setting and policy making: sets the objectives, as measures, provides the SOPs and grants the authorities, informed by outcomes in the real world (an outer loop outside byoo); the measures are surrogates for its goals, and it has the authority to rescope them | Objectives and authorities written as declarations byoo carries out; a record it can trust |
| **Custodians** (abstract, backgrounded) | Provide and secure the software and its production deployment, including the MCP servers and the log stores; how DSG thinks about this level is its governed-compute work (prior-art index), expressly out of scope | byoo to run on the systems they provide, through declared affordances, administering nothing; logs whose size, partitioning and retention they can plan for |
| **Model authors** | Write an organisation's procedure as a concrete byoo class | To write a concrete class from a written procedure with no byoo code beyond their oracles, and to read it back as the procedure |
| **DSG** | Owns the catalogued systems and the applications to come | One thin tool to build them on, instead of another bespoke one |
| **The chief engineer** | Product owner and accountable supervisor | A package he can use, not an overbuilt one; problem-level questions only |

## What success looks like

An operator, working where they already work, sees what is theirs to do across every running case, what they may do and why, and how it would move command's measures; they do it with less effort than without byoo, and leave a record command can trust. Command's objectives and authorities are declarations; the custodian's systems stay authoritative; outside changes are noticed rather than overwritten; each concrete class reads as the procedure it is. The existing examples and two recurring DSG patterns run on the new base with nothing added to its core, every catalogued system has been outlined as a concrete byoo class, and byoo is smaller and clearer than at M3. The definitions of good, good enough and done below make this checkable.

## Scope at a glance

| In scope: byoo (the base, its concrete classes and their instances) | Out of scope: the arena around it |
|---|---|
| The four parts and their contracts: domain ontology (the world model), process ontology (state machines, admissibility, normative guidance), metric vector (typed oracle slots, estimates, improvement rules), logging policy | The machine systems of the arena (git, Flexo MMS, databases, files) and their administration |
| Mediation, all through the MCP server: showing admissible actions and guidance, refusing MUST and MUST NOT violations, warning on SHOULD and SHOULD NOT, landing writes through declared affordances, reading sensors and driving actuators, noticing outside change | The tools and heavier processes an instance calls (analyses, simulations, cloud) |
| Logging what the policy asserts, to the stores it names | The log stores themselves, and any analysis of the logs |
| Each concrete class served as an MCP server, with a command line over the same interface, packaged as a container image that runs locally or in the cloud | The runtime's hardware, cloud or local; image registries; production deployment, hosting and security (the custodian's); identity beyond a GitHub handle |
| Examples, guides and the rendered procedure | Goal setting, policy making and authorities (command's); authoring the oracles |
| | Views and reporting (future scope): a glossary view of the domain ontology, upstream, and reporting streams such as CA/CP that brief other data products, downstream |
| | The real world, the sensors and actuators that integrate systems with it, and the actions operators take in it (byoo records their reports); being a mission twin; enforcing its own use |

## Goals

- **G1. Four parts, behind contracts.** A concrete class is assembled from a domain ontology, a process ontology, a metric vector and a logging policy, behind contracts that assume no representation and no surface, with typed errors so that a conformance finding is never confused with a bug.
- **G2. Procedures from two loopy blocks.** Lifecycles and AICC loops (AICC inside lifecycle stages) express the procedure; it runs as many cases at once; admissibility depends on role, stage, step, observed state, affordances and, where required, the estimated change in the measures. Normative guidance comes in levels: MUST and MUST NOT are admissibility guards, whose violation is refused; SHOULD and SHOULD NOT produce warnings, never errors; MAY and MAY NOT are guidance.
- **G3. A domain over systems byoo does not own.** Each kind of fact has one authoritative system; byoo observes them, notices outside change and never overwrites it; moving facts between systems is itself a declared action.
- **G4. The metric vector.** Surrogates for command's goals in the real world, which command may rescope at any time: drop-in oracles, typed and computed when the process calls for them; each proposed action's effect is estimated; the process may require elementwise or directional improvement, or let the measures only inform; the aim is a small error ball around zero, declared as a tolerance, not zero held for ever.
- **G5. The logging policy.** Part of each concrete class, it says what to log, when, how and where, and byoo logs exactly that; the logs live in the declared stores, outside the instance, kept by established big-data practice (R-8, R-9).
- **G6. The operator first.** Each concrete class renders as a readable procedure; each operator sees what is theirs to do; each instance is a working MCP server, with a command line over the same interface, so operators work where they already work; guides show the whole path, from defining a concrete class to instantiating it and using the running service.
- **G7. Examples that test and teach.** A few example concrete classes, examples only, each instantiable by anyone: the existing processes and domains rebuilt; RDF, SysML v2, SQLite and MongoDB usable (OD-2); OB-CAIE and DEER as pattern examples; the catalogue outlined.
- **G8. Simpler.** Smaller, clearer and leaner in dependencies than at M3 (OD-3).

## Non-goals

- Owning or operating heavier processes (cloud, simulation, analysis): tools a concrete application calls. Authoring metric oracles.
- Enforcing that actors use byoo, administering the systems it touches, or a synchronisation engine.
- Identity: an actor is a GitHub handle; users bring their own credentials for other systems (OD-2).
- Changing ontologies, measures or authorities through byoo as governed actions; the versions an action ran under are recorded *(default)*.
- A third building block, a general workflow engine, or a tradespace adapter *(default)*.
- Persisting the full state, or rebuilding it from logs: the state lives in its authoritative systems.
- A data platform or query engine for the logs: analysis over them is a tool an application calls *(default)*.
- Being a mission twin: byoo could be one piece of a twin, its procedures, and is not the twin.
- Specific SOPs and the catalogued systems: out of scope for the byoo repository, but they provide its test cases and examples (outlined, or rebuilt as synthetic examples, never refactored here); domains beyond G7. Surfaces beyond the command line and MCP *(default)*.
- Views and reporting: a glossary view of the domain ontology (upstream) and reporting streams such as CA/CP (downstream) are future scope (`notes/directions/views-and-reporting.md`); the contracts keep both open (R-1).
- The documentation site (#32), the PyPI release (#31), a live hosted service (#34), a graphical interface, performance work.

## How the work is organised

A traditional organisation, staffed by agents and kept in `ORG.md`, which this mission keeps:

| Role | Who | Holds |
|---|---|---|
| Product owner | The chief engineer | The mission and its amendments; the design review; milestone acceptance, by merging to `main` |
| Product management | The ACE, the main session | His interface; package scopes and acceptance under his mandate *(default)*; calls logged in `work-packages/driver-log.md`; milestone PRs after phases 2, 4 and 6 *(default)* |
| Scrum master | A PM session, rotated for a fresh one at each phase boundary or when its context grows large | Delivery: units, worktrees, the merge gate into `dev`, the board, blockers |
| Performer agents | Specialised hires, fresh per unit, each bound to one brief and one set of files: researcher, trade analyst, ontology designer, developer, test engineer, writer, reviewer | The work in their brief; a fresh reviewer runs every check |

Everything is built in work packages, each with an explicit scope of work approved before execution and reviewed against it afterwards, per the supervisor's skills (work breakdown, scope of work, work execution, work acceptance; `work-packages/README.md`). Work is test first and in small units; state lives in files (scopes, decisions, the driver log, the board, `work-packages/INDEX.md`).

## High-level plan

Research and design come before any heavy refactoring. Phases 0 to 2 are broken down in `work-packages/MISSION-2-breakdown.md`, approved with this scope; phases 3 to 6 are broken down from the design gate's outputs.

| Phase | What happens | Output | Gate |
|---|---|---|---|
| 0. Close Mission 1; orient the repository | M3 is merged (25 Dec). The freeze is lifted; the six parked units land (WP9a in the breakdown: the harness, security and form-guard fixes, and WP6e-U6a, its review skeleton); the command is renamed `byoo`; the ACE accepts WP8 (TQ1); WP6b-2 waits on the chief engineer's own run of the agentic guide; the scat-tools licence (PC-30) is put to him; the front doors are rewritten for this mission | M4; D-11 | The chief engineer's merge of M4; he reads D-11 |
| 1. Research spikes | Read-only questions the primer and the index leave open: Flexo MMS and SysML v2 tooling, SQLite and MongoDB access, pipeline-style oracle interfaces, logging practice for large event logs (structured events, columnar and table formats, partitioning, compaction, retention), MCP server patterns and container packaging, the fit with DSG's mission-twin work | D-1 | ACE |
| 2. Design spikes | The concept audit of today's base; the catalogue outlined as concrete classes; trade studies for hard-to-undo choices; throwaway prototypes of cases, the operator's view, the rendered procedure, the metric vector and a logging policy on two or three catalogued systems; the contracts drafted | D-2, D-3 | **The chief engineer's design review**; milestone PR |
| 3. Contracts and core | The contracts written; the base refactored to them, behaviour preserved, SCAT's suite green | D-4, D-5 | ACE |
| 4. Representations and examples | The four representations; the existing examples rebuilt; the pattern examples, in parallel where files are disjoint | D-6, D-7 | ACE; milestone PR |
| 5. Operator surface | The operator's view, the rendered procedure, the guides; WP6e's runs and the rest of WP7 on the rebuilt examples | D-8, D-9 | ACE |
| 6. Close | The simplicity record; the README brought to the delivered state; the acceptance review in a fresh context | D-10, D-11 | The chief engineer's acceptance; milestone PR |

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Research record**: what byoo takes from each open question, with sources | G1 to G5, G7 |
| D-2 | **Design record**: the concept audit (each concept of today's base kept, made a block, moved out or removed, with its reason); the catalogue outlines; the prototypes' findings | G1 to G8 |
| D-3 | **Trade studies and draft contracts**: how the blocks and the metric vector are declared, the domain interface across the four representations, the oracle interface, how a logging policy is declared, the event schema and the stores, the relation to `gds-core`, the MCP server and image packaging, the tools for SysML v2, SQLite and MongoDB | G1 to G5, G8 |
| D-4 | **The contracts**: domain, process, metric vector, logging policy, and the drill-down by stage and step | G1 to G5 |
| D-5 | **The refactored base**, serving each concrete class as an MCP server with a command line and a container image definition | G1 to G6 |
| D-6 | **The four representations**, each with an example, and one example spanning more than one system | G3, G7 |
| D-7 | **The examples**: the existing processes and domains rebuilt; the OB-CAIE and DEER pattern examples | G7 |
| D-8 | **The operator surface and guides**: the operator's view, the rendered procedure, guides that show the whole path: writing a concrete class of one's own from a written procedure, instantiating it (more than once), and using the running service as an operator | G6 |
| D-9 | **WP6e and the rest of WP7**, moved from the first mission (OD-1) | G6, G7 |
| D-10 | **Simplicity record** (M3 against the end), decisions log and work breakdown | G8, process |
| D-11 | **The repository's front doors**, as scoped below: `AGENTS.md` (which `CLAUDE.md` reads) and `README.md`; `ORG.md` changed only where this mission changes it | G6, process |

## The repository's front doors (D-11)

Each is short, current, and points to the source rather than repeating it.

- **`AGENTS.md`**, for every agent, read through `CLAUDE.md` (which stays `@AGENTS.md`):
  - what byoo is, in three sentences, pointing to this scope, the primer and the prior-art index;
  - the organisation, in the table above, pointing to `ORG.md`;
  - the method: work packages with explicit scopes per the supervisor's skills; the decision loop; one problem-level question at a time; verbal approvals quoted with the time;
  - branching (`dev`, `main` by merged PR only, closing the loop after each merge);
  - the rules: no AI attribution; the read-only repositories; private sources read for understanding and never committed; record times from `date`;
  - tooling and checks (Python 3.12, uv, ruff, pytest, `scripts/check.sh`);
  - where state lives (decisions, driver log, board, index, the chief engineer's directions).

  It drops the first mission's specifics that no longer guide work.
- **`README.md`**, for users:
  - what byoo is: a machine-mediated standard operating procedure; the three levels and the four parts; the operator first; what it does not do; the two figures, `docs/images/action-arena.svg` and `docs/images/abstraction-levels.svg`;
  - its status: Mission 2 under way, and what the current release does;
  - how to install, and the guides' whole path: define a concrete class, instantiate it, use the service;
  - the packages and where each lives;
  - links to the three Mission 2 documents, and one line on how the project is run, pointing to `ORG.md`;
  - the licence.

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | A concrete class is assembled from a domain ontology, a process ontology, a metric vector, which may be empty, and a logging policy; assembly refuses an inconsistent one, naming the part and the fault; an instance's state can be read by another system through its MCP server, and nothing in the contracts prevents it writing to another system through a declared action | Contract tests, including an empty metric vector; a test client reads an instance's state; a declared action writes to a second system (shared with R-6) |
| R-2 | The core imports no library of any one representation or surface; each concrete class is instantiated as an MCP server, packaged as a container image, and the command line is an adapter over the same interface | An import-graph test; each example's image built and run locally, serving its model |
| R-3 | Each example process is built from the blocks; a lifecycle may re-enter its stages, an AICC loop may run again, nothing requires a final state; a procedure runs as many cases at once, each with its own position | A test that cycles each block; a test with three cases at different stages |
| R-4 | The admissible actions depend only on stage, step, observed state, role, affordances and, where improvement is required, the estimated change in V; each comes with its guidance; an operator's view lists, across all cases, the actions their role holds now | Tests that vary each input alone; a test with two roles |
| R-5 | Refusals and errors are typed and distinct: a conformance finding, not permitted (a MUST or MUST NOT broken, including a write beyond what stage and step allow), not afforded, stale, improvement rule broken, malformed oracle output, and a failure of the code; a SHOULD or SHOULD NOT departure is a typed warning that never blocks; MAY and MAY NOT appear as guidance only | A contract test per representation that plants each, and a SHOULD departure that lands with its warning |
| R-6 | Each kind of fact has exactly one declared authority; observations record source and time, derived facts their inputs; an outside change is detected and a landing on it refused, never overwritten; no fact moves between systems except by a declared action; no contract assumes a local store, the location being configuration only; for each write the process declares what a refused confirm leaves (deferred, staged, or undone by a declared compensating action) | Assembly refuses none or two; tests of an outside change and a refused confirm per representation; an undeclared move refused; a store configured as remote passes the same contract tests |
| R-7 | An oracle that does not implement the interface is refused at assembly, and an output that is not a finite, non-negative vector of the declared length at run time; an oracle built in an outside pipeline drops in unchanged; V is computed when the process calls for it, estimated for each trial, and the declared improvement rule applied; V is never summed unless the process declares that direction; each loss has a declared tolerance and is reported against it; the metric vector is a versioned declaration of command's, a rescoped one is taken as a new version without a code change, and each computation of V names the version it used | Contract tests per malformed case; an action that lowers one loss and raises another, under each rule; a loss reported inside and outside its tolerance; a rescoped vector swapped in mid-run, with logged computations naming each version |
| R-8 | What is logged is attributed and distinguishes what byoo landed, what it observed, what an operator reported doing in the world (with evidence) and each deviation (admissible only where declared, to the role named, with a rationale, and always logged); AICC passes and computations of V are kinds of event a policy may log | A test that logs one of each and reads them back; an undeclared deviation is refused |
| R-9 | Each concrete class asserts a logging policy: what to log (kinds of event and which details), when (on which steps or occurrences, at what granularity), how (in what form) and where (to which store); byoo logs exactly what it asserts; the logs live in those stores, not in the instance, and no persistence of the full state is assumed; logged events are append-only and immutable, each with a schema version, case, time, actor, kind and content hash, partitioned at least by time and case, written through a store interface; an instance's working state and the time to answer an operator do not grow with the length of the logs; retention is declared | Two policies over the same run log different things and nothing beyond what each asserts; a long synthetic log keeps size and latency flat; an attempted rewrite is refused; events land in their time and case partitions; the declared retention is applied |
| R-10 | Each concrete class renders, from its declarations alone, a readable procedure: purpose, roles, stages and steps, checks, sign-offs, measures and guidance | Each example's rendering, read by the chief engineer (a reading, not a script) |
| R-11 | Each representation passes the shared contract suite and runs its example through the command line and MCP; each pattern example runs end to end adding no code to the core; SCAT's behaviour is preserved, any changed SCAT test listed and approved | The suites, end-to-end tests and SCAT's suite in CI |
| R-12 | Simpler, measured (OD-3): fewer core lines than at M3 (14,998 in `src/byoo` at `5dc1b1a0`); the core's runtime dependencies no more than at M3, and no new one beyond the MCP SDK, with the representation packages' dependencies listed in D-10; each process entry shorter than at M3 (agentic 258, light 255, heavy 358) | The count script and dependency lists, at M3 and at the end |
| R-13 | No code of the base (`src/byoo`) changes before the design gate, except phase 0's Mission 1 units; hard-to-undo choices come from recorded trade studies; every catalogued system is outlined as a concrete class, and anything that would not fit is resolved in the contracts or declared out of scope | `git log` of `src/byoo` between approval and the design review's record shows only phase 0's units; D-2, D-3 |
| R-14 | Bring your own: a user defines a concrete class of their own, outside the byoo repository, with no change to byoo; any concrete class, example or not, can be instantiated more than once side by side, each instance with its own state, cases and logs; the guides' whole path, from defining a class to an operator using the running instance, runs as written | A class defined in a temporary folder outside the repository; two instances of one example class run together without sharing state or logs; the guides run as tests through the installed command and MCP |

## Definition of good

- Operators enact procedures through byoo with less effort than without it, command trusts the record, and the catalogued systems could each be rebuilt on byoo as a short concrete class rather than a bespoke tool; byoo is smaller and clearer than before.

## Definition of good enough

- R-1 to R-14 met; D-1 to D-11 complete; the design review passed before phase 3.

## Definition of done

Good enough is met, no open item remains unresolved, and the supervisor has accepted the work by the record above.

## Agent's defaults

- The chief engineer's mandate of 20 Dec carries into this mission: the ACE holds package scope and acceptance gates, except the design gate, which is his *(default)*.
- Milestone PRs to `main` after phases 2, 4 and 6 *(default)*.
- Command and custodians stand outside the process ontology: their acts arrive as versioned declarations and as systems with affordances; the actors of a process are operators *(default)*.
- Authority is declared per kind of fact, not per record; D-1 and D-3 may refine the grain *(default)*.
- The oracle interface follows the data-science pipeline convention (a batch of observed states in, one row of losses per state out, with metric names) and needs no pipeline library; what an oracle should satisfy beyond its type is guidance for authors, not a check; an oracle that cannot evaluate a state returns a typed "cannot be determined" *(default)*.
- R-12 counts the core without the representation implementations, reported beside it in D-10; the MCP SDK stays in the surface package unless D-3 finds the core needs it *(default)*.
- byoo provides each concrete class's image definition and a local build; publishing images, and the hardware they run on, are the custodian's *(default)*.
- The default log store is local, append-only files partitioned by date and case, needing nothing beyond the standard library; columnar formats, table formats and remote stores are stores chosen by D-3's study, outside the core *(default)*.
- SQLite and MongoDB are tested against real local stores, not mocks; `gds-core` is surveyed and never a dependency (direction 18); the other tools of D-3 are chosen by study *(default)*.
- The pattern examples are synthetic and borrow structure only *(default)*.
- The non-goals marked *(default)* above, including that the versions an action ran under are recorded *(default)*.
- Records go under `docs/mission-2/`, code under `src/byoo/` and `packages/`, examples where the existing ones live *(default)*.

## Open decisions (for the supervisor)

- **OD-1. Decided (Fri 25 Dec 2026, 09:51).** The first mission closes at its next milestone without WP6e's runs; WP6e and the rest of WP7 move here.
- **OD-2. Decided (Fri 25 Dec 2026, 09:58).** RDF, SysML v2, a local MongoDB and a local SQLite, all usable; stores may be remote; permissions by state and role; identity deferred.
- **OD-3. Decided (Fri 25 Dec 2026, 09:58).** A measured simplicity bar (R-12).
- **The command is `byoo`.** Decided by the chief engineer (Fri 25 Dec 2026, 08:54, `WP7-decisions.md`).
- **Agent's defaults**, as one item.
