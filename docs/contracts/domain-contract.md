# The domain contract (WP3, deliverable D-2)

| | |
|---|---|
| **Package** | WP3 (`work-packages/WP3-scope-of-work.md`), deliverable D-2; requirements R-2, R-9, R-10, R-11, R-12, R-15 |
| **Level** | Functional and logical. No physical choice is made or implied (`notes/architecture-practice.md`) |
| **Evidence** | `docs/d1-commonality-variability.md` and its three tables (classification, coupling and policy, gaps). Seam ids are the row ids of those tables |
| **Siblings** | The process contract, the coupling form and the assembly checks are separate documents (D-1, D-3, D-4). This one cites none of their element ids |

## What this contract is

The base holds the mechanism and no policy (glossary: base). A domain ontology is one of its two parameters. It
characterises the state space: the factor X_D of X = X_D x X_P. This contract states **what a domain ontology must supply
for the base to equip it**, and why. A domain ontology that supplies all of it and nothing of the process side is
well formed in the sense of the assembly check that reads this document.

The contract is designed for both test pairings at once (`breakdown.md`; mission R-5). SCAT exercises the part the base
already has in some form. ANT needs the generality SCAT lacks (D-1 G-1 to G-3, G-5, G-8, G-10). Nothing is here that
neither needs.

Four rules hold for every element below.

1. **The domain declares no process state and no policy.** No stage, no record status, no signature, no role, no
   permission, no rule of who may do what or when (element DC-13). A field that happens to be named like a status is an
   ordinary field of the domain (D-1 G-9, AC-9).
2. **The domain declares no coupling.** A requirement that holds only from some status, or a severity that follows
   status, is a coupling constraint declared by the pairing in the form of D-3 (mission R-11; D-1 section 4.2, rows 1 to
   3). The domain contract gives such a declaration the elements it may name (a field, a constraint, a tier) and nothing
   more.
3. **Every domain rule is data.** A pairing supplies declarations the base checks; it supplies no code (D-1 input 17).
4. **Hard and soft** are used as the glossary's state-space entry has them: a hard constraint bounds X, and a state that
   violates it is outside X; a soft constraint flags a state inside X.

Terms: "scope" is used in the sense proposed in D-1 section 10 (a case or perspective in which records are read); it is
listed for the proposed glossary additions in `traceability.md`. A "reference" is a field value that names another
record; an "edge" is a relation between two records, declared by type.

## The elements

Columns. **Supplies**: what the domain ontology must declare. **Why**: the need, in D-1's terms. **Needed by**: `SCAT`,
`ANT` or `both`. **D-1 seams**: row ids of the three D-1 tables, being the code or the evidence the element is carved
from or answered by; a gap id where there is no SCAT code (the element then has no code seam yet). **Notes**: what the
element leaves out and what it hands to another document.

