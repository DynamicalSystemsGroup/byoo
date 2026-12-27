# Coupling analysis: which parts meet, what joins them, what each binds outside, and the order of checks

> **Superseded.** WP13's candidate, superseded by WP14c's functional architecture (`notes/mission-2/functional/README.md`) and WP14d's logical architecture; read it as a crosswalk only; its revisions are those spec 7.3 lists.

| | |
|---|---|
| **Status** | WP13 unit U5 (deliverable D-4 of `work-packages/WP13-scope-of-work.md`; serves WP13 G4), the coupling analysis of mission D-2 (`MISSION-2.md`). It tests `coupling-hypothesis.md` and replaces it as the working statement; the hypothesis stays as a dated record (WP13 default 6). Reviewed fresh and merged into dev at 3d7f3b11. D-2 is a proposal for the chief engineer's architecture review at M5. |
| **Level** | Functional and logical: which pairs of parts meet, the policy that joins each, what each part binds outside and through which interface, and the order of the checks at action time. Nothing physical is chosen; the interfaces named are the logical ones the trade studies recommend. |
| **Frame** | A minimum viable product that the chief engineer can use to instantiate MCP servers as executable SOPs; a core as small as it can be made; Mission 2 supersedes Mission 1 (directions 55 to 57). |
| **Not here** | Interface contracts, invariants and versions, and the fit check of the catalogue against the contracts (WP14); the cut (U6). |

**How to read it.** "F-n" are `functional.md`'s ids; "LB", "OB" and "LR" are `logical.md`'s blocks, outside bindings and logical requirements; "mission R-n" and "mission Gn" are `MISSION-2.md`'s; "direction n" is the chief engineer's, as recorded in `work-packages/MISSION-2-decisions.md`; "L1" is the first Lesson in `notes/mission-2/research/catalogue/summary.md` ("Lessons for WP13"); "RS3" to "RS7" are the research records under `notes/mission-2/research/`; "WP13 R-n" is the scope's. The studies are under `trade-studies/`: `blocks-and-metrics`, `domain-interface`, `oracles`, `logging-form`, `mcp-image`, `role-policy-authority` and `gds-core`. Terms are used in `MISSION-2.md`'s sense. Part and coupling names are written as the mission writes them: the five parts are the domain ontology, the process ontology, the metric vector, the logging policy and the role policy; the six couplings are role–process, process–domain, domain–metric, process–metric, process–logging and domain–logging (the dash is an en dash).

**First-mission evidence is precedent, not constraint** (direction 56). `packages/scat-tools/src/scat_tools/coupling.ini` and `docs/coupling-build.md` are the one built process–domain declaration. They show the form working: a declaration of its own that names both sides, that neither side names, read by one evaluator that refuses a malformed declaration at load. Their content differs from Mission 2's process–domain coupling: they grade the severity of a domain rule by a page's status (a threshold from a status; a ladder of tiers), and they hold wording sections that the base does not read. Mission 2's process–domain coupling declares what a named condition observes and what a stage or step may write (F-C8). Grading a rule's strictness by process state is the catalogue's misfit for WP14 (`summary.md`, process–domain), and presentation text belongs to the surface (OB5), not to a coupling.

## 1. The hypothesis tested: one row per claim

Verdicts are kept, changed or dropped. Nothing is dropped outright; five claims change. Evidence is cited by id so a reviewer can follow each one.

### 1.1 The rule and the parts

