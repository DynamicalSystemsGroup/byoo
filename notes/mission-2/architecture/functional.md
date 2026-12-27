# Functional architecture: what the base, a class and an instance must do and refuse

> **Superseded.** WP13's candidate, superseded by WP14c's functional architecture (`notes/mission-2/functional/README.md`) and WP14d's logical architecture; read it as a crosswalk only; its revisions are those spec 7.3 lists.

| | |
|---|---|
| **Status** | WP13 unit U1 (deliverable D-1 of `work-packages/WP13-scope-of-work.md`; serves WP13 G1, G5), a record under mission D-2 (`MISSION-2.md`). Reviewed fresh and merged into dev at 3d7f3b11. D-2 is a proposal for the chief engineer's architecture review at M5. |
| **Level** | Functional: what the system is intended to do and refuse, stated firmly enough that WP14's contracts and the later tests are written against it (`notes/architecture-practice.md`). Logical statements appear only where a function needs them. Nothing physical is required. |
| **Frame** | Mission 2 aims at a minimum viable product that the chief engineer can use to instantiate MCP servers as executable SOPs; the core is as small and simple as it can be made; examples serve as test fixtures and as demonstrations; Mission 2 supersedes Mission 1 (directions 55 to 57). |
| **Not here** | Blocks and the core boundary (U2); the domain-interface, oracle, logging-form, packaging and role studies (U3, U4); the coupling matrix and the order of checks (U5); the cut (U6); interface contracts and the catalogue fit check (WP14). |

**How to read it.** Each requirement has an id, `F-B` (base), `F-C` (concrete class) or `F-I` (deployed instance), and a trace. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "direction n" is the chief engineer's, as recorded in `work-packages/MISSION-2-decisions.md`; "L1" to "L5" are the Lessons in `notes/mission-2/research/catalogue/summary.md` ("Lessons for WP13"); "WP13 R-n" is the scope's own. Terms are used in `MISSION-2.md`'s sense. MUST, SHOULD and MAY in a requirement's text bind byoo, not the class's guidance.

**Names the mission itself uses** and that appear here as the mission's, not as choices: MCP; SysML v2, SQLite, MongoDB and RDF (OD-2's four representations); the container image of mission R-2 and mission G6; the MCP SDK (named by mission R-12, as a question for U4). Nothing else physical is named.

**Weighed against directions 55 to 57.** The concept audit and the catalogue were written before them. Here they are evidence of what a base has needed, never a constraint: no requirement below exists because the first mission did it, and each traces to the mission's own goals and requirements.

## 1. The base: the mechanism, with no policy

The base holds what is the same for every class (mission Intent: "the mechanism, with no policy"). It must do the following and refuse the following whatever the class says.

### 1.1 Assembly: making a class from parts