| ID | Supplies | Why | Needed by | D-1 seams | Notes |
|---|---|---|---|---|---|
| DC-1 | A closed set of **record types**. Each has a key (the text by which a record of it is addressed), a short description, and a statement of how one record is identified, so that a reference can find it. | X_D is the set of models that conform to the domain ontology, so it needs a vocabulary of what a model may contain. A reference (DC-4) needs identity to resolve against. D-1 finds the type vocabulary is domain content and the generic loader of it is mechanism. | both | C-019, C-074, T-004, T-018, T-038, T-039 | Which types carry a record status is not said here: that is process (DC-13). The concrete types are the pairing's, never the base's (mission R-1). |
| DC-2 | **Fields** of each type: a name, a value kind (plain text, a member of a value set DC-3, or a reference DC-4 or DC-5), and a declaration, without condition, that the field is required or optional for that type. | A record's content is its fields. SCAT's type declarations list required and optional fields per record type; ANT's shapes do the same per class. | both | C-019, C-071, T-022, T-023, T-040, T-041, T-050, K-054, K-072, X-4, X-10 | Presence is unconditional here. SCAT's "required only from a status" is a coupling constraint over a field named here (D-3), and the default threshold hidden in the type loader (X-10, P-30) is not carried over: the base has no default threshold. |
| DC-3 | **Value sets**: a closed list of permitted values for a field. The contract attaches no order to a value set. | Both pairings restrict some fields to a list. SCAT: two classifying fields of one record type. ANT: a claim about a record that the domain holds (G-9). | both | T-027, T-028, T-051, K-079, G-9 | An order that must be compared (an ordered status set) is process content and belongs to the process contract. A value set that happens to hold status-like words is a domain claim about the record and gates nothing (G-9). |
| DC-4 | **References**: a field whose value names records of one or more declared types, one value or many. The base resolves every reference; one that reaches no record, or a record of the wrong type, is a finding. | Cross-record integrity cannot be left to per-pairing code. SCAT checks it as code (dangling links); ANT checks reference resolution by custom code beside its shapes. | both | T-029, T-030, T-049, K-056, K-057, G-5 | A reference carries no direction semantics of its own. Its tier is a constraint's (DC-9). |
| DC-5 | **Records with several references**: a record type may declare any number of references (up to four are needed today, and three or more is the case SCAT lacks), each named by a role within the record, typed, and given a cardinality (exactly one, at least one, any). The base resolves and checks all of them uniformly. The record is not required to be an edge. | ANT's central record is a reified relation of up to four typed references plus a literal; three are required and the fourth is advisory (G-1). SCAT's own records have at most two references. The base may not be changed for ANT later (mission R-5). | ANT | G-1, T-021, C-008, C-043, C-045 | AC-1. SCAT is the degenerate case of two references. A relation "an item asserted by records with a derived aggregate status" is not a contract element (AC-5, deferred below). |
| DC-6 | **Edge types**: a name, one or more admissible (from type, to type) pairs, a reading for each direction, whether it is symmetric, and optionally the edge type it opposes. There is no built-in chain of layers and no rule that ends lie in neighbouring layers. | SCAT derives one chain of layers from its edge types and refuses edges between non-neighbours. ANT has many classes and many edge types and no chain. | both | T-008, T-042, T-046, T-047, T-048, C-043, C-045, G-2 | AC-2. If a pairing wants the neighbour rule, it follows from the end pairs it lists, and nothing more is added unless the behaviour oracle shows otherwise (see "Open points"). Whether an edge is held as a reference field or as an independent item is not a contract matter. |
| DC-7 | **Scopes**: a pairing may declare one or more scope dimensions (case and perspective in the sense of D-1 G-3). A record carries one value per declared dimension. X_D is then the family of records by scope. A constraint may declare its reach: one record, the records of one scope, or all scopes. With none declared, there is one implicit scope and the base behaves as if scoping did not exist. | ANT's records are all scoped, with several simultaneously valid perspectives. SCAT holds one undivided body of records. Per-scope checks need the partition to be a declared dimension. | ANT | G-3, C-022, C-045 | AC-3. The members of a dimension are named by the pairing, as fixed labels or as records of a declared type. Scopes are the one place the domain contract is wider than SCAT; SCAT declares none. |
| DC-8 | **Identity across scopes**: a pairing may mark a record type as shareable between scopes and name the fields that define its identity. An item present in several scopes is one item: the base checks that those fields are equal across them. | A shared item re-declared per scope has to stay one item, or the scopes silently disagree. ANT guards this at its top tier. | ANT | G-8, T-003, K-072 | Follows from DC-7; a constraint across scopes, not a dimension. The existing within-scope naming rule of SCAT (unique name per record) is a case of DC-10 identity. |
| DC-9 | **Constraints**: each states its kind (DC-10), the types, fields or edge types it applies to, its reach (DC-7), its **sense** (hard or soft), and its **severity tier**. The tier set, its order and which tiers can be waived are declared by the process ontology, not here. | The mission needs states outside X refused and states inside X flagged (glossary). Both pairings grade findings: SCAT by error and warning, ANT by three tiers. Waiving a finding is a process act, so the domain only names the tier. | both | K-021, K-006, G-10, G-4, X-13 | AC-6. A constraint with no tier, no sense or a tier the process ontology does not declare is rejected at assembly. SCAT's "severity follows status" (X-13, X-14) is a coupling constraint (D-3), not a property here. Whether a hard constraint may carry a waivable tier is a pair check settled in `assembly-checks.md` (`RR-55`, recommended default, flagged for the ACE). |
| DC-10 | The **kinds** of constraint the base provides a checker for, which a domain ontology may use: field presence; value in a value set; cardinality of a reference; reference resolves; edge ends match a declared pair; identity unique within a scope; identity equal across scopes (DC-8). The set is closed: a domain constraint of a kind outside it is malformed. | Each kind is something one of the two pairings states today as code (SCAT: required fields, vocabulary, ends, uniqueness, dangling links) or as shapes (ANT: cardinality, reference resolution, identity). A closed set lets assembly reject an unknown kind with a reason. | both | K-054, K-064, K-072, K-079, K-056, G-1, G-5, G-8 | Adding a kind to the base is a recorded call, not a pairing's act. Rules about the written form of a record (row layout, statement grammar, one-line text) are not kinds here: see "Open points". |
| DC-11 | **Completeness rules** as data, in three families: reference resolution (every reference of declared types resolves), connectivity (every record of a declared type has at least a stated number of edges or references of declared types), and coverage (every record of a declared type has at least a stated number of related records of another declared type). Each names its types and a tier. | Both pairings need rules over more than one record and today only SCAT has them, as code; ANT has them partly as custom code and partly unchecked. A second pairing must state its own. | both | G-5, K-056, K-090, K-064, C-045 | The rules that apply only from a status (K-090, X-22) are couplings (D-3); the connectivity rule itself is declared here. A rule naming an undeclared type is malformed. |
| DC-12 | **Templates and guidance**: for each type, optionally a template for a new record and text of guidance for authors and readers. The base holds both as opaque content and delivers them on request; it interprets neither. | The mission has the domain supply templates and guidance. SCAT holds them with the role voice in the same constants; the contract keeps role voice with the process ontology (input 15 as a boundary). | SCAT | O-013, O-014, O-015, C-053, O-007, O-009, T-169, K-049, K-109 | ANT's use is not shown by D-1: its guidance sits in skills and prose outside the ontology (G-11). Included because mission-decided (Decided: domains supply templates and guidance). The initial status of a new record is process (DC-13). |
| DC-13 | **Nothing of process state and no policy.** A domain ontology declares no stage, no record status set, no initial status, no status-bearing type, no signature, no role, no permission, no decider. Which fields are X_P is declared by the process ontology (the pairing names them), never inferred from a field's name. | Process state is its own factor (mission R-11; OD-8). SCAT mixes the factors in its type declarations: the status set, the status field's value set, the status-bearing types and the born-with status are all in the domain declarations today. They move out. | both | X-37, X-38, X-39, T-024, T-033, T-034, T-036, P-30, P-31, P-32, G-9 | AC-9. A domain declaration of any of these is a rejection reason at assembly (D-4). The domain may still hold an ordinary field and value set about something that looks like a status (DC-3). |
| DC-14 | **Identity and version of the domain ontology**: a name and a version that other declarations may cite, optional. | A process record that attests a batch may name the guidance version it was made under, if a pairing chooses so (G-7, unknown; D-5 settles). SCAT's ontology already carries a version label. | ANT | G-7, T-003 | Provisional: allowed and not required, pending the G-7 spike (D-5). The contract binds nothing on how a version is compared. |
| DC-15 | **Locality of a rule.** Every constraint (DC-9, DC-10) and completeness rule (DC-11), together a *rule*, declares how far it looks from the record it judges, as one of: *record* (the record alone); *neighbourhood* of a stated number of hops, at least one, counted along references (DC-4, DC-5) and edges (DC-6) in both directions; *global* (the whole state), which carries its reason. A rule that declares no locality is treated as global. A malformed declaration is refused when the declaration is read (registry load), naming the rule and the key `locality`: a number of hops on a record rule, a neighbourhood with no number of hops (or with fewer than one, or not written in ASCII digits), a global with no reason, or a locality outside the three. **The checked region** of a change is the set of records the change creates, alters or removes, widened, for each rule, by that rule's hops from them in the state before the change or the state after it. **The equivalence statement:** the findings of the record and neighbourhood rules over the checked region, together with the findings those rules had in the state before on records outside the region (carried unchanged), together with the findings of the global rules over the whole state after the change, equal the findings of validating the whole state after the change, as sets with multiplicity. A rule for which this cannot be shown is declared global with its reason, never exempted from the check. | The cost of a check should follow what a change touched, and the result be the same as checking everything (a direction of the project: local checks that cover the topology are equivalent to global ones and save time). The base cannot find how far a rule looks by reading it, so the pairing declares it and a test over recorded states and states seeded with one break per rule makes the declaration true. | both | K-006, K-021 | Not the scope reach of DC-7, which says over which scopes a constraint is read; locality says how far from a record it looks. The base holds no locality of any pairing and decides none. A rule that cannot be shown equal to its whole-state check is global, which only costs time. A malformed declaration is refused when the declaration is read (registry load), as a refusal that names the rule and the key `locality` (`RR-78`); check 2 judges declarations that are already well formed, and once read, a locality is a typed value that cannot be malformed. A coupling constraint declared by the pairing has no locality: it is judged whole on the trial copy. |
| DC-16 | **Refusal of a result outside the state space.** When the base judges the trial copy of an action, it compares the hard findings of the trial copy (DC-9; a coupling in force included) with those of the state before. A hard finding is *introduced* when its triple of kind (the source of the finding: a constraint, a completeness rule or a coupling constraint), id and record has no hard finding in the state before. If any is introduced, the result lies outside X by the action's doing, and the base refuses it with one kind of refusal, on behalf of the domain: *the result is outside the state space*. The refusal carries the introduced hard findings, each as what was found, where (the rule or coupling constraint, by kind and id, and the record) and what is required, and leaves the state as it was. A hard finding already present in the state before is reported and does not refuse: an action that repairs a state outside X lands, an action that leaves an old finding alone lands, and an action that adds a new one is refused. Where the state before is in X, this is exactly that the result is in X. It is the one refusal kind of the domain side; the kinds of the process side are the closed set of the process contract. A soft finding never causes it. No declaration is needed: it follows from the hard sense of a constraint (DC-9). | A refusal of an action whose result is outside X had no kind a test could name, while every other refusal the base issues has one. Atomic apply needs the result refused with its findings, so that a state is never made worse; and a state already outside X (edited by hand, or judged under a rule tightened since) must still be repairable, so that only what the action introduces counts (glossary: closure). | both | K-021, G-13 | A mechanism of the base with no declaration, recorded so that it is tested. The refusal names each rule or coupling constraint by its kind and id, so rule ids are unique (the second reason of check 2 on constraints, RR-79). |

