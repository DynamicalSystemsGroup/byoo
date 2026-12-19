# Mission: scope of work for BYOO, an abstract base for ontology-governed models, derived from SCAT

| | |
|---|---|
| **Status** | Draft v2 for the supervisor's review. Not approved. Approved only by the recorded act below. |
| **Supervisor (accountable)** | mzargham |
| **Approval / acceptance record** | To be decided (OD-7) |
| **Home** | `DynamicalSystemsGroup/byoo` (public) |
| **Source** | `DynamicalSystemsGroup/scat-tools` and `scat-template`, branch `dev` (scat-tools `ae1ba7d`) |
| **Inputs** | `notes/inputs/trade-study-abstract-vs-fork.md`; `notes/inputs/commonality-review-process-logic.md`; `mzargham/ant-rdf` |
| **Decisions** | `work-packages/MISSION-decisions.md` |

## Purpose

We keep building tools of one kind: a model of some domain, created and maintained through a governed process (SCAT, ant-rdf, and next the corpus catalogue). Each time, the domain and the process are fused with the machinery, so every new domain means a new tool.

This work package separates them. The base is a **generalised dynamical system** with no content of its own:

- The **domain ontology** characterises the **state space**: what a model may contain. It includes types, constraints, templates, guidance and rules.
- The **process ontology** characterises the **admissible actions**: how a model may change, when, and by whom. It includes the lifecycle, transitions, statuses, roles and permissions.
- The **base** holds the separation and the mechanism. Given a state and a proposed action, it checks that the action is admissible, applies it, checks that the result is in the state space, and keeps the trajectory. It includes a generic identity-and-permission construct, but **no policy**.

A **concrete tool** is the base with an instance of each ontology as parameters: `Base[process, domain]`. A **model instance** is a trajectory produced by running that tool's process.

SCAT is the most mature of these tools, so the base is derived from it. Two pairings test the claim. **SCAT** must still work. **ANT** must carry any material-semiotic reading, and it differs from SCAT enough to force real generality.

## Goals

<!-- Feasible set: what must be achieved. -->

- **G1. The base.** It takes a process ontology and a domain ontology as parameters, and holds no process content, domain content or policy.
- **G2. The two contracts.** It is defined what a process ontology and a domain ontology must each supply. A pairing is checked when the tool is assembled: each instance is well formed, and the pair is compatible, meaning every admissible action keeps the model in the state space or is refused.
- **G3. SCAT as a pairing.** SCAT's process and domain, expressed as ontology instances, run on the base with SCAT's behaviour preserved.
- **G4. ANT as a pairing.** Any material-semiotic reading can be done in a tool assembled from a conformed ANT domain ontology and a process ontology suited to it. The ANT ontology may be re-implemented to conform.
- **G5. The architecture, documented.** The base, the two contracts and the two pairings are described at the level of logic, well enough to assemble a third pairing (e.g. the corpus) from the documentation.

## Non-goals

<!-- Feasible set: the boundary. Keeps the package small. -->

