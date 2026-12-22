# The readings: the glossary knowledge complex and byoo's practice, read against the contracts (WP6b D-10)

| | |
|---|---|
| **Package** | WP6b-1, unit A0 (`work-packages/WP6b-scope-of-work.md`, deliverable D-10; goals G3, G4, G7) |
| **Read at** | byoo `dev` at `ba46cbcd`; the glossary knowledge complex at `/Users/z/Documents/GitHub/glossary-complex`, branch `main`, commit `5216ac9b` (read from its `.git/refs/heads/main` file; no command was run inside it) |
| **What it is** | Candidate needs for the ACE, each with a recommendation. It decides nothing, writes no entry and no code. The ACE records OD2's addition (`WP6b-1-decisions.md`, 02:29: "A0's additions come back as one more item") and the ODs at the end |
| **Abbreviations** | `GC/` is `/Users/z/Documents/GitHub/glossary-complex/`. `DC-n`, `PC-n`, `CC-n` are elements of `docs/contracts/{domain-contract,process-contract,coupling-constraints}.md`; `RR-n` rows of `docs/contracts/assembly-checks.md`; `MX-n` of `docs/architecture/logical.md`. `N-n` are WP6's (`docs/ant/needs.md`), `SN-n` WP6f's. The needs found here are `R-N1` to `R-N28`. Line numbers are those at the commits above |
| **Confidentiality** | No primer definition is copied or quoted. The complex's curated data (`GC/docs/seed-data/GS-copies/*.xlsx`) and the primer's definition files were not opened; only the licence fields of `GC/docs/primer/data/source.yaml` were read. No person of the complex is named. `dsg-ant-private`: none opened |

