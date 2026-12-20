# Architecture note, logical part (WP3 D-6, the logical sections of mission D-7)

The base, the two contracts, assembly, the coupling constraints and the interfaces between them, described at the level of logic. WP7 completes mission D-7 from this document (the pairings, the trace to code and to instance data, the cold-read test). This document names no physical choice: no language, dependency, storage, serialization or conformance engine. Where the logical level needs a property of the physical level, it says so as a criterion a study can score, in the last required section, and decides nothing.

| | |
|---|---|
| **Package** | WP3 (`work-packages/WP3-scope-of-work.md`), deliverable D-6; requirements R-12, R-14; goal G6 |
| **Level** | Logical, in service of the functional level (`notes/architecture-practice.md`). The contracts' statements are firm only where the functional level needs them; a change is a recorded call |
| **Builds on** | `docs/contracts/process-contract.md` (`PC-n`), `domain-contract.md` (`DC-n`), `coupling-constraints.md` (`CC-n`), `assembly-checks.md` (`AX-n`, `RR-n`, `BI-n`), `g7-spike.md`; `docs/d1-commonality-variability.md` (D-1: `G-n`, `AC-n`, `TS-n`, inputs, row ids); `MISSION.md`; the repository glossary |
| **Terms** | As in the repository glossary. "Hard" and "soft" follow its state-space entry: hard constraints bound X, soft constraints flag states inside it. "Finding", "refusal", "trial copy", "front-end", "scope", "waiver" and "review artefact" are used in the senses the contracts give them; they are listed as proposed glossary additions in `docs/contracts/traceability.md` |
| **Element ids** | Logical elements carry ids local to this document: `SP-n` (state space), `MX-n` (mechanism), `CTR-n` (contracts), `ASM-n` (assembly), `CPL-n` (coupling), `IF-n` (interfaces), `PH-n` (criteria for the physical level). Each is traced to a mission goal or requirement in "Trace of the logical elements to the mission" |
| **Seam ties** | Each element's ties to the D-1 code seams are those of the contract elements it cites, listed in table B of `docs/contracts/traceability.md`; see "Seam ties" below |

**What is not here.** No pairing is described in full (WP7). No stage, status, role or type of either pairing is named; examples use neutral names (stages A, B; statuses s0 < s1 < s2; roles R1, M1). The two worked examples are in `coupling-constraints.md` and `assembly-checks.md`.

## The state space and its two factors

The state space is X = X_D x X_P (mission Purpose; glossary "state space"). The two factors are distinct dimensions, not two views of one thing.

| ID | Element | Cites |
|---|---|---|
| SP-1 | **X is a product of two factors.** A state is a pair: a model in X_D and a process state in X_P. The base reasons about each factor on its own and about the pair only where a coupling constraint binds them (CPL-1). | PC-1, DC-13, CC-1 |
| SP-2 | **X_D is the set of models that conform to the domain ontology.** A model is records of declared types, with fields, typed references (a record may carry several), edges of declared edge types with no built-in chain of layers, and, where the pairing declares scope dimensions, a scope value per record. Cross-scope identity is a check of its own. With no scope declared there is one implicit scope and the base behaves as if scoping did not exist. | DC-1 to DC-8 |
| SP-3 | **X_P is the process state.** Its parts are the stage (or the unrecorded stage), the status of each status-bearing record, the signatures, the waivers, and any process record another declaration introduces. A pairing with no lifecycle declares one stage or none; a pairing with no record statuses declares an empty set of status-bearing types. | PC-1, PC-3 to PC-5, PC-7, PC-26, PC-29 |
| SP-4 | **Which fields belong to X_P is declared, never inferred.** The process ontology lists the fields of a record that are process state; a field called "status" in a domain type that is not listed is domain content and gates nothing. The domain ontology declares no process state and no policy. | PC-2, DC-3, DC-13; D-1 G-9, AC-9 |
| SP-5 | **The factors are independent unless a coupling constraint says otherwise.** A change to X_P rewrites no record of X_D, and a change to X_D alters no part of X_P, except through a declared law (CPL-1) or a declared guard (MX-3). Process records that name domain records (a waiver, a signature) do so by name only and bind neither factor by any law. | PC-1, PC-29, CC-1, CC-10 |
| SP-6 | **X is bounded by hard constraints and flagged by soft ones.** A state that violates a hard constraint is not in X and is never entered. A state inside X that violates a soft constraint is flagged with the constraint's tier. Each constraint declares its sense (hard or soft) and its tier; which tiers block, which can be waived and which are advisory is the process ontology's declaration. | DC-9, DC-10, DC-11, PC-28, AX-18 |

