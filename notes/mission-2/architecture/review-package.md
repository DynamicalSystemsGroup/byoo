# The review package for M5: what the chief engineer takes at the architecture review

| | |
|---|---|
| **Status** | WP14 unit U6 (deliverable D-7 of `work-packages/WP14-scope-of-work.md`; serves WP14 G3, G5 and G6), under mission D-3. **A package for the chief engineer's architecture review at M5. It records no decision: each is his, and the ACE records it after the review.** |
| **Written against** | `notes/mission-2/architecture/` as on dev at 184161f3 (gate75): the sixteen contracts at the versions in section 2, `fit-check.md`, `mvp-cut.md`, `README.md` (the recommendations and the 21 open points), and `work-packages/WP13-decisions.md` (26 Dec, 04:10 and 05:00) and `work-packages/WP14-decisions.md` (to the acceptance). |
| **Not here** | Any edit to a contract, to `fit-check.md` or to a WP13 record; any new research; any physical choice (phase 3). A defect found in a WP13 record is a finding in section 6, never an edit (WP14 R-12). |

**How to read it.** "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "WP14 R-n", "WP14 D-n" and "WP14 default n" are the scope's; "rec n" and "item (a) to (d)" are `WP13-decisions.md`'s, 26 Dec, 04:10; "point n" is a row of `README.md`, "Open points handed to WP14"; "C-xn.m" is an invariant of a contract (`contracts/README.md` section 1). Each decision in section 4 has the same five parts: the options, what each costs, the contracts it touches, the revision that follows a change, and the recommendation, set apart under its own label. Where a figure is an estimate it says so; every figure carries its record. No record sizes a contract revision, so none is estimated here (a gap, named, not filled).

## 1. What M5 is, and what this package asks

M5 is the chief engineer's architecture review (`MISSION-2.md`, the table of phases: phase 2, "His architecture review; M5"). He reviews the architecture record (mission D-2: `README.md` here and the files it indexes) together with the interface contracts (mission D-3). Detailed design (phase 3) starts after the review passes. Mission R-13 binds the contracts from then on: a change to an interface contract after the review goes back to him.

This package asks him to take the decisions of section 4, in any order, and to review the contracts and the fit check beside them. Each decision is laid out so that he can take it without opening another record. The seven recommendations are the ACE's calls, held to M5; they stand until he changes one. The cut is WP13's proposal, which the ACE logged as a recommendation. The ask stops at his review (mission D-3, M5): recording what he takes, and any revision it sets going, is the ACE's act afterwards. Two items need nothing from him and are only carried: item (a) (an identity that maps to no role is refused as not permitted to the role) and item (b) (a canonical byte form for hashing exists and is versioned with the envelope; its form is phase 3's).

## 2. The contract index (WP14 R-1)

All files are under `contracts/`. The version is the contract's own Version line. "Rests on" names the recommendations, items and open points the contract depends on (its full list of F-, LB, OB and CA- ids is in its own Rests on field).

| Id | File and heading | Version | Rests on (recs, items, points) |
|---|---|---|---|
| C-P1 | `parts.md`, "C-P1 The base with the domain ontology" | 0.2 | rec 2, rec 4 |
| C-P2 | `parts.md`, "C-P2 The base with the process ontology" | 0.3 | rec 1 |
| C-P3 | `parts.md`, "C-P3 The base with the metric vector" | 0.1 | rec 1, rec 3, rec 4 |
| C-P4 | `parts.md`, "C-P4 The base with the logging policy" | 0.2 | rec 5; item (b) |
| C-P5 | `parts.md`, "C-P5 The base with the role policy" | 0.1 | rec 7; item (a) |
| C-K1 | `couplings.md`, "C-K1 Role–process coupling" | 0.1 | rec 7, rec 1; item (a) |
| C-K2 | `couplings.md`, "C-K2 Process–domain coupling, with what each stage and step may write" | 0.2 | rec 1, rec 2, rec 4 |
| C-K3 | `couplings.md`, "C-K3 Domain–metric coupling" | 0.2 | rec 1, rec 3, rec 2 |
| C-K4 | `couplings.md`, "C-K4 Process–metric coupling" | 0.2 | rec 1, rec 3; points 9, 14 |
| C-K5 | `couplings.md`, "C-K5 Process–logging coupling" | 0.1 | rec 5; item (b); point 4 |
| C-K6 | `couplings.md`, "C-K6 Domain–logging coupling" | 0.1 | rec 5; item (b); point 4 |
| C-B1 | `bindings.md`, "C-B1 Domain adapter" | 0.2 | rec 2; points 12, 18 |
| C-B2 | `bindings.md`, "C-B2 Oracle" | 0.1 | rec 3, rec 1; point 19 |
| C-B3 | `bindings.md`, "C-B3 Log store, with the event schema" | 0.4 | rec 5; items (b), (c); points 4, 16 |
| C-B4 | `bindings.md`, "C-B4 Identity and role authority" | 0.1 | rec 7; item (a); points 2, 13, 17 |
| C-B5 | `surface.md`, "C-B5 The MCP surface: the operations interface and the action contract" | 0.3 | rec 2, 3, 5, 6, 7; item (a); direction 57; points 1, 3, 6, 7, 14, 17 |

