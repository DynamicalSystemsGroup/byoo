# WP14c: Scope of work: the functional architecture candidate

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham (the chief engineer) |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev` |
| **Approval record** | His verbal approval, quoted with its time in `work-packages/WP14c-decisions.md` |
| **Acceptance record** | His verbal acceptance, quoted with its time in the same file. It closes the functional part of M5; a pull request to `main` is opened only when he asks |
| **Inputs** | `MISSION-2.md`; his directions and rulings of 26 Dec from 08:48 in `MISSION-2-decisions.md` and `WP14c-decisions.md`; WP14b's spec, glossary and figures as the starting draft; WP13's records as input, not as a base to keep |
| **Precondition** | Met: WP14b accepted (`WP14b-decisions.md`, 10:27) |

G, D and R ids are local to this document.

## Purpose

The architecture is rebuilt level by level: conceptual, functional, logical, physical. The previous iteration went from functional requirements straight to logical blocks and contracts, and that is where it became muddled. This package, treated as a sub-mission, locks in the functional level. It delivers a candidate the chief engineer can accept as his functional architecture, internalised, documented and encoded, and suitable for defining the logical architecture.

## Goals

- **G1. Conceptual architecture.** What byoo is, to a layman and to a control engineer; the world, the model and the observer; what the world admits against what the protocol permits; the four architecture levels.
- **G2. Functional architecture, mathematically consistent.** The parts as independent policies, and couplings as optional cross terms layered on them; state space, laws of motion and domain dynamics; the observer and its belief; world-admissible and protocol-admissible actions; identity, attribution and permission by role; losses, estimates and measurements; logging as the system's record of its own behaviour; one step and a trajectory, as a discrete event system. Every part but the domain and process may be null. Every function and data type has a tier: abstract (the base's), concrete (a class's) or bound (an instance's).
- **G3. Blocks and wiring rules.** One step as explicit blocks of logic with typed ports, and the rules for which wires may exist and what each carries.
- **G4. Canonical-form cooperative potential game.** The architecture reads as one, with agent types defined by roles (one type when there are none) and a potential built from the losses (constant when there are none). It states what an instance must supply (policies and plant dynamics) for standard stability and convergence results to apply, derives no new results, and claims no guarantee. A game is analysed by both the expected and the measured change in its losses.
- **G5. One vocabulary and traceability.** One binding of each term to a symbol and an interpretation, in canonical control and game language first, with a crosswalk to the other vocabularies; requirements tables tracing the functional architecture to the conceptual one.
- **G6. Diagrams.** Block diagrams, the multi-agent influence diagram mapped to its computation DAG, and the tiers.
- **G7. Executable specification and conformance battery.** An encoding of the architecture with a battery of conformance tests.
- **G8. The case.** A reading guide mapping each of his directions to where it is stated, drawn, tabled, encoded and tested.

## Rulings and directions the work follows

His rulings and directions of 26 Dec (both decisions files) prevail over `MISSION-2.md` and the records where they differ. Those that shape the candidate most:

- Only the domain and process ontologies are required. Every other part may be null and the reference architecture still works: with no roles the agents are homogeneous; with no logging rules the writes to the systems (a database, a git repository) suffice and byoo's own log is deemed redundant. Roles, metrics and logs are expected to be layered in as a real system needs them, never forced.
- A role grant may name a lifecycle stage (Δ-1).
- An empty role policy means one role, none, held by every verified actor, who may take any afforded action; so the role–process coupling is optional (Δ-2).
- The domain ontology can declare its dynamics: what can change, by byoo or outside it (Δ-18).
- A loss may read case positions as well as domain facts (Δ-3).
- The estimate and the measurement are held apart (Δ-12). The estimate is the loss a proposed action would produce, and with it the change in loss conditioned on that action. It writes nothing to the shared state, and the logging policy may record it as the action's justification. The measurement is the current state's loss: an on-demand action whose landing writes to the shared state, and which the process may require.
- The base always supports a verbose mode that persists the raw event log, every landing included, and that can be turned off because of volume; it may run in production. Logging rules are independent of it. So every landing is logged whenever the verbose mode is on or a logging policy names it (Δ-16; OD6).
- Roles reach the domain only through the process (08:48).
- The encoding is byoo's own, checked by GDS (Δ-6). SysML v2 tools may express and test it. Neither these nor `gds-core` become dependencies of the shipped package.
- When in doubt, an alternatives analysis or trade study settles the choice, against criteria traced to the mission or his directions; `tradespace` may help.
- The executable specification runs in a controlled uv environment. The SysML v2 tools are read from fresh clones of `sysml-toolkit` and OpenSysML at recorded commits, not from the read-only reference clones.

## Non-goals

- The logical architecture (modules, contracts, interfaces) and the physical architecture (the package's base classes). Both wait for his acceptance.
- Any dependency of the shipped package on `gds-core`, SysML v2 tools or `tradespace`.
- Guarantees of stability or convergence for any instance, and new stability or convergence results.
- Editing `MISSION-2.md`, WP13's records or the contracts. Departures are listed (R-12).
- Opening `dsg-ant-private`.

## Deliverables

Under `notes/mission-2/functional/` unless stated.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `conceptual.md`: the conceptual architecture, each statement with an id | G1 |
| D-2 | `spec.md`: the functional architecture as mathematics, its game reading, and the list of departures from `MISSION-2.md` and the records. It supersedes `math-spec.md`, which stays as WP14b's record | G2, G3, G4 |
| D-3 | `glossary.yaml` and the `glossary.md` generated from it: the locally authoritative binding of term, symbol and interpretation, with "also known as x in y" entries (records, `gds-core`, SysML v2, control, games, influence diagrams). Kept current as the work goes | G5 |
| D-4 | `requirements.yaml` and the `requirements.md` generated from it | G5 |
| D-5 | The executable specification at `spec/functional/` (repository root, outside the shipped package): blocks, ports, wires, data types and tiers; the worked examples; the synthetic game instance | G3, G4, G7 |
| D-6 | The conformance battery at `tests/functional/`, run by `scripts/check.sh` and CI with the `spec` dependency group synced | G7 |
| D-7 | `figures/`, generated from D-5 | G6 |
| D-8 | `README.md`: the case | G8 |
| D-9 | `trades/`: the alternatives analyses and trade studies made along the way | G7 |
| D-10 | `work-packages/WP14c-review.md`: the fresh review, the derivation trials, the mission amendments for his approval, and the ACE's recommendation | all |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Mathematical consistency: every symbol defined once, with its type, before use; every map's domain and codomain agree with its uses; no contradictions | Fresh reviewer |
| R-2 | The glossary binds: every defined term and symbol in D-2 and D-5 is in D-3; no term has two symbols and no symbol two terms; every "also known as" names its source | Test over D-2, D-3 and D-5 |
| R-3 | D-5 has one source of truth, authored in byoo. Its form (typed Python, SysML v2 text, or one derived from the other) is the first trade study's choice | Fresh reviewer, against D-9 |
| R-4 | Every block has typed ports; on every wire the source and target types match | Test over D-5 |
| R-5 | Every block, port and type has a tier. Each worked example, with one instance of it, fills every concrete slot, binds every bound one, and fills nothing abstract | Test over D-5 |
| R-6 | One step is acyclic; the unrolled trajectory is acyclic, its only cross-step wires those D-2 names | Test over D-5 |
| R-7 | All of D-5 translates into a `gds-core` GDSSpec that passes `gds-core`'s verification. Any SysML v2 form parses, resolves and validates, and its constraints verify | Tests |
| R-8 | Traceability: every requirement traces to a conceptual statement and to a block or wire; every conceptual statement, block and wire traces to a requirement | Test over D-1, D-4 and D-5 |
| R-9 | D-7 regenerates from D-5 with no difference, and the influence diagram's nodes and arcs map onto the step DAG's blocks and wires | Test |
| R-10 | The game reading maps the architecture to players, admissible actions, dynamics and a shared potential, states what an instance must supply, and defines expected and measured change. On the synthetic instance, with stated policies and dynamics, both analyses run | Fresh reviewer; test |
| R-11 | The worked examples (a minimal class with only the domain and process ontologies, WP14b's letter-of-support class, and two catalogue classes, all synthetic) together exercise null roles, metrics and logging, a stage-named grant, an empty role policy, a loss reading a case position, a measurement action and a logged estimate, and pass R-4 to R-9 | The battery |
| R-12 | Every departure from `MISSION-2.md` or the records is listed in D-2 with what it changes and the ruling behind it; the mission amendments are presented in D-10 | Fresh reviewer |
| R-13 | Suitability for the logical level: from D-1 to D-4 and the examples' plain-language descriptions alone, a fresh agent derives a logical block list and wire table for two worked examples. It passes when a trial invents no block, wire, type or tier | Trials in fresh agents, recorded in D-10 |
| R-14 | D-8 maps every direction and ruling of his of 26 Dec from 08:48, in both decisions files, to where it lives | Fresh reviewer |
| R-15 | `scripts/check.sh --full` passes and Linux CI is green on the head of `dev` | Both outputs, cited in D-10 |

## Definition of good

He reads the case, finds each of his statements in the maths, a diagram, a table, the encoding and a test, and moves to the logical architecture without a question about what the functional architecture is.

## Definition of good enough

- D-1 to D-10 exist.
- R-1 to R-15 hold on a fresh reviewer's report and the battery.
- Every finding is fixed, or ruled out of scope with a reason.
- The ACE recommends acceptance in D-10.

## Definition of done

Good enough is met, no open item remains unresolved, and he has accepted the work by the acceptance record above.

## Agent's defaults

- *(default)* Execution follows `ORG.md` and `AGENTS.md`; a full fresh review runs before D-10.
- *(default)* The first trade study expresses one block and one wire in SysML v2 and in `gds-core`, and settles D-5's form (R-3). Tools are pinned in `uv.lock` in a `spec` dependency group, never installed with bare `pip`, and `sysml-toolkit`'s bindings never come from PyPI's `sysmlv2`, an unrelated placeholder.
- *(default)* The deltas that are only about terms are settled in D-3: Δ-9 (the decision's influence-diagram reading), Δ-10 (the admissible input constraint) and Δ-17 (exogenous signal against disturbance). Δ-15 (where losses are computed) is settled in D-2 with Δ-12.
- *(default)* The verbose mode is on unless an instance turns it off.
- *(default)* WP15 to WP17, and the logical part of M5, are re-planned after his acceptance.
- *(default)* The ACE reports to him only at the gate, to offer a PM session, or when the problem itself must change.

## Open decisions (for the supervisor)

- **OD5.** The Agent's defaults above, approved or changed as one item. (OD1 to OD4 and OD6 are decided: see Rulings and directions.)
