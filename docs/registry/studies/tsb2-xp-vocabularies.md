# TS-B2: X_P in standard vocabularies

Question: TS-B2
Script: tsb2_scoring.py
Decision: pending

Status: a study for the ACE (WP6b-1 unit A2, deliverable D-2, requirement R-15). It recommends and records no decision. Prepared 2026-12-22 from `dev` at `ba46cbcd`. Weights and scores are the analyst's proposals and are the ACE's to change. The form is WP2's (`docs/trade-studies/README.md`, `notes/architecture-practice.md`); the scores, result and robustness blocks are written by `tsb2_scoring.py` through WP2's `tradelib.py`, imported unedited (WP6b default 1). The draft mapping table is beside it, `tsb2-mapping.md`; the worked spot-check is `spikes/tsb2/`.

## Question and scope

How can byoo's process records (X_P: the trajectory, the landings, attestations, findings and waivers, signatures, plan mode, and the machine and person split of PC-21) be expressed in standard vocabularies for provenance and assurance, so that an assurance reader outside byoo can read an instance's evidence (`MISSION-decisions.md`, 10:49; WP6b G8, "Definition of good")?

Inputs that bind the study:

- **The ACE's exclusions** (`WP6f-decisions.md` 22:15; WP6b scope, "Non-goals"): **no P-Plan** (its licence is non-commercial) and **no GSN** (no standard RDF form). They are recorded below with the reason and are not recommended. "EARL is a candidate, PROV-O the base candidate."
- **OD6 (a)** (`WP6b-1-decisions.md`, 02:29): the study, a mapping table, and a tested mapping function outside the base (unit B4 in WP6b-2).
- **WP6f's X1 is a D-13 candidate** (same record, finding 1): U10 started with no mapping on `dev`, so it builds W1 and X0. B4's function may feed X1 in WP6e if it lands before WP6e's last pass. The study says what that later X1 needs (`tsb2-mapping.md`, last section).
- **Mission R-5 and the base line** (OD1 (a)): in WP6b-2 `src/byoo/` has no diff, so a recommendation that changes the base must be built in WP6b-1 under a recorded amendment, or not at all.

Requirements scored against, functional and logical only: UC-27 (the product agrees with the state and the trajectory), UC-1c (a reader with only the product names, per entry, the landing that made it: who, role, time, and its justification or signature), UC-1d (iv) (the "why" of every landed change the process required to carry one), R-20 (each landing of the mapped graph names an activity, its agent, role and time, and its justification or signature; only licence-clean namespaces; the base unchanged), PC-21 (machine roles may propose, never decide; only a person attests), MX-9 (the trajectory), and mission R-1 (no process content in the base).

Out of scope: the mapping's code (B4), the export's further form (WP6f or WP6e), SysML v2, OpenMBEE and other assurance standards the 10:49 direction names that have no RDF vocabulary for instance records (not scored; see "Dropped").

## Desk research

**What the base records today** (read on `dev` at `ba46cbcd`). The records store has five kinds (`StatusChange`, `SignOff`, `Participation`, `Waiver`, `Renaming`) with common fields `at`, `by`, `via`, `role`, `note`, written one Turtle file per record under `urn:byoo:` (TS-5 W1; `byoo.records.serialize`). The step's port over that store (`STEP_KINDS`, WP5f-U3) adds `Attached` (an attachment that lands and is not an attestation) and `Landed` (one landed action: action, actor, role, time, decider enforced or claimed, attachment names, findings as JSON, `seq`), and widens `SignOff` with `action`, `name`, `version` and `seq`. A trial appends nothing, nor does a refusal (MX-9, PC-30, PC-31). The person or machine kind of a role is in the process ontology (PC-20), not in the records. The `Landed` record keeps neither the request's parameters (SN-15; R-8 adds them) nor the state version before or after.

**rdflib's namespaces** (checked in this worktree, rdflib 7.6.0 locked): `rdflib.namespace` has `PROV` and `SH` as closed namespaces (an unknown term raises `AttributeError`, checked with a probe) and has **no EARL** namespace. The Python `prov` library is not installed.

**The vocabularies** (pages read 2026-12-22 through the web-fetch agent; short quotes only):