**Recommendation values** (the brief's closed set): *fix in WP6b-1* (base or contract amendment, outcome (ii)); *entry-side convention* (outcome (i)); *route to WP7 (D-13)*; *amendment candidate AC*; *no action*. **Blocks**: B1 (agentic entry), B2 (glossary entry), registry (B0, TS-B1), matrix (B3).

## 1. The glossary knowledge complex as a domain ontology

### 1.1 What the complex is, as read

| Aspect | What the complex states | Evidence |
|---|---|---|
| Record types | Three vertex types (audience, term, source), three edge types (trusts audience-source, uses audience-term, definition term-source), one face type (canonical definition over audience, term, source) | `GC/README.md:21-31`; `GC/CLAUDE.md:27-51`; `GC/src/kcg/schema.py:8-27`; `GC/glossary/kc/ontology.ttl:7-8,46-57,93-109` |
| The core it rests on | `kc:Element`, `kc:Vertex`, `kc:Edge` (2 boundary vertices), `kc:Face` (3 boundary edges), `kc:Complex` with `kc:hasElement`, `kc:boundedBy`, `kc:uri` | `GC/glossary/kc/ontology.ttl:59-133` |
| Fields | `name` (vertices; the property has no domain), `url`, `license`, `retrieved`, `license_page` (source), `definition_text`, `locator` (definition edge), `provenance`, `signedOffBy`, `signedOffAt` (face) | `GC/glossary/kc/ontology.ttl:10-54`; `GC/src/kcg/schema.py:77-100` |
| Value sets | `provenance` in {inferred, explicit} | `GC/glossary/kc/shapes.ttl:22-26`; `GC/src/kcg/schema.py:22` |
| Identity | Two schemes. kcg builds an id from what an element joins (`t-` slug for terms; `a__trusts__s`, `a__uses__t`, `t__defined_by__s`, `a__t__s`) | `GC/src/kcg/ids.py:1-48` |
| | The data dictionary uses counters fixed once assigned (`TRM-###`, `AUD-###.##`, `CAN-###.##`), never reused | `GC/docs/seed-data/data-dictionary.md:23-44` |
| References | Boundaries (`kc:boundedBy`): an edge to its two vertices, a face to its three edges | `GC/glossary/kc/ontology.ttl:84-118` |
| Shapes as published | per-type datatype and cardinality shapes, all optional except `provenance` (exactly one, in the value set) | `GC/glossary/kc/shapes.ttl:10-78` |
| | boundary closure over the `kc:Complex` node (SPARQL) | `shapes.ttl:80-98` |
| | edge: two `kc:Vertex` boundaries, distinct (SPARQL) | `shapes.ttl:100-119` |
| | element: at most one `kc:uri` | `shapes.ttl:121-128` |
| | face: three `kc:Edge` boundaries forming a closed triangle (SPARQL) | `shapes.ttl:130-175` |
| Rules held in code, not shapes (`kcg check`) | one edge per vertex pair; one face per triangle; topology agrees with the YAML sidecars; explicit if and only if both sign-off fields are present; definition text found word for word in a source text file (else a warning) | `GC/src/kcg/ops.py:224-270` |
| Rules held in operations | edge ends typed (`_need`); a source refused with no licence text; a definition refused with no text or locator; faces inferred wherever a closed triangle appears, always `inferred`; nothing sets `explicit` | `GC/src/kcg/ops.py:5-13,51-68,88-161` |
| Completeness | none declared. `gaps` reports uses edges in no face (a report, not a check) | `GC/src/kcg/ops.py:278-290` |
| Name and version | none: the ontology header has a label and no version; the namespace is a placeholder (`https://example.org/glossary#`); the environment's version is `0.0.0`; `knowledgecomplex` pinned at 0.2.0 | `GC/glossary/kc/ontology.ttl:1,59-61`; `GC/pyproject.toml` |
| Its own process | the curator approves trusts and uses (candidates until approved); only a person signs a face off; the assistant drafts and never signs; process and review records do not belong in the complex | `GC/CLAUDE.md:69-95`; `GC/docs/seed-data/data-dictionary.md:109,159`; `GC/docs/reviews/glossary-schema-feedback.md:74` (Q10) |

**The complex disagrees with itself in six places** (each bears on R-18's oracle and on OD-A0-2):
1. One edge per vertex pair *of any type* in kcg (`GC/src/kcg/schema.py:34-47`, `ops.py:229-235`) against *of each type* in the binding model (`GC/CLAUDE.md:49`; `data-dictionary.md:21`). Equivalent in effect, since the three edge types join three different pairs of vertex types.
2. One `definition_text` per edge in the schema (`schema.py:15-18`) against several entries per edge, each with the source's label, text and attribution, in the source's order (`GC/CLAUDE.md:38-42`; `data-dictionary.md:115-116`). The complex records that its schema lags its model (`glossary-schema-feedback.md:91`, Q22).
3. Requiredness: `build_schema` requires `name` and `definition_text` (`schema.py:10-17`); `build_corpus_schema` and the published `shapes.ttl` make them optional (`schema.py:86-96`; `shapes.ttl:10-72`); the model requires a source's `url` and `license` (`GC/CLAUDE.md:34`), which the shapes leave optional. Which builder wrote `shapes.ttl` is inferred from the matching field list, not verified.
4. Identity: derived ids (`ids.py`) against counter ids (`data-dictionary.md:23-44`).
5. Edge end types are enforced by kcg's operations only; the published shapes accept an edge between any two vertices (`shapes.ttl:100-107`).
6. The sign-off rule is in `kcg check` (`ops.py:252-257`) and in no shape.

### 1.2 The complex against the domain contract

| DC | Complex element | Reading | Need |
|---|---|---|---|
| DC-1 record types | 7 simplex types | fits with a convention: every vertex, edge and face is a record type (one type per record, N-4) | R-N1 |
| DC-1 identity | derived or counter ids | fits with a convention: either scheme is "how one record is identified"; the entry picks one | OD-A0-2 |
| DC-2 fields | the 10 datatype properties | fits: plain text fields, required or optional, unconditionally | R-N9 (entries) |
| DC-3 value sets | `provenance` | fits; with the light process it is a domain claim (DC-3, G-9), with a process that lists it as X_P it is a status (PC-2) | R-N7 |
| DC-4 references | edge to vertex, face to edge | fits with a convention: boundaries become reference fields with one target type each | R-N1, R-N2 |
| DC-5 multi-reference records | face (3 refs), definition edge (2 refs plus fields) | fits: the face is DC-5's "three or more" case, as ANT's characterization is | R-N1 |
| DC-6 edge types | trusts, uses, definition | does not fit as edges: DC-6 edges carry no fields and are no reference target (`src/byoo/assembly/domain.py:68-74`), yet the definition edge carries text and faces point at edges | R-N1 |
| DC-7 scopes | context-specific glossaries, one per audience (`GC/README.md:5`) | fits with a convention: a view derived from uses edges, not a carried scope value | R-N14 |
| DC-8 identity across scopes | none | not used | — |
| DC-9 sense and tier | shapes have SHACL's default severity; kcg splits problems and warnings | fits with a convention: the entry states sense and tier per rule; tier names bind to each paired process (RR-54) | R-N8 |
| DC-10 kinds | presence, value set, cardinality, reference resolution: fit. Uniqueness of edge per pair and face per triple: fits as `identity-unique` on the joined vertex fields (base checker exists, `src/byoo/domain/registry.py:428-433`). Edge vertices distinct: implied. Closed triangle: no kind. Boundary closure: fits as reference resolution. Sign-off if and only if explicit: no kind (conditional presence and absence) | R-N3 to R-N7 |
| DC-11 completeness | none declared; "every closed triangle has a face" is held by the operations | fits with a convention (not a rule) | R-N10 |
| DC-12 templates and guidance | none in the schema; guidance sits in the complex's skills and curation file, mixed with the assistant's voice | fits with a convention | R-N25 |
| DC-13 no process | `provenance`, `signedOffBy`, `signedOffAt` are domain fields that read like process state | fits: a field named like a status or signature is ordinary domain content unless the process lists it (DC-13 last sentence; N-10) | R-N7 |
| DC-14 name and version | none declared | fits with a convention: the entry states its own, citing the source commit (R-5 routes the slot) | R-N13 |
| DC-15 locality | the complex's own conformance module checks a change on the element and its closure (`GC/src/kcg/conformance.py:1-15,80-103`) | fits: record rules and neighbourhoods of 1 or 2 hops, once the `kc:Complex` hub is not carried | R-N4, R-N6 |
| DC-16 refusal outside X | kcg refuses a change that does not conform and saves nothing (`ops.py:40-48`) | fits | — |

### 1.3 Candidate needs from the domain reading

| Id | Need | Contract element | Evidence | Blocks | Workaround | Recommendation, with reason |
|---|---|---|---|---|---|---|
| R-N1 | Edges that carry fields and are referenced by faces | DC-6, DC-5, DC-4 (`domain-contract.md:51-52`) | `GC/glossary/kc/ontology.ttl:10-24,84-91`; `src/byoo/assembly/domain.py:68-74` (an edge has key, ends, opposes only) | B2 | each simplex type is a DC-1 record type; an edge record holds its two vertices as typed references (DC-5), a face record its three edges; no DC-6 edge type is declared | **entry-side convention**: ANT's characterization is the precedent (scope, candidate 1); nothing in the base is missing |
| R-N2 | Typed edge ends live only in kcg's operations | DC-4 target types | `GC/glossary/kc/shapes.ttl:100-107`; `GC/src/kcg/ops.py:116-161` | B2 | typed reference fields make ends part of the declaration, stricter than the published shapes | **entry-side convention**: a stated difference from the oracle (an edge between wrongly typed vertices is a finding in byoo and not in the shapes) |
| R-N3 | The closed-triangle rule is of no DC-10 or DC-11 kind | DC-10 (closed set), domain contract open point 1 (`domain-contract.md:56,105`) | `GC/glossary/kc/shapes.ttl:130-175`; `GC/src/kcg/conformance.py:57-68` | B2 | declare it a recorded exception with its reason (kind `exception`, as SCAT's SCAT-BROADER), run the complex's SPARQL shape through `conform` (WP6 OD7 (a) route), locality neighbourhood 2 (face, edges, vertices) | **entry-side convention**; becomes an **amendment candidate AC** only when a second pairing declares a rule of the same kind (open point 1's own rule). Declaring it under `reference-cardinality` with a note (N-9) would understate it |
| R-N4 | Boundary closure is stated over one `kc:Complex` node joined to every element: a hub | DC-4, DC-11 (reference resolution), DC-15 | `GC/glossary/kc/shapes.ttl:80-98`; `GC/glossary/kc/instance.ttl:7`; the SCAT vault hub in `docs/mechanics/locality.md:57` | B2; OD5 | membership in the complex is being a record of the state; closure becomes "every boundary reference resolves", neighbourhood 1; `kc:Complex` and `kc:hasElement` are not carried | **entry-side convention**: it removes the only hub, so the glossary graph is the hub-free case OD5 (a) asks to measure (`WP5f-review.md`, "Open, and routed to WP6b") |
| R-N5 | Edge vertices must be distinct | DC-10 | `shapes.ttl:108-118` | B2 | implied by typed ends (each edge type joins two different vertex types) and one type per record (N-4) | **no action**: an alignment row stating why it holds |
| R-N6 | One edge per vertex pair and one face per triangle, judged locally | DC-10 `identity-unique`, DC-15 | `GC/src/kcg/ops.py:229-241`; `GC/CLAUDE.md:49`; `src/byoo/domain/registry.py:428-433` | B2 | identity on the joined vertex fields (face: audience, term, source). Two duplicates share their vertices, so neighbourhood 2 is true; the region route must run a base checker for it to be judged by region | **entry-side convention**, dependent on N-15's fix (A9, R-11), already routed: no new base need |
| R-N7 | "Signed off if and only if explicit": a conditional presence and absence | DC-2 (presence unconditional), DC-10, DC-13, PC-2 to PC-6, PC-26, CC-3 | `GC/CLAUDE.md:50-51,75`; `GC/src/kcg/ops.py:252-257`; `GC/glossary/kc/ontology.ttl:29-44` | B2; matrix | with the light process: a domain rule as a recorded exception run through `conform`. With a process that lists `provenance` as X_P (PC-2) on a status-bearing face (PC-3, order inferred < explicit, PC-4): the move to explicit is a status change decided by a person carrying an attestation (PC-6, PC-26, RR-8), and a CC-3 threshold makes both sign-off fields required from explicit: the coupling G5 asks for, on a pairing other than SCAT's | **entry-side convention**. The "absent below explicit" half has no CC kind (CC-3 only asserts presence); it holds because only the person's status change writes the fields, and is a stated difference. **Contradiction with the scope's candidate 2:** CC-11's closed form reads a status, never an attestation, so "an explicit face is valid only with a person's attestation in X_P" is met by the status change, not by a coupling that reads the signature |
| R-N8 | Process entries name domain things, so a process can pair only with a domain that has them | PC-3/RR-48, PC-13 with N-12's new RR (R-7), PC-17/RR-51, DC-9/RR-54 | `docs/ant/needs.md:41` (N-12: "through a declared name map"); `src/byoo/assembly/pair.py:66-74`; `tests/mechanics/shapes/agentic.py:46` (`writes=("choice",)`) | matrix; B1; protocol section 9 | the pairing already holds X_P fields, operations, guards and couplings (`PairDeclaration`); a pairing-level map from a process's type, check and tier names to the domain's would let one process entry pair with several domains | **OD-A0-1**. Without a map, SCAT's and ANT's processes are refused with every other domain by RR-48 or N-12's RR, and the agentic entry pairs with all three only if instantiated per pairing. If the ACE chooses a map, it is **fix in WP6b-1**, written into N-12's amendment text by A4 (part of the OD2 item below) |
| R-N9 | Several definition entries per edge (label, text, attribution, in the source's order) | DC-2 (no list or structured value), DC-5 | `GC/CLAUDE.md:38-42`; `GC/docs/seed-data/data-dictionary.md:115-122`; sub-classes proposed as subtypes, `glossary-schema-feedback.md:86` (Q17) | B2 | an entry record type with a reference to its definition edge, an order field and optional label and attribution; the sub-class as a value-set field, not a subtype (N-4) | **entry-side convention**, if OD-A0-2 picks the binding model |
| R-N10 | Faces are inferred by the operations whenever a triangle closes; no rule says a closed triangle must have a face | DC-11, PC-13 (written types) | `GC/src/kcg/ops.py:51-68`; `GC/README.md:36` | B2 | the operations that add an edge infer faces; their actions declare the face type among their written types; a state edited outside the base (MX-8) with a missing face is accepted, as kcg's own check accepts it | **entry-side convention**; stated in the alignment |
| R-N11 | Definition text checked word for word against a source text file | DC-10 rule 3 ("every domain rule is data") | `GC/src/kcg/ops.py:141-161,258-269` | B2 | not carried: it reads a file outside the state; with OD7 (a) the worked data is synthetic | **no action**: a stated difference |
| R-N12 | Topology and sidecar agreement; at most one `kc:uri` | domain contract open point 1 (written form) | `GC/src/kcg/ops.py:242-251`; `shapes.ttl:121-128` | B2 | not carried, or a recorded `written-form` exception | **no action** |
| R-N13 | The complex states no name or version | DC-14 | `GC/glossary/kc/ontology.ttl:59-61`; `GC/pyproject.toml` (`0.0.0`) | B2; registry | the entry states a name and its own version label, and records the source commit `5216ac9b` beside the copied schema (default 12) | **entry-side convention** on R-5's slot (N-6, routed) |
| R-N14 | Context-specific glossaries look like scopes | DC-7, N-2, N-3 | `GC/README.md:5`; `glossary-schema-feedback.md:84` (Q15) | B2 | a read that takes an audience's star (its uses, trusted sources and faces); no dimension declared. A carried scope would duplicate the uses edges, and members as records are N-3 (WP7) | **no action** under OD4 (b) |
| R-N15 | Interpretations tied to the records they read, across types (protocol section 9) | DC-5, DC-12, N-5 | `docs/user-testing/protocol.md:257`; `docs/ant/needs.md:11` (one target type per reference) | B2 | one reference field per target type (term, source, face), any cardinality; a digest field per read for drift (G-14, ordinary DC-1 and DC-2 use) | **entry-side convention**; the base side is N-5, already routed to WP7 |
| R-N16 | The complex's words collide with the base's code | mission R-1; `scripts/check_vocabulary.py` | `grep -rliw` over `src/byoo` at `ba46cbcd`: term 4 files, source 8, uses 4, edge 5, definition 1, canonical 1; audience, trusts, face, provenance, locator, vertex 0 | B2 | a ruling list per word, as `docs/ant/vocabulary.md` | **entry-side convention** (default 13; scope risk 6) |

## 2. byoo's practice as the agentic process

### 2.1 What the practice is, as read

| Aspect | Practice | Evidence |
|---|---|---|
| Roles | the chief engineer (a person: decides the mission, merges milestone PRs); the ACE (an agent: approves scopes, accepts packages under the mandate, logs calls); the PM (an agent: splits, merges units into `dev`); activity-specific agents (implementer, fresh reviewer) | `ORG.md:10-36` |
| Records | scopes (status DRAFT until a recorded act), decisions quoted verbatim with the time, reviews, the driver log, the board | `AGENTS.md` ("Process"); `ORG.md:30-35,57`; `WP6b-scope-of-work.md:5-9` |
| Who writes the records | agents type them, including a person's verbal words | `work-packages/WP6b-1-decisions.md:3` ("Records typed by the agent") |
| Gates | scope approval before execution; acceptance after a fresh review; milestone merge by the chief engineer | `ORG.md:44-53`; `AGENTS.md` |
| Unit states | todo, active, review, merged, blocked | `work-packages/board.md:2` |
| Locks and set-backs | an approved scope is not edited silently, only amended; a package can be reopened by a later need | `~/.claude/skills/scope-of-work/SKILL.md:114-115`; `WP6b-scope-of-work.md:238` |
| Review | in a fresh context, never the builder's | `ORG.md:22,48` |
| Questions | problem-level only, one at a time; details become defaults approved together | `AGENTS.md` |
| Statuses as affordances | nothing forced unless a gate is declared | `notes/inputs/scat-in-practice.md:23,73` |
| Sign-off by batch | one act over many changes | `notes/inputs/scat-in-practice.md:24,73`; `docs/user-testing/protocol.md:249` |
| The sketch to replace | stageless; `decide` by a machine, with justification and log entry, both landing in X_P | `tests/mechanics/shapes/agentic.py:1-56` |

### 2.2 The practice against the process contract

| PC | Practice element | Reading | Need |
|---|---|---|---|
| PC-1, PC-32 | decisions, verbatim quotes, reviews and log lines as process records | fits: attachments that land in X_P, content opaque | R-N24 |
| PC-2 to PC-5 | package and unit lifecycles; 'blocked' | fits with a convention: X_P statuses belong to domain record types (RR-48), and a package or unit is no domain record; 'blocked' breaks PC-4's total order | R-N20 |
| PC-6, PC-8 | reopening a package; amending an approved scope | fits: a declared backward change or transition | R-N21 |
| PC-7 | the package lifecycle | fits with a convention: one stage set per instance, or stageless; several packages at once is G-6 (nested machines, deferred, `process-contract.md:107`) | R-N20 |
| PC-9 to PC-12 | the ACE decides scope and acceptance; the chief engineer merges | fits with a convention: the ACE's calls carry no person predicate (PC-21) | R-N17 |
| PC-13 | each writing action's written types | fits only with a binding per domain | R-N8 |
| PC-14, PC-15 | an approved scope locked against edit, open to amendment | fits: per-action admissibility at a status; the first entry whose locks differ per action (m1) | R-N21 |
| PC-16 | reading actions | fits | — |
| PC-17, PC-18 | "the review passed" before acceptance | fits with a convention: a guard may only ask domain checks (PC-18), so a review is an attachment, not a guard | R-N19 |
| PC-20, PC-21 | one person, several machine roles; machines never attest | fits | R-N17, R-N18 |
| PC-22 | who may approve, merge, accept | fits: permission rules by role; identity inequality (fresh reviewer) is not expressible | R-N19 |
| PC-23 | every record names its writer | fits: attribution required | — |
| PC-24 | one question at a time, plain options, no AI attribution | fits: role voice and guidance; the base reads no content | — |
| PC-26, PC-27 | the chief engineer's merge; the scope version an approval was made on | fits: one attestation by a person; the version as one more item of it | R-N22 |
| PC-28, PC-29 | findings of reviews; defaults approved together | fits with a convention: the entry declares its tiers and waiver rules, which today travel on the pairing | R-N23 |
| PC-30 | dry runs and trial vaults; agents landing planned work | fits: OD3 (a) decided, no action marked plan-mode-by-default | — |
| PC-31 | a merge lands whole | fits | — |

### 2.3 Candidate needs from the process reading

| Id | Need | Contract element | Evidence | Blocks | Workaround | Recommendation, with reason |
|---|---|---|---|---|---|---|
| R-N17 | Agents approve under a person's mandate (delegated authority) | PC-10, PC-12, PC-21, PC-22 | `ORG.md:34-35`; `work-packages/MISSION-decisions.md` (the mandate row cited by `ORG.md:34`); scope candidate 5 | B1 | the ACE's approvals are actions with no person predicate, carrying justification, log entry and a citation of the mandate (opaque attachments), allowed to the ACE's role by a permission rule; the base does not check that the mandate exists or is in force | **entry-side convention**; OD3 (a) already decided that persons attest only where the practice has them |
| R-N18 | A person's words recorded by an agent | PC-21, PC-26, PC-32, RR-77 | `work-packages/WP6b-1-decisions.md:3`; `AGENTS.md` ("quoted verbatim, with the time") | B1 | the transcription is a non-attestation attachment supplied by a machine role; the only attestation is the person's own act (the milestone merge), bound to the person outside the base (MX-2). This matches the verification and validation split (`notes/directions/undertext-capture.md:73`: a stand-in is never marked as a person's judgement) | **entry-side convention**: no base change, and the record never claims a judgement no person made |
| R-N19 | A fresh reviewer: the reviewer is not the builder | PC-22 (role-based), MX-2 | `ORG.md:22,48` | B1 | two roles (builder, reviewer) whose identities the harness binds apart; the review lands as an attachment of the acceptance decision | **route to WP7 (D-13)**: separation of duties by identity is a recorded gap; nothing in the registries needs the base to check it |
| R-N20 | Process objects with lifecycles of their own (packages, units), several at once; 'blocked' outside any order | PC-3, PC-4, PC-7, G-6 | `work-packages/board.md:2`; `process-contract.md:107` (G-6 deferred); RR-48 | B1 | the instance is one package: its lifecycle is the stage set (draft, approved, executing, review, accepted), its decisions attachments; 'blocked' is a field or a reading of "waits on", not a status | **entry-side convention**; G-6 to **WP7 (D-13)** as a note |
| R-N21 | Per-action locks and reopening (the m1 assessment) | PC-6, PC-8, PC-14, PC-15; SCAT's `coupling.reopened()` | `packages/scat-tools/src/scat_tools/coupling.py:303-311`; `WP5f-review.md:184-186`; `~/.claude/skills/scope-of-work/SKILL.md:114-115`; `WP6b-scope-of-work.md:238` | B1 | the entry declares its locks per action in the admissibility table and its set-back as an explicit backward status change or transition; it never asks SCAT's `reopened()`, which only SCAT's instance calls | **no action** (default 9): m1 has no consumer in the registries; a D-13 note to WP7 |
| R-N22 | One sign-off over many landed actions | PC-26, PC-32 | `notes/inputs/scat-in-practice.md:24`; `docs/user-testing/protocol.md:249` | B1 | a sign-off action whose attestation names the batch (trajectory ids or a version) in opaque content; the base does not link the attestation to the records | **entry-side convention**; the surface side is WP6f's |
| R-N23 | Attribute citations name tiers and waiver rules, which are not in the process ontology | PC-28 ("declared by the process ontology"), mission R-13, scope default 4 | `packages/ant-entry/src/ant_entry/attributes.py` ("tier", "waiver rule" citations); `src/byoo/assembly/__init__.py:64-72` (`Pairing.tiers`, beside `process`) | B1; registry; A5 | — | **fix in WP6b-1**: the attribute element (A4) and its refusal (A5) must say where a citation of a tier or waiver rule resolves, and a process registry entry must carry its tiers. Part of the OD2 item |
| R-N24 | Undertext and Capture as content of the justification and log attachments | PC-32; SN-19 | `notes/directions/undertext-capture.md:22-31,62,105`; scope default 8 | B1 | a sealed trace's manifest or reference as attachment content; notarized and witnessed as two optional attachments, never one; a machine's notarized statement stays a non-attestation attachment (PC-21) | **no action** beyond SN-19 (R-9, routed): a manifest held as a mapping needs it. No adapter (default 8) |
| R-N25 | Templates and guidance mixed with the assistant's voice in the complex's skills | DC-12, PC-24 | `GC/.claude/skills/element-construction/SKILL.md` (by name; its role split was not read line by line); `GC/CLAUDE.md:79-95` | B2 | record guidance in DC-12 and role wording ("the assistant never signs off") as role voice and a permission rule of the process | **entry-side convention**, as SCAT's split (`domain-contract.md:58`) |

### 2.4 The attribute schema: what the readings ask of it

Amendment 1's four questions (`work-packages/MISSION-amendment-1.md:15-16`) become keys under default 4. The readings add:

| Id | Need | Evidence | Blocks | Recommendation, with reason |
|---|---|---|---|---|
| R-N26 | Optional keys beyond the four: when to choose the process (mission R-13 says "when and why"; the four questions say what it is), and how much of the work a person underwrites | `MISSION.md:89`; `notes/directions/undertext-capture.md:56` | B1; WP8 | **no action**: default 4 already allows further keys; the entries may state them |

The agentic entry can answer the four from its declarations: who acts (the machine roles of section 2.1 and one person role); what a decision carries (justification, log entry, mandate citation); how deep review goes (a fresh review per unit, the ACE's verification per package); what is signed and by whom (the milestone, by the person). Each answer cites roles, actions and attachments; the review depth also cites tiers, hence R-N23.

## 3. Locality, the levers and coupling locality

| Id | Need | Contract element | Evidence | Blocks | Recommendation, with reason |
|---|---|---|---|---|---|
| R-N27 | Couplings are judged whole, though the glossary's coupling (R-N7) is record-local by nature | DC-15 (last sentence), CC-7(c), OD5 (a) | `WP5f-decisions.md:16` (09:27 (2)); `docs/contracts/domain-contract.md:61` | matrix | **route to WP7 (D-13)**: OD5 (a) keeps couplings whole; record the glossary coupling as the first record-local case |
| R-N28 | A lever is wanted only if the hub-free glossary graph shows the region check slower than the whole | DC-15; the three levers of 10:01 | `WP5f-decisions.md:20`; `docs/mechanics/locality.md:57`; R-N4 | B2 | **no action** now (OD5 (a)): the glossary rules reach at most 2 hops (R-N3, R-N6) once the hub is dropped; B2 measures and records times |

The glossary rules' localities, as read (B2 states and tests them): field presence, value set and reference cardinality: record; reference resolution (closure, R-N4): neighbourhood 1; identity of edges and faces (R-N6): neighbourhood 2; closed triangle (R-N3): neighbourhood 2; the sign-off rule (R-N7), as a domain rule: record.

## 4. The nine cells

Rows: the domain entries. Columns: the process entries (heavy is SCAT's instance, light is ANT's, agentic is WP6b's). "Meaning" says whether the practice shows the pairing used or wanted. "Likely outcome" is read from the RRs as they stand plus OD2's approved set, under OD-A0-1 (b) (no map); it is a reading, not a test.

| Domain \ process | Heavy (SCAT's) | Light (ANT's) | Agentic |
|---|---|---|---|
| **SCAT** | meaning: native. Assembles today, with SCAT's couplings (CC-3, CC-4, CC-6) | meaning: review sweeps and batch sign-off over coded vaults (`scat-in-practice.md:24,73`). Likely refused: N-12's RR (ANT's written types), RR-54 (tier names) | meaning: agents did the bulk of SCAT coding (`scat-in-practice.md:14`); protocol section 9 needs it. Assembles if instantiated with SCAT's types; no coupling needed |
| **ANT** | meaning: weak (ANT forbids unattributed canonical writes, which heavy meets, but its records carry no lifecycle). Likely refused: RR-48 (SCAT's status-bearing types), N-12's RR | meaning: native. Assembles today, no coupling (CC-1) | meaning: an agent drafting readings under justification. Assembles if instantiated with ANT's types and tiers; no coupling |
| **Glossary** | meaning: the complex's own curation is heavy-human-like (curator approves, only a person signs off; `GC/CLAUDE.md:69-95`); protocol section 9 needs it. Likely refused: RR-48, N-12's RR | meaning: batch ingest of definitions with one confirmation; protocol section 9 needs it. Likely refused: N-12's RR, RR-54 | meaning: the motivating case, the glossary schema with a process imposed on it (`MISSION-decisions.md:44`, 19:14). Assembles if instantiated with the glossary's types; the coupling of R-N7 (CC-3 on the sign-off fields from explicit) is the natural G5 coupling |

Couplings each cell needs: only glossary x agentic (and glossary x heavy, if it assembled) has a law of X_P over X_D, R-N7's; the others need none, so they assemble with no coupling or are refused by name (mission G6). **Contradiction to flag:** protocol section 9 (`docs/user-testing/protocol.md:255`) asks for heavy and light with the glossary; without OD-A0-1 (a) both are refused, and the scenarios fall back as section 10 allows.

## 5. The glossary complex's licence and provenance facts (constraints on OD7's worked data)

| Fact | Evidence |
|---|---|
| No licence file at the repository's root | `ls` of `GC/` (README, CLAUDE.md, pyproject.toml, uv.lock, docs, glossary, src, tests; no LICENSE or COPYING) |
| The schema may be copied freely; it is the main thing | `work-packages/MISSION-decisions.md:44` (19:14) |
| Definitions may be copied word for word for private use only, with each source's licence facts recorded; public use is undecided until a public release | `GC/CLAUDE.md:73` |
| The primer's data holds about 2,100 definitions copied from public glossaries; the repository is private and the data is for curation, not redistribution | `GC/docs/work-packages/WP1-pr-description.md:18`; `GC/docs/work-packages/WP1-review.md:90` |
| The primer's recorded licence facts, per source (paraphrased): one CC BY 4.0 web glossary; one US defence document marked approved for public release; one NASA handbook with no licence statement found; three W3C documents with "all rights reserved" notices; SEBoK under non-commercial terms; scikit-learn under BSD 3-Clause. Whether each permits republication in byoo is OD7's slice, not decided here | `GC/docs/primer/data/source.yaml:2-44` (licence fields only) |
| Of 57 seed sources, a licence is recorded for 2, copied from the primer and not rechecked | `GC/docs/seed-data/data-dictionary.md:79,191` |
| The curated data folder is empty (`{}` in each of the seven files); the curated rows live in a spreadsheet and its copies, not opened | `GC/glossary/*.yaml`; `GC/CLAUDE.md:22` |
| The core vocabulary (`https://w3id.org/kc`) comes from `knowledgecomplex` 0.2.0; its licence was **not verified** (its repository was not read) | `GC/glossary/kc/ontology.ttl:59-61`; `GC/pyproject.toml` |
| The glossary namespace is a placeholder (`https://example.org/glossary#`) | `GC/glossary/kc/ontology.ttl:1` |

So the worked data (OD7 (a)): synthetic records in the complex's form, plus at most a slice from a source whose recorded licence the ACE judges to permit republication; no primer definition, seed row or literature-review content.

## 6. For the ACE

**Counts by recommendation (28 needs).** Fix in WP6b-1: 1 (R-N23), plus R-N8 if OD-A0-1 (a). Entry-side convention: 17 (R-N1, R-N2, R-N3, R-N4, R-N6, R-N7, R-N9, R-N10, R-N13, R-N15, R-N16, R-N17, R-N18, R-N20, R-N22, R-N25, and R-N8 under OD-A0-1 (b)). Route to WP7 (D-13): 2 (R-N19, R-N27), with D-13 notes also from R-N20 (G-6) and R-N21 (m1). Amendment candidate AC: 0 now (R-N3 becomes one only if a second pairing needs its kind). No action: 8 (R-N5, R-N11, R-N12, R-N14, R-N21, R-N24, R-N26, R-N28).

**The OD2 addition, as one item.** (1) R-N23: the attribute element states that a citation may name a tier or a waiver rule, resolved against the tiers the process entry carries, and a process entry carries its tiers. (2) Only under OD-A0-1 (a): R-N8, a pairing-level name map from the names a process entry uses (written types, status-bearing types, guard checks, tier names) to the domain's, written into N-12's amendment text, with RR-48, RR-51 and RR-54 read through it. Nothing else found here needs the base or the contracts to change.

**Open decisions the readings raise.**
- **OD-A0-1. How do process entries pair with domains they were not written for?** (a) A name map on the pairing declaration (one more amendment in WP6b-1, A4 and A5). (b) No map: the agentic entry is instantiated per pairing by its own bundle; heavy and light are refused with every other domain by name, and the scenarios' fallbacks apply. (c) As (b), and the matrix records the refusals as the expected separability result.
- **OD-A0-2. Which glossary schema does the entry carry?** (a) kcg's published schema at `5216ac9b` (one definition text per edge), with the six disagreements of section 1.1 stated. (b) The binding model of `GC/CLAUDE.md` section 3 (entries per definition, R-N9), with the published shapes as the oracle where they agree. (c) Both, as two versions of one entry, which also exercises R-21's side-by-side versions.
- **OD-A0-3. Is a pairing an item of the registry?** Operations, tiers, guards, couplings and X_P fields live on the pairing (`src/byoo/assembly/__init__.py:64-72`, `src/byoo/assembly/pair.py:66-74`), not on either entry. (a) Pairings are a third list, found by the two entries' names and versions (an input to TS-B1). (b) Pairings live with the matrix (B3), and the registries hold entries only.
- **OD-A0-4. What is R-18's oracle?** (a) The published `shapes.ttl` only, with kcg's code rules (R-N6, R-N7, R-N11, R-N12) as stated differences. (b) The shapes plus `kcg check`'s rules, run by reading the complex's code, never inside it.

**Anything contradicting the scope or the records.** (1) The scope's candidate 2 (a coupling reading a person's attestation) is not in CC-11's closed form; R-N7 meets it by a status change plus CC-3. (2) The scope's candidate 3 calls every closure rule local; boundary closure as published is global through the `kc:Complex` hub, and is local only under R-N4's convention. (3) PC-28 says the process ontology declares tiers; the code holds them on the pairing (R-N23). (4) Protocol section 9 needs heavy and light with the glossary, which N-12's RR will refuse unless OD-A0-1 (a). (5) The complex's schema lags its own binding model (section 1.1; `glossary-schema-feedback.md:91`).

**Not verified.** Which builder generated `GC/glossary/kc/shapes.ttl`; the licence of `knowledgecomplex`; the line-level content of the complex's skills (read by name only); how a field listed as X_P is read by `conform` when a domain rule also reads it (R-N7, for B2 to test).
