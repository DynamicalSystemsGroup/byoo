# WP6b — Scope of work: the two registries, the glossary domain, the agentic process, the attribute schema and the nine-pairing matrix, with the base needs routed here

| | |
|---|---|
| **Status** | DRAFT for the ACE's approval. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6b-scope-of-work.md`, drafted on the branch `WP6b-scope` from `dev` at `3985d095` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP6b-decisions.md` (to be opened by the ACE; under OD1 (a), one file per package, `WP6b-1-decisions.md` and `WP6b-2-decisions.md`). Under the chief engineer's mandate ("ACE holds them", `MISSION-decisions.md`) the ACE holds this gate, as for WP6 and WP6f. Contract changes inside the mission's goals are the ACE's (precedent: WP3 C-10; WP5f OD6). A change to `MISSION.md` goes to the chief engineer under mission R-10. |
| **Acceptance record** | Verbal, quoted verbatim with the time in the decisions file, on the ACE's own verification (a fresh-context review, `WP6b-review.md`, or one per package under OD1 (a)). The chief engineer accepts by merging the M3 milestone PR. |
| **Precondition** | WP6 accepted (`WP6-decisions.md`, Tue 22 Dec 02:18, at `ebf254db`: "WP6b's scope can start"). Mission amendment 1 in force (21 Dec 08:30). The `dev` commit at which WP6b's first unit branches is **the base reference** of R-2. `baselines/scat-tools.md` as `dev` stands (5757 passed, 26 skipped, 5783) is the count to hold. |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP6b. Items of `MISSION.md` are cited as "mission R-5"; the amendments as "amendment 1". `PC-n`, `DC-n`, `CC-n`, `AX-n`, `RR-n` are elements of `docs/contracts/`; `MX-n`, `IF-n` of `docs/architecture/logical.md`. `G-n`, `AC-n` and "section 7" are D-1's (`docs/d1-commonality-variability.md`). `N-n` and `P-n` are WP6's needs (`docs/ant/needs.md`; `WP6-review.md`, "The needs table"); `SN-n` are WP6f's (`docs/surface/needs.md`, and SN-19, numbered in `WP6f-decisions.md` 01:14). **WP5f's "R2"** (an assembly reason refusing a writing action that declares no written types; `WP5f-decisions.md` 12:55) is always written so, never as "R-2", which is this scope's own. `UC-n` are WP6c's criteria (`docs/user-testing/criteria.md`). "Protocol section 9" is WP6d's `docs/user-testing/protocol.md`. WP6b's trade studies are `TS-B1` and `TS-B2` *(default 1)*, so as not to collide with WP2's `TS-1` to `TS-5` or WP6f's `TS-F1` to `TS-F5`. The glossary knowledge complex is read at `/Users/z/Documents/GitHub/glossary-complex` (amendment 1 approval, 08:30), read only, by absolute path from outside it.

## Purpose

