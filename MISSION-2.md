# Mission 2: byoo as a thin protocol layer

| | |
|---|---|
| **Status** | DRAFT. One of three documents approved before Mission 2 starts: this scope, `MISSION-2-foundations.md` (the theory byoo makes actionable) and `MISSION-2-prior-art.md` (the prior-art index). Approved only by the recorded act below; nothing in this mission is executed before all three are approved. |
| **Supervisor (accountable)** | mzargham |
| **Approval / acceptance record** | Verbal, quoted verbatim with the time in `work-packages/MISSION-2-decisions.md`, as for the first mission |
| **Home** | `DynamicalSystemsGroup/byoo` (public); starts from `main` after M3 |
| **Inputs** | `notes/inputs/next-mission-directions.md` (the chief engineer's words, 1 to 22); Zargham and Ben-Meir, *Protocols and Institutions* (doi:10.5281/zenodo.15116452); Hollek, Zargham and Kumar, *OB-CAIE Methodology* (arXiv:2610.00529); the DEER framework and CA/CP (dynamicalsystemsgroup.github.io/ADCS-lifecycle-demo/#framework); `tradespace` 0.3.0, as a model for metric conditions; the first mission and its records |

## Purpose

A concrete byoo model is a **machine-mediated standard operating procedure**: the procedure in a form that helps people and agents enact it, not only a text that describes it. It serves three parties, and the operator first.

- **Command** sets the objectives, as measures, and grants the authorities.
- **The custodian** hosts and secures the systems.
- **The operator** produces outcomes in the real world, which byoo only represents.

For the operator, byoo shows what is theirs to do now across every running case, what they may do and why, and how an action would move command's measures; it checks the action, carries out through the systems involved what can be carried out there, records what the operator did in the world, and keeps the record. In the terms of *Protocols and Institutions* (summarised in `MISSION-2-foundations.md`), byoo implements **protocols**: an organisation is a generalised dynamical system x⁺ = f(x, u), and a protocol restricts each actor to a state-dependent set of admissible actions, with guidance for their use, so that the properties the organisation cares about endure while the actors keep their freedom to choose. byoo asserts no control law.

A concrete byoo model has three primary parts.

- **The domain ontology** defines the state space: a representation of the operator's world, never the world itself. Its facts live in systems byoo does not own (git repositories, Flexo MMS, databases, files), each with its own read, write and execute affordances, and each kind of fact has exactly one authoritative source. byoo's own state is an **observer**: an imperfect estimate of the world, plus the derived and process facts for which byoo is itself the authority, which are only as good as their sources.
- **The process ontology** is the protocol, carrying command's authorities; its actors are operators, people and agents. It is built from two blocks. A **lifecycle** is a state machine whose stage sets the rules and tools in force. **AICC** (ask, ingest, conform, confirm) aligns the actor who owns the substance of a record with the actor who owns its form. Both may loop, and neither aims at a final state: a data product is maintained, not finished. A procedure runs as many **cases** at once (one per letter, term or evaluation), each with its own position in the blocks. An action is admissible when the actor's role, the stage and step, and the affordances of the systems it touches all allow it; what each stage and step may write is narrowed in the domain's own language.
- **The metric vector** V is command's objectives, measured: a vector of functions from the state space to the non-negative reals: the Lyapunov-like value functions. It may be empty. Each component is a loss, zero at the desired value; zero may be attained and is desirable, but convergence is not expected to stick, and trade-offs between components are expected. The functions are drop-in **oracles**: byoo enforces their type and nothing about how or where they are authored. V is computed when the process calls for it, read by actors to inform their decisions, and estimated for each proposed action. A process may require improvement, elementwise (no component rises) or directional (the change has a non-positive inner product with a declared direction); this is how control-theoretic stability and convergence results carry over to rich, non-numerical state spaces.

byoo is deliberately **thin**: one mechanism that coordinates activities in many applications and on many surfaces. It does not make policy: choosing the protocol, its measures and its authorities is command's act, which byoo carries out. It does not host or secure anything: that is the custodian's act, and byoo runs on what the custodian provides. It does not act in the world: the operator does, and byoo's state represents outcomes without being them. It does not own cloud infrastructure, simulations, analysis pipelines or other heavier processes; in a concrete application those are tools to call and systems to read from or write to, through declared affordances. And it does not enforce its own use: actors use it by agreement or by organisational policy, other systems may change the world without it, and byoo notices such changes rather than assuming them away.

DSG has built this pattern many times, each time bespoke, inside one application (the catalogue in `MISSION-2-prior-art.md`); those systems struggled for lack of legibility, familiarity and ease of use, above all for the operators who had to work in them. byoo is to make each of them expressible as a concrete byoo model. The first mission built a working base, but on RDF only, with a flat stage machine and more concepts than this idea needs. This mission refactors byoo to the idea above and makes it simpler. It comes before the documentation site (#32) and the PyPI release (#31).

## Goals

- **G1. Three parts, behind contracts.** A concrete byoo model is assembled from a domain ontology, a process ontology and a metric vector. The contracts assume no representation and no surface, and their errors are typed so that a conformance finding is never confused with a bug.
- **G2. Protocols from two loopy blocks.** A process ontology is written by instantiating lifecycles and AICC loops, AICC inside lifecycle stages. Each case holds its own position; asked in a context, byoo answers with the admissible actions and their guidance, and asked by an operator, with what is theirs to do across all cases.
- **G3. A domain over systems byoo does not own.** A domain ontology declares its kinds of facts, the persistence points with their affordances, and the authority for each kind of fact; byoo observes them and never competes with them.
- **G4. The metric vector.** Oracles are dropped in behind a typed, pipeline-style interface; byoo computes V when the process calls for it, shows it, estimates each proposed action's effect on it, and applies the improvement rule the process declares.
- **G5. Mediated actions, honestly recorded.** An action is tried, conformed, estimated, shown, and then landed through the authoritative system's affordance, or refused with a typed reason. Changes made outside byoo are detected and never overwritten; synchronisation between systems is itself a declared action; what the operator did in the world is recorded as their report, with its evidence; the trajectory is the evidence.
- **G6. Examples that test the idea.** The existing processes (agentic, heavy, light) and domains (SCAT, ANT, glossary) are rebuilt on the base; RDF, SysML v2, SQLite and MongoDB are each usable (OD-2); and two recurring patterns, OB-CAIE and DEER with CA/CP, are written as models with nothing added to the core.
- **G7. Simpler.** byoo is smaller, clearer and leaner in dependencies than at M3 (OD-3).
- **G8. The operator first.** A model reads as the procedure an operator would recognise, rendered from its own declarations; operators work where they already work, through the command line and MCP; an operator may deviate where the process allows it, with a recorded justification.

## Non-goals

- Command's acts (setting objectives and granting authorities) and the custodian's (hosting, securing, managing credentials): these are inputs to byoo, not done through it. Owning or operating heavier processes; authoring metric oracles.
- Enforcing that actors use byoo, administering the systems it touches, or a synchronisation engine.
- Identity: an actor is a GitHub handle, and users bring their own credentials for other systems (OD-2).
- Changing the ontologies, the metric vector or anyone's authority through byoo as governed actions; the versions an action ran under are recorded *(default)*.
- A third building block, a general workflow engine, or a tradespace adapter *(default)*.
- Refactoring the catalogued systems into byoo models (each is outlined, not rebuilt); domains beyond those of G6; surfaces beyond the command line and MCP *(default)*.
- The documentation site (#32), the PyPI release (#31), a live hosted service (#34), a graphical interface, performance work.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Research spike**, first, on what `MISSION-2-foundations.md` and `MISSION-2-prior-art.md` leave open: Flexo MMS, SysML v2 tooling, SQLite and MongoDB access, data-science pipeline interfaces, and the fit with DSG's mission-twin work (whose private sources are read, never committed); and the R-17 outlines. A record of what byoo should take from each | G1 to G6, G8 |
| D-2 | **Concept audit**: each concept of today's base kept, made a block, moved out, or removed, with its reason, for the chief engineer's approval before the base changes | G1, G7 |
| D-3 | **Trade studies** for the choices that are hard to undo: how the blocks and the metric vector are declared, the domain interface across the four representations, the oracle interface, the relation to `gds-core`, and the tools for SysML v2, SQLite and MongoDB | G1 to G4, G7 |
| D-4 | **The contracts, rewritten**: domain, process, metric vector, and the drill-down by stage and step | G1 to G5 |
| D-5 | **The refactored base** | G1 to G5 |
| D-6 | **The four representations, usable**, each with an example, and one example spanning more than one persistence point | G3, G6 |
| D-7 | **The existing examples, rebuilt** | G6 |
| D-8 | **Pattern examples**, small and synthetic: an OB-CAIE evaluation and a DEER and CA/CP engineering loop | G6 |
| D-9 | **The surface and guides, adapted**: the operator's view of their cases, the rendered SOP, and a guide that turns a written procedure into a model | G6, G8 |
| D-10 | **The simplicity record**, M3 against the end | G7 |
| D-11 | **WP6e and the rest of WP7**, moved from the first mission (OD-1) and run on the rebuilt examples | G6 |
| D-12 | **Decisions log and work breakdown** | process |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | A concrete byoo model is assembled from a domain ontology, a process ontology and a metric vector, which may be empty; assembly refuses an inconsistent one, naming the part and the fault | Contract tests, including an empty metric vector |
| R-2 | The core imports no library of any one representation (no RDF or SHACL library) and none of any one surface; the command line and MCP are adapters over one interface | An import-graph test |
| R-3 | Each example process is built from the blocks; a lifecycle may re-enter its stages, an AICC loop may run again, and nothing requires a final state | Inspection, and a test that cycles each block |
| R-4 | The admissible actions depend on the stage, the AICC step, the observed state, the actor's role, the affordances involved and, where the process requires improvement, the estimated change in V, and on nothing else; each comes with its guidance | Tests that vary each input alone |
| R-5 | A write outside what the current stage and step allow is refused, naming both | A contract test per representation |
| R-6 | Refusals and errors are typed and distinct: a conformance finding, not permitted, not afforded, a stale observation, an improvement rule broken, a malformed oracle output, and a failure of the code | A contract test per representation that plants each |
| R-7 | Each kind of fact has exactly one declared authority; an observation records its source and time; a derived fact records its inputs | Assembly refuses none or two; a test reads them back |
| R-8 | A change made outside byoo is detected, and a landing on it is refused, never overwritten; nothing moves state between systems except a declared action; for each write the process declares what a refused confirm leaves: deferred until confirm, staged, or undone by a declared compensating action | Tests of an outside change on each representation; inspection |
| R-9 | An oracle that does not implement the interface is refused at assembly; an output that is not a finite, non-negative vector of the declared length is refused at run time, naming the oracle; an oracle built in an outside pipeline drops in unchanged | Contract tests, one per malformed case, and one outside oracle |
| R-10 | V is computed only when the process calls for it and recorded with the state it was computed on; a trial estimates V before and after the proposed action; elementwise improvement refuses an action that raises any component, directional improvement one whose estimated change has a positive inner product with the declared direction; V is never summed unless the process declares that direction | Tests per representation, including an action that lowers one loss and raises another, under each rule |
| R-11 | The trajectory keeps each AICC pass and each computation of V, attributes only the actions byoo mediated, and records outside changes as observations | A test that runs ask, conform, revise, conform, accept with an outside change between |
| R-12 | Each of the four representations passes the shared contract suite, runs its example through the command line and MCP, works at a store location the user supplies, and has a guide | The suite and end-to-end tests per representation |
| R-13 | Each pattern example runs end to end through the command line and MCP, adding no code to the core. OB-CAIE: its six steps, each sign-off held by its role, coverage recomputed from the record and its gap a component of V. CA/CP: the loop run at least twice, once with concurring and once with contradictory evidence, across at least two persistence points, each analysis called as a tool of the application, the requirement's margin a component of V | End-to-end tests; the checks of R-2 and R-15 |
| R-14 | SCAT's behaviour is preserved; any changed SCAT test is listed and approved | SCAT's suite in CI |
| R-15 | Simpler, measured (OD-3): fewer core lines than at M3 (14,998 in `src/byoo` at `5dc1b1a0`); no runtime dependency beyond the MCP SDK, which byoo may rely on for compatibility with other agentic systems (at M3: pyshacl and rdflib in the core, MCP in the surface); each process entry shorter than at M3 (agentic 258, light 255, heavy 358) | The count script and the dependency lists, at M3 and at the end |
| R-16 | Hard-to-undo choices come from recorded trade studies; work is test first, in small units, through the gates | D-3; review of the merges |
| R-17 | Before the base changes, every system in the prior-art catalogue is outlined as a concrete byoo model (its domain, process, metric vector, persistence points and surface), and anything that would not fit is recorded and either resolved in the contracts or declared out of scope | The outlines, part of D-1, reviewed by the chief engineer with D-2 |
| R-18 | A procedure runs as many cases at once, each with its own stage and step, held as process facts; an operator's view lists, across all cases, the actions their role holds now | A test with three cases at different stages and two roles |
| R-19 | Each model renders, from its declarations alone, a readable SOP: purpose, roles, stages and steps, checks, sign-offs, measures and guidance | The rendering of each example, read by the chief engineer |
| R-20 | A deviation is admissible only where the process declares it, to the role it names, with a rationale; it is recorded as a deviation, never silently | Tests of a permitted, an unpermitted and an unjustified deviation |
| R-21 | An action the operator takes in the world, outside every system byoo reaches, is recorded as their report with its evidence, attributed, and kept distinct from observed changes and from changes byoo landed | A test that records one of each and reads them back |

## Definition of good

- An operator, working where they already work, sees what is theirs to do across every running case, what they may do and why, and how it would move command's measures; does it with less effort than without byoo; and leaves a record command can trust. Command's objectives and authorities are declarations, the custodian's systems stay authoritative, outside changes are noticed rather than overwritten, and each model reads as the procedure it is. byoo is smaller and clearer than before.

## Definition of good enough

- R-1 to R-21 met; D-1 to D-12 complete.

## Definition of done

Good enough is met, no open item remains unresolved, and the supervisor has accepted the work by the record above.

## Agent's defaults

- D-1, D-2 and D-3 come before any change to the code; the work breakdown is planned from them *(default)*.
- Authority is declared per kind of fact (a record type, or part of one), not per record; D-1 and D-3 may refine the grain *(default)*.
- The oracle interface follows the data-science pipeline convention (evaluated on a batch of observed states, it returns one row of losses per state, with its metric names) and needs no pipeline library; byoo checks only the type *(default)*.
- What an oracle should satisfy beyond its type (zero at the desired value, never decreasing away from it, dimensionless, its map declared by the organisation, as tradespace leaves its conditioning to the analyst) is guidance for authors, not a check *(default)*.
- An oracle that cannot evaluate a state returns a typed "cannot be determined" for that component, never a guessed number *(default)*.
- R-15 counts the core without the four representation implementations, whose lines and dependencies D-10 reports beside it; the MCP SDK stays in the surface package unless D-3 finds the core needs it *(default)*.
- SQLite and MongoDB are tested against real local stores, not mocks *(default)*.
- `gds-core` and the tools of D-3 are chosen by study, not assumed *(default)*.
- The pattern examples are synthetic and borrow structure only, not the paper's measles case or the ADCS demo's files *(default)*.
- WP6e's harness and security fixes, already built, land before this mission starts *(default)*.
- Command and the custodian stand outside the process ontology: their acts arrive as versioned declarations and as systems with affordances; the actors of a process are operators *(default)*.
- The command is `byoo` (WP7-decisions, 25 Dec) *(default)*.

## Open decisions (for the supervisor)

- **OD-1. Decided (Fri 25 Dec 2026, 09:51).** The first mission closes at its next milestone without WP6e's runs; WP6e and the rest of WP7 move here.
- **OD-2. Decided (Fri 25 Dec 2026, 09:58).** RDF, SysML v2, a local MongoDB and a local SQLite, all usable; stores may be remote; permissions by state and role; identity deferred.
- **OD-3. Decided (Fri 25 Dec 2026, 09:58).** A measured simplicity bar (R-15).
- **Agent's defaults**, as one item.
