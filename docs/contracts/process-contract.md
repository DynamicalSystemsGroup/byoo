# The process contract (WP3 D-1)

What a process ontology must supply to equip the base, at the logical level. Each requirement is an element `PC-n`: what it supplies, why, which pairing needs it, and the D-1 seams WP5 will carve. The contract states what must be supplied and what the base then does with it. It states no format, library, storage choice or conformance mechanism, and no value of either pairing (those are in the worked example and in cells that cite D-1 rows).

| | |
|---|---|
| **Package** | WP3, deliverable D-1 (`work-packages/WP3-scope-of-work.md`), requirements R-1, R-9, R-10, R-12, R-15 |
| **Evidence** | `docs/d1-commonality-variability.md` (the D-1 record) and its three inventories of classification, coupling and policy, and gaps; scat-tools at `ae1ba7d`, ant-rdf at `d71b34e` through the record's cites |
| **Companion** | The domain contract (`DC-n`), the coupling form (`CC-n`) and the assembly checks (`AX-n`) are separate documents; this one owns `PC-n` only |
| **Terms** | As in the repository glossary. "Hard" and "soft" constraint follow its state-space entry: hard bounds X, soft flags states inside it |

## How to read this document

**Reading the table.** One row is one element. The columns are fixed (a script parses them): `ID`, `Supplies`, `Why`, `Needed by`, `D-1 seams`, `Notes`.

- *Supplies* states what the process ontology declares, and what the base does with it (generic mechanism, no policy).
- *Why* gives the need, with the D-1 input (`input n`, section 11 of the D-1 record), gap (`G-n`), amendment candidate (`AC-n`) or commonality-review item (`K1` to `K7`) it answers.
- *Needed by* is `SCAT`, `ANT` or `both`. A pairing "needs" an element when it uses it, or when the base would otherwise have to hold the content. Where one pairing needs an element in a degenerate form, the note says so.
- *D-1 seams* are row ids of the D-1 record: `C-`, `K-`, `O-`, `T-` (classification), `X-`, `P-` (coupling and policy), `G-` (gaps). They are the places in SCAT's code that WP5 splits. An element with no SCAT seam is tied to a gap id and marked `no code seam yet`.
- *Notes* holds what an assembly check will test (for D-4 to turn into rejection reasons), a default taken, or a pointer to another contract document.

**Two kinds of declaration.** A process ontology declares *data* (names, tables, rules). It does not supply code the base runs, except where an element says "reader function" (PC-11) or "named domain check" (PC-17, PC-18); those are named by the pairing and resolved at assembly (the pair check, D-4).

**What the base never holds.** No stage, status, role, action or record type named by either pairing, and no rule of who may do what. Every permission, attestation or decider rule below is declared by the process ontology and enforced by the base's generic mechanism, never by the base itself (mission R-1, R-2).

## 1. The process-state factor

State is X = X_D x X_P. These elements say what X_P is and what the process ontology declares of it. They say nothing of where X_P lives or how it is written; that is a physical choice (see "What this document leaves to WP2").