| Id | Claim of the hypothesis | Verdict | Reason and evidence |
|---|---|---|---|
| CA-1 | No part refers to another; a coupling policy refers to both parts it joins, by name; everything is in the base's vocabulary; the base alone composes the parts; changing a part revises only the couplings that name it | kept | It is mission R-17 and G1 as written (F-B2, F-B3; LB1, LB2). The precedent has the same form. Tested by assembly: a part naming another, or a coupling naming a non-part, is refused (F-B2) |
| CA-2 | Domain ontology says, in its own terms only: kinds of fact, schemas, authorities; the kinds of event its facts undergo | kept | F-C1, F-B5, F-B23. It also declares what a refused confirm leaves for each write (F-B25) and spans all the class's systems (LR-1). Neither refers to another part |
| CA-3 | Process ontology says, in its own terms: stages, steps, actions, guards over its own state and over named conditions it does not define; the events it emits | kept | F-C2, F-B15, LB4 to LB6. It also holds guidance with its strength and the places a deviation is allowed. It names no role: who may take an action, including a deviation, is granted in role–process (F-B14, F-C6); LB6's "to the named role" is read that way |
| CA-4 | Metric vector says, in its own terms: losses with typed inputs, tolerances, a version | changed | The vector declares loss names, orientation, tolerance, improvement rules with any weighting, the oracle binding, the conditioning of an oracle's raw attributes into losses, and a version (`blocks-and-metrics` B1; `oracles` O1; RS3 finding 9). "Typed inputs" cannot name domain facts without breaking F-B2: the vector declares only the oracle's own input names, and domain–metric binds them to the domain (CA-9) |
| CA-5 | Logging policy says, in its own terms: triggers and payloads, and how and where to log | changed | F-B7 and mission G5 forbid the policy to name process or domain events except through its couplings. In its own terms the policy holds the triggers and payloads over the base's events, the stores, partitions and retention. Triggers and payloads over process and domain events are declared in process–logging and domain–logging (F-C4, F-C11, F-C12) |
| CA-6 | Role policy says, in its own terms: role names, and how the authority's claims or groups map onto them | kept | F-C5, G9; `role-policy-authority` (A): the declared mapping stays in byoo, membership in the authority |

### 1.2 The six couplings

| Id | Claim | Verdict | Reason and evidence |
|---|---|---|---|
| CA-7 | Role–process: which roles may take which actions | kept | F-C7, F-B14; granted by action, keyed by no stage or status (`logical.md` section 4.1, CN-28). The study maps it to NIST's permission assignment (`role-policy-authority`) |
| CA-8 | Process–domain: which domain facts each named condition observes; which kinds of fact each stage and step may write | kept | F-C8, F-B16, F-B17; the precedent's form. A gate on observed state is declared here (L1; section 5) |
| CA-9 | Domain–metric: which domain state each loss's oracle evaluates: the conditioning map | changed | **A shift in sense:** the catalogue's "conditioning map" (`policy-and-eligibility`, item 10) is the binding from domain state to a loss's oracle, which here is the input side and stays in domain–metric; the term in this row's claim and below is RS3 finding 9's, a transform of an oracle's raw attributes into losses. WP14's fit check should read the catalogue's use as the input binding. The input side stays: the coupling binds each oracle input name to domain facts (F-C9; LB9 through LB12). The conditioning map does not: it turns an oracle's raw attributes into losses, names no domain fact, and command rescopes it with the vector, so it sits in the vector's declaration (RS3 finding 9; `blocks-and-metrics`, left to this analysis). A rescope then revises the vector alone, not the coupling |
| CA-10 | Process–metric: which actions need an estimated improvement, and under which rule | kept | F-C10, F-B18; the coupling names a rule by name and an action, not a loss (CA-17) |
| CA-11 | Process–logging: which process events trigger a log, and which process state is logged | kept | F-C11, F-B7; mission G5 |
| CA-12 | Domain–logging: which domain events trigger a log, and which facts are logged | kept | F-C12, F-B7; mission G5. The catalogue strains it only as a secondary strain (one store holding record and log), which is the logging policy's (`summary.md`, logging policy) |
| CA-13 | These six are the pairs that meet; the hypothesis adds no seventh | kept | Section 2 tests all ten pairs. RS6 finding 8 and `logical.md` section 1.3 reach the same; no catalogue misfit asks for a seventh coupling (the two nearest, an attestation's approver and a permission by case state, are handled in section 2.3) |
| CA-14 | The base adds its own events (refusals, checks, metric computations, authority results), which the logging policy may name directly; and the envelope every event carries (case, time, actor, content hash, schema version) | kept | F-B31, F-B32, LB10. The envelope also carries what `logging-form` D recommends (the roles bound and the provenance kind that tells landed, observed, reported and deviation apart: F-B34). The base fills the envelope; no part declares it, so it needs no coupling (section 2.2) |

### 1.3 Where coupling would still creep in

| Id | Claim | Verdict | Reason and evidence |
|---|---|---|---|
| CA-15 | Separation of duty needs the case's history and the actor, would join the two checks, and is future scope | kept | F-B38, mission G9, RS6 finding 6; the catalogue files it as future scope (`policy-and-eligibility`). Admitting it later means a third independent check over history and actor; it must not become an input of the role check or of the state check (mission R-16) |
| CA-16 | Ownership makes a permission depend on domain state; future scope too | kept | The catalogue's role–process misfit (a permission conditioned on a page's status, `pairing-scat`, `work-packages`) is the same strain: it reads process or domain state into the role check, against mission R-16. The role check stays a function of roles and the action name (F-B14) |
| CA-17 | Improvement rules naming single metrics break when a metric goes, and assembly catches it | changed | Answered in 6, question 2. A rule may name losses, but only in the vector's declaration as a weighting; the process ontology and the couplings name a rule, never a loss. The assembly refusal holds (F-B6). The claim that a whole-vector rule alone survives a rescope is replaced: a rescope revises the vector's declaration, which carries both the losses and the rules over them |

