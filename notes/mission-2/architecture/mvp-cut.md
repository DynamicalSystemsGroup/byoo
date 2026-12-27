# The minimum-viable-product cut: options and a proposal for the architecture review

| | |
|---|---|
| **Status** | WP13 unit U6 (deliverable D-5 of `work-packages/WP13-scope-of-work.md`; serves WP13 G5, R-10), a record under mission D-2 (`MISSION-2.md`). **A proposal. The decision is the chief engineer's, at the architecture review (M5)** (WP13 OD1, resolved (a) in `work-packages/WP13-decisions.md`). Reviewed fresh and merged into dev at 3d7f3b11. D-2 is a proposal for the chief engineer's architecture review at M5. |
| **Why it exists** | Directions 55 to 57 aim Mission 2 at a minimum viable product with the smallest core that serves it, and the package was brought in line with them by putting three cuts to him: the catalogue fit check, the representations and mission R-9's log store (`work-packages/MISSION-2-decisions.md`, 25 Dec, 17:04). This record lays each out. |
| **Not here** | Contracts and the fit check itself (WP14); physical choices (phase 3); any change to `MISSION-2.md`. A cut that departs from the mission's text becomes a change to it only by his decision. |

**How to read it.** Three parts, each with its options (the first option of each is the mission as it stands), what each costs, and what each leaves out. The proposal comes last, under its own heading, and binds nothing. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "direction n" is as recorded in `MISSION-2-decisions.md`; "OD-2" is the mission's decision on the four representations; "F-", "LB", "CA-" and "CN-" ids are `functional.md`'s, `logical.md`'s, `coupling-analysis.md`'s and `notes/mission-2/research/concept-audit.md`'s; "RS" records are under `notes/mission-2/research/`. Terms are used in `MISSION-2.md`'s sense. Where a figure is a count from a record, the record is named; where it is an estimate, it says so and gives its basis.

**What a cost is, and what can be counted.**

- **Units** are reviewed pieces of about 600 lines or fewer (`AGENTS.md`). No record counts a unit for this work, so every unit figure here is an estimate, with its basis given in the part.
- **Core lines and core dependencies.** The architecture puts every part's representation, the log store and the surface outside the core (`logical.md` sections 3 and 5.1), and its logical need for core dependencies is none (`logical.md` section 5.1; M3 had two, `pyshacl` and `rdflib`, `concept-audit.md`, "The M3 baseline"). So none of the options below changes the core's dependency count. What an option can change is how much the contracts, hence the core's mechanism, are pushed on (named per part), and the size of the packages beside the core, which mission R-12 reports beside it. No record sizes the new core: `logical.md` states the M3 audit's lines (14,998 in all, 67 files; the 13 core block rows 3,324 lines) as today's, "not estimates", and phase 7 measures.
- **Gaps are named, not filled.** New research is a non-goal (WP13 scope).

## 1. Which catalogued systems go into WP14's fit check

**What is being cut.** Every system is already outlined as a class (WP12, accepted; `research/catalogue/`): the sixteen catalogued systems and the first mission's three installed pairings. What remains is the check of each outline against the contracts (mission D-3's "every catalogue outline checked for fit"; mission R-13 requires the outlining, which WP12 met, and that misfits be resolved in the contracts or declared out of scope), where a misfit is resolved in the contracts or declared out of scope. The outlines already record 42 misfits in all: 24 on the sixteen systems and 18 on the three pairings (`catalogue/summary.md`, the outline table; counted per row).

### 1.1 The options

| Set | Outlines | Outline text (KB) | Misfits recorded |
|---|---|---|---|
| **A. All of it** | the 16 catalogued systems and the 3 pairings | 70 | 42 |
| **B. The mission's catalogued systems** | the 16, without the 3 pairings | 54 | 24 |
| **C. A working set** | 8: `ai-evaluation` and `requirements-traceability` (the OB-CAIE and DEER pattern examples of mission G7 and R-11), `letters-of-support` (a prototype named in `MISSION-2-breakdown.md`, WP16), `work-packages` (the practice this project itself runs on), `policy-and-eligibility`, `technology-readiness-documentation`, `shared-pipelines`, `document-assurance` | 29 | 18 |