```
                 X  =  X_D                        x            X_P
        +------------------------------+      +--------------------------------+
        | records, fields, references, |      | stage | statuses | signatures  |
        | edges, scopes                |      | waivers | other process records|
        +--------------+---------------+      +----------------+---------------+
                       |      hard / soft constraints (DC-9)    |
                       +---- coupling constraints, X_P -> X_D --+   (absent by default)
                       +---- guards, X_D -> X_P  (process contract; refuse a move)
```

## The base's mechanism

The base holds the mechanism and no policy (glossary "base", "mechanism", "policy"). Given a state and a proposed action by an acting identity, it checks that the action is admissible, applies it to a trial copy, checks that the result is in X, and only then makes it the new state and records it (mission Purpose). This section states that step at the level of logic; the order inside the first stage is not fixed (MX-3).

```
  action a, identity i, mode (plan | apply)           state x = (d, p) in X
        |
        v
  [1 resolve]  a declared?  i bound to a role?                    refuse: undeclared
  [2 admit  ]  admissible at stage and statuses touched; permitted for the role;
               decider allowed; actor present if required; guard holds   refuse: typed (PC-25)
        |
        v
  [3 trial  ]  apply a to a trial copy x' = (d', p')   (domain operation + process change)
  [4 member ]  x' in X ?  hard constraints, completeness, couplings in force
        |            \__ no: refuse, report the findings that put x' outside X
        v
  [5 plan?  ]  plan mode: stop; return the review artefact (what would change, what findings)
  [6 land   ]  apply mode: x' becomes the state, whole; the trajectory records (x, a, i, x')
  [7 report ]  soft findings by tier, waived ones marked waived
```

| ID | Element | Cites |
|---|---|---|
| MX-1 | **The step.** resolve, admit, trial, membership, then plan-or-land, then report, as in the figure. Every action of every pairing goes through it, including the actions that change X_P (a stage move, a status change, a waiver, a signature). No action is exempt except by a declared exemption in the admissibility table, which still goes through steps 3 and 4. | PC-6, PC-8, PC-13 to PC-16, PC-31 |
| MX-2 | **Resolve.** The action must be one the process ontology declares; the base maps it to the operation the domain side provides, and reads the acting identity's role from a binding supplied from outside the base. The binding itself (how an identity is recognised) is not the base's. | PC-13, PC-20, AX-16; criterion PH-13 |
| MX-3 | **Admit.** The base looks up the admissibility entry for the action at the current stage and the status of each record the action touches (the always-admissible set is read without the table); applies the permission rules it is declared to enforce and none it is declared not to enforce; checks that the decider of a move is an allowed role and that a machine role never decides a person predicate or an attestation; requires an actor where the pairing says so; evaluates the guard of a move, if any, which may only read the domain side, possibly under a substituted status. Each refusal is one of the closed kinds of `PC-25`. The order among these checks changes which reason is reported and never which actions are admitted, so tests must not depend on it unless a recorded call fixes it. | PC-12, PC-14 to PC-19, PC-21 to PC-23, PC-25 |
| MX-4 | **Trial and membership (the second check).** The action is applied to a trial copy, never to the state. The base then judges the trial copy: every hard constraint holds, every coupling in force is judged, every derived value is read and none is written, status values are members of their sets. A trial copy outside X is refused whole, and the refusal reports the findings that put it there. This is the per-action half of closure (ASM-4). | PC-31, DC-9 to DC-11, CC-7, AX-12, AX-19 |
| MX-5 | **Plan mode and atomic apply.** An action declared to support plan mode may be run without applying: the base computes the trial copy, judges it, applies nothing and returns a review artefact of what would change and which findings would result. A pairing may mark an action plan-mode-by-default, so that applying needs a second act by a person. In apply mode the action lands whole or is refused: there is no partial state. | PC-30, PC-31, CC-7(c) |
| MX-6 | **Findings, tiers and waivers.** Findings carry the constraint, the record or scope, the tier and the reason. A hard finding refuses (MX-4); a soft finding is reported. A waiver is an appended process record against a waivable tier, with a justification and an optional expiry; a waived finding is still reported, marked waived, and an expired waiver counts as none. A waiver filters the report of soft findings and never moves a state across the hard bound. | DC-9, PC-28, PC-29, CC-10 |
| MX-7 | **Refusals and rejections share one form.** What was found, where, what is required, with a stable code. The nine refusal kinds of `PC-25` are the refusals on behalf of the process ontology; the refusal of a trial copy outside X is on behalf of the domain ontology and is reported as its findings (flagged below). | PC-25; `assembly-checks.md` "The message form" |
| MX-8 | **A starting model is judged by the same membership check.** A model entering the base (a first load, or one edited outside it) is accepted into the trajectory only if it is in X; the assembly checks do not decide this. | AX-12, AX-19; `assembly-checks.md` "What assembly does not promise" |
| MX-9 | **The trajectory** is the sequence of states and the actions, with their actors, that produced them (glossary). Per landed action it records the action, the acting identity and role, whether the decider was enforced or only claimed (`PC-12`), the time, and the findings reported. Signatures and waivers are part of X_P and are never edited or removed once appended. A plan-mode run changes no state and is not a step of the trajectory; whether its review artefact is kept is the pairing's declaration (flagged below). | PC-12, PC-23, PC-26, PC-29, PC-30; glossary "trajectory" |
| MX-10 | **What the base holds, and what it never holds.** The base holds the step, the generic stage mechanism (reading and moving the stage by listed transitions only), the registry of reader functions and named domain checks by name, the closed set of constraint kinds, the closed set of coupling kinds, the identity-and-permission construct (roles with a kind, rules, enforcement mode, attribution) and the trajectory. It holds no stage, status, role, action or type named by a pairing, no rule of who may do what, and no default that decides policy (for example, no default threshold for a requirement). Adding a constraint kind or a coupling kind is a recorded call, not a pairing's act. | PC-7, PC-11, PC-20 to PC-23, DC-10, CC-11; mission R-1, R-2 |

