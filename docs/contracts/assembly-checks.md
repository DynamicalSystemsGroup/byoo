# The assembly checks (WP3 D-4)

What assembly accepts and what it rejects, and why. Equipping the base with a pairing runs three checks: a well-formed process ontology (check 1), a well-formed domain ontology (check 2) and a compatible pair (check 3). Each check is a set of requirements `AX-n`; each requirement has one or more rejection reasons `RR-n`; each reason is triggered by at least one named broken instance `BI-n`, described in words. The document states what is decidable at assembly and what is left to the base's check on each action (the dynamic half of closure). It states no format, library, storage choice or conformance mechanism.

| | |
|---|---|
| **Package** | WP3, deliverable D-4 (`work-packages/WP3-scope-of-work.md`), requirements R-4, R-5, R-6(b), R-7, R-9, R-10, R-11, R-15; goal G4 |
| **Evidence** | The process contract (`PC-n`), the domain contract (`DC-n`) and the coupling form (`CC-n`), all in `docs/contracts/`; `docs/d1-commonality-variability.md` and its three inventories (row ids `C-`, `K-`, `O-`, `T-`, `X-`, `P-`, `G-`); `docs/contracts/g7-spike.md` |
| **Terms** | As in the repository glossary. "Closure" is its entry: every admissible action maps a state in the state space to a state in the state space, or is refused. "Hard" and "soft" follow the state-space entry: hard constraints bound X, soft constraints flag states inside it |
| **Names** | Outside the section "Worked example", the broken instances use neutral names (stages A, B; roles R1, M1; statuses s0 < s1 < s2; types T1, T2; tiers t1, t2, t3) and name no stage, status, role or type of either pairing |

## How to read this document

**Three checks, twenty-two requirements.** `AX-n` is the unit of inspection: what is tested, which contract elements stand behind it, and which seams of the D-1 record WP5 will carve to implement it. `RR-n` is one way a declaration can be refused. `BI-n` is one named instance that must be refused for that reason and no other. A requirement with no reason, a reason with no instance, or an instance that triggers a reason other than the one it names, is a defect of this document.

**The message form.** Every rejection reports three things, in this order: *what was found* (the offending declaration, quoted), *where* (the check, the ontology, and the id or name of the declaration), and *what is required* (the condition the declaration must meet). A rejection carries its code. The table of reasons gives the three parts of each message in the columns `Found`, `Where` and `Required`. The form is the one the base uses for its refusals of actions (`PC-25`); the two differ in when they are issued, not in form.

**Behaviour of a run.** The default taken here, flagged for the ACE: check 1 and check 2 are independent and each reports every reason it finds, not the first. Check 3 judges the pair only when check 1 and check 2 both accepted their instance, because a pair cannot be judged when a side is malformed; when it does not run, the report says so. Assembly accepts the pairing, or rejects it with the full list of reasons. It never accepts with a repair.

**A refusal is whole.** A declaration that is refused is refused whole: every reason is kept, and the text of the error is bounded, with the reasons that do not fit named by their count in a last line.

**Assembly judges form and not policy.** A pairing with a different permission rule, a different set of stages or a different tier set is accepted equally, if it is well formed and compatible. That is the property that lets a test pairing differ from SCAT's and ANT's only in a permission rule and behave accordingly (scope R-7); the tests are WP5's. Likewise a pairing that declares no coupling constraint is accepted, and is then checked as two independent factors (`CC-1`).

## The requirements

Columns: `ID`; `Check` (1 process ontology, 2 domain ontology, 3 pair); `Tests`; `Elements` (the contract elements that stand behind it); `Reasons` (the `RR-n` it can raise); `Needed by`; `D-1 seams` (row ids; a pairing-neutral element carries the seams of the elements it tests, and an element with no code seam carries a gap id and is marked `no code seam yet`).

| ID | Check | Tests | Elements | Reasons | Needed by | D-1 seams |
|---|---|---|---|---|---|---|
| AX-1 | 1, process ontology | **Stages and transitions are well formed.** Every transition lands in a declared stage, ids are unique, every stage can be entered, and the closed sets of predicate kind and direction hold. | PC-7, PC-8 | RR-1 to RR-5 | both | O-036, O-039, T-053, T-067 |
| AX-2 | 1, process ontology | **Roles and deciders are well formed.** Every transition has a decider, the decider is a declared role of a declared kind, and a person predicate or an attestation has a person among its deciders. | PC-8, PC-12, PC-20, PC-10, PC-21, PC-26, PC-32 | RR-6 to RR-9, RR-74 | both | T-053, T-067, O-049, P-37, P-36, O-009, T-068, P-1 |
| AX-3 | 1, process ontology | **Predicates are well formed.** A detect predicate names a reader the pairing supplies and only advises. | PC-11, PC-9 | RR-10 to RR-11 | SCAT | O-003, O-004, O-049, T-053 |
| AX-4 | 1, process ontology | **Status sets are well formed.** Each status-bearing type has a totally ordered status set with a least element and no repeated value, an initial status in it, and status changes that use its members; the status field a type names, where it names one, is well formed (RR-90). | PC-4, PC-5, PC-3, PC-6 | RR-12 to RR-17, RR-90 | SCAT | T-034, T-035, P-31, P-32, X-39, O-090, P-1 |
| AX-5 | 1, process ontology | **Actions and admissibility are well formed.** The admissibility table, the exemptions and the always-admissible set name only declared actions, stages and statuses; plan-mode defaults are supported; an action that changes a record or a status lists the record types it may write. | PC-13, PC-14, PC-4, PC-7, PC-15, PC-16, PC-30 | RR-18 to RR-23, RR-84 | both | O-044, O-038, X-23, X-24, T-034, T-035, O-036, O-039 |
| AX-6 | 1, process ontology | **Permissions, enforcement and attribution are well formed.** A permission rule names declared things; enforcement mode, attribution requirement and the requirement of each attachment are stated and lie in their closed sets. | PC-22, PC-12, PC-23, PC-32 | RR-24 to RR-25 | both | P-1, O-025, O-049, P-37 |
| AX-7 | 1, process ontology | **Tiers and waivers are well formed.** The tier set is ordered and each tier states what it does; every waivable tier has a waiver rule and no non-waivable tier has one; a waiver rule names a declared action, attachments that action declares, and the two parameter names. | PC-28, PC-29 | RR-26 to RR-28, RR-72, RR-85 | both | G-10, K-021, G-4 |
| AX-8 | 2, domain ontology | **Types, fields and value sets are well formed.** Type keys are unique and each type has an identity statement; a field's value kind and value set are declared; templates name declared types. | DC-1, DC-2, DC-3, DC-12 | RR-29 to RR-32 | both | C-019, C-074, C-071, T-027, T-028, O-013, O-014 |
| AX-9 | 2, domain ontology | **References are well formed.** A reference names declared types, has a role name distinct within its record type, and a cardinality. | DC-4, DC-5 | RR-33 to RR-35 | both | T-029, T-030, G-1, T-021 |
| AX-10 | 2, domain ontology | **Edge types are well formed.** An edge type has at least one end pair of declared types, and any opposite is declared. | DC-6 | RR-36 to RR-38 | both | T-008, T-042 |
| AX-11 | 2, domain ontology | **Scopes are well formed.** A scope dimension or member used is declared; a shared identity names fields of its type and rests on a declared dimension. | DC-7, DC-8 | RR-39 to RR-40 | ANT | G-3, C-022, G-8, T-003 |
| AX-12 | 2, domain ontology | **Constraints are well formed.** A constraint has a kind from the closed set, a tier, a sense, and names declared types, fields and edge types; a rule's locality, where declared, is well formed (a malformed one is refused when the declaration is read, RR-78); the key `existence`, where declared, is `elsewhere` on a constraint of the kind reference resolves whose types and fields a completeness rule of reference resolution covers (refused when the declaration is read otherwise, RR-86 to RR-88); each rule has its own id, so that a refusal can say where. | DC-10, DC-9, DC-11, DC-15, DC-16 | RR-41 to RR-44, RR-78 to RR-79, RR-86 to RR-88 | both | K-054, K-064, K-021, K-006, G-5, K-056, G-13 |
| AX-13 | 2, domain ontology | **Completeness rules are well formed.** A rule names declared types and one of the three families. | DC-11 | RR-45 to RR-46 | both | G-5, K-056 |
| AX-14 | 2, domain ontology | **The domain holds no process.** The domain ontology declares no stage, status, initial status, status-bearing type, signature, role, permission or decider. | DC-13 | RR-47 | both | X-37, X-38 |
| AX-15 | 3, pair | **Process names exist in the domain.** Every status-bearing type, every record type an action may write and every field listed as process state is a declared domain type or a field of it, a process name read through the pairing's name map; every entry of the name map has a target on the domain side, and the name map is idempotent (no target of an entry is the source of an entry that sends it elsewhere), so that reading a name through it twice is reading it once. | PC-3, PC-2, PC-13, PC-35 | RR-48 to RR-49, RR-82 to RR-83, RR-89 | both | X-39, O-090, X-38, T-024 |
| AX-16 | 3, pair | **Actions have operations.** Every declared action that changes a record has an operation on the domain side. | PC-13 | RR-50 | both | O-044, O-038 |
| AX-17 | 3, pair | **Guards and readers ask what the domain offers.** A guard or reader names an existing domain check (read through the name map), asks only the permitted questions, and substitutes only a status of the set. | PC-11, PC-17, PC-18, PC-19, CC-5, PC-35 | RR-51 to RR-53, RR-73, RR-75 | SCAT | O-003, O-004, X-30, X-31, K-002, K-005, X-15, X-16 |
| AX-18 | 3, pair | **Tiers agree across the two sides.** A domain tier is declared on the process side (read through the name map), and a hard constraint carries a blocking non-waivable tier. | DC-9, PC-28, CC-10, PC-35 | RR-54 to RR-55 | both | K-021, K-006, G-10, G-4 |
| AX-19 | 3, pair | **Coupling constraints are well formed.** Every part of every coupling declaration resolves on both sides, and threshold, ladder and aggregation do not contradict. | CC-2, CC-9, CC-3, CC-4, CC-6, CC-10, CC-11, CC-8, DC-9, PC-28 | RR-56 to RR-68, RR-71 | both | X-1, X-4, X-2, X-13, X-14, X-42, C-044, G-4 |
| AX-20 | 3, pair | **Closure, the part decidable from the declarations.** Every action declared to change process state has a declared change behind it, and an exemption does not purport to keep a status its action changes. | PC-13, PC-15, PC-6, PC-8 | RR-69 to RR-70 | both | O-044, O-038, X-28, P-27, O-090, P-1, T-053, T-067 |
| AX-22 | 1, process ontology | **The when-and-why attributes are stated.** Each required key is answered with at least one citation or declared silent, and each citation is of a kind of the closed set and names a declaration: of the process ontology, or a tier or waiver rule the process entry carries. | PC-33, PC-28, PC-29 | RR-80 to RR-81 | both | O-049, P-36, G-11 |
| AX-21 | 1, process ontology | **Attachments are well formed.** An action names each of its attachments once, and an attestation attachment is supplied by a person role only. A move whose action declares an attestation attachment has a person among its deciders (RR-8, under AX-2). | PC-13, PC-32, PC-21, PC-26 | RR-76 to RR-77 | both | O-049, P-37, O-039, G-11 |