| ID | Requirement | Trace |
|---|---|---|
| F-B1 | The base MUST assemble a class from the five parts and the coupling policies, and MUST refuse an inconsistent class, naming the part or coupling and the fault. The metric vector MAY be empty and the role policy MAY hold one role. | mission R-1, G1 |
| F-B2 | No part refers to another. A coupling policy refers to the parts it joins, by name, and to nothing else; a part refers to no coupling. The base MUST refuse a part that names another part, a coupling that names a non-part, and a pair of parts that meet without a declared coupling. | mission R-17, G1 |
| F-B3 | A part, an outside binding (domain adapters, oracles, log stores, the authority) or a coupling policy MUST be replaceable by another meeting the same interface, revising only the coupling policies that name what changed. | mission R-17, G1 |
| F-B4 | The contracts and the base assume no representation and no surface. The core MUST NOT need a library of any representation (RDF, SysML v2, SQLite, MongoDB) or of the MCP surface to do its work; whether it needs the MCP SDK is U4's question (mission R-12). | mission R-2, G1, G8, direction 57 |
| F-B5 | Each kind of fact in a class MUST have exactly one declared authority; the base MUST refuse an assembly where a kind has none or two. | mission R-6, G3; L2 (summary.md) |
| F-B6 | The base MUST refuse at assembly an oracle that breaks the oracle interface, and an improvement rule that names a loss the declared metric vector does not hold (this second refusal is a reading of `coupling-hypothesis.md`, "Where coupling would still creep in", item 3, not of mission R-7 or G4; answered by `coupling-analysis.md` CA-17: a rule may name losses only as a weighting in the metric vector's declaration). | mission R-7, G4; `coupling-hypothesis.md` (context) |
| F-B7 | The base MUST refuse a logging policy that names the process or the domain other than through its process–logging and domain–logging couplings. | mission R-9, R-17, G5 |
| F-B8 | Errors MUST be typed so that a conformance finding is never mistaken for a bug, and a bug never for a finding. | mission G1, R-5 |

### 1.2 Procedures: the two blocks and many cases

| ID | Requirement | Trace |
|---|---|---|
| F-B9 | The base MUST provide two blocks to build processes from: a lifecycle, whose stages can be re-entered and which needs no final state, and an AICC loop, whose steps repeat. | mission G2, R-3 |
| F-B10 | The base MUST run many cases of one class at once, each with its own position in the blocks. | mission R-3, G2 |
| F-B11 | An AICC loop sits inside a lifecycle stage; an AICC step is not a stage. Nesting one lifecycle inside a step of another is not required by the mission; whether it is needed is the blocks study's (U3). The logical form of the two blocks is U2's. | mission G2; L5 (summary.md) |

### 1.3 Mediation: what an action needs before it lands

| ID | Requirement | Trace |
|---|---|---|
| F-B12 | The base MUST evaluate two checks separately and MUST let an action land only when both permit: the process's admissibility and the role policy's permission. Neither check reads the other's inputs. A refusal SHOULD report every check that failed (an inference from the independent evaluation of mission R-16 and the reasons of F-B21, not a statement of the mission). Function requires that both checks happen and stay independent; their order is U5's. | mission G2, G9, R-4, R-16 |
| F-B13 | The process's admissibility MUST depend on stage, step, observed state, affordance and, where the process requires it, the estimated change in the metric vector, and on nothing else. | mission R-4, G2 |
| F-B14 | The role policy's permission MUST depend only on the actor's roles: it is granted when the role–process coupling grants the action to one of them. | mission R-4, R-16, G9 |
| F-B15 | MUST and MUST NOT in the process are guards: an action that breaks one is refused. SHOULD and SHOULD NOT raise typed warnings that never block, and the action lands with its warning. MAY and MAY NOT are guidance. Each action carries its guidance. | mission G2, R-4, R-5 |
| F-B16 | A gate on observed state (zero, coverage, closure) MUST be a MUST guard on a named condition, which the process reads through its process–domain coupling; it MUST NOT depend on an estimated loss. A gate on an estimated loss within tolerance is a different thing (mission G4's improvement rules apply to the estimated change in V, not to a level against tolerance); whether it becomes an improvement setting or stays a misfit is the coupling analysis's (U5), and the fit check is WP14's. This file decides neither. | mission R-4, R-5, R-7, G4; L1 (summary.md) |
| F-B17 | An action MUST NOT write beyond what its stage and step declare they may write; the base MUST refuse the write as not permitted. | mission R-5; mission D-3 ("what each stage and step may write") |
| F-B18 | Where the process requires it, the base MUST estimate the change in the metric vector that one proposed action would cause, before landing it, and apply the declared improvement rule: elementwise (no loss rises), directional (a declared weighting does not rise), or inform only (the estimate is shown and nothing is required). The vector MUST be computed only when the process calls for it, and never summed unless the class declares it. The estimate is a computation on the proposed action; it is not a state the process or the domain keeps. | mission R-7, G4, G2; L4 (summary.md) |
| F-B19 | An action checked against observed state MUST land only if that state still holds when it lands; if it has changed, the base MUST refuse as stale. The meaning is firm: the state the check read has changed since (mission R-5, G3; the first mission's staleness, `concept-audit.md` CN-52, is evidence of the need, not a constraint). Only its exact contract form is WP14's. | mission R-5, G3 |
| F-B20 | The base MUST type its refusals apart: conformance finding; not permitted (a MUST or MUST NOT broken, including a write beyond the stage and step); not afforded; stale; improvement rule broken; malformed oracle output; code failure; and, from the role policy, not permitted to the role, credential not verified, and authority unreachable (cannot be determined). A SHOULD departure is a warning, never a refusal. | mission R-5, R-16, G2, G1 |
| F-B21 | An operator MUST be able to read, without acting, which actions their roles hold now across every running case, each with its guidance and the reasons for any refusal (admissible set read as a question, not an act). | mission R-4, G6, G2; RS6 finding 7 (`research/RS6-mission-twin.md`) |

### 1.4 The domain: facts the base does not own

| ID | Requirement | Trace |
|---|---|---|
| F-B22 | Observations MUST carry their source and time; derived facts MUST carry their inputs. | mission R-6, G3 |
| F-B23 | Outside change MUST be treated as normal operation: the base MUST notice a change made in a system it does not own, at the next observation, and MUST never overwrite it. The grain of notice (per fact, per kind, per commit) is the domain-interface study's (U3). | mission G3, R-6; L3 (summary.md) |
| F-B24 | Facts MUST move between systems only by declared actions; the base MUST refuse an undeclared move. | mission G3, R-6 |
| F-B25 | Each declared write MUST state what a refused confirm leaves: deferred, staged or compensated. The base adds no concept for "staged" and none for a trial; the three outcomes are values of that declaration, and an estimate is computed per proposed action (F-B18). | mission R-6, R-7; L4 (summary.md) |
| F-B26 | Another system MUST be able to read an instance's state, and an instance MUST be able to write to another system by a declared action. | mission R-1, G3 |
| F-B27 | No contract MAY assume a local store: a remote store MUST satisfy the same contracts as a local one. | mission R-6 |
| F-B28 | The base MUST NOT assume the full state is persisted and MUST NOT rebuild it; the state stays in its authoritative systems. | mission G5, non-goals; RS6 finding 3 |

### 1.5 The metric vector: surrogates for command's goals

| ID | Requirement | Trace |
|---|---|---|
| F-B29 | At run time the base MUST refuse oracle output that is not a finite, non-negative vector of the declared length, and MUST type "cannot be determined" apart from a finding. Oracles written outside byoo's pipeline MUST drop in unchanged. | mission R-7, G4, G1 |
| F-B30 | The metric vector MUST be versioned: a rescoped vector needs no code change, and each computation MUST name the version it used. Each loss has a tolerance against which it is reported. | mission R-7, G4 |

### 1.6 The logging policy: exactly what the class says

| ID | Requirement | Trace |
|---|---|---|
| F-B31 | The base MUST log exactly what the class's logging policy says, to the stores it names: nothing more, and nothing less. The policy MAY name the base's own events (refusals, checks, metric computations, authority results). | mission G5, R-9 |
| F-B32 | Every logged event MUST be append-only and immutable, carry a schema version, be attributed by case, time and actor, be content-hashed, be partitioned by time and case, and be written through a store interface; retention is declared. The base MUST refuse a rewrite. | mission R-9, G5 |
| F-B33 | An instance's working state and response time MUST NOT grow with the logs. | mission R-9 |
| F-B34 | Logged events MUST be attributed and MUST distinguish what byoo landed, what it observed, what an operator reported doing in the world (with evidence), and a deviation. A deviation is allowed only where the class declares it, to the named role and with a rationale, and is always logged; the base MUST refuse an undeclared one. | mission R-8 |
| F-B35 | The versions in force (the class's declarations, the metric vector) MUST be recorded with what runs under them. | mission non-goals ("the versions in force are recorded"), R-7 |

### 1.7 Identity and roles: who is acting

| ID | Requirement | Trace |
|---|---|---|
| F-B36 | The base MUST check the actor's credential with the declared upstream identity and role authority, through a typed, drop-in interface, and MUST bind the verified identity to roles. It MUST keep no identities and no role assignments of its own, and authenticate no one by itself. | mission R-16, G9 |
| F-B37 | The authority MUST be replaceable by another with no code change. | mission R-16, G9 |
| F-B38 | The role policy is core role-based access control; hierarchies, constraints (independence between roles), attributes and delegation are future scope, as are rules that need the case's history with the actor (separation of duty, which the hypothesis files as a history constraint). The base MUST NOT acquire a concept for them. | mission G9, Scope at a glance |

### 1.8 Serving and size

| ID | Requirement | Trace |
|---|---|---|
| F-B39 | Each class MUST be servable as an MCP server, with the command line an adapter over the same interface, and with a container image definition that builds locally. Publishing images and hardware are the custodian's. | mission R-2, G6 |
| F-B40 | The core MUST be as small and simple as it can be made, measured as mission R-12 measures; everything not needed there sits in the parts' adapters, representation packages, examples or the surface. The base holds no policy, and takes nothing as a requirement because the first mission built it. | mission G8, R-12, direction 57, direction 56 |

## 2. A concrete class: five parts and six couplings

A class is the base equipped with the five parts and their coupling policies (mission Intent). Each part says what it says in its own terms and refers to no other part (F-B2). Which pairs must meet, and the policy that joins each, is U5's; the table names the six the mission declares, and says what each is for.

### 2.1 The parts

| ID | The class MUST declare | Trace |
|---|---|---|
| F-C1 | **Domain ontology:** the kinds of fact, their shape, the one authority of each (F-B5), what byoo does with each (read, write, observe), the events its facts undergo, and which write leaves what on a refused confirm (F-B25). One domain ontology spans all of a class's systems; several systems are not several ontologies. | mission G3, R-6, Intent; L2 (summary.md) |
| F-C2 | **Process ontology:** lifecycles and AICC loops built from the two blocks (F-B9), their stages, steps, actions, guards and guidance with its strength (F-B15), and the events it emits. It states conditions by name and does not define them. | mission G2, R-3, R-4 |
| F-C3 | **Metric vector:** the losses, a typed oracle for each, a tolerance for each, and a version; possibly empty. | mission G4, R-7 |
| F-C4 | **Logging policy:** what triggers a log, what is logged when each trigger fires, how and where, and the retention, naming the process and domain only through its couplings. | mission G5, R-9 |
| F-C5 | **Role policy:** the roles, and how the authority's claims or groups map onto them; at least one role. | mission G9, R-16 |
| F-C6 | **Deviations** are not a sixth part: the class declares where a deviation is allowed, to which role and with what rationale. Which of the five parts holds the declaration (the process ontology, with the role named through role–process, is the likely home) is U2's to place. | mission R-8 |

### 2.2 The couplings

| ID | Coupling | It MUST declare | Trace |
|---|---|---|---|
| F-C7 | Role–process | Which roles may take which actions. | mission R-16, G9 |
| F-C8 | Process–domain | Which domain facts each named condition observes, and which kinds of fact each stage and step may write. A gate on observed state is declared here (F-B16). | mission R-4, R-6, G3; L1 |
| F-C9 | Domain–metric | Which domain state each loss's oracle evaluates. | mission R-7, G4 |
| F-C10 | Process–metric | Which actions need an estimated improvement, and under which rule (F-B18). | mission R-7, G4, G2 |
| F-C11 | Process–logging | Which process events trigger a log, and what process state is logged when they fire. | mission R-9, G5 |
| F-C12 | Domain–logging | Which domain events trigger a log, and what facts are logged when they fire. | mission R-9, G5 |

Function requires that a pair of parts that must meet is joined by a declared coupling (F-B2). Whether each of the six is needed in every class, whether a seventh pair is ever needed, and whether a coupling is shared between classes are the coupling analysis's (U5), which tests `coupling-hypothesis.md`. This file takes the mission's six as given.

### 2.3 What a class must be

| ID | Requirement | Trace |
|---|---|---|
| F-C13 | A class MUST render, from its declarations alone, a readable procedure: purpose, roles, stages and steps, checks, sign-offs, metrics and guidance. | mission R-10, G6 |
| F-C14 | An author MUST be able to write a class outside the repository from a written SOP with no change to byoo and no byoo code beyond the oracles; the class reads back as the SOP. | mission R-14, Stakeholders (class authors), G7 |
| F-C15 | Any class MUST run as two instances side by side with separate state, cases and logs. | mission R-14, Intent |
| F-C16 | Example classes MUST each serve as a test fixture for the base and as a demonstration of how to use byoo; the contract suite MUST run on them, and each pattern example (OB-CAIE, DEER) MUST run end to end with no code added to the core. Examples over RDF, SysML v2, SQLite and MongoDB are drawn from existing processes and domains only where the product needs them. | mission R-11, G7, direction 57, direction 56 |
| F-C17 | Each catalogued system MUST be expressible as a class; a misfit is resolved in the contracts or declared out of scope. (The fit check against the contracts is WP14's.) | mission R-13, D-1 |

## 3. A deployed instance: one class, one action situation

An instance is a running MCP server of one class, embedded in one action situation: a data product that operators use to read the situation and coordinate (mission Intent).

| ID | Requirement | Trace |
|---|---|---|
| F-I1 | An instance MUST serve its class as an MCP server and as a command line over the same interface (F-B39). | mission R-2, G6 |
| F-I2 | Each part that binds outside (domain ontology to systems, metric vector to oracles, logging policy to log stores, role policy to the authority) MUST do so through its own drop-in interface; the binding swaps on its own. Which parts bind to what, and the process ontology's place, are U5's. | mission G1, R-17 |
| F-I3 | An instance MUST be able to read, write and call the machine systems of its arena only through declared affordances, and MUST administer none of them. | mission Intent (action arena), Scope at a glance, Stakeholders (custodian) |
| F-I4 | An instance MUST reach the real world only through sensors and actuators or operators' reports; it records an operator's report of an action in the world, with its evidence (F-B34), and does not perform or verify the action itself. | mission Intent, Scope at a glance, R-8 |
| F-I5 | An operator MUST be able to deviate from the procedure where the class allows it, with a recorded reason (F-B34), and to act where they already work: the instance does not require that the work happen through it. | mission Stakeholders (operators), R-8, Non-goals ("enforcing use") |
| F-I6 | An instance MUST show each operator their own work: what is theirs to do across all running cases, what they may do and why, and how each action would move the metrics (F-B21, F-B18). | mission G6, R-4, Success |
| F-I7 | An instance MUST report what it cannot see with typed results (stale, not afforded, cannot be determined) rather than guess. The guarantee covers mediated actions only. | mission R-5, R-16; `MISSION-2-primer.md` section 5 |
| F-I8 | An instance's log MUST be consumable by another data product from the stores the policy names, with the envelope and its schema version readable without the instance running. | mission G5, R-9; RS6 finding 10 |
| F-I9 | The instance's container image MUST build and run locally for each example; where, how and by whom it is published is the custodian's. | mission R-2, Scope at a glance |
| F-I10 | The guides' path, from writing a class to using an instance, MUST run as written, through the installed command and MCP. | mission R-14, G6 |

## 4. Checks this file holds

**L1 (observed-state gate).** F-B16 and F-C8 hold it as a MUST guard on a named condition joined by process–domain. The tolerance gate is left to U5, and the fit check to WP14. Cited to `catalogue/summary.md`, "Lessons for WP13".

**L2 and L5 (logical forms).** F-B5 and F-C1 state the function (one ontology spans systems, one authority per kind of fact); F-B11 states that AICC loops sit inside stages. Their logical form (one ontology and many adapters; the two blocks and nesting) is U2's, with nesting for U3.

**L3 (outside change).** F-B23 holds it as normal operation. The grain of notice is U3's.

**L4 (no concept for "staged" or a trial).** The file adds no such concept. "Staged" appears only as one of three values of a write's declaration of what a refused confirm leaves (F-B25, mission R-6); an estimate is a computation on one proposed action (F-B18, mission R-7, "per trial"). The concepts this file introduces are the mission's: part, coupling, block, case, stage, step, action, guard, guidance, check, authority, binding, event, version.

**Nothing required because the first mission did it.** The requirements trace to mission goals and requirements and to the directions, not to the first mission's behaviour. Where the concept audit or the catalogue supplied a function (F-B19, F-B21), the function is read from a mission requirement or goal and marked as such.

## 5. Open points, named and not filled

| Point | Where it goes |
|---|---|
| Whether the role policy limits what a role may read, as well as what it may do (the hypothesis's first open question; the primer says "what it may read stays open for D-2") | U5; then WP14 |
| Whether an improvement rule may name a single metric (F-B6 refuses one that names an absent loss; the hypothesis's second open question) | Answered by `coupling-analysis.md` CA-17 |
| How event kinds are declared in the ontologies and how they version with the envelope | U3, U4; WP14 |
| Whether a coupling policy belongs to one class or can be shared | U5 |
| The exact contract form of "stale" in F-B19 (its meaning is firm) | WP14 |
| Whether more than one role may be active in a call (core role-based access control's sessions; RS7 finding 2 says one call under one identity suffices) | WP14 |
| The granularity of a human's permission to an actor, if finer than core role-based access control (RS6, "where sources are thin") | Future scope (mission G9) |

## 6. Trace tables

### 6.1 Mission requirements

| ID | Served by |
|---|---|
| R-1 | F-B1, F-B26 (assembly refused; an instance is readable and writes by declared action); F-C1 |
| R-2 | F-B4, F-B39, F-I1, F-I9 |
| R-3 | F-B9, F-B10, F-C2 |
| R-4 | F-B12, F-B13, F-B14, F-B15, F-B16, F-B21, F-I6 |
| R-5 | F-B8, F-B15, F-B17, F-B19, F-B20; F-I7 |
| R-6 | F-B5, F-B22, F-B23, F-B24, F-B25, F-B27; F-C1 |
| R-7 | F-B6, F-B18, F-B29, F-B30; F-C3, F-C9, F-C10 |
| R-8 | F-B34; F-C6, F-I4, F-I5 |
| R-9 | F-B7, F-B31, F-B32, F-B33; F-C4, F-C11, F-C12 |
| R-10 | F-C13 |
| R-11 | F-C16 |
| R-12 | F-B4 (the MCP SDK question), F-B40 |
| R-13 | F-C17 (catalogue fit, WP14). "No change to `src/byoo` before detailed design" is a process rule, which does not bear on the functional architecture |
| R-14 | F-C14, F-C15, F-I10 |
| R-15 | Does not bear on the functional architecture: layout, metadata, docstrings and the documentation build are physical and phase 4's. F-B40 holds the core's size |
| R-16 | F-B12, F-B14, F-B20, F-B36, F-B37; F-C5, F-C7 |
| R-17 | F-B2, F-B3, F-B7; F-I2 |

### 6.2 Mission goals

| Goal | Served by |
|---|---|
| G1 | F-B1 to F-B4, F-B8, F-B29; F-I2 |
| G2 | F-B9 to F-B12, F-B15, F-B18, F-B20; F-C2 |
| G3 | F-B5, F-B22 to F-B26, F-B28; F-C1, F-C8; F-I3 |
| G4 | F-B6, F-B16, F-B18, F-B29, F-B30; F-C3, F-C9, F-C10 |
| G5 | F-B7, F-B28, F-B31 to F-B33; F-C4, F-C11, F-C12; F-I8 |
| G6 | F-B21, F-B39; F-C13; F-I1, F-I6, F-I10 |
| G7 | F-C14, F-C16 |
| G8 | F-B4, F-B40 |
| G9 | F-B12, F-B14, F-B36 to F-B38; F-C5, F-C7 |

### 6.3 Directions 55 to 57

| Direction | Bears on the functional architecture as |
|---|---|
| 55 (the name dropped; a minimum viable product) | The frame: the product is an MCP server per class, usable by the chief engineer (F-B39, F-I1, F-I10). The name of the surface does not bear on function; it is settled in the logical record and D-5. |
| 56 (Mission 2 supersedes Mission 1) | Nothing is required because the first mission did it (F-B40, section 4); examples are drawn from existing processes only where the product needs them (F-C16); no first-mission behaviour, test or name is a constraint. |
| 57 (a small core; examples that do double duty) | F-B4, F-B40 (the core as small and simple as it can be made); F-C16 (examples as test fixtures and demonstrations). |