| ID | Supplies | Why | Needed by | D-1 seams | Notes |
|---|---|---|---|---|---|
| PC-1 | **The process-state factor X_P.** Its parts are the stage, the status of each status-bearing record, the signatures (PC-26) and the waivers (PC-29), together with the process records any other declaration of the pairing introduces. X_P is a factor of its own: it is described and checked without reference to X_D unless a coupling constraint binds them. A waiver (PC-29) refers to a constraint and a record by name only and is a filter on reports with no law of motion, so it is not an undeclared cross term. | Mission R-11 and OD-8: separate factors by default, so the base can run a pairing with no coupling. SCAT today holds the stage apart from its status and puts the status in the domain description, so the split is a real change (input 6; K1 states stage and status are independent). | both | X-38, X-37, T-033, T-034, T-057, X-36 | States only that X_P is independent of X_D and the parts it has. Where it lives is open (D-1 TS-4). Waivers are a part of X_P because they are process records (AC-4, PC-29): flagged for the integrator, see "Flagged" below. |
| PC-2 | **Declaration of the X_P fields of a record.** For each record type, the pairing lists which of its fields are X_P (the status field, if any). The base reads a field as X_P only if it is listed; a field called "status" in a domain type that is not listed is domain content. | AC-9 and G-9: ANT's `hasStatus` is a claim about the world, not process state, so a field's name cannot be evidence. SCAT's status field is X_P and sits in the domain description at present. | both | X-38, T-024, T-033, G-9 | ANT uses it in the negative (declares none for that field); SCAT in the positive. Assembly: a listed field that the domain contract does not define is refused. |
| PC-3 | **Status-bearing record types.** The set of record types that carry a status, and so those with an entry in PC-4 and PC-5. Types not in the set carry none. | Input 6. SCAT has a coded exclusion list for two page types and a coded default; the base cannot hold either. | SCAT | X-39, O-090, T-033, X-37 | Assembly: every member must exist in the domain description (the pair check). ANT may declare an empty set. |
| PC-4 | **The ordered status set.** A finite set of status values per status-bearing type, with a total order and a named least element, and the order made available to constraints and guards as "at or above s". Values are opaque to the base. | Input 1: SCAT's `requiredFrom` is an ordered threshold, but the code compares by equality with two literals and never uses the declared order, so a middle threshold needs new code. The coupling form (D-3) is written in terms of this order. | SCAT | T-034, T-035, T-036, T-050, X-11, X-12, X-1, X-4, C-044 | Assembly: a set with no order, no least element, or a duplicate value is refused. ANT declares none (it is not required to). The derived aggregate of statuses (D-1 cross term 9a) is a coupling construct, not here. |
| PC-5 | **The initial status** of a new record of each status-bearing type, one value from the set. | Input 6: the initial status is a literal written in two places in code (the new-record creator and the dangling-link fixer). | SCAT | P-31, P-32, X-37, O-097 | Assembly: the value is in the set. |
| PC-6 | **Status changes as actions of the process.** Each permitted change of a record's status is a declared action with the shape of a transition (from-status, to-status, decider role, guard if any; PC-12 and PC-17), and only those listed exist. The base refuses any other change. | SCAT's status changes are two cases coded in the status operation and the server wrapper: a refusal of the top status for one role, and a refusal of leaving it. Declaring them as data is what makes the admissibility table (PC-14) and permission data (PC-22) cover them. | SCAT | O-090, P-1, P-2, P-3, X-30, X-31 | A pairing whose records carry no status declares none. The decider for each is tested as for a stage transition (PC-12). |

## 2. Stages and transitions