### 1.4 The instance level

| Id | Claim | Verdict | Reason and evidence |
|---|---|---|---|
| CA-18 | Domain ontology binds to the systems that hold its facts, through domain adapters | kept | F-I2, LB12, OB1; `domain-interface` D1 (version token per record, conditional write, resumable observation, declared refused-confirm outcome) |
| CA-19 | Process ontology binds to nothing outside; it runs in the base | kept | LB4 to LB8 are in the core; the surface binds to the instance over LB13, not to a part (LR-7, `mcp-image`). Its reads of the domain pass through process–domain, which is not a binding of its own |
| CA-20 | Metric vector binds to oracles, through the oracle interface | kept | F-B29, LB9, OB2; `oracles` O1. An oracle receives its states from the base by domain–metric; it holds no binding to a domain system (mission R-17: no part's code calls another's) |
| CA-21 | Logging policy binds to log stores, through the store interface | kept | F-B32, LB10, OB3; `logging-form` D |
| CA-22 | Role policy binds to the identity and role authority, through the authority interface | kept | F-B36, F-B37, LB11, OB4; `role-policy-authority` A |
| CA-23 | Couplings bind nothing outside; an instance is a class, plus these four bindings, plus its cases' state; each binding swaps on its own | kept | F-B3, F-I2; LB2 evaluates couplings in the core. The cases' state is working state only (F-B28, F-B33) |

### 1.5 At action time

| Id | Claim | Verdict | Reason and evidence |
|---|---|---|---|
| CA-24 | Step 1: the authority turns the credential into an identity and its roles | kept | F-B36; LB11. Made precise in section 4: a failure here ends the action before either check |
| CA-25 | Step 2: the role check is the role policy with its role–process coupling | kept | F-B14, mission R-16 |
| CA-26 | Step 2: the state check is the process ontology with its process–domain coupling, reading observed state through the adapters | kept | F-B13, mission R-4; its first stage |
| CA-27 | The two checks are evaluated separately; they commute; the action proceeds only if both permit; a refusal reports every check that failed | kept | Mission R-4, R-16, G2; F-B12. Stated with proof and the reporting rule in section 4 |
| CA-28 | Step 3: the estimate runs only where process–metric requires it and only after both checks permit, completing the state check | changed | The estimate is an input of the process's check (mission R-4, F-B13), so it belongs to the state check, which then does not wait on the role check. It runs where process–metric requires it and the state check's first stage permits; waiting for the role check would make the state check's completeness depend on the role check's result (section 4). When identification fails neither stage runs, because identification is neither check |
| CA-29 | Step 4: land through the domain adapter | kept | F-B19, F-B25, LB8, LB12. Landing carries the stale test and the declared refused-confirm outcome |
| CA-30 | Step 5: each event that fires a trigger is logged with its payload | kept | F-B31, LB10. The refusal path logs too, where the policy names refusals as base events; log is the last step on every path |

