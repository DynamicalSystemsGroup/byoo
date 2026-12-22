# TS-F5: the export forms

Question: TS-F5
Script: tsf5_scoring.py
Decision: pending

Status: a study for the ACE. It recommends and records no decision. Prepared 2026-12-21 (WP6f unit U2). Weights and scores are the analyst's proposals. The ACE decides TS-F5 at the decision gate after the studies (`WP6f-decisions.md`, 21:30) and records it there.

## Question and scope

In what forms, and by what means, does the operating surface export an instance's data products (F-11, D-6, unit U10)? Two forms are required by amendment 3 (default 2) and the scope: **Turtle**, the canonical model, and **Markdown**, for reading. The study has two stages, as TS-2 with TS-4 and TS-5 have:

- **(a) How the two required forms are made.** This covers which serialiser and which writer, so that the product agrees with the state, carries provenance, reads well with nothing else at hand, is byte-repeatable with a manifest, and is kept current.
- **(b) Whether a further form is added** that carries X_P (the Evidence layer of amendment 3's reference shape) in standard evidence vocabularies. It is scored under stage (a)'s leading alternative.

**The ACE's ruling binds stage (b).** "The X_P vocabulary study stays in WP6b; TS-F5 uses its mapping and does not redo it" (`WP6f-decisions.md`, 21:30, ruling 2; scope finding 5, default 8). **WP6b's mapping has not landed.** On `dev` at `8f582a20` there is no WP6b scope, branch or file. The only records of the question are the 10:49 row of `MISSION-decisions.md` (options: mapping and export, native, or own terms), amendment 3's reference shape and default 2, and `notes/directions/undertext-capture.md`. Stage (b) therefore scores the candidate vocabularies **on their published specifications only**, as the brief directs. It writes no mapping of byoo's records to any of them. Where a cell needs a mapping to exist, it says so.

Requirements the study scores against, at the functional and logical level only:

- **R-16 (F-11).** The Turtle and Markdown products state the state version, equal a fresh read of the records at that version, carry each landing's actor, role, time and justification or signature, and state statuses as they are. After each landing the product is at the new version with no step by the user in between. The same state exported twice gives the same bytes, and a build manifest lists each output's fingerprint. A failed build leaves the previous product whole.
- **The user-side bar** (WP6c, not fitted to this design). UC-27: the product equals the records at its stated version, with the trajectory's provenance, and is current after every landing. UC-1c: a reader who has only the product names, for three entries, the landing that made each (who, role, time) and its justification or signature. UC-13: such a reader can say each entry's status, its standing or waived findings, and its origin. UC-26: nothing partial is presented as whole.
- **The practice study, section 5 item 4:** "One deletable built output with a fingerprint manifest, byte-repeatable builds, and an atomic swap." Section 2 records that real use kept "a manifest fingerprinting inputs and outputs".
- **No process content (G2, R-4, R-5).** The export's form is derived from the declarations. No pairing word sits in the exporter.
- **Reuse before build** (`notes/architecture-practice.md`), including the decisions already made: TS-3 (WP2) and TS-5 (WP5d), whose serialisation decision is W1: "rdflib's Turtle serializer as it is (pinned by `uv.lock`), with instants as typed `xsd:dateTime` in the `+00:00` form" (`WP5d-decisions.md`, 2026-12-20 17:55, as summarised in `ts5-records-store-layout-serialisation-and-command.md`).

Out of scope: exports beyond Turtle and Markdown (CSV, JSON, a notebook, a static site), which the ACE made D-13 candidates (ruling 6; practice study section 5 item 5). Also out: the privacy gate and the agent run report (D-13), the store (TS-F2), and how staleness is shown in the product (F-10, U7), which the writer will carry but this study does not design.

## Desk research

**What byoo already has.** The records store writes one Turtle file per record through rdflib's serializer (TS-5, L3 and W1). Under the locked rdflib a write, read and re-write gives the same bytes (TS-5's W1 basis and its revisit trigger). TS-3's spike found rdflib's Turtle and JSON-LD unstable once blank nodes are used, and found canonical N-Quads (RDFC-1.0, a W3C Recommendation of 2024-05-21) the only form stable with blank nodes (TS-3, rows B to D). The records carry what UC-1c and UC-13 ask: the trajectory records per landed action the action, the acting identity and role (MX-9; PC-23 attribution), with signatures (PC-26, identity, role, time) and waivers (PC-29) in X_P (PC-1). The base's own terms name them (WP5d's record kinds). The locked rdflib is 7.6.0 (BSD-3-Clause, released 2026-02-13). It ships a `PROV` namespace (`rdflib.namespace.PROV`, checked in this worktree's environment) and no EARL namespace. Jinja2 3.1.6 is already in `uv.lock`.

**What the pairings have** (read only, by path). SCAT's export (`scat_tools/export.py`) writes edge tables as CSV and generated Markdown "only when called", and rewrites a file only when its content differs. SCAT's report (`scat_tools/report.py`) builds a notebook from an outline and says that nothing in it records who wrote a text: "that is what the repository's history is for". ant-rdf (`src/ant_rdf/wiki.py` at `d71b34e`) generates a hyperlinked Markdown wiki of cases, actants, perspectives and concepts. A search of the file found no actor, attribution, waiver or provenance terms. Both read their own pairing's data, not byoo's records at a state version.

**Generators found and dropped.** pyLODE 3.6.1 (2026-11-06, BSD-3-Clause) is "an OWL ontology documentation tool". It documents ontologies, SKOS vocabularies and SHACL shapes as static HTML. It does not render instance records or their provenance, and it writes no Markdown, so it is not an alternative. It could later render a pairing's declarations as a companion page (a D-13 idea, not scored).

**The evidence vocabularies (stage b), on their published specifications.**

1. **PROV-O** is a W3C Recommendation of 2013-04-30. An `Activity` is associated with an `Agent`, and the qualified form (`qualifiedAssociation` to an `Association` with `hadRole` and `hadPlan`) names the role an agent played. `wasGeneratedBy`, `used`, `startedAtTime` and `endedAtTime` place entities and times. A landing reads naturally as an activity, the actor as an agent in a role, and the justification as an entity the activity used. Statuses and findings are not PROV's concern.
2. **EARL 1.0 Schema** is a W3C Working Group Note of 2017-02-02, not a Recommendation. An `Assertion` links an assertor, a subject, a criterion, a result (`passed`, `failed`, `cantTell`, `inapplicable`, `untested`) and a mode (`automatic`, `manual`, `semiAuto`, and others). Its modes are the ADCS demo's line between a tool's verification and a person's validation, which PC-21 already draws (`undertext-capture.md`).
3. **P-Plan** 1.1 (2013-09-17, Garijo and Gil) extends PROV with plans made of steps and variables, and links executions to steps (`correspondsToStep`). Its published licence is **Creative Commons Attribution-NonCommercial-ShareAlike 2.0**. That does not stop anyone using its IRIs, but it is a mark against republishing or extending the vocabulary in a public, possibly commercial, product. Rendering a process declaration as a plan is the closest of the four to carrying process content.
4. **GSN.** The GSN Community Standard v3 (SCSC Assurance Case Working Group, May 2021, CC BY 4.0) is a graphical notation with no standard RDF form. OMG's SACM is the standard metamodel: 2.3 formal in October 2023, 2.4 in beta, and its RDF is metadata about the specification, not a vocabulary for instances. OntoGSN (fortiss, CC BY 4.0 and MIT, `https://w3id.org/OntoGSN/`) is a research formalisation of GSN v3 in OWL. GSN is therefore folded into X2 as optional, and not scored alone. A GSN rendering needs claims and arguments that no current pairing states (compare scope finding 1 on UC-23's third case).