1. **PROV-O** (`http://www.w3.org/ns/prov#`), a W3C Recommendation of 30 April 2013, with PROV-DM and PROV-CONSTRAINTS (both Recommendations of the same date). It has "Three subclasses of Agent (prov:Person, prov:Organization, and prov:SoftwareAgent)", and the qualified forms the mapping needs (`prov:qualifiedAssociation`, `prov:hadRole`, `prov:hadPlan`, `prov:Plan`), plus `prov:invalidatedAtTime`, `prov:wasInformedBy`, `prov:atTime`. PROV-CONSTRAINTS "defines a subset of PROV instances called valid PROV instances". The PROV implementations Note (2013-04-30) lists three validators that implemented all the constraints; the one whose language is stated is a Java code base. No Python validator was found, and none is installed.
2. **EARL 1.0 Schema** (`http://www.w3.org/ns/earl#`), a W3C **Working Group Note** of 2 February 2017, not a Recommendation: the group "reached the end of its Charter", with "not sufficient implementations" to complete it as a Recommendation. Classes `earl:Assertion`, `earl:Assertor`, `earl:TestSubject`, `earl:TestCriterion` (with `earl:TestCase`), `earl:TestResult`; properties `earl:assertedBy`, `earl:subject`, `earl:test`, `earl:result`, `earl:mode`, `earl:outcome`. Modes: automatic, manual, semiAuto, undisclosed, unknownMode. Outcomes: passed, failed, cantTell, inapplicable, untested.
3. **SHACL** (`http://www.w3.org/ns/shacl#`), a W3C Recommendation of 20 July 2017, whose validation report gives each result a severity (`sh:Violation`, `sh:Warning`, `sh:Info`). By the agent's summary (section 3.6.2 was not read verbatim) a result has exactly one focus node, one severity and one source constraint component. The base already uses SHACL through pySHACL (TS-1).
4. **Licences.** W3C documents carry the line "W3C liability, trademark and document use rules apply"; W3C's Software and Document License (2023 version) grants use "for any purpose and without fee or royalty", keeping the notice. PROV-O, EARL and SHACL namespaces are licence-clean for a public product.
5. **The prior art the 10:49 direction names** (the ADCS lifecycle demo, as `notes/directions/undertext-capture.md` reads it): verification is an EARL assertion with mode automatic, validation a person's EARL assertion with mode manual and a PROV qualified association, and a scripted stand-in is semiAuto, never manual. That is PC-21's line.

**Excluded by the ACE, with the reason recorded:**

- **P-Plan** 1.1 (17 September 2013, `http://purl.org/net/p-plan#`): "Creative Commons Attribution-NonCommercial-ShareAlike 2.0 Generic License". Non-commercial, a mark against use in a public, possibly commercial product; and rendering the process declaration as a plan sits closest to process content (TS-F5 D6). PROV-O's own `prov:Plan` (row 16 and 27 of the mapping) names a plan without describing it and needs no P-Plan term.
- **GSN**: the Community Standard v3 is a graphical notation with no standard RDF form; SACM's RDF describes the specification, and OntoGSN is a research formalisation (TS-F5's record, 2026-12-21). A GSN rendering also needs claims no pairing states.

**Found and dropped** (not scored):

- **W3C Verifiable Credentials Data Model 2.0** (Recommendation, 15 May 2025): a signature as a credential needs a cryptographic proof and a key infrastructure; byoo's signature (PC-26) is an attestation record, not a credential. It is the form a third party could verify, which is Undertext's and Capture's direction (`notes/directions/undertext-capture.md`), not this study's.
- **The Python `prov` library** 3.3.1 (2026-11-24, MIT; "supporting PROV-N, PROV-JSON, PROV-XML, PROV-O (RDF) and PROV-JSONLD"): a tool, not a vocabulary. rdflib already writes PROV-O; `prov` would add a dependency for serialisations no reader has asked for.
- **RO-Crate**: a packaging standard, scored by TS-F5 as X3 (provenance at package level only), not an X_P vocabulary.