Amendment 1 shows the base on **two registries**, not two pairings: three process ontologies (agentic, heavy human, light) and three domain ontologies (SCAT, ANT, the glossary knowledge complex). Each process ontology says when and why it would be used (mission R-13). Every process is tried with every domain, and each of the nine pairings assembles with no coupling or is refused with a named reason; coupling rules are codified only where a pairing needs them, on the pairing (mission G6, D-9). WP6 delivered two of the six entries (ANT's domain and light process). SCAT's two exist since WP5. **WP6b delivers the other two (the glossary domain and the agentic process), the attribute schema and its refusal, the registries themselves, the matrix and its couplings.**

WP6b also holds what earlier packages routed to it: WP6's needs (ACE, 00:34: N-2, N-6, P-1, N-12, N-15, N-11's base fix, the waiver amendment candidate, N-1's DC-10 wording), WP5f's leftovers (WP5f's R2, m1, the locality levers, coupling locality, the agentic word list; `WP5f-review.md`, "Open, and routed to WP6b"), WP6f's SN-19 (01:14) and the registry's side of pairing versioning (criteria 4.2; UC-29), and the X_P vocabulary study (`MISSION-decisions.md` 10:49), whose PROV-O mapping WP6f's export would take (22:15). Several of these change `src/byoo/`. Mission R-5 asks that every entry be added and every pairing assembled **with no change to the base's code**, checked by the base's diff across D-9. So the base changes must land first, under recorded amendments, and the entries and the matrix after, over a base that then stays still. That line is the proposed split (OD1).

## Which named items are in this package, and which are not

Each of the ACE's inputs (the brief for this scope) is placed here, with where it is carried.

| Item | Here? | Evidence | Carried by |
|---|---|---|---|
| The glossary knowledge complex as a domain entry | in | amendment 1; the chief engineer 19:14 ("copy freely, the main thing is the schema") | G4, D-6, R-18 |
| The agentic process as a process entry (WP6f OD3's agentic instance depends on it) | in | amendment 1, default 1 (written from byoo's practice) | G3, D-5, R-17 |
| The attribute schema for process ontologies and the assembly refusal | in | mission R-13; amendment 1 | G2, D-3, R-6 |
| The two registries, their physical form by trade study | in | amendment 1, default 5; `breakdown.md` M3 | G1, D-1, D-4, R-14, R-16 |
| The nine-cell matrix (3 domains x 3 processes) and its couplings | in | mission G6, D-9 | G5, D-7, R-19 |
| The m1 note (SCAT's `coupling.reopened()`, conservative for per-action locks) | in, as an assessment; no SCAT line changed unless the ACE rules so | `WP5f-review.md`, "The m1 note"; WP5f default 13 | default 9; D-5 |
| The locality levers (reach along the predicates a rule reads; incremental forms for global rules; the sub-graph's cost) and coupling locality (CC-7(c) judges couplings whole) | in, to the extent OD5 decides | `WP5f-decisions.md` 09:27 (2), 10:01; `docs/mechanics/locality.md` | G7, R-11 |
| The X_P vocabulary trade study, PROV-O and EARL only (**no P-Plan**: non-commercial licence; **no GSN**: no standard RDF form) | in | `MISSION-decisions.md` 10:49; `WP6f-decisions.md` 22:15 | G8, D-2, R-15 |
| WP6b's PROV-O mapping (WP6f's X1 waits on it) | in, as OD6 decides | `WP6f-decisions.md` 22:15 (TS-F5) | G8, D-11, R-20 |
| Undertext and Capture | in only as a property of the agentic entry: its justification and log attachments can carry a sealed trace as opaque content. **No adapter is built** | `notes/directions/undertext-capture.md` ("Nothing is planned until the chief engineer says which") | default 8; R-17 |
| PC-30 option (b) (the second act of a plan-mode-by-default action "by a declared role", so an agent could land a planned action) | raised, not built by default | `WP5f-decisions.md` 08:54 (OD6: "noted for the chief engineer's M3 review and not built") | OD3 |
| WP5f's R2 (assembly refuses a writing action with no declared written types: a new RR) | in, with P-1 (which it would otherwise break: ANT's `waive` is declared `record` with no types) | `WP5f-decisions.md` 12:55 | R-7 |
| The DC-10 gap (DC-10 says the base checks reference cardinality, edge ends and identity across scopes; `byoo.domain.registry.CHECKERS` has no checker for them) | in, in the cheaper form: DC-10's wording names the conform route (N-1) | `WP6-decisions.md` 15:12 (OD7) and 00:34 | R-12 |
| N-2 (no record carries a scope value) | in, to the extent OD4 decides | 00:34 | R-10 |
| N-6 (no name or version in the domain declaration), with SN-7 (nor in the process ontology) | in | 00:34; `docs/surface/needs.md` SN-7 | R-5, R-21 |
| P-1 (no effect value for an action that only appends to X_P) | in | 00:34 | R-7 |
| N-12 (check 3 does not compare an action's written types with the domain's types) | in | 00:34 | R-7 |
| N-15 (the region route runs only shape-stated rules) | in | 00:34 | R-11 |
| N-11's base side (`conform` mutates the caller's shapes graph): a defect, **test first** | in | 00:34 | R-4 |
| The waiver amendment candidate (P-2, N-14, with WP6f's SN-6 and SN-14; SN-15 and SN-16 belong to it) | in, through outcome (ii) | 00:34 | R-8 |
| SN-19 (`RecordsTrialPort` keeps an attachment's content in a text field, so a dict, an empty string or a control character is refused) | in, through outcome (ii) | `WP6f-decisions.md` 01:14 | R-9 |
| Pairing versioning and migration: what the registry says about versions (AC-10, UC-29) | in, for the registry's side; WP6f built snapshot and migrate over the entries' name and version | criteria 4.2; `WP6f-decisions.md` 21:30 | R-21 |
| Protocol section 9's needs for WP6b (the pairings the scenarios need; a justification or attestation on at least one landed action per process; readable attributes; interpretations tied to records and templates for the glossary domain) | in | protocol section 9 | R-17 to R-19 |
| AC-10 as a base mechanism (a change to a domain ontology as a governed action) | **not here**: a direction (`docs/contracts/domain-contract.md`, AC-10 row). WP6f's migrate meets UC-29 over versioned entries | `breakdown.md`, "What is not decided here" | non-goal |
| N-3, N-5, N-7, N-8 | **not here** (WP7, D-13) | 00:34 | — |
| Running any pairing through the operating surface | **not here**: WP6f's U12 or WP6e's first pass (WP6f OD3) | `WP6f-decisions.md` 21:30 | — |
| A fourth process entry for Capture, or a corpus-catalogue pairing | **not here** (directions) | `notes/directions/` | non-goal |

## Terms (proposed; each to pass `scripts/check_vocabulary.py`)

No pairing word enters `src/byoo/`. Proposed for one glossary block (append-only):

| Term | Sense |
|---|---|
| **registry** | The logical place where entries of one kind (process ontologies or domain ontologies) are found by name and version. Its physical form is TS-B1's |
| **entry version** | The name and version an entry states in its own declaration (DC-14; a new process-contract element, SN-7) |
| **when-and-why attributes** | What a process entry states so that a tool's maker can choose it: at least who acts, what a decision must carry to be admitted, how deep review goes, what is signed and by whom (amendment 1), each citing the declarations that make it true |
| **attribute schema** | The required keys of the when-and-why attributes and the rule by which assembly refuses a process entry that lacks them (mission R-13) |
| **pairing matrix** | The nine pairings of the two registries' entries, each with its outcome: assembled with no coupling, assembled with named couplings, or refused with a named reason |
| **evidence mapping** | A map from the base's X_P record kinds and trajectory entries to a standard provenance vocabulary, which changes nothing in the base (TS-B2) |

## Goals

- **G1. Two registries.** A process registry and a domain registry, each holding its three entries, found by name and version, with the physical form chosen by trade study (TS-B1). Adding an entry is adding data and one bundle, with no change to the base or the registry's code.
- **G2. The attribute schema.** Every process entry states its when-and-why attributes under one schema; assembly refuses a process entry that does not (mission R-13).
- **G3. The agentic process as an entry**, written from byoo's own practice (amendment 1, default 1): decisions justified and logged; it replaces WP5f's agentic fixture and the hand-seeded agentic word list.
- **G4. The glossary knowledge complex as a domain entry**: its schema (vertices, edges, faces and their attributes, the closure rules) declared in the domain contract, each rule with a locality, its findings agreeing with the complex's own checks on worked data.
- **G5. The matrix.** All nine pairings tried; each assembled or refused with a named reason; at least one coupling codified on a pairing other than SCAT's own, through the base's generic mechanism, living on the pairing.
- **G6. Versions.** Every entry states its name and version in its declaration; the registry offers versions side by side and says how an instance's pairing version maps to entries, so that WP6f's migrate can find the revision it moves to (UC-29).
- **G7. The routed base needs met**, each through the route the ACE gave it (a defect fix test first, a routed change named in this scope, or an outcome (ii) amendment recorded before its base unit), with the base still abstract.
- **G8. X_P legible in standard terms.** A trade study of X_P in PROV-O and EARL (licence-clean only), and the evidence mapping as OD6 decides.
- **G9. Behaviour preserved; the base still across the entries.** SCAT's suite passes in full at every merge. The base changes only in WP6b-1, each change traced to a recorded outcome; across WP6b-2 (the entries, the registries and the matrix) `src/byoo/` has no diff (mission R-5).

## Non-goals

- **A base change not traced to a routed need or a recorded amendment.** New needs found by a unit go through the amendment process below.
- **Any pairing vocabulary or policy in `src/byoo/`** (mission R-1, R-9). The registry, if TS-B1 places code in the base, holds no entry name.
- **AC-10 as a base mechanism** (a governed change of a domain ontology). Versions and their lookup are in; how an instance moves between versions is WP6f's (F-9, built).
- **P-Plan and GSN** in the study or the mapping (`WP6f-decisions.md` 22:15). **EARL is a candidate, PROV-O the base candidate.**
- **A Capture or Undertext adapter, a fourth process entry, the corpus catalogue** (directions; the chief engineer has not said which).
- **Changing WP6f's files** (`packages/byoo-surface/**`, `tests/surface/**`, `docs/surface/**`, `deploy/**`) except as default 11 says, or WP6c's criteria and WP6d's scenarios (V-6).
- **Writing to the glossary-complex or the ant-rdf clone**, or running any command inside either. **Reading `dsg-ant-private`, the private SCAT vaults, or the private literature review**: none is opened. The literature review's form may be followed (19:14), never its content.
- **New third-party dependencies** beyond what a decided study names, on the ACE's word (`knowledgecomplex` is not added by default: the entry reads the complex's Turtle with rdflib).
- **N-3, N-5, N-7, N-8** (WP7, D-13); **performance work** beyond the locality record of R-11; releases.

## When a unit needs what the base lacks (the amendment process)

As in WP6's and WP6f's scopes. The unit that meets the need stops that piece, carries on with the rest, and writes the need down: what is required, the contract element or MX that covers it, the failing test, the options. The PM passes it to the ACE, who records the call. Outcomes: **(i)** met inside the contracts, entry-side; **(ii)** a contract or base change inside the mission's goals (the ACE's call), built in a WP6b-1 base unit, which moves R-2's base reference with the reason recorded; **(iii)** a mission change, to the chief engineer under mission R-10.

**How this scope sorts the base work it carries** (following `WP6-review.md`'s line: a *route* goes to a package that holds the lever; an *AC* first needs an amendment record):

| Kind | Items | What must exist before the base unit edits `src/byoo/` |
|---|---|---|
| **Defect, test first** | N-11's base side | Nothing beyond this scope's approval: a failing test on `dev` first (the 00:34 row) |
| **Routed, no contract change** (the contract already says it; the base lacks it) | N-2 (DC-7 already says a record carries one value per dimension), N-6's domain half (DC-14 already allows a name and version), N-15 (DC-15's checked region already covers every rule) | This scope's approval, naming them, and OD4 or OD5 where they set the extent |
| **Contract or record amendment (outcome (ii))**, recorded first | the attribute element and its RR (mission R-13); the process ontology's name and version (SN-7); P-1's effect value; WP5f's R2 (a new RR); N-12 (a new RR in check 3); the waiver amendment (PC-28, PC-29 and the step: P-2, N-14, SN-6, SN-14, SN-15, SN-16); SN-19 (`docs/records-store.md`); a registry element in the logical architecture, if TS-B1 puts any of it in the base; coupling locality, if OD5 (c) | **OD2's record** (the amendment set, approved as one decision or item by item), and the exact text from unit A4 checked by `docs/contracts/check.py` |
| **Wording only, decided in kind** | N-1 (DC-10 names the conform route) | The 00:34 row decided the form; the exact text comes to the ACE before merge *(default 2)* |
| **Raised for the chief engineer's review** | PC-30 option (b) | OD3; if (b), a further amendment record and one more base unit |

**Candidate needs visible now from reading the two new entries** (inputs only; unit A0 confirms or adds):

1. **Edges that carry fields.** The complex's `definition` edge carries the definition text and a locator, and its `canonical_definition` face carries `provenance`, `signedOffBy` and `signedOffAt`. DC-6 edges carry no fields, so these map to n-ary record types (DC-5) with typed references, as ANT's characterization does. Likely (i).
2. **A sign-off held in domain data.** "Only a person makes a face explicit" is held as a field of the face (`provenance: explicit` with `signedOffBy`). Paired with the heavy or agentic process, this is the natural coupling candidate for G5: an `explicit` face is valid only with a person's attestation in X_P (CC-n; G-9's question). With the light process it may stay domain content.
3. **The closure rules** (boundary closure, an edge's two distinct vertices, a face's three edges forming a closed triangle) are SHACL with SPARQL constraints, run through `conform` (OD7 (a) of WP6, as ANT's). Each is local (record, or a neighbourhood of one or two hops), which is the 08:43 direction's case: a graph with no hub (`WP5f-review.md`).
4. **Ordinary words.** The complex's words (audience, term, source, definition, uses, trusts, face) collide with ordinary English and very likely with the base's own code; the vocabulary scan needs a ruling list, as ANT's collisions have (`docs/ant/vocabulary.md`).
5. **Agents approve under a mandate.** In byoo's practice the ACE, an agent, approves scopes under the chief engineer's mandate. PC-21 lets only a person attest, so the agentic entry's approvals are decisions carrying a justification and a log entry (WP5f OD6 (a)), and a person's attestation sits only where the practice has one (the chief engineer's merge). Whether an agent may land a planned action is OD3.
6. **Per-action locks.** The agentic entry may be the first with locks that differ per action, which is where m1 would matter (default 9).

## Blast radius

**WP6b owns** (only WP6b edits these, or the region named):

| Path | What | Package |
|---|---|---|
| `src/byoo/assembly/**`, `src/byoo/process/ontology.py`, `src/byoo/tiers/**`, `src/byoo/step/**`, `src/byoo/domain/{conform,region}.py`, and the record type the scope value needs | only the changes this scope names, each under its row above | WP6b-1 |
| `docs/contracts/**`, `docs/architecture/logical.md`, `docs/records-store.md` | only the amendments OD2 records and N-1's wording; `docs/contracts/check.py` must pass | WP6b-1 |
| `tests/{assembly,domain,tiers,step,process}/` | new tests for the changes; existing tests changed only with a listed reason | WP6b-1 |
| `packages/scat-tools/src/scat_tools/process/` | only SCAT's attributes, entry version and written-type declarations that R-5 to R-7 require of every process entry (as WP5f edited `instance.py`); no SCAT test, baseline or other file | WP6b-1 |
| `packages/ant-entry/src/ant_entry/{attributes,process,pairing}.py`, `domain/__init__.py`, and `tests/ant/` | the same for ANT, its waiver adopting R-8, its `LEDGER_ONLY` workaround retired by P-1, and the N-15 workaround retired in `test_locality_ant.py`; each changed test listed | WP6b-1 |
| `tests/mechanics/shapes/*.py`, `tests/pairings/lab_pairing.py` | attributes and versions added so the fixtures still assemble; listed | WP6b-1 |
| `docs/registry/` (new) | the readings (A0), the studies (`docs/registry/studies/`, TS-B1, TS-B2, reusing `docs/trade-studies/tradelib.py` by import, unedited), the registry note, the matrix record, the evidence mapping | both |
| the registry's home (TS-B1; default `packages/byoo-registry/` *(default 3)*) | the registries | WP6b-2 |
| `packages/agentic-entry/`, `tests/agentic/`, `docs/agentic/` (new) | the agentic entry | WP6b-2 |
| `packages/glossary-entry/`, `tests/glossary/`, `docs/glossary/` (new) | the glossary entry, with the complex's schema copied and its provenance stated | WP6b-2 |
| the evidence mapping's home (TS-B2 and OD6; default a module in the registry package), `tests/evidence/` | the mapping | WP6b-2 |
| `tests/registry/` (new) | the registry, matrix and coupling tests | WP6b-2 |
| `tests/mechanics/test_shapes.py` (the agentic parameter), `tests/mechanics/shapes/agentic.py` (deleted), `scripts/check_vocabulary.py`, `scripts/agentic_terms.txt` (deleted), `tests/test_check_vocabulary.py` | the agentic words read from the entry, and the glossary words with their ruled collisions; tests added, none removed | WP6b-2 |
| `pyproject.toml`, `uv.lock` | only on the ACE's word: the new workspace members, no third-party package unless a study decides one | both |
| `glossary.yaml` | append-only: one block | both |
| `work-packages/WP6b-*` | the package's records, apart from those the ACE writes | both |

**Never edited by WP6b:** `packages/scat-tools/**` outside the region above (SCAT's tests, `baselines/**`, its records); `packages/byoo-surface/**`, `tests/surface/**`, `docs/surface/**`, `deploy/**` (default 11); `docs/user-testing/**`; `docs/trade-studies/**`; `scripts/check.sh`; `.github/`; `work-packages/{board,INDEX,driver-log}.md`; the glossary-complex; the ant-rdf clone; every private repository.

## Disjointness with other work

- **WP6f (in flight: U5 to U10 active or in review, U4b and U11, U12 to do).** WP6f reads the base and the two existing entries. WP6b-1's base units change public types the surface uses (`ProcessOntology`, `DomainDeclaration`, the step's records, the waiver route). Each WP6b-1 base unit runs WP6f's tests as part of `--full`, and a break there is fixed on WP6b's side or brought to the PM, never by editing WP6f's files. **The attribute refusal (R-6) makes WP6f's synthetic third pairing fail assembly** unless it states attributes (default 11). WP6f's lookup (`byoo_surface.layer.registry`) takes installed pairings by `module:attribute`; WP6b's registry fills it through that seam with no edit to it (R-16). After WP6b-1, WP6f's waiver part and its SN workarounds may adopt the base's new route; that is WP6f's or WP6e's to do.
- **WP6e (after).** It runs the scenarios on the pairings WP6b's matrix assembles (protocol section 9) and the agentic instance (WP6f OD3).
- **WP7 (after).** D-7 describes the registries and the matrix (amendment 1); WP6b hands it the registry note, the attribute schema, the matrix record and the D-13 candidates found here.
- **WP8 (alongside).** The attributes are the readable form the onboarding cites (UC-1a); WP6b hands WP8 where to read them.

## Deliverables

| ID | Deliverable | Serves | Package |
|---|---|---|---|
| D-1 | **TS-B1, the registry's physical form**, in the form of `notes/architecture-practice.md` (desk research, at least two real alternatives including reuse as is, weighted criteria with sources, scores with reasons, robustness verdict, recommendation with revisit triggers, a scoring script with `--check`) | G1, G6 | 1 |
| D-2 | **TS-B2, X_P in standard vocabularies** (PROV-O, EARL; licence-clean only), in the same form, with a draft mapping table | G8 | 1 |
| D-3 | **The contract amendments** OD2 records, N-1's wording, and the attribute schema at the logical level | G2, G6, G7 | 1 |
| D-4 | **The base changes**, each with its test written first: N-11, the declarations (names, versions, attributes and refusal, written types), the waiver route, SN-19, scope values, N-15 and any lever OD5 adds | G2, G6, G7 | 1 |
| D-5 | **The agentic process entry**, with its attributes, documentation and the m1 assessment | G3 | 2 |
| D-6 | **The glossary domain entry**, with its alignment to the complex's schema, worked data (OD7), templates and guidance, and its locality record | G4, G7 | 2 |
| D-7 | **The two registries** with the six entries, and the registry note (what an entry supplies, how it is found, how versions are stated and found) | G1, G6 | 2 |
| D-8 | **The pairing matrix** with each outcome and the codified couplings, as a test and a record (`docs/registry/matrix.md`) | G5 | 2 |
| D-9 | **The SCAT and ANT entries brought to the schema**: attributes, versions, written types, the waiver route | G2, G6 | 1 |
| D-10 | **The readings** (`docs/registry/readings.md`): the glossary complex and byoo's practice read against the contracts, with candidate needs | G3, G4, G7 | 1 |
| D-11 | **The evidence mapping**, as OD6 decides | G8 | 2 |
| D-12 | **Regression evidence and records**: `--full` at each merge, the base-diff record per package, the needs and their outcomes, the changed tests with reasons, the review(s), the glossary block | G9 | both |

Traceability: G1 by D-1, D-7; G2 by D-3, D-4, D-9; G3 by D-5, D-10; G4 by D-6, D-10; G5 by D-8; G6 by D-1, D-3, D-4, D-7, D-9; G7 by D-3, D-4, D-6, D-10; G8 by D-2, D-11; G9 by D-12.

## Requirements

At the functional and logical levels. No library, format or engine is named beyond what a decided study chose.

| ID | Requirement | Checked by | Pkg |
|---|---|---|---|
| R-1 | **Regression oracle (mission R-4, R-9).** After every unit, `scripts/check.sh --full` exits 0 with SCAT's counts at `baselines/scat-tools.md`. No SCAT test is changed | `./scripts/check.sh --full` at each merge (the PM's gate); `git diff <base ref>..HEAD --stat -- packages/scat-tools/tests baselines`, empty | both |
| R-2 | **Base changes traced; the base still across the entries.** In WP6b-1, every changed path under `src/byoo/` traces to a row of "How this scope sorts the base work" with its record. Across WP6b-2, `src/byoo/` has no diff (mission R-5) | `git diff <ref>..HEAD --stat -- src/byoo` per merge, read against the table; for WP6b-2, empty from WP6b-1's accepted head | both |
| R-3 | **The base stays abstract (mission R-1, R-11).** The vocabulary scan finds no SCAT, ANT, agentic or glossary word in `src/byoo/` and no pairing import, with the agentic and glossary words read from their entries and each glossary collision ruled | `uv run python scripts/check_vocabulary.py` and `--imports`, rc 0; a planted glossary word in a scratch copy is caught | both |
| R-4 | **N-11, test first.** `conform` leaves the caller's shapes graph unchanged. The test fails on the base reference and passes after the fix | the test's run on both commits, in the review | 1 |
| R-5 | **Names and versions (N-6, SN-7).** The domain declaration and the process ontology each carry an optional name and version; ANT's beside-values move into the declaration; SCAT's and every new entry's are stated; an assembled tool reports its pairing version | `tests/assembly/test_versions.py`; `tests/ant`, unchanged in outcome | 1 |
| R-6 | **The attribute schema (mission R-13).** Every process entry states the schema's keys, each citing the declarations that make it true. Assembly refuses, with a named reason, a process entry missing a key and one citing an undeclared item | a broken instance per reason in `tests/assembly/test_attributes.py`; the three process entries accepted | 1 |
| R-7 | **Written types (P-1, WP5f's R2, N-12).** An action that only appends to X_P has an effect value of its own. Assembly refuses a writing action with no declared written types, and an action whose written type is not a type of the paired domain. ANT's `LEDGER_ONLY` workaround is retired; SCAT's declarations pass unchanged in meaning | a broken instance per reason; `tests/ant` and SCAT's trial tests pass | 1 |
| R-8 | **The waiver route (P-2, N-14, SN-6, SN-14, SN-15, SN-16), as OD2 records.** A waiver rule names its action, its justification and expiry attachments and how the finding is named; a waiver landed through the step is checked for its tier, and one against a non-waivable tier is refused as `not-waivable` by the step; the base maps the step's findings to the waiver filter's; a landing's parameters are kept with what it lands. The desk route and the step route agree on every tier | `tests/tiers/test_waiver_step.py`, one case per tier and per refusal; ANT's cases waive through the step | 1 |
| R-9 | **SN-19.** An attachment whose content is a mapping, an empty string or holds a control character lands and reads back equal through `RecordsTrialPort`; the records store's existing tests are unchanged | `tests/step/test_records_port_content.py`; WP5d's tests pass unchanged | 1 |
| R-10 | **Scope values (N-2), as OD4 decides.** A record carries one value per declared dimension (DC-7) and a read can be restricted to a scope; under OD4 (a), a rule declaring a one-scope reach is judged per scope. A pairing declaring no dimension behaves as before | `tests/step/test_scopes.py` on a test pairing with two dimensions; SCAT and ANT unchanged | 1 |
| R-11 | **Locality.** N-15: the region route runs rules with a base checker as well as shape-stated ones, and ANT's equivalence holds without the test's own workaround. Every glossary rule states its locality; region equals whole on the glossary's worked data and on neighbour seeds at each declared reach, a demoted reach is caught, and times are recorded whatever they show. Any lever or coupling locality OD5 adds is shown equal to the whole check the same way | `tests/domain/test_region_checkers.py`; `tests/ant/test_locality_ant.py`; `tests/glossary/test_locality.py` | 1, 2 |
| R-12 | **N-1.** DC-10 names the route by which the three kinds without a base checker are met; `docs/contracts/check.py` passes | `uv run python docs/contracts/check.py`; the ACE's read of the text | 1 |
| R-13 | **Contract amendments.** Every amendment OD2 records is in the contracts with its RR and trace rows, and none is made without the record | `docs/contracts/check.py`; the review's list against the record | 1 |
| R-14 | **TS-B1 holds its form** (as WP6f's R-20): at least two real alternatives including reuse as is, criteria with weights and sources, scores with reasons, a robustness verdict, a recommendation with revisit triggers, each candidate's stability cited with its access date | `uv run python docs/registry/studies/tsb1_scoring.py --check` | 1 |
| R-15 | **TS-B2 holds its form**, and every vocabulary it recommends is licence-clean (licence cited; no P-Plan, no GSN) | `uv run python docs/registry/studies/tsb2_scoring.py --check`; the reviewer's read | 1 |
| R-16 | **The registries.** Each registry lists its three entries; an entry is found by name and version; two versions of one entry can be held and found side by side; a fourth, synthetic entry is added with no change to the registry's or the base's code; WP6f's lookup can be filled from the registry with no edit to WP6f's files; an entry's attributes can be read without operating it | `tests/registry/test_registry.py`; `git diff` of the registry's code across the fourth-entry test, empty | 2 |
| R-17 | **The agentic entry.** Written from byoo's practice (default 7); check 1 accepts it; it replaces WP5f's agentic fixture in `test_shapes.py` with no base change; the agentic word list is read from it; at least one landed action requires a justification or an attestation (UC-1d); no stage or status is forced unless the entry declares a gate (UC-8); its justification and log attachments take opaque content, so a sealed trace can fill them | `tests/agentic/`; `tests/mechanics/test_shapes.py`; `tests/test_check_vocabulary.py` | 2 |
| R-18 | **The glossary entry.** Check 2 accepts it; every type, edge, face, attribute and shape of the complex's schema is listed as carried, mapped or not carried, with a reason; its findings on the worked data agree with the complex's own shapes run as published, apart from the stated differences; it declares templates and guidance for the records a reviewer adds, and lets an interpretation be tied to the records it reads (DC-12; protocol section 9) | `tests/glossary/` (assembly, alignment, oracle, templates) | 2 |
| R-19 | **The matrix (mission G6).** One test tries all nine pairings and records each outcome: assembled, assembled with named couplings, or refused with every reason. At least one coupling is codified on a pairing other than SCAT's, through the base's generic mechanism, on the pairing. Each pairing protocol section 9 lists is assembled or refused with its reason | `tests/registry/test_matrix.py`; `docs/registry/matrix.md` equals the test's output | 2 |
| R-20 | **The evidence mapping, as OD6 decides.** Every X_P record kind and trajectory entry kind of the base is mapped or listed as not mapped with a reason; the mapped graphs of SCAT's, ANT's and the agentic entry's worked trajectories name, for each landing, an activity, its agent, role and time, and its justification or signature; only licence-clean namespaces appear; the base is unchanged | `tests/evidence/`; a namespace scan of the output | 2 |
| R-21 | **Versions in the registry (UC-29's registry side).** The registry states each entry's version as the entry declares it; an instance's pairing version resolves to registry entries; a revised entry and its predecessor are both findable; how versions are compared is stated, and the base binds nothing on it (DC-14) | `tests/registry/test_versions.py`; the registry note | 2 |
| R-22 | **Confidentiality and read-only references.** Nothing from `dsg-ant-private`, the private vaults or the literature review enters the tree; the glossary-complex and the ant-rdf clone are unchanged and no command is run inside them; no named person of the koi case appears beyond the files WP6 copied | the reviewer's read; a digest of each reference's files, taken by absolute path from outside it, equal before and after (no command run inside either) | both |
| R-23 | **The blast radius holds**; changed existing tests are listed with reasons; needs found outside it are raised | `git diff --name-only <merge>^1 <merge>` per unit against the table | both |

## The trade studies (planned; options, not choices)

Each follows WP2's form (`docs/trade-studies/README.md`, `tradelib.py` by import), keeps its losing options with revisit triggers and ends in a recommendation the ACE decides before the units leaning on it start.

| Study | Options to start from (the study finds the rest) | Criteria |
|---|---|---|
| **TS-B1 The registry's physical form** | Reuse as is: WP6f's operator list of `module:attribute` references; Python package entry points (the packaging standard), each entry an installable package; an RDF catalogue of entries (a standard dataset-catalogue vocabulary) read by rdflib; build: a registry module listing bundles, in the base or beside it | an entry found by name and version; versions side by side (UC-29); adding an entry changes no registry or base code (mission R-5); attributes readable without running the entry's code (a hosted operator's need; WP6f OD2); no pairing word in the base (R-3); fits WP6f's lookup seam; works hosted and local; bring-your-own (UC-17); stability and licence; reuse before build |
| **TS-B2 X_P in standard vocabularies** | X0 byoo's own terms only (reuse as is); a mapping and export of the base's records to PROV-O, base unchanged; the same with EARL for findings and attestations by mode (the verification and validation split PC-21 draws); PROV-O and EARL as the record kinds themselves (native) | licence-clean and stable (W3C Recommendation against Note); legible to an assurance reader outside byoo (10:49); agreement with the trajectory (UC-27); provenance per landing (UC-1c); no process content; base unchanged or not; reuse of rdflib's namespaces; cost of the mapping; what WP6f's export can take (TS-F5's X1) |

## Unit split

Each unit is its own branch in its own worktree, built by one activity-specific agent; code units write tests first against the requirement they carry; a fresh reviewer runs the checks and, for code, at least one mutation probe per carried requirement; merges go through the PM's gate (`--full` for code, the fast check for documents). One writer per blast zone. Sizes in agent-days at the rough sizes of WP6 and WP6f (S about 0.5, M about 1, L about 2) *(default 10)*.

**WP6b-1: base, contracts and studies** (about 10.5 agent-days; about 4.5 days elapsed with the parallel sets below)

| Unit | Role | Size | Files (its own set) | Carries | Waits on |
|---|---|---|---|---|---|
| **A0** readings | ontology designer | S | `docs/registry/readings.md` | D-10; candidate needs to the ACE | approval |
| **A1** TS-B1 | trade analyst | M | `docs/registry/studies/tsb1-*` | R-14 | approval |
| **A2** TS-B2 and draft mapping table | trade analyst | M | `docs/registry/studies/tsb2-*` | R-15 | approval |
| **A3** N-11 fix | Python developer | S | `src/byoo/domain/conform.py` (the validate call), `tests/domain/test_conform_copy.py` | R-4 | approval only |
| *ACE gates* | ACE | — | decisions file | OD2's amendment record (after A0); TS-B1 and TS-B2 decided (after A1, A2) | |
| **A4** contract text | technical writer | S | `docs/contracts/**`, `docs/architecture/logical.md`, `docs/records-store.md` | R-12, R-13, D-3 | **OD2 recorded** |
| **A5** declarations: names and versions, attribute schema and refusal, written types; SCAT, ANT and the fixtures brought to them | Python developer | L | `src/byoo/assembly/**` (not `tiers.py`), `src/byoo/process/ontology.py`, `tests/assembly/test_{versions,attributes,written_types}.py`, SCAT's and ANT's regions, `tests/mechanics/shapes/*.py`, `tests/pairings/lab_pairing.py` | R-5, R-6, R-7, D-9 | A4 (**amendment**) |
| **A6** the waiver route | Python developer | L | `src/byoo/tiers/**`, `src/byoo/assembly/tiers.py`, `src/byoo/step/{step,judge}.py`, `tests/tiers/test_waiver_step.py`; ANT's waiver adopting it after A5 merges | R-8 | A4 (**amendment**); parallel with A5 on disjoint files |
| **A7** SN-19 | Python developer | S | `src/byoo/step/records_port.py`, `tests/step/test_records_port_content.py` | R-9 | A4 (**amendment**); parallel with A5, A6 |
| **A8** scope values | Python developer | M (L under OD4 (a)) | the record and step files it needs, `tests/step/test_scopes.py` | R-10 | **OD4**; A6 and A7 merged (shared step files) |
| **A9** locality: N-15, and levers as OD5 says | Python developer | M | `src/byoo/domain/region.py` (and `conform.py` after A3), `tests/domain/test_region_checkers.py`, `tests/ant/test_locality_ant.py` (the workaround retired, listed) | R-11 (base part) | **OD5**; A3 |
| **A10** review and the base reference | test engineer; a fresh reviewer | S | `WP6b-1-review.md`, the glossary block's first part | R-1, R-2, R-3, R-22, R-23, D-12 | all of A |

Order: A0 to A3 in parallel at once. The ACE records OD2 (with A0's additions) and decides the studies. Then A4, then A5, A6 and A7 in parallel, then A8; A9 after A3. A10 last, with the final `--full`; its accepted head is **the base reference for WP6b-2**.

**WP6b-2: entries, registries and matrix** (about 8 agent-days; about 4 days elapsed)

| Unit | Role | Size | Files (its own set) | Carries | Waits on |
|---|---|---|---|---|---|
| **B0** the registries | Python developer | M | the registry's home (TS-B1), `tests/registry/test_{registry,versions}.py`, `docs/registry/registry.md` | R-16, R-21, D-7 | WP6b-1 accepted; TS-B1 decided |
| **B1** the agentic entry | ontology designer, then Python developer | M to L (1.5) | `packages/agentic-entry/**`, `tests/agentic/**`, `docs/agentic/**`, the agentic parts of `test_shapes.py`, `check_vocabulary.py`, `test_check_vocabulary.py`; `agentic_terms.txt` and the fixture deleted | R-17, R-3 (agentic), D-5 | WP6b-1 accepted; OD3 |
| **B2** the glossary entry | ontology designer, then Python developer | L (2.5) | `packages/glossary-entry/**`, `tests/glossary/**`, `docs/glossary/**`, the glossary section of `check_vocabulary.py` and its test (after B1's section) | R-18, R-11 (glossary), R-3 (glossary), D-6 | WP6b-1 accepted; **OD7**; parallel with B0, B1 |
| **B3** the matrix and couplings | test engineer | M to L (1.5) | `tests/registry/test_matrix.py`, the couplings on their pairings (under the registry's home), `docs/registry/matrix.md` | R-19, D-8 | B0, B1, B2 |
| **B4** the evidence mapping | Python developer | S to M (1) | the mapping's home (TS-B2), `tests/evidence/**`, `docs/registry/evidence-mapping.md` | R-20, D-11 | TS-B2 decided; **OD6**; the agentic trajectory after B1 |
| **B5** review and records | test engineer; a fresh reviewer | S | `WP6b-2-review.md`, the glossary block's second part | R-1, R-2, R-22, R-23, D-12 | all of B |

Order: B0, B1, B2 and B4 in parallel (disjoint packages; the vocabulary script by section, B1 first). B3 after B0 to B2. B5 last. **Total about 18.5 agent-days**, against 9 to 11 for WP6f, so it is too big for one package. The line between the two is the base: everything that edits `src/byoo/` or the contracts is in WP6b-1, and WP6b-2 is the mission R-5 demonstration over a base that does not move. Entry drafting (B1, B2) may start in a branch once A4 lands, but merges only after WP6b-1 is accepted, so that a need found while drafting goes back through the amendment process before the base reference is fixed. An outcome (ii) raised in WP6b-2 reopens WP6b-1 with one more base unit and moves the reference, with the reason recorded.

**Blocked on the ACE:** A4 to A7 on OD2's amendment record; A8 on OD4; A9 on OD5; B1 on OD3 (only if (b), which adds a base unit to WP6b-1); B2's worked data on OD7; B4 on OD6; B0 and B4 on the study decisions.

**Blast zones, parallel safety.** A5 owns `assembly/` except `tiers.py`, which is A6's; A6 owns `tiers/` and `step/{step,judge}.py`; A7 owns `step/records_port.py`; A8 follows A6 and A7 because it touches step and record files; A9 owns `domain/region.py` and follows A3 in `conform.py`. ANT's `process.py` is A5's, then A6's after A5 merges. In WP6b-2 each entry is its own package; `check_vocabulary.py` and its test are shared by B1 and B2 by section *(default 6)*.

## Risks

1. **Mission R-5 against the base changes.** Building entries while the base moves would leave R-5's diff unclean. Mitigation: OD1's line; R-2 per package.
2. **The attribute refusal breaks every process instance in the tree at once**, WP6f's synthetic pairing included. Mitigation: A5 brings every instance to the schema in the same unit; default 11 for WP6f's file.
3. **The waiver route changes the step that WP6f is building on.** Mitigation: R-8 keeps the desk route's results; WP6f's tests run in every `--full`; WP6f adopts the new route later, on its side.
4. **Entries find new base needs after the reference is fixed.** Mitigation: A0's readings before OD2 is recorded; drafting in branches during WP6b-1.
5. **Glossary data and licences.** The complex's primer data copies definitions from public glossaries for private use, and its own notes leave public use undecided; byoo is public. Mitigation: OD7.
6. **Ordinary words.** The glossary's words collide with the base's code. Mitigation: a ruling list per word, as for ANT; a word that cannot be ruled comes to the ACE (as WP6f's OP-13).
7. **Scope values are larger than they look** (records, step, judge, reads). Mitigation: OD4 bounds it.
8. **The locality levers are open-ended.** Mitigation: OD5 bounds them to what a measurement on the glossary graph shows is needed.
9. **PC-30 (b) would reshape the agentic entry.** Mitigation: OD3 before B1.
10. **Size.** About 18.5 agent-days. Mitigation: OD1; every unit carries named requirements; levers and per-scope judging default out.

## Findings and inconsistencies seen (for the ACE)

1. **WP6f's X1 no longer waits on WP6b.** The 22:15 decision added X1 "if WP6b's mapping is on `dev` when U10 starts, and otherwise" made it a D-13 candidate. U10 is active (`board.md`, "export W1 + X0") and no mapping is on `dev`, so by that rule X1 is now a D-13 candidate; the brief's "U10 waits on it" no longer holds. WP6b's mapping (B4) can feed X1 in WP6e or later, as the ACE rules.
2. **SN-19 is not in `docs/surface/needs.md` on `dev`** (the file lists SN-1 to SN-16); it is numbered only in `WP6f-decisions.md` 01:14. This scope cites it from there.
3. **Mission R-5's check across D-9 and the base changes routed here** cannot both be met in one package unless the base changes come first (OD1).
4. **R-13 makes SCAT's process instance state attributes**, an edit in `packages/scat-tools/src/`. WP5f's precedent allows instance edits; no SCAT test changes, and no package or progress talk enters SCAT's source.
5. **WP5f's R2 would refuse ANT's `waive`** (declared `record` with no types) unless P-1 lands with it. They are one unit (A5).
6. **The complex has no licence file**; the chief engineer's 19:14 word ("copy freely") covers the schema. The definitions in its primer data carry their sources' licences (OD7).
7. **N-2's contract (DC-7) promises per-scope checks** that no entry in the registries uses today (WP6 default 8). OD4 (b) would leave that gap documented.

## Definition of good

- A tool's maker opens two registries, reads each process entry's when-and-why attributes in plain words that cite their declarations, picks a process and a domain, and gets an assembled tool or a refusal that names why, for any of the nine pairings. The agentic process is byoo's own practice, written as data, and its decisions carry their justification and log. The glossary knowledge complex is checked locally, region by region, as fast as its topology allows. The base did not move while the four entries and the matrix were added. Every base change before that answers a named need, was recorded first, and was tested first. An assurance reader outside byoo can read an instance's evidence in a W3C vocabulary.

## Definition of good enough

- R-1 to R-23 are met, each with its stated check run and its output kept in the review(s).
- TS-B1 and TS-B2 are decided by the ACE.
- Every amendment OD2 records is in the contracts and built; none is built without a record.
- `git diff <WP6b-1 accepted head>..<WP6b-2 head> -- src/byoo` is empty.
- The nine outcomes are recorded, with at least one coupling on a pairing other than SCAT's.
- Each routed need (N-2, N-6, P-1, N-12, N-15, N-11, WP5f's R2, the waiver amendment, N-1, SN-19, m1, the levers, coupling locality) has an outcome: built, or recorded with a disposition the ACE accepted.
- The ACE has recorded its own `scripts/check.sh --full` at each package's final merge.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item. Each default is marked *(default)* where it appears.

1. **Study ids** TS-B1 and TS-B2, in `docs/registry/studies/`, reusing WP2's form and `tradelib.py` by import.
2. **N-1's exact wording** comes to the ACE before A4 merges; the 00:34 row decided its form only.
3. **Names:** the registry in `packages/byoo-registry/` unless TS-B1 places it otherwise; the entries in `packages/agentic-entry/` and `packages/glossary-entry/`, in SCAT's and ANT's form (a bundle of the base's own types plus data files the base's loaders read); tests and docs in folders of the same names.
4. **The attribute schema** requires amendment 1's four questions as keys, each with an answer and citations of declarations, and allows further keys; assembly checks presence and that each citation names a declared item, not the answer's words. ANT's provisional attributes map key by key.
5. **Versions are stated, not ordered.** An entry's version is a label; the registry finds by equality; the base binds nothing on comparison (DC-14); "revised from" is an optional statement of the entry.
6. **Shared test and script files** are written by section, each unit owning its own.
7. **The agentic entry is written from byoo's practice** as the records show it (supervisor-gated packages, verbatim decisions, the ACE and PM roles, reviews in a fresh context), with the chief engineer's merge as the person's attestation and the ACE's calls as decisions with justification and log (PC-21); no person's name or private content.
8. **Undertext and Capture:** no adapter; the agentic justification and log attachments carry content the base does not read, so a sealed trace or seal could fill them; the direction stays open.
9. **m1:** assessed in B1. If the agentic entry declares per-action locks and needs a set-back status, it states it in its own data; SCAT's `reopened()` is not edited, and m1 is recorded as having no consumer in the registries, a D-13 note for WP7.
10. **Sizes** are rough guides for the PM; lines cited are rechecked when each unit starts.
11. **WP6f's files:** where A5's refusal makes WP6f's synthetic pairing fail assembly, A5 adds its attributes as a listed changed test, with the PM's say, after WP6f's owning unit has merged; otherwise the edit waits for it. No other WP6f file is edited.
12. **The glossary entry reads the complex's Turtle with rdflib**; `knowledgecomplex` and `kcg` are not dependencies; the copied schema files carry a note of their source and commit.
13. **The agentic and glossary word lists** are read from the entries as ANT's are; the retired `agentic_terms.txt` is frozen in a test as its oracle, as WP6 did for ANT's list (ACE, 21:38).

## Open decisions (for the ACE; problem-level only)

Each has plain options. The agent's recommendation is marked so the ACE can see it; the ACE decides.

- **OD1. Is WP6b one package or two?** (a) Two packages: WP6b-1 (base, contracts, studies) and WP6b-2 (entries, registries, matrix), each with its own gate, the second starting on the first's acceptance (*recommended*: mission R-5's diff needs a still base across the entries, and about 18.5 agent-days is twice WP6f). (b) One package with two phases and one acceptance, the base reference fixed at the phase line. (c) One package with no line, R-5 measured only across the units that add entries.
- **OD2. Which contract and record amendments are approved?** The set: the attribute element and its RR; the process ontology's name and version; P-1's effect value; WP5f's R2 as a new RR; N-12 as a new RR in check 3; the waiver amendment (P-2, N-14, SN-6, SN-14, SN-15, SN-16); SN-19 in `docs/records-store.md`; a registry element in `logical.md` if TS-B1 puts code in the base. (a) Approve the set as listed, A0's additions to come back as one more item (*recommended*: each serves mission G6, R-13 or a routed need, none changes `MISSION.md`, as WP5f OD6). (b) Approve the set without the waiver amendment, which stays met entry-side as today (ANT's workaround, WP6f's waiver part). (c) Approve item by item.
- **OD3. May an agent land a planned action (PC-30 option (b))?** (a) No change now: the agentic entry marks no action plan-mode-by-default and lands with justification and log; persons attest where the practice has them; option (b) stays noted for the chief engineer's M3 review (*recommended*: WP5f OD6 left it for him, and the agentic entry does not need it). (b) Amend PC-30 in WP6b-1 so that the second act is by a declared role (one more amendment and base unit). (c) Ask the chief engineer before WP6b-2 starts.
- **OD4. How far does N-2 (scope values) go?** (a) Records carry scope values, reads restrict by scope, and one-scope reach is judged per scope: DC-7 in full. (b) Records carry scope values and reads restrict by scope; per-scope judging stays a recorded gap and a D-13 candidate (*recommended*: no registry entry judges by scope today, and SN-12's scoped read needs only the value). (c) Not built; recorded as a D-13 candidate.
- **OD5. How much of the locality work is built?** (a) N-15, and every glossary rule with a locality measured on the glossary graph; a lever (reach along the predicates a rule reads, incremental global forms, the sub-graph's cost) is built only if that measurement shows the region check slower than the whole; couplings stay judged whole (CC-7(c)) (*recommended*: the glossary graph has no hub, so it tests the 08:43 direction directly before any lever is paid for). (b) As (a), and the predicate-reach lever built now. (c) Every lever and coupling locality (DC-15 extended to couplings).
- **OD6. What form does WP6b's evidence mapping take?** (a) The study, a mapping table and a tested mapping function outside the base, which WP6f or WP6e can call for X1 (*recommended*: usable, and the base stays unchanged). (b) The study and the mapping table only. (c) The study only.
- **OD7. What data does the glossary entry's worked case use?** (a) Synthetic data in the complex's form, plus a small slice of definitions from sources whose recorded licence permits republication; the primer's data and the literature review are not copied (*recommended*: byoo is public, and the complex's own notes leave public use of the primer's definitions undecided). (b) The primer's data as published in the complex. (c) Synthetic data only.
- **Agent's defaults**, as one item.

## What it hands on

- **To WP6f / WP6e:** the registries (filling WP6f's lookup), the four new entries' bundles, versions findable side by side for migrate, the base's waiver route and SN-19 fix, the evidence mapping for X1, the agentic entry for WP6f's OD3 instance, and the pairings protocol section 9 lists.
- **To WP7:** the registry note, the attribute schema, the matrix record, and the D-13 candidates found here (per-scope judging under OD4 (b), levers not built, m1, any coupling locality).
- **To WP8:** where each process entry's attributes are read, for the onboarding (UC-1a).