| ID | Supplies | Why | Needed by | D-1 seams | Notes |
|---|---|---|---|---|---|
| PC-7 | **The stage set** and the **unrecorded stage**. A finite set of named stages, an initial pseudo-state "no stage recorded", and, per stage, the actions it offers (PC-14). Each stage may carry guidance text (PC-24). The base reads the stage and moves it (the two generic stage actions), applying only the transitions of PC-8; the pairing supplies the stages, their action lists and the always-open action set (PC-16), and the person predicates (PC-10) are declared. | Input 3 and K1: the lifecycle is a parameter (OD-5). SCAT's stage mechanism already reads stages, transitions and per-stage tools from a declared instance; only the unrecorded stage and the always-open actions are coded. | SCAT | O-036, O-039, O-044, T-053, T-059, T-060, T-062, T-065, X-34 | A pairing with no lifecycle declares one stage or none (ANT's process is a loop of record states, not a project lifecycle: D-1 section 7, G-6). Reading and moving the stage are base mechanism, stated in Supplies: default taken (D-1 section 12.2 leaves it open; this reading is the one under which `P-33` and `T-058` stand). Assembly: the stage set must be non-empty if any transition is declared. |
| PC-8 | **Transitions as tuples.** Each transition is (id, from, to, trigger, predicate kind in {detect, person}, decider role, direction in {start, forward, backward}); `from` may be the unrecorded stage. **Only listed transitions exist.** The base refuses any other move of the stage, with a refusal that names the move. | Input 3, K1, K2. The tuple form is SCAT's own (T-053 states it as generic) and is carried to ANT's loop (propose, review, confirm, commit) as a stage-like set of states of a batch, each move with its decider. | both | T-053, T-067, T-068, T-086, O-049, O-036 | Assembly (each a rejection reason in D-4): `from` or `to` names an undeclared stage; the decider names an undeclared role; the transition id repeats; a stage is unreachable by any listed transition. |
| PC-9 | **Detect predicates advise and never move state.** A detect predicate, when it holds, makes the base report that the move is open. It never performs the move, and when it fails it does not stop a person's move that the permission rule allows. | Input 3, K2, K3. SCAT states it (stage never sets a status; no predicate moves the stage; a failed detect only advises) and implements it; the base must hold it as a rule so a pairing cannot declare a predicate that moves state. | SCAT | O-049, T-053, O-004, X-35, X-36 | ANT needs it only if its loop declares a detect (for example, "the dry run produced a review artefact"); state as allowed. A guard (PC-17) is different: it refuses. The contract keeps the two kinds apart. |
| PC-10 | **Person predicates.** A transition marked `person` has a predicate stated in words as what the person says, and the move needs a person with the decider role. The base asks and records; it cannot evaluate the predicate. | K3: only persons attest. In SCAT's lifecycle the transitions marked person are all but the one marked detect (by transition id, T-067 to T-086); ANT's confirmation is a person act. | both | T-067, T-068, T-086, O-049, P-37 | Assembly: a person predicate whose decider is a machine role (PC-20) is refused (the broken instance named in R-5 of the scope). The base never lets a machine role satisfy a person predicate. |
| PC-11 | **Reader functions for detect predicates.** A detect predicate names a reader function that the pairing supplies, which reads the state and answers yes or no. The base keeps the registry of readers by name and calls the one named. | Input 10. SCAT's detect reads record statuses and the check result, so only the pairing knows what to read; the dispatch is generic. | SCAT | O-003, O-004, O-005, X-35, P-29, T-066 | A reader reads X_P and may ask the domain checks (PC-18); it writes nothing. Assembly: a detect predicate whose reader name is not supplied is refused. |
| PC-12 | **Deciders.** For each transition (stage or status), the role that decides it. The base **enforces** the decider (refuses a move signed by another role) when the pairing declares enforcement; where the pairing declares none, the contract requires it to say so, and the base then records the claimed decider only. | Input 9, AC-7, G-11, K2. SCAT accepts any non-empty name today and ANT enforces by the harness's allow and deny lists, outside the tool; the base must support both and the declaration of which. | both | O-049, P-37, P-1, G-11 | Enforcement mode is a declared property per pairing or per role (PC-22). Assembly: a transition with no decider is refused; a decider that is not a declared role is refused. Where enforcement is "none", a note on the trajectory shows the decider was claimed, not checked. |

## 3. Admissibility, exemptions and guards