**Another form the study found: RO-Crate.** RO-Crate 1.3.0 (released 2026-06-22, Apache-2.0) packages research data with one JSON-LD metadata file describing the files, with provenance of entities. Its Python library `rocrate` 0.17.0 (2026-12-02, Apache-2.0) depends on requests, arcp, jinja2, python-dateutil and click. It is a packaging standard read by research repositories, not an evidence vocabulary. It is scored in stage (b) because a data product with a manifest is close to what it does. Whether its terms carry a per-file fingerprint was not checked.

No measurement spike was run. The serialiser's byte behaviour is already measured (TS-3 spike; TS-5 W1). The stage (b) cells that would need a measurement need a mapping first, and the ruling leaves the mapping to WP6b.

Stability records (access date 2026-12-21, from the pages listed under Sources; thresholds as WP2 default 8).

| Item | Released | Maintained | Licensed | User base | Accessed |
|---|---|---|---|---|---|
| rdflib (W1, W2, X0 to X2) | 7.6.0 on 2026-02-13 | as recorded in TS-3 and TS-5; locked in `uv.lock` | BSD-3-Clause | pySHACL dependency; recorded in TS-3 | 2026-12-21 |
| Jinja2 (W2) | 3.1.6 on 2025-03-05 | repository pushed 2026-12-20 | BSD-3-Clause | 11,855 stars | 2026-12-21 |
| scat-tools renderers (W3) | none (TS-1 record) | in byoo at `ae1ba7d` | no licence file (TS-1 record) | the authors | 2026-12-21 |
| ant-rdf wiki (W3) | none (TS-2, TS-5 records) | `d71b34e` | Apache-2.0 SPDX header in the file | the authors | 2026-12-21 |
| PROV-O (X1, X2) | W3C Recommendation 2013-04-30 | W3C | W3C document licence | wide (a Recommendation) | 2026-12-21 |
| EARL 1.0 (X2) | W3C Working Group Note 2017-02-02 | the group's charter has ended | W3C document licence | the ADCS demo among others | 2026-12-21 |
| P-Plan (X2) | 1.1, 2013-09-17 | no later release found | CC BY-NC-SA 2.0 | research use | 2026-12-21 |
| RO-Crate (X3) | 1.3.0 on 2026-06-22; rocrate 0.17.0 on 2026-12-02 | active | Apache-2.0 (spec and library) | research repositories | 2026-12-21 |

