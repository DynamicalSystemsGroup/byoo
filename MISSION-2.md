# Mission 2: byoo as a thin protocol layer

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this mission is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Approval / acceptance record** | Verbal, quoted verbatim with the time in `work-packages/MISSION-2-decisions.md`, as for the first mission |
| **Home** | `DynamicalSystemsGroup/byoo` (public); starts from `main` after M3 |
| **Inputs** | `notes/inputs/next-mission-directions.md` (the chief engineer's words, 1 to 17); Zargham and Ben-Meir, *Protocols and Institutions* (doi:10.5281/zenodo.15116452); Hollek, Zargham and Kumar, *OB-CAIE Methodology* (arXiv:2610.00529); the DEER framework and CA/CP (dynamicalsystemsgroup.github.io/ADCS-lifecycle-demo/#framework); `tradespace` 0.3.0 (its conditions on metrics, as a model; not a dependency); the first mission and its records |

## Purpose

**What byoo is.** byoo implements **protocols** in the sense of *Protocols and Institutions*. An organisation is a generalised dynamical system x⁺ = f(x, u). A protocol restricts each actor to a state-dependent set of admissible actions Uₓ, with guidance for their use, so that the properties the organisation cares about endure while the actors keep their freedom to choose; byoo asserts no control law. Put plainly, a concrete byoo model is a **machine-mediated standard operating procedure**: not text that describes the procedure, but the procedure in a form that helps people and agents enact it. It shows each actor what they may do next, checks the action, carries it out through the systems involved, and keeps the record.

**How it works.** A concrete byoo model has three primary parts: a domain ontology, a process ontology and a metric vector.

- The **domain ontology** characterises the state space and its properties. The facts live in systems byoo does not own (git repositories, Flexo MMS, databases, files), each with its own read, write and execute affordances, and each kind of fact has exactly one authoritative source. byoo's own state is an **observer**: an imperfect estimate of the world, plus the derived and process facts for which byoo is itself the authority, and which are only as good as their sources.
- The **process ontology** is the protocol, built from two blocks. A **lifecycle** is a state machine whose stage sets the rules and the tools in force. **AICC** (ask, ingest, conform, confirm) aligns the actor who owns the substance of a record with the actor who owns its form. Both may loop, and neither aims at a final state: a data product is maintained, not finished.
- An action is **admissible** when the actor's role, the lifecycle stage and AICC step, and the affordances of the systems it touches all allow it. What each stage and step may write is narrowed in the domain's own language.
- The **metric vector** V = (V₁, …, Vₙ) is a vector of functions from the state space the domain ontology defines to the non-negative reals: the Lyapunov-like value functions of *Protocols and Institutions*. It may be empty. Each Vⱼ is a loss, zero at the desired value, so the desired state is the zero vector. Zero may be attained and is desirable, but convergence is not expected to stick, and trade-offs between losses are expected. The functions are **oracles**: byoo does not author them or care where they come from (a rule, a query, a data-science or machine-learning pipeline). It enforces only their type, a map from the domain's state space to a vector of non-negative reals, so that any conforming oracle can be dropped in. V is computed or updated when the process ontology calls for it; actors read it to inform their decisions; and, most importantly, byoo estimates how a proposed action would change it. A process ontology may then require improvement: elementwise (no Vⱼ rises), or directional (the change has a non-positive inner product with a declared direction). This is how control-theoretic stability and convergence results carry over to rich, non-numerical state spaces. A conformance finding is the simplest such loss.

**What byoo is not.**

- It does not make policy. Choosing the protocol (which properties matter, who holds which authority, what each stage allows) is the organisation's act; byoo carries out what was decided.
- It does not own cloud infrastructure, simulations, analysis pipelines or any other heavier process. These vary widely by application; in a concrete byoo-based application they are tools to call and systems to read from or write to, each through its declared affordances.
- It does not enforce its own use. Actors use it by agreement or by organisational policy, and other systems may change the world without it, so byoo notices such changes rather than assuming them away.

byoo stays as thin as possible, so that one mechanism coordinates activities in many applications and on many surfaces; what an application needs is written in its ontologies, not added to byoo. The first mission built a working base, but on RDF only, with a flat stage machine and more concepts than this idea needs. This mission refactors byoo to the idea above and makes it simpler. It comes before the documentation site (#32) and the PyPI release (#31).

## Goals

- **G1. Protocols from two blocks.** A process ontology is written by instantiating lifecycles and AICC loops, with AICC loops inside lifecycle stages. Asked in a context, byoo answers with the admissible actions and their guidance.
- **G2. A domain over systems byoo does not own.** A domain ontology declares its kinds of facts, their properties, the persistence points with their affordances, and the authority for each kind of fact. The contracts assume no representation, and their errors are typed so that a conformance finding is never confused with a bug.
- **G3. Mediated actions preserve the properties.** An action is tried, conformed, shown, and then landed through the authoritative system's affordance, or refused with a typed reason. Changes made outside byoo are detected and never overwritten; any synchronisation between systems is itself a declared action.
- **G4. The existing examples on the blocks.** The agentic, heavy and light processes are rebuilt from the blocks; the SCAT, ANT and glossary domains run on the new base; RDF, SysML v2 text, SQLite and MongoDB are each usable (OD-2).
- **G5. Simpler.** byoo is smaller, clearer and leaner in dependencies than at M3 (OD-3).
- **G6. Known patterns on the thin base.** Two patterns the chief engineer's work uses again and again are written as ontologies, with nothing added to the core: OB-CAIE's evaluation process (a fixed process over a varying domain, sign-offs held by role, the chain from requirement to attestation, coverage computed from the record), and DEER with CA/CP (declaration, execution, evidence and realization held in separate systems; each design change re-runs the analyses, and an engineer's judgement, with its rationale, is recorded and republished).
- **G7. The metric vector.** A concrete byoo model carries a metric vector, possibly empty, as its third primary part beside the two ontologies. Its functions are drop-in oracles behind a pipeline-style interface; byoo enforces their type (state in, a vector of non-negative reals out) and nothing about how or where they are authored. byoo computes V when the process calls for it, lets actors read it, and estimates each proposed action's effect on it; a process may require elementwise or directional improvement.

## Non-goals

- Policy making, and owning or operating any heavier process (see Purpose).
- Enforcing that actors use byoo, administering the systems it touches, or a synchronisation engine.
- Identity: an actor is a GitHub handle, and users bring their own credentials for other systems (OD-2).
- Changing the ontologies themselves, or granting authority, through byoo as governed actions; the ontology versions an action ran under are recorded, as now *(default)*.
- A third building block or a general workflow engine.
- Domains beyond those of G4 and G6; surfaces beyond the command line and MCP *(default)*.
- The documentation site (#32), the PyPI release (#31), a live hosted service (#34), a graphical interface, performance work.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-0 | **Research spike**, first and considerable: *Protocols and Institutions*, the GDS foundations and block-diagram papers, MAIDs, BlockScience's GDS writing, `gds-core`, eBike's AICC framework, Flexo MMS, SysML v2 tooling, SQLite and MongoDB access, OB-CAIE, DEER and CA/CP, and the fit with DSG's mission-twin work (whose private sources are read, never committed). A record of what byoo should take from each | G1 to G3, G6 |
| D-1 | **Concept audit**: each concept of today's base kept, made a block, moved out, or removed, with its reason, for the chief engineer's approval before the base changes | G1, G5 |
| D-2 | **Trade studies** for the choices that are hard to undo: how the blocks are declared, the domain interface across the four representations, the relation to `gds-core`, and the tools for SysML v2, SQLite and MongoDB | G1 to G5 |
| D-3 | **The contracts, rewritten** (process, domain, drill-down) | G1 to G3 |
| D-4 | **The refactored base**, with the two blocks | G1, G3 |
| D-5 | **The four representations, usable**, each with an example, and one example that spans more than one persistence point | G2, G4 |
| D-6 | **The existing examples, rebuilt** | G4 |
| D-7 | **The surface and guides, adapted** | G4, G6 |
| D-8 | **The simplicity record**, M3 against the end | G5 |
| D-9 | **WP6e and the rest of WP7**, moved from the first mission (OD-1) and run on the rebuilt examples | G4 |
| D-10 | **Decisions log and work breakdown** | process |
| D-11 | **Pattern examples**: an OB-CAIE evaluation and a DEER and CA/CP engineering loop, each small and synthetic | G6 |
| D-12 | **The metric contract**: the pipeline-style interface an oracle implements, the type byoo enforces on it, how V is declared beside the two ontologies, when the process computes it, how a proposed action's effect on it is estimated, and the elementwise and directional improvement rules | G7 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The core imports no library of any one representation (no RDF or SHACL library) and none of any one surface; the command line and MCP are adapters over one interface | An import-graph test |
| R-2 | Each example process is declared by instantiating the blocks; a lifecycle may re-enter its stages, an AICC loop may run again, and nothing requires a final state | Inspection, and a test that cycles each block |
| R-3 | The admissible actions depend on the stage, the AICC step, the observed state, the actor's role, the affordances involved and, where the process requires improvement, the estimated change in V, and on nothing else; each comes with its guidance | Tests that vary each input alone |
| R-4 | A write outside what the current stage and step allow is refused, naming both | A contract test per representation |
| R-5 | Refusals and errors are typed: a conformance finding, not permitted, not afforded, a stale observation, and a failure of the code are distinct | A contract test per representation that plants each |
| R-6 | Each kind of fact has exactly one declared authority; an observation records its source and time; a derived fact records its inputs | Assembly refuses none or two; a test reads them back |
| R-7 | A change made outside byoo is detected, and a landing on it is refused, never overwritten; nothing moves state between systems except a declared action | Tests of an outside change on each representation; inspection |
| R-8 | The trajectory keeps each AICC pass, attributes only the actions byoo mediated, and records outside changes as observations | A test that runs ask, conform, revise, conform, accept with an outside change between |
| R-9 | Each of the four representations passes the shared contract suite, runs its example through the command line and MCP, works at a store location the user supplies, and has a guide | The suite and end-to-end tests per representation |
| R-10 | SCAT's behaviour is preserved; any changed SCAT test is listed and approved | SCAT's suite in CI |
| R-11 | Simpler, measured (OD-3): fewer core lines than at M3 (14,998 in `src/byoo` at `5dc1b1a0`); no runtime dependency beyond the MCP SDK, which byoo may rely on for compatibility with other agentic systems (at M3: pyshacl and rdflib in the core, MCP in the surface); each process entry shorter than at M3 (agentic 258, light 255, heavy 358) | The count script and the dependency lists, at M3 and at the end |
| R-12 | Hard-to-undo choices come from recorded trade studies; work is test first, in small units, through the gates | D-2; review of the merges |
| R-13 | Each pattern example runs end to end through the command line and MCP. OB-CAIE: its six steps, each sign-off held by its role, coverage recomputed from the record and its gap kept as a loss. CA/CP: the loop run at least twice, once with concurring and once with contradictory evidence, across at least two persistence points, with each analysis called as a tool of the application and the requirement's margin kept as a loss. Neither adds code to the core | End-to-end tests; the checks of R-1 and R-11 |
| R-14 | A concrete byoo model is assembled from a domain ontology, a process ontology and a metric vector, which may be empty; an oracle that does not implement the interface is refused at assembly, and an output that is not a finite, non-negative vector of the declared length is refused at run time with a typed error naming the oracle, never silently used | Contract tests, including an empty V, an oracle from an outside pipeline dropped in unchanged, and each malformed output |
| R-15 | V is computed only when the process calls for it, and each computation is recorded with the state it was computed on; a trial estimates V before and after the proposed action; a process requiring elementwise improvement refuses an action that raises any Vⱼ, and one requiring directional improvement refuses an action whose estimated change has a positive inner product with the declared direction; V is never summed unless the process declares the direction that sums it | Tests per representation, including an action that lowers one loss and raises another, under each rule |

## Definition of good

- An organisation writes its standard operating procedures as lifecycles with AICC loops over its own domain, wherever that domain lives, and byoo helps its people and agents enact them: each actor sees what is admissible and why and how each action would move the losses, the properties hold under every mediated action, and outside changes are noticed rather than overwritten. byoo is smaller and clearer than before.

## Definition of good enough

- R-1 to R-15 met; D-0 to D-12 complete.

## Definition of done

Good enough is met, no open item remains unresolved, and the supervisor has accepted the work by the record above.

## Agent's defaults

- D-0, D-1 and D-2 come before any change to the code; the work breakdown is planned from them *(default)*.
- Authority is declared per kind of fact (a record type, or part of one), not per record; D-0 and D-2 may refine the grain *(default)*.
- R-11 counts the core without the four representation implementations, whose lines and dependencies D-8 reports beside it *(default)*.
- The MCP SDK stays in the surface package unless D-2 finds the core needs it *(default)*.
- SQLite and MongoDB are tested against real local stores, not mocks *(default)*.
- `gds-core` and the tools of D-2 are chosen by study, not assumed *(default)*.
- Changing the ontologies and granting authority stay outside byoo's governed actions (the non-goal above) *(default)*.
- The oracle interface follows the data-science pipeline convention (an object evaluated on a batch of observed states, returning one row of losses per state, with its metric names), with no dependency on any pipeline library; meeting it is the oracle author's job, and byoo checks only the type *(default)*.
- What an oracle should satisfy beyond its type (zero at the desired value, never decreasing as the measured value moves away from it, dimensionless, its map declared by the organisation) is guidance for authors in the metric contract, not something byoo checks *(default)*.
- Where an oracle cannot evaluate a state it returns a typed "cannot be determined" for that metric, never a guessed number *(default)*.
- tradespace is not a dependency; an adapter to it is built only if a later study needs one, and not in this mission *(default)*.
- The pattern examples are synthetic and borrow structure only: their own small domain and design, not the paper's measles case or the ADCS demo's files *(default)*.
- WP6e's harness and security fixes, already built, land before this mission starts *(default)*.
- The command is `byoo` (WP7-decisions, 25 Dec) *(default)*.

## Open decisions (for the supervisor)

- **OD-1. Decided (Fri 25 Dec 2026, 09:51).** The first mission closes at its next milestone without WP6e's runs; WP6e and the rest of WP7 move here.
- **OD-2. Decided (Fri 25 Dec 2026, 09:58).** RDF, SysML v2, a local MongoDB and a local SQLite, all usable; stores may be remote; permissions by state and role; identity deferred.
- **OD-3. Decided (Fri 25 Dec 2026, 09:58).** A measured simplicity bar (R-11).
- **Agent's defaults**, as one item.