Sixteen rows: five part contracts, six couplings and five bindings (mission D-3). The conventions, the version rule, the change rule and the refusal types are `contracts/README.md`. Nine contracts are at 0.2 or above because of the fit check's revisions and the gaps WP14-TIDY and WP14-TIDY2 closed (`WP14-decisions.md`, 07:08 and 07:12; C-P4 and C-B1 are at 0.2 by WP14-TIDY2, which the gate merges with this unit); none is at 1.0, which the ACE sets when the review closes.

## 3. The 21 open points (WP14 R-7)

Points 1 to 14 carry a verdict or a clause; 15 is his; 16 to 21 carry their home and the logical need. "Surface" is `contracts/surface.md`, "Open points settled here"; "bindings" is `contracts/bindings.md`, "Points settled, and points named"; "fit-check" is `fit-check.md` section 4.2.

| # | Open point | Verdict, clause or home | Where it lives |
|---|---|---|---|
| 1 | The contract form of "stale" | At landing, the state the checks read (the case's position and each observation with its token) must still hold; each write is conditional on the tokens of its consistency scope; one mismatch refuses the whole write; "cannot say" is cannot be determined. C-B5.14, C-B5.16 | surface, row 1 |
| 2 | More than one role in a call | Yes: every role the mapping gives is bound, the caller selects none; no session. C-B4.5 | bindings, row 2 |
| 3 | Every read through an action | No: the base's own state (declarations, a case's position, the instance's state) is read as such after identification, with no role check; a system's facts only through a declared action. C-B5.5, C-K1.7 | surface, row 3 |
| 4 | How an ontology's version reaches the record | On each event; no separate versions event. C-B3.3 | bindings, row 4 |
| 5 | Whether a coupling's label records its parts' versions | No: compatibility is by names, the versions in force are recorded together. K-S1 | `contracts/couplings.md`, section 1 |
| 6 | Where a case's position lives | In the instance's working state, read before each check and changed only at a landing; after a restart established or cannot be determined; its form is phase 3's. C-B5.16 | surface, row 6 |
| 7 | Whether the judge refuses only introduced findings | The base has no such test; a finding refuses only where a MUST guard names its condition. C-B5.17 | surface, row 7 |
| 8 | A deviation with an expiry | No clause, no new concept: admissibility reads no time (C-P2.6); a class that needs one records the waiver as a fact with a derived kind over it (C-P1.8). Untested on an outline | fit-check, "Point 8"; `fit-check.md` 4.1, pressure 9 |
| 9 | The tolerance gate | Recast as an observed-state gate: a MUST guard on a named condition over a derived kind (C-K2.3, C-K2.4, C-P1.8); no fourth improvement setting; C-K4.8 states it | fit-check, "Point 9" |
| 10 | Name map; strictness by state; level-dependent loss | Name map: held, no clause (the couplings are the map). Strictness: one condition per level over a tier's derived kind, no ladder (C-K2.9). Loss: one loss per tier, the level never enters an oracle (C-K3, C-B2.7) | fit-check, "Point 10" |
| 11 | An approver as the verified identity | Out of scope for the product (X8): it would join the role policy to the domain directly, where the records relate them only through the process (`coupling-analysis.md` 2.1, indirect reach). The envelope's actor keeps who acted (C-B3, C-B4.3) | fit-check, "Point 11" |
| 12 | Nested lifecycles; per-field notice | Neither needed: nesting is two classes joined by an observed-state guard (C-P2.2); notice stays per record (C-B1.1 to C-B1.3) | fit-check, "Point 12" |
| 13 | A verified identity that maps to no role | Not permitted to the role, not "not verified". C-B4.6, C-P5.3, C-K1.5 | bindings, row 13 |
| 14 | The estimate across a listing; for a role-refused action | For an act the estimate runs when the first stage permits and need not wait for the role check; gating it on the role check is phase 3's; a listing computes it only for actions the role check holds; its cost is phase 3's. C-B5.4, C-B5.10, C-B5.11 | surface, row 14 |
| 15 | Which fit-check set, representations and log store come first | His, at M5: section 4.1 to 4.3 | this package |
| 16 | A canonical byte form for hashing; the chain's size; the outside anchor | Home: phase 3 (D-4). Logical need: a form exists, is the same for every writer and reader, and is versioned with the envelope (C-B3.4; item (b)) | bindings, row 16 |
| 17 | The MCP SDK line; an own wire layer if the SDK is unused | Home: phase 3 (D-4), with the spike and the resolved trees. Logical need: the wire's checks are the surface's, the credential passes unchanged, any own layer sits behind the same seam (C-B5.19, C-B5.21) | surface, row 17; bindings, row 17 |
| 18 | Flexo's commit mapping; MongoDB's behaviour; outside change in an RDF store in git | Home: a phase 3 prototype. Logical need: a per-record token or a digest, and resumable observation or "cannot say, re-read" (C-B1.1, C-B1.4) | bindings, row 18 |
| 19 | Whether the oracle assembly check refuses enough wrong oracles | Home: a phase 3 prototype. Logical need: a signature, names and one probe call (C-B2.3) | bindings, row 19 |
| 20 | No statechart tool was surveyed | Home: a phase 3 component study, only if the two blocks' own checks grow. Logical need: none stated; C-P2.1 and C-P2.2 state the two blocks and their nesting rule, and no contract names a tool | `trade-studies/blocks-and-metrics.md`, "Losing options" (A3); `README.md` row 20 |
| 21 | The granularity of a human's permission to an actor, if finer than core role-based access control | Home: future scope (mission G9). Logical need: none; C-P5.5 and C-K1.7 hold the line at role to action | `trade-studies/role-policy-authority.md`, "Granularity, answered"; `README.md` row 21 |

## 4. The decisions for M5 (WP14 R-10)

Order: the cut's three parts (4.1 to 4.3), the seven recommendations (4.4 to 4.10), point 15 (4.11), the misfits out of scope (4.12) and the gap named in C-B3 (4.13). A revision that follows a change is made as `contracts/README.md` section 4 says: by a revision unit scoped to the contracts named, recorded by the ACE as an amendment in `WP14-decisions.md` and re-reviewed fresh before the review closes (WP14 default 7); each revised contract raises its minor (0.x to 0.y), and versions count from 1.0 after M5 (`contracts/README.md` section 3).

### 4.1 The cut, part 1: the set of outlines the fit check covers

Mission D-3 asks that every catalogue outline be checked for fit. The fit check ran on the eight of option C, which departs from the text of D-3 (item (d)). Figures are from `mvp-cut.md` 1.1 and 1.2; unit figures are order-of-magnitude estimates (rate assumed, about 600 lines a unit, no record has run a fit check).

| | A. All of it | B. The sixteen systems | C. The working set of eight (as run) |
|---|---|---|---|
| Outlines | 16 systems and 3 first-mission pairings | the 16, no pairings | 8: `ai-evaluation`, `requirements-traceability`, `letters-of-support`, `work-packages`, `policy-and-eligibility`, `technology-readiness-documentation`, `shared-pipelines`, `document-assurance` |
| Outline text; misfits recorded | 70 KB; 42 | 54 KB; 24 | 29 KB; 18 |
| Fit-check units (estimate) | about 4 | about 3 | about 2 (done) |
| Contract pressures carried (of ten) | all ten | eight | seven (not the per-audience view, the deviation expiry or the name map) |
| Left unchecked at M5 | nothing | the 3 pairings | 11: eight systems and the 3 pairings |
| Mission text | D-3 as written | D-3 as written if "catalogued" means the sixteen | a departure from D-3, his (item (d)) |

The eight left out of B and C: `social-media-engagement`, `social-media-and-brand`, `glossaries`, `service-delivery-portfolio`, `civic-claims`, `contracts-and-operations`, `governed-work`, `games-and-education`. Whether "catalogued systems" means sixteen or nineteen is his reading (`mvp-cut.md`, gaps).

**Contracts touched.** The choice changes no contract text. What the eight already did: nine revisions R1 to R9 over seven contracts (C-P1, C-P2, C-K2, C-K3, C-K4, C-B3, C-B5; `fit-check.md` section 5). A larger set can revise any contract, and tests two reopen conditions the eight did not meet: a second outline that two classes cannot express (rec 1, A2) and several outlines needing field grain by default (rec 2, G-field); it adds the evidence for points 8 and 10 (the deviation expiry and the name map, carried only by the pairings) and for the per-audience view (`glossaries`, already future scope).

**What deferral costs.** An outline unchecked at M5 can still show a misfit later; the contract change then goes back to him (mission R-13). The cost cannot be counted from the records; the exposure is the outlines left unchecked and the pressures only they carry.

**If he chooses the full set (WP14 R-9).** The full set adds 11 outlines (the other 8 systems and the 3 first-mission pairings), about 41 KB of outline text, 24 recorded misfits and about 2 units of work; the sixteen without the pairings add 8 outlines, 6 misfits and about 1 unit (`mvp-cut.md` 1.1, 1.2). WP14 then proceeds as `WP14-scope-of-work.md`, "The fit check's set", says: the review stays open; the ACE records an amendment to the scope in `WP14-decisions.md` adding a fit-check addendum unit (U5b) over the outlines added, with the same checks (WP14 R-8: each recorded misfit has a disposition, each contract pressure a verdict, each revision a raised version); any contract it revises is revised and re-reviewed before the review closes; and his decision on any new out-of-scope misfit is taken then, not now.

> **Recommendation (WP13's proposal, as the ACE logged it): C.** The eight carry the two pattern examples (mission G7, R-11), a named prototype and seven of the ten pressures for 29 of the 70 KB; the three pairings are the first mission's history (direction 56). It gives up a literal reading of mission D-3 and risks a misfit found after M5. The eight were found to fit with nine revisions and eight misfits out of scope (4.12). If he wants D-3 as written, A costs about 2 more units and keeps the review open until they land.

### 4.2 The cut, part 2: which representations come first

OD-2 names SysML v2, RDF, SQLite and MongoDB, all usable. The domain adapter is one interface (C-B1, rec 2); no representation adds a core line or a core dependency (`mvp-cut.md` 2). Unit figures are estimates (`mvp-cut.md` 2.2, with its basis).

| | A. All four | B. SQLite, RDF, SysML v2; MongoDB later | C. SQLite and RDF | D. SQLite |
|---|---|---|---|---|
| Units (estimate) | about 7 to 11 | about 5 to 8 | about 3 to 5 | about 1 to 2 |
| Dependencies beside the core | `rdflib`, an HTTP client, PyMongo, `dnspython` | `rdflib`, an HTTP client | `rdflib` | none |
| Goals and requirements left unmet at first | none | mission D-6 and R-11 for MongoDB; G7's "over MongoDB" | and: no real remote store for mission R-6; the DEER pattern example (Flexo) not built | and: the contracts not yet shown generic across two stores; the OB-CAIE and DEER examples wait |
| Leaves out | nothing | MongoDB | MongoDB, SysML v2 | RDF, SysML v2, MongoDB |

Option B departs from OD-2 (item (d)). Representation order is an order, not a removal: OD-2 stays whole and is delivered later.

**Contracts touched.** None is revised by the order. C-B1's tests run on stubs (C-B1.10 runs one suite on a local and a remote stub), so no contract waits on a real server. A representation added later can expose a gap in C-B1, which is then a change after M5 and goes back to him (mission R-13). Where the evidence is thin: RDF outside-change notice in git has no D-1 record; Flexo's commit mapping and MongoDB are unrun (point 18); the cost of a real `mongod` in Linux CI is counted nowhere (`mvp-cut.md`, gaps).

> **Recommendation (WP13's proposal): B.** Five of the 19 outlines name an RDF or graph store and two name Flexo (SysML v2); none names MongoDB, which is the costliest and least demanded, adds two dependencies and shares SQLite's conditional-write pattern. Its remote clause is carried by SysML v2. It gives up a literal OD-2 at first.

### 4.3 The cut, part 3: how much of mission R-9's log store is built first

The architecture puts the store outside the core; the core builds the event, its envelope and its content hash and holds the store interface (C-B3). The question is what is built beside the core (`mvp-cut.md` 3.1; unit figures are estimates).

| | A. R-9 as stated, with the default store | B. A, plus the hash link, verify and seal | C. The interface only |
|---|---|---|---|
| Built | envelope, per-event hash, store interface, a default local store partitioned by date and case, retention by whole partition, a rewrite refused | A, with each event linked to its predecessor, a verify operation, a seal for a closed partition | envelope, hash, interface; a test stand-in; no default store |
| Units (estimate) | about 2 | about 3 (the chain's increment is unmeasured: its probe was not committed) | about 1 |
| Requirements affected | none | none; an edit is then detected | R-9's long-log test shown on the stand-in only; the mission default store not met |
| Leaves out | tamper evidence beyond a recomputable hash | an outside anchor (later) | the default store |

**Item (c).** A log written without a chain cannot gain one for its past. Under A the first partitions are unchained; a later partition can start a chain (each partition's chain starts at its own first event, C-B3.8). That is the cost of A, accepted by the ACE as a consequence and brought to him here.

**Contracts touched.** C-B3 (the chain invariants C-B3.8, C-B3.9's link check and C-B3.11, each marked), C-P4 and the couplings C-K5, C-K6 only through rec 5. The cut chooses what is built first, not what C-B3 says: the contract holds the chain while rec 5 stands (4.8), whichever of A, B or C is built first. **Revision on change:** none to C-B3 from the cut; a drop of the chain is rec 5's (4.8).

> **Recommendation (WP13's proposal): A.** It is the mission's own text and default, meets R-9 and G5 as written at the least cost, and the chain is in the store, not the core. If tamper evidence on the earliest events matters to command's trust in the record, B is one more unit.

### 4.4 Rec 1: two blocks, and the metric vector as a versioned declaration

**What it says.** A lifecycle and an AICC loop only; AICC loops inside stages; no lifecycle in a step (a nested procedure is two classes joined by an observed-state guard); the vector a versioned data declaration, apart from the oracles (`trade-studies/blocks-and-metrics.md`).

**Options and costs.** A2 nesting allowed: a case's position becomes a path and the checks recursive; it leads only if the fit weight passes 0.37 (base 0.20) and the catalogue shows one outline in 19 that nests; reopen if a second outline cannot be held as two classes. A3 a general statechart engine: no tool was surveyed (gap). A4 the first mission's flat machine: no AICC loop; not reopened. Vector B2 (declaration in code): a rescope is a release, against mission G4. B3 (a pipeline convention reused): reopen only if the core needs a pipeline library. Random weights: A1 83%, A2 17%; B1 98%.

**Contracts touched.** C-P2 (C-P2.1 to C-P2.3), C-P3 (C-P3.1), C-K1 (the confirm step, C-K1.6), C-K2 (scope by stage and step, C-K2.5, C-K2.6), C-K3 (the map in the vector), C-K4, C-B2 (via C-P3.1); also the fit check's M2 and point 12.

**Revision on change.** To A2: C-P2.2 and C-P2.3 invert, C-K2.5 and C-K2.6 address nested scope, C-B5.16's position becomes a path, M2 reopens. To B2: C-P3.1 and C-K3.4 (a rescope is no longer a data change).

> **Recommendation: keep rec 1.** The fit check held every nesting in the set as two classes (M2). The one residual is that an operator sees two cases in two instances' listings (`fit-check.md`, point 12).

### 4.5 Rec 2: one narrow domain adapter

**What it says.** One interface per system: a version token per record, a conditional write, resumable observation with "cannot say, re-read", a declared consistency scope and refused-confirm outcome; outside change noticed per record; no core dependency (`trade-studies/domain-interface.md`).

**Options and costs.** D2 an interface per representation: code in the core per representation. D3 RDF as the common model: `rdflib` and `pyshacl` in the core, reversing mission R-2. D4 the first mission's store as is: unconditional writes, no refused write. Grain G-field (a comparison per field): leads only if the notice weight passes two thirds; reopen if several outlines need it by default, as `shared-pipelines` does (the eight show one). D1 leads by 1.9 and holds in 100% of random draws, though notice on MongoDB and RDF rests on unrun documentation.

**Contracts touched.** C-B1 (every invariant), C-P1 (C-P1.3, C-P1.7), C-K2, C-K3, C-B5 (C-B5.14, C-B5.15); the fit check's M14.

**Revision on change.** To G-field: C-B1.1 to C-B1.3 and C-B1.6, C-B5.14, and M14's disposition. To D2 or D3: C-B1 is rewritten and C-B1.11 and mission R-2 fail.

> **Recommendation: keep rec 2.** No outline of the eight needs field grain; record grain with a content digest holds at the cost of some safe stale refusals (M14).

### 4.6 Rec 3: a structural oracle interface

**What it says.** An oracle takes a batch of states and returns an `(n_states, k)` array of non-negative losses; names, version and tolerance are in the vector's declaration; refusals at assembly and run time; "cannot be determined" typed apart (`trade-studies/oracles.md`).

**Options and costs.** O2 a base class: leads only if the refusal weight passes 0.62 (base 0.25); an oracle written outside byoo no longer drops in. O5 a bare callable: leads only if the core-size weight passes 0.61 (base 0.15); only run-time checks. O3 scikit-learn's convention and O4 tradespace's protocol lead in none of the tests. O1's weakest cell is whether one probe call refuses enough wrong oracles (point 19, a phase 3 prototype).

**Contracts touched.** C-B2 (C-B2.1 to C-B2.4), C-P3 (C-P3.3, C-P3.4), C-K3, C-K4, C-B5 (C-B5.10).

**Revision on change.** To O2: C-B2.2 ("drops in unchanged") and C-P3.4 change. To O5: C-B2.3 and the assembly probe are removed and the refusals of C-P3 and C-B5.10 shrink.

> **Recommendation: keep rec 3.**

### 4.7 Rec 4: vocabulary from `gds-core`, no structure and no dependency

**What it says.** Borrow words where the meaning is the same and record the mapping in `terms.md` (`trade-studies/gds-core.md`).

**Options and costs.** G1 adopt the concepts as is: byoo's block and state model reimplemented on them, against rec 1 and the aim of a small core. G3 ignore it: close in score; the cost is deleting the mapping in `terms.md`. The mission excludes a dependency; a change there would be a problem-level item for the ACE.

**Contracts touched.** C-P1, C-P3 and C-K2, as a "vocabulary only" trace in each Rests on; no invariant rests on it.

**Revision on change.** To G3: three Rests on lines lose their vocabulary note and `terms.md` loses its mapping; no invariant changes. To G1: it reopens rec 1 and the structure of every part, a large revision.

> **Recommendation: keep rec 4.** It costs nothing in the contracts.

### 4.8 Rec 5: the logging form (a close call)

**What it says.** The CloudEvents envelope as is, byoo's fields as extensions (a recommendation, not a requirement); the core builds the event and its content hash; the store links events in a partition by hash and offers verify (`trade-studies/logging-form.md`, option D).

**Options and costs.** **A, no chain**: D leads A by 0.10 only; A leads if the weight on a small core (L3) passes 27.3 (base 20), if the weight on tamper evidence (L4) falls below 10.53 (base 15), or if the weight on working state staying flat (L5) passes 18.2 (base 10); one point off D on any of four cells (L1 to L4) hands A the lead; random weights D 56%, A 32%. The chain sits in the store, so choosing D does not enlarge the core; the evidence is a probe whose source was not committed (gap). B (OpenTelemetry's record) and C (build) trail by 0.5 or more. The envelope is substitutable on its own: any envelope carrying the same fields may be used (C-B3).

**Contracts touched.** C-P4 (C-P4.4), C-K5, C-K6 (their Rests on), C-B3 (C-B3.1, C-B3.4, C-B3.8, C-B3.9, C-B3.11), C-B5 (C-B5.18).

**Revision on change.** To A: C-B3.8 and C-B3.11 fall away, C-B3.9 verifies content hashes only, the paragraph "The link" and the chain clause of item (c) are removed, C-B3 is raised; item (c) no longer arises. To B or C: C-B3's envelope table is re-mapped; C-B3.4 and item (b) stand.

> **Recommendation: keep rec 5 (D), as a close call.** It costs no core line and gives tamper evidence for what command trusts. If he would rather spend nothing on the chain now, A is the cheaper contract, and 4.3 and item (c) then read together.

### 4.9 Rec 6: the MCP surface and image packaging

**What it says.** The core needs no MCP SDK (mission R-12's allowance for it goes unused); the SDK is reused as is in the surface, behind one seam; one image per class, one process per instance (`trade-studies/mcp-image.md`).

**Options and costs.** C the SDK inside the core: never first (trails by 1.7 or more); adds the SDK tree to the core, against mission R-12 and F-B4. D build the wire: an HTTP layer not studied (gap). A (1.x) against B (2.x): B leads by 0.15, too close to call, and the line is D-4's, after a spike, not an M5 decision. Packaging P2 (one process, many instances) and P3 (one generic image): P3 leads only if the weight on a class outside the repository running unchanged passes 42.9 (base 20), or the weight on evidence in hand falls below 7.7 (base 20).

**Contracts touched.** C-B5 only (C-B5.19, C-B5.21, C-B5.23).

**Revision on change.** To C: C-B5.19 inverts, the core's dependency count moves and mission R-12's measure with it. To D: C-B5.21 adds the surface's own layer. To P2 or P3: C-B5.23.

> **Recommendation: keep rec 6.** What he takes is that the mission's allowance for the SDK in the core goes unused.

### 4.10 Rec 7: core role-based access control and a typed authority interface

**What it says.** Role check as a lookup of (role, action) over the role–process coupling; the authority a typed drop-in interface (a verified identity with claims or groups, not verified, cannot be determined); the class maps claims or groups to roles; finer grain is future scope (`trade-studies/role-policy-authority.md`).

**Options and costs.** B a maintained library for the check (pycasbin, outside the core): leads only if the weight on headroom for a richer policy passes about 31 (base 10); its release was 19 months old when read. C the authority returns roles: the class's role names become the authority's. D the first mission's seam: fails mission G9 (byoo would keep assignments). Random weights: A 82%, B 18%.

**Contracts touched.** C-P5 (C-P5.2 to C-P5.4), C-K1, C-B4, C-B5 (C-B5.8, C-B5.11, C-B5.22); the boundary of the out-of-scope misfits X1, X3, X4, X6 (4.12).

**Revision on change.** To B: the invariants state behaviour, so only Rests on and phase 3's build change. To C: C-B4.5, C-B4.6 and C-P5.3 (the mapping and the unmapped identity) change, and item (a) is reread.

> **Recommendation: keep rec 7.**

### 4.11 Point 15: which set, representations and log store come first

Point 15 is the three parts of the cut, 4.1 to 4.3. The three are independent: no contract depends on 4.2, and 4.3 and rec 5 (4.8) are tied only through the chain. He may take them separately. Items (c) and (d) go with them (4.3 and 4.1, 4.2). The recommendations above are WP13's, as `mvp-cut.md` states them.

### 4.12 The misfits declared out of scope, and two residuals

Each rests on a boundary the contracts state; confirming it leaves the contracts as they are and the gap in the product. Admitting one needs the reopening in the last column (`fit-check.md` section 3).

| Id (misfit) | What is out of scope | Why | Contracts that state the boundary | What admits it |
|---|---|---|---|---|
| X1 (M1) | Independence between roles ("a person may not hold two roles") | Future scope (mission G9) | C-P5.5, C-K1.3 | A mission change admitting constraints in the role policy |
| X2 (M5) | Publication of the record to other data products | Reporting is future scope | none, rightly | The reporting direction (`notes/directions/views-and-reporting.md`) taken up |
| X3 (M7) | Delegation under mandate | Future scope (mission G9) | C-P5.5, C-B4.7 | As X1 |
| X4 (M11) | Separation of duty ("the author may not review") | A history constraint; future scope (F-B38) | C-P5.5, C-K1.4 | As X1, and a grant that reads the case's history |
| X5 (M15) | An in-sheet view | Surfaces beyond MCP and the command line are a mission non-goal | C-B5.1 | A mission change to the non-goal |
| X6 (M18) | Delegation to a named approver | As X3 | C-P5.5 | As X1 |
| X7 (M6) | A verbal approval reported by an operator, with the provenance kind "reported" | No clause can cause the kind without a new declaration form (direction 57); an ordinary action carries the quote and the actor | C-K1.5, C-K2.5, C-B3.2 | A declaration form for a report; or a reading of mission R-8 that the payload's evidence is enough |
| X8 (M17) | The approver written into the domain's attestation as the verified identity | It would join the role policy to the domain directly, which `coupling-analysis.md` 2.3 does not admit (F-B38); they are related only through the process (2.1, indirect reach) | C-B3, C-B4.3, C-P5.2 | A mission change admitting a role–domain coupling |

**What the ACE ruled on M6 and M17, and why** (`WP14-decisions.md`, 07:03). M17: the identity-filled actor parameter (R8 of the first proposal) is not admitted, because it would join the role policy to the domain directly, which the coupling analysis does not admit (the two are related only through the process); M17 is out of scope for the product and listed here with that reason, and the envelope's actor (C-B3) keeps who acted. M6: no new declaration form for a report or a start (direction 57); a report is an ordinary action whose write set is empty and whose landing is its event, if C-P2 can say so; it cannot say which action's event takes the "reported" kind, so M6 is out of scope for M5 and the gap against mission R-8 is in section 6. The start of a case (the 06:46 gap) is resolved apart from both, as an ordinary action at a lifecycle's entry (C-P2.10, C-B5.6).

**Costs of the options.** Confirm: no contract change; the product lacks the eight behaviours until a mission change. Admit X1, X3, X4 or X6: a richer role policy, which mission G9 holds as future scope (rec 7's losing option B reopens on a richer policy, 4.10). Admit X8: a role–domain coupling, a seventh coupling the matrix does not hold (`contracts/couplings.md` section 2, M-1). Admit X7: a new declaration form in C-P2 and the provenance rule of C-B3.2, against direction 57. The third reading of X7, that the payload's evidence satisfies mission R-8, changes only words in C-B3.2 and is his alone to give, since the mission is his.

**Two residuals of other dispositions** (`fit-check.md` section 3, last bullets).

- *A gate on a nonzero tolerance* (M10, point 9). The recast carries a tolerance of zero. Options: keep the recast (one home for the number, the derived kind); add a fourth improvement setting (one more rule in LB9 and one more name C-K4 may cite; no new coupling; it changes mission G4, and C-K4.3 and C-P3.5, which say three settings; C-K4.8 already names a fourth setting as his at M5); hold the threshold in the derived kind (two homes for one number, which `fit-check.md` rejects). Revision on the fourth setting: C-K4 and C-P3 raised, C-K2.4's wording and the fit check's point 9.
- *A write checked against a level's stricter shape* (M12). The recast gates the advance out of a level, as the outline does. Checking every write needs a read of the state as if the action had landed, which has no adapter side (C-B1, "Left out"; rec 2). Options: leave it a phase 3 gap; or ask rec 2's interface for an as-if read (C-B1 gains a call and C-K2, C-K3 and C-B5.14 follow).

> **Recommendation: confirm X1 to X8 as out of scope** (the fit check's and the ACE's 07:03 ruling); **keep the recast with a tolerance of zero**, since one outline needs the gate and its tolerance is inferred; **leave the as-if read a named gap for phase 3.**

### 4.13 The gap named for M5 in C-B3: no refusal type for a store that declines an append

`contracts/bindings.md` (C-B3, "Refusals" and "Gaps") names it, and `contracts/README.md` section 5 lists it. An unreachable store, or an append of unknown outcome, is read as cannot be determined (C-B3.13, safe to retry by C-B3.5). A store that definitively declines or errors has no type in F-B20's closed set: a conformance finding is a rule unmet by a declaration or state, not permitted a MUST broken, a code failure a fault in code.

| Option | Cost | Contracts and revision |
|---|---|---|
| 1. A new type in `contracts/README.md` section 5 (a store declined) | The closed set of mission R-5 and F-B20 grows by one; its extension rule requires a trace to a recorded call, which this decision would be | README section 5; C-B3 and C-B5.18 name it; C-P4, C-K5 and C-K6 drop "no type yet"; each raised |
| 2. Read it as a log outcome carried on the result, as C-B5.15 reads a refused confirm (an outcome, not a type) | No new type; the set stays closed; the result still says what happened at each step, including a landing (C-B5.18) | C-B3 refusals and C-B3.13; C-B5.18's test form; C-P4, C-K5 and C-K6 refusal lines |
| 3. Leave it open for phase 3 | A named gap in the contracts; a contract suite cannot test the case | none |

> **Recommendation: option 2.** C-B5.15 sets the precedent (the authority declined; byoo did not refuse), C-B5.18 already carries a log outcome on a landed result, and the set of refusal types stays as the mission states it. If he wants the type, option 1 is one row and the revisions listed.

## 5. The change table (WP14 R-11)

The search is `grep -l "rec n\b" contracts/*.md`; the contracts named are those whose Rests on cites the rec (the grep also matches `contracts/README.md`, which lists "rec 1 to 7" and is not a contract). A contract rests on a rec exactly as far as the rec stands (`contracts/README.md` section 4).

| Rec | What it says | Contracts that rest on it | What re-opens if he changes it |
|---|---|---|---|
| 1 | Two blocks; the vector a versioned declaration | C-P2, C-P3, C-K1, C-K2, C-K3, C-K4, C-B2 (7; `parts.md`, `couplings.md`, `bindings.md`) | The block invariants and the position (C-P2.1 to C-P2.3), the declaration of the vector (C-P3.1), the write scope (C-K2.5, C-K2.6), the oracle's declaration side (C-B2); the fit check's M2 and point 12 |
| 2 | One narrow domain adapter | C-P1, C-K2, C-K3, C-B1, C-B5 (5; `parts.md`, `couplings.md`, `bindings.md`, `surface.md`) | Every invariant of C-B1; the declared outcomes of C-P1.3; the stale test and the refused confirm (C-B5.14, C-B5.15); M14 and points 12 and 18 |
| 3 | A structural oracle interface | C-P3, C-K3, C-K4, C-B2, C-B5 (5; same four files) | C-B2.1 to C-B2.4, the declaration side of C-P3.3, C-P3.4, the oracle's typed refusals in C-B5.10; point 19 |
| 4 | `gds-core`: vocabulary only | C-P1, C-P3, C-K2 (3; `parts.md`, `couplings.md`) | The vocabulary note in each Rests on and `terms.md`'s mapping; no invariant |
| 5 | The logging form (a close call) | C-P4, C-K5, C-K6, C-B3, C-B5 (5; same four files) | The envelope and the chain (C-B3.1, C-B3.4, C-B3.8, C-B3.9, C-B3.11), C-P4.4, the base's own events (C-B5.18); item (c); points 4 and 16 |
| 6 | MCP and image packaging | C-B5 (1; `surface.md`) | C-B5.19, C-B5.21, C-B5.23; mission R-12's count; point 17 |
| 7 | Core RBAC and the authority interface | C-P5, C-K1, C-B4, C-B5 (4; `parts.md`, `couplings.md`, `bindings.md`, `surface.md`) | C-P5.2 to C-P5.4, C-K1.5, C-B4.5, C-B4.6, C-B5.8, C-B5.22; item (a); the boundary of X1, X3, X4, X6 |

The items follow the same rule. Item (a): C-P5, C-K1, C-B4, C-B5. Item (b): C-P4, C-K5, C-K6, C-B3. Item (c): C-B3. Item (d) is the cut (4.1, 4.2).

**The rule.** A contract change after M5 goes back to the chief engineer (mission R-13). A change by him at M5 to a recommendation re-opens the contracts named in the row above; each is revised by a revision unit, recorded by the ACE as an amendment in `WP14-decisions.md`, and re-reviewed fresh before the review closes (WP14 R-11, default 7). Versions count from 1.0 after M5; until then each change raises the minor (`contracts/README.md` section 3).

## 6. Findings for him and the ACE (listed, not fixed; WP14 R-12)

**Terms the contracts and the fit check use that `terms.md` lacks.** `terms.md` has none of them; each is used in the sense of the record that uses it, and none is defined for the architecture.

- Event kind and payload (C-P1.5, C-P2.9, C-B3's envelope row); `terms.md`'s "Envelope" row also lacks versions in force, kind and payload, and the roles in the actor field.
- Intake, identification, listing, working state, not evaluated (C-B5; used in `coupling-analysis.md` too).
- Consistency scope (C-B1.6; rec 2's study); canonical byte form (item (b)'s own words); partition head, seal, capability of a store, content digest, probe batch (`contracts/bindings.md`, "Gaps and terms").
- Derived kind, tier, start action, reading (of a named condition), record grain, observed-state gate (`fit-check.md` section 7).
- "Affordance" is defined as a system's declaration only; the process's declaration of an action's write scope is also called its affordance (C-B5.12; `coupling-analysis.md` 4).

**A defect in a WP13 record.** `coupling-analysis.md` numbers the action steps two ways: 1.5 (CA-24 to CA-30) has five steps, "land" as step 4 and "log" as step 5 and the estimate as step 3; section 4 has six, with "decide" as step 4, "land" 5 and "log" 6. Section 2.4 and CA-30 use both. The contracts cite steps by name.

**A tension for him.** F-B31 has the base log exactly what the policy says, nothing more; F-B34 (mission R-8) has a declared deviation always logged. C-P2.7 settles it by logging a deviation that lands even where the policy names no trigger for it, as one of the base's own events (C-P4.2, C-K5.6, C-B5.18). WP14-TIDY2 (c8bfa207) has since stated that exception in C-P4.1 (now 0.2), so the contracts agree with each other; what stays for M5 is the tension between the two F-ids. Options: keep the contracts as they now read (one declared exception to "nothing more"); or have assembly refuse a class whose policy omits the deviation event (the policy stays exact and "always" holds by refusal, at the price of a trigger in every class that declares a deviation). Contracts: C-P2.7, C-P4.1, C-P4.2, C-K5.6, C-B5.13, C-B5.18.

> **Recommendation: keep C-P2.7 with the exception in C-P4.1 as TIDY2 states it**, so that mission R-8's "always" holds with no burden on every policy.

**A gap against mission R-8.** The contracts name the provenance kind "reported" (C-B3.2) but give no way to cause it without a new declaration form (`fit-check.md` section 6; M6, X7). Options are X7's in 4.12.

**The fit check's other gaps** (`fit-check.md` section 6, by pointer): thin evidence on four of the eight outlines (inferred throughout); the as-if read and "conform" of LB12 have no adapter side; where a derived kind is computed (system or adapter) is phase 3's; the old value of a changed field is not held by the base; no outline tests the deviation expiry, the name map or the per-audience view; the operator view across two classes is unmeasured.

**Other items in the contracts, for the ACE.**

- C-B5.5: positions and versions in force are readable by any verified identity, with no role check; a class that wants more declares reads as actions. `contracts/surface.md` suggests the ACE consider saying this in the review package; it is said here.
- Three items this package first listed (C-P4.1 against C-P2.7, the matrix's version line, and `contracts/surface.md`'s stale items on the case start and deviation logging) were fixed by WP14-TIDY2 (c8bfa207) and are not findings now.
- A write a system declines for a reason other than a token mismatch: `contracts/bindings.md` (C-B1, "Refusals" and "Gaps and terms") said it had no refusal type; WP14-TIDY2 has fixed that line (C-B1 at 0.2). C-B1.7 and C-B5.15 cover it as a declared outcome (deferred, staged or compensated, named on the result), not a type, so only the choice in 4.13, option 1 (a type, if he wants one) remains.
- `WP14-scope-of-work.md`, default 3, says a change that alters an invariant raises the major; `contracts/README.md` section 3 follows the ACE's ruling of 07:03 (the minor before 1.0). The 07:03 ruling supersedes the scope's default 3 (WP14's own record, not a WP13 record).
- Gaps the contracts name and do not fill: the time slice of a partition; the partition of an event that belongs to no case; what the envelope's actor field holds for a call refused before identification; the source of the oracle's probe batch; whether an adapter can state its affordance on request; how a grant names a deviation place (C-K1.6, F-C6). Each is in `contracts/bindings.md`, `surface.md` or `couplings.md`.