| ID | Supplies | Why | Needed by | D-1 seams | Notes |
|---|---|---|---|---|---|
| PC-13 | **Declared actions.** The names of the actions the process ontology governs (those that change X_D, change X_P, or only read), and for each: whether it changes a record, a status, a stage, or only reads; and whether it can run in plan mode (PC-30). The base maps each name to the operation the domain side provides. | The admissibility table (PC-14), permissions (PC-22), guards and exemptions all name actions, so the set of names must be declared once. Without it an entry naming an undeclared action cannot be told from a typo. | both | O-044, O-038, X-33, X-34, P-34, P-35, O-081 | Assembly: an entry that names an undeclared action is refused; the pair check requires the domain side to provide an operation for each (D-4). |
| PC-14 | **The admissibility table.** For each action, the set of (stage, record status) in which it is admitted, as entries (action, stage or any, status or any, admit or refuse, reason text). The base looks up the entry for the current stage and the status of each record the action touches, and refuses an action with no admitting entry. | Input 4 and K1. SCAT has the stage-by-action half as data and the action-by-status half as four coded refusals of one top status (edge and statement changes on a record in that status), plus a set of tool names always open. The table replaces the four refusals and the set (cross terms 6 and 7). | both | X-23, X-24, X-27, X-28, P-21, P-27, O-058, O-086, X-33, X-34, T-059, T-060, O-044 | An ANT table admits by status of a finding or batch. Assembly: an entry whose status is not in the set (PC-4), stage not in the stage set, or action not declared is refused. Whether an action can map a state in X to a state in X is the pair check and the base's per-action check (D-4). |
| PC-15 | **Declared exemptions.** An entry of the table may be an exemption: an action that rewrites a record in a refused status and leaves the status unchanged, stated as the action, the status, and the reason. The base admits the action and reports that the status was kept. | Input 4: the rewriting operations of SCAT (merge, rename) change the text of a record in the top status and keep its status, so a bare refuse-by-status would forbid them. The exemption makes the bypass a declaration, not a coded gap. | SCAT | X-28, P-27, O-068, O-077, O-058 | Assembly: an exemption must name a declared action and a status in the set. An exemption is data, never a base default. |
| PC-16 | **The always-admissible actions.** A set of declared actions admissible in every stage and status, including the unrecorded stage. The base admits them without consulting the table. | SCAT's eight reading tools are a constant in the stage mechanism and duplicated in the reader module. A pairing supplies the set; the base holds none. | SCAT | O-038, P-34, P-35, O-044, O-017 | A pairing may derive the set from a declared property "reads only" in PC-13 instead of listing names. Either way the set is data. Assembly: a member must be a declared action. |
| PC-17 | **The guard hook.** A transition (PC-6 or PC-8) may carry a guard: a predicate the base evaluates before the move and which, if false, makes the base refuse it with the guard's reason. A guard differs from a detect predicate (PC-9): it refuses, where a detect advises. | Input 3: SCAT's refusal to set the top status while errors stand at that status is a guard on a transition whose predicate runs the domain checker; the base needs the hook. | SCAT | X-30, X-31, P-2, P-3, O-090 | Assembly: a guard naming a domain check that does not exist is refused (pair check). The guard's refusal carries a reason in the form what was found, where, what is required. |
| PC-18 | **What a guard may ask of the domain side.** A guard may ask: the findings of a named domain check on a named record, the findings of the checks of a named scope, a count over records by status, and whether any finding of at least a named severity stands. It may not write, and it may not ask a question the domain contract does not offer a check for. | Input 3 and input 5. The guard's predicate is a domain conformance result, so the contract names the interface in terms of checks and findings, not of any conformance mechanism. | SCAT | X-30, X-31, P-2, K-021, K-054 | The set of checks a guard can name is the domain contract's (`DC-n`, completeness and constraints). ANT may guard a confirmation by "no finding of the top tier stands" (PC-28). |
| PC-19 | **Evaluation under a hypothetical status.** A guard or reader may ask that a domain check be evaluated as if a named record had a named status, with no change to the record. The base provides the evaluation by substituting the status for the call only. | Input 5. SCAT judges a record "as if its status were the top status" before allowing the move, so that its checks at that status run on a record that does not yet have it. | SCAT | K-002, K-005, K-015, X-15, X-16 | The substitution is a base mechanism; which status to substitute is the guard's content. Assembly: the status named must be in the set (PC-4). |

## 4. Roles, permissions and signatures