## 2. The class-level matrix

### 2.1 The matrix

The five parts in the mission's order are 1 domain ontology, 2 process ontology, 3 metric vector, 4 logging policy and 5 role policy. Each of the ten unordered pairs has one row, in the order (1,2), (1,3), (1,4), (1,5), (2,3), (2,4), (2,5), (3,4), (3,5), (4,5).

| Pair | Part A | Part B | Meets | Coupling policy | Declares | Present when |
|---|---|---|---|---|---|---|
| 1-2 | domain ontology | process ontology | meets | process–domain | which domain facts each named condition observes; which kinds of fact each stage and step may write | the process names a condition or declares a write |
| 1-3 | domain ontology | metric vector | meets | domain–metric | which domain state each loss's oracle evaluates, bound to the oracle's input names | the vector holds a loss |
| 1-4 | domain ontology | logging policy | meets | domain–logging | which domain events trigger a log, and which facts are logged when they fire | the logging policy has a trigger on a domain event |
| 1-5 | domain ontology | role policy | does not meet | none | nothing | never |
| 2-3 | process ontology | metric vector | meets | process–metric | which actions need an estimated improvement, and under which rule | the vector holds a loss (it may name no action) |
| 2-4 | process ontology | logging policy | meets | process–logging | which process events trigger a log, and which process state is logged when they fire | the logging policy has a trigger on a process event |
| 2-5 | process ontology | role policy | meets | role–process | which roles may take which actions | always |
| 3-4 | metric vector | logging policy | does not meet | none | nothing | never |
| 3-5 | metric vector | role policy | does not meet | none | nothing | never |
| 4-5 | logging policy | role policy | does not meet | none | nothing | never |

Six pairs meet, each joined by one of the mission's six couplings; four do not, and no coupling joins them.

**Indirect reach.** A pair that does not meet may still be related through two pairs that do. The one that matters is the domain ontology and the role policy, which the process ontology relates: a role is granted actions of the process (role–process), and each stage and step that affords an action declares the kinds of fact it may write (process–domain). So a role whose granted actions are afforded only in part of the process can change only part of the domain: what it can change is bounded by those actions' declared writes, within the write scopes of the stages and steps that afford them. That reach follows from the two couplings and the process's affordances, is declared by none of them, and needs no coupling of its own; changing it means changing a grant, an action's declared writes, a write scope or an affordance. At run time it is the conjunction at deciding (section 4): the role check permits the action without reading the domain, and the state check permits the write without reading the roles.

**How a test reads it (mission R-17).** The table is the only one whose header row is exactly `| Pair | Part A | Part B | Meets | Coupling policy | Declares | Present when |`. A test parses its ten rows and uses four columns as data: Part A and Part B (one of the five part names above, exactly), Meets (`meets` or `does not meet`) and Coupling policy (one of the six names above, or `none`). Declares and Present when are prose for a reviewer, except that Present when is the condition for check 2 below. The test then asserts, against the code:

1. The set of coupling kinds the base knows is the set of non-`none` cells, and each kind joins exactly the two parts of its row.
2. For each pair marked `meets` whose Present when holds in a fixture class, deleting the coupling makes assembly refuse the class, naming the pair (F-B2). For each pair marked `does not meet`, an assembly that declares a coupling joining it is refused.
3. No part's declaration type has a field that names another part, and no coupling's declaration names anything but its two parts (F-B2, mission R-17).
4. One swap test per part and per coupling (F-B3): replace it, change nothing else, and only the couplings naming it need revising.

