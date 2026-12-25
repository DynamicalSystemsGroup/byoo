# Mission 2 prior-art index

| | |
|---|---|
| **Status** | DRAFT. One approval covers this index, `MISSION-2.md`, `MISSION-2-primer.md`, `work-packages/MISSION-2-breakdown.md` and the scope's defaults. Informative: the scope governs. |
| **Supervisor (accountable)** | mzargham |
| **Rule** | None of these is a dependency of byoo. They are surveyed for concepts and vocabulary. Private sources are named and described only in abstracted form; nothing from them is quoted or copied. |

Most of byoo's ideas have been built before, in DSG's and BlockScience's work, usually inside one application. This index records where, what byoo takes from each source, and what it leaves.

## Concept index

| byoo concept | Where it appears before |
|---|---|
| State space as data, admissible actions, h = f ∘ g | GDS Foundations; gds-core |
| Protocol, property as loss, institution as stability | *Protocols and Institutions* |
| Domain ontology / process ontology split | OB-CAIE (DSO / EPO); an AICC assessment pipeline (framework / domain configuration); SCAT; ANT |
| AICC | the AICC pipeline (fixed loop, gate outcomes); data mesh (acquire, conform, enrich, aggregate, publish) |
| Lifecycle with loops | the AICC pipeline (stages, re-entry); SCAT (lifecycle as data); CA/CP |
| Admissibility as data | the AICC pipeline (tool gating as data); gds-core (admissibility constraints) |
| Role-based access, orthogonal to state; identities and roles from an upstream authority | NIST role-based access control (core model); the MCP authorization specification (OAuth 2.1); OB-CAIE (sign-offs held by role) |
| One authority per kind of fact; observer | KOI (scoped authority, a cache that knows it may be stale); data mesh (domain data product owners); DSG's mission-twin work (one authoritative source) |
| Persistence points and affordances | DEER (four layers, four stores) |
| The custodian level (out of scope) | Governed compute (kernel, plane, signed registries, custody) |
| Outside changes as disturbances | gds-core (disturbance inputs); KOI (events) |
| Verification (conform) vs validation (confirm) | the AICC pipeline; ANT; INCOSE document assurance; ADCS demo ("a tool says pass, a person says satisfied") |
| Metric vector, losses | *Protocols and Institutions* (V); GDS §4.4 (vector of properties); an unpublished DSG draft on data (two kinds of loss); tradespace (metric conditions) |
| Logging policy; logs kept outside | the AICC pipeline (append-only event log); OB-CAIE (requirement to attestation); DEER (evidence in its own append-only store); KOI (NEW, UPDATE, FORGET events; manifests as content hashes); DSG's mission-twin work (logs kept outside the twin) |
| Heavy processes as tools | the AICC pipeline (expert systems as tools); DSG's mission-twin work (the engine outside the twin); gds-core (not a simulation engine) |

## Sources

### Theory

**Generalized Dynamical Systems Part I: Foundations** (Zargham and Shorish, 2022; public). Defines a GDS over arbitrary data structures: state space, admissible input map U : X → ℘(U), update map f, input map g left unspecified, h = f ∘ g, reachability, and P-controllability (design for observable properties, possibly a vector). *Takes:* the vocabulary and the stance that the designer restricts U and leaves g to actors. *Leaves:* contingent derivatives, differential inclusions, metric-space assumptions.

**Protocols and Institutions** (Zargham and Ben-Meir; public). Organisation as GDS, protocol as Uₓ, property as loss V, institution as ΔV ≤ 0 under the protocol; stability as enduring pattern, second-order rules, bounded non-compliance, polycentric action-situations. *Takes:* the whole framing (primer §2–3). *Leaves:* proofs.

**An unpublished DSG draft on data** (abstracted). Data as the serialised output of a computation; source data, information, knowledge, understanding and decision as modalities produced by modes of processing; an effective system processing data from an effected system and acting back on it; "intelligence" (efficiency, internal) and "wisdom" (effectiveness, needing the effected system) as KPIs. *Takes:* byoo as an effective system that observes and acts on an effected one; two kinds of loss. *Leaves:* the DIKUD taxonomy as a required structure.

**Data Mesh Architecture: Interoperability, Co-Operation, and Co-Regulation** (Sisson, Nabben, Ben-Meir and Zargham, 2024). Domain data product owners own the full stack of their product; quality is judged at each hand-off, when one owner agrees to take another's product; every processing mode shares acquire, conform, enrich, aggregate, publish; governance by co-regulation, subsidiarity and polycentricity, with terms and service levels as protocols. *Takes:* authority per kind of fact; confirm as the hand-off; byoo used by agreement across organisations. *Leaves:* data-market economics.

### Process and domain patterns