| ID | Supplies | Why | Needed by | D-1 seams | Notes |
|---|---|---|---|---|---|
| PC-20 | **Roles as data.** The set of roles, each a name and a kind in {person, machine}. The acting identity of an action is bound to a role by the pairing, outside the base. | Input 9, AC-7: SCAT names three person roles and an assistant that proposes but never decides; ANT adds a mechanism (command line and CI), a maintainer and a harness operator. The base needs the kind to tell who can satisfy a person predicate (PC-10). | both | P-36, O-009, O-007, P-1, O-049, G-11 | Assembly: a role used and not declared is refused; a person predicate with only machine deciders is refused. The binding of an identity to a role is a physical matter. |
| PC-21 | **Machine roles may propose, never decide.** A machine role may be named as the actor of an action or a proposal, and never as the decider of a person predicate or of an attestation. | K3, input 9: SCAT's assistant "may propose a move; it never decides one", and its refusal of the top status for it is coded in the server wrapper (P-1), where it should be a permission rule. | both | P-1, O-009, P-36, O-049 | Stated once in the contract; the base enforces it for every pairing (the generic rule, no policy). |
| PC-22 | **Permissions as data.** A set of rules (role, action, optional status, optional stage, allow or deny, reason), and for the pairing the **enforcement mode** of each: *enforced by the base* (the base refuses an action the rule denies), or *enforced outside the base* (the harness holds the rule; the base records the rule and the claimed actor and does not refuse). The base applies a rule it enforces, and no other. | Input 9 and 18, AC-7, G-11. SCAT enforces some permissions in its server wrapper and records the stage decider without checking; ANT enforces by allow and deny lists in its harness. The base supports both, and the contract makes the choice a declaration so a test pairing can differ (mission R-2). | both | P-1, O-025, O-049, P-37, G-11 | Assembly: a rule naming an undeclared role, action or status is refused. Who may append a waiver (PC-29) is a permission rule, not a special case (an open point of D-1 section 7). |
| PC-23 | **Attribution of an applied action.** The pairing declares, per action, whether the actor and role are required for the trajectory to record it (required, optional, none). The base refuses an action that requires an actor when none is given. | K5: only a stage move records who made it in SCAT; status, edge and page writes carry no author. ANT forbids unattributed writes of the canonical record. The trajectory (glossary) holds the actors; what must be present is policy. | both | O-049, P-37, O-039, G-11 | Where the trajectory is kept is not stated (D-1 TS-2). |
| PC-24 | **Role voice.** The text addressed to a role: per-stage guidance, per-action refusal wording, prompts and the care rules that name roles. It is process content. The domain side supplies templates and guidance about records and holds no role names. | Input 15, K1: SCAT's prompts and fix texts carry role voice and domain guidance in the same constants, so a second pairing cannot reuse one without the other. | both | O-007, O-009, P-42, P-52, K-049, P-36, T-059 | ANT's care rules name its roles in prose (D-1 section 7). The contract only requires that role wording is held here; its content is the pairing's. |
| PC-25 | **Refusal reasons.** Every refusal the base issues on behalf of the process ontology carries one of a closed set of kinds: not admissible in this stage or status (PC-14); not permitted for this role (PC-22); a guard failed (PC-17); a decider is not allowed (PC-12); not waivable (PC-29); an undeclared move (PC-8); a machine role deciding a person predicate or an attestation (PC-10, PC-21); a required actor missing (PC-23); a plan-mode action applied without the second act of a person (PC-30). Each carries what was found, where, and what is required. | Prior-art question 3 (typed refusals) and input 4. SCAT returns refusals as free text in several places; D-4 needs a stable form to test rejection against. | both | O-081, P-2, P-3, O-044, X-30 | The form is shared with the assembly checks' message form (D-4). The set is closed so a test can name each kind (nine kinds, named by the elements cited). |
| PC-26 | **The signature (optional).** A recorded attestation by an identity in a role that a stated person predicate or transition holds, with the identity, the role, the time, and the move or finding it attests. A pairing may declare that a transition requires one, or that it does not. A signature is X_P. | Input 9, AC-7, K3. SCAT records `set_by` for a stage move and requires a name; ANT's confirmation leaves no artefact in practice (D-1 section 7). | both | O-049, P-37, O-039, O-041, G-11, G-7 | Optional in the contract: SCAT uses it at stage moves; ANT's use is a question for its process ontology (WP6; the spike of this package settles whether practice records one). |
| PC-27 | **The signature may name the guidance version it was made under.** A reference from a signature to the version of the pairing's guidance or conformance rules it was judged against. Allowed, not required. | G-7, input 20 (spike). Closure across process records, if a pairing wants it, needs the reference; neither pairing requires it. | ANT | G-7 | `no code seam yet`. Allowed so the base need not change if ANT records it; the spike of this package gives its routing. Assembly does not require it. |

## 5. Tiers, waivers, plan mode and apply