Seams are the first rows of the seam lists of the elements named, not all of them; the full lists are in the contracts and the integrator's table B. Where an element is ANT-only it has no SCAT code seam yet and its seams are gap ids (for example `PC-29`: `G-4`, `G-10`).

## The rejection reasons

| ID | Check | Requirement | Elements | Found | Where | Required |
|---|---|---|---|---|---|---|
| RR-1 | 1 | AX-1 | PC-7, PC-8 | a transition whose from or to is a stage the process ontology does not declare, while the stage set is non-empty (an empty set raises RR-4 alone) | the transition id | from and to each a declared stage (from may be the unrecorded stage) |
| RR-2 | 1 | AX-1 | PC-8 | two transitions with the same id | the second transition | transition ids unique |
| RR-3 | 1 | AX-1 | PC-7, PC-8 | a declared stage that no listed transition leads into, starting from the unrecorded stage | the stage | every declared stage reachable by listed transitions from the unrecorded stage |
| RR-4 | 1 | AX-1 | PC-7 | transitions declared while the stage set is empty | the stage set | a non-empty stage set whenever a transition is declared |
| RR-5 | 1 | AX-1 | PC-8 | a transition whose predicate kind is not detect or person, or whose direction is not start, forward or backward | the transition id | values from the closed sets |
| RR-6 | 1 | AX-2 | PC-8, PC-12, PC-20 | a transition (stage or status) whose decider names a role not declared | the transition id | a declared role |
| RR-7 | 1 | AX-2 | PC-12 | a transition with no decider | the transition id | one decider role per transition |
| RR-8 | 1 | AX-2 | PC-10, PC-20, PC-21, PC-26, PC-32 | a person predicate, or a move (a stage or status change) whose action declares an attachment of kind attestation (a signature), whose deciders are all machine roles | the transition id | at least one person role as decider |
| RR-9 | 1 | AX-2 | PC-20 | a role with no kind, or a kind outside person and machine | the role | a kind in {person, machine} |
| RR-10 | 1 | AX-3 | PC-11 | a detect predicate whose reader function is not among those the pairing supplies | the transition id and the reader name | a supplied reader function of that name |
| RR-11 | 1 | AX-3 | PC-9 | a detect predicate declared to apply its move itself instead of advising | the transition id | a detect predicate that only reports that the move is open |
| RR-12 | 1 | AX-4 | PC-4 | a status set with no total order | the status set and its type | a total order over the values |
| RR-13 | 1 | AX-4 | PC-4 | a status set with no named least element, or whose least element is not a member | the status set | a least element that is a member |
| RR-14 | 1 | AX-4 | PC-4 | a value repeated in a status set | the repeated value | each value once |
| RR-15 | 1 | AX-4 | PC-5 | an initial status that is absent or not in the set | the status-bearing type | an initial status that is a member of the type's set |
| RR-16 | 1 | AX-4 | PC-3, PC-4 | a status-bearing type with no status set, or a status set declared for a type that is not status-bearing | the type | status sets exactly for the status-bearing types |
| RR-17 | 1 | AX-4 | PC-6, PC-4 | a declared status change whose from or to status is not in the type's set | the status change | both statuses members of the set |
| RR-18 | 1 | AX-5 | PC-13, PC-14 | an admissibility entry naming an action that is not declared | the entry | a declared action |
| RR-19 | 1 | AX-5 | PC-14, PC-4 | an admissibility entry whose status is not in the set | the entry | a member of the set (or any) |
| RR-20 | 1 | AX-5 | PC-14, PC-7 | an admissibility entry whose stage is not declared | the entry | a declared stage (or any) |
| RR-21 | 1 | AX-5 | PC-15 | an exemption naming an undeclared action or a status not in the set | the exemption | a declared action and a member status |
| RR-22 | 1 | AX-5 | PC-16 | a member of the always-admissible set that is not a declared action | the set | declared actions only |
| RR-23 | 1 | AX-5 | PC-13, PC-30 | an action marked plan-mode-by-default that is not declared to support plan mode | the action | plan mode supported by every action marked by default |
| RR-24 | 1 | AX-6 | PC-22 | a permission rule naming an undeclared role, action, status or stage (including a rule on who may append a waiver) | the rule | declared names only |
| RR-25 | 1 | AX-6 | PC-12, PC-22, PC-23, PC-32 | an enforcement mode, an attribution requirement, or the requirement of an attachment (PC-32) that is absent or outside its closed set | the pairing, role or action concerned; for an attachment, the action and the attachment name | enforced by the base or enforced outside it; required, optional or none (for the attribution requirement and for an attachment's requirement) |
| RR-26 | 1 | AX-7 | PC-28, PC-29 | a waivable tier with no waiver rule | the tier | a waiver rule for every waivable tier |
| RR-27 | 1 | AX-7 | PC-28, PC-29 | a waiver rule declared for a tier that is not waivable (the top tier) | the waiver rule | waiver rules only for waivable tiers |
| RR-28 | 1 | AX-7 | PC-28 | a tier set with no order, or a tier that does not state whether it blocks, can be waived, or is advisory | the tier set | an ordered set, each tier with the three statements |
| RR-29 | 2 | AX-8 | DC-1 | two record types with the same key | the second type | type keys unique |
| RR-30 | 2 | AX-8 | DC-1 | a record type with no statement of how one record is identified | the type | an identity statement |
| RR-31 | 2 | AX-8 | DC-2, DC-3 | a field whose value kind is outside text, value set and reference, or that names an undeclared or empty value set | the field | a permitted value kind; a declared non-empty value set |
| RR-32 | 2 | AX-8 | DC-12 | a template or guidance text for a type that is not declared | the template | a declared type |
| RR-33 | 2 | AX-9 | DC-4, DC-5 | a reference that names no type, names something that is not a type name, names one type more than once, or names a type that is not declared (each member of its target list judged on its own) | the reference and its record type | declared types only |
| RR-34 | 2 | AX-9 | DC-5 | a record type with a reference that has no role name, or two references with the same role name | the record type | one distinct role name per reference |
| RR-35 | 2 | AX-9 | DC-4, DC-5 | a reference with no cardinality, or one outside exactly one, at least one and any | the reference | one of the three cardinalities |
| RR-36 | 2 | AX-10 | DC-6 | an edge type whose end pair names an undeclared type | the edge type | declared types at both ends |
| RR-37 | 2 | AX-10 | DC-6 | an edge type with no admissible end pair | the edge type | at least one end pair |
| RR-38 | 2 | AX-10 | DC-6 | an edge type that names as its opposite an edge type not declared | the edge type | a declared edge type |
| RR-39 | 2 | AX-11 | DC-7 | a scope dimension or member used by a record type or a constraint's reach and not declared | the use | declared dimensions and members; with none declared, one implicit scope |
| RR-40 | 2 | AX-11 | DC-8 | a shareable type whose identity fields are not fields of the type, or that is shareable while no scope dimension is declared | the type | identity fields that the type has, and a declared dimension |
| RR-41 | 2 | AX-12 | DC-10 | a constraint of a kind outside the closed set of the base, unless the kind is one of the closed set of declared exceptions (`written-form`, `configuration`, `exception`) and the declaration records it as an exception with its reason, and the constraint states a reason of its own (`Constraint.reason`, not blank; the outcome prints it against the rule); an exception recorded for any other kind, or with no reason, and a constraint of an exception kind with no reason of its own, are refused too (the declared exceptions, built in WP5c-U10; WP5e-F1 mapped 0 of 11, none being exactly a kind of DC-10 or DC-11, so the exceptions stand as declared: SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW and SCAT-STATEMENT under `written-form`, SCAT-MODE-CONFIG, SCAT-CAP-CONFIG and SCAT-OLD-SHAPE under `configuration`, SCAT-BROADER, SCAT-CAP and SCAT-NARRATIVE-PARTS under `exception`; DC-10 stays unchanged, and a kind is added when a second pairing declares a rule the same kind would cover; `docs/rule-form/declared-exceptions-mapping.md`) | the constraint, or the exception | a kind of DC-10, or a kind of the declared exceptions recorded as an exception with its reason, and for the constraint a reason of its own |
| RR-42 | 2 | AX-12 | DC-9, DC-11 | a constraint or completeness rule with no tier | the constraint | a tier |
| RR-43 | 2 | AX-12 | DC-9 | a constraint with no sense, or a sense outside hard and soft | the constraint | hard or soft |
| RR-44 | 2 | AX-12 | DC-9, DC-10 | a constraint naming a type, field or edge type that is not declared | the constraint | declared names only |
| RR-45 | 2 | AX-13 | DC-11 | a completeness rule naming a type that is not declared | the rule | declared types only |
| RR-46 | 2 | AX-13 | DC-11 | a completeness rule whose family is outside reference resolution, connectivity and coverage | the rule | one of the three families |
| RR-47 | 2 | AX-14 | DC-13 | a domain declaration of a stage, a status set, an initial status, a status-bearing type, a signature, a role, a permission or a decider | the declaration | none of these in the domain ontology |
| RR-48 | 3 | AX-15 | PC-3, PC-35 | a status-bearing type that, read through the name map, the domain ontology does not declare; when the name has no entry in the map, the found part reads `unresolved name X (no mapping)` | the process declaration of the type | every status-bearing type a declared domain type, as written or through the name map |
| RR-49 | 3 | AX-15 | PC-2 | a field listed as process state that is not a field of its record type in the domain | the listing | a field the domain type has |
| RR-50 | 3 | AX-16 | PC-13 | a declared action that changes a record and has no operation on the domain side | the action | one domain operation per such action |
| RR-51 | 3 | AX-17 | PC-11, PC-17, PC-18, PC-35 | a guard or reader function that names a domain check that, read through the name map, does not exist; when the name has no entry in the map, the found part reads `unresolved name X (no mapping)` | the guard or reader | a domain check the domain ontology offers, as named or through the name map |
| RR-52 | 3 | AX-17 | PC-18 | a guard that asks something outside the four questions the contract permits, or that writes | the guard | only the permitted questions, read only |
| RR-53 | 3 | AX-17 | PC-19, CC-5 | a guard that asks for evaluation under a status not in the type's set | the guard | a member of the set |
| RR-54 | 3 | AX-18 | DC-9, PC-28, PC-35 | a domain constraint or completeness rule whose tier is not a tier of the process side, as named or as the target of the name map's tier part; when no process tier reaches it, the found part reads `unresolved name X (no mapping)` | the constraint | a tier of the process side, as named or through the name map |
| RR-55 | 3 | AX-18 | DC-9, PC-28, CC-10, PC-35 | a hard constraint that carries a tier declared waivable or advisory, the process side's tier found through the name map (recommended default, for the ACE) | the constraint | a tier declared blocking and not waivable |
| RR-56 | 3 | AX-19 | CC-2 | two coupling constraints with the same id | the second declaration | ids unique |
| RR-57 | 3 | AX-19 | CC-2, CC-9 | a coupling constraint whose domain constraint or derived value is not declared | the coupling constraint | a declared domain constraint or derived value |
| RR-58 | 3 | AX-19 | CC-2, CC-9 | a coupling constraint that reads the status of a type that is not status-bearing | the coupling constraint | a status-bearing type |
| RR-59 | 3 | AX-19 | CC-3, CC-4, CC-9 | a coupling constraint that names a status (threshold or rung) not in the type's set | the coupling constraint | members of the set |
| RR-60 | 3 | AX-19 | CC-4, CC-6, CC-9 | a rung or an aggregation that names a tier the process ontology does not declare | the coupling constraint | a declared tier |
| RR-61 | 3 | AX-19 | CC-9, CC-10, CC-11 | a coupling constraint whose kind is outside threshold, ladder and derived aggregate | the coupling constraint | one of the three kinds |
| RR-62 | 3 | AX-19 | CC-2, CC-9 | a coupling constraint whose direction is not process state to domain | the coupling constraint | direction X_P to X_D |
| RR-63 | 3 | AX-19 | CC-2, CC-9 | a coupling constraint with no stated reason | the coupling constraint | a reason |
| RR-64 | 3 | AX-19 | CC-8, CC-9 | a ladder rung whose tier is stricter than the constraint's own tier | the rung | a tier no stricter than the own tier |
| RR-65 | 3 | AX-19 | CC-8, CC-9 | two rungs of one ladder at the same status | the ladder | one rung per status |
| RR-66 | 3 | AX-19 | CC-8, CC-9 | a silent rung at a status at or above the declared threshold | the ladder | no silent rung at or above the threshold |
| RR-67 | 3 | AX-19 | CC-6, CC-9 | a derived value that an action also writes | the derived value and the action | a read-only derived value |
| RR-68 | 3 | AX-19 | CC-4, DC-9, PC-28 | a ladder on a hard constraint with a rung that names a tier other than the constraint's own or silent (recommended default, for the ACE) | the rung | rungs of the own tier or silent only |
| RR-69 | 3 | AX-20 | PC-13, PC-15 | an exemption whose action is declared to change a status or a stage, so that it cannot keep the status | the exemption | an action declared to change a record only |
| RR-70 | 3 | AX-20 | PC-6, PC-8, PC-13 | an action declared to change a status or a stage with no declared status change or transition behind it | the action | a declared change for every such action |
| RR-71 | 3 | AX-19 | CC-2, CC-8, CC-9 | a second law of the same kind declared on one domain constraint (or derived value) under another id, or a threshold and a ladder on one domain constraint that read the status of different types | the second coupling constraint | one law of each kind per domain constraint, all reading the status of one type |
| RR-72 | 1 | AX-7 | PC-28 | a second tier declared under a name already used by a tier of the set | the second tier | tier names unique |
| RR-73 | 3 | AX-17 | PC-11, PC-17 | a transition or a status change that names a guard function the pairing does not supply | the transition or status change | a guard function the pairing supplies, by that name |
| RR-74 | 1 | AX-2 | PC-7, PC-12, PC-13 | two roles, two stages or two actions declared under one name | the second declaration | role, stage and action names each declared once |
| RR-75 | 3 | AX-17 | PC-11, PC-17 | two guard or reader functions supplied under one name | the second guard or reader | guard and reader names unique |
| RR-76 | 1 | AX-21 | PC-13, PC-32 | an attachment name declared twice on one action | the second declaration, by action and attachment name | each attachment named once per action |
| RR-77 | 1 | AX-21 | PC-21, PC-26, PC-32 | an attachment of kind attestation declared as one that a machine role may supply (not declared as supplied by a person role only) | the attachment and its action | an attestation attachment supplied by a person role only |
| RR-78 | 2 | AX-12 | DC-15 | a rule (a constraint or a completeness rule) with a malformed locality: a number of hops on a record rule, a neighbourhood with no number of hops or with fewer than one, a global with no reason, or a locality outside record, neighbourhood and global; the number of hops is written in ASCII digits only (a rule with no locality declared is read as global and raises nothing). It is refused when the declaration is read, at registry load, before check 2 judges the declarations, which are well formed by then | the rule and the key `locality`, as the refusal of the load names them | a locality that is record, or neighbourhood with a whole number of hops of at least one, or global with its reason |
| RR-79 | 2 | AX-12 | DC-9, DC-11, DC-16 | two constraints, two completeness rules, or a constraint and a completeness rule declared under one id | the second declaration | rule ids unique, so that a refusal or a finding names one rule |
| RR-80 | 1 | AX-22 | PC-33 | a required key of the when-and-why attributes that is neither answered with at least one citation nor declared silent with a reason (absent, answered with no citation, or silent with no reason) | the attributes and the key | each of the four required keys answered with at least one citation, or declared silent with its reason |
| RR-81 | 1 | AX-22 | PC-33, PC-28, PC-29 | a citation of an attribute whose kind is outside the closed set (a kind that is neither exactly a str nor a member of the set is outside it, and is shown without any method of it run), or whose names pick out no declaration (a tier or waiver rule is looked for among those the process entry carries, every other kind in the process ontology) | the attribute key and the citation | a citation of a kind of the set that names a declaration |
| RR-82 | 3 | AX-15 | PC-13, PC-35 | a record type an action may write that, read through the name map, the domain ontology does not declare; when the name has no entry in the map, the found part reads `unresolved name X (no mapping)` | the action and the written type | every written type a declared domain type, as written or through the name map |
| RR-83 | 3 | AX-15 | PC-35 | an entry of the name map whose target is no name of its kind on the domain side (a record type the domain declares, a check it offers, a tier one of its rules carries), or one of whose ends is no name at all (anything that is not exactly a str: a number, bytes, None, a list, a tuple, a subclass of str, a member of an enumeration, or a value of the author's own kind), or two process tiers mapped to one domain tier | the name map, by part and source name | every target a name of its kind on the domain side; one process tier per domain tier |
| RR-84 | 1 | AX-5 | PC-13 | an action whose effect changes a record or a status and that lists no record type it may write (WP5f's R2) | the action | at least one record type listed for every action that changes a record or a status; none needed for one that only reads or only appends process records |
| RR-85 | 1 | AX-7 | PC-28, PC-29 | a waiver rule whose action is not a declared action, whose justification or expiry names an attachment its action does not declare, whose justification attachment is not required or does not land in X_P, that omits the parameter naming the constraint or the one naming the record, or that is a second waiver rule at a tier that already has one | the waiver rule, by its tier | a declared action, attachments of it (the justification required and landing), and both parameter names, and one waiver rule for each waivable tier |
| RR-86 | 2 | AX-12 | DC-9 | a constraint of the kind reference resolves whose key `existence` has a value other than `elsewhere`, an empty value included. It is refused when the declaration is read, at registry load, before check 2 judges the declarations | the rule and the key `existence`, as the refusal of the load names them | `elsewhere`, or the key left out (the constraint then reports a value that reaches no record and one that reaches a record of the wrong type, DC-4) |
| RR-87 | 2 | AX-12 | DC-9, DC-10, DC-11 | a rule of a kind other than reference resolves (a constraint of another kind, or a completeness rule) that declares the key `existence`. It is refused when the declaration is read, at registry load | the rule and the key `existence`, as the refusal of the load names them | the key on a constraint of the kind reference resolves only |
| RR-88 | 2 | AX-12 | DC-9, DC-11 | a constraint declaring `existence = elsewhere` with a type and a field of it that no completeness rule of reference resolution covers (one that lists no fields covers every reference field of its types), so that a value reaching no record would be reported by no rule; each type and field not covered is refused, in order. It is refused when the declaration is read, at registry load | the rule and the key `existence`, as the refusal of the load names them | a completeness rule of reference resolution over each of the constraint's types and fields, or the key left out |
| RR-89 | 3 | AX-15 | PC-35 | an entry of the name map, in any of its three parts, whose target is itself the source of an entry that sends it elsewhere (a name that is both a key and the target of a different key: a chain, or a cycle), so that reading a name through the map twice would differ from reading it once; an entry onto itself, an entry onto a name that maps to itself and several names onto one target are idempotent | the name map, by part and source name | an idempotent name map: no target of an entry is the source of an entry that sends it elsewhere |
| RR-90 | 1 | AX-4 | PC-3 | a status field name that is not a text of 1 to 128 printable characters, is blank, or is a key the base reserves for a record (`type`, `scopes`); a type given two different status field names by two of its status sets; or a status set with no type that gives a name other than the default | the status set, by its types | a status field name that is a text of 1 to 128 printable characters, not blank, not a reserved key, the same in every status set of a type, and only the default for a set with no type |

**Readers.** The reader functions a pairing supplies reach check 1 as a bare list of names (RR-10 asks only that each detect predicate names one of them), not as declarations, so `RR-75` is judged on the guards and readers the pair declares and not on that list: a name repeated in it is one name stated twice and picks out one function, so nothing is ambiguous and no reason is raised.

**The kind of a declared name.** A declared name, and every name in a collection or mapping of names (a mapping's keys and the names among its values included), is exactly a str (not a subclass of str, not a member of an enumeration, not a number, bytes, None or a collection); one that is not is refused with the reason of the position it stands in (RR-1 to RR-84 as each position's own reason, RR-81 for a citation's kind, RR-83 for an end of a name-map entry), whose found part names the declaration, the position and the value as `byoo.shown` shows it, and no method of the value is run; and that check reports no other reason for those declarations until it is corrected (the ends of a name-map entry excepted: check 3 judges them, as RR-83, with the other reasons of the map). A closed-set field (a role's kind, a predicate's kind, a direction, an effect, an attribution, a requirement, an enforcement mode) takes exactly a str or a member of its enumeration. A constraint's reach, and every pair of names, is exactly two names (the member of a reach may be none); what a domain ontology must leave empty is read by its kind: stages, signatures, roles, deciders and a type's status values are collections of names, permissions a collection, and a type's initial status a name or none. No reason id is added.

**The kind of a declaration.** An entry of a collection of declarations (a role, a transition, an action, a tier, a type, a field, a constraint, a guard, an ask, a coupling and the like) is a declaration of the kind the collection holds (a subclass of it is one), and so is each part of a pairing; one that is not is refused with the reason of its place, `entry <k> of <collection>: <shown value>, which is not <a kind of declaration>`, required `<a kind of declaration>`, and that check reports no other reason for those declarations until it is corrected (the ends of a name-map entry excepted: check 3 judges them, as RR-83, with the other reasons of the map).

**Reasons added by WP6b-1** (OD2 (a), `work-packages/WP6b-1-decisions.md` 02:29, and its addition at 02:57; each *added 2026-12-22*): RR-80 and RR-81 (mission R-13, R-N23), RR-82 (N-12), RR-83 (OD-A0-1 (a), R-N8), RR-84 (WP5f's R2) and RR-85 (the waiver amendment); RR-48, RR-51, RR-54 and RR-55 are *amended 2026-12-22* to read through the name map (OD-A0-1 (a)). The tests are planned in WP6b-1's units: `tests/assembly/test_attributes.py` (RR-80, RR-81), `tests/assembly/test_written_types.py` (RR-82 to RR-84, and the four read through the map), both unit A5; `tests/tiers/test_waiver_step.py` (RR-85), unit A6. RR-86 to RR-88 (the key `existence` of DC-9; the ACE's ruling, option (b), on unit A11: a fault reported twice is a defect) are *added 2026-12-22*, tested in `tests/domain/test_reference_existence_key.py` (A11). RR-89 (a name map that is not idempotent, so that the step's comparison of mapped images is well defined: the ACE's ruling N-b, `work-packages/WP6b-1-decisions.md` 22 Dec 08:00, and its number at 13:43) is *added 2026-12-22*, tested in `tests/assembly/test_name_map_idempotent.py` (A6c); the second waiver rule at one tier, which RR-85's code has refused since A6b, is *stated in RR-85 2026-12-22* (A6c). RR-90 (the status field name of PC-3; the ACE's ruling at `work-packages/WP6b-1-decisions.md` 18:32 (977de44d), option (a)) is *added 2026-12-22*, tested in `tests/step/test_status_field.py` (A8).

A rejection is rendered as: `RR-n: found <Found>; at <check, ontology, Where>; required <Required>.` The words in angle brackets are filled from the declaration. A test that wants to name a reason uses the code, not the wording.

**The kind of a flag, a label and a text.** A flag a declaration holds (whether an action supports plan mode or is one by default, whether an attachment lands, is for a person only or attests, whether an admissibility entry admits, whether a permission rule allows, whether an attribute is silent, whether a type is shareable or status-bearing, whether a guard writes, and a tier's three statements) is exactly a `bool`: a text such as `false`, a number, a list, or none where a flag is required is refused with one bounded reason at its place and no method of it runs; a tier that says nothing is refused by RR-28 as before. A label (the name and the version an ontology states) and a text (the reason of a rule, the answer of an attribute, an identity statement, a template or guidance text) is exactly a `str`, or none where it may be none; any other kind is refused with one bounded reason at its place, and the length of a text is not judged. A set or a frozenset given as the container of a collection that allows tuples and lists only (the roles, the transitions, the waiver rules, a field's scopes) is refused by its kind, `which is not a tuple or a list`, and is not read as a collection: its members are not judged.

**The kind of what is handed in by hand.** A value handed by hand to `Facts` or to its `StatusSet`, `TierSet` or `OwnConstraint` that is not what its field says is a bounded reason at its place, and no method of it runs. That covers a name that is not exactly a str, a collection that is not a tuple or a list (a set or frozenset also for `derived`), a declaration of another kind, and a flag of `Tier` that is not exactly a bool. A `byoo.tiers.TierSet` takes any iterable of tiers, read once, and each entry must be a Tier named by exactly a str.

**The kind of what an engine is handed by hand.** `Permissions`, `StatusGate`, `StageEngine`, `Admissibility` and `Step` take what they took before the kinds were judged, a process ontology or anything that carries the fields read of one (a `types.SimpleNamespace`, a `Mock` of the class), and a `Step` takes the same of its scope declaration, waiver route, operations and record names; what they cannot read is a bounded reason at the place it is read, a `ValueError` of one line (`the process ontology: <the value shown>, which is not a ProcessOntology`) that is also an `AttributeError` and a `TypeError`, so that whatever caught the error raised there before catches it, and the value itself is never shown, only what `byoo.shown` makes of it.

A name of a str kind (a `str`, a subclass of `str`, a member of a str enumeration) is read as its plain characters by every engine, and whatever its methods do, they do not run; a role, an action or an actor of no str kind is refused with `DECLARATION_UNMET` wherever an engine reads one, and a stage, a status left or a status of no str kind is no name and is read as an undeclared one.

`Permissions.check` reads a stage, and a status left, of no str kind as an undeclared one (only a rule for any stage or status matches it), and of an action that no declaration names it returns `Permitted`, as it did.

`Permissions.require_actor` judges the actor only where the action requires one: `sign` refuses an actor of no str kind with `DECLARATION_UNMET` (a none or an empty actor is `ACTOR_MISSING`), and `act` and `peek`, which require none, return `None` for an actor of no str kind.

`Admissibility.check` of an action of no str kind, or of one that no declaration names, is `NOT_ADMISSIBLE`, `always_open` of it is `False` and `stages_admitting` is `()`, and a stage of no str kind is read as an undeclared one.

`StatusGate.decide` reads a current status of no str kind as the move no status change declares (`UNDECLARED_MOVE`).

`StageEngine.exits` of a stage of no str kind is `()`, `resolve_move` and `move` answer a stage to move to of no str kind with `UNDECLARED_MOVE` and the cause `not-a-stage`, `move` and `check_decider` refuse a role of no str kind (a none role is the port's acting role there), and `advise` and `check_decider` handed what is no `Transition` give the bounded reason of the field read of it (`check_decider` as a refusal).

The attachments supplied to `check_attachments` and `pending_attachments` are any object that has `items` (a mapping, a proxy, a `Mock`), and one that has none is `DECLARATION_UNMET` there and a bounded reason from `pending_attachments`.

`check_writes` takes a name map that is none or any object that has `get`, and record types written that are anything that iterates (a list, a tuple, a set, a dict's keys, an iterator, a generator, an object with only `__iter__` or only `__getitem__`) except a `str`, `bytes` or `bytearray`, read once and whole; a key or an element of no str kind names nothing the action declares and is never compared, what does not iterate (an `__iter__` set to none included) is `DECLARATION_UNMET`, and `check_trial_supported` reads the action as every engine reads a name.

A `Step` takes operations and record names that are none or anything `dict` takes (a mapping, an object with `keys` and `__getitem__`, pairs), no text, and what `dict` cannot read is a bounded reason of one line that is both a `ValueError` and a `TypeError`, while an author's own iterator that raises raises its own error.

A scope declaration or a waiver route given to a `Step` that lacks a method read of it (`restriction`, `refuse`; `rules_for`, `check`) is accepted when the step is made and is that bounded reason where the method is read, when a request lands.

`Step.trial` and `Step.land` handed a request that is no `Request`, or a trial that is no `Trial` (none is allowed), refuse it with `DECLARATION_UNMET`, and a `Request` refuses a str subclass that is not a member of a str enumeration in its action, role or actor (`pass the plain value`), because a subclass can carry what a `str` cannot hold, unlike the engines above, which read it as its plain characters.

A `ConcreteTool` is built of what it is given as before, a `Pairing` or anything that carries `process`, `domain`, `tiers` and `pair`, and reads it where it is used: a pairing that lacks what is read is the bounded reason (`the pairing: <the value shown>, which is not a Pairing`), and a part that lacks what is read of it is the reason of the engine that reads it.

`check_attachments`, `check_trial_supported`, `check_writes` and `require_actor` still raise a `KeyError` for an undeclared action named by a str, and what a port, a registry of guards or detections, a clock, a judge or any collaborator does with a value of its own kind is the author's, is called as it is, and is not judged here.

**Reasons marked "recommended default, for the ACE".** `RR-55` and `RR-68` settle the open point of DC-9 (open point 3) and the matching note of CC-4: whether a hard constraint may carry a tier that can be waived, and whether a ladder may lower it. They are decided here as follows, and flagged for the ACE to confirm. Reasoning: a hard constraint bounds X, and a state that violates it is outside X (glossary). A waiver is a filter on what is reported and leaves the state where it is; it cannot move a state outside the bound into it (`CC-10`, `PC-29`). A waivable tier on a hard constraint would let a waiver hide a violation of the bound while the state stays outside X, which contradicts that reading, so it is refused (RR-55). A ladder that lowers a hard constraint to a flag at some status does the same by the other route, so a ladder on a hard constraint may be silent at the statuses where the constraint does not yet apply and carries the constraint's own tier elsewhere, and a rung that names another tier is refused (RR-68). A threshold (`CC-3`) is the same delay and needs no rule. A soft constraint is not restricted: it may carry any declared tier, a blocking one included, and any ladder `CC-8` allows. The reverse restriction (a soft constraint may not carry a blocking tier) is not adopted: errors can stand on a record in SCAT (the guard of PC-17 exists to stop one status move while they do), so a graded severity that blocks a move is not the same as a bound on X, and the restriction could reject SCAT's own pairing. If the ACE reads hard and blocking as one thing, `RR-55` strengthens to both directions and a pairing declares such rules hard or soft accordingly.

## The broken instances

Each instance is described in words: no file, no format. WP5 writes each as a test (mission R-3) and asserts that assembly rejects it with the reason named and with no other reason. Names are neutral on purpose (`R-15`). Where an instance is described as two cases of one reason, either alone triggers it.

| ID | Triggers | Check | Name | Description |
|---|---|---|---|---|
| BI-1 | RR-1 | 1 | transition into an undeclared stage | A process ontology with stages A and B and one transition from A to a stage C that is not in the stage set. The reason is that the move would leave the declared stage set, so the image of the action would not lie in X_P. |
| BI-2 | RR-2 | 1 | repeated transition id | Stages A and B, a start transition from the unrecorded stage to A, and two further transitions both named t1, one from A to B and one from B to A. Ids are how a refusal names a move, so the second must be rejected. |
| BI-3 | RR-3 | 1 | orphan stage | Stages A, B and C with transitions unrecorded to A and A to B, and none leading into C. C can never be entered. |
| BI-4 | RR-4 | 1 | transitions without stages | A process ontology with an empty stage set and one transition declared. A transition needs stages to move between. Only RR-4 applies: RR-1 is raised only when the stage set is non-empty. |
| BI-5 | RR-5 | 1 | predicate kind outside the closed set | A transition from A to B whose predicate kind is declared as automatic, and a second whose direction is sideways. Both values lie outside the closed sets. |
| BI-6 | RR-6 | 1 | decider role undeclared | A transition from A to B whose decider is role R9, while the declared roles are R1 (person) and M1 (machine). |
| BI-7 | RR-7 | 1 | transition without decider | A transition from A to B that states a predicate and no decider. |
| BI-8 | RR-8 | 1 | person predicate with machine decider | A transition from A to B with a person predicate, whose only decider role is M1, declared as a machine. A machine may propose and never decide a person predicate. |
| BI-9 | RR-8 | 1 | signature required, machine decider | A stage move whose action declares an attachment of kind attestation, so that a signature is required, and whose only decider role is M1, declared as a machine. The attestation attachment is declared as supplied by a person role only, so RR-77 is not raised. A machine may never attest. |
| BI-10 | RR-9 | 1 | role without kind | A role R2 listed with a name and no kind, and a role R3 whose kind is declared as hybrid. |
| BI-11 | RR-10 | 1 | detect predicate with no reader | A detect predicate on a transition names reader function r7, and the pairing supplies readers r1 and r2 only. |
| BI-12 | RR-11 | 1 | detect predicate that moves state | A transition with kind detect and the declaration that it is applied automatically when its predicate holds. A detect predicate may only advise. |
| BI-13 | RR-12 | 1 | status set with no order | A status type with values s0, s1, s2 given as a bare list and no order among them. |
| BI-14 | RR-13 | 1 | status set with no least element | A status type with values s0, s1, s2 in a total order whose named least element is s9, which is not a member. |
| BI-15 | RR-14 | 1 | status set repeating a value | A status type listing s0, s1, s1, s2. |
| BI-16 | RR-15 | 1 | initial status outside the set | A status-bearing type with set s0 < s1 < s2 and initial status s5. |
| BI-17 | RR-16 | 1 | status-bearing type with no status set | The process ontology lists type T1 as status-bearing and declares no status set for it. |
| BI-18 | RR-17 | 1 | status change to a foreign status | A declared status change on type T1 from s1 to s7, with the set s0 < s1 < s2. |
| BI-19 | RR-18 | 1 | entry for an undeclared action | An admissibility entry (action a9, stage A, status any, admit) where the declared actions are a1 and a2. |
| BI-20 | RR-19 | 1 | entry for a status outside the set | An entry (action a1, stage A, status s5, refuse) against the set s0 < s1 < s2. |
| BI-21 | RR-20 | 1 | entry for an undeclared stage | An entry (action a1, stage Q, status any, admit) where the stages are A and B. |
| BI-22 | RR-21 | 1 | exemption outside the declarations | An exemption naming action a9, which is not declared, and a second naming status s5, which is not in the set. |
| BI-23 | RR-22 | 1 | always-admissible set with a stranger | An always-admissible set that lists a1 and a name x3 that is no declared action. |
| BI-24 | RR-23 | 1 | plan-mode default without plan-mode support | Action a2 marked plan-mode-by-default and declared not to support plan mode. |
| BI-25 | RR-24 | 1 | permission rule on an undeclared role | A permission rule (role R9, action a1, allow) where the roles are R1 and M1. A second rule names status s5, outside the set. |
| BI-26 | RR-25 | 1 | enforcement mode missing | A pairing that declares permission rules and states neither that the base enforces them nor that they are enforced outside it. A second case: an action with an attachment whose requirement is absent or is not one of required, optional and none, each such attachment refused once. |
| BI-27 | RR-26 | 1 | waivable tier without waiver rule | Tiers t1 (blocks, not waivable), t2 (surfaces, waivable), t3 (advisory), and no waiver rule for t2. |
| BI-28 | RR-27 | 1 | waiver declared for the top tier | The same tiers, with a waiver rule that names t1, the blocking non-waivable tier. |
| BI-29 | RR-28 | 1 | unordered tier set | Tiers t1, t2, t3 with no order, and a tier t4 that does not say whether it blocks or can be waived. |
| BI-30 | RR-29 | 2 | repeated type key | A domain ontology that declares two record types with the key T1. |
| BI-31 | RR-30 | 2 | type with no identity | A record type T2 with fields and no statement of how one of its records is identified. |
| BI-32 | RR-31 | 2 | field with a foreign value kind | A field f1 of type T1 declared as a number, and a field f2 whose value set vs9 is not declared. |
| BI-33 | RR-32 | 2 | template for an undeclared type | A template and a guidance text for a type T7 that the domain does not declare. |
| BI-34 | RR-33 | 2 | dangling type reference | A record type T1 with a reference field whose target type is T9, which the domain ontology does not declare. |
| BI-35 | RR-34 | 2 | references without distinct roles | A record type with three references, two of them given the role name target, and one with no role name. |
| BI-36 | RR-35 | 2 | reference without cardinality | A reference field of T1 with no cardinality, and another declared as several-but-not-all. |
| BI-37 | RR-36 | 2 | edge end outside the types | An edge type e1 whose admissible pair is (T1, T9), T9 undeclared. |
| BI-38 | RR-37 | 2 | edge type without ends | An edge type e2 with a name and readings and no end pair. |
| BI-39 | RR-38 | 2 | opposite edge undeclared | An edge type e1 that opposes edge type e8, which is not declared. |
| BI-40 | RR-39 | 2 | scope used and not declared | A constraint whose reach is member m9 of a scope dimension D1, while no scope dimension is declared. A second case: a record type uses a dimension D2 that is not declared. |
| BI-41 | RR-40 | 2 | shared identity with a missing field | A type T1 marked shareable between scopes with identity fields f1 and f9, where T1 has no field f9. |
| BI-42 | RR-41 | 2 | constraint of unknown kind | A constraint of the kind sum-equals on field f1. The closed set of kinds does not contain it. |
| BI-43 | RR-42 | 2 | constraint with no tier | A field-presence constraint on f1 of T1 stating its sense and no tier. A completeness rule with no tier is a second instance. |
| BI-44 | RR-43 | 2 | constraint with no sense | A constraint of the kind value-in-set with a tier and no statement of hard or soft. |
| BI-45 | RR-44 | 2 | constraint on an undeclared field | A field-presence constraint on field f9 of T1, which has no such field. |
| BI-46 | RR-45 | 2 | completeness rule on an undeclared type | A coverage rule that every record of type T9 must have at least one related record of type T1, and T9 is undeclared. |
| BI-47 | RR-46 | 2 | completeness family outside the three | A completeness rule of the family balance, outside reference resolution, connectivity and coverage. |
| BI-48 | RR-47 | 2 | domain declares a status | A domain ontology whose type T1 carries a status value set s0, s1, s2 declared as the status of the record, with an initial value and the statement that T1 is status-bearing. |
| BI-49 | RR-47 | 2 | domain declares a role | A domain ontology that lists a role R1 with permission to edit records of T1. |
| BI-50 | RR-48 | 3 | status-bearing type the domain lacks | A process ontology that lists T5 as status-bearing, paired with a domain ontology that has types T1 and T2 only. |
| BI-51 | RR-49 | 3 | process-state field the type lacks | A process ontology that lists field status of type T1 as process state, and T1 in the domain has no field status. |
| BI-52 | RR-50 | 3 | action without an operation | A declared action a3 that changes a record of T1, paired with a domain that supplies operations for a1 and a2 only. |
| BI-53 | RR-51 | 3 | guard on a check that does not exist | A guard on the move to s2 that asks for the findings of the check c9, and the domain offers checks c1 and c2. |
| BI-54 | RR-52 | 3 | guard that asks a forbidden question | A guard that rewrites the record it is asked to judge, which is a write, where a guard may only read. |
| BI-55 | RR-53 | 3 | guard under a foreign status | A guard that asks for check c1 evaluated as if the record had status s7, and s7 is not in the set. |
| BI-56 | RR-54 | 3 | constraint tier the process does not declare | A pair in which the domain constraint has tier t9, and the process ontology declares t1, t2 and t3. |
| BI-57 | RR-55 | 3 | hard constraint with a waivable tier | A constraint declared hard with tier t2, which the process ontology declares waivable. A waiver of it would excuse a state outside X. |
| BI-58 | RR-56 | 3 | two couplings with one id | Two coupling constraints named k1. |
| BI-59 | RR-57 | 3 | coupling on an undeclared constraint | A coupling constraint (kind threshold) whose domain constraint is c9, which the domain does not declare. |
| BI-60 | RR-58 | 3 | coupling on a type without status | A coupling constraint reading the status of type T2, which the process ontology does not list as status-bearing. |
| BI-61 | RR-59 | 3 | coupling names a status not in the set | A coupling constraint of kind threshold on the presence of field f1, with threshold s7, against the set s0 < s1 < s2. |
| BI-62 | RR-60 | 3 | rung with an undeclared tier | A ladder whose rung at s1 names tier t5, and the process declares t1, t2, t3. |
| BI-63 | RR-61 | 3 | coupling kind outside the closed set | A coupling constraint declared to lower the severity of a finding because a waiver exists. The kind is outside the three, and a waiver is not a coupling. |
| BI-64 | RR-62 | 3 | coupling in the wrong direction | A coupling constraint declared to let a domain check set a status, direction domain to process. |
| BI-65 | RR-63 | 3 | coupling with no reason | A threshold coupling with all its parts and no stated reason. |
| BI-66 | RR-64 | 3 | rung stricter than the own tier | A constraint with own tier t2 and a ladder whose rung at s2 names t1, which is stricter. |
| BI-67 | RR-65 | 3 | two rungs at one status | A ladder with two rungs at s1, one silent and one t3. |
| BI-68 | RR-66 | 3 | silent rung above the threshold | A threshold s1 and a ladder with a silent rung at s2. The threshold says a finding exists at s2 and the ladder says none. |
| BI-69 | RR-67 | 3 | derived value written by an action | A derived value of an item, the least advanced status of its asserting records, with an action a1 declared to set it. |
| BI-70 | RR-68 | 3 | ladder that lowers a hard constraint | A constraint declared hard with tier t1 and a ladder with a rung at s0 that names t3, advisory. |
| BI-71 | RR-69 | 3 | exemption on a status-changing action | An exemption that names action a4, declared to change the status of a record, as one that keeps the status. |
| BI-72 | RR-70 | 3 | status change with nothing behind it | An action a5 declared to change the status of T1 records, and no declared status change of T1. |
| BI-73 | RR-71 | 3 | second law of one kind on a constraint | Two coupling constraints k1 and k2, both of kind threshold on the domain constraint c1, at s1 and at s2: a second law of the same kind under a different id. A second case: a threshold on c1 that reads the status of type T1 and a ladder on c1 that reads the status of type T3, both status-bearing. Each case alone triggers it. |
| BI-74 | RR-72 | 1 | two tiers with one name | Tiers t1, t2, t3 and a fourth tier also named t3. A finding names its tier by name, so the name must pick out one. |
| BI-75 | RR-73 | 3 | guard that nobody supplies | A status change from s1 to s2 whose guard is g9, while the pairing supplies the guard g1 only. A second case: a stage transition naming g9. Each case alone triggers it. |
| BI-76 | RR-60 | 3 | aggregation with an undeclared tier | A derived value d1 of an item with an aggregation (CC-6) that names tier t5, and the process declares t1, t2, t3. It is the aggregation half of RR-60; BI-62 is the rung half. Test: `test_rr60_an_aggregation_with_an_undeclared_tier` in `tests/assembly/test_check3.py`, which also shows the same aggregation naming t3 accepted. |
| BI-77 | RR-74 | 1 | a role, a stage or an action named twice | Roles R1, M1 and a third role also named R1; or stages A, B and a third also named A; or actions a1, a2, a3 and a fourth also named a1. Each case alone triggers it: a decider, a transition end or an admissibility entry that names R1, A or a1 would not pick out one declaration. Test: `test_rr_74_BI_77_*` in `tests/assembly/test_compose.py`. |
| BI-78 | RR-75 | 3 | a guard supplied twice | A pairing that supplies the guard g1 and a reader also named g1. A transition that names g1 would not pick out one function. Test: `test_rr_75_BI_78_*` in `tests/assembly/test_compose.py`. |
| BI-79 | RR-76 | 1 | an attachment named twice on one action | Action a1 declares an attachment n1, required, and a second attachment also named n1, optional. A refusal or a landing record that names n1 would not pick out one attachment. The same name n1 declared once on action a1 and once on action a2 is not a repeat: names are per action. Every other declaration is well formed. |
| BI-80 | RR-77 | 1 | an attestation that a machine may supply | Action a1 makes a move whose decider is the person role R1, and declares an attachment n2 of kind attestation, stated as one that the machine role M1 may supply (not as supplied by a person role only). Only a person may attest. The decider is a person, so RR-8 is not raised. |
| BI-81 | RR-78 | 2 | a malformed locality, refused when the declaration is read (registry load) | A constraint c1 declared with locality record and a reach of two hops; a second constraint c2 declared as neighbourhood with no number of hops; a third, c3, declared global with no reason; a fourth, c4, declared with a locality named regional, outside record, neighbourhood and global. Each case alone triggers it. A fifth constraint with no locality declared is accepted and read as global. Each is refused at the layer where the declaration is read, the refusal naming the rule and the key `locality`; none reaches check 2. |
| BI-82 | RR-79 | 2 | a rule id used twice | Two constraints both named c1, one a field-presence constraint on f1 of T1 and one a value-in-set constraint on f2 of T1. A hard finding that names c1 would not say which rule it comes from. A completeness rule also named c1 is a second case, and either alone triggers it. Every other declaration is well formed. |
| BI-83 | RR-80 | 1 | an attribute key neither answered nor declared silent | A process ontology whose attributes answer who acts, what a decision must carry and what is signed, each citing role R1, and that states nothing for how deep review goes. A second case: that key answered in words with no citation. A third: that key declared silent with no reason. Each case alone triggers it; the same key declared silent with a reason is accepted. Test (planned, A5): `tests/assembly/test_attributes.py`. |
| BI-84 | RR-81 | 1 | a citation that names nothing | Attributes whose answer to who acts cites role R9, while the roles are R1 and M1. A second case: an answer citing tier t9 while the process entry carries tiers t1, t2 and t3. A third: a citation of the kind colour, outside the set. Each case alone triggers it. A citation of the waiver rule of t2, which the process entry carries, is accepted. Test (planned, A5): `tests/assembly/test_attributes.py`. |
| BI-85 | RR-82 | 3 | a written type the domain lacks | Action a1 changes a record and lists the written type T5; the domain declares T1 and T2, and the name map has no entry for T5, so the refusal reads unresolved name T5 (no mapping). The same pair with the map's record-type part sending T5 to T1 is accepted. Test (planned, A5): `tests/assembly/test_written_types.py`. |
| BI-86 | RR-83 | 3 | a name map entry with no target | A name map whose record-type part sends T5 to T9, while the domain declares T1 and T2. A second case: a check part sending c5 to c9, while the domain offers c1 and c2. A third: a tier part sending both t1 and t2 to the domain tier u1. Each case alone triggers it. Test (planned, A5): `tests/assembly/test_written_types.py`. |
| BI-87 | RR-84 | 1 | a writing action with no written types | Action a1 is declared to change a record and lists no record type it may write. A second case: action a2 changes a status and lists none. Each case alone triggers it. An action a3 that only appends process records and lists none is accepted, and so is a reading action that lists none. Test (planned, A5): `tests/assembly/test_written_types.py`. |
| BI-88 | RR-85 | 1 | a waiver rule that does not resolve | Tiers t1, t2, t3 with t2 waivable and a waiver rule for t2 whose waive action is a9, which is not declared. A second case: the rule's action is a1, declared, and its justification names attachment n9, which a1 does not declare. A third: the justification attachment is optional. A fourth: the rule names no parameter for the record. A fifth: two waiver rules for t2. Each case alone triggers it. Test (planned, A6): `tests/tiers/test_waiver_step.py`. |
| BI-89 | RR-33 | 2 | a reference that names no type | A record type T1 with a reference field r whose target list is empty: it names no type at all. Every other declaration is well formed; the same field with the target list (T2) is accepted. Test: `tests/assembly/test_check2_target_list.py`. |
| BI-90 | RR-33 | 2 | a target that is not a type name | A record type T1 with a reference field r whose target list is (T2, 3): its second member is a number, not the key of a type. The refusal names the member 3. Test: `tests/assembly/test_check2_target_list.py`. |
| BI-91 | RR-33 | 2 | a type named twice in one target list | A record type T1 with a reference field r whose target list is (T2, T3, T2). The refusal names T2 and says it is named more than once. Test: `tests/assembly/test_check2_target_list.py`. |
| BI-92 | RR-33 | 2 | an undeclared type among declared ones | A record type T1 with a reference field r whose target list is (T2, T9), where T2 is declared and T9 is not. The refusal names T9 with the same words as for a single undeclared target (BI-34); with (T8, T2, T9) each undeclared member is refused in order. Test: `tests/assembly/test_check2_target_list.py`. |
| BI-93 | RR-33 | 2 | two target statements with no order, refused when the declaration is read | A domain ontology file in which the reference field r states its target type twice, once as T2 and once as T3, as two values rather than one ordered list. Two values carry no order, so no target list can be read; the loader refuses the field when it reads the ontology, naming the field and the key `targetType`, and the declaration never reaches check 2. The same field stating the list (T2, T3) is accepted. Test: `tests/domain/test_reference_target_list.py`. |
| BI-94 | RR-86 | 2 | a key `existence` with a value other than `elsewhere`, refused when the declaration is read | A record type T1 with a reference field r targeting T2; a completeness rule k1 of reference resolution over T1 and r, and a constraint c1 of the kind reference resolves over T1 and r declaring `existence = here`. Second cases: the value empty, `Elsewhere`, a number, or a list. Each case alone triggers it; the refusal names c1 and the key `existence`. The same c1 with `existence = elsewhere` is accepted. Test: `tests/domain/test_reference_existence_key.py`. |
| BI-95 | RR-87 | 2 | the key `existence` on a rule of another kind | The declarations of BI-94 with k1 kept, and a constraint c2 of the kind field presence over T1 declaring `existence = elsewhere`. Second cases: the key on a constraint of the kind value in a value set, and on a completeness rule of reference resolution. Each case alone triggers it; the refusal names the rule and the key `existence`. Test: `tests/domain/test_reference_existence_key.py`. |
| BI-96 | RR-88 | 2 | existence left elsewhere and checked by no rule | A record type T1 with reference fields r and s; a constraint c1 of the kind reference resolves over T1 and r declaring `existence = elsewhere`, and no completeness rule of reference resolution. A second case: a completeness rule k1 over T1 and s only. Each case alone triggers it, naming c1, the key `existence`, T1 and r. With k1 over T1 and r, or over T1 with no fields listed, c1 is accepted; a value of r reaching no record is then one finding, of k1, and a value reaching a record of the wrong type one finding, of c1. Test: `tests/domain/test_reference_existence_key.py`. |
| BI-97 | RR-89 | 3 | a name map that is not idempotent | A name map whose record-type part sends T5 to T2 and T2 to T1, while the domain declares T1 and T2: both targets exist, and T2 read through the map is T1, so T5 read through it twice is not T5 read through it once. A second case: a check part sending k8 to c1 and c1 to c2. A third: a tier part sending t3 to u1 and u1 to t2. A fourth: a cycle, a to b and b to a. A fifth, accepted: an entry onto itself, a to a, and a to b with b to b. Each refused case alone triggers it. Test: `tests/assembly/test_name_map_idempotent.py` (A6c). |
| BI-98 | RR-90 | 1 | a status field name the base cannot read a status from | A process ontology whose status set for T1 names the status field as the empty text. Second cases: the name `type`, the name `scopes`, a name of 129 characters, a name holding a line feed, a number in place of a text; two status sets that both list T1 and name `state` and `phase`; a status set with no type that names `state`. Each case alone triggers it; the refusal names the status set by its types. The names `status` (the default), `state` and a name of 128 characters are accepted. Test: `tests/step/test_status_field.py`. |

**Each of the eight instances the scope names (R-5)** is present: a transition into an undeclared stage (BI-1), a status set with no order (BI-13), a person predicate with a machine decider (BI-8), a dangling type reference (BI-34), a constraint with no tier (BI-43), a coupling that names a status not in the set (BI-61), a status-bearing type the domain lacks (BI-50) and a waiver declared for the top tier (BI-28). Each of the three checks has several. An instance that describes two cases of one reason does so because the reason is a disjunction in the contract; each case alone triggers it and is a test of its own.

**What a broken instance must not be.** It breaks exactly one thing. Apart from the one declaration named, every instance is otherwise well formed, so that the reason it triggers is the only one reported. WP5 builds each as a copy of an accepted test pairing with one change. Every instance of check 1 is such a copy, and a start transition from the unrecorded stage to the first stage is always present in it, so that no instance raises the reason for an unreachable stage (RR-3) except the one built for it.

## What is decidable at assembly, and what is the base's check on each action

Closure (glossary) says every admissible action maps a state in X to a state in X, or is refused. Whether a given action, from a given state, lands in X depends on the content of the model and on who acts, and no declaration can settle it. So the closure of a pairing is shown in two halves, and this document draws the line between them.

**The rule of the line.** A condition is decidable at assembly when it quantifies over declarations only: names, tables, orders, tiers, laws. It is the base's check on each action when it depends on the content of the model in X_D, the current process state in X_P, or the acting identity.

**The assembly half** (what AX-1 to AX-22 establish). The base can be sure that: every state-moving declaration lands in a declared stage or status (AX-1, AX-4, AX-20); every name a table or rule uses is declared (AX-5, AX-6, AX-15 to AX-17); every constraint that bounds X is of a kind the base can check, with a tier that tells it whether a finding blocks, flags or may be waived (AX-12, AX-18); every coupling law resolves on both sides and does not contradict itself (AX-19); a person predicate can be satisfied by a person (AX-2), and so can an attestation, which only a person supplies (AX-2, AX-21); the domain holds no process (AX-14); every name the process side uses for a thing of the domain side resolves, as written or through the pairing's name map (AX-15, AX-17, AX-18); and the process ontology states its when-and-why attributes, each citing declarations that exist (AX-22). Together these say that every admissible action has a well-defined image, in terms of the declared sets, and that the base has what it needs to test the image against X.

**The per-action half** (the base, on each action, generic and with no policy). Where a reasonable reading disagrees, it is stated in the last column.

| Per-action check | What it decides | Refusal kind (PC-25) | Its assembly counterpart | Reading note |
|---|---|---|---|---|
| Admissibility | the current stage and the status of each record touched admit the action | not admissible in this stage or status (PC-14) | AX-5 | |
| Permission | the acting role may do this, in this stage or status | not permitted for this role (PC-22) | AX-6 | enforced by the base only where the pairing declares so (PC-22); otherwise the rule is recorded and the harness holds it |
| Decider | the signing role is the declared decider of the move; a machine does not decide a person predicate or an attestation | a decider is not allowed (PC-12); a machine role deciding a person predicate or an attestation (PC-10, PC-21) | AX-2 | |
| Undeclared move | the stage or status move is a listed one | an undeclared move (PC-8) | AX-1, AX-4 | |
| Guard | the guard predicate holds on the current content, if need be under a substituted status | a guard failed (PC-17) | AX-17 | evaluation reads the content, so only its names are checked at assembly |
| Waivability | a waiver is appended, through the waiver desk or as a landing of a waiver rule's action through the step, only against a waivable tier, and is not expired | not waivable (PC-29); a landing whose parameters name no finding, the action's declaration not met | AX-7 | assembly checks the rule and its parts are declared; whether this record's finding has a waivable tier is content, read by the step before the landing (PC-29, amended by WP6b-1) |
| Attribution | an actor is present where the action requires one | a required actor missing (PC-23) | AX-6 | |
| Plan mode | an action marked plan-mode-by-default is applied only by a person's act on a trial of it: applying it with no trial is refused even when a person does it, while an action not so marked may be applied at once, the step running its trial inside | a plan-mode action applied without the second act (PC-30) | AX-5 | |
| Declaration | each required attachment is present, none is undeclared, a person-only attachment is supplied by a person role, the trial writes only record types the declaration lists, and a trial is requested only of an action that supports plan mode | the action's declaration is not met: an attachment missing, undeclared or wrongly supplied (PC-32), or a record type written that the declaration does not list (PC-13), or a trial requested of an action that does not support plan mode (PC-30; a refusal of a trial or an application, not an assembly check, so no reason of the RR rows stands behind it); for an attestation supplied by a machine role, the kind of a machine role deciding a person predicate or an attestation (PC-10, PC-21) | AX-21, AX-5, AX-2 | the attachments that land in X_P land in the same apply as the action (PC-31) |
| State unchanged since the trial | an action applied on the strength of a trial lands only on the state that trial was made on | not one of the ten: the one refusal kind of the base's apply, that the state changed since the trial (PC-31; `STATE_CHANGED`), carrying what was found (the state differs from the one the trial was made on), where (the request's action and the records it names) and what is required (a state unchanged since the trial, or a new trial) | | a refusal of an application, not an assembly check, so no reason of the RR rows stands behind it; the base's own, on behalf of neither ontology; leaves the state as it was |
| State-space membership | the trial copy produced by the action is in X: no hard finding introduced (one already in the state before, by kind, id and record, does not refuse), every coupling in force judged, derived values read only | not one of the ten: the one refusal kind of the domain side, that the result is outside the state space (DC-16), carrying the introduced hard findings | AX-12, AX-18, AX-19 | atomic apply (PC-31) is the mechanism: the action lands whole or is refused, so an action never makes a state worse; the refusal is issued at the judge step, on behalf of the domain, and leaves the state as it was |

The ten refusal kinds of PC-25 are all in the first nine rows (those up to and including Declaration): not admissible, not permitted, a guard failed, a decider not allowed, not waivable, an undeclared move, a machine deciding a person predicate or attestation, a required actor missing, a plan-mode action applied without the second act, and the action's declaration not met. The kinds of the last two rows are not among them: the base's own, that the state changed since the trial (PC-31), and the domain's own, that the result is outside the state space (DC-16).

**What assembly does not promise.** An accepted pairing is not shown to keep every trajectory in X. It is shown that no action can leave X, because the base refuses any action that introduces a hard finding (DC-16), and that the declarations the base uses to judge are well formed. Whether the model a user starts from is in X is the base's membership check on that model, not assembly's. One reasonable reading holds that closure is checked entirely per action and assembly only checks form. This document takes the other: the structural part of closure belongs to assembly (AX-20 and the cross-references of check 3), so that a pairing whose declarations cannot be evaluated is rejected before it runs. The line could be drawn elsewhere on the first reading; the ACE confirms the second (flagged below).

## Advisory observations (not rejections)

The advisory tier run on the ontology itself (D-1 G-10, AC-6; the open point of the domain contract deferred to this document) is a set of observations the assembly report may add to an accepted pairing. None rejects. Each names its declaration and what would make it quiet. They are listed so that WP5 can test that they are reported and that they never turn an accepted pairing into a rejected one.

| ID | Observation | Where | Why advisory | Instance |
|---|---|---|---|---|
| AN-1 | a declared role that no rule, transition or permission uses | the role | harmless; usually a leftover | a pairing with a role R4 used nowhere |
| AN-2 | a declared tier that no constraint, rung or aggregation uses | the tier | harmless; the tier set may be shared | a tier set with t3 and no constraint at t3 |
| AN-3 | a coupling threshold made redundant by a ladder that covers the whole set (CC-8) | the coupling constraint | the result is well defined; kept as the declared law | a threshold s2 with a ladder having a rung at s0 |
| AN-4 | a record type that no constraint, reference, edge type or completeness rule names | the type | a type may be vocabulary only | a type T3 named nowhere |
| AN-5 | a status value no declared status change or admissibility entry mentions | the status set | the value may be used by the model only | a set with s3 appearing nowhere else |

An accepted pairing that triggers every observation is accepted. The observations carry the advisory tier of the process ontology when it declares one, and are reported without a tier when it declares none.

## Coverage: every element of the three contracts

Every `PC-`, `DC-` and `CC-` element is either tested by a requirement above, or deferred with a reason and an owner. The third column lists the requirement or states the deferral.

| Element | Contract | Covered by | Deferral reason | Owner |
|---|---|---|---|---|
| CC-1 | coupling | deferred | the default (no coupling) is an absence, which assembly accepts; the test is that a pairing with none is checked as two factors (scope R-7) | WP5 |
| CC-2 | coupling | AX-19 | | |
| CC-3 | coupling | AX-19 | | |
| CC-4 | coupling | AX-19 | | |
| CC-5 | coupling | AX-17 | | |
| CC-6 | coupling | AX-19 | | |
| CC-7 | coupling | deferred | what the base does with a declaration is the per-action check; it has no declaration of its own | WP5 |
| CC-8 | coupling | AX-19 | | |
| CC-9 | coupling | AX-19 | | |
| CC-10 | coupling | AX-18, AX-19 | | |
| CC-11 | coupling | AX-19 | | |
| DC-1 | domain | AX-8 | | |
| DC-2 | domain | AX-8 | | |
| DC-3 | domain | AX-8 | | |
| DC-4 | domain | AX-9 | | |
| DC-5 | domain | AX-9 | | |
| DC-6 | domain | AX-10 | | |
| DC-7 | domain | AX-11 | | |
| DC-8 | domain | AX-11 | | |
| DC-9 | domain | AX-12, AX-18, AX-19 | | |
| DC-10 | domain | AX-12 | | |
| DC-11 | domain | AX-12, AX-13 | | |
| DC-12 | domain | AX-8 | | |
| DC-13 | domain | AX-14 | | |
| DC-14 | domain | deferred | optional name and version; a pairing that declares none is accepted and the base binds nothing on how a version is compared. Since WP6b-1 the name and version are fields of the domain declaration (N-6's domain half), and an assembled tool reports them with the process ontology's (PC-34) | none further: A5 tests the report |
| DC-15 | domain | AX-12 | | |
| DC-16 | domain | AX-12 | | |
| PC-1 | process | deferred | X_P is a factor of its own is a property of the mechanism, shown by running a pairing with no coupling, not by a declaration to reject | WP5 (test of CC-1) |
| PC-2 | process | AX-15 | | |
| PC-3 | process | AX-4, AX-15 | | |
| PC-4 | process | AX-4, AX-5 | | |
| PC-5 | process | AX-4 | | |
| PC-6 | process | AX-4, AX-20 | | |
| PC-7 | process | AX-1, AX-5 | | |
| PC-8 | process | AX-1, AX-2, AX-20 | | |
| PC-9 | process | AX-3 | | |
| PC-10 | process | AX-2 | | |
| PC-11 | process | AX-3, AX-17 | | |
| PC-12 | process | AX-2, AX-6 | | |
| PC-13 | process | AX-5, AX-15, AX-16, AX-20, AX-21 | | |
| PC-14 | process | AX-5 | | |
| PC-15 | process | AX-5, AX-20 | | |
| PC-16 | process | AX-5 | | |
| PC-17 | process | AX-17 | | |
| PC-18 | process | AX-17 | | |
| PC-19 | process | AX-17 | | |
| PC-20 | process | AX-2 | | |
| PC-21 | process | AX-2, AX-21 | | |
| PC-22 | process | AX-6 | | |
| PC-23 | process | AX-6 | | |
| PC-24 | process | deferred | role voice is text; assembly cannot decide whether a sentence is addressed to a role, and the domain's silence about roles is tested by RR-47 on declarations only | WP5 |
| PC-25 | process | deferred | the closed set of refusal kinds is the base's per-action output; all ten kinds appear in the per-action table above | WP5 (a test per kind) |
| PC-26 | process | AX-2, AX-21 | | |
| PC-27 | process | deferred | allowed and not required; assembly does not require it and has nothing to reject (g7-spike.md, section 5). ANT's light process declares its one signature as an attestation that lands in X_P, and the signature carries the guidance version when the landing names one; ANT does not require it (docs/ant/process.md, tests/ant/test_process_entry.py) | none further: settled for ANT's entry by WP6 |
| PC-28 | process | AX-7, AX-18, AX-19, AX-22 | | |
| PC-29 | process | AX-7, AX-22 | | |
| PC-30 | process | AX-5 | | |
| PC-31 | process | deferred | atomic apply is mechanism with no declaration to check; it is the membership check of the per-action table | WP5 |
| PC-32 | process | AX-2, AX-6, AX-21 | | |
| PC-33 | process | AX-22 | | |
| PC-34 | process | deferred | optional name and version; a process ontology that states none is accepted and the base binds nothing on how a version is compared; the assembled tool reports what is stated (WP6b-1, SN-7) | none further: A5 tests the report |
| PC-35 | process | AX-15, AX-17, AX-18 | | |

## Worked example

ANT's tiered severity with a waiver (scope R-6b; D-1 section 7; `G-4`, `G-10`). This is the one place in this document where ANT's own names are used. The point is to show the practice item expressed with the elements of the contracts and the checks of this document, with no part left over.

**The practice** (D-1 section 7). ANT's source practice grades its findings in three tiers. Tier-1 breaks the exit code and cannot be waived. Tier-2 warns and can be waived. Tier-3 is a lint on the ontology itself. A waiver is created by a person, with a justification that the ethnographer gives verbatim, and an optional expiry after which it lapses; it is refused for Tier-1. Its append-only character is by convention in that practice. Permissions are held by the harness, outside the tool (`G-11`).

**The declarations** that the ANT pairing makes for this item, none of them code.

| Side | Declaration | Content |
|---|---|---|
| Process | the tier set | Tier-1: blocks, not waivable. Tier-2: surfaces, waivable. Tier-3: advisory. Ordered Tier-1 above Tier-2 above Tier-3 |
| Process | the waiver rule for Tier-2 | a waiver names the constraint and the record it excuses; a justification, required; the person; the time; an optional expiry; appended, never edited or removed |
| Process | roles | the ethnographer, a person; the mechanism (command line and continuous integration), a machine |
| Process | a permission rule | the ethnographer may append a waiver; enforcement outside the base (the harness holds it) |
| Process | no status-bearing type | ANT declares none and lists no field as process state |
| Domain | a Tier-1 constraint, sense hard | for example a reified relation with its three required references present (DC-5, DC-9) |
| Domain | a Tier-2 constraint, sense soft | any one of the warning rules; the example needs only that one exists (DC-9) |
| Domain | a value set of status-like words on a field | an ordinary domain claim (DC-3, DC-13, `G-9`) |

**Assembly accepts them.** Each part of the declarations is checked, and none triggers a reason.

| Check | Requirement | Why it passes |
|---|---|---|
| 1 | AX-7 | the tier set is ordered and each tier states what it does (RR-28 not raised); Tier-2 is waivable and has a waiver rule (RR-26); the only waiver rule names Tier-2, which is waivable (RR-27) |
| 1 | AX-2, AX-6 | the ethnographer is a person role with a declared kind (RR-9); the permission rule names declared things (RR-24); the enforcement mode is stated, outside the base (RR-25) |
| 2 | AX-12 | each constraint has a kind, a tier and a sense (RR-41 to RR-43) |
| 2 | AX-14 | the status-like value set is not a declaration of process state (RR-47 not raised) |
| 3 | AX-18 | both tiers named by constraints are declared by the process ontology (RR-54); the hard constraint carries Tier-1, which blocks and is not waivable (RR-55 not raised) |
| 3 | AX-15 | the process lists no status-bearing type and no field, so the pair check has nothing to find missing (RR-48, RR-49) |

**The same item with one change each, and the reason.** The refusal of a waiver for Tier-1 has two halves, one at assembly and one on each action.

| Change | Half | Result |
|---|---|---|
| a waiver rule is declared for Tier-1 | assembly | rejected, RR-27 (BI-28) |
| the Tier-2 rule is dropped though Tier-2 is waivable | assembly | rejected, RR-26 (BI-27) |
| the Tier-1 constraint is declared with the Tier-2 tier while still hard | assembly | rejected, RR-55 (BI-57) |
| a person asks to append a waiver against a Tier-1 finding | per action | refused by the base with the kind "not waivable" (PC-29, PC-25); the finding stays reported |
| the ethnographer appends a waiver against a Tier-2 finding, with a justification and an expiry | per action | admitted (PC-29): appended, the finding reported as waived |
| the waiver's expiry has passed | per action | the waiver is treated as none and the finding is reported unwaived (PC-29) |
| the mechanism role, a machine, is asked to append a waiver | per action | refused with the kind "not permitted for this role" (PC-22) where the base enforces the rule, or recorded only where the harness holds it (PC-22, enforcement outside the base) |
| a waiver is declared as a coupling constraint that lowers a finding | assembly | rejected, RR-61 (BI-63): a waiver is not a coupling (CC-10) |

**Each part of the item and the element that carries it; no part is left over.**

| Part | Element |
|---|---|
| three tiers, ordered, each saying whether it blocks, can be waived, or is advisory | PC-28; AX-7 (RR-28) |
| Tier-1 cannot be waived and blocks | PC-28; DC-9 (a hard constraint's tier); AX-18 (RR-55) |
| Tier-2 can be waived | PC-28, PC-29; AX-7 (RR-26) |
| Tier-3, a lint on the ontology itself | PC-28 (advisory tier); the advisory observations AN-1 to AN-5 |
| the waiver: constraint and record by name, justification, person, time, expiry, append only | PC-29 |
| refused for Tier-1, with a reason | PC-29, PC-25 (not waivable); AX-7 (RR-27) |
| an expiry lapses the waiver | PC-29 |
| who may append: the ethnographer, a person; a machine may not | PC-20, PC-21, PC-22; AX-6 (RR-24) |
| enforced by the harness and not the base | PC-22 (enforcement outside the base); AX-6 (RR-25) |
| a waiver changes what is reported and not the state | CC-10; PC-29; the soft-constraint report filter, no coupling (RR-61) |
| a status-like field is a domain claim and not process state | PC-2 (ANT lists none), DC-3, DC-13; AX-14 (RR-47 not raised) |
| ANT's source practice holds append-only by convention | PC-29 requires append-only of the base's mechanism; whether ANT's practice is made so is WP6's (g7-spike.md, section 6) |

The last row is not a gap: the contract states the property the base keeps, and that ANT's source practice keeps it by convention is a fact about the source, not a part of the item to carry. No part of the item is without an element.

## What this document leaves to WP2

The logical level asks of the physical level that every declaration the checks above read can be examined by name, so that "declared" and "not declared" are decidable for stages, statuses, roles, actions, types, fields, edge types, tiers, scopes, checks and readers; that the assembly report can name the declaration it rejected (the `Where` of a message); and that a trial copy can be judged without touching the stored state. These are stated as scorable criteria for the studies in `docs/architecture/logical.md` (R-12) and are not choices. No sentence here becomes false under any alternative of TS-1 to TS-4 of the D-1 record.

## Flagged for the integrator

Changes the other documents would need, none made here.

1. **The default of RR-55 and RR-68** (hard constraints and waivable tiers; ladders on hard constraints) settles open point 3 of `domain-contract.md` and the matching notes of `DC-9` and `CC-4`. Those notes say "left to D-4" and should point here. The ACE confirms the default (see "The rejection reasons").
2. **`domain-contract.md` has no table of the conditions the assembly checks test**, as `process-contract.md` and `coupling-constraints.md` have. The reasons RR-29 to RR-47 were derived from its Notes column and its element texts. A conditions table there would pin them.
3. **`PC-9` and RR-11.** The reason presumes a pairing can state that a detect predicate is applied automatically. If the transition tuple of `PC-8` has no such field, RR-11 cannot be raised at assembly and the refusal falls to the base's per-action check. WP5 settles which, with this document in hand.
4. **`PC-25` has nine kinds of refusal on behalf of the process ontology.** The refusal of an action whose trial copy lies outside X is on behalf of the domain ontology and had no kind. `PC-25` might state a tenth kind or state the form for domain-side refusals. Resolved: `PC-25` has ten kinds, the tenth being that the action's declaration is not met (`PC-13`, `PC-32`), and the domain contract has its own refusal kind, that the result is outside the state space (`DC-16`); kept for the numbering.
5. **RR-69 and RR-70 have no row in the conditions table of `process-contract.md`.** They are derived from the definition of an exemption (`PC-15`) and from the relation of `PC-13` to `PC-6` and `PC-8`. If the integrator thinks the contracts should carry them as conditions, the conditions table of the process contract takes two rows.
6. **Run order of check 3** (runs only after checks 1 and 2 accept) and **the line between the two halves of closure** are defaults of this document, confirmed by the ACE in the review.
7. **Where RR-10 belongs.** A reader function supplied by the pairing is a fact about the pairing, not about the ontology alone; RR-10 is placed in check 1 as the contract's conditions table has it. The integrator may move it to check 3.
8. **Traceability.** Table A rows to add: G-10 (domain part) and open point 3 of the domain contract answered by `docs/contracts/assembly-checks.md#The rejection reasons` and `#Advisory observations (not rejections)`; R-4 and R-5 answered by `#The requirements`, `#The rejection reasons` and `#The broken instances`. Table B takes the twenty `AX-` rows of `#The requirements`; the seam cell there is shortened to the first seams of each element, and table B lists the whole.
9. **Proposed glossary additions** (for `traceability.md`, with those D-1 section 10 names): *assembly check*, *rejection reason*, *broken instance*, *advisory observation*.
10. **Reference counts** for the script of D-8: 22 requirements, 90 reasons, 98 instances and 5 advisory observations; every `RR-` has a row in "The broken instances" and every `AX-` has a reason.