**What a pairing declares and the base does with it.**

| A pairing declares (data, no code, except named reader functions and named domain checks) | The base, generically |
|---|---|
| stages, transitions, deciders, predicates; statuses, their order, the initial status | moves the stage and status by listed moves only; reads the order for constraints and guards |
| the admissibility table, exemptions, the always-admissible set | looks up and refuses; admits an exemption and reports the status was kept |
| roles, permission rules, enforcement mode, attribution | applies the rules it is declared to enforce; records the claimed actor otherwise |
| tiers, waivability, the waiver rule | refuses a waiver against a non-waivable tier; filters the report |
| types, fields, references, edge types, scopes, constraints, completeness rules | resolves references, checks constraints of the closed kinds, reports by tier |
| coupling constraints (none by default) | judges them on each check, on the trial copy and under a substituted status |

## The two contracts in summary

A contract states what an ontology must supply to equip the base. There is one for each side (glossary "contract"). Each element is stated in its own document with what it supplies, why, which pairing needs it and its D-1 seams; this section only maps them.

| ID | Element | Cites |
|---|---|---|
| CTR-1 | **The process contract** (`docs/contracts/process-contract.md`, `PC-1` to `PC-31`). Five groups: the process-state factor (PC-1 to PC-6: X_P, declared X_P fields, status-bearing types, the ordered status set, the initial status, status changes as actions); stages and transitions (PC-7 to PC-12: the stage set, tuples with detect or person predicates and deciders, readers); admissibility, exemptions and guards (PC-13 to PC-19: declared actions, the table, the always-admissible set, the guard hook, what a guard may ask, evaluation under a hypothetical status); roles, permissions and signatures (PC-20 to PC-27: roles with a kind, machines propose and never decide, permissions as data with an enforcement mode, attribution, role voice, closed refusal kinds, the optional signature and its optional guidance-version reference); tiers, waivers, plan mode and apply (PC-28 to PC-31). | PC-1 to PC-31 |
| CTR-2 | **The domain contract** (`docs/contracts/domain-contract.md`, `DC-1` to `DC-14`). Types, fields and value sets (DC-1 to DC-3); references and records with several of them (DC-4, DC-5); edge types with no built-in layers (DC-6); scopes and identity across them (DC-7, DC-8); constraints with sense and tier, the closed set of kinds, and completeness rules as data (DC-9 to DC-11); templates and guidance as opaque content (DC-12); no process state and no policy (DC-13); an optional name and version of the ontology itself (DC-14). | DC-1 to DC-14 |
| CTR-3 | **The contracts are shaped by both pairings at once.** SCAT is the degenerate case of what ANT needs (two references, one scope, no waiver); ANT's generality (records of several references, non-layered edges, scopes, tiers, waivers, completeness as data) is in the contracts so the base never has to be changed to admit it (mission R-5). Nothing is in them that neither pairing needs (mission non-goal). | D-1 G-1 to G-5, G-8, G-10; AC-1 to AC-3, AC-6 |
| CTR-4 | **The line between the two sides.** The domain names a tier; the process ontology says what a tier means (blocks, can be waived, advisory). The domain supplies templates and guidance; the process ontology supplies role voice. The domain declares an ordinary value set; the process ontology declares an ordered status set. A guard is the process side reading the domain's checks; a coupling constraint is a law over the domain's constraints keyed by process status. | DC-9, DC-12, DC-13, PC-17, PC-24, PC-28 |
| CTR-5 | **Declared and deferred.** Nested process machines (G-6) are not needed by either pairing; an item asserted by records with its provenance (AC-5) is tested against both pairings first and enters only through the coupling form (CC-6); a governed change to the domain ontology (AC-10) is a direction; external material with provenance (G-14) is domain content. The optional signature and its optional version reference are allowed and not required (the G-7 spike found that the ANT source practice records no confirmation). | D-1 G-6, AC-5, AC-10, G-14, G-7; PC-26, PC-27, CC-6 |