**The spike** (`spikes/tsb2/prov_spike.py`; output `spikes/tsb2/output.txt`; graph `spikes/tsb2/landings.ttl`). A small trajectory on the synthetic `crates` pairing of `tests/surface/surface_kit.py`, through the base's own step over `RecordsTrialPort` and a records store in a temporary folder: 5 landings (a person's and a machine's record actions, a plan-mode-by-default action landed by a person on a trial with an attestation, a waiver action with its justification, a stage move) and 1 refusal (a machine supplying an attestation, PC-21). The store holds 8 records (Landed 5, Attached 1, SignOff 1, Participation 1). The mapping, written by hand from the draft table, gives 162 triples (110 PROV-O only), no blank node, byte-identical over two runs. Checked offline: parses and round-trips with rdflib; every `prov:` term is a PROV-O term (rdflib's closed namespace) and every `earl:` term is in the Schema's list; one activity per landing; each landing names agent, role and time; each landing of an action that declares an attachment carries it, attributed to a person; and, as hand-written SPARQL queries named after PROV-CONSTRAINTS (not a full validator): start precedes end, generation uniqueness, generation within its activity, entity and activity disjoint; PROV-O's qualified association agrees with its unqualified form; `prov:hadRole` only on an association; every manual assertion is by a `prov:Person`. All pass; a probe that planted a double generation, an end before its start and a misplaced role was caught by the matching checks. **One finding:** a `SignOff`'s `over` is text (the action and its parameters), not a resource, so the attestation's subject is taken as the landing itself (mapping row 14).

Run: `uv run --frozen --all-packages python docs/registry/studies/spikes/tsb2/prov_spike.py` (exit 0 when every check passes; `--write` rewrites the two output files).

Stability records (access date 2026-12-22, from the pages under Sources; thresholds as WP2 default 8).

| Item | Released | Maintained | Licensed | User base | Accessed |
|---|---|---|---|---|---|
| PROV-O (X1 to X4) | W3C Recommendation 2013-04-30 | W3C; no later edition | W3C document rules; Software and Document License 2023 | wide (a Recommendation; three validators in the implementations Note) | 2026-12-22 |
| EARL 1.0 Schema (X2, X4) | W3C Working Group Note 2017-02-02 | the group's charter ended; not on the Recommendation track | W3C document rules | accessibility evaluation tools; the ADCS demo | 2026-12-22 |
| SHACL report terms (X3) | W3C Recommendation 2017-07-20 | W3C | W3C document rules | wide; pySHACL in byoo's lock | 2026-12-22 |
| rdflib (all) | 7.6.0 on 2026-02-13 (TS-F5's record) | locked in `uv.lock` | BSD-3-Clause | as recorded in TS-3 and TS-5 | 2026-12-22 |
| byoo's own terms (X0) | none | byoo | the repository's | byoo only | 2026-12-22 |
| P-Plan (excluded) | 1.1, 2013-09-17 | no later release found | CC BY-NC-SA 2.0 | research use | 2026-12-22 |
| `prov` library (dropped) | 3.3.1 on 2026-11-24 | active | MIT | not measured | 2026-12-22 |

Marks against the thresholds: **EARL is a Note, not a Recommendation**, and has had no edition since 2017. PROV-O and SHACL have had no edition since 2013 and 2017; as Recommendations they are stable by design, not unmaintained. **P-Plan's licence is non-commercial** (excluded). The rest pass.

## Alternatives

| ID | Alternative | Basis | Kind |
|---|---|---|---|
| X0 | byoo's own terms only: the records as they are, read with byoo's contracts | the records store, TS-5 W1 | reuse as is |
| X1 | A mapping of the base's records to PROV-O and an export of it, the base unchanged: each landing an activity with a qualified association (agent, role) and a time, each attachment an entity it generated and attributed to its supplier, agents typed person or software by their role's kind | PROV-O Recommendation | build (a mapping function, B4) |
| X2 | X1 with EARL for findings and attestations by mode: a finding an automatic assertion (failed) by the step's judge, a signature a manual assertion (passed) by a person, which is PC-21's verification and validation line | PROV-O Recommendation, EARL Note | build (X1 plus an additive layer) |
| X3 | X1 with SHACL's validation result terms for findings (severity, focus node), attestations left to PROV | PROV-O and SHACL Recommendations | build |
| X4 | PROV-O and EARL as the record kinds themselves (native): the records store writes PROV-O and EARL instead of `urn:byoo:` kinds | PROV-O, EARL | build (base change) |

The scope's four starting options are X0, X1, X2 and X4. X3 is the one the study found: a Recommendation-only way to state findings, in a namespace rdflib already ships. P-Plan and GSN are excluded by the ACE; Verifiable Credentials, the `prov` library and RO-Crate are dropped for the reasons above. X2 is X1 plus a layer: everything X1 writes, X2 writes too, so choosing X1 now does not close X2.

## Criteria and weights

The scope's criteria (WP6b scope, "The trade studies", TS-B2 row) are E1 to E9. Added: **E10**, the PC-21 split legible, because the scope names "attestations by mode (the verification and validation split PC-21 draws)" as what EARL would add, and no other criterion rewards it. The weights are the analyst's proposals.

| ID | Criterion | Weight | Cites | Reason |
|---|---|---|---|---|
| E1 | Licence-clean and stable (Recommendation against Note) | 0.12 | R-15; scope TS-B2 row; WP2 default 8 | a public product leans on what a reader can trust to stay |
| E2 | Legible to an assurance reader outside byoo | 0.15 | `MISSION-decisions.md` 10:49; G8; "Definition of good" | the direction this study exists for |
| E3 | Agreement with the trajectory (UC-27) | 0.12 | UC-27 (iii); MX-9 | a derived graph is one more thing that can disagree |
| E4 | Provenance per landing (UC-1c) | 0.12 | UC-1c, UC-1d (iv), R-20 | who, role, time and why, per landing |
| E5 | No process content in the base | 0.10 | mission R-1; R-3; MX-10 | the base holds no pairing's or vocabulary's policy |
| E6 | Base unchanged | 0.10 | mission R-5; R-20; OD1 (a) | WP6b-2 must not move the base |
| E7 | Reuse of rdflib's namespaces | 0.05 | `notes/architecture-practice.md`; rdflib 7.6.0 | the term check comes free with a closed namespace |
| E8 | Cost of the mapping | 0.08 | scope (B4 is S to M) | what B4 and any later change must carry |
| E9 | What WP6f's export can take (TS-F5's X1) | 0.08 | TS-F5; design section 10.3; `WP6b-1-decisions.md` finding 1 | the consumer that is waiting |
| E10 | The PC-21 split legible (verification against validation) | 0.08 | PC-21; scope TS-B2 row; `undertext-capture.md` | added: the line EARL's modes would state |

