# Mission 2: byoo as a protocol tool

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this mission is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Approval / acceptance record** | Verbal, quoted verbatim with the time in `work-packages/MISSION-2-decisions.md`, as for the first mission |
| **Home** | `DynamicalSystemsGroup/byoo` (public); starts from `main` after M3 |
| **Inputs** | `notes/inputs/next-mission-directions.md` (the chief engineer's words, 1 to 14); Zargham and Ben-Meir, *Protocols and Institutions* (doi:10.5281/zenodo.15116452); Hollek, Zargham and Kumar, *OB-CAIE Methodology* (arXiv:2610.00529); the DEER framework and CA/CP in the ADCS lifecycle demo (dynamicalsystemsgroup.github.io/ADCS-lifecycle-demo/#framework); the first mission and its records |

## Purpose

byoo is for instituting **protocols**, in the sense of *Protocols and Institutions*: an organisation is a generalised dynamical system x⁺ = f(x, u); a protocol restricts each actor to a state-dependent set of admissible actions Uₓ, with guidance for their use, so that the properties the organisation cares about endure (the institution) while the actors keep their freedom to choose. byoo asserts no control law.

Put plainly, a concrete byoo model is a **machine-mediated standard operating procedure**: not text that describes the procedure, but the procedure in a form that helps people and agents enact it, showing each actor what they may do next, checking it, carrying it out through the systems involved, and keeping the record.

- The **domain ontology** characterises the state space and its properties. The facts live in systems byoo does not own (git repositories, Flexo MMS, databases, files), each with its own read, write and execute affordances, and each fact has exactly one authoritative source. byoo's own state is an **observer**: an imperfect estimate of the world, plus the derived and process facts for which byoo itself is the authority.
- The **process ontology** is the protocol. It is built from two building blocks, **lifecycle** and **AICC** (ask, ingest, conform, confirm). Both may loop: neither aims at a final state, because a data product is maintained, not finished.
- An action is admissible when the actor's role, the lifecycle stage and AICC step, and the affordances of the systems it touches all allow it. byoo mediates only the actions that go through it; actors use it by agreement or by organisational policy, and other systems may change the world without it.
- byoo stays as thin as possible: one mechanism, used to coordinate activities in many applications and on many surfaces (the command line, MCP and agents today). What an application needs is written in its ontologies, not added to byoo.
- byoo implements a policy; it does not make one. Deciding the protocol (which properties matter, who holds which authority, what each stage allows) is the organisation's act, done outside byoo; byoo carries out what was decided. Nor does byoo own cloud infrastructure, simulations or any other heavier process: those vary widely by application, and in a concrete byoo-based application they appear as tools that can be called and systems that can be read from or written to, each through its declared affordances.

The first mission built a working base, but on RDF only, with a flat stage machine and more concepts than this idea needs. This mission refactors byoo to the idea above, makes it simpler, and comes before the documentation site (#32) and the PyPI release (#31).

## Goals

- **G1. Protocols from two blocks.** A process ontology is written by instantiating lifecycle state machines and AICC loops, with AICC loops inside lifecycle stages. Asked in a context, byoo answers with the admissible actions and their guidance.
- **G2. A domain over systems byoo does not own.** A domain ontology declares its kinds of facts, their properties, the persistence points that exist with their affordances, and the authority for each kind of fact. What each lifecycle stage and AICC step may write is narrowed in the domain's own language (for RDF, SHACL and SPARQL). The contracts assume no representation, and their errors are typed so that a conformance finding is never confused with a bug.
- **G3. Mediated actions preserve the properties.** An action is tried, conformed, shown and then landed through the authoritative system's affordance, or refused with a typed reason. Changes made outside byoo are detected and never overwritten; any synchronisation between systems is itself a declared action.
- **G4. Examples on the blocks.** The agentic, heavy and light processes are rebuilt from the blocks; the SCAT, ANT and glossary domains run on the new base; RDF, SysML v2 text, SQLite and MongoDB are each usable (OD-2).
- **G6. The thin base carries known patterns.** Patterns the chief engineer's work uses again and again are written as ontologies on the base, with no addition to the core: OB-CAIE's evaluation process (a fixed process ontology over a varying domain ontology, role sign-offs, the chain from requirement to attestation, coverage computed from the record), and DEER with CA/CP (declaration, execution, evidence and realization held in separate systems; each design change re-runs the analyses, and an engineer's judgement, with its rationale, is recorded and republished).
- **G5. Simpler.** byoo is smaller, clearer and leaner in dependencies than at M3 (OD-3).

## Non-goals

- The documentation site (#32), the PyPI release (#31), a live hosted service (#34), a graphical interface, performance work.
- Policy making: choosing the protocol, its properties and its authorities.
- Owning or operating cloud infrastructure, simulations, analysis pipelines, model-checking or any other heavier process; byoo calls them, and reads and writes them, only as declared systems of a concrete application.
- A third building block or a general workflow engine.
- Enforcing that actors use byoo, administering the systems it touches, or a synchronisation engine.
- Identity: an actor is a GitHub handle, and users bring their own credentials for other systems (OD-2).
- Changing the ontologies themselves through byoo as governed actions; the versions an action ran under are recorded, as now *(default)*.
- New domains beyond the examples of G4.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-0 | **Research spike**, first and considerable: *Protocols and Institutions*, the GDS foundations and block-diagram papers, MAIDs, BlockScience's GDS writing, `gds-core`, eBike's AICC framework, Flexo MMS, SysML v2 tooling, SQLite and MongoDB access, OB-CAIE, DEER and CA/CP, and the fit with DSG's mission-twin work (whose private sources are read, never committed). A record of what byoo should take from each | G1 to G3, G6 |
| D-1 | **Concept audit**: each concept of today's base kept, made a block, moved out, or removed, with its reason, for the chief engineer's approval before the base changes | G1, G5 |
| D-2 | **Trade studies** for the choices that are hard to undo: how the blocks are declared, the domain interface across the four representations, the relation to `gds-core`, and the tools for SysML v2, SQLite and MongoDB | G1 to G5 |
| D-3 | **The contracts, rewritten** (process, domain, drill-down) | G1 to G3 |
| D-4 | **The refactored base**, with the two blocks | G1, G3 |
| D-5 | **The four representations, usable**, each with an example, and one example that spans more than one persistence point | G2, G4 |
| D-6 | **The examples, rebuilt** | G4 |
| D-7 | **The surface and guides, adapted** | G4 |
| D-8 | **The simplicity record**, M3 against the end | G5 |
| D-9 | **WP6e and the rest of WP7**, moved from the first mission (OD-1) and run on the rebuilt examples | G4 |
| D-10 | **Decisions log and work breakdown** | process |
| D-11 | **Pattern examples**: an OB-CAIE evaluation and a DEER and CA/CP engineering loop, each small and synthetic | G6 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The core imports no library of any one representation (no RDF or SHACL library) | An import-graph test |
| R-2 | Each example process is declared by instantiating the blocks; a lifecycle may re-enter its stages and an AICC loop may run again, and nothing requires a final state | Inspection, and a test that cycles each block |
| R-3 | The admissible actions depend on the stage, the AICC step, the observed state, the actor's role and the affordances involved, and on nothing else, and each comes with its guidance | Tests that vary each input alone |
| R-4 | A write outside what the current stage and step allow is refused, naming both | A contract test per representation |
| R-5 | Refusals and errors are typed: a conformance finding, not permitted, not afforded, a stale observation, and a failure of the code are distinct | A contract test per representation that plants each |
| R-6 | Each kind of fact has exactly one declared authority; an observation records its source and time; a derived fact records its inputs | Assembly refuses none or two; a test reads them back |
| R-7 | A change made outside byoo is detected, and a landing on it is refused, never overwritten; nothing moves state between systems except a declared action | Tests of an outside change on each representation; inspection |
| R-8 | The trajectory keeps each AICC pass, attributes only the actions byoo mediated, and records outside changes as observations | A test that runs ask, conform, revise, conform, accept with an outside change between |
| R-9 | Each of the four representations passes the shared contract suite, runs its example through the command line and MCP, works at a store location the user supplies, and has a guide | The suite and end-to-end tests per representation |
| R-10 | SCAT's behaviour is preserved; any changed SCAT test is listed and approved | SCAT's suite in CI |
| R-11 | Simpler, measured (OD-3): fewer core lines than at M3 (14,998 in `src/byoo` at `5dc1b1a0`); no runtime dependency beyond the MCP SDK, which byoo may rely on for compatibility with other agentic systems (at M3 the core had two, pyshacl and rdflib, and the surface had MCP); and each process entry shorter than at M3 (agentic 258, light 255, heavy 358) | The count script and the dependency lists at M3 and at the end |
| R-13 | Each pattern example of D-11 runs end to end through the command line and MCP: OB-CAIE's six steps with each sign-off held by its role and coverage recomputed from the record; the CA/CP loop run at least twice, once with concurring and once with contradictory evidence, across at least two persistence points; neither adds code to the core | End-to-end tests; the import-graph and count checks of R-1 and R-11 |
| R-12 | Hard-to-undo choices come from recorded trade studies; work is test first, in small units, through the gates | D-2; review of the merges |

## Definition of good

- An organisation writes its protocols as lifecycles with AICC loops over its own domain, wherever that domain lives; each actor sees what is admissible and why; the properties hold under every mediated action, and outside changes are noticed rather than overwritten. byoo is smaller and clearer than before.

## Definition of good enough

- R-1 to R-13 met; D-0 to D-11 complete.

## Definition of done

Good enough is met, no open item remains unresolved, and the supervisor has accepted the work by the record above.

## Agent's defaults

- D-0, D-1 and D-2 come before any change to the code; the work breakdown is planned from them *(default)*.
- Authority is declared per kind of fact (a record type, or part of one), not per record; D-0 and D-2 may refine the grain *(default)*.
- R-11 counts the core without the four representation implementations, whose lines and dependencies D-8 reports beside it *(default)*.
- SQLite and MongoDB are tested against real local stores, not mocks *(default)*.
- `gds-core` and the tools of D-2 are chosen by study, not assumed *(default)*.
- The rules themselves stay out of scope as governed actions (the non-goal on changing the ontologies) *(default)*.
- WP6e's harness and security fixes, already built, land before this mission starts *(default)*.
- The pattern examples are synthetic and borrow structure only: the OB-CAIE example uses its own small domain, not the paper's measles case verbatim; the DEER and CA/CP example uses its own small design, not the ADCS demo's files *(default)*.
- The MCP SDK stays in the surface package, as now, unless D-2 finds the core needs it; either way it is the only runtime dependency the core and surface may add *(default)*.
- The command is `byoo` (WP7-decisions, 25 Dec) *(default)*.

## Open decisions (for the supervisor)

- **OD-1. Decided (Fri 25 Dec 2026, 09:51).** The first mission closes at its next milestone without WP6e's runs; WP6e and the rest of WP7 move here.
- **OD-2. Decided (Fri 25 Dec 2026, 09:58).** RDF, SysML v2, a local MongoDB and a local SQLite, all usable; stores may be remote; permissions by state and role; identity deferred.
- **OD-3. Decided (Fri 25 Dec 2026, 09:58).** A measured simplicity bar (R-11).
- **Agent's defaults**, as one item.