| ID | Supplies | Why | Needed by | D-1 seams | Notes |
|---|---|---|---|---|---|
| PC-28 | **Tiers and their waivability.** An ordered set of tiers, and for each: whether a finding at it blocks, whether it can be waived, and whether it is advisory only. The tier a constraint has is declared in the domain contract (`DC-n`); the process ontology declares what each tier means for the process. | Input 13, AC-6, G-10. ANT has three tiers (blocks and is not waivable; surfaces and is waivable; advisory); SCAT has one fixed severity per rule and a ladder that follows status. | both | G-10, K-021, X-13 | Assembly: a tier declared waivable with no waiver rule (PC-29) is refused; a waiver declared for the top (blocking, non-waivable) tier is refused. How severity follows status is a coupling constraint (`CC-n`), not here. SCAT uses a degenerate set of tiers. |
| PC-29 | **Waivers as process records.** A waiver names the finding it excuses (the constraint and the record or scope), a justification (required, stated by a person), the person who gave it, the time and an optional expiry. It is appended and never edited or removed. The base refuses a waiver against a non-waivable tier (PC-28), and treats an expired waiver as none. A waived finding is still reported, marked waived. The waiver names the constraint and the record by name only, and is a filter on what is reported: it has no law of motion and binds X_D and X_P by no rule, so it is not an undeclared cross term. | Input 13, AC-4, G-4. ANT's waiver is append-only, justified, expires and is refused for the top tier; SCAT has none, so a person who disagrees with a check can only fix it or leave it standing. | ANT | G-4, G-10, K-021 | A waiver changes which findings are reported; it does not move the state inside or outside the hard bound. Following the ACE's reading of AC-4 it is a soft-constraint report filter, not a coupling constraint (`CC-n`). No SCAT code seam for the waiver itself (SCAT has none, G-4); K-021 is cited as the nearest seam, where findings are finalised and reported and a filter would attach. Who may append is a permission rule (PC-22). |
| PC-30 | **Plan mode.** Any action declared as supporting it (PC-13) may be run in plan mode: the base computes the result and checks the proposed state against X and the pairing's constraints, applies nothing, and returns a **review artefact** of what would change and which findings would result. A pairing may mark an action as plan-mode-by-default, so that applying needs an explicit second act by a person. | Input 11, AC-8, G-12, K6. ANT's ingest writes a review document and stops unless told to commit; SCAT has the form for merge and rename only. | both | G-12, O-068, O-077, O-058 | The review artefact is a term the glossary lacks (proposed in D-1 section 10). Assembly: an action marked plan-mode-by-default must be declared to support plan mode. |
| PC-31 | **Atomic apply.** An applied action lands whole or is refused: the base applies the action to a trial copy, checks the result is in X, and only then makes it the new state. One mechanism for every action that touches several records. | Input 11, AC-8, G-13. SCAT duplicates this in its merge and rename. The base's rule is stronger than ANT's practice (candidate by candidate), which a pairing may still use through repeated single actions. | SCAT | O-068, O-077, O-058, G-13 | A mechanism, with no declaration in the pairing. Recorded as an element so that WP5 tests it. |

## What this document leaves to WP2

The elements above lean on a few properties of the physical level. They are stated here as properties a study can score and are not choices; the criteria are collected in `docs/architecture/logical.md` (R-12).

- **X_P is independent of X_D** (PC-1): the physical level must let a process-state change be made, and checked, without rewriting a domain record, unless a coupling constraint binds them.
- **A write is attributable** (PC-23, PC-26): the physical level must carry who made a change and when, for the actions that require it.
- **Plan mode and atomic apply** (PC-30, PC-31): the physical level must allow computing a proposed state without applying it, and replacing a state whole or not at all.
- **Waivers and signatures are append-only** (PC-26, PC-29): the physical level must keep them without editing in place.
- **A constraint and a guard are expressible** (PC-17, PC-18, PC-19): the conformance mechanism must be able to evaluate a named check on a record under a substituted status.

No sentence of this document becomes false under any alternative of D-1 section 9.2 (TS-1 to TS-4).

## What this document does not cover (deferred or owned elsewhere)

