# Mission: scope of work for BYOO, an abstract base for ontology-governed models, derived from SCAT

| | |
|---|---|
| **Status** | Approved by the supervisor, Sun 20 Dec 2026, 07:12 New York (verbal, `work-packages/MISSION-decisions.md`). **Superseded** by [`MISSION-2.md`](MISSION-2.md) on 25 Dec 2026 (direction 56); it closes at M4 as delivered. |
| **Supervisor (accountable)** | mzargham |
| **Approval / acceptance record** | Verbal, in chat, quoted verbatim with the time in `work-packages/MISSION-decisions.md` (OD-7) |
| **Home** | `DynamicalSystemsGroup/byoo` (public) |
| **Source** | `DynamicalSystemsGroup/scat-tools` and `scat-template`, branch `dev` (scat-tools `ae1ba7d`) |
| **Inputs** | `notes/inputs/trade-study-abstract-vs-fork.md`; `notes/inputs/commonality-review-process-logic.md`; `notes/inputs/prior-art-survey.md`; `mzargham/ant-rdf` |
| **Decisions** | `work-packages/MISSION-decisions.md` |

## Purpose

We keep building tools of one kind: a model of some domain, created and maintained through a governed process (SCAT, ant-rdf, and next the corpus catalogue). Each time, the domain and the process are fused with the machinery, so every new domain means a new tool.

This work package separates them. The base is a **generalised dynamical system** with no content of its own:

- The **domain ontology** characterises the **state space**: what a model may contain. It includes types, constraints, templates, guidance and rules.
- The **process ontology** characterises the **admissible actions**: how a model may change, when, and by whom. It includes the lifecycle, transitions, statuses, roles and permissions.
- **Process state is its own factor.** The state space is X = X_D × X_P: the domain's records, and the process's stage, record statuses and signatures. The factors are distinct dimensions. Like any dynamical system, a pairing may declare **coupling constraints** (laws that bind one factor to the other, such as SCAT's fields required only from a given status); none is assumed, and they are absent by default.
- The **base** holds the separation and the mechanism. Given a state and a proposed action, it checks that the action is admissible, applies it, checks that the result is in the state space, and keeps the trajectory. It includes a generic identity-and-permission construct, but **no policy**.

The goals are **functional** (how the base and its pairings must behave), with **logical** architecture in their service (D-2, D-7). The **physical** architecture is left free: each choice that is hard to undo is made by desk research, explored alternatives and a recorded trade study, reusing stable, available tools where they serve (`notes/architecture-practice.md`).

A **concrete tool** is the base with an instance of each ontology as parameters: `Base[process, domain]`. A **model instance** is a trajectory produced by running that tool's process.

SCAT is the most mature of these tools, so the base is derived from it. **Two registries** test the claim (amendment 1): a registry of process ontologies (agentic, where each decision is justified and logged; heavy human, SCAT's; light, ANT's) and a registry of domain ontologies (SCAT, ANT, the glossary knowledge complex), and the pairings between them. **SCAT** must still work. **ANT** must carry any material-semiotic reading, and it differs from SCAT enough to force real generality. Each process ontology says when and why it would be used.

## Goals

<!-- Feasible set: what must be achieved. -->

- **G1. The base.** It takes a process ontology and a domain ontology as parameters, and holds no process content, domain content or policy.
- **G2. The two contracts.** It is defined what a process ontology and a domain ontology must each supply. A pairing is checked when the tool is assembled: each instance is well formed, and the pair is compatible, meaning every admissible action keeps the model in the state space or is refused.
- **G3. SCAT as a pairing.** SCAT's process and domain, expressed as ontology instances, run on the base with SCAT's behaviour preserved.
- **G4. ANT as a pairing.** Any material-semiotic reading can be done in a tool assembled from a conformed ANT domain ontology and a lighter process ontology of its own, written from ant-rdf's practice (dry run, review, the ethnographer's confirmation, commit; tiered severity; waivers). The ANT ontology may be re-implemented to conform.
- **G5. The architecture, documented.** The base, the two contracts, the registries and the matrix are described at the level of logic, well enough to add a fourth registry entry (e.g. the corpus) from the documentation.
- **G6. The registries and the matrix** (amendment 1). Both registries with their entries; each process ontology carries attributes saying when and why it would be used; every process is tried with every domain (nine pairings), and each pairing assembles with no coupling or is refused by assembly with a named reason; coupling rules are codified only where a pairing needs them, live on the pairing, and at least one is codified on a pairing other than SCAT's own.
- **G7. Tested by its users** (amendment 2). Acceptance criteria stated before the candidate solution exists; personas and scenarios that test them across every registry entry; and user-testing loops on the candidate solution until the criteria are met per the tests, every finding dispositioned.
- **G8. Usable in operation** (amendment 3). A person or an agent sets a process, operates it, and produces and maintains a data product through a generic operating surface (an MCP server, hosted for collective work or run locally, and a command line) that holds no process content.
- **G9. Ready to use** (amendment 4). byoo is delivered with onboarding, documentation for users, authors and operators, recommended future work, and a package ready to publish. Publishing is the chief engineer's act.

