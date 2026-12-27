# WP14b: Scope of work: the mathematical specification of the functional architecture (phase 2, before M5 closes)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP14b-scope-of-work.md`, on `dev` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP14b-decisions.md` |
| **Acceptance record** | The ACE's acceptance in the same file, on a fresh reviewer's report. The chief engineer then reads it at M5, which stays his |
| **Governing documents** | `MISSION-2.md` (D-2, R-4, R-7, R-8, R-16, R-17, G2 to G5, G9) governs; the chief engineer's direction of 26 Dec 09:05 (`MISSION-2-decisions.md`) sets the frame; WP13's and WP14's records under `notes/mission-2/architecture/` are what is formalised |
| **Precondition** | WP14 accepted (`WP14-decisions.md`, 53ac58d4) |

**Numbering.** G, D, R and OD ids are local to this document; "mission R-n" and so on are `MISSION-2.md`'s; "F-", "LB", "CA-" and "C-" ids are the architecture records'.

## Purpose

The functional architecture was written in prose and tables. The chief engineer cannot judge from them whether the parts cohere as a system. This package states the functional architecture as a multi-agent dynamical system in the Generalized Dynamical Systems (GDS) formalism that DSG's `gds-core` implements, so that a class can be drawn as a multi-agent influence diagram and mapped to a computation DAG, and so that the package architecture can be evaluated against it at M5.

## Goals

- **G1. The objects.** Each of the five parts as a mathematical object in his frame: the domain ontology as the state space, the process ontology as the laws of motion with its lifecycle state, the metric vector as non-negative surrogate losses, the logging policy as an event trigger and a log map building a trajectory, the role policy as populations of actors and the admissible actions per role.
- **G2. The couplings as cross terms.** Each of the six couplings as a declared dependency between two parts' maps, absent when not declared, with the indirect reach of the role policy into the domain derived.
- **G3. One step and a trajectory.** The step map of one action (identify, the two checks, the estimate, decide, land, log), with refusals, outside change and the stale test, and the trajectory it generates.
- **G4. The influence diagram and the DAG.** How to draw a class as a multi-agent influence diagram, and how that diagram maps to a computation DAG, within one step and unrolled in time, with the acyclicity argument.
- **G5. The correspondence and the deltas.** A table from each object to the records' ids and to `gds-core`'s vocabulary, and a list of every place where his frame and the records differ, each as a decision for him.
- **G6. One vocabulary, and the system as a cooperative game** (amended 26 Dec 09:40; extended by his directions of 09:43, 09:50, 09:53, 09:54 and 10:01, each recorded in `WP14b-decisions.md`). A canonical glossary in control-theory, cooperative-control and potential-game terms, with a crosswalk to each source's names; and, in the spec, agents acting on observations that may be stale with outcomes that may differ from their estimates, identity kept at the boundary, and a class as typed policies that, once they type-check, instantiate a cooperative game.

## Non-goals

- Code, tests or a dependency on `gds-core` (a dependency is excluded by the mission; whether to revisit that is a delta for him, not this package's call).
- Changing `MISSION-2.md`, the contracts or WP13's records; differences are listed (G5), not applied.
- Physical choices, simulation, or proofs beyond the acyclicity and factorisation arguments the DAG needs.
- Opening `dsg-ant-private`; reference clones are read by file reads only.

## Deliverables

| Id | Deliverable | Goals |
|---|---|---|
| D-1 | `notes/mission-2/architecture/math-spec.md`: sections for G1 to G6 | G1 to G6 |
| D-2 | Two figures under `notes/mission-2/architecture/figures/`: the class as an influence diagram over one step with its arcs into the next (amended 26 Dec, `WP14b-decisions.md`), and the computation DAG of one step with GDS roles | G4 |
| D-4 | `notes/mission-2/architecture/glossary.md`: the repository's canonical glossary in control-theory, cooperative-control and potential-game terms, with a crosswalk to the records, `gds-core`, the influence diagram and terms.md (amended 26 Dec 09:40) | G6 |
| D-3 | `work-packages/WP14b-review.md`: the fresh review and the acceptance basis | all |

## Requirements

| Id | Requirement | Checked by |
|---|---|---|
| R-1 | Every symbol is defined once, with its set or type, before it is used | Reviewer reads the definitions table against the text |
| R-2 | Every object and map traces to the records' ids and, where one exists, to a `gds-core` term with its file | The correspondence table (G5), checked by the reviewer against the records and the clone |
| R-3 | Where his frame and the records differ, the spec states which it follows, and lists the difference with the records it would change; it follows the records unless he has ruled, and never silently picks one (amended 26 Dec 09:40) | The delta list, checked by the reviewer |
| R-4 | The DAG mapping is constructive: from a class's declarations alone, the nodes and edges are determined | The reviewer derives the diagram for one catalogue class from its declarations |
| R-5 | The records-only gate: `ruff format --check .`, `tests/architecture` and `tests/close`, Linux CI green | The gate |

## Definitions of good and good enough

- **Good:** he can read the spec and the two figures and decide at M5 whether the package architecture realises the functional architecture.
- **Good enough:** D-1 to D-4 exist (D-4 by the amendment of 26 Dec 09:40); R-1 to R-5 hold on the reviewer's report; no reviewer finding left without a disposition; the ACE's recorded acceptance.

## Agent's defaults

- *(default)* Package id WP14b, phase 2, held inside M5; no change to WP15 to WP17.
- *(default)* Notation: $\xi$ for domain state, $\sigma$ for case position, $u$ for an action, $\alpha$ for an actor; time indexed by events.
- *(default)* The ACE writes D-1 and D-2 (they rest on the whole of this session's architecture work); a fresh agent reviews.