## Reading the elements against the two pairings

Both pairings are expressible from the elements, by this account of D-1's findings; the worked examples are in D-3 and
D-4.

- **SCAT** uses DC-1 to DC-4, DC-6, DC-9 to DC-12, DC-13 (as the move of its status declarations out of the domain), DC-15 (the locality of each of its rules) and DC-16.
  It declares no scope and no multi-reference record, and its coupling is outside this document.
- **ANT** uses all of them except DC-12 (not shown) and the ordering parts of DC-3.
- **What neither needs is absent**: nested scopes, rules over a scope's content that are not a kind of DC-10, a built-in
  layer chain, a built-in notion of a status.

## Domain-side items of D-1: covered or deferred

Every item of D-1 that touches the domain side is answered by a DC element or deferred with a reason and an owner.

| D-1 item | Answered by | Deferral |
|---|---|---|
| Input 12 (the domain contract assumes binary layered edges, one body of records, one chain) | DC-5, DC-6, DC-7, DC-8 | |
| Input 13, domain part (tiered severity; waivers are process) | DC-9 | The tier set, waivability and the waiver record are the process contract's |
| Input 15 (role voice beside guidance), as a boundary | DC-12, DC-13 | Role voice is placed in the process ontology; the prompt text split is WP5's work |
| Input 17 (completeness as data) | DC-11, DC-10 | |
| G-1, AC-1 | DC-5 | |
| G-2, AC-2 | DC-6 | |
| G-3, G-8, AC-3 | DC-7, DC-8 | |
| G-5 | DC-11, DC-4, DC-10 | |
| G-9, AC-9 | DC-13, DC-3 | The process side of AC-9 (declaring X_P fields) is the process contract's |
| G-10, AC-6, domain part | DC-9 | The advisory tier run on the ontology itself is an assembly check: deferred to D-4 (`assembly-checks.md`) |
| G-7 | DC-14 (provisional) | Settled by D-5; the signature reference is the process contract's |
| G-14 | none | Deferred to WP6 (owner the ACE): a record type with a field that holds a digest is ordinary use of DC-1 and DC-2 (D-1 section 6.1) |
| AC-5 | none | Deferred: tested against both pairings first (D-1 input 14), owner the ACE under WP5's scope; derived aggregates are reached only through the coupling form. If the test shows a domain element is needed, it is raised as an amendment candidate under mission R-10 |
| AC-10 | none | Deferred to `notes/directions/` (owner the ACE) |
| G-6 | none | Process-side, not needed by either pairing |