## Assembly and closure

Assembly is equipping the base with a pairing (glossary "assembly"). Each instance is checked against its contract and the pair is checked for compatibility; success yields the concrete tool Base[process, domain] (glossary "concrete tool"). The checks and their rejection reasons are in `docs/contracts/assembly-checks.md`.

| ID | Element | Cites |
|---|---|---|
| ASM-1 | **Three checks.** Check 1, a well-formed process ontology (`AX-1` to `AX-7`: stages and transitions, roles and deciders, predicates, status sets, actions and admissibility, permissions and attribution, tiers and waivers). Check 2, a well-formed domain ontology (`AX-8` to `AX-14`: types, references, edge types, scopes, constraints, completeness rules, and that the domain holds no process). Check 3, a compatible pair (`AX-15` to `AX-20`: process names exist in the domain, actions have operations, guards and readers ask what the domain offers, tiers agree across the sides, couplings resolve on both sides, and the part of closure decidable from the declarations). | AX-1 to AX-20 |
| ASM-2 | **Every rejection has a stated reason, and every reason a broken instance.** A rejection carries a stable code `RR-n`, in the message form of MX-7. Each `RR-n` is triggered by at least one named broken instance `BI-n`, described in words; WP5 writes them as tests (mission R-3). | RR-1 to RR-70, BI-1 to BI-72 |
| ASM-3 | **How a run behaves.** Checks 1 and 2 are independent and each reports every reason it finds. Check 3 judges the pair only when both accepted their instance; when it does not run, the report says so. Assembly accepts the pairing or rejects it with the full list; it never accepts with a repair. Advisory observations may be added to an accepted pairing and never reject it. | `assembly-checks.md` "How to read this document", AN-1 to AN-5 |
| ASM-4 | **Closure is shown in two halves.** Closure: every admissible action maps a state in X to a state in X, or is refused (glossary). A condition is decidable at assembly when it quantifies over declarations only: names, tables, orders, tiers, laws. It is the base's check on each action when it depends on the content of the model, the current process state or the acting identity. The assembly half establishes that every state-moving declaration lands in a declared stage or status, every name in a table or rule is declared, every constraint is of a kind the base can check with a tier it understands, every coupling resolves and does not contradict itself, a person predicate can be satisfied by a person, and the domain holds no process. The per-action half is MX-3 and MX-4. | AX-1 to AX-20, PC-25, MX-3, MX-4 |
| ASM-5 | **What assembly promises and what it does not.** An accepted pairing is not shown to keep every trajectory in X. It is shown that the declarations the base judges by are well formed, and that no action can leave X because the base refuses any action whose trial copy is outside it. Whether a given starting model is in X is MX-8. | `assembly-checks.md` "What is decidable at assembly" |
| ASM-6 | **Assembly judges form and never policy.** A pairing with a different permission rule, stage set or tier set is accepted equally if it is well formed and compatible; a pairing with no coupling is accepted and then checked as two independent factors. This is what lets a test pairing differ from the two real ones in one permission rule and behave accordingly (mission R-2, R-11). | `assembly-checks.md`; CC-1, PC-22 |