| Item | Where it goes | Reason | Owner |
|---|---|---|---|
| Input 2 (the rules whose severity follows status), input 7 (derived edge status) | The coupling form (`CC-n`) | They are cross terms between X_P and X_D, not process-contract elements | `coupling-constraints.md` |
| Input 8 (the coded stage constants) | PC-7, PC-16 | `READING` is PC-16; the two stage tools are base mechanism under a default (PC-7); the class disagreement of D-1 section 12.2 stays recorded | ACE, in the review |
| Input 12, AC-1 to AC-3, G-1 to G-3, G-5, G-8 | The domain contract (`DC-n`) | Domain side | `domain-contract.md` |
| Input 14, AC-5 (an item asserted by records, with a derived aggregate) | Deferred to WP5's scope | Tested against both pairings before it is a contract element (scope, Agent's defaults); the derived aggregate enters only through the coupling form | the ACE |
| Input 16 (front-ends gate by command name) | `docs/architecture/logical.md`, interfaces | An interface of the base, not what a process ontology supplies | WP3 logical |
| Input 17 | The domain contract | Completeness is domain data | `domain-contract.md` |
| G-6 (nested process machines) | Deferred | Needed by neither pairing | the ACE |
| G-14 (external material with provenance) | WP6 | Domain content; no base need | WP6 |
| AC-10 (change to the domain ontology as a governed action) | `notes/directions/` | A direction, not a contract element | the ACE |
| Input 19 and TS-1 to TS-4 | WP2 | Physical choices | WP2 |
| Input 20 and G-7 (does ANT's practice record a confirmation) | `g7-spike.md` | PC-26 and PC-27 allow it and do not require it | `g7-spike.md` |

## Conditions the assembly checks will test (for D-4)

Each condition below is the one-line form of a well-formedness reason the third unit turns into a stable code. They are listed here so that no reason is invented without an element behind it.

| Element | Process ontology is refused when |
|---|---|
| PC-2 | a listed X_P field is not a field of a record type of the domain description (pair check) |
| PC-3 | a status-bearing type does not exist in the domain description (pair check) |
| PC-4 | the status set has no order, no least element, or repeats a value |
| PC-5 | the initial status is not in the set |
| PC-7, PC-8 | a transition names an undeclared stage or role; an id repeats; a stage is unreachable by any listed transition |
| PC-10, PC-20, PC-21 | a person predicate has no person decider |
| PC-11 | a detect predicate names a reader that is not supplied |
| PC-12 | a transition has no decider |
| PC-13, PC-14, PC-15, PC-16 | an entry or exemption names an undeclared action, status or stage |
| PC-17 | a guard names a domain check that does not exist (pair check) |
| PC-22 | a rule names an undeclared role, action or status |
| PC-28, PC-29 | a waivable tier has no waiver rule; a waiver is declared for a non-waivable tier |
| PC-30 | an action is plan-mode-by-default and not declared to support plan mode |

## Worked example

The two worked examples of the scope (R-6) are in the coupling form and the assembly-checks documents. Here, on paper, are the process-side parts they use, each with the element that carries it, and no part left over.

**SCAT, the guard on the top status** (D-1 cross term 5; `X-30`, `P-2`). A person with the coder role asks to set a page's status to `done`.

| Part | Element |
|---|---|
| status values stub, draft, done in that order; `stub` is initial | PC-4, PC-5 |
| the page type is status-bearing | PC-3 |
| a status change to `done` is a declared action, with decider coder | PC-6, PC-12 |
| the assistant may propose the change and may not decide it | PC-20, PC-21 |
| the change is admitted from `draft` | PC-14 |
| the guard: no finding at `done` stands on the page | PC-17, PC-18 |
| the page is judged as if it were `done` before the change | PC-19 |
| the refusal says which rule fired, where, and what is required | PC-25 |
| a changed text of a `done` page by an operation that keeps the status | PC-15 |

**ANT, one finding with a waiver** (D-1 section 7; `G-4`, `G-10`). A tier-2 finding is waived by the ethnographer with a justification and an expiry. A tier-1 finding is refused a waiver.

| Part | Element |
|---|---|
| three tiers, the first blocking and not waivable, the second waivable | PC-28 |
| the waiver record: finding, justification, person, time, expiry; append only | PC-29 |
| waiver for the first tier is refused, with a reason | PC-28, PC-25 |
| the ethnographer is a person role; the harness enforces, not the base | PC-20, PC-22 |
| the batch is proposed, reviewed, confirmed, then committed | PC-8 (states of the batch as stages), PC-10 |
| the review artefact is produced before any change | PC-30 |

## Flagged for the integrator

- **PC-1 and the glossary.** The glossary's state-space entry names the stage, statuses and signatures as X_P. Waivers are process records (AC-4, R-1(h)), so they are part of X_P too; the proposed additions in `traceability.md` should include "process record" or widen the entry. No change is made here.
- **PC-7, the stage tools.** The default taken (the base owns the two mechanisms that read and move the stage) settles D-1 section 12.2 only for this contract. The ACE confirms it in the review.
- **PC-27, PC-26.** They are allowed and not required, pending the spike (`g7-spike.md`); the routing there may add an amendment candidate.