**OB-CAIE** (Hollek, Zargham and Kumar, arXiv:2610.00529; public). A domain-specific ontology (the what) and an evaluation process ontology (the how), the process fixed while the domain varies; six steps with sign-offs held by role and separation of powers; scenarios blocked by domain rules before they become probes; the chain requirement → acceptance criterion → probe → evidence → attestation; coverage computed exactly from the record. *Takes:* a pattern example (scope G7, R-11). *Leaves:* the evaluation harness.

**DEER and CA/CP** (ADCS lifecycle demo; public). Declaration (SysML v2 in Flexo MMS), execution (git), evidence (append-only data), realisation (images and services), each in its own store; continuous analysis and publication, where each design change re-runs the analyses and an engineer's judgement, with rationale, is recorded and republished. *Takes:* DEER as a pattern example across persistence points (scope G7, R-11). *Leaves:* the analyses, which are tools; CA/CP, a reporting stream to other data products, as future scope.

**An AICC assessment pipeline** (DSG; private, abstracted). A document-to-assessment pipeline built as a nested state machine: a session lifecycle, domain stages, and an ask-ingest-conform-confirm loop that the framework, not a language model, advances; gates that can send work back to an earlier stage; tool gating by stage and step; provenance on every artefact. *Takes:* AICC, re-entry as an explicit loop, guard results as typed records, admissibility as data. *Leaves:* its store, prompts and runtimes. *Sharpens:* its metrics inform but never trigger, which byoo keeps as one of the improvement rules.

**scat-tools** (public) and **ant-rdf** (public). The first mission's two pairings, surveyed in `notes/inputs/prior-art-survey.md`: SCAT's lifecycle as data and status-dependent requirements; ANT's ingest loop (dry run, review, confirmation, commit), tiered severity and one mechanism with many front-ends.

### Systems and infrastructure

**gds-core** (DynamicalSystemsGroup; public). A specification and verification library for GDS, not a simulator: blocks by role, composition, a compiler, structural checks, admissibility constraints on inputs, and disturbances as inputs that bypass the policy. About 4,200 core lines, pydantic its only dependency; no home for a loss vector. *Takes:* naming aligned with the paper; the input, decision and write split; outside changes as disturbances; declared read and write dependencies for every rule, action and metric; a possible later export of a class to a spec. *Leaves:* the composition algebra, the compiler and the pydantic requirement.

**KOI and KOI-net** (BlockScience; public libraries `koi-net` and `rid-lib`; private deployments and doctrine abstracted). Independent nodes exchange references to knowledge objects across organisations, each keeping its own local picture: reference identifiers apart from location, manifests that fingerprint a version by content hash, NEW, UPDATE and FORGET events, a cache whose freshness is checked rather than assumed, and declared capabilities per kind of object. Its doctrine is scoped authority, with each party's own systems acting while the network carries terms and evidence. *Takes:* an observer that knows it may be stale; fingerprints to detect outside change; change notices; capabilities per kind of fact; attribution of every assertion; the line between byoo and heavier processes. *Leaves:* transport, runtime, keys and discovery. KOI has no logging policy and no metrics.

**tradespace** 0.3.0 (DynamicalSystemsGroup; public). Conditions attributes into strictly positive, larger-is-better metrics through a declared map whose orientation, shift and scale are the analyst's choice. *Takes:* the idea that a metric's map is declared, not derived, inverted to losses. *Leaves:* the frontier estimator; no adapter in Mission 2.

**Role-based access control** (NIST; the RBAC model of Sandhu, Ferraiolo and Kuhn, standardised as ANSI INCITS 359; public). Core RBAC: users, roles, permissions as operations on objects, user-role and permission-role assignment, and sessions; role hierarchies and separation-of-duty constraints are extensions. *Takes:* the core model and its terms as the role policy's contract (R-16). *Leaves:* hierarchies, constraints and administration, which are future scope.

**MCP authorization** (the Model Context Protocol specification; public). An MCP server over HTTP acts as an OAuth 2.1 resource server and receives the client's authenticated subject with each request. *Takes:* the authority as an oracle: the subject as the actor's identity, and roles from its claims or groups. *Leaves:* running the authorisation server, which is the custodian's.