The matrix is a closed set by this analysis: the base holds no coupling for a seventh pair (`logical.md` section 1.3). A later mission that admits a richer role policy or glossary views reopens it by a recorded call.

### 2.2 Why each pair that does not meet does not

| Pair | Reason and evidence |
|---|---|
| Domain ontology and role policy | The role check reads the actor's roles and the action name only (F-B14, mission R-16). A permission that reads domain state is ownership, which is future scope (CA-16, F-B38). The two are related only indirectly, through the process ontology (indirect reach, 2.1) |
| Metric vector and role policy | Nothing in a loss or its tolerance depends on who acts; the role check reads no estimate (F-B14) |
| Metric vector and logging policy | The metric vector emits no event kind of its own. A metric computation, with the version it used, is a base event (F-B30, F-B35) that the logging policy names directly (F-B31). The catalogue records no misfit on this pair (`summary.md`: no misfit strains the metric vector) |
| Logging policy and role policy | The actor and the roles bound are envelope fields the base fills (F-B32, F-B34; `logging-form` L1), and "not permitted to the role", the authority's results and the other refusals are base events the policy names directly. The policy never needs to read a role: a trigger conditioned on role would be ownership by another name |

### 2.3 The two strains that ask for a seventh coupling, and why they do not get one

- **An attestation's recorded approver should be the confirmer's verified identity** (`summary.md`, process–domain: `document-assurance`, `pairing-agentic-glossary`). That would join the role policy to the domain directly. It is met without a coupling: a sign-off is an event kind of the process ontology (`logical.md` CN-19), and the envelope carries the verified actor (LB10). If a class must also hold the approver as a domain fact, that is a fit-check item for WP14, and the pressure it shows is for a role–domain coupling that this analysis does not admit (F-B38).
- **A permission that depends on the case** (`pairing-scat`, `work-packages`). Role–process grants by action; a state-dependent grant would read process state into the role check against mission R-16. The case is met by state-dependent admissibility, which is the process's check (CN-28, `logical.md` section 4.1).

### 2.4 The base's own events

The base is not a part. Its events need no coupling: the logging policy may name them directly (F-B31, mission G5), and the base builds the envelope (LB10).

| Base event | Raised at (section 4) | What it names (never an offending value, LR-6) |
|---|---|---|
| Authority result | Step 1 | verified; credential not verified; authority unreachable |
| Check result | Steps 2 and 3 | the check (role, state first stage, estimate), permit or refuse, the typed kind (F-B20), the declared names involved |
| Refusal | Step 4, or Step 5 for stale | the typed refusal of F-B20 |
| Metric computation | Step 3 | the metric vector's version, the action, the rule applied |

## 3. The instance level: what each part binds outside

| Part | Binds to | Through (logical interface; block) | Chosen by | A swap needs |
|---|---|---|---|---|
| Domain ontology | the systems that hold its facts: one adapter per system, any number per ontology | the domain adapter: version token, conditional write, resumable observation with "cannot say, re-read", declared consistency scope and refused-confirm outcome (LB12, OB1) | `domain-interface` D1; grain of notice per record | a new adapter; the ontology and the other parts unchanged (F-B3, LR-1) |
| Process ontology | nothing outside; it runs in the base | none (LB4 to LB8 in the core); the surface reaches the instance over LB13, not the part | `logical.md` section 1.3, tested at CA-19; `mcp-image` (the core needs no MCP SDK) | not applicable |
| Metric vector | oracles, written by the class's author or an outside pipeline | the oracle interface: a batch of states in, an `(n_states, k)` array of non-negative losses out, with a typed "cannot be determined" (LB9, OB2) | `oracles` O1; the vector is a versioned data declaration, `blocks-and-metrics` B1 | a new oracle meeting the interface; the declaration revised only if names or version change |
| Logging policy | log stores: the default local store and any other or remote one | the log store interface, with the event envelope and its schema version as its other face (LB10, OB3) | `logging-form` D (the recommended envelope, a content hash per event, a hash link kept by the store) | a new store; the policy unchanged |
| Role policy | the identity and role authority | the authority interface: credential in; verified identity with claims or groups, or "not verified" or "cannot be determined", out (LB11, OB4) | `role-policy-authority` A | a new authority; only the claims-to-roles mapping is revised if the claim names differ |