- **Generality beyond the two pairings.** The contracts need be only as expressive as SCAT and ANT require. The corpus tests that later.
- **The corpus catalogue** itself.
- **ant-rdf's tooling** (CLI, compilers, briefs, wiki): neither replaced nor matched.
- **e-bike, AICC or `dsg-governed-*` processes.** They may become process-ontology instances later, but not in this package.
- **Changes to SCAT's user-facing behaviour**, guide content or field practices (consent, attribution, facilitation).
- **New interfaces, performance work and releases.**

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Commonality/variability record.** What in SCAT is mechanism, what is domain and what is process, plus what ANT requires that SCAT lacks. The work breakdown is planned from this, not from this scope. | G1–G4 |
| D-2 | **The two contracts and the assembly checks** | G2 |
| D-3 | **The base** | G1 |
| D-4 | **SCAT pairing:** SCAT's process ontology (stages, transitions, statuses, permissions) and domain ontology (types, templates, guidance, rules), plus regression evidence | G3 |
| D-5 | **ANT pairing:** a conformed ANT domain ontology, a process ontology for it, an alignment back to ant-rdf's terms, and at least two ant-rdf worked cases read in the tool | G4 |
| D-6 | **Storage trade-off record.** How source content, any local Markdown cache, the canonical rendered model and the trajectory are stored, and why, against UX, performance, verifiability and traceability. | G1, G3 |
| D-7 | **Architecture note:** base, contracts and pairings at the level of logic | G5 |
| D-8 | **Decisions log**, and the work breakdown that follows approval | process |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The base's code holds no vocabulary from either pairing (no stage names, statuses, roles or node types) | Script: grep the base for each instance's terms |
| R-2 | The base holds no policy. Every permission, attestation or decider rule is declared in a process ontology and enforced by the base's generic mechanism | A test pairing with a different rule behaves accordingly |
| R-3 | Assembly rejects a malformed process ontology, a malformed domain ontology and an incompatible pair, each with a stated reason | Tests with deliberately broken instances |
| R-4 | The SCAT pairing passes SCAT's existing test suite; any changed test is listed with its reason and approved | CI; list in D-8 |
| R-5 | The ANT pairing is assembled with no change to the base's code | `diff` of the base across D-5 |
| R-6 | ANT readings are preserved: every ant-rdf term used in the worked cases maps to the conformed ontology, and observer-relative readings survive | Alignment in D-5; inspection against ant-rdf's briefs |
| R-7 | Storage choices come from recorded trade-offs; the base does not hard-wire SCAT's Markdown vault unless D-6 justifies it | D-6 |
| R-8 | Every element of D-7 is traced to where it lives in the code and to the instance data that uses it | Inspection |
| R-9 | Work proceeds by test-driven, behaviour-preserving steps, each tied to a requirement | Review of the breakdown and PRs |
| R-10 | Any need found outside these goals is raised as an amendment, not built silently | Decisions log |

## Definition of good

<!-- Objective: the direction to push in. Aspirational. -->

- Assembling a new tool means writing two ontologies, not code. SCAT's users notice nothing. Someone can assemble the corpus tool from D-7 alone.

## Definition of good enough

<!-- Stopping criterion: when met, stop and present for review. Concrete and checkable. -->

- R-1 to R-10 met; D-1 to D-8 complete.

## Definition of done

<!-- Outer loop: closed only by the supervisor's recorded acceptance. -->

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the record above.

## Agent's defaults

- Start from scat-tools `dev` at `ae1ba7d`, brought into the new repository with its history kept where practical *(default)*.
- D-1 comes first; the work breakdown is planned from it *(default)*.
- SCAT's current behaviour is the regression oracle: when in doubt, the SCAT pairing should do what SCAT does today *(default)*.
- "Narrative" is not assumed to be base vocabulary. Whether the record type that tells edges belongs to the base or to a domain is a D-1 finding *(default; changed from v1)*.
- Gaps ANT exposes are recorded in D-1 and handled under R-10. Candidates from the commonality review: relations with more than two parties, non-layered edges, case and perspective scoping, waivers *(default)*.

## Decided

OD-1 to OD-5 and the framing are decided; the verbatim records are in `work-packages/MISSION-decisions.md`.

- ANT support means equipping a conformed ontology.
- A new repository.
- Markdown is not fixed as the canonical store.
- Domains supply constraints, templates, guidance and rules.
- The lifecycle is a parameter.
- Policy belongs to the process ontology.
- The base is a generalised dynamical system.

## Open decisions (for the supervisor)

<!-- Problem-level items only, resolved through the decision loop before the scope gate. -->

- **OD-6. Decided (14:25 New York).** `byoo`, a public repository under DynamicalSystemsGroup.
- **OD-7. How are approval and acceptance recorded?** A chat quoted in the decisions file, a git merge, or a PR merge.
- **OD-8. Where does process state live?** Stage, record statuses and signatures are process state. Either the process ontology adds its own factor of the state space (X = X_D × X_P), or the domain's records carry the process fields, as SCAT's pages carry `status` today.
- **OD-9. Which process ontology does the ANT pairing use?** SCAT's process reused, or a lighter one written for it. ant-rdf has no project lifecycle. A second process instance would test the process parameter too.