## Scores and reasons

Scores from 1 to 5, higher is better; reasons are the analyst's. The X1 and X2 cells rest on the spike where they say so; X3 and X4 are scored on the specifications and the base as read.

<!-- scores:begin -->
| Criterion | Weight | X0 byoo's own terms only | X1 PROV-O mapping and export, base unchanged | X2 PROV-O with EARL mapping, base unchanged | X3 PROV-O with SHACL result terms for findings | X4 PROV-O and EARL as the record kinds (native) |
|---|---|---|---|---|---|---|
| E1 Licence-clean and stable (Recommendation against Note) | 0.120 | 4: no outside vocabulary, so nothing to license; stable as long as byoo is, but no user beyond byoo | 5: PROV-O is a W3C Recommendation (2013-04-30), under W3C's document rules; PROV-DM and PROV-CONSTRAINTS are Recommendations too | 3: PROV-O is a Recommendation, but EARL 1.0 is a Working Group Note (2017-02-02) that stopped for lack of implementations; both under W3C's document rules | 5: PROV-O and SHACL (2017-07-20) are both W3C Recommendations | 3: the store's own form would rest on a Note (EARL) for findings and signatures; PROV-O itself is a Recommendation |
| E2 Legible to an assurance reader outside byoo | 0.150 | 1: own terms only (`urn:byoo:` kinds): the gap the 10:49 direction names; a reader needs byoo's contracts | 3: who, in what role, when and with which attachment, in standard terms; findings, waivers and the meaning of a signature are left in byoo's terms | 5: the ADCS demo's set: a finding as an automatic assertion (failed), a signature as a manual assertion (passed), on PROV's who and when | 3: a SHACL report is read by data-quality tools more than by assurance readers; it has no term for a person's attestation | 5: the records themselves are in standard terms |
| E3 Agreement with the trajectory (UC-27) | 0.120 | 5: the records are the trajectory: nothing derived that could drift | 4: derived, so it can drift; but the spike checks one activity per landing against the trajectory, and the mapping is a pure function of the records at a version | 4: as X1, plus one assertion per finding of each landing; the spike derives them from the Landed record's findings, so they agree by construction | 3: a SHACL result needs one source constraint component (summary of SHACL 3.6.2, not read verbatim); coupling, completeness and base-checker findings have none, so one would be invented | 5: nothing derived: the records are the evidence |
| E4 Provenance per landing (UC-1c) | 0.120 | 4: the Landed, Attached and SignOff records already carry action, actor, role, time and attachment per landing, in byoo's terms | 5: each landing an activity with a qualified association (agent, role) and a time; each attachment an entity generated by it and attributed to its supplier (spike: all pass) | 5: as X1 | 5: as X1 | 5: as X1, with no join |
| E5 No process content in the base | 0.100 | 5: no mapping at all | 5: a function over the base's record kinds and the role kinds, outside the base; role and action names appear only as data | 5: as X1; the test an assertion names is a rule id or an attachment name, read as data | 5: as X1 | 4: no pairing word, but the base would hold kinds shaped by two outside vocabularies (MX-10) |
| E6 Base unchanged | 0.100 | 5: nothing changes | 5: the spike maps the records as they are; the rows that need more (state version, second act on a trial) are left as lost, not forced | 5: the spike maps the records as they are, EARL included; a signature's `over` is text, so the landing is taken as its subject | 5: a mapping outside the base | 1: replaces the five kinds and STEP_KINDS, TS-5's decided layout and SCAT's adoption of the store; not in OD2's amendment set |
| E7 Reuse of rdflib's namespaces | 0.050 | 3: rdflib writes the records (TS-5 W1) but no standard namespace is used | 5: rdflib 7.6.0 ships PROV as a closed namespace, so an unknown term raises: the spike's term check is free | 3: rdflib has no EARL namespace: about 16 terms declared by hand and checked against a hand list | 5: rdflib ships PROV and SH, both closed namespaces | 4: PROV from rdflib; EARL by hand |
| E8 Cost of the mapping | 0.080 | 5: nothing to build | 4: the spike's mapping is about 150 lines; B4's tested function is S to M (scope), with named nodes to keep the bytes stable | 3: more mapping (assertions and results for findings and signatures), each node named to avoid blank nodes; spike 162 triples against 110 | 3: the three severities do not match a pairing's named tiers (hard or soft, waivable or not), so a lossy map and invented components to keep | 1: a rewrite of the records store, its command, SCAT's write path and every test that reads the kinds |
| E9 What WP6f's export can take (TS-F5's X1) | 0.080 | 3: what U10 already builds (W1 and X0); the extension point of design section 10.3 stays empty | 5: exactly TS-F5's X1: a function from the records at a version to a graph, for design section 10.3's extension point | 4: the same extension point takes it; TS-F5 scored PROV-O only as X1, so the EARL part is one more output the ACE has not ruled on | 4: the same extension point takes it | 5: the product is already standard: X0 and X1 merge (TS-F5's assumption about WP6b) |
| E10 The PC-21 split legible (verification against validation) | 0.080 | 2: the person or machine kind of a role is in the process ontology (PC-20), not in the records; a reader joins the two by hand | 3: prov:Person against prov:SoftwareAgent shows who is a person, but not that a finding is a tool's verification and a signature a person's validation | 5: earl:automatic against earl:manual is PC-21's line said in a standard term; the spike checks every manual assertion is by a person | 3: as X1: persons are prov:Person, but nothing says a finding is a tool's verification | 5: as X2 |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| X0 byoo's own terms only | 3.66 | 5 |
| **X1 PROV-O mapping and export, base unchanged** | **4.34** | 1 |
| X2 PROV-O with EARL mapping, base unchanged | 4.30 | 2 |
| X3 PROV-O with SHACL result terms for findings | 4.06 | 3 |
| X4 PROV-O and EARL as the record kinds (native) | 3.89 | 4 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: X1 PROV-O mapping and export, base unchanged.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- E1 Licence-clean and stable (Recommendation against Note): 0.00 X2; 0.10 X1
- E2 Legible to an assurance reader outside byoo: 0.00 X1; 0.17 X2
- E3 Agreement with the trajectory (UC-27): 0.00 X1; 0.39 X4
- E4 Provenance per landing (UC-1c): 0.00 X1
- E5 No process content in the base: 0.00 X1
- E6 Base unchanged: 0.00 X1
- E7 Reuse of rdflib's namespaces: 0.00 X2; 0.03 X1
- E8 Cost of the mapping: 0.00 X2; 0.04 X1; 0.45 X0
- E9 What WP6f's export can take (TS-F5's X1): 0.00 X2; 0.04 X1
- E10 The PC-21 split legible (verification against validation): 0.00 X1; 0.10 X2