## Open points

Recorded, not decided here.

1. **Rules about the written form of a record** (SCAT's row-end, table-layout and one-line-text rules, K-064, K-106,
   K-109, K-072 in part; its statement grammar, C-018). They check how a record is written, not what it means. They
   belong with the written form that WP2 chooses, and are not a constraint kind of DC-10. If SCAT's behaviour oracle
   requires a kind they imply, it is raised as an amendment candidate in `WP3-review.md` under mission R-10 and nothing is
   built on it (owner: the integrator of WP3, then WP5). Declared exceptions: assembly accepts a constraint of the kinds `written-form`, `configuration` and `exception` when the declaration records the kind as an exception with its reason and the constraint states a reason of its own, which the outcome prints against the rule (the declared exceptions, built in WP5c-U10; WP5e-F1 mapped 0 of 11, none being exactly a kind of DC-10 or DC-11, so the exceptions stand as declared: SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW and SCAT-STATEMENT under `written-form`, SCAT-MODE-CONFIG, SCAT-CAP-CONFIG and SCAT-OLD-SHAPE under `configuration`, SCAT-BROADER, SCAT-CAP and SCAT-NARRATIVE-PARTS under `exception`; DC-10 stays unchanged, and a kind is added when a second pairing declares a rule the same kind would cover; `docs/rule-form/declared-exceptions-mapping.md`); no other kind may be recorded.
