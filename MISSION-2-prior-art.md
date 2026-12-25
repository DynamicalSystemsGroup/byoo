# Mission 2 prior-art index

| | |
|---|---|
| **Status** | DRAFT. One of three documents (with `MISSION-2.md`, the scope, and `MISSION-2-primer.md`, the theory primer) approved before Mission 2 starts; approval is recorded verbatim in `work-packages/MISSION-2-decisions.md`. |
| **Supervisor (accountable)** | mzargham |
| **Rule** | None of these is a dependency of byoo. They are surveyed for concepts and vocabulary. Private sources are named and described only in abstracted form; nothing from them is quoted or copied. |

byoo makes the theory in `MISSION-2-primer.md` into a thin tool, scoped in `MISSION-2.md`, for declaring and enacting standard operating procedures. Most of its ideas have been built before, in DSG's and BlockScience's work, usually inside one application. This index records where, what each source contributes, and what byoo leaves behind.

## Concept index

| byoo concept | Where it appears before |
|---|---|
| State space as data, admissible actions, h = f ∘ g | GDS Foundations; gds-core |
| Protocol, property as loss, institution as stability | *Protocols and Institutions* |
| Domain ontology / process ontology split | OB-CAIE (DSO / EPO); eBike (framework / DomainConfig); SCAT; ANT |
| AICC | eBike (fixed loop, gate outcomes); data mesh (acquire, conform, enrich, aggregate, publish) |
| Lifecycle with loops | eBike (stages, re-entry); SCAT (lifecycle as data); CA/CP |
| Admissibility as data | eBike (deontic tables); gds-core (admissibility constraints) |
| One authority per kind of fact; observer | KOI (scoped authority, a cache that knows it may be stale); data mesh (domain data product owners); DSG's mission-twin work (one authoritative source) |
| Persistence points and affordances | DEER (four layers, four stores) |
| Outside changes as disturbances | gds-core (disturbance inputs); KOI (events) |
| Verification (conform) vs validation (confirm) | eBike; ANT; INCOSE document assurance; ADCS demo ("a tool says pass, a person says satisfied") |
| Metric vector, losses | *Protocols and Institutions* (V); GDS §4.4 (vector of properties); *Why Is There Data* (intelligence and wisdom as KPIs); tradespace (metric conditions) |
| Trajectory as evidence; logs kept apart from the procedure | eBike (append-only event log, source layers); OB-CAIE (requirement to attestation); DEER (evidence in its own append-only store); KOI (NEW, UPDATE, FORGET events; manifests as content hashes); DSG's mission-twin work (history kept outside the twin) |
| Heavy processes as tools | eBike (expert systems as tools); DSG's mission-twin work (the engine outside the twin); gds-core (not a simulation engine) |

## Sources

### Theory

**Generalized Dynamical Systems Part I: Foundations** (Zargham and Shorish, 2022; public). Defines a GDS over arbitrary data structures: state space, admissible input map U : X → ℘(U), update map f, input map g left unspecified, h = f ∘ g, reachability, and P-controllability (design for observable properties, possibly a vector). *Takes:* the vocabulary and the stance that the designer restricts U and leaves g to actors. *Leaves:* contingent derivatives, differential inclusions, metric-space assumptions.

**Protocols and Institutions** (Zargham and Ben-Meir; public). Organisation as GDS, protocol as Uₓ, property as loss V, institution as ΔV ≤ 0 under the protocol; stability as enduring pattern, second-order rules, bounded non-compliance, polycentric action-situations. *Takes:* the whole framing (primer §2–3). *Leaves:* proofs.

**Why Is There Data?** (Sisson; draft). Data as the serialised output of a computation; source data, information, knowledge, understanding and decision as modalities produced by modes of processing; an effective system processing data from an effected system and acting back on it; "intelligence" (efficiency, internal) and "wisdom" (effectiveness, needing the effected system) as KPIs. *Takes:* byoo as an effective system that observes and acts on an effected one; two kinds of loss. *Leaves:* the DIKUD taxonomy as a required structure.