**Governed compute** (DSG; public write-up, *Governed Compute, End to End*, https://docs.dynamicalsystemsgroup.com/governed-compute/, September 2026). How DSG runs the custodian level: a kernel that decides, a plane that builds machines and proves their teardown, and signed registries holding the rules, with every permit naming a human and the evidence a byproduct of the work. Its principles (integrate, do not invent; compliance by construction; machines verify, humans validate) are byoo's too. Out of scope; listed so the custodian behind the backgrounded box is understood.

**DSG's mission-twin work** (DSG; private, abstracted). A mission twin holds a unit's admissible actions, each actor within a scope of authority a human grants, with state derived from evidence and sources keeping their authority. *Takes:* byoo's place: not a twin, but possibly its SOP part. *Leaves:* the engine, the runtime and the authorisation regime.

## Ad hoc instances of the pattern

Across the chief engineer's and DSG's repositories, the same pattern is built again and again, each time from scratch, inside one application: a domain written as an ontology or schema, a procedure with gates and human sign-off, evidence kept as a record, and a bespoke command line, validator or app as the surface. Several were rebuilt more than once. Private repositories appear here by domain only.

| Domain | What was built (abstracted) | Repository | As a concrete byoo class |
|---|---|---|---|
| Social media engagement | A personal tool for deliberate engagement; the person always acts | private | Domain: posts, people, topics on the platform (read only); process: a lifecycle of draft and ratify with AICC on each reply; V: engagement worth, time spent |
| Social media and brand | A brand knowledge complex and a social-media complex, typed and human-approved | private | Domain: brand entities and relations; process: AICC per assertion; V: unapproved or unconnected elements |
| Technology readiness documentation | A TRL documentation ontology whose higher levels add stricter shapes without touching the core | private | Lifecycle: the TRL levels, re-enterable; each level narrows what may be written; V: unmet criteria at the current level |
| Glossaries | Several governed glossaries: a master glossary with per-audience views, terms with coordinates and readiness, an authoritative terminology register | private | Domain: terms, sources, audiences; process: propose, rule, admit, with AICC between term owner and editor; V: terms not ready, uncited anchors |
| Letters of support | Letters compiled as views of recorded facts and prose, every sentence traced to a source; built on ask, ingest, conform, confirm | private | Domain: facts, quotes, sources; process: AICC between signer (substance) and drafter (form); V: untraced sentences |
| Requirements traceability | Executable traceability matrices over SysML v2 and RDF, with confirmation lifecycles, SHACL gates and role-scoped reviewers; a self-certification oracle on Flexo MMS | `flexo-rtm` (public), `ADCS-lifecycle-demo` (public), others private | Domain: requirements, evidence, attestations across Flexo and git; process: CA/CP; V: untraced requirements, margins |
| Service delivery and portfolio | Lifecycle models of service delivery and an R&D portfolio tracker that records rather than commands, with hard gates | private | Lifecycle: the delivery or portfolio stages, looping; V: projects without traced objectives |
| AI evaluation | OB-CAIE as an executable specification; earlier process-ontology prototypes | `caie-spec` (public), private prototypes | The OB-CAIE pattern example |
| Civic claims | An assurance layer where evidence supports a human's judgement rather than emitting verdicts; a feedback loop | `civic-claim-provenance` (public), private | Domain: claims, data, evidence; process: AICC with the human judging; V: claims lacking support |
| Policy and eligibility | A demo with a versioned policy graph, deterministic calculations and an AICC agent | private | Domain: policy rules and cases; lifecycle: amend, review, release; V: cases whose results changed unexpectedly |
| Contracts and operations | Evidence-chain contract negotiation; a whitepaper's review operation rendered as an executable specification | `vendor-fraud-review-formal` (public), private | Domain: terms, evidence; process: the negotiation or review as AICC loops |
| Shared pipelines | A shared operating picture over a team's own canonical tool | private | Domain: the sheet (authoritative, read and write); process: pipeline stages; surface: where the team already works |
| Document assurance | Verification and validation of documents with human accountability, as typed complexes and a spec registry | `assurances-audits-accountability` (public), private | Domain: documents and specs; process: verify (conform), validate (confirm), sign |
| Governed work | A governed-work kernel and its organisation, platform and infrastructure repositories; a firm modelled as a distributed control system | private | The heavy runtime byoo is not; a source of principles |
| Games and education | A control-theoretic strategy game on an actor-network state space; an interactive systems-engineering primer | private | Domain: the actor network; process: the game's admissible moves; V: mission progress |
| Work packages | The supervisor-gated work-package skills this project itself runs on | private | Lifecycle: scope, execute, accept; AICC between supervisor (substance) and agent (form) |

**Why they struggled.** Most served command (traceability, assurance, sign-off) and left operators to learn a bespoke tool; the two that put operators first kept the operators' own tools canonical. Each was sound in idea and bespoke in form, with its own ontology tooling, gates, validator, command line and documentation, so each was hard to read, unfamiliar and costly to change, and several were rebuilt or stalled. As concrete classes they would share the five parts, the two blocks and the surfaces, and differ only where they truly differ.

## What the survey changes in Mission 2

- Writes to systems byoo does not own cannot be rolled back; the contracts must say how a refused confirm leaves the world (deferred, staged, or compensated; scope R-6).
- Loops are first class: re-entry is an edge, not an exception.
- Every admissibility rule, action and metric declares what it reads and writes.
- Each part of a concrete class says whether it may be empty (the metric vector may; scope R-1).
- "Inform, don't trigger" is one improvement setting, beside elementwise and directional (scope G4).
- The catalogue is the test of generality: each entry should be expressible as a concrete class, checked on paper before code changes (scope R-13). These SOPs stay out of the byoo repository but supply its test cases and examples.
