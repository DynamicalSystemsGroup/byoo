# TS-1: the conformance engine

Question: TS-1
Script: ts1_scoring.py
Decision: pending

## Question and scope

Which conformance engine should the base's interfaces lean on to check, at assembly and at run time, that a model stays in its state space (mission G2, mission R-3, mission R-11)? The engine is a physical choice that is hard to undo (mission R-12), so it follows `notes/architecture-practice.md`: desk research, alternatives, a scored study, a recommendation. The ACE decides.

Requirements the study scores against, at the functional and logical level only:

- The base holds the mechanism and no policy (mission R-1, mission R-2). A rule is declared by a pairing and enforced by the base's generic mechanism. The engine must therefore check rules a pairing states, and must not carry SCAT's or ANT's vocabulary.
- State space X = X_D x X_P. With no coupling constraint declared the two factors are checked independently; a declared coupling constraint is checked by the generic mechanism (mission R-11). SCAT's one coupling is `scat:requiredFrom`: a field's requirement depends on the page's status (D-1 input 1, X-1 to X-12). The engine must express it, or the mechanism must host it beside the engine.
- The SCAT pairing is the regression oracle (mission G3, mission R-4). Its checks are 31 rule ids, 11 of which follow status (X-13, X-14), each with a fix offered as data (K-021).
- The ANT pairing needs tiered severity with tier-bound waivability, cross-record completeness and an advisory tier (G-4, G-5, G-10; mission G4, mission R-5, mission R-6). ANT's tiers are SHACL severities with custom reference code and waiver handling beside them.

Out of scope: the store (TS-2), the serialization (TS-3) and where process state lives (TS-4), each assumed from the D-1 seed alternatives (see "Assumptions about the other studies").

Words used in the senses of `glossary.yaml`: coupling constraint, state space, X_D, X_P, mechanism, policy, pairing. Proposed additions to the glossary (not made here): **rule form**, the kind of declaration a rule is written in (a SHACL shape, a registered function, a rule record); **tier**, a rule's declared severity class with its rule for waivability. D-1 section 10 already proposes **waiver**.

## Desk research

Evidence from the D-1 record that bears on this question: the evidence cell of section 9.2 (G-5, G-10, K-021, X-1 to X-12, mission R-12) and input 19 (AC-10, X-38, TS-1). The coupling rows X-1 to X-12 show that every `requiredFrom` of SCAT is a threshold on an ordered status set (stub, draft, done), enforced today by equality with literals (X-10 to X-12). X-38 shows the status vocabulary sits in the domain TBox today and moves to the process ontology. AC-10 (a change to the domain ontology is a governed action) means the engine may later also check the ontology itself, which ANT's lint tier already does (G-10).

TS-2, TS-3 and TS-4 are the other questions of input 19; they do not bear on the engine except through the assumptions below.

What the research found, in four findings.

1. **SCAT's rules are code.** `problem.py` lists 31 rule ids with a fixed severity or "by status"; `Ctx.severity` makes a by-status rule a warning until the page is `done`; `completeness.py` hard-codes the `done` and `stub` literals (scat-tools@ae1ba7d:src/scat_tools/checks/problem.py, scat-tools@ae1ba7d:src/scat_tools/checks/ctx.py, scat-tools@ae1ba7d:src/scat_tools/checks/completeness.py).
2. **ANT already runs a SHACL validator.** ant-rdf runs pySHACL with inference off and direct typing only, classifies the report by `sh:severity` into Tier 1 (violation, never waivable), Tier 2 (warning, waivable) and Tier 3 (lint), and does the cross-reference check and the waivers in custom code beside it (ant-rdf@d71b34e:src/ant_rdf/verify.py, ant-rdf@d71b34e:ontology/shapes/ant-shapes-core.ttl).
3. **SHACL carries a severity per shape and no waiver.** The spike below states each severity on its own shape (a first attempt that wrote `sh:severity` on the constraint reported every result as an error); the SPARQL constraint component lets a shape state a rule over any query, including a walk of an ordered list. pySHACL's feature matrix lists SHACL Core, `sh:sparql`, SPARQL-based constraint components, SHACL functions and rules as complete, except `sh:entailment` and annotation properties, which it marks missing (RDFLib/pySHACL FEATURES.md, below).
4. **The engines available today.** pySHACL (Python, Apache-2.0); rudof (a Rust toolkit with Python bindings in `pyrudof`, which added SHACL-SPARQL and full SHACL Core compliance in work published on 2026-11-09); Apache Jena SHACL (Java). Their stability facts follow. TopQuadrant's `shacl` (a Java library, release v1.5.0 on 2026-03-23, Apache-2.0) is dropped as an alternative: it is a second Java engine on the same terms as Jena and adds no case the Jena row does not cover.