**Data Mesh Architecture: Interoperability, Co-Operation, and Co-Regulation** (Sisson, Nabben, Ben-Meir and Zargham, 2024). Domain data product owners own the full stack of their product; quality is judged at each hand-off, when one owner agrees to take another's product; every processing mode shares acquire, conform, enrich, aggregate, publish; governance by co-regulation, subsidiarity and polycentricity, with terms and service levels as protocols. *Takes:* authority per kind of fact; confirm as the hand-off; byoo used by agreement across organisations. *Leaves:* data-market economics.

### Process and domain patterns

**OB-CAIE** (Hollek, Zargham and Kumar, arXiv:2610.00529; public). A domain-specific ontology (the what) and an evaluation process ontology (the how), the process fixed while the domain varies; six steps with sign-offs held by role and separation of powers; scenarios blocked by domain rules before they become probes; the chain requirement → acceptance criterion → probe → evidence → attestation; coverage computed exactly from the record. *Takes:* a pattern example (scope G7, R-11). *Leaves:* the evaluation harness.

**DEER and CA/CP** (ADCS lifecycle demo; public). Declaration (SysML v2 in Flexo MMS), execution (git), evidence (append-only data), realisation (images and services), each in its own store; continuous analysis and publication, where each design change re-runs the analyses and an engineer's judgement, with rationale, is recorded and republished. *Takes:* a pattern example across persistence points (scope G7, R-11). *Leaves:* the analyses themselves, which are tools.

**eBike** (DSG; private, abstracted). A document-to-assessment pipeline whose generic framework is a nested state machine: session lifecycle, domain stages, and a fixed ask-ingest-conform-confirm loop that the framework, not the language model, advances. Four gate outcomes (accepted, accepted with modifications, rejected, rejected with re-entry to an earlier stage); one domain manifest of stages, transitions, tools, views and guards; deontic tool gating by stage and step (shall, should, shall not, may), with "shall not" the only hard block (byoo guards both MUST and MUST NOT, and warns on SHOULD and SHOULD NOT; scope G2, R-5); provenance tags (human, model, deterministic) on every artefact; deterministic views shown at confirm; an append-only event log. *Takes:* AICC, gate outcomes, re-entry as an explicit loop, guard results as typed records, admissibility as data, provenance on evidence, an actor schema of observables, controllables and obligations. *Leaves:* its single in-memory store and snapshot rollback (byoo cannot roll back systems it does not own: writes are deferred to confirm, staged where the authority allows, or undone by admissible compensating actions); its prompt hierarchy and runtimes. *Sharpens:* its metrics inform but never trigger, which byoo keeps as one choice among the improvement rules.

**scat-tools** (public) and **ant-rdf** (public). The first mission's two pairings, surveyed in `notes/inputs/prior-art-survey.md`: SCAT's lifecycle as data and status-dependent requirements; ANT's ingest loop (dry run, review, confirmation, commit), tiered severity and one mechanism with many front-ends.

### Systems and infrastructure

**gds-core** (DynamicalSystemsGroup; public). A specification and verification library for GDS, explicitly not a simulator: entities and state variables, blocks by role (boundary action, policy, mechanism, control action), composition operators, a compiler to an intermediate form, structural and semantic checks, admissibility constraints attached to input blocks, and a canonical projection. Disturbances are inputs that bypass the policy. Its core is about 4,200 lines with pydantic as its only dependency. Notation: its decision d ∈ D is the paper's u ∈ Uₓ. It has no home for a loss vector (its state metric is a distance between two states). *Takes:* naming aligned with the paper; the input, decision and write split; outside changes as disturbances; read and write dependencies declared for every rule, action and metric; a lossy export of a byoo model to a spec as a possible later tool. *Leaves:* the composition algebra and compiler, type checks tied to Python values, the pydantic requirement.

