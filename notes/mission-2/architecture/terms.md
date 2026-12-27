# Mission 2's terms

> **Superseded.** WP13's candidate, superseded by WP14c's functional architecture (`notes/mission-2/functional/README.md`) and WP14d's logical architecture; read it as a crosswalk only; its revisions are those spec 7.3 lists.

| | |
|---|---|
| **Status** | WP13 unit U6 (deliverable D-6 of `work-packages/WP13-scope-of-work.md`, default 7; `AGENTS.md` says Mission 2's terms come with D-2). Reviewed fresh and merged into dev at 3d7f3b11. A proposal with the rest of D-2, for the chief engineer's architecture review at M5. |
| **Scope** | The terms of `MISSION-2.md` (Intent, Goals, Requirements, Definitions) and those the architecture records introduce or sharpen. `glossary.yaml` stays the first mission's and is not edited; where a word means something else there, the second table says so. |
| **Reading** | "Where defined" is a section of `MISSION-2.md` or a record in `notes/mission-2/architecture/` (`functional.md`, `logical.md`, `coupling-analysis.md`, a study under `trade-studies/`). F-, LB-, OB-, LR- and CA- ids are those records'. Meanings are in Mission 2's sense and restate the records; none is a new decision. |

## Terms

### Levels and parts

| Term | Meaning in Mission 2 | Where defined |
|---|---|---|
| byoo (the base) | The abstract base class: the mechanism, with no policy | `MISSION-2.md`, Intent; `functional.md` 1 |
| Concrete class (class) | The base equipped with the five parts and the six coupling policies; data in the base's vocabulary, never mechanism | `MISSION-2.md`, Intent; `logical.md` 1.1 |
| Deployed instance (instance) | A running MCP server of one class, embedded in one action situation; a class can have any number of instances | `MISSION-2.md`, Intent |
| Part | One of the five declarations of a class: domain ontology, process ontology, metric vector, logging policy, role policy. No part refers to another | `MISSION-2.md`, G1, R-17; `coupling-analysis.md` 1.1 |
| Domain ontology | The part that states the kinds of fact, their shape, the one authority of each and the events they undergo; the state space, over systems byoo does not own. One per class, however many systems | `MISSION-2.md`, Intent, G3; `functional.md` F-C1; `logical.md` LR-1 |
| Process ontology | The part that states lifecycles and AICC loops, their stages, steps, actions, guards and guidance; it decides which actions are admissible in each state; states conditions by name and does not define them | `MISSION-2.md`, Intent, G2; `functional.md` F-C2 |
| Metric vector | The part holding the losses that stand in for command's goals, each with an oracle and a tolerance, under one version; may be empty. A versioned data declaration, apart from the oracles | `MISSION-2.md`, Intent, G4; `trade-studies/blocks-and-metrics.md` |
| Logging policy | The part stating what triggers a log, what is logged when each trigger fires, how and where, and the retention; names the process and domain only through its couplings | `MISSION-2.md`, G5, R-9; `functional.md` F-C4 |
| Role policy | The part stating the roles and how the authority's claims or groups map onto them: core role-based access control, orthogonal to state-based admissibility | `MISSION-2.md`, Intent, G9; `functional.md` F-C5 |
| Coupling policy (coupling) | A declaration that joins two parts that must meet, naming both and nothing else; six exist (role–process, process–domain, domain–metric, process–metric, process–logging, domain–logging). Only the base composes them | `MISSION-2.md`, Intent, R-17; `coupling-analysis.md` 2.1 |
| Coupling matrix | The ten pairs of the five parts, each marked as meeting or not and with the coupling that joins it; the form a later test checks against code | `coupling-analysis.md` 2.1 |
| Block | One of the two building blocks of a process, a lifecycle or an AICC loop. (Also `logical.md`'s "LB", a logical block of the core: the context says which) | `MISSION-2.md`, G2; `logical.md` 1.2 |
| Core | The core `byoo` package: the base's blocks LB1 to LB13 and nothing else; everything else is outside it | `MISSION-2.md`, G8, R-12; `logical.md` 5.1 |
| Representation package | A package beside the core holding one representation's adapter: RDF, SysML v2, SQLite or MongoDB (OD-2) | `MISSION-2.md`, R-2, D-6; `logical.md` OB1 |
| Surface | The MCP server, the command line, the rendering of the procedure and the image definition, all adapters over the operations interface; its package takes byoo's own name, settled in D-5 | `MISSION-2.md`, R-2, Decisions (direction 55); `logical.md` OB5 |
| Example | An instantiable class that is both a test fixture for the base and a demonstration of how to use byoo | `MISSION-2.md`, G7 (direction 57); `functional.md` F-C16 |
| Catalogue, outline | The sixteen catalogued systems (and the first mission's three pairings), each outlined as a class under ten headings; an outline lists its misfits | `MISSION-2.md`, G7, R-13; `research/catalogue/summary.md` |
| Misfit | What a part or coupling cannot express in an outline, naming what it strains; resolved in the contracts or declared out of scope | `MISSION-2.md`, R-13; `research/catalogue/summary.md` |
| Fit check | The check of every outline against the interface contracts (WP14) | `MISSION-2.md`, D-3, R-13; `mvp-cut.md` 1 |
| Minimum viable product | A package the chief engineer can use to instantiate MCP servers as executable SOPs, with the smallest core that serves it | `MISSION-2.md`, Intent (directions 55 to 57) |

### Processes, checks and refusals

| Term | Meaning in Mission 2 | Where defined |
|---|---|---|
| SOP | A standard operating procedure; byoo turns one into a service that helps those who carry it out | `MISSION-2.md`, Intent |
| Lifecycle | A block: stages that can be re-entered, with no final state required | `MISSION-2.md`, G2, R-3; `functional.md` F-B9 |
| AICC loop | A block: steps (ask, ingest, conform, confirm) that repeat; it sits inside a lifecycle stage, and a step is not a stage | `MISSION-2.md`, G2; `functional.md` F-B11; `logical.md` LB5, LR-5 |
| Stage, step | A stage is a lifecycle's phase; a step is an AICC loop's. A case's position is a stage and, inside it, a step with its status | `logical.md` LR-5 |
| Case | One run of a class, with its own position in the blocks; many run at once and each instance has its own | `MISSION-2.md`, R-3; `logical.md` LB7 |
| Action | A named operation the process ontology declares, with what it may write | `MISSION-2.md`, R-4, D-3; `functional.md` F-B17 |
| Guard | A named condition that refuses; MUST and MUST NOT are guards | `MISSION-2.md`, G2; `logical.md` LB6 |
| Strength | MUST and MUST NOT (refused when broken), SHOULD and SHOULD NOT (a typed warning that never blocks), MAY and MAY NOT (guidance) | `MISSION-2.md`, G2, R-5; `functional.md` F-B15 |
| Guidance | The normative text each action carries, with its strength | `MISSION-2.md`, R-4; `functional.md` F-B15 |
| Admissibility | The process's check: from stage, step, observed state, affordance and, where required, the estimated change in V, and nothing else | `MISSION-2.md`, R-4; `functional.md` F-B13 |
| Role check | The role policy's check: the actor's roles and the action's name, against the role–process coupling, and nothing else | `MISSION-2.md`, R-16; `coupling-analysis.md` 4 |
| State check | The process's admissibility check: a first stage over process and observed state, and an estimate where the process requires one; evaluated independently of the role check | `coupling-analysis.md` 4 |
| Named condition | A condition the process names and does not define; the process–domain coupling declares which facts it observes | `functional.md` F-C2, F-C8 |
| Deviation | A departure from the procedure, allowed only where the class declares it, to the named role and with a rationale, and always logged | `MISSION-2.md`, R-8; `functional.md` F-B34 |
| Conformance finding | A typed finding that a declaration or state does not meet a rule, never to be mistaken for a bug | `MISSION-2.md`, G1, R-5 |
| Typed refusal | A refusal of one closed set of kinds: conformance finding, not permitted, not afforded, stale, improvement rule broken, malformed oracle output, code failure, and the role and authority refusals | `MISSION-2.md`, R-5, R-16; `functional.md` F-B20 |
| Warning | The typed answer to a SHOULD or SHOULD NOT departure: the action lands and the warning is logged, never a refusal | `MISSION-2.md`, G2, R-5 |
| Stale | A refusal: the state a check read has changed since, at landing | `MISSION-2.md`, R-5; `functional.md` F-B19 |
| Admissible set | The actions an operator's roles hold now across every running case, read as a question and not an act | `functional.md` F-B21; `logical.md` LB13 |
| Assembly | The base's check of a class: refuses an inconsistent one, naming the part or coupling and the fault | `MISSION-2.md`, R-1, R-17; `logical.md` LB2 |

### The domain and outside systems

| Term | Meaning in Mission 2 | Where defined |
|---|---|---|
| Authority (of a kind of fact) | The one system that holds a kind of fact; declared per kind, and assembly refuses none or two. Distinct from the identity and role authority below | `MISSION-2.md`, G3, R-6; `logical.md` LR-2, LR-3 |
| Domain adapter | The binding of a domain ontology to one system, behind one interface: a version token, a conditional write, resumable observation and a declared refused-confirm outcome | `trade-studies/domain-interface.md`; `logical.md` LB12, OB1 |
| Observation | A fact read from a system, carrying its source and time (derived facts carry their inputs) | `MISSION-2.md`, R-6; `functional.md` F-B22 |
| Outside change | A change made in a system byoo does not own: expected, noticed at the next observation and never overwritten | `MISSION-2.md`, G3, R-6; `functional.md` F-B23 |
| Version token | The opaque value an adapter returns with a read and byoo hands back with a conditional write; per record, by the recommended grain | `trade-studies/domain-interface.md` |
| Declared action (declared write) | The only way a fact moves between systems; each states what a refused confirm leaves | `MISSION-2.md`, R-6; `functional.md` F-B24, F-B25 |
| Refused confirm | A write the authority declines; it leaves the outcome the write declared: deferred, staged or compensated | `MISSION-2.md`, R-6 |
| Affordance | What a system declares byoo may read, write or call; byoo acts on systems only through them and administers none | `MISSION-2.md`, Intent, G3; `functional.md` F-I3 |
| Action situation, action arena | An instance's part of the wider arena of machine systems and the real world; the instance reaches the real world only through sensors and actuators or operators' reports | `MISSION-2.md`, Intent |
| Operator | A person or agent who uses an instance to carry out the procedure; the primary beneficiary | `MISSION-2.md`, Intent |
| Command; custodian | Command sets goals, SOPs and authorities and rescopes metrics; the custodian provides and secures the systems everything runs on. Both stay in the background | `MISSION-2.md`, Intent |

### The metric vector

| Term | Meaning in Mission 2 | Where defined |
|---|---|---|
| Loss | One non-negative component of V, smaller is better, standing in for part of command's goals | `MISSION-2.md`, G4, R-7 |
| V | The metric vector's value: a vector of losses, never summed unless declared | `MISSION-2.md`, R-7 |
| Tolerance | The value against which a loss is reported; the aim is a declared tolerance around zero | `MISSION-2.md`, G4, R-7 |
| Oracle | A callable that takes a batch of states and returns a row of losses per state; typed and drop-in | `MISSION-2.md`, G4, R-7; `trade-studies/oracles.md` |
| Improvement rule | How a process uses the estimate: elementwise (no loss rises), directional (a declared weighting does not rise) or inform only | `MISSION-2.md`, G4, R-7; `functional.md` F-B18 |
| Estimate | The change in V one proposed action would cause, computed per proposed action before landing; not a state anyone keeps | `MISSION-2.md`, R-7; `functional.md` F-B18 |
| Conditioning map | A fixed declared transform from an oracle's raw attributes to losses; part of the vector's declaration | `coupling-analysis.md` CA-9; `trade-studies/blocks-and-metrics.md` |
| Cannot be determined | A typed result, apart from malformed output and a finding: an oracle, a system or the authority cannot say | `MISSION-2.md`, R-5, R-16, Agent's defaults |

### Logging

| Term | Meaning in Mission 2 | Where defined |
|---|---|---|
| Event | An attributed, immutable record the logging policy says to log; kinds come from the ontologies and from the base's own events | `MISSION-2.md`, G5, R-9; `coupling-analysis.md` 2.4 |
| Provenance kind | The envelope field that tells apart what byoo landed, what it observed, what an operator reported (with evidence) and a deviation | `MISSION-2.md`, R-8; `logical.md` LB10 |
| Envelope | What every event carries: id from content, case, time, actor, schema version, content hash and provenance kind; the base builds it | `logical.md` LB10; `trade-studies/logging-form.md` |
| Log store; store interface | The outside system an event is written to, through one interface: append, read by case and time range, verify, list partitions, retention, refuse rewrite | `MISSION-2.md`, R-9; `trade-studies/logging-form.md` |
| Partition | A slice of the log by time and case, the unit of retention | `MISSION-2.md`, R-9 |
| Hash link (chain) | A recommendation of the logging-form study, not a requirement: the store links each event in a partition to its predecessor's hash | `trade-studies/logging-form.md` |
| Version in force | The version of a class's declarations or of the metric vector that an event's computation ran under; recorded | `MISSION-2.md`, Non-goals, R-7; `functional.md` F-B35 |

### Roles and identity

| Term | Meaning in Mission 2 | Where defined |
|---|---|---|
| Role | A name a class declares and the role–process coupling grants actions to; byoo holds no one's assignment to it | `MISSION-2.md`, G9, R-16; `functional.md` F-C5 |
| Role–process coupling | The declaration of which roles may take which actions (NIST's permission assignment) | `MISSION-2.md`, Intent; `trade-studies/role-policy-authority.md` |
| Identity and role authority (authority interface) | The upstream system that verifies a credential and gives claims or groups; consulted through a typed, drop-in interface, like an oracle; byoo authenticates no one itself | `MISSION-2.md`, G9, R-16; `logical.md` LB11, OB4 |
| Credential; verified identity | What the actor presents; and the issuer and subject the authority returns for it, never the subject alone | `MISSION-2.md`, R-16; `trade-studies/role-policy-authority.md` |
| Not permitted to the role; credential not verified; authority unreachable | The three typed refusals of the role and authority path; the last is "cannot be determined" | `MISSION-2.md`, R-16; `functional.md` F-B20 |
| Core role-based access control | The NIST core model, read as a lookup of (role, action); hierarchies, constraints, attributes and delegation are future scope | `MISSION-2.md`, G9; `trade-studies/role-policy-authority.md` |

### Serving and the architecture

| Term | Meaning in Mission 2 | Where defined |
|---|---|---|
| MCP server; command line | How an instance is served: a protocol server and a command line, both adapters over the operations interface | `MISSION-2.md`, R-2, G6 |
| Operations interface | The protocol-free set of operations the core offers every surface: read the declarations, list what an operator may do, act, read a case or the instance's state | `logical.md` LB13, LR-7 |
| Outside binding | One of the four places a part reaches outside through its own drop-in interface: domain adapters, oracles, log stores, the authority | `coupling-analysis.md` 3; `logical.md` 1.2 |
| Seam | The one file where the surface touches the MCP SDK, so a change of SDK touches one place | `trade-studies/mcp-image.md` |
| Level (functional, logical, physical) | Functional: what the system must do and refuse; logical: the structure that serves it, only where a function needs it; physical: tools, formats and engines, left to phase 3 | `notes/architecture-practice.md` |
| Trade study | A choice that is hard to undo, made from alternatives with criteria, weights, scores, a robustness check and a recommendation | `notes/architecture-practice.md`; `MISSION-2.md`, R-13 |
| Good; good enough; done | The mission's three tests: operators with less effort and a record command trusts; R-1 to R-17 met, D-1 to D-11 complete (D-9 dropped), the architecture review passed before detailed design and the detailed design accepted before phase 4; no open item and his acceptance | `MISSION-2.md`, Definitions |

## Words that mean something else in `glossary.yaml`

`glossary.yaml` is the first mission's; where it defines the same word differently, the Mission 2 sense in the tables above governs Mission 2's records.

| Word | In `glossary.yaml` (first mission) | In Mission 2 |
|---|---|---|
| role | A name with a kind (person or machine) that stands for who acts | A name the class declares and grants actions to; the authority, not byoo, says who holds it |
| instance | One pairing at one version with its store, state and trajectory | A running MCP server of one class in one action situation |
| store | A directory of per-record files holding the process records of one scope | A system holding events (a log store) or facts (an authoritative system), behind an interface |
| adapter | A thin front end over the layer: the MCP server, the command line | Also the domain adapter, an outside binding to one system; the surface's adapters are over the operations interface |
| domain ontology; process ontology | Parameters of the base, the process ontology holding roles and permissions | Two of five parts; roles and permissions belong to the role policy and the role–process coupling |
| refusal | The typed answer in place of applying an action, with a closed set of kinds | The same idea, with Mission 2's closed set (including role and authority refusals) |
| guard | A predicate supplied as a function by a pairing | A named condition the process names and does not define; MUST and MUST NOT are guards |
| stage; status | A phase of a process; the position of a record in an ordered set | A lifecycle's phase; a step's status inside an AICC loop; no per-record status in the base |
| coupling constraint; coupling declaration | A law binding a status of the process factor to a domain constraint | A coupling policy: a declaration that joins two parts, six of them |
| assembly | Equipping the base with a pairing and checking it against its contract | The base's check of a class built from five parts and six couplings |
| trial | The result of running a proposed action without applying it | Not a term: an estimate is computed per proposed action, with no concept of its own |
| action | A named operation with what it changes | The same, with what it may write declared by stage and step |
| data product | What an instance exports in a stated form | What an instance is: a server operators use, readable by another system |

## From `gds-core`'s vocabulary to Mission 2's

`gds-core` is DSG's own library, surveyed and never a dependency (`trade-studies/gds-core.md`, recommendation G2: borrow vocabulary only). The paths are in the reference clone `gds-core` (read by file reads at `1285009`).

| `gds-core` term | Where in the clone | Mission 2's term |
|---|---|---|
| State space (X) | `docs/framework/guide/glossary.md` | The domain ontology's kinds of fact |
| Exogenous signal; BoundaryAction | `docs/framework/guide/glossary.md`, `docs/framework/guide/blocks.md` | An observation, or an outside change |
| Disturbance (bypasses the policy and enters the update) | `docs/framework/design/disturbance-formalization.md` | Outside change: it bypasses byoo and is noticed, never overwritten |
| Admissible input space (U_x) | `docs/framework/guide/glossary.md`; `AdmissibleInputConstraint` in `packages/gds-framework/gds/constraints.py` | The process's admissibility (the role check is a second, independent check) |
| Mechanism (the only blocks that write to state); state update map f | `docs/framework/guide/blocks.md`, `docs/framework/guide/glossary.md` | A declared write landed through an adapter; only a declared write changes state (`functional.md` F-B17) |
| Read dependency of a transition (`TransitionSignature`) | `packages/gds-framework/gds/constraints.py` | The process–domain coupling's reads and writable kinds |
| `StateMetric`: a declared structure and a callable | `packages/gds-framework/gds/constraints.py` | The metric vector's declaration and its oracle |
| Policy; Decision (d) | `docs/framework/guide/blocks.md`, `docs/framework/guide/glossary.md` | No counterpart: decisions are the operators', byoo mediates (`MISSION-2.md`, Intent) |
| Block (an atomic or composed unit); composition algebra | `docs/framework/guide/blocks.md` | Not taken. byoo's "block" is a lifecycle or an AICC loop, and its parts meet only through couplings |
| Trajectory | `docs/framework/guide/glossary.md` | Not mapped: byoo does not rebuild a state's history (`functional.md` F-B28) |