## The coupling constraints

A coupling constraint is a law a pairing declares that binds X_D to X_P (glossary "coupling constraint"). None is assumed; they are absent by default. The form is in `docs/contracts/coupling-constraints.md`.

| ID | Element | Cites |
|---|---|---|
| CPL-1 | **The default is no coupling.** With none declared, the base checks the domain description against X_D and the process state against X_P, and neither check reads the other's state. Declaring a coupling is the only way a status can change what is valid in a domain record. | CC-1; mission R-11 |
| CPL-2 | **The form is small and closed, sized to what SCAT needs.** A declaration has an id, the part in X_D it acts on, the part in X_P it reads (a status-bearing type and its status set), a law of one of three kinds, and a stated reason; the direction is always from X_P to X_D. The kinds: takes effect from a status (a threshold in the order of the status set); tier follows status (a ladder of rungs, each a status and a tier or silence); a derived aggregate over asserting records (the least advanced status of the records that assert an item, read-only). Laws are written through the order, never by comparing a status to a name the base knows. | CC-2 to CC-6, CC-11, PC-4 |
| CPL-3 | **What the base does with a declaration.** It judges the coupling on each check of a record, under a substituted status when a guard asks, on the trial copy of an action (so plan mode and atomic apply see the same laws as the check), and in the report of a finding (naming the coupling, the status read, the tier and the reason). It never changes a status, a stage or a domain record because of a coupling. With none declared it does none of this. | CC-5, CC-7, PC-19 |
| CPL-4 | **One tier per status.** When a threshold and a ladder both act on one constraint, one fixed rule composes them, so the result is one tier per status; a contradiction is rejected at assembly, not resolved silently. | CC-8, CC-9, AX-19 |
| CPL-5 | **The opposite direction is not a coupling.** A domain result gating a process move is a guard (PC-17, PC-18, PC-19), process content, so that the domain's gating of the process stays visible as a transition's guard. Locks (admissibility by status) and stage gating are process data with no domain term. Every cross term D-1 found has one stated home: a coupling constraint, a process-contract element, process-internal, or a report. | CC-2, `coupling-constraints.md` "The cross terms of D-1 section 4.2 and their homes" |
| CPL-6 | **A waiver is not a coupling.** A waiver filters which soft findings are reported; it cannot move a state across the hard bound, and a finding at the top tier cannot be waived. So the mission's statement of coupling needs no amendment for ANT. If that reading cannot be held, the need is an amendment candidate under mission R-10 and nothing is built on it. | CC-10, PC-28, PC-29; D-1 AC-4 |
| CPL-7 | **The mission delivers the coupling SCAT needs and no more.** A fourth kind, a law from X_D to X_P other than a guard, a law that writes a state, or a law needed only by ANT is not in the form. | CC-11; mission R-11 |

## The interfaces

The interfaces are the places where the base meets what is outside it. Each is stated as what crosses it, never how. Five are logical; the fifth, with the physical level, is the one the criteria of the last section are about.