Random weights (Dirichlet(1), 50000 draws, seed 0): X0 2.0%; X1 65.6%; X2 25.5%; X3 0.0%; X4 6.8%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): X0 0.3%; X1 48.5%; X2 39.6%; X3 9.6%; X4 1.9%.
Both perturbed (50000 draws, seed 2): X0 4.4%; X1 46.2%; X2 26.6%; X3 13.5%; X4 9.4%.

Most uncertain cell (X1 PROV-O mapping and export, base unchanged on E2 Legible to an assurance reader outside byoo), varied over 2 to 5:

| Score | X0 byoo's own terms only | X1 PROV-O mapping and export, base unchanged | X2 PROV-O with EARL mapping, base unchanged | X3 PROV-O with SHACL result terms for findings | X4 PROV-O and EARL as the record kinds (native) | Winner |
|---|---|---|---|---|---|---|
| 2 | 3.66 | 4.19 | 4.30 | 4.06 | 3.89 | X2 |
| 3 | 3.66 | 4.34 | 4.30 | 4.06 | 3.89 | X1 |
| 4 | 3.66 | 4.49 | 4.30 | 4.06 | 3.89 | X1 |
| 5 | 3.66 | 4.64 | 4.30 | 4.06 | 3.89 | X1 |
<!-- robustness:end -->