**The measurement spike (R-10), the only one.** Evidence was missing for whether `requiredFrom` is expressible as a SHACL constraint, which several scores turn on. The spike `docs/trade-studies/spikes/ts1/requiredfrom_shacl.py` takes the real `scat:requiredFrom` and `scat:StatusValues` declarations of scat.ttl at ae1ba7d, merges them into the data graph, and states the rule generically in three SHACL-SPARQL shapes: an error shape for a field missing at or after its threshold, a warning shape for a field missing before it (silent at the first status), and a shape for a page with no status. The status order is read by walking the declared list. Command:

```
uv run --with pyshacl==0.40.2 --with rdflib==7.6.0 python docs/trade-studies/spikes/ts1/requiredfrom_shacl.py
```

Output, quoted:

```
ok   status=stub missing=description as_done=False: got [] want []
ok   status=draft missing=description as_done=False: got [('warning', 'description')] want [('warning', 'description')]
ok   status=done missing=description as_done=False: got [('error', 'description')] want [('error', 'description')]
ok   status=draft missing=description as_done=True: got [('error', 'description')] want [('error', 'description')]
ok   status=stub missing=title as_done=False: got [('error', 'title')] want [('error', 'title')]
ok   status=stub missing=status as_done=False: got [('error', 'status')] want [('error', 'status')]
ok   status=draft missing=title as_done=False: got [('error', 'title')] want [('error', 'title')]
ok   status=done missing=title,description as_done=False: got [('error', 'description'), ('error', 'title')] want [('error', 'description'), ('error', 'title')]
ok   status=done missing=- as_done=False: got [] want []
ok   status=None missing=description as_done=False: got [('error', 'status')] want [('error', 'status')]
10 of 10 cases equal the oracle
```

What the spike shows and does not show:

- The coupling constraint `requiredFrom` is expressible as a declared, data-driven SHACL rule: no rule per field, a new field with `requiredFrom draft` needs no new shape, and the default threshold (done, today a literal at tbox.py:217) is a `COALESCE` in the query.
- It is **SHACL-SPARQL, not SHACL Core**; it needs the TBox in the data graph (X_P and X_D visible to one engine); it needs one shape per severity, because a severity belongs to a shape; and the hypothetical evaluation (SCAT's as-done check, X-15, X-16) is a rewrite of the status before validating, which is code outside SHACL.
- The expected column is the analyst's transcription of the SCAT source cited in the spike's docstring. It was then checked against SCAT itself: `docs/trade-studies/spikes/ts1/scat_oracle.py` runs scat-tools' own `check_page` and `check_page_at_done` (ae1ba7d, read only, one temporary page per case) and gives, for the same 10 cases, the same severities and fields (the unrelated vault-configuration message SCAT-CAP-CONFIG is left out). Command: `PYTHONDONTWRITEBYTECODE=1 uv run --isolated --no-project --python 3.12 --with pydantic --with PyYAML --with rdflib python docs/trade-studies/spikes/ts1/scat_oracle.py`. Output, quoted:

```
stub ['description'] 0 []
draft ['description'] 0 [('warning', 'SCAT-FIELD', 'description')]
done ['description'] 0 [('error', 'SCAT-FIELD', 'description')]
draft ['description'] 1 [('error', 'SCAT-FIELD', 'description')]
stub ['title'] 0 [('error', 'SCAT-FM-REQUIRED', 'title')]
stub ['status'] 0 [('error', 'SCAT-FM-REQUIRED', 'status')]
draft ['title'] 0 [('error', 'SCAT-FM-REQUIRED', 'title')]
done ['title', 'description'] 0 [('error', 'SCAT-FIELD', 'description'), ('error', 'SCAT-FM-REQUIRED', 'title')]
done [] 0 []
None ['description'] 0 [('error', 'SCAT-FM-REQUIRED', 'status')]
```

  (Each line: status, missing fields, 1 when run at as-done.) The spike covers `requiredFrom` on one page type and does not cover the other 30 rule ids, the fixes, or a status value outside the list.
- It ran on pySHACL only. Rudof and Jena were not run on it, and their cells say so.

Stability records (access date 2026-12-20, from the pages listed under Sources). Thresholds of WP2 default 8, which the ACE may change: a release within 12 months, a commit within 6 months, an OSI-approved licence compatible with a public repository, one adopter beyond the authors.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| A | 0.40.2 on 2026-10-28; 4 releases in the last 12 months (0.31.0 2026-01-16, 0.40.0 2026-07-08, 0.40.1 2026-07-28, 0.40.2 2026-10-28) | last commit 2026-10-28; issues answered by the maintainer on 2026-10-28 and 2026-10-29; 63 open issues and pull requests | Apache-2.0, permits a public repository | 1,236 dependent repositories and 272 packages (GitHub dependents page); ant-rdf is a downstream project of ours | 2026-12-20 | `uv run --with pyshacl==0.40.2 python -c "import pyshacl"` |
| B | none: no tag, no release, no PyPI project (HTTP 404) | last commit 2026-12-07 on dev (ae1ba7d) | no licence file in the repository and none declared in pyproject.toml; GitHub reports none: fails the licence threshold | none beyond the authors (0 stars); fails the user-base threshold | 2026-12-20 | n/a |
| D | 0.3.50 on 2026-12-19; 58 releases in the last 12 months; the README warns against 0.2.19 to 0.3.0 | last commit 2026-12-19; issues answered on 2026-12-18 | Apache-2.0 or MIT, at the user's option | 146 stars; named adopters WESO, USDA and Luminvent on its documentation page; fails the install check on this host | 2026-12-20 | `uv run --with pyrudof==0.3.50 python -c "import pyrudof"` |
| E | 6.4.0 on 2026-12-12 (Maven Central), 6.3.0 on 2026-11-17, 6.2.0 on 2026-07-27 | last commit 2026-12-20; issue comment on 2026-12-20 | Apache-2.0, permits a public repository | an Apache top-level project, 1,534 stars; named among the two validators ahead of rudof on the LUBM benchmark of the rudof paper, whose authors are not independent of rudof; the paper does not rank Jena first on its other benchmark, ICDD | 2026-12-20 | n/a |

Marks against the thresholds: **B fails the licence and user-base thresholds** (it is our own tool, so the licence is the owners' call; no release has been cut). **D fails installability on this host**: the command above installs the wheel, and the import then fails with `Library not loaded: /opt/homebrew/opt/openssl@4/lib/libssl.4.dylib` (macOS, Python 3.12, uv 0.9.18); the wheel links a Homebrew library by absolute path, so a clean checkout on a machine without that library cannot import it. D passes the other thresholds. **E is not a Python package**; it installs from Maven Central and runs as a Java command-line tool or library, which is no `uv` install (hence `n/a`). A passes all four thresholds. C is a build and has no record of its own; its parts are A's.

## Alternatives

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | pySHACL as is: the shapes are the rules; severity from `sh:severity`; fixes, waivers and cross-record rules in the base's code | pyshacl 0.40.2 with rdflib 7.6.0 | reuse as is |
| B | SCAT's rule catalogue as is: rules as registered Python functions, severity by status in code | scat-tools@ae1ba7d | reuse as is |
| C | Mixture: pySHACL for rules that are shapes, registered functions for rules that are not, and one declared rule form (a rule record naming id, tier, threshold, form and waivability) that the base's runner applies to both | pyshacl 0.40.2 with rdflib 7.6.0 and our runner | build |
| D | rudof as a SHACL engine through its Python binding | pyrudof 0.3.50 | reuse as is |
| E | Apache Jena SHACL through its command-line tool | jena-shacl 6.4.0 | reuse as is |

The D-1 seed alternatives of section 9.2 are all kept: "SHACL via an existing validator" is A, with D and E as the other validators the research found (a Rust and a Java engine); "a rule catalogue in code, SCAT's as it is" is B; "a mixture with one declared rule form" is C. TopQuadrant's `shacl` is dropped for the reason in the desk research. No gate eliminates an alternative.

## Criteria and weights

Gates: none; every alternative is scored, and the marks of the stability record (B's licence and user base, D's install on this host) are carried into the scores of C3 and C8.

The weights are the analyst's proposals, each with its reason, and are the ACE's to change.

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Fit to SCAT behaviour | 0.18 | oracle | mission G3, mission R-4, mission R-11, K-021 | SCAT is the regression oracle, and its 31 rule ids carry fixes as data |
| C2 | Fit to ANT needs | 0.18 | ant | mission G4, mission R-5, mission R-6, G-5, G-10 | ANT is the second pairing and the mission's test of generality; equal to C1 |
| C3 | Reuse, stability and maintenance | 0.14 | reuse | mission R-12 | reuse is the first answer, but the choice is among engines that mostly pass |
| C4 | Reversibility | 0.12 | reversibility | mission R-12, D-1 input 19 | the interfaces lean on the engine, so undoing the choice costs |
| C5 | Expressing a coupling constraint | 0.12 | other | X-1 to X-12, D-1 input 1, mission R-11 | requiredFrom must be checked by a generic mechanism |
| C6 | Rules stated as data | 0.10 | other | G-5, D-1 input 17, mission R-1, mission R-2 | a second pairing must state its own rules without base code |
| C7 | Tiers and waivers | 0.08 | other | G-4, G-10, AC-4, AC-6, D-1 input 13 | new to the base, needed by ANT, absent from SCAT |
| C8 | Toolchain and dependency weight | 0.08 | other | mission R-12, mission R-9 | the base is tested and run in the project's Python and Rust toolchain |

## Scores and reasons

Scores are 1 to 5, higher better, and the reasons are the analyst's. Cells for D and E mark what was not run. The pyrudof import failure may be a fault of this host or of the wheel's packaging, not of rudof's design; it was not diagnosed further, and D's C8 cell would rise if a clean checkout imports it. Cells for C score a design that is not built (the spike ran on A's engine, which C reuses), so C's lead carries that risk, which the robustness section reports.

<!-- scores:begin -->
| Criterion | Weight | A pySHACL as is | B SCAT rule catalogue as is | C Mixture: pySHACL plus one declared rule form | D rudof (pyrudof) | E Apache Jena SHACL |
|---|---|---|---|---|---|---|
| C1 Fit to SCAT behaviour | 0.180 | 3: the spike reproduces the requiredFrom rule, but 31 rule ids with fixes and the as-done run stay code | 5: it is the oracle itself: no translation | 4: SCAT's rules move to rule records with the by-status severity declared once; the port is the risk | 2: SHACL-SPARQL is new in rudof (a paper of 2026-11-09) and no requiredFrom case was run on it | 3: SHACL Core and SPARQL constraints per its documentation; the spike was not run on it |
| C2 Fit to ANT needs | 0.180 | 4: ANT's own shapes already run on it; tiers are severities; waivers and cross references stay code | 1: the rules read Markdown pages and one chain of layers; ANT has scopes and n-ary records | 4: ANT's shapes run unchanged and its cross references and waivers become one mechanism; the mechanism is not built | 3: standard SHACL, but ANT's shapes were not run on it and the Python binding was not exercised | 3: standard SHACL and a CLI, but ANT's shapes were not run on it and a JVM boundary sits between |
| C3 Reuse, stability and maintenance | 0.140 | 4: release and commit 2026-10-28, Apache-2.0, 1,236 dependent repositories; one main maintainer | 2: no release, no licence file in the repository, no user beyond the authors | 3: pySHACL and rdflib are reused; the rule record and its runner are ours to maintain | 2: 58 releases in 12 months and a notice against 0.2.19 to 0.3.0; pre-1.0; the import failure here may be a fault of this host | 5: Apache project, release 6.4.0 on 2026-12-12, commit on 2026-12-20, Apache-2.0, large user base |
| C4 Reversibility | 0.120 | 4: shapes are W3C data, so another SHACL engine replaces it at the cost of re-running the shapes | 2: rule ids, severities and fixes sit in code that every caller imports | 3: the engines swap behind the runner, but the declared rule form is ours and callers depend on it | 4: shapes are W3C data, so the engine swaps as for A | 4: shapes are W3C data, so the engine swaps as for A |
| C5 Expressing a coupling constraint | 0.120 | 4: the spike matches the oracle on 10 of 10 cases, with SHACL-SPARQL, three shapes and the status rewrite in code | 2: the done and stub thresholds are literals in code (X-10, X-11, X-12); no ordered status | 4: declared threshold and status order checked by one mechanism; the SHACL half is measured, the runner is not built | 2: SHACL-SPARQL support is recent and the list walk of the spike was not run on it | 3: SHACL-SPARQL is documented; the list walk was not run on it |
| C6 Rules stated as data | 0.100 | 3: shapes are data; cross-record checks such as dangling references are SPARQL or code (G-5) | 1: every rule is a registered function; a second pairing cannot state its own (G-5) | 4: two rule forms, one declared record that names the tier, the threshold and the form | 3: shapes are data; cross-record checks as for A | 3: shapes are data; cross-record checks as for A |
| C7 Tiers and waivers | 0.080 | 3: sh:severity gives the tiers natively; a waiver has no SHACL form and ANT applies it to the report in code | 2: severity follows status, there is no waiver and no tier rule (G-4, G-10) | 5: tier and waiver sit on the rule record for both forms; ANT's waiver logic exists to move (verify.py:201-240, 384-404) | 3: severity as for A; no waiver form | 3: severity as for A; no waiver form |
| C8 Toolchain and dependency weight | 0.080 | 4: a pure Python wheel that installs and imports with uv; adds pyshacl, owlrl and prettytable beside rdflib | 4: already pydantic, PyYAML and rdflib; no new engine | 3: adds the pySHACL stack and a runner of our own | 1: a Rust extension wheel that failed to import on this host (it links a Homebrew libssl.4); a host or packaging fault, not shown to be a design fault | 2: a Java runtime and a subprocess boundary outside the Python and Rust toolchain |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| A pySHACL as is | 3.64 | 2 |
| B SCAT rule catalogue as is | 2.42 | 5 |
| **C Mixture: pySHACL plus one declared rule form** | **3.74** | 1 |
| D rudof (pyrudof) | 2.52 | 4 |
| E Apache Jena SHACL | 3.32 | 3 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: C Mixture: pySHACL plus one declared rule form.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Fit to SCAT behaviour: 0.00 A; 0.09 C; 0.65 B
- C2 Fit to ANT needs: 0.00 C
- C3 Reuse, stability and maintenance: 0.00 C; 0.22 A; 0.35 E
- C4 Reversibility: 0.00 C; 0.20 A
- C5 Expressing a coupling constraint: 0.00 C
- C6 Rules stated as data: 0.00 A; 0.00 C
- C7 Tiers and waivers: 0.00 A; 0.03 C
- C8 Toolchain and dependency weight: 0.00 C; 0.16 A

Random weights (Dirichlet(1), 50000 draws, seed 0): A 33.5%; B 0.3%; C 61.1%; D 0.0%; E 5.1%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): A 41.6%; B 0.0%; C 52.3%; D 0.0%; E 6.1%.
Both perturbed (50000 draws, seed 2): A 38.3%; B 0.9%; C 50.4%; D 0.5%; E 9.9%.

Most uncertain cell (C Mixture: pySHACL plus one declared rule form on C5 Expressing a coupling constraint), varied over 3 to 5:

| Score | A pySHACL as is | B SCAT rule catalogue as is | C Mixture: pySHACL plus one declared rule form | D rudof (pyrudof) | E Apache Jena SHACL | Winner |
|---|---|---|---|---|---|---|
| 3 | 3.64 | 2.42 | 3.62 | 2.52 | 3.32 | A |
| 4 | 3.64 | 2.42 | 3.74 | 2.52 | 3.32 | C |
| 5 | 3.64 | 2.42 | 3.86 | 2.52 | 3.32 | C |
<!-- robustness:end -->

Robustness verdict: not robust; C is the plurality winner and not a dominant one. C leads at the base weights (3.74 against A's 3.64) and wins 61.1% of random-weight draws, 52.3% of random score errors and 50.4% with both perturbed, with A taking 33.5%, 41.6% and 38.3%. The lead flips to A if C's coupling cell (C5, a design that is not built) is 3 instead of 4, if the weight of C3 exceeds 0.22, of C4 exceeds 0.20 or of C8 exceeds 0.16, or if the weight of C1 falls below 0.09; it flips to E if the weight of C3 exceeds 0.35 and to B only if the weight of C1 exceeds 0.65. C's cells for C2 and C5 are already lowered to 4 for the unbuilt runner. A and C are the same engine, so the real question for the ACE is whether to build the declared rule form on top of pySHACL.

## Assumptions about the other studies

None of the other studies' leading alternatives changes this recommendation; assumptions, from the D-1 seed alternatives because the other studies are being written in parallel:

- **TS-2 (canonical store).** Under a Markdown vault with a derived graph (SCAT as is), the engine reads the derived graph. Under deterministic Turtle per scope (ant-rdf as is) it reads the stored graph, one scope at a time, as ant-rdf does. Under a quad store with a graph per scope, the engine runs per named graph and the TBox must be added to each data graph, as the spike did. Under an event log with projections, it reads a projection. pySHACL takes an rdflib graph in every case; the recommendation holds, and a quad store or an event log adds the work of assembling the graph the engine reads.
- **TS-3 (serialization).** The engine reads RDF, whatever the exchange form; frontmatter with Markdown tables needs the derivation to a graph that SCAT already has. The recommendation holds under each seed form.
- **TS-4 (where process state lives).** The coupling check needs X_P and X_D in one graph or in one runner. If process state is a separate file, the runner merges the two before the SHACL shapes run (the spike merged the TBox into the data); if it is fields of the record, no merge is needed; under version-control history the status must first be projected into a graph. This favours C and the runner over bare A, since a runner is where the merge belongs. If TS-4 recommends a form that cannot be projected to a graph at assembly, C's code form still checks it and A does not.

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides, and records the decision in `WP2-decisions.md`.

The recommendation is C: lean on pySHACL for every rule that is a shape, and keep one declared rule form of our own that names the rule's tier, its threshold on the status order and its waivability, applied by the base's runner to shape results and to code rules alike. The runner is the only code the base adds; it carries the by-status severity, the as-done evaluation, the fixes as data and the waivers. The coupling constraint `requiredFrom` is then declared data checked by one generic mechanism. What is measured is the SHACL half: the spike matches the analyst's transcription of SCAT and scat-tools' own checker on 10 of 10 cases of `requiredFrom` on one page type. What is not measured is the other 30 rule ids, the fixes, and the runner itself, which is not built; the lead of C over A is 0.10 and rests on those unbuilt parts (see the robustness verdict).

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A | not recommended | highest-scoring reuse as is and the base of C, 0.10 behind it (3.64 against 3.74); alone it leaves fixes, waivers, the as-done evaluation and cross-record rules as ad hoc code | the port of SCAT's 31 rule ids shows that all but at most two are shapes, so the runner adds nothing the base needs |
| B | not recommended | no release, no licence and no user beyond us; rules are code a second pairing cannot state; ANT does not fit | scat-tools cuts a tagged release under an OSI licence and publishes its rules as data |
| C | recommended | highest weighted score (3.74) but a plurality lead on a design that is not built; reuses pySHACL for every shape rule; makes tiers, waivers and the coupling declared data | pySHACL has no release for 12 months (last 2026-10-28), or the port of SCAT's 31 rule ids fails the oracle on a rule the record cannot state |
| D | not recommended | fails installability on this host and is pre-1.0 with a notice against some releases; SHACL-SPARQL is new and unmeasured here | pyrudof imports on a clean macOS and Linux checkout and a run of the spike on it equals the oracle |
| E | not recommended | stable and well used, but a JVM and a subprocess boundary for a Python and Rust project, and the spike was not run on it | the base adds a JVM to its toolchain for another reason, or pySHACL loses a feature the shapes need |

Consequence for other studies and the mission: the recommendation assumes the engine can read X_P and X_D together (TS-4) and an rdflib graph (TS-2, TS-3). It needs no change to the mission; it adds a mission-level consequence for the contracts (mission D-2): a process ontology declares an ordered status set and a threshold form, and the contract names the runner's rule record. Candidates for later studies: none beyond TS-2 to TS-4.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `PYTHONPATH=docs/trade-studies uv run python docs/trade-studies/ts1_scoring.py --check` | pass |
| Structure, ids, sources, recommendation wording | `uv run python docs/trade-studies/check_studies.py --root docs/trade-studies` | see the report of the unit |
| Spike reproduces the quoted output | `uv run --with pyshacl==0.40.2 --with rdflib==7.6.0 python docs/trade-studies/spikes/ts1/requiredfrom_shacl.py` | 10 of 10 cases equal the oracle |
| Spike oracle from scat-tools' own checker | `PYTHONDONTWRITEBYTECODE=1 uv run --isolated --no-project --python 3.12 --with pydantic --with PyYAML --with rdflib python docs/trade-studies/spikes/ts1/scat_oracle.py` | same 10 cases as the spike |
| pySHACL installs | `uv run --with pyshacl==0.40.2 python -c "import pyshacl"` | pass |
| pyrudof installs and imports | `uv run --with pyrudof==0.3.50 python -c "import pyrudof"` | fail on this host, see the stability record |

## Sources

- [A] https://pypi.org/pypi/pyshacl/json accessed 2026-12-20 - releases, dates, licence, Python requirement, dependencies
- [A] https://api.github.com/repos/RDFLib/pySHACL accessed 2026-12-20 - last push, licence, stars, open issues
- [A] https://github.com/RDFLib/pySHACL/network/dependents accessed 2026-12-20 - dependent repositories and packages
- [A] https://raw.githubusercontent.com/RDFLib/pySHACL/master/FEATURES.md accessed 2026-12-20 - feature matrix: Core, sh:sparql, SPARQL-based components, rules
- [A, C] ant-rdf@d71b34e:src/ant_rdf/verify.py accessed 2026-12-20 - pySHACL use, severity tiers, cross-reference check and waivers in code
- [A, C] ant-rdf@d71b34e:ontology/shapes/ant-shapes-core.ttl accessed 2026-12-20 - Tier 1 shapes, never waivable
- [B] scat-tools@ae1ba7d:src/scat_tools/checks/problem.py accessed 2026-12-20 - the 31 rule ids and the by-status marker
- [B, C] scat-tools@ae1ba7d:src/scat_tools/tbox.py accessed 2026-12-20 - the coded default threshold done at line 217
- [B, C] scat-tools@ae1ba7d:src/scat_tools/checks/ctx.py accessed 2026-12-20 - severity follows status
- [B] scat-tools@ae1ba7d:src/scat_tools/checks/completeness.py accessed 2026-12-20 - the done and stub literals of SCAT-FIELD
- [B] https://api.github.com/repos/DynamicalSystemsGroup/scat-tools accessed 2026-12-20 - last push, no licence, no stars
- [C] scat-tools@ae1ba7d:ontology/scat.ttl accessed 2026-12-20 - requiredFrom and the ordered status list the spike reads
- [D] https://pypi.org/pypi/pyrudof/json accessed 2026-12-20 - releases, dates, licence, Python requirement
- [D] https://api.github.com/repos/rudof-project/rudof accessed 2026-12-20 - last push, licence, stars, issues
- [D] https://ceur-ws.org/Vol-4322/paper_13.pdf accessed 2026-12-20 - SHACL-SPARQL support added, Core compliance, benchmark against six validators
- [D] https://rudof-project.github.io/rudof/ accessed 2026-12-20 - features, named adopters
- [E] https://repo1.maven.org/maven2/org/apache/jena/jena-shacl/ accessed 2026-12-20 - release listing and dates
- [E] https://jena.apache.org/documentation/shacl/ accessed 2026-12-20 - SHACL Core and SPARQL constraints, command-line use
- [E] https://api.github.com/repos/apache/jena accessed 2026-12-20 - last push, licence, stars