**KOI and KOI-net** (BlockScience; public libraries `koi-net` and `rid-lib`; private deployments and doctrine abstracted). Independent nodes exchange references to knowledge objects, with change notices, across organisational boundaries; each keeps its own local picture and none owns the whole. A reference identifier names a referent apart from where it is held; a manifest (reference, time, content hash) fingerprints a version; events say NEW, UPDATE or FORGET; a node's cache is a local picture whose freshness is checked, not assumed; a staged handler chain decides what an incoming change means to this node; dereferencing tries the cache, then the source system, then peers; nodes declare which kinds of object they provide; relationships between nodes are named objects with a small lifecycle (proposed, approved, forgotten). Its doctrine (abstracted) is scoped authority, many sources each authoritative for its scope, and a constitutive role: the network carries the terms, evidence and signals of agreements while each party's own systems act. *Takes:* the observer that knows it may be stale; version fingerprints to detect outside change; change notices; declared capabilities per kind of fact; synchronisation written down as protocol steps; attribution of every assertion to its source; the constitutive/operative split, which is byoo's line between itself and heavier processes. *Leaves:* the network transport, node runtime, key management and discovery. KOI keeps no trajectory and no metrics, a gap byoo fills.

**tradespace** 0.3.0 (DynamicalSystemsGroup; public). Conditions attributes into strictly positive, larger-is-better metrics through a declared map whose orientation, shift and scale are the analyst's choice. *Takes:* the idea that a metric's map is declared, not derived, inverted to losses. *Leaves:* the frontier estimator; no adapter in Mission 2.