2. **Layer adjacency** (the loader's refusal of edges between non-neighbouring layers, C-045, G-2). DC-6's end pairs cover it for SCAT's own types.
   Whether they cover every case the oracle tests is for WP5 to show (owner WP5).
3. **Sense and waivability** (DC-9). Whether a hard constraint may carry a tier that can be waived is settled in `assembly-checks.md` (`RR-55` and `RR-68`: the
   recommended default, flagged for the ACE).

## How WP3 binds nothing WP2 decides

Every element above is a declaration the base must be able to check, stated with no physical choice named; the sentences of this document hold under each of TS-1 to TS-4's alternatives. Where the
logical level leans on a property of the physical one, it is stated as a criterion for the studies, not a choice. Those
this document leans on, proposed for the section "What the logical level asks of the physical level" of
`docs/architecture/logical.md` (D-6, written by the integrator):

- A constraint of each kind of DC-10, with its sense and tier, is expressible and its findings can be reported by tier.
- Completeness rules (DC-11) are expressible as data: reference resolution, connectivity and coverage over declared types.
- A record can carry several typed references, and records can be partitioned by scope with a check per scope and one
  across scopes (DC-5, DC-7, DC-8).
- X_D can be held and checked without X_P (the independence of the factors, mission R-11; the place of process state is
  TS-4's).
- A domain ontology can be told apart from any process declaration (DC-13), so assembly can reject one that holds any.