Robustness verdict: **not robust between X1 and X2; robust against X0, X3 and X4.** X1 leads at the base weights by 0.04 (4.34 against X2's 4.30) and wins 65.6% of random-weight draws, 48.5% of random score errors and 46.2% with both perturbed; X2 takes most of the rest (25.5%, 39.6%, 26.6%). The lead goes to X2 if the weight of E2 (legible to an assurance reader) exceeds 0.17 (base 0.15), if that of E10 (the PC-21 split) exceeds 0.10 (base 0.08), if that of E1 (stability) falls below 0.10, of E7 below 0.03, or of E8 or E9 below 0.04; or if X1's most uncertain cell, its legibility (E2), falls from 3 to 2. X0 wins only if the cost of the mapping (E8) is weighted above 0.45, and X4 only if agreement (E3) is weighted above 0.39; X3 never wins a sweep. Read plainly: a standard provenance graph, base unchanged, is clearly right (X1 or X2 against the others); whether it also says findings and attestations in EARL is a close call that turns on how much the ACE weighs the 10:49 direction against EARL being a Note. Because X2 is X1 plus an additive layer, the close call is cheap to revisit.

## Assumptions about the other studies

- **TS-B1 (the registry).** Independent: the mapping reads a pairing's declaration (role kinds, the waiver rule, the entry versions) however the registry finds it.
- **WP6b-1's amendments.** Rows 17, 22, 27 and 28 of the mapping lean on A5, A6 and A8 (approved in OD2 and OD4). If the waiver route (A6) were dropped, row 17 would read the waiver from the pairing's own waiver part, as the surface does today.
- **WP6f's export.** U10 builds W1 and X0 with one extension point (design section 10.3). If the ACE takes X1 or X2, B4's function is what plugs in there later (X1 is a D-13 candidate; B4 may feed it in WP6e).
- **The agentic entry (B1).** Its decisions are actions with justification and log (OD3 (a)); under X2 they stay PROV activities by a `prov:SoftwareAgent`, never EARL manual assertions; a person's attestation (the chief engineer's merge) is the manual one. If the agentic entry ever marks a scripted stand-in for a person's judgement, it maps to `earl:semiAuto`, never manual (the ADCS demo's rule).

## Recommendation to the ACE

This is a recommendation, not a decision. **Decision needed:** the ACE decides TS-B2 and records it in `WP6b-1-decisions.md` before B4 starts.