| ID | Interface | Crosses it | Cites |
|---|---|---|---|
| IF-1 | **Base and process ontology.** The process ontology gives the base declarations (stages, transitions, statuses, the table, roles, rules, tiers, plan-mode marks) and named reader functions. The base gives back typed refusals (the nine kinds of `PC-25`), the stage and status it holds, and the questions a guard or reader may ask of the domain side. Assembly accepts the process ontology only if it meets check 1 and the pair check. | PC-1 to PC-31, AX-1 to AX-7, AX-15 to AX-17 |
| IF-2 | **Base and domain ontology.** The domain ontology gives declarations (types, fields, references, edge types, scopes, constraints, completeness rules, templates and guidance), an operation for each action that changes a record, and the named domain checks. The base gives back findings by tier and resolves every reference. The domain gives the base nothing of the process side. | DC-1 to DC-14, AX-8 to AX-14, AX-16 |
| IF-3 | **Base and the pairing as a pair.** Coupling constraints (none by default) reach across both sides by name; guards ask the domain's checks by name; reader functions read X_P and may ask the checks. Every name must resolve on both sides, or assembly rejects the pair. | CC-2, CC-9, PC-11, PC-17, PC-18, AX-17, AX-19 |
| IF-4 | **Base and its front-ends.** A front-end (a command surface for people, a tool surface for an assistant, a batch driver) sends an action request with an acting identity and a mode, and receives one of: the landed result and its findings, the review artefact of a plan, or a typed refusal. **A front-end gates nothing.** Which actions are admissible, in which stage and for which role, is decided in the base from the process ontology and in no front-end; a front-end that offers a subset of actions does so for convenience and is never the only place a rule is held. A second front-end then needs no copy of the rules. | PC-13, PC-14, PC-16, PC-22, PC-25, MX-1, MX-3; D-1 input 16 |
| IF-5 | **Base and the physical level.** The base needs, from whatever holds state, only the following operations, each stated by what it must achieve: read the current state (X_D and X_P, separately or together); read it with a named status substituted for one record, for one call, with nothing stored; hold a trial copy and judge it without touching the stored state; replace the state with the trial copy whole or not at all; append to the trajectory an action with its actor and role and the time; read the trajectory back; append a waiver or signature and never alter it; evaluate a named check on a record, a scope or the whole, returning findings with their tier; and resolve a name (stage, status, role, action, type, field, edge type, tier, scope, check, reader) against the declarations. Who holds state, how it is written and how a check is evaluated are the physical level's. | PH-1 to PH-14, MX-2 to MX-9 |

Two properties of the interfaces are worth stating once. First, the base never learns the pairing's names: IF-1 to IF-3 carry declarations as data and resolve names by lookup, which is how mission R-1 is held by construction. Second, IF-4 and IF-5 are the two places where an implementation could quietly put policy back (a front-end that hides an action, a store that refuses a write for a reason the process ontology does not state); the tests of mission R-2 are written against them.

## What the logical level asks of the physical level

Everything the logical level leans on from the physical level is a criterion in this section, stated so that a trade study can score it (mission R-12; `notes/architecture-practice.md`). A criterion is a requirement and not a choice: it names no engine, store or serialization, and holds under every alternative of TS-1 to TS-4 of D-1 section 9.2, which stay open. The studies of WP2 may take these as input and are not obliged to adopt them. If a study finds a criterion unmeetable, the criterion is revisited by a recorded call and the logical sentence changes, never the study's.

Columns. **Criterion**: what a candidate must be able to do. **Because**: the logical elements that lean on it. **Scored by**: an observation or test that decides, per candidate, whether it is met (yes, no, or at what cost). **Bears on**: the studies it informs (TS-1 conformance engine, TS-2 canonical store, TS-3 serialization, TS-4 where process state lives).