Marks against the thresholds: **Jinja2 fails the release threshold** (no release in 12 months), though its repository is active and it is in the lock. **The SCAT and ANT renderers fail the release threshold, and scat-tools fails the licence threshold** (as recorded in TS-1, TS-2 and TS-5). **P-Plan's licence is non-commercial**, a mark for a public product. EARL is a Note, not a Recommendation. The rest pass.

## Alternatives

Stage (a), how the two required forms are made:

| ID | Alternative | Version | Kind |
|---|---|---|---|
| W1 | rdflib's Turtle serialiser as TS-5 decided, over one read of the records at a stated version, plus a Markdown writer of our own (standard library, generic over the base's record kinds and the declarations), a manifest of sha256 fingerprints, and a build in a fresh folder swapped in whole | rdflib 7.6.0; ours | reuse plus build |
| W2 | rdflib's Turtle as W1, with the Markdown rendered by generic Jinja2 templates | rdflib 7.6.0; Jinja2 3.1.6 | reuse plus build |
| W3 | The pairings' own renderers as they are: SCAT's export and report, ant-rdf's wiki | scat-tools `ae1ba7d`; ant-rdf `d71b34e` | reuse as is |

Stage (b), a further form for X_P, under W1:

| ID | Alternative | Basis | Kind |
|---|---|---|---|
| X0 | No further form: the Turtle in byoo's own terms, read through W1's Markdown | the records as they are | reuse as is |
| X1 | A PROV-O graph beside the Turtle: each landing an activity with a qualified association naming the agent, its role and the time, and the justification or signature an entity it used | PROV-O, W3C Recommendation | build (the mapping is WP6b's) |
| X2 | PROV-O with EARL and P-Plan, as in the ADCS demo: findings and signatures as EARL assertions (automatic, manual), the process as a P-Plan plan, GSN optional | PROV-O, EARL Note, P-Plan 1.1 | build (the mapping is WP6b's) |
| X3 | The product packaged as an RO-Crate: one JSON-LD metadata file describing each output, with package-level provenance | RO-Crate 1.3 | reuse, or build through rdflib |

The scope's candidates are all here. Turtle and Markdown are required, and stage (a) settles how they are made. "X_P in standard evidence vocabularies (PROV-O, EARL, GSN, P-Plan)" is X1 and X2, with GSN inside X2 for the reason above. "Others the study finds" is X3, with pyLODE dropped. "Reuse of existing serialisers (TS-3, TS-5)" is W1's Turtle half, and every stage (b) form is written by the same serialiser. TS-3's canonical N-Quads (its alternative D) is kept as W1's fallback for blank nodes rather than scored as a third required form.

## Criteria and weights

The scope's seven criteria are C1 to C7 in stage (a) and D1 to D7 in stage (b). Added: **C8** (dependency weight and reversibility), which WP2's studies carry. **D8** (legible in standard terms outside byoo), which is the point of the 10:49 direction and amendment 3's default 2, and which the scope's criteria do not otherwise reward. **D9** (vocabulary stability, and whether a mapping is ready), which is R-20's stability requirement applied to vocabularies and is where the ACE's ruling on WP6b's mapping enters. The weights are the analyst's proposals and are the ACE's to change.

Stage (a):

| ID | Criterion | Weight | Cites | Reason |
|---|---|---|---|---|
| C1 | Agreement with state and trajectory | 0.18 | UC-27, R-16, UC-26 | a product that disagrees with its state is a wrong result shown as right |
| C2 | Provenance per landing | 0.12 | UC-1c, UC-1d, R-16, MX-9, PC-23, PC-26 | who, role, time and why, per landing |
| C3 | Readable by a reader with only the product | 0.15 | UC-13, UC-1c (ii), UC-8 (iv) | the reader outside the session is the user of the product |
| C4 | Byte-repeatable with a manifest | 0.14 | practice study section 5 item 4, R-16 | same state, same bytes, fingerprints listed |
| C5 | Kept current as actions land | 0.10 | UC-27, UC-1d (iii), R-16, amendment 3 CA/CP | republished at each landing, a failed build leaving the last one whole |
| C6 | Holds no process content | 0.15 | G2, R-4, R-5, mission R-15 | the exporter must serve a third pairing unchanged |
| C7 | Reuse of existing serialisers | 0.10 | TS-3, TS-5, `architecture-practice.md` | the decided serialiser first |
| C8 | Dependency weight and reversibility | 0.06 | mission R-12 | added: what it costs to carry and to leave |

Stage (b):

| ID | Criterion | Weight | Cites | Reason |
|---|---|---|---|---|
| D1 | Agreement with state and trajectory | 0.15 | UC-27 | a derived graph is one more thing that can disagree |
| D2 | Provenance per landing | 0.15 | UC-1c, MX-9 | the evidence layer's job |
| D3 | Readable by a reader with only the product | 0.12 | UC-13 | including a reader outside byoo |
| D4 | Byte-repeatable with a manifest | 0.10 | practice study section 5 item 4 | the further form must hold R-16's bar too |
| D5 | Kept current as actions land | 0.06 | UC-27 | a further output rebuilt at each landing |
| D6 | Holds no process content | 0.12 | G2, R-5 | a mapping of the base's record kinds, never of a pairing's |
| D7 | Reuse of existing serialisers | 0.08 | TS-3, TS-5 | the same writer |
| D8 | Legible in standard terms outside byoo | 0.12 | `MISSION-decisions.md` 10:49; amendment 3 default 2 and reference shape | added: the direction this stage exists for |
| D9 | Vocabulary stability and a mapping ready | 0.10 | R-20; `WP6f-decisions.md` 21:30 ruling 2 | added: a vocabulary's standing, and that the mapping is WP6b's and has not landed |

## Scores and reasons, stage (a)

Scores run from 1 to 5, higher is better, and the reasons are the analyst's. W1 and W2 are partly unbuilt (the Markdown writer, the manifest, the swap), and their cells say so. Their Turtle half is measured (TS-5).

<!-- scores:begin -->
| Criterion | Weight | W1 rdflib Turtle and our own Markdown writer | W2 rdflib Turtle and Jinja2 Markdown templates | W3 The pairings' own renderers as they are |
|---|---|---|---|---|
| C1 Agreement with state and trajectory (UC-27) | 0.180 | 4: both forms are written from one read of the records at one stated version, so agreement holds by construction; the Markdown writer is not built | 4: as W1: one read, two renderings | 2: SCAT's export and report read the vault, and ANT's wiki reads ant-rdf's graph, not byoo's records at a state version; neither states one |
| C2 Provenance per landing (UC-1c) | 0.120 | 4: the records already carry actor, role, time and the justification or signature (PC-23, PC-26, MX-9); the writer lists them per entry; not built | 4: as W1 | 1: SCAT's report leaves who wrote what to the repository's history by design; ANT's wiki was not found to carry the trajectory |
| C3 Readable with only the product (UC-13) | 0.150 | 4: the Markdown can be laid out for UC-13: status, findings standing or waived, origin, per entry; not built | 4: as W1, with the layout in templates apart from the code | 4: built for their own readers: SCAT's edge tables and ANT's hyperlinked wiki |
| C4 Byte-repeatable with a manifest | 0.140 | 5: rdflib's Turtle is the serialiser TS-5 decided (W1), byte-identical on write, read and re-write under the lock; our writer sorts by id; fingerprints by hashlib | 4: deterministic on sorted input, but the templates' whitespace is one more thing whose bytes must be checked | 3: SCAT's export rewrites a file only when its content differs, so a repeat changes nothing; no manifest in either |
| C5 Kept current as actions land | 0.100 | 4: a build after each landing into a fresh folder, swapped in whole, so a failed build leaves the last product (R-16); not built | 4: as W1 | 2: run only when called (SCAT's export, R-4 of SCAT); no build follows a landing |
| C6 Holds no process content | 0.150 | 5: written over the base's generic record kinds, with every name read from the pairing's declarations; no pairing word in the writer | 4: generic templates hold no pairing word, but a template per pairing would be process content, and templates invite one | 1: each is its pairing's own, by construction; a third pairing gets nothing |
| C7 Reuse of existing serialisers | 0.100 | 4: reuses the decided Turtle serialiser; the Markdown writer is ours, a few hundred lines | 3: Jinja2 is BSD-3, in the lock already (3.1.6) and its repository active on 2026-12-20, but its last release was 2025-03-05, past WP2's 12-month threshold | 2: reuse as is, but scat-tools and ant-rdf have no release, and scat-tools no licence file |
| C8 Dependency weight and reversibility | 0.060 | 5: no new dependency; either half can be replaced alone | 4: Jinja2 and MarkupSafe, both already in the lock; the templates bind the layout to the engine | 2: the surface would import pairing packages, which R-4's import rule refuses |
<!-- scores:end -->

## Result, stage (a)

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| **W1 rdflib Turtle and our own Markdown writer** | **4.35** | 1 |
| W2 rdflib Turtle and Jinja2 Markdown templates | 3.90 | 2 |
| W3 The pairings' own renderers as they are | 2.17 | 3 |
<!-- result:end -->

## Robustness, stage (a)

<!-- robustness:begin -->
Winner at the base weights: W1 rdflib Turtle and our own Markdown writer.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Agreement with state and trajectory (UC-27): 0.00 W1
- C2 Provenance per landing (UC-1c): 0.00 W1
- C3 Readable with only the product (UC-13): 0.00 W1
- C4 Byte-repeatable with a manifest: 0.00 W1
- C5 Kept current as actions land: 0.00 W1
- C6 Holds no process content: 0.00 W1
- C7 Reuse of existing serialisers: 0.00 W1
- C8 Dependency weight and reversibility: 0.00 W1

Random weights (Dirichlet(1), 50000 draws, seed 0): W1 100.0%; W2 0.0%; W3 0.0%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): W1 79.6%; W2 20.4%; W3 0.0%.
Both perturbed (50000 draws, seed 2): W1 76.0%; W2 23.9%; W3 0.0%.

Most uncertain cell (W1 rdflib Turtle and our own Markdown writer on C3 Readable with only the product (UC-13)), varied over 2 to 5:

| Score | W1 rdflib Turtle and our own Markdown writer | W2 rdflib Turtle and Jinja2 Markdown templates | W3 The pairings' own renderers as they are | Winner |
|---|---|---|---|---|
| 2 | 4.05 | 3.90 | 2.17 | W1 |
| 3 | 4.20 | 3.90 | 2.17 | W1 |
| 4 | 4.35 | 3.90 | 2.17 | W1 |
| 5 | 4.50 | 3.90 | 2.17 | W1 |
<!-- robustness:end -->

Robustness verdict, stage (a): **robust**. W1 leads at the base weights (4.35 against W2's 3.90) and wins every weight sweep from 0 to 0.80 on every criterion, 100.0% of random-weight draws, 79.6% of random score errors and 76.0% with both perturbed. W2 takes the rest. W1 still leads with its most uncertain cell (C3, readability of a writer not yet built) at 2. W1 and W2 differ only in how the Markdown is laid out. If U10 finds the layout grows past what plain code keeps readable, moving to templates is cheap, and W2's trigger covers it.

## Scores and reasons, stage (b)

Under W1. The X1 and X2 cells score each vocabulary's published specification, not a mapping: none exists (see "Question and scope").

<!-- tsf5b-scores:begin -->
| Criterion | Weight | X0 byoo's own terms only | X1 PROV-O graph beside the Turtle | X2 PROV-O with EARL and P-Plan | X3 RO-Crate package |
|---|---|---|---|---|---|
| D1 Agreement with state and trajectory (UC-27) | 0.150 | 5: the product is the records: nothing derived that could drift | 4: a derived graph, so agreement holds only if the mapping covers every landing; a test can compare it with the trajectory | 3: three vocabularies of derived terms; findings as EARL assertions must equal the findings at that version | 4: a package around the files; the content is W1's, and the crate's metadata must state the version |
| D2 Provenance per landing (UC-1c) | 0.150 | 4: actor, role, time, justification and signature per landing, in byoo's own terms | 5: a landing is an activity with a qualified association naming agent, role and time; the justification an entity it used | 5: as X1, with each signature also an EARL assertion in manual mode | 2: provenance at the level of the package (an action that made it), not per landing without a mapping of its own |
| D3 Readable with only the product (UC-13) | 0.120 | 3: with W1's Markdown a reader manages; the Turtle alone needs byoo's contracts to read | 4: a PROV reader reads who, in what role and when without byoo's contracts; statuses and findings are not PROV's to say | 4: an assurance reader sees verification against validation (EARL modes); a general reader meets three vocabularies | 3: a research-data reader or repository reads the package; its content is still in byoo's terms |
| D4 Byte-repeatable with a manifest | 0.100 | 5: no output beyond W1's | 4: rdflib writes it; qualified associations are usually blank nodes, which TS-3 found unstable, so the mapping must name them | 3: assertions and results add more structure that tends to blank nodes | 3: a JSON-LD metadata file; rdflib's JSON-LD was unstable across hash seeds in TS-3; ro-crate-py's ordering not measured |
| D5 Kept current as actions land | 0.060 | 5: nothing more to rebuild | 4: one more output in each build | 4: as X1 | 4: one metadata file more per build |
| D6 Holds no process content | 0.120 | 5: no mapping at all | 4: a mapping of the base's record kinds, not of a pairing's, holds no process content; role and action names appear only as data | 3: P-Plan renders the process declaration itself as a plan: derived, but the closest of the four to process content | 5: packaging holds no process content |
| D7 Reuse of existing serialisers | 0.080 | 5: rdflib as decided, nothing added | 4: rdflib ships the PROV namespace; the mapping code is new | 3: rdflib has PROV but no EARL or P-Plan namespace; more mapping code | 3: ro-crate-py adds requests, arcp, click and others; or written by us through rdflib |
| D8 Legible in standard terms outside byoo | 0.120 | 1: own terms only: the gap the 10:49 direction names, not legible to an assurance reader | 4: a W3C Recommendation; it says who and how, not whether a check passed | 5: the ADCS demo's set: a tool says pass (EARL automatic), a person says satisfied (EARL manual with a PROV association), which PC-21 already separates | 3: a research-data packaging standard, read by repositories; not an assurance vocabulary |
| D9 Vocabulary stability and a mapping ready | 0.100 | 4: no new vocabulary, but byoo's terms have no user beyond us | 3: PROV-O is stable (W3C Recommendation, 2013-04-30), but WP6b's mapping has not landed and the ACE ruled that WP6f makes none | 2: EARL is a W3C Working Group Note (2017-02-02), P-Plan 1.1 of 2013 is under CC BY-NC-SA 2.0, GSN has no standard RDF form, and WP6b's mapping has not landed | 4: RO-Crate 1.3.0 of 2026-06-22, Apache-2.0; ro-crate-py 0.17.0 of 2026-12-02, Apache-2.0, before 1.0 |
<!-- tsf5b-scores:end -->

## Result, stage (b)

<!-- tsf5b-result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| X0 byoo's own terms only | 4.03 | 2 |
| **X1 PROV-O graph beside the Turtle** | **4.05** | 1 |
| X2 PROV-O with EARL and P-Plan | 3.62 | 3 |
| X3 RO-Crate package | 3.40 | 4 |
<!-- tsf5b-result:end -->

## Robustness, stage (b)

<!-- tsf5b-robustness:begin -->
Winner at the base weights: X1 PROV-O graph beside the Turtle.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- D1 Agreement with state and trajectory (UC-27): 0.00 X1; 0.17 X0
- D2 Provenance per landing (UC-1c): 0.00 X0; 0.13 X1
- D3 Readable with only the product (UC-13): 0.00 X0; 0.10 X1
- D4 Byte-repeatable with a manifest: 0.00 X1; 0.12 X0
- D5 Kept current as actions land: 0.00 X1; 0.08 X0
- D6 Holds no process content: 0.00 X1; 0.14 X0
- D7 Reuse of existing serialisers: 0.00 X1; 0.10 X0
- D8 Legible in standard terms outside byoo: 0.00 X0; 0.12 X1; 0.39 X2
- D9 Vocabulary stability and a mapping ready: 0.00 X1; 0.12 X0

Random weights (Dirichlet(1), 50000 draws, seed 0): X0 64.0%; X1 32.6%; X2 3.1%; X3 0.3%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): X0 36.6%; X1 58.4%; X2 3.7%; X3 1.2%.
Both perturbed (50000 draws, seed 2): X0 45.5%; X1 40.5%; X2 8.6%; X3 5.4%.

Most uncertain cell (X1 PROV-O graph beside the Turtle on D9 Vocabulary stability and a mapping ready), varied over 2 to 5:

| Score | X0 byoo's own terms only | X1 PROV-O graph beside the Turtle | X2 PROV-O with EARL and P-Plan | X3 RO-Crate package | Winner |
|---|---|---|---|---|---|
| 2 | 4.03 | 3.95 | 3.62 | 3.40 | X0 |
| 3 | 4.03 | 4.05 | 3.62 | 3.40 | X1 |
| 4 | 4.03 | 4.15 | 3.62 | 3.40 | X1 |
| 5 | 4.03 | 4.25 | 3.62 | 3.40 | X1 |
<!-- tsf5b-robustness:end -->

Robustness verdict, stage (b): **not robust; a tie between X0 and X1**. X1 leads at the base weights by 0.02 (4.05 against X0's 4.03) and wins 58.4% of random score errors. X0 wins 64.0% of random-weight draws and 45.5% with both perturbed (X1 40.5%). The lead goes to X0 if X1's D9 cell (a mapping ready) falls from 3 to 2, or if the weight of D1 exceeds 0.17, of D4 exceeds 0.12, of D5 exceeds 0.08, of D6 exceeds 0.14, of D7 exceeds 0.10, or of D9 exceeds 0.12 (each a small move: the totals are 0.02 apart). It stays with X1 if the weight of D2 stays above 0.13 or of D8 above 0.12. X2 wins only if the weight of D8 exceeds 0.39, and X3 never wins. Read plainly: a standard provenance graph is worth about as much as it costs, **and the deciding cell is whether WP6b's mapping exists**. That is a fact about time, not a judgement, and the ruling already says who supplies it.

## What each option would cost the chief engineer to operate hosted

No provider is assumed. Every option runs inside the surface's own service process, after each landing, and writes to wherever TS-F2's store and TS-F1's platform keep the product.

| Option | To operate hosted |
|---|---|
| W1 | Nothing beyond the service: one build per landing, in process, with standard-library hashing and a folder swap; storage for one current product and its manifest. No added package to patch |
| W2 | As W1, plus one templating library to patch (already in the lock), and templates to keep in step with the record kinds |
| W3 | Each pairing's package installed in the service and run on its own schedule. A third pairing gets no export, and he would run unreleased, unlicensed code (scat-tools) on a shared host |
| X0 | Nothing beyond W1 |
| X1 | One more output per build (about one graph the size of the trajectory), and the mapping's version to keep in step with WP6b's |
| X2 | As X1 with three vocabularies, and a licence check on P-Plan before the product is published |
| X3 | One metadata file more per build. If the `rocrate` library is used, five more packages to patch |

## Assumptions about the other studies

- **TS-F2 (store).** W1 reads the records through the layer (IF-5's read operation), not from files, so it holds under every store category. Under a versioned model store (Flexo MMS), the product's stated version is the store's commit and the layer's state version together. U10 must state both, and the manifest records them. Under plain files in git, the build's swap is a commit of the product folder, or a folder beside the store if the product is not committed.
- **TS-F1 (hosting).** Under a serverless platform with no persistent disk, the product is written to the store or an object store, not a local folder. The swap is then a write of a new version and a pointer move, which the manifest supports.
- **TS-F4 (MCP).** The export is a surface operation, reached through any adapter. It does not depend on the framework.
- **WP6b.** If WP6b's study chooses "native" standard terms (the vocabularies as the record kinds themselves), X0 and X1 merge: the Turtle is already in standard terms, and stage (b) has nothing left to add. If it chooses "own terms", X0 is its outcome. If it chooses "mapping and export", its mapping is what X1 or X2 consumes.

## Recommendation to the ACE

This is a recommendation, not a decision. The ACE decides and records the decision in `WP6f-decisions.md`.

**Stage (a): W1.** The Turtle product is written with rdflib's serialiser as TS-5 decided, from one read of the records at one stated state version. The Markdown product is written by a small writer of our own, generic over the base's record kinds, with every displayed name read from the pairing's declarations. A manifest lists the state version, the form and a sha256 fingerprint per output. Each build goes to a fresh folder and is swapped in whole after each landing, so a failed build leaves the last product. The result is robust (4.35 against W2's 3.90).

**Stage (b): no further form in WP6f now (X0), with X1 (PROV-O) as the form to add when WP6b's mapping lands.** The two tie (X1 4.05, X0 4.03). X1's lead rests on its standard reach, and its one weak cell is that the mapping does not exist and the ACE has ruled that WP6f does not make one. So WP6f delivers the two required forms, and U10 keeps the exporter open to one more output: a function from the records at a version to a graph, run in the same build, fingerprinted in the same manifest. WP6b's mapping, when it lands, plugs in there. Under default 8, if the mapping has not landed when U10 starts, the further form becomes a D-13 candidate, as the scope already says.

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| W1 | recommended | highest weighted score (4.35), robust; the decided serialiser, one read, a generic writer, a manifest and an atomic swap, no new dependency | rdflib's bytes for an exported state change under a lock bump (TS-5's W3 trigger), or a pairing's records need blank nodes; then canonical N-Quads (TS-3 D) for the fingerprinted form |
| W2 | not recommended | second (3.90); the same content with layout in templates, but one more place for pairing words, and Jinja2 has had no release in 12 months | U10's Markdown writer grows past a few hundred lines or needs per-reader layouts; or Jinja2 releases again and the ACE prefers templates |
| W3 | not recommended | last (2.17); each pairing's own renderer, readable but not over byoo's records, no state version, no provenance, no third pairing | none within WP6f: they remain the pairings' own outputs beside the surface's |
| X0 | recommended for WP6f now | second (4.03), 0.02 behind X1; adds nothing, so nothing can disagree, and needs no mapping | WP6b's X_P mapping lands on `dev`; then add X1 (or the form WP6b recommends) as a further output of W1 |
| X1 | recommended as the further form once WP6b's mapping lands | highest weighted score (4.05), not robust; a W3C Recommendation that says who, in what role and when, per landing, to a reader outside byoo | WP6b's mapping lands (then add it); WP6b chooses native standard terms (then X1 merges into X0); or WP6b chooses own terms only (then drop X1) |
| X2 | not recommended | third (3.62); the fullest assurance reading (the ADCS demo's set), but EARL is a Note, P-Plan's licence is non-commercial, GSN has no standard RDF form, and P-Plan sits close to process content | WP6b's mapping covers EARL and P-Plan, and the ACE accepts P-Plan's licence (or a replacement); or a pairing states claims that a GSN rendering needs |
| X3 | not recommended | last (3.40); a packaging standard with package-level provenance only | a reader or repository the chief engineer names requires RO-Crate; then wrap W1's output and manifest in one, which adds no content |

Consequence for other units and the mission: none for the mission. **For U10:** W1 as above, with the manifest holding the state version (and the store's version where TS-F2's store has one), the form and a fingerprint per output; one extension point for a further graph; and a test that the PROV-O namespace is not used until a mapping is decided. **For WP6b, through the PM:** TS-F5 will consume its X_P mapping as a function from records at a version to a graph, and asks that the mapping name every node, so the output stays byte-repeatable (TS-3's blank-node finding). **No dependency is added** by this recommendation.

## Open points for the ACE

1. **When must the further form land, relative to WP6b's mapping?** The scope says "a further form is added as TS-F5 decides" (F-11) and default 8 makes it a D-13 candidate if the mapping has not landed. It sets no date by which the mapping must be on `dev` for U10 to take it. This study reads "when U10 starts" as that date.
2. **GSN has no standard RDF form.** The scope names GSN among the candidate vocabularies. GSN v3 is a graphical notation, SACM's RDF describes the specification only, and OntoGSN is a research formalisation. A GSN rendering also needs claims that no current pairing states.
3. **P-Plan's licence is CC BY-NC-SA 2.0** (non-commercial). Using its IRIs is not barred, but republishing or extending it in a public product is a licence question for the ACE before X2, or any WP6b mapping that uses P-Plan, is adopted.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `uv run python docs/surface/studies/tsf5_scoring.py --check` | pass |
| WP6b's X_P mapping on `dev` | `git log`, `git branch -a` and `ls work-packages` on `dev` at `8f582a20`, for any WP6b file or branch | none found |
| rdflib ships PROV, not EARL | `uv run python -c "import rdflib.namespace as n; print(n.PROV)"` and its namespace listing | PROV present, EARL absent |
| Jinja2 locked | `uv.lock`, the `jinja2` entry | 3.1.6 |

## Sources

- [W1, W2, X0 to X2] https://pypi.org/pypi/rdflib/json accessed 2026-12-21 - 7.6.0 on 2026-02-13, BSD-3-Clause
- [W1] `docs/trade-studies/ts5-records-store-layout-serialisation-and-command.md` (Decision, row (b)) and `docs/trade-studies/ts3-serialization.md` (rows B to D) accessed 2026-12-21 - the decided serialiser, byte behaviour, blank-node finding, canonical N-Quads
- [W2] https://pypi.org/pypi/Jinja2/json accessed 2026-12-21 - 3.1.6 on 2025-03-05, BSD
- [W2] https://api.github.com/repos/pallets/jinja accessed 2026-12-21 - last push 2026-12-20, stars, licence
- [W3] byoo `packages/scat-tools/src/scat_tools/export.py` and `report.py` at `aefb4d19` accessed 2026-12-21 - only when called, rewrite when different, no attribution in the report
- [W3] ant-rdf@d71b34e:src/ant_rdf/wiki.py accessed 2026-12-21 (read by path) - the Markdown wiki, its pages
- [dropped] https://pypi.org/pypi/pylode/json accessed 2026-12-21 - 3.6.1 on 2026-11-06, an OWL ontology documentation tool, HTML output
- [X1, X2] https://www.w3.org/TR/prov-o/ accessed 2026-12-21 - W3C Recommendation 2013-04-30, qualified association, hadRole, hadPlan
- [X2] https://www.w3.org/TR/EARL10-Schema/ accessed 2026-12-21 - Working Group Note 2017-02-02, assertion, outcomes, modes
- [X2] https://www.opmw.org/model/p-plan/ accessed 2026-12-21 - P-Plan 1.1 of 2013-09-17, CC BY-NC-SA 2.0, extends PROV
- [X2] https://scsc.uk/scsc-141c accessed 2026-12-21 (by search summary) - GSN Community Standard v3, May 2021, CC BY 4.0
- [X2] https://www.omg.org/spec/SACM accessed 2026-12-21 (by search summary) - SACM 2.3 formal October 2023, 2.4 beta
- [X2] https://fortiss.github.io/OntoGSN/documentation accessed 2026-12-21 (by search summary) - OntoGSN, OWL formalisation of GSN v3, CC BY 4.0 and MIT
- [X3] https://www.researchobject.org/ro-crate/specification accessed 2026-12-21 - RO-Crate 1.3 current, Apache-2.0
- [X3] https://api.github.com/repos/ResearchObject/ro-crate/releases/latest accessed 2026-12-21 - 1.3.0 published 2026-06-22
- [X3] https://pypi.org/pypi/rocrate/json accessed 2026-12-21 - 0.17.0 on 2026-12-02, Apache-2.0, dependencies
- [all] byoo `work-packages/MISSION-decisions.md` (10:49 row), `work-packages/MISSION-amendment-3.md` (reference shape, default 2), `notes/directions/undertext-capture.md`, `work-packages/WP6f-decisions.md` (21:30, ruling 2) at `aefb4d19` accessed 2026-12-21 - the X_P study is WP6b's, the candidate vocabularies, the ADCS demo's use of them
- [all] `notes/inputs/scat-in-practice.md` sections 2 and 5 accessed 2026-12-21 - the manifest, byte-repeatable builds, the atomic swap