**X1: a mapping of the base's records to PROV-O, outside the base, the base unchanged; with X2's EARL layer named as the first revisit.** X1 scored highest (4.34) by 0.04 over X2 (4.30), a margin inside the noise, and well clear of X3 (4.06), X4 (3.89) and X0 (3.66). It meets R-20 as written with the records as they are (the spike: every landing an activity with agent, role, time and its attachment; every check passes), uses only a Recommendation and rdflib's closed PROV namespace, holds no process content, and is exactly the function TS-F5's X1 asked for. The case for X2 is real and is the 10:49 direction's: EARL's automatic and manual modes say PC-21's line in a standard term, which PROV alone does not. Against it, EARL is a Note that stopped short of Recommendation, and its terms must be declared by hand. Because X2 only adds triples to X1's, the ACE can take X2 now at the cost of about a third more mapping, or later with no rework.

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| X0 | not recommended | last (3.66); nothing derived, but not legible outside byoo, the gap the 10:49 direction names | the ACE or the chief engineer rules that no standard vocabulary is wanted for X_P; or B4 is dropped |
| X1 | recommended | highest (4.34), not robust against X2; a Recommendation, base unchanged, the spike passes, what the export's extension point takes | an assurance reader the chief engineer names asks for findings or attestations by mode (then add X2's layer); PROV-O is superseded |
| X2 | not recommended now; first revisit | second (4.30), 0.04 behind; the fullest assurance reading (PC-21 in EARL's modes), but on a Note and with hand-declared terms | the ACE weighs legibility (E2) above 0.17 or the PC-21 split (E10) above 0.10; an assurance reader or standard asks for EARL; W3C revives EARL on the Recommendation track |
| X3 | not recommended | third (4.06); Recommendation-only, but SHACL's result terms need a source constraint component that coupling, completeness and base-checker findings do not have, and no term for a person's attestation | the base's findings all come from SHACL shapes (then every finding has a true component); or a data-quality reader is named |
| X4 | not recommended | fourth (3.89); nothing derived, but it rewrites the records store and SCAT's write path, outside OD2's amendments, and binds the store to a Note | a mission change makes standard terms the canonical form of X_P (outcome (iii), the chief engineer's) |
| P-Plan | excluded (ACE) | CC BY-NC-SA 2.0; close to process content | the ACE accepts its licence, or it is relicensed |
| GSN | excluded (ACE) | no standard RDF form; needs claims no pairing states | an OMG or W3C RDF form for assurance-case instances; a pairing states claims |

**What each choice requires.**

| Choice | Of WP6b-2 B4 (the evidence mapping) | Of the base |
|---|---|---|
| X0 | B4 delivers the table's "not mapped" record only; OD6 (a) would need revisiting | nothing |
| X1 | a tested function, outside `src/byoo/` (default: a module in the registry package), from the records at a version and the pairing's declaration to a PROV-O graph with every node named; tests per R-20 on SCAT's, ANT's and the agentic entry's worked trajectories; the namespace scan (`prov:`, `b:` only); the spike's checks as tests | nothing (rows 23 and 25 stay lost; R-20 does not need them) |
| X2 | X1, plus EARL assertions for findings (automatic, failed) and signatures (manual, passed), the `earl:` terms declared by hand and checked against the Schema's list, and a test that every manual assertion is by a `prov:Person` | nothing |
| X3 | X1, plus a SHACL result per finding, with a stated rule for findings that have no SHACL constraint component | nothing |
| X4 | none: the work moves to WP6b-1 | an amendment of the records store and `STEP_KINDS` (not in OD2), a migration of every store, SCAT's adoption redone; at least outcome (ii), likely (iii) |

**For the base, under any choice but X4:** nothing. Two optional fields on `Landed` (the state version before and after; a marker that it landed on a trial) would carry mapping rows 23 and 25; they are recorded as candidate needs for the ACE, not recommended for WP6b-1, since R-20 and UC-1c are met without them and the surface's history already knows the version.

## Open points for the ACE

1. **The `over` of a signature is text, not a resource** (the spike's finding, mapping row 14). The attestation's subject is taken as the landing. If an assurance reader needs the attested thing as a resource, `over` would need a structured form: a records-store question, not raised as a need now.
2. **Two candidate needs** (mapping rows 23 and 25): an optional state version before and after, and a trial marker, on `Landed`. Neither is needed for R-20.
3. **SHACL section 3.6.2** was read only through a summary (X3's E3 cell). It does not affect the recommendation; X3 is third either way.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `uv run python docs/registry/studies/tsb2_scoring.py --check` | pass |
| The mapping is expressible over the base's records as they are | `uv run --frozen --all-packages python docs/registry/studies/spikes/tsb2/prov_spike.py` | 14 checks pass (`spikes/tsb2/output.txt`) |
| rdflib ships PROV and SH, not EARL | `uv run --frozen python -c "import rdflib.namespace as n; print(n.PROV, n.SH, hasattr(n, 'EARL'))"` | PROV and SH present, EARL absent |
| rdflib's PROV is closed (an unknown term raises) | `uv run --frozen python -c "import rdflib.namespace as n; n.PROV.notATerm"` | `AttributeError` |
| Every recommended vocabulary is licence-clean | the licences under Sources | PROV-O: W3C document rules; no P-Plan, no GSN |

## Sources

- [X1 to X4] https://www.w3.org/TR/prov-o/ accessed 2026-12-22 - W3C Recommendation 2013-04-30; namespace; Person and SoftwareAgent subclasses of Agent; qualifiedAssociation, hadRole, hadPlan, Plan, invalidatedAtTime, wasInformedBy; W3C document use rules
- [X1 to X4] https://www.w3.org/TR/prov-constraints/ accessed 2026-12-22 - Recommendation 2013-04-30; defines valid PROV instances
- [X1 to X4] https://www.w3.org/TR/prov-implementations/ accessed 2026-12-22 - Working Group Note 2013-04-30; three validators implemented all the constraints, one a Java code base
- [X1 to X4] https://www.w3.org/TR/prov-dm/ accessed 2026-12-22 - Recommendation 2013-04-30
- [X2, X4] https://www.w3.org/TR/EARL10-Schema/ accessed 2026-12-22 - Working Group Note 2017-02-02; charter ended; not enough implementations for a Recommendation; classes, properties, modes, outcomes
- [X3] https://www.w3.org/TR/shacl/ accessed 2026-12-22 - Recommendation 2017-07-20; the three severities (section 3.6.2 by summary only)
- [all] https://www.w3.org/copyright/software-license/ accessed 2026-12-22 - Software and Document License, 2023 version; any purpose, no fee
- [excluded] https://www.opmw.org/model/p-plan/ accessed 2026-12-22 - P-Plan 1.1 of 2013-09-17, CC BY-NC-SA 2.0 Generic
- [excluded] `docs/surface/studies/tsf5-export-forms.md` (desk research item 4, stability table) accessed 2026-12-22 - GSN v3 has no standard RDF form; SACM; OntoGSN
- [dropped] https://www.w3.org/TR/vc-data-model-2.0/ accessed 2026-12-22 - Recommendation 2025-05-15
- [dropped] https://pypi.org/pypi/prov/3.3.1/json accessed 2026-12-22 - 3.3.1 uploaded 2026-11-24, MIT, PROV-N, PROV-JSON, PROV-XML, PROV-O, PROV-JSONLD
- [X0 to X4] byoo `src/byoo/records/kinds.py`, `src/byoo/step/records_port.py`, `src/byoo/step/state.py`, `src/byoo/step/judge.py`, `docs/records-store.md` ("The step's records"), `docs/contracts/process-contract.md` (PC-20, PC-21, PC-26, PC-29, PC-30, PC-32), `docs/architecture/logical.md` (MX-9) at `ba46cbcd` accessed 2026-12-22 - what X_P records
- [E9] `docs/surface/design.md` section 10 and `docs/surface/studies/tsf5-export-forms.md` at `ba46cbcd` accessed 2026-12-22 - W1 and X0 built; the extension point; X1's needs
- [E2, E10] `work-packages/MISSION-decisions.md` (10:49), `notes/directions/undertext-capture.md` (the ADCS demo's verification and validation) at `ba46cbcd` accessed 2026-12-22
- [all] `work-packages/WP6b-scope-of-work.md` and `work-packages/WP6b-1-decisions.md` (02:29) at `ba46cbcd` accessed 2026-12-22 - the options, criteria, exclusions, OD6 (a), finding 1
- [E7] rdflib 7.6.0 in this worktree's locked environment, accessed 2026-12-22 - PROV and SH closed namespaces, no EARL
