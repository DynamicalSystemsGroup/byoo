# Mission 2: scope of work for the refactor of byoo to its core concepts

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this mission is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Approval / acceptance record** | Verbal, in chat, quoted verbatim with the time in `work-packages/MISSION-2-decisions.md`, as OD-7 of the first mission set *(default)* |
| **Home** | `DynamicalSystemsGroup/byoo` (public) |
| **Starting point** | `main` after M3 (PR #15), with `dev`'s later work as it lands |
| **Inputs** | `notes/inputs/next-mission-directions.md` (the chief engineer's words, verbatim); BlockScience's published work on GDS, MAIDs among it (read in D-0); `notes/inputs/prior-art-survey.md` (eBike's ASK, INGEST, CONFORM, CONFIRM loop and its GDS primer; `gds-core`); the first mission, `MISSION.md`, and its records |
| **Decisions** | `work-packages/MISSION-2-decisions.md` *(default)* |

## Purpose

byoo works, but its code says more than its idea. The idea is a generalised dynamical system (GDS), in control-theoretic terms ("Directions" 6):

- the **domain ontology** holds the **state space** X. The state may live in more than one persistence point (a git repository, a Flexo MMS instance, one or more databases), each with its own read, write and execute affordances. byoo does not assume unilateral control of the systems it reads and writes: others change them too. Every fact has exactly one authoritative source, and records refer to it where they can; byoo's own state is an **observer** of the world, an imperfect picture it knows to be imperfect ("Directions" 7);
- the **process ontology** is a control, or coordination, system: in each context it exposes the **admissible actions** and guidance for their use, so that distributed actors act according to a specified strategy. An action is admissible when the actor's permissions, the lifecycle stage and the affordances of the systems it reads and writes all allow it;
- the base applies an admitted action, checks that the result is in X, and keeps the trajectory. byoo is, in effect, a GDS wrapper.

The first mission built this for three process entries and three domains, all in RDF, and the process side grew many concepts of its own. The chief engineer's real workflows have a common shape: a **lifecycle** state machine decides which rules are in effect and which tools are allowed, and the work within a stage is an **AICC loop** (ask, ingest, conform, confirm), a handshake between the actor who owns a record's substance and the actor who owns its form ("Directions" 1 and 2).

This mission refactors byoo so that its code matches that idea and is generally applicable: process ontologies built from two opinionated building blocks, lifecycle and AICC; what may be written is limited by the lifecycle stage and the AICC step; and nothing in the contracts assumes the domain is RDF. It must leave byoo simpler, not larger: "as simple as possible but no simpler" ("Directions" 4). It comes before the documentation site (#32) and the PyPI release (#31).

## Goals

- **G1. The formalism, in the code.** The base's core concepts are the dynamical system's: a state space, an admissible action space that depends on the context, a mechanism that applies an admitted action, and the trajectory. The context is the state, the actor's role, the lifecycle stage and AICC step, and the affordances of the persistence points involved; permissions depend on the state and the actor's role only ("Directions" 3 and 6; OD-2). Asked in a context, byoo answers with the admissible actions and the guidance for their use. Every other concept of today's base is kept, made a building block, moved out of the core, or removed, each by a recorded decision.
- **G2. The lifecycle building block.** A lifecycle state machine is instantiated directly with byoo: its stages, its transitions with their deciders and guards, and per stage the rules in effect and the actions allowed.
- **G3. The AICC building block.** An ask, ingest, conform, confirm loop is instantiated directly with byoo, over a target in the domain. *Conform* produces candidate records that provably meet the stated admissibility criteria; *confirm* produces views of them and asks the actor to accept or revise, until they sign off. An AICC loop can run inside a lifecycle stage.
- **G4. The drill-down, as the coupling rules.** What may be written or changed is limited as a function of the lifecycle stage and of the AICC step, stated in the domain's own language (for RDF, SHACL and SPARQL). This is the general way of stating coupling rules between the process and the domain.
- **G5. Contracts that do not assume RDF, over several persistence points.** The domain side is factored behind a clear interface contract whose errors are typed, so that a conformance finding (the content does not meet the domain's rules) is always told apart from a bug in the code ("Directions" 5). A domain ontology encodes the persistence points that exist, the read, write and execute affordances of each, and which one is the authority for each kind of fact, without more machinery than that ("Directions" 6 and 7). byoo's copy of a fact is an observation of its authority, not a second source of truth. The contract holds for any representation of the state, for stores local or remote, and for state that other systems also change. Four representations are usable, to force the contracts to be generic (OD-2): RDF, SysML v2 textual notation (`*.sysml` files), a local SQLite database, and a local MongoDB.
- **G6. The examples use the building blocks.** The registry's process entries (agentic, heavy, light) are rebuilt from lifecycle and AICC; the domain entries (SCAT, ANT, glossary) run on the refactored base; and each of the other three representations runs an example pairing end to end.
- **G7. Simpler.** byoo is easier to read, maintain, use and extend than at M3, with few dependencies, each a trusted library ("Directions" 4).

## Non-goals

- **The documentation site (#32) and publishing on PyPI (#31).** They follow this mission.
- **Generality beyond lifecycle and AICC.** No general workflow engine, BPMN, or third building block.
- **New operations on the surface.** The command line and MCP server are adapted to the refactored base; they gain no operations beyond what the building blocks need.
- **Keeping today's Python interfaces.** Nothing is published, so interfaces may change; SCAT's user-facing behaviour is still preserved (R-8).
- **A graphical interface, a live hosted service (#34), performance work.**
- **The corpus catalogue and other new domains**, beyond the representation cases of G5.
- **Control of the systems byoo reads and writes, and a synchronisation engine.** byoo does not lock or administer them: it reads each as it is, acts within its affordances, and refuses rather than overwrites when a system changed under it. Any synchronisation a pairing needs between sites is part of its process ontology, as declared actions, never a hidden mechanism of byoo ("Directions" 7).
- **Identity** (OD-2). For now an actor's identifier is a GitHub handle, and the user brings their own credentials for any other system they need to create, read, update, delete or execute in; byoo stores and manages no such credentials. The identity concept is deferred.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-0 | **The research spike**, first and considerable ("Directions" 6): BlockScience's GDS work, MAIDs (multi-agent influence diagrams) among it; `gds-core` and eBike's framework with its GDS primer; Flexo MMS; SysML v2's textual notation and its tools; affordance and permission models for systems byoo does not own. A research record says what each source offers byoo and what the concept audit and the trade studies should take from it | G1 to G5 |
| D-1 | **The concept audit.** Each concept of today's base and contracts, with its disposition (core, building block, optional module, removed) and its reason, and the measurements the simplicity check uses at M3 | G1, G7 |
| D-2 | **Trade studies**, before the choices they settle: how process ontologies and the blocks are declared (the standard library, pydantic, attrs, msgspec, an existing state-machine library) *(default list)*; the state-space interface and the drill-down across the four representations; the relation to `gds-core` (an adapter, a dependency, or none); each tool for the non-RDF cases | G1 to G5, G7 |
| D-3 | **The contracts, rewritten**: the process contract in terms of the two blocks, the representation-neutral domain contract with its persistence points and their affordances, and the drill-down | G1, G4, G5 |
| D-4 | **The refactored base**, with the lifecycle and AICC blocks and their nesting | G1 to G4 |
| D-5 | **The four representations, usable**: RDF, SysML v2 text, SQLite and MongoDB, each with an example pairing, its surface support and a guide; and one example whose domain spans more than one persistence point | G5, G6 |
| D-6 | **The examples, rebuilt**: agentic, heavy and light from the blocks; SCAT, ANT and the glossary on the new base | G6 |
| D-7 | **The surface, guides and reference, adapted** where they describe the base or process authoring | G6 |
| D-8 | **The simplicity record**: the measurements of D-1 repeated at the end, with the reasons for any growth | G7 |
| D-9 | **Decisions log and work breakdown** | process |
| D-10 | **WP6e and the rest of WP7, carried from the first mission (OD-1)**: user tests on the rebuilt examples, onboarding and the remaining documentation | G6 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The base's core imports no RDF or SHACL library. RDF support is one implementation of the domain contract, beside the other three | An import-graph test over the core |
| R-2 | Every example process ontology is declared by instantiating the lifecycle and AICC blocks | Inspection of each entry, and a test that assembles each |
| R-3 | The actions admitted are a function of the lifecycle stage, the AICC step, the state of the records touched, the actor's role and the affordances of the persistence points involved, and of nothing else | Tests that vary each input alone, and a test that no other input changes the answer |
| R-3a | Asked in a context, byoo returns the admissible actions, each with its guidance | A test per example: the answer in two contexts differs as declared |
| R-4 | A write outside what the current stage and AICC step allow is refused, with a reason naming both, in every representation | One contract test suite, run against each of the four representations |
| R-5 | Each of the four representations is usable: it passes the same contract test suite, runs its example pairing end to end through the command line and the MCP server, and has a guide a user can follow | The suite, the end-to-end tests through the surface, and a guide walk per representation |
| R-5a | The domain interface's errors are typed: a conformance finding and a failure of the code are distinct types, and no code failure is ever reported as a finding or a finding as a code failure | A contract test, run against each representation, that plants each kind and checks how it is reported |
| R-5b | No part of the core assumes the store is local: a store is reached through a connection the user supplies, and a store at a non-default location works the same | Inspection of the interface, and a test that runs the contract suite against a store at a supplied location |
| R-5c | A domain ontology can declare more than one persistence point, each with its read, write and execute affordances. An action that needs an affordance a point lacks is refused, naming the point and the affordance; a change made outside byoo is seen at the next read and is never overwritten | A pairing over two persistence points of different representations; a test of a missing affordance; a test of an outside change |
| R-5d | Each kind of fact in a domain ontology has exactly one declared authoritative persistence point. byoo's copy of a fact records where and when it was observed, and refers to its authority where the representation allows. Nothing in the core copies state between persistence points except a declared action of the process ontology | Assembly refuses a kind of fact with no authority or with two; a test reads the observation's source and time back; an inspection and a test that the core moves no state between points on its own |
| R-6 | An AICC loop records each revise round, so that what was asked, conformed, shown and decided can be read back | A test that runs ask, conform, revise, conform, accept, and reads the rounds back |
| R-7 | Each concept the audit (D-1) removes or moves out of the core is gone from the core, and each one it keeps is used by an example | Inspection against D-1; a test that each kept concept is reached by an example |
| R-8 | SCAT's behaviour is preserved: SCAT's test suite passes (5,759 passed, 26 skipped at M3), and any changed test is listed with its reason and approved | CI, and the list in D-9 |
| R-9 | Choices that are hard to undo (the declaration form, the state-space interface, dependencies the interfaces lean on, the non-RDF tools) are made by a recorded trade study over trusted, available tools, reuse included | D-2 |
| R-10 | Simpler, measured (OD-3): the core ends with fewer lines than at M3 (14,998 lines of Python in `src/byoo` at M3's head, `5dc1b1a0`), no more runtime dependencies than at M3 (two), and each process entry shorter than its M3 version (agentic 258, light 255, heavy 358 lines) | D-8: the same count script run at M3 and at the end |
| R-11 | The surface's operations all run through the refactored base, which holds no vocabulary of any entry | The surface's tests and the vocabulary scan |
| R-12 | Work proceeds test first, in small units, through the gates (macOS sharded gate and Linux CI) | Review of the breakdown and the merges |

## Definition of good

- A person writing a new tool instantiates a lifecycle, puts AICC loops in its stages, says what each step may write in their domain's own language and where the state lives, and has a working tool, whether the domain is RDF, SysML v2, a database, a document store or several of these at once. A reader sees the dynamical system in the code. byoo is smaller and clearer than before.

## Definition of good enough

- R-1 to R-12 (with R-3a, R-5a, R-5b, R-5c and R-5d) met; D-0 to D-10 complete.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the record above.

## Agent's defaults

- This scope is a new mission document, `MISSION-2.md`, with its decisions in `work-packages/MISSION-2-decisions.md`, approved verbally as the first mission was *(default)*.
- The first package is D-0, the research spike, then D-1 (the concept audit) and D-2's trade studies, all before any code changes; the work breakdown is planned from them *(default)*.
- R-5d declares the authority per kind of fact (a record type, or a part of one where a representation splits it), not per individual record; D-0 and D-2 may refine the grain *(default)*.
- D-1's dispositions come to the chief engineer for approval as one item, as a decision gate, before the base is changed *(default)*.
- The tool candidates listed in D-2 are a starting list; each study may add or drop candidates *(default list)*.
- The SQLite and MongoDB cases are tested against real local servers or files, not mocks, with the CI setup (for example a MongoDB service container) chosen in D-2 *(default)*.
- R-10's core is the base without the four representation implementations, which sit beside it; each implementation's lines and dependencies are reported in D-8 next to the core's, so growth there is visible *(default)*.
- R-10's process entries are measured in the lines of their process declaration modules (`agentic_entry/process.py`, `ant_entry/process.py`, `scat_tools/process/instance.py` at M3) *(default)*.
- "Usable" for a representation means R-5: the contract suite, the example end to end through the surface, and a guide *(default)*.
- Whether byoo depends on `gds-core` is settled by D-2's study, not assumed: the first mission's default (no dependency, a later adapter) is reopened *(default)*.
- The surface keeps the `byoo` command name (WP7-decisions, 25 Dec) *(default)*.
- WP6e's harness and security fixes, already built, land before this mission starts; its user tests are a package of this mission (OD-1) *(default)*.
- The test suite is refactored with the code: tests of removed concepts are removed with them, listed in the unit that removes them *(default)*.
- R-1 reads "the interface contracts do not assume the domain ontology is rdf based" as: the core imports no RDF or SHACL library *(default)*.
- R-6 reads "accept or revise until they are ready to sign off" as: each revise round is kept, so the trajectory shows how the record reached sign-off *(default)*.
- R-8 carries the first mission's regression oracle (its R-4): SCAT's behaviour is preserved *(default)*.
- R-12 carries the gates and the small-units practice of the first mission's build *(default)*.
- D-7: the surface, guides and reference are adapted within this mission, so nothing describes a base that no longer exists; the documentation site's cleanup (#32) stays separate *(default)*.

## Open decisions (for the supervisor)

- **OD-1. Decided (Fri 25 Dec 2026, 09:51).** The first mission closes at its next milestone without WP6e's runs; WP6e and the rest of WP7 move into this mission and run on the rebuilt examples.
- **OD-2. Decided (Fri 25 Dec 2026, 09:58).** RDF, SysML v2, a local MongoDB and a local SQLite, all usable, to force the contracts to be generic; stores may also be remote; permissions are state- and role-based; identity is deferred (an actor is a GitHub handle; the user brings their own credentials for other systems).
- **OD-3. Decided (Fri 25 Dec 2026, 09:58).** Measured: the core smaller than at M3, its runtime dependencies no more than at M3, and each process entry shorter than its M3 version (R-10).
- **Agent's defaults**, as one item.