The surface (OB5) is not a part's binding. It is an adapter over the operations interface (LB13) that operators and other systems use, with one image per class and one process per instance (`mcp-image` P1). Coupling policies bind nothing outside (CA-23).

## 4. The order of checks at action time

Mission R-4 and R-16 fix the independence; this section fixes the order, which `logical.md` LB8 leaves open. Intake of the action as plain values (LB8) comes first and touches nothing outside.

**The order.**

1. **Identify.** The authority interface turns the credential into a verified identity and its roles. A credential not verified, or an authority unreachable, refuses the action here with its own type (F-B20) and ends it: no check runs, no system is read, and the refusal is logged (step 6). An action with no verified actor is no one's action. Skipping the state check here is deliberate: identification is neither of the two checks, so mission R-4 and R-16 hold, and a read of outside systems for an unidentified caller buys nothing the refusal could use. "Report every check that failed" (F-B12) then means every check that ran: the refusal names the checks as not evaluated, with this reason, and never as permitted.
2. **The two checks, independent, in any order or in parallel.**
   - **2a. Role check.** Reads only the verified identity's roles and the action's name, against the role–process coupling. A verified identity that maps to no role is "not permitted to the role" (`role-policy-authority`, problem-level item).
   - **2b. State check, first stage.** Reads the case's stage, step and AICC status, the action's affordance, the observed state through the named conditions of the process–domain coupling, and the action's declared write scope. It applies the guards by strength: MUST and MUST NOT refuse; SHOULD and SHOULD NOT raise warnings that never block; MAY and MAY NOT are guidance (F-B15, F-B16, F-B17).
3. **Estimate, the state check's second stage.** Where the process–metric coupling requires an estimate and 2b permits, the base computes the change in the metric vector for the one proposed action (domain–metric feeds the oracles) and applies the declared rule (F-B18). It does not wait for 2a and reads nothing 2a read.
4. **Decide.** The action may land only if 2a permits and the state check permits at every stage that ran (F-B12). Otherwise it is refused, and the refusal reports every check that failed, in the fixed order identify, role check, state check, each with its typed kind and the declared names involved (LR-6). A stage that did not run is named as not evaluated, with the reason, and never reported as permitted.
5. **Land** through the domain adapter on the stale test: the write lands only if the state the check read still holds, and otherwise is refused as stale; the declared refused-confirm outcome (deferred, staged or compensated) applies (F-B19, F-B25).
6. **Log.** Every event that fires a trigger in the policy is logged, including the checks' results and refusals where the policy names them. This is the last step on every path, landed or refused.

**The independence of the two checks (mission R-4, R-16).**

| Check | Reads | Never reads | Types it can refuse with (F-B20) |
|---|---|---|---|
| Role check (2a) | verified roles; the action's name; the role–process grants | stage, step, status, observed state, affordance, the estimate, the action's parameters, the case's history | not permitted to the role |
| State check, first stage (2b) | stage, step, status; affordance; observed state through named conditions; the action's declared write scope and its parameters | the actor, the roles, the credential | not permitted (a MUST or MUST NOT broken, including a write beyond scope); not afforded; cannot be determined (an unreachable system) |
| State check, estimate (3) | the proposed action; the domain state the domain–metric coupling feeds the oracles; the metric vector; the rule from process–metric | the actor, the roles, the credential | improvement rule broken; malformed oracle output; cannot be determined; code failure |