## Non-goals

<!-- Feasible set: the boundary. Keeps the package small. -->

- **Generality beyond the registries' entries.** The contracts need be only as expressive as the registries' entries require. The corpus tests that later.
- **The corpus catalogue** itself.
- **ant-rdf's tooling** (CLI, compilers, briefs, wiki): neither replaced nor matched.
- **e-bike, AICC or `dsg-governed-*` processes.** They may become process-ontology instances later, but not in this package.
- **Changes to SCAT's user-facing behaviour**, guide content or field practices (consent, attribution, facilitation).
- **Performance work and publishing packages.** Release readiness is in (amendment 4); publishing on PyPI is the chief engineer's act. A graphical interface is out. The operating surface of G8 is in: hosted is a first-class target, and local is an option but not a requirement (amendment 3). Putting a live service on a provider is the chief engineer's act.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Commonality/variability record.** What in SCAT is mechanism, what is domain and what is process, plus what ANT requires that SCAT lacks. The work breakdown is planned from this, not from this scope. | G1–G4 |
| D-2 | **The two contracts and the assembly checks** | G2 |
| D-3 | **The base** | G1 |
| D-4 | **SCAT pairing:** SCAT's process ontology (stages, transitions, statuses, permissions) and domain ontology (types, templates, guidance, rules), plus regression evidence | G3 |
| D-5 | **ANT pairing:** a conformed ANT domain ontology, a lighter process ontology for it (a second process instance), an alignment back to ant-rdf's terms, and at least two ant-rdf worked cases read in the tool | G4 |
| D-6 | **Storage trade-off record.** How source content, any local Markdown cache, the canonical rendered model and the trajectory are stored, and why, against UX, performance, verifiability and traceability. | G1, G3 |
| D-7 | **Architecture note:** base, contracts, registries and the matrix at the level of logic | G5 |
| D-8 | **Decisions log**, and the work breakdown that follows approval | process |
| D-9 | **The registries** (amendment 1): the process-ontology and domain-ontology registries with their entries, the attribute schema for process ontologies, the pairing matrix with each outcome, and the codified couplings | G6 |
| D-10 | **User-testing record** (amendment 2): the acceptance criteria, the personas and scenarios, each pass's findings with their dispositions, and the protocol for real users | G7 |
| D-11 | **The operating surface** (amendment 3): the operations layer, the MCP adapter, the command line, and data-product export, with a worked instance run end to end on a registry pairing | G8 |
| D-12 | **Onboarding and documentation** (amendment 4): getting-started paths per process kind, the user guide, the generated reference, the author's guide and the operator's guide | G9 |
| D-13 | **Recommended future work** (amendment 4): a ranked record of what the mission found but did not build, each with why, a rough size and its dependencies | G9 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The base's code holds no vocabulary from either pairing (no stage names, statuses, roles or node types) | Script: grep the base for each instance's terms |
| R-2 | The base holds no policy. Every permission, attestation or decider rule is declared in a process ontology and enforced by the base's generic mechanism | A test pairing with a different rule behaves accordingly |
| R-3 | Assembly rejects a malformed process ontology, a malformed domain ontology and an incompatible pair, each with a stated reason | Tests with deliberately broken instances |
| R-4 | The SCAT pairing passes SCAT's existing test suite; any changed test is listed with its reason and approved | CI; list in D-8 |
| R-5 | Every registry entry is added, and every pairing assembled, with no change to the base's code (amendment 1; was: the ANT pairing) | `diff` of the base across D-5 and D-9 |
| R-6 | ANT readings are preserved: every ant-rdf term used in the worked cases maps to the conformed ontology, and observer-relative readings survive | Alignment in D-5; inspection against ant-rdf's briefs |
| R-7 | Storage choices come from recorded trade-offs; the base does not hard-wire SCAT's Markdown vault unless D-6 justifies it | D-6 |
| R-8 | Every element of D-7 is traced to where it lives in the code and to the instance data that uses it | Inspection |
| R-9 | Work proceeds by test-driven, behaviour-preserving steps, each tied to a requirement | Review of the breakdown and PRs |
| R-10 | Any need found outside these goals is raised as an amendment, not built silently | Decisions log |
| R-11 | Process state is a factor of its own (X = X_D × X_P). With no coupling constraint declared, the factors are checked independently; a declared coupling constraint is checked by the base's generic mechanism. The mission delivers the coupling the registries' pairings need and no more (amendment 1; was: SCAT needs) | A test pairing with no coupling; the SCAT pairing with `requiredFrom` as a coupling constraint |
| R-12 | Physical choices that are hard to undo (canonical store, conformance engine, serialization, dependencies the base's interfaces lean on) are made by a recorded trade study over stable, available tools, including reuse as is; nothing is built that such a tool already does well enough unless the study says why | Trade-study records (D-6 and others), listed in D-8 |
| R-13 | Each process ontology states its when-and-why attributes, and assembly refuses one that does not (amendment 1) | A broken instance with the attributes missing |
| R-14 | Each criterion is tested by at least one scenario; each persona's scenarios run on the candidate solution; each finding has a disposition; the last pass meets every criterion (amendment 2; for WP6e, the 21 criteria of plan C plus the first-user runs, MISSION-decisions 24 Dec) | D-10 |
| R-15 | Every operation of the surface goes through the base's step and holds no pairing vocabulary or policy; one instance per process kind (heavy, light, agentic) is set up, operated and exported through it (amendment 3) | Tests; the vocabulary scan over the surface's code |
| R-16 | A first user reaches a working data product by following the onboarding alone; the documentation covers every operation of the surface and every contract element an author needs; the package builds, installs cleanly and passes its checks, with every bundled licence present (amendment 4) | WP6e's loop; inspection; a clean-environment install |

## Definition of good

<!-- Objective: the direction to push in. Aspirational. -->

- Assembling a new tool means writing two ontologies, not code. SCAT's users notice nothing. Someone can assemble the corpus tool from D-7 alone.

## Definition of good enough

<!-- Stopping criterion: when met, stop and present for review. Concrete and checkable. -->

- R-1 to R-16 met; D-1 to D-13 complete.

## Definition of done

<!-- Outer loop: closed only by the supervisor's recorded acceptance. -->

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the record above.

## Agent's defaults

- Start from scat-tools `dev` at `ae1ba7d`, brought into the new repository with its history kept where practical *(default)*.
- D-1 comes first; the work breakdown is planned from it *(default)*.
- SCAT's current behaviour is the regression oracle: when in doubt, the SCAT pairing should do what SCAT does today *(default)*.
- "Narrative" is not assumed to be base vocabulary. Whether the record type that tells edges belongs to the base or to a domain is a D-1 finding *(default; changed from v1)*.
- D-1 reads, as prior art and not as pairings: the eBike expert-systems framework (its `DomainConfig` and deontic tables), the CAIE work with Humane Intelligence (`caie-spec`, `caie-epo-prototpye`: the EPO/DSO pairing), `dsg-governed-system` and `gds-core`. Summary in `notes/inputs/prior-art-survey.md` *(default)*.
- The base does not depend on `gds-core`; a mapping onto its `GDSSpec` is a later, optional adapter *(default)*.
- The source is scat-tools `origin/dev` at `ae1ba7d`; the local `dev` branch in the supervisor's checkout is stale and is not used *(default)*.
- Gaps ANT exposes are recorded in D-1 and handled under R-10. Candidates from the commonality review: relations with more than two parties, non-layered edges, case and perspective scoping, waivers *(default)*.

## Decided

OD-1 to OD-9 and the framing are decided; the verbatim records are in `work-packages/MISSION-decisions.md`.

- ANT support means equipping a conformed ontology.
- A new repository.
- Markdown is not fixed as the canonical store.
- Domains supply constraints, templates, guidance and rules.
- The lifecycle is a parameter.
- Policy belongs to the process ontology.
- The base is a generalised dynamical system.
- Approval and acceptance are verbal, quoted verbatim (OD-7).
- Process state is its own factor; coupling constraints are absent by default, and the mission includes the coupling SCAT needs (OD-8).
- The ANT pairing uses a lighter process ontology of its own (OD-9).

## Open decisions (for the supervisor)

<!-- Problem-level items only, resolved through the decision loop before the scope gate. -->

- **OD-6. Decided (19 Dec, 14:25 New York).** `byoo`, a public repository under DynamicalSystemsGroup.
- **OD-7. Decided (20 Dec, New York).** Verbal, quoted.
- **OD-8. Decided (20 Dec, New York).** Separate factors by default; coupling constraints supported, absent by default; the mission includes the coupling SCAT needs.
- **OD-9. Decided (20 Dec, New York).** A lighter ANT process ontology.
- **Agent's defaults**, as one item. Approved (20 Dec, 07:12 New York).

None open. Every item was resolved through the decision loop: nine decided, the defaults approved, none deferred, none raised.