**DSG's mission-twin work and governed-work kernel** (DSG; private, abstracted). A mission twin holds a unit's admissible actions, each actor within a scope of authority a human grants, with state derived from evidence, sources keeping their authority, and complexity under a budget; a three-layer stack separates a domain-agnostic engine, a blueprint for a problem class and a twin bound to one scope. A prototype governed-work kernel separates machine verification from human validation, keeps the log as the system, and keeps domain nouns out of its core. *Takes:* byoo's place in such a system: byoo is not a mission twin but could be a piece of one, its standard operating procedures, each a concrete byoo model; the engine, the sensing and the twin's own state are more than byoo. *Leaves:* the engine, the runtime, the authorisation regime, and the log as the system (byoo's fourth part is a logging policy; the logs live outside the model).

## Ad hoc instances of the pattern

Across the chief engineer's and DSG's repositories (about 580, surveyed by name, description and, where cloned, README), the same pattern is built again and again, each time from scratch, inside one application: a domain written as an ontology or schema, a procedure with gates and human sign-off, evidence kept as a record, and a bespoke command line, validator or app as the surface. Several were rebuilt more than once: about eight eBike repositories, six glossary repositories, some thirty KOI repositories, two for TRL documentation, six for requirements traceability. Private repositories appear here by domain only.

| Domain | What was built (abstracted) | Repository | As a byoo instance |
|---|---|---|---|
| Social media engagement | A personal mission twin for worthwhile engagement (byoo would be its procedures, not the twin); the person is always the actuator; its sensing, scoring and drafting pipeline was deleted and is being redesigned | private | Domain: posts, people, topics on the platform (read only); process: a lifecycle of draft and ratify with AICC on each reply; V: engagement worth, time spent |
| Social media and brand | A brand knowledge complex and a social-media complex, typed and human-approved | private | Domain: brand entities and relations; process: AICC per assertion; V: unapproved or unconnected elements |
| Technology readiness documentation | A TRL documentation ontology whose higher levels add stricter shapes without touching the core | private | Lifecycle: the TRL levels, re-enterable; each level narrows what may be written; V: unmet criteria at the current level |
| Glossaries | Several governed glossaries: a master glossary with per-audience views, terms with coordinates and readiness, an authoritative terminology register | `glossary-complex` and others, private | Domain: terms, sources, audiences; process: propose, rule, admit, with AICC between term owner and editor; V: terms not ready, uncited anchors |
| Letters of support | Letters compiled as views of recorded facts and prose, every sentence traced to a source; built on ask, ingest, conform, confirm | private | Domain: facts, quotes, sources; process: AICC between signer (substance) and drafter (form); V: untraced sentences |
| Requirements traceability | Executable traceability matrices over SysML v2 and RDF, with confirmation lifecycles, SHACL gates and role-scoped reviewers; a self-certification oracle on Flexo MMS | `flexo-rtm` (public), `ADCS-lifecycle-demo` (public), others private | Domain: requirements, evidence, attestations across Flexo and git; process: CA/CP; V: untraced requirements, margins |
| Service delivery and portfolio | Lifecycle models of service delivery and an R&D portfolio tracker that "records; does not command", with hard gates | private | Lifecycle: the delivery or portfolio stages, looping; V: projects without traced objectives |
| AI evaluation | OB-CAIE as an executable specification; earlier process-ontology prototypes | `caie-spec` (public), private prototypes | The OB-CAIE pattern example |
| Civic claims | An assurance layer where evidence supports a human's judgement rather than emitting verdicts; a building-emissions feedback loop | `civic-claim-provenance` (public), private | Domain: claims, data, evidence; process: AICC with the human judging; V: claims lacking support |
| Policy and eligibility | A neurosymbolic demo: a versioned policy graph, deterministic calculations, and an AICC agent; reviewers approve dated releases | private | Domain: policy rules and cases; lifecycle: amend, review, release; V: cases whose results changed unexpectedly |
| Contracts and operations | Evidence-chain contract negotiation; a whitepaper's review operation rendered as an executable specification | `vendor-fraud-review-formal` (public), private | Domain: terms, evidence; process: the negotiation or review as AICC loops |
| Shared pipelines | A common operating picture over a spreadsheet the team keeps as canonical; "nobody has to learn git" | private | Domain: the sheet (authoritative, read and write); process: pipeline stages; surface: where the team already works |
| Document assurance | Verification and validation of documents with human accountability, as typed complexes and a spec registry | `assurances-audits-accountability` (public), private | Domain: documents and specs; process: verify (conform), validate (confirm), sign |
| Governed work | A governed-work kernel and its organisation, platform and infrastructure repositories; a firm modelled as a distributed control system | private | The heavy runtime byoo is not; a source of principles |
| Games and education | A control-theoretic strategy game on an actor-network state space; an interactive systems-engineering primer | private | Domain: the actor network; process: the game's admissible moves; V: mission progress |
| Work packages | The supervisor-gated work-package skills this project itself runs on | private | Lifecycle: scope, execute, accept; AICC between supervisor (substance) and agent (form) |

**Why they struggled.** Most served command (traceability, assurance, sign-off) and left the operator to learn a bespoke tool; the two that put the operator first kept the operator's own tools canonical (the shared sheet; the person as the only actuator). Each is sound in idea and bespoke in form: its own ontology tooling, gate code, validator, command line and documentation, learned again by every user and maintainer. They are hard to read for anyone outside the project, unfamiliar in shape from one to the next, and costly to change, so several were rebuilt or stalled. byoo's purpose is to make each of these a concrete byoo model: the same four parts, the same two blocks, the same surfaces, so that what differs between them is only what is genuinely different, written in their own ontologies.

## What the survey changes in Mission 2

- Writes to systems byoo does not own cannot be rolled back; the contracts must say how a refused confirm leaves the world (deferred, staged, or compensated; scope R-6).
- Loops are first class: re-entry is an edge, not an exception.
- Every admissibility rule, action and metric declares what it reads and writes.
- Each part of a concrete model says whether it may be empty (the metric vector may; scope R-1).
- "Inform, don't trigger" is one improvement setting, beside elementwise and directional (scope G4).
- The catalogue above is the test of generality: each entry should be expressible as a concrete byoo model, and the design is checked against it on paper before code changes (scope R-13, phase 2).