**How the state check's inputs fall under F-B13.** F-B13's list is closed: stage, step, observed state, affordance and, where required, the estimated change in V. The action's declared write scope is its affordance as the process declares it (F-B17, F-C8): what the stage and step allow the action to write. The action's parameters are the proposed action itself, which the guards test as part of the affordance and the estimate needs as its subject (F-B18). Neither is a further input. If WP14 reads F-B13 more narrowly, naming the proposed action's parameters in it is the one clause to add.

**Do they commute?** Yes. Each check is a read-only function of inputs the other does not read, and neither writes anything, raises an event the other reads or changes the case before step 6; so either order, or both together, gives the same pair of results. The decision is their conjunction, and the report lists them in one fixed order, so the same inputs give the same refusal byte for byte. The one place an order matters is the stale window, which runs from the observation 2b reads to the landing; 2a does not enter it.

**The test this gives mission R-16.** Run the role check with the state check stubbed to permit, then to refuse, and the role result is unchanged; run the state check with the role check stubbed likewise; an action allowed by state and refused by role, and the reverse, are refused with exactly the failed check's type; with both failing the refusal reports both.

**What a refusal reports.** F-B12 asks that a refusal SHOULD report every check that failed, which is an inference from independent evaluation and not a mission statement. This order makes it free for 2a and 2b, which are cheap and read-only. The estimate is the one cost: it may call a slow or remote oracle. This analysis lets it run for an action that the role check refuses, because gating it on the role result would make the state check's report depend on the role check, and the benefit is only the saved call. The flip point: if oracle cost proves to matter, gating the estimate on 2a changes the report (the estimate is then "not evaluated" on a role refusal) and nothing else; that is a phase-3 choice, and WP14 may keep F-B12 a SHOULD.

**Also reading the admissible set (F-B21).** The operator's listing shows only the actions their roles hold (F-B21; `mcp-image` M6; section 6, question 1). It runs 2a first for every action in every running case, then 2b, and 3 where the action needs it, only for the actions 2a leaves; it neither lands nor logs the action. The cost of the estimate across a listing is the operations interface's to bound (WP14).

## 5. Lesson L1: where each gate kind goes

Cited to `notes/mission-2/research/catalogue/summary.md`, "Lessons for WP13", L1.

| Gate kind | Example in the catalogue | Place | Joined by |
|---|---|---|---|
| On process state (a stage, a step, a status of an AICC step) | most outlines | a guard over the process's own state; no coupling | none |
| On observed state: zero, full coverage, closure | `ai-evaluation` (every criterion tested and a passed verdict), `document-assurance`, `civic-claims`, `contracts-and-operations` (recast as readings) | a MUST guard on a named condition, which the process names and does not define | process–domain: it declares which facts the condition observes (F-B16, F-C8) |
| On the estimated change in V (no loss rises; a weighted sum does not rise) | none requires one in the outlines (most set inform, *(inferred)*); the setting is the mission's own (G4) | an improvement setting, elementwise or directional (inform only does not gate) | process–metric (F-B18, F-C10) |
| On an estimated loss within its tolerance | `policy-and-eligibility` (release needs the changed-results estimate within tolerance, *(inferred)*); `contracts-and-operations` (kept as a misfit, then recast as readings) | **left as the process–metric misfit, for WP14's fit check; this analysis does not decide it** | none yet |

**Why the tolerance gate is left and not made an improvement setting.**

1. Mission G4 and R-7 name three settings: elementwise, directional, inform only. A fourth, a level within tolerance, is not an improvement of the change in V; adding it changes what the mission says its rules are, which goes to the ACE as a problem-level item and not through an architecture reading.
2. The evidence is thin. One outline needs it as a requirement, and that outline marks its own setting as inferred; the other recast its gate as readings with an empty vector, which the L1 correction already allows.
3. Leaving it closes nothing. The data a later setting needs already exist (the estimate gives a level, F-B18; each loss has a tolerance, F-B30), so a fourth rule would be one more rule in LB9 and one more name the process–metric coupling may cite: no new coupling and no change to the matrix.
4. The interim route inside the architecture is the observed-state gate: where the quantity is a reading held in a system (a replay or a score that a domain system reports), a MUST guard on a named condition, joined by process–domain, gates it.