| ID | Criterion | Because | Scored by | Bears on |
|---|---|---|---|---|
| PH-1 | **X_P is independent of X_D.** A process-state change can be made, and checked, without rewriting or re-reading any record of X_D, and X_D can be held and checked without X_P, unless a coupling constraint binds them. | SP-1, SP-5, CPL-1; PC-1, CC-1 | Change a status and a stage on a model of N records; count the domain records written. A candidate that rewrites domain records for a process change fails. Check a pairing with no coupling holding only X_D | TS-2, TS-4 |
| PH-2 | **Constraints of each kind are expressible, with sense and tier, and findings are reportable by tier.** Field presence; value in a value set; reference cardinality; reference resolves; edge ends match a declared pair; identity unique within a scope; identity equal across scopes. | SP-6, MX-6; DC-9, DC-10 | Express each kind with a hard and a soft sense and three tiers; report findings grouped by tier. Score expressibility (direct, with custom code beside, not at all) | TS-1 |
| PH-3 | **Completeness rules are data.** Reference resolution, connectivity and coverage over declared types are expressed as declarations a second pairing can state, with no per-pairing code. | CTR-2; DC-11 | Express the three families for two unrelated type sets without code changes in the base | TS-1 |
| PH-4 | **Records with several typed references and scopes.** A record carries up to four typed references with a cardinality each; records are partitioned by declared scope dimensions; a check runs per scope and one runs across scopes. | SP-2; DC-5, DC-7, DC-8 | Model a record of four references; run a per-scope and a cross-scope identity check on two scopes. Score per case | TS-1, TS-2 |
| PH-5 | **The coupling form is expressible and checkable.** A threshold, a ladder, and a derived aggregate over asserting records, composed by the rule of CC-8 to one tier per status, over the ordered status set. | CPL-2, CPL-4; CC-2 to CC-6, CC-8 | Express the required-from-a-status case at a middle threshold of a three-element set with no new base code; express a ladder with a silent rung; evaluate to one tier per status | TS-1 |
| PH-6 | **Status substitution for one call.** A check can be evaluated on a record as if it had a named status, with nothing written and no effect on any other call. | MX-3, CPL-3; PC-19, CC-5 | Evaluate under a substituted status; read the stored state before and after; compare. Count the cost of the call against an ordinary check | TS-1, TS-2 |
| PH-7 | **A trial copy is judged without touching the stored state, and a state is replaced whole or not at all.** A failure part way leaves the stored state as it was. | MX-4, MX-5; PC-30, PC-31, CC-7 | Apply an action touching many records, fail it on the last; confirm no record changed. Compute a plan and confirm nothing was applied | TS-2, TS-4 |
| PH-8 | **A write is attributable.** For the actions a pairing declares as requiring it, the actor, the role and the time of a change are held with it and can be read back. | MX-9; PC-23, PC-26 | Make a change by identity i; read back who and when from the store alone. Two writers: confirm each change is attributable | TS-2, TS-3 |
| PH-9 | **Waivers and signatures are append-only.** They are held without edit in place, and a replacement or removal is detectable. | MX-6, MX-9; PC-26, PC-29 | Attempt an in-place edit of a waiver; confirm it is refused or detectable. Read back every waiver ever appended | TS-2 |
| PH-10 | **The trajectory is kept and readable.** The sequence of states and actions with their actors can be read back, in order, and a past state can be reconstructed or read. | MX-9; glossary "trajectory" | After K actions, read back the K steps in order; reconstruct the state after step j | TS-2 |
| PH-11 | **A state round-trips.** A state written and read back is the same state, so the membership check judges what was stored and not a reading of it. | MX-4, MX-8 | Write a model and a process state, read back, compare for equality; repeat after a no-op write and compare for no spurious change | TS-3 |
| PH-12 | **Declarations can be examined by name, and told apart.** For stages, statuses, roles, actions, types, fields, edge types, tiers, scopes, checks and readers, "declared" and "not declared" is decidable, and a process declaration found in a domain ontology is recognisable as such. | ASM-1, ASM-2; AX-14, AX-15 to AX-17, DC-13 | Load BI-1 (undeclared stage), BI-34 (dangling type) and BI-48 (domain declares a status); confirm each is detectable by name. Score whether the report can name the declaration | TS-1, TS-3 |
| PH-13 | **An acting identity is available to the base.** Each request carries an identity, and a binding from identity to role can be supplied from outside the base, and by a harness that enforces permissions where the pairing declares enforcement outside the base. | MX-2, IF-4; PC-20, PC-22 | Present a request with and without an identity; bind a role from outside; confirm the base reads it and does not issue it | TS-2 |
| PH-14 | **Findings and refusals carry what was found, where, and what is required, plus a stable code.** A candidate engine or store does not collapse them to free text or a pass-fail. | MX-7, ASM-2; PC-25, RR-1 to RR-70 | Take ten refusals and ten rejections; check that each reports the three parts and the code without post-processing outside the base | TS-1 |