The eight of C were chosen from the records by two tests: the outline is a pattern example or a prototype the mission or breakdown names, or it carries a misfit that presses on a contract (next table). The 8 left out of B and C are `social-media-engagement`, `social-media-and-brand`, `glossaries`, `service-delivery-portfolio`, `civic-claims`, `contracts-and-operations`, `governed-work` and `games-and-education`.

### 1.2 What each costs and what each leaves out

| | A. All of it | B. The 16 | C. Working set of 8 |
|---|---|---|---|
| **Units** (estimate) | about 4: three to read the outlines against the contracts, one to write the misfit resolutions | about 3 | about 2 |
| **Basis of the estimate** | One unit per about 30 KB of outline text read against the contracts, plus one to resolve misfits. No record has run a fit check; the volume is counted, the rate is assumed; an order-of-magnitude estimate | as A | as A |
| **Core lines and dependencies** | None directly (records only; no dependency). Pressure on the contracts: all ten items in the table below | Eight of the ten (not the deviation expiry or the name map, whose evidence is in the pairings only) | Seven of the ten (also not the per-audience view), each with fewer instances |
| **Requirements and goals affected** | None: mission D-3 as written (R-13's outlining is met by WP12) | Mission D-3 as written, if "every catalogued system" means the sixteen the prior-art index catalogues (`MISSION-2.md`, Intent) | Mission D-3's "every catalogue outline checked for fit" is met for 8 of 16, a departure from its text; mission R-13's outlining is met by WP12, and its resolution of misfits reaches only what the eight raise; mission G7's "the catalogue is outlined" and the success sentence are already met by WP12, so outlining is not affected |
| **Leaves out** | Nothing | The three first-mission pairings as classes (direction 56 makes the first mission's installed pairings history); their misfits stay recorded | B's omissions, and the eight systems above: eight outlines unchecked at M5 |

The ten contract pressures the recorded misfits raise, and which set carries each (counted from `catalogue/summary.md` "The misfits, grouped", the scope's WP14 list and `coupling-analysis.md` sections 2.3 and 5):

| Pressure on a contract | Outlines | A | B | C |
|---|---|---|---|---|
| A gate on an estimated loss within tolerance (a fourth setting, or a recast; `coupling-analysis.md` section 5) | `policy-and-eligibility`, `contracts-and-operations` | yes | yes | yes (one) |
| Nesting of one lifecycle in a step of another (`blocks-and-metrics.md`, A2) | `ai-evaluation` | yes | yes | yes |
| Strictness of a domain rule set by process state; a loss that depends on the level (the scope's WP14 items) | `technology-readiness-documentation`, `pairing-scat` | yes | yes | yes |
| Per-field notice of outside change (`domain-interface.md`, G-field) | `shared-pipelines` | yes | yes | yes |
| An attestation's approver as the verified identity (`coupling-analysis.md` section 2.3) | `document-assurance`, `pairing-agentic-glossary` | yes | yes | yes |
| One store holding the record and the log (the logging policy's) | `contracts-and-operations`, `ai-evaluation`, `work-packages` | yes | yes | yes |
| A permission or a delegation the role check cannot hold (future scope) | `work-packages`, `document-assurance`, `policy-and-eligibility` | yes | yes | yes |
| A per-audience view (future scope) | `glossaries` | yes | yes | no |
| A deviation with an expiry (`logical.md` section 7) | `pairing-ant`, `pairing-agentic-glossary` | yes | no | no |
| A name map between process and domain vocabularies (the scope's WP14 item) | `pairing-ant`, `pairing-agentic-glossary` | yes | no | no |

Option C keeps seven of the ten pressures and drops the per-audience view (already future scope) and, with B, the deviation expiry and the name map. Those two remain WP14 questions the scope names; under B and C WP14 states them from the recorded misfits, with no outline to test them on.

**What deferral costs.** An outline not checked before M5 can still show a contract misfit later, and after the review a change to an interface contract goes back to the chief engineer (mission R-13). The cost cannot be counted from the records. The exposure is the outlines left unchecked (3 for B; 11 for C, the 8 systems and the 3 pairings) and the pressures only they carry (B: the deviation expiry and the name map; C: those two and the per-audience view).

## 2. Which of OD-2's four representations come first

**What is being cut.** OD-2 names RDF, SysML v2, SQLite and MongoDB, all usable, so that the contracts are made generic (stores may be remote). Mission D-6 gives each its package and an example, mission R-11 has each pass the shared contract suite and run its example through MCP and the command line, and mission R-6 has a remote store pass the suite. The domain interface (`domain-interface.md`, D1) is one protocol; no representation adds a core line or core dependency (a protocol and its refusal types; no dependency).

### 2.1 What each representation brings, from the records

| | SQLite | RDF | SysML v2 | MongoDB |
|---|---|---|---|---|
| **Dependency (outside the core)** | none: standard library (RS2 finding 1) | `rdflib`, and `pyshacl` if a shape engine is kept (D-4's) | an HTTP client; and `rdflib` for Flexo's RDF layer (RS1, "Takes") | two: PyMongo and `dnspython` (RS2 finding 2) |
| **Server needed** | none; local by construction (RS2 finding 7) | none for files in git; a graph store for a remote one (not studied) | Flexo MMS or an OMG API server, remote (RS1); a local deployment example exists in a clone (RS1 source 3), unrun here | a `mongod` or a hosted cluster byoo does not ship; none was run (RS2 finding 3) |
| **Change notice and refused write** | `data_version` as a cheap signal, a version column as the conditional write (RS2 findings 4, 6) | no D-1 record on outside change in an RDF store in git: **a gap** (`domain-interface.md`, Sources) | branch head or etag; `If-Match` as the refused write (RS1) | a version filter on the one document; change streams only on replica sets, unrun (RS2 findings 8, 9) |
| **Starting material at M3** | none: a conditional write would be new (RS2 finding 11) | 1,025 lines in the audit's RDF-package rows (CN-33 305, CN-35 158, CN-36 241, CN-59 321), starting material, not a constraint (direction 56); the rule runner (CN-34, 938) is separate | none | none |
| **Named by an outline's persistence points** | none of the 19 | An RDF or graph store, 5 of the 19: `ai-evaluation`, `contracts-and-operations` (RDF), `civic-claims` (a graph store on Flexo MMS, so also counted in the next cell), `policy-and-eligibility` (a graph store), and the first mission's pairing `ant` (Turtle); the pairing counts as evidence of need, not a constraint (direction 56); counted by reading the outlines' persistence points | 2 of the 19, Flexo MMS being SysML v2's store (RS1): `requirements-traceability` and `civic-claims`; `ai-evaluation` holds its lifecycle model in SysML v2 as a source of the class, not as a store | none of the 19 |
| **What it shows the contracts** | a local store, a row version | a graph under change in git (unstudied) | a remote HTTP store with commits: the case that satisfies mission R-6's remote store | a remote document store; its version-filter mechanism is the same pattern as SQLite's (RS2 findings 6, 8) |

### 2.2 The options

| | **A. All four** | **B. Three: SQLite, RDF and SysML v2; MongoDB later** | **C. Two: SQLite and RDF; SysML v2 and MongoDB later** | **D. One: SQLite; the rest later** |
|---|---|---|---|---|
| **Units** (estimate; per representation: its package, its example, the suite run, MCP and command line, mission R-11) | about 7 to 11 | about 5 to 8 | about 3 to 5 | about 1 to 2 |
| **Basis** | SQLite 1 to 2 (no code at M3; standard library); RDF 2 to 3 (1,025 M3 lines to rewrite, plus an example); SysML v2 2 to 3 (about ten routes, RS1; a Flexo server to run is unproven); MongoDB 2 to 3 (a real local `mongod`, which the mission's defaults require, and change streams unrun). Order-of-magnitude estimates; no record counts them. Rate assumed: about 600 lines per unit (`AGENTS.md`), so RDF's 1,025 M3 lines are about two units before its example, and a representation with no code (SQLite, a thin client of about ten routes, a `mongod` adapter) is taken at one to three units for adapter, example and suite run together | the first three rows' units | SQLite and RDF | SQLite |
| **Core lines and dependencies** | None added to the core. Beside it: `rdflib`, an HTTP client, PyMongo and `dnspython`; SQLite none | None added to the core. Beside it: `rdflib` (shared by RDF and SysML v2), an HTTP client | None added to the core. Beside it: `rdflib` | None |
| **Requirements and goals affected** | None: OD-2, mission D-6, G7, R-6, R-11 as written | Mission D-6, R-11 and G7's "over MongoDB" are not met at first. Mission R-6's remote store (SysML v2) and the pattern examples (OB-CAIE on RDF, DEER on Flexo) are served | As B, and also: no real remote store, so mission R-6's "a remote store passes the contract suite" has no real case; the DEER example (Flexo) is not built; D-6's "one example spanning systems" needs two stores of the two types | As C, and also: only one representation, so the contracts are not yet shown generic across two (OD-2's purpose); mission R-11's end-to-end pattern examples (OB-CAIE, DEER) wait on their stores |
| **Leaves out** | Nothing | MongoDB: its package, example and suite run; the one representation no outline places a system in | MongoDB and SysML v2 | RDF, SysML v2 and MongoDB |

**What deferral costs.** A representation added after M5 can expose a gap in the domain contract; a contract change then goes back to the chief engineer (mission R-13). The study's own account of where that risk sits: MongoDB and RDF notice rest on documentation and the first mission's practice, "unrun" (`domain-interface.md`, Robustness); Flexo's commit mapping and MongoDB behaviour are unrun and are a phase-3 prototype's (same, "Losing options"). A prototype settles them before M5 only if the ACE calls it (new research is a WP13 non-goal).

## 3. How much of mission R-9's log store is in

**What is being cut.** Mission R-9's clauses on the store: events append-only and immutable, schema-versioned, attributed by case, time and actor, content-hashed, partitioned by time and case, written through a store interface; retention declared; working state and response time flat as the log grows. The mission's defaults add a default store of local append-only files, partitioned by date and case, standard library only. The architecture already places the store outside the core (`logical.md` section 3.4), and the core builds the event, its envelope and its content hash and holds the store interface (LB10; `logging-form.md`). So the question is how much of the package beside the core is built for the product. The mission says **content-hashed**; a hash link between events is the logging-form study's recommendation (D) and goes beyond R-9's words.

### 3.1 The options

| | **A. R-9 as the mission states it, with the default store** | **B. A, plus the hash link, verify and seal (the study's form D)** | **C. The interface only; no default store** |
|---|---|---|---|
| **What is built** | The envelope, a content hash per event, the store interface, a default local store partitioned by date and case, retention declared and applied by whole partition, a rewrite refused, flat working state | A, and each event linked to its predecessor's hash in its partition, a verify operation, a seal for a closed partition, an optional outside anchor left for later | The envelope, the per-event hash and the interface in the core; a test stand-in behind the interface in the tests; the instance logs to a store the custodian or class author supplies |
| **Units** (estimate) | about 2 (order of magnitude: the store, its long-log probe and partition checks) | about 3 (order of magnitude) | about 1 (order of magnitude: the stand-in and the interface's contract tests) |
| **Basis** | The M3 store was 443 lines (CN-58: `records/store.py` 404, `records/batch.py` 39), 699 for the record kinds and envelope (CN-57); neither is an estimate for M4. Rate assumed: about 600 lines per unit, so a store of M3's size is about one unit and its tests and probe bring it to about two. RS4's probe held the standard-library store with a tail hash flat over 20,000 events (RS4 finding 11) | A plus the chain: its source was not committed and its line count not recorded (`logging-form.md`, Robustness: **a gap**), so the increment is unmeasured | The core's own contract tests need a stand-in in any case (`logical.md` section 3.4) |
| **Core lines and dependencies** | Same as in every option: the envelope, the hash and the interface (LB10) are the core's; no dependency. The store adds no dependency and is reported beside the core (mission R-12) | Same; the chain is in the store, not the core (`logging-form.md`, Robustness) | Same |
| **Requirements and goals affected** | None: mission R-9, G5, R-8 and the mission default as written | None beyond A; serves "a record command can trust" (Stakeholders) better: an edit is then detected (`logging-form.md`, L4) | Mission R-9's test "partitions and retention checked; a long log keeps size and latency flat" is shown only on the stand-in; the mission default (a default local store) is not met; examples cannot log out of the box; G5's "outside the instance" holds, but nothing outside the repository is built to show it |
| **Leaves out** | Tamper evidence beyond a recomputable hash (`logging-form.md`, L4 scores A 2 against D 4); a chain cannot be added to the past, though a later partition can start one (L7) | Nothing of R-9; an outside anchor (later) | Everything of the default store |

The close call is on record: the study's D leads A (no chain) by 0.10 (`logging-form.md`, Robustness) and says it would choose A if the core's budget mattered more than tamper evidence; the chain sits in the store, so choosing B does not enlarge the core.

## The cut WP13 proposes

For the chief engineer's decision at M5; each is a proposal, and the options above stand beside it.

1. **Fit check: option C, the working set of eight, before M5.** Check the eight outlines that carry the pattern examples, the named prototypes and seven of the ten contract pressures; keep the other eight systems and the three pairings outlined and read them against the contracts once those exist, any finding going back to him as mission R-13 says.
2. **Representations: option B, three first.** SQLite, RDF and SysML v2 first; MongoDB later.
3. **Log store: option A.** Mission R-9 as the mission states it, with the default local store; the hash link, verify and seal later.

**Reasons, traced to directions 55 to 57.**

- **Direction 55 (a product he can use) and direction 57 (a core as small as it can be made).** The representation and log-store cuts leave the core's size and dependency count alone; they cut the work beside it. The fit check is the one cut that can reach the core, through the contract pressures it raises: C carries seven of the ten pressures for 29 KB of the 70 KB of outline text and 18 of the 42 recorded misfits (18 of the 24 on the sixteen systems); two of the three it leaves (the deviation expiry and the name map) have evidence only in first-mission pairings, and the third (per-audience views) is already future scope.
- **Direction 56 (Mission 2 supersedes Mission 1).** The three pairings are the first mission's installed pairings; none is a mission-catalogued system. Dropping them from the check takes nothing the mission requires. The M3 lines of the RDF package are material, not a reason for RDF to be first: it is first because five of the 19 outlines (four systems and one first-mission pairing, which is evidence of need only) name an RDF or graph store, two name Flexo (SysML v2), and the OB-CAIE pattern example is outlined over it.
- **Direction 57 (examples that do double duty).** Each representation is a package, an example and a suite run, so every representation carries its example's upkeep. MongoDB is the cut because it is the costliest and least demanded: no outline places a system in it, it needs a server byoo does not ship and nothing about it has been run, it adds two dependencies, and its conditional write is the pattern SQLite's version column already proves (RS2 findings 6, 8). Its remote clause (mission R-6) is carried by SysML v2 over Flexo, and the outline of the DEER pattern places its declaration in Flexo. Representation first-ness is an order, not a removal: OD-2 stays whole, delivered later.
- **Mission R-9 and the mission default (log store).** A is the mission's own text and default; it costs the least that meets R-9 and G5 as written. The chain is store-side, beyond R-9's words, a close call in the study, and can start at a partition boundary later; deferring it costs tamper evidence, which bears on command's trust in the record (Stakeholders), and that trade is his.

**What the proposal gives up, in one place.**

- Fit-checking eight of sixteen outlines before M5, which departs from the text of mission D-3 and risks a contract misfit found after M5 (back to him).
- MongoDB's package, example and suite run at first, and with them a literal reading of OD-2's "all four" and mission D-6 and R-11.
- Tamper evidence beyond a recomputed hash at first.

**Gaps behind it.** No unit figure is measured: all are estimates from volume or M3 line figures. RDF outside-change notice in git has no D-1 record. The SysML v2 adapter's testing against a real server is unplanned (the mission's defaults say SQLite and MongoDB are tested against real local stores; nothing says how SysML v2 or RDF are tested). The cost of a real `mongod` in Linux CI, which any option that includes MongoDB needs and which `AGENTS.md` makes a gate, is not counted in any record. Whether the mission's "catalogued systems" means the sixteen or the nineteen outlines is read here from `MISSION-2.md`'s Intent (sixteen catalogued) and the research index (sixteen and three pairings); the chief engineer's reading governs.