WP14's fit check chooses between the fourth setting (which the chief engineer's review of G4 would first have to admit) and the recast.

## 6. The hypothesis's four open questions

| Question | Answer | Basis |
|---|---|---|
| 1. Does the role policy also limit what a role may read? | **No, not as a separate mechanism.** The role policy limits actions (F-B14, mission R-16). A class that wants a read limited declares the read as an action of its process ontology and grants it in role–process; nothing else is added. The list an operator sees is already filtered by their roles' grants (F-B21; `mcp-image` M6). What a system holds is that system's own access control, which byoo administers none of (F-I3). Whether the operations interface must route every read of a case or of the instance's state through an action (F-B26) is a contract question for WP14 | `role-policy-authority` (granularity: role to action); the primer says only that "what it may read stays open for D-2"; mission G9 (a finer grain is future scope) |
| 2. May improvement rules name single metrics? | **Adopt, within one limit.** A rule may name losses, as a weighting in the metric vector's declaration (a directional rule with weight on one loss is the single-metric case; elementwise names none). The process ontology and the couplings name a rule, never a loss, so no part refers to another. Assembly refuses a rule that names an absent loss (F-B6), which closes F-B6's open parenthetical. No fourth rule form is added: six of the ten outlines that hold a vector have one loss, where elementwise and directional coincide | `blocks-and-metrics` (open point and B1); F-B6; the primer (a declared w) |
| 3. How are event kinds declared in the ontologies, and how do they version with the envelope? | **Each ontology declares its own event kinds**: a name unique in that ontology, with the payload shape in its own terms. A kind is named in a coupling by its declaring part and name (process–logging or domain–logging); the logging policy never lists a process or domain kind itself (F-B7). The envelope carries the base's schema version, which changes only when the envelope does and is readable without the instance running (F-I8); a kind's version is its declaring ontology's version, which the record states with what ran under it (F-B35). The two versions are independent. How the ontology version reaches the record (on each event, or by a versions-in-force event) is WP14's | F-C1, F-C2, F-B32, F-B35, F-I8; `logging-form` (envelope; schema version independent of the store); RS6 finding 10 |
| 4. Does a coupling policy belong to the class, or can classes share one? | **It belongs to the class.** A coupling is a declaration of that class's parts; assembly checks it against them (LB2). Two classes that share both parts a coupling joins may reuse the same declaration, as authors reuse any data file, but the base adds no concept of sharing: two instances of one class already share everything (mission R-14), and no requirement asks for more (direction 57). Whether a coupling's label records the versions of the parts it was written against is WP14's | F-B2, F-B3, LB2; mission R-14; direction 57 |

## 7. Findings for the PM, and gaps

**Findings against other records (none edited here).**

1. `functional.md` F-B6 (second sentence of its text) says the refusal of an improvement rule that names an absent loss "stays open for U3 and U5". CA-17 and 6.2 hold it: the refusal stands, and the open point closes.
2. `logical.md` LB6 says a deviation is allowed "to the named role". That is consistent with the matrix only if the role is granted in role–process (CA-3). The text could be read as the process ontology naming a role, which F-B2 forbids; a one-clause clarification would settle it.
3. `blocks-and-metrics` leaves the conditioning map's place to U5. CA-9 places it in the vector's declaration (RS3 finding 9). Its B1 recommendation is unchanged.
4. `logical.md` LB8 lists the pipeline "process check and the role check, run separately; the estimate where required". Read with section 4, the estimate belongs to the process check, as its second stage.

**Gaps, named and not filled.** Only two outlines raise the tolerance gate, and the catalogue marks one of them inferred; no further evidence was sought (new research is a non-goal). The cost of the estimate across an operator's listing is unmeasured (F-B21 against the oracle interface). The precedent's evaluator was read as its declarations and its build map, not run.