**Not asked of the physical level.** The logical level asks nothing about where X_P is held (TS-4's), what a record looks like on disk or in transit (TS-3's), or how a constraint is evaluated (TS-1's), only that the properties above hold. It asks for no particular language, and no particular store. It also leaves open whether the candidates are reused as they are, composed or built; reuse of stable, available tools where they serve is the studies' own rule (mission R-12).

## Trace of the logical elements to the mission

Every logical element of this document serves a goal or requirement of `MISSION.md`. Cited as "mission G1" and so on.

| Elements | Mission goal | Mission requirement or deliverable |
|---|---|---|
| SP-1, SP-5 | G1, G2 | Purpose; R-11 |
| SP-2, SP-3, SP-4 | G2 | Purpose; D-2; R-11 (OD-8); R-1 |
| SP-6 | G2 | Purpose (hard and soft); R-3 |
| MX-1 to MX-5 | G1 | Purpose (check, apply, check the result); R-2; D-3 |
| MX-6, MX-7 | G2, G4 | R-3, R-6; D-2 |
| MX-8 | G2 | R-3 |
| MX-9 | G1 | Purpose (the trajectory); R-12 (the store) |
| MX-10 | G1 | R-1, R-2 |
| CTR-1, CTR-2, CTR-4 | G2 | D-2; R-1, R-2 |
| CTR-3, CTR-5 | G2, G3, G4 | R-5; non-goal "generality beyond the two pairings" |
| ASM-1 to ASM-3 | G2 | D-2; R-3 |
| ASM-4, ASM-5 | G2 | Purpose (closure); R-3 |
| ASM-6 | G1 | R-2, R-11 |
| CPL-1 to CPL-5, CPL-7 | G2, G3 | R-11 |
| CPL-6 | G4 | R-10, R-11 |
| IF-1 to IF-3 | G1, G2 | R-1; D-2 |
| IF-4 | G1, G3 | R-2; R-4 (SCAT's behaviour preserved across front-ends) |
| IF-5 | G1 | R-7, R-12; D-6 |
| PH-1 to PH-14 | G5 | R-12; D-7; `notes/architecture-practice.md` |

## Seam ties

An element of this document is tied to the code seams of D-1 through the contract elements it cites: table B of `docs/contracts/traceability.md` ties every `PC-`, `DC-`, `CC-` and `AX-` element to its D-1 row ids (`C-`, `K-`, `O-`, `T-`, `X-`, `P-`) or gap id, with `no code seam yet` where SCAT has no code (the ANT-only elements). The base's mechanism (MX) sits on the seams D-1 names as strong in mechanism: the stage engine (`O-036`), the table reader (`C-008`), the check registry (`K-006`), the finalisation of findings (`K-021`), the trial-in-a-copy of the merge and rename operations (`O-058`, the source of PC-31), and the generic stage gate (`O-044`). The interfaces (IF-4) sit on D-1 input 16 (`C-002`, `O-025`, `X-33`, `O-044`). The criteria (PH) have no code seam: they are asks of the physical level, answered by the studies of WP2. WP7 completes the trace of each element to the code that carves it and to the instance data that uses it (mission R-8).

## Flagged for the integrator

Changes the other documents would need, or points that rest on a default, none made here.

1. **Heading names.** The sections of this document are headed exactly "The state space and its two factors", "The base's mechanism", "The two contracts in summary", "Assembly and closure", "The coupling constraints", "The interfaces" and "What the logical level asks of the physical level" (R-14), in that order, followed by "Trace of the logical elements to the mission", "Seam ties" and this section. `check.py` should match these.
2. **`docs/contracts/traceability.md` does not exist on `dev` yet** (the integrator's unit). This document cites it for table B and the glossary additions; the path and the heading "Proposed glossary additions" are those the scope names (R-9, R-11).
3. **Order of the pre-apply checks (MX-3)** is not fixed by the contracts: only which reason a refusal reports depends on it. If a pairing's tests ever need a fixed order, it is a recorded call.
4. **A plan-mode run and the trajectory (MX-9).** The contracts do not say whether a review artefact is kept as part of the trajectory. The default taken here is that a plan applies nothing and so is not a step; whether to keep the artefact is the pairing's declaration. Confirm or settle in `PC-30`.
5. **The refusal of a trial copy outside X (MX-4, MX-7)** is on behalf of the domain ontology and has none of the nine kinds of `PC-25` (flagged in `assembly-checks.md`, point 4). This document reports it as findings; `PC-25` may state a tenth kind.
6. **IF-4 states a rule with no `PC-` element:** front-ends gate nothing (D-1 input 16). It follows from mission R-2 and `PC-14`, and is a test for WP5 and a design point for WP2, not an element. If the integrator reads it as a missing contract element, it is raised as an amendment candidate under mission R-10 and nothing is built on it.
7. **The criteria PH-1 to PH-14** are the ones the contracts propose in their "What this document leaves to WP2" sections (the domain contract's list, the process contract's five, the coupling form's three, the assembly checks' three), collected and made scorable. PH-10 (the trajectory is readable), PH-11 (a state round-trips) and PH-13 (an identity is available) are added from the mechanism and have no earlier home.
8. **Terms the glossary lacks and this document uses:** finding, refusal, trial copy, front-end, tier, scope, waiver, review artefact, assembly check, rejection reason, broken instance. For `traceability.md`.
9. **Left to WP7** (mission D-7): the description of the two pairings, the trace of each element to code and instance data (mission R-8), and the cold-read test.
