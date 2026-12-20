# TS-3: serialization

Question: TS-3
Script: ts3_scoring.py
Decision: pending

## Question and scope

Which declared form should carry the base's records when they are written out and read back: the exchange form of the domain records (X_D) and of the process records (X_P), whatever store holds them? Stated at the logical level, the form must (1) round-trip, so that reading a file and writing it back loses nothing; (2) be deterministic, so that the same model gives the same bytes (ANT enforces this in CI; SCAT does not need it today); (3) make a change reviewable as a line diff; (4) carry SCAT's pages (typed fields, a table of binary edges, a status field with a required-from rule) and ANT's records (n-ary records, scopes, waivers) as the two pairings need them; and (5) not tie the base to SCAT's Markdown vault unless the storage record justifies it (mission R-7, mission D-6).

This study scores the serialization only. Where the records live (TS-2) and where process state lives (TS-4) are other studies; section "Assumptions about the other studies" says what is assumed of them. The base holds mechanism and no policy, so the form is judged on the mechanism's needs, and each pairing may still write its own pages. A recommendation is not a decision: the ACE decides.

Terms are those of `glossary.yaml` (state space, X_D, X_P, coupling constraint, pairing, trajectory, mechanism, policy). Proposed additions to the glossary, not made here: **exchange form** (the declared form in which records are written and read back across a store, a tool or a repository boundary), **canonical form** (an exchange form in which the same information always gives the same bytes), **authoring surface** (the form a person edits by hand).

## Desk research

Evidence from the D-1 record that bears on this question (D-1 section 9.2 names diff-ability, round trip and determinism, and ANT's byte determinism enforced in CI, and section 11 input 19 names TS-1 to TS-4, AC-10 and X-38):

- TS-3 itself asks for diff-ability, round trip and determinism. TS-1, TS-2 and TS-4 are the neighbouring questions (assumptions below); AC-10 (a change to the domain ontology is itself a governed action) means the form that carries the ontology is itself under change control, so the cost of changing the form counts; X-38 (the status values sit in the domain TBox while status is process state) means the form must let a pairing keep X_P apart from X_D, and ties to coupling constraint X-1 (`requiredFrom`) which reads both.
- SCAT writes pages as Markdown with a YAML frontmatter block, edited by hand in Obsidian, with the tool rewriting single frontmatter lines in place (C-080, C-082, K-074, O-054, P-6 in the D-1 tables) and a table under the heading `Edges told` (scat-tools@ae1ba7d:contracts/page-contracts.md). SCAT also exports its graph as Turtle with blank nodes for each telling and each path (scat-tools@ae1ba7d:src/scat_tools/rdf.py, C-014).
- ANT writes Turtle through one serializer and enforces "same model, same bytes" with a test and a CI gate; records are named IRIs, one file per case and perspective; hand edits of the Turtle are forbidden (ant-rdf@d71b34e:src/ant_rdf/serialize.py, ant-rdf@d71b34e:tests/test_serialize_determinism.py, ant-rdf@d71b34e:.github/workflows/compile.yml, ant-rdf@d71b34e:docs/toolchain.md).
- The gaps ANT exposes bear on the form: n-ary records, non-layered edges and scopes (G-1, G-2, G-3, G-8; AC-1 to AC-3) and waivers (G-4, AC-4). A binary edge table does not carry an n-ary waiver without a new convention.
- The facts about candidate tools below were fetched on 2026-12-20 (the Sources section lists each page). Component options noted and not scored separately: python-frontmatter 1.3.0 (MIT, released 2026-05-20, 913 dependent packages) and markdown-it-py 4.4.0 (MIT, released 2026-12-16, a dependency of rich) are maintained alternatives to SCAT's own frontmatter and table readers, were found by the research, and are reasons that alternative A's component risk is small.
- Thresholds of the default (a release within 12 months, a commit within 6 months, an OSI-approved licence, an adopter beyond the authors) are the ACE's to change.

Stability records (access date 2026-12-20, from the pages listed under Sources). A candidate that misses a threshold is marked, not excluded.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| A Frontmatter with Markdown tables | PyYAML 6.0.5, 2026-12-15 (PyPI); scat-tools has tags (v0.1.0 is the first of the list) but no GitHub release (releases list empty; version 0.2.0.dev0): MARKED, no release of the reuse-as-is part | PyYAML last commit 2026-12-14; scat-tools last commit 2026-12-01 on the default branch (ae1ba7d, 2026-12-07 on dev); issue response not fetched for either | PyYAML MIT; scat-tools: no licence file in the checkout and none reported by GitHub: MARKED, a public repository needs one | PyYAML is used across the ecosystem (3.0k stars; also a dependency of ant-rdf and scat-tools); scat-tools has no user beyond us: MARKED | 2026-12-20 | `uv run --with PyYAML==6.0.5 python -c "import yaml"` |
| B Deterministic Turtle | rdflib 7.6.0, 2026-02-13, eight releases from 2025-01 to 2026-02 (PyPI); ant-rdf has no release (tags are checkpoints; version 0.1.0): MARKED | rdflib last commit 2026-12-20, issues answered the same day; ant-rdf last commit 2026-09-16 | rdflib BSD-3-Clause; ant-rdf code Apache-2.0 (LICENSE-CODE); both permit a public repository | rdflib: pySHACL 0.40.2 requires it, 2.6k stars; ant-rdf: no user beyond us: MARKED | 2026-12-20 | `uv run --with rdflib==7.6.0 python -c "import rdflib"` |
| C JSON-LD 1.1 | rdflib 7.6.0 (as B) and PyLD 3.3.0, 2026-09-02, four releases in 2026 after 2.0.4 in 2024-02 | PyLD last commit 2026-12-14; rdflib as B | PyLD BSD-3-Clause; rdflib BSD-3-Clause | PyLD: 1,684 dependent repositories and 192 dependent packages on GitHub (approximate); W3C Recommendation of 2020-07-16 | 2026-12-20 | `uv run --with rdflib==7.6.0 --with PyLD==3.3.0 python -c "import rdflib, pyld"` |
| D Canonical N-Quads | PyLD 3.3.0, 2026-09-02; W3C RDF Dataset Canonicalization Recommendation of 2024-05-21 | PyLD last commit 2026-12-14 | PyLD BSD-3-Clause | PyLD as C; one maintained Python implementation found, others not searched | 2026-12-20 | `uv run --with PyLD==3.3.0 python -c "import pyld"` |

A measurement spike (R-10), the only one in this study, supplies the evidence the stability pages cannot: whether each form round-trips and is deterministic. It is described and quoted under Robustness inputs below.

### Spike: round trip and determinism

Evidence was missing for a score that carries 0.20 of the weight (C3) and bears on C4: no source states whether the candidate serializers give the same bytes for the same model, with and without blank nodes. The spike builds one small model (four nodes, three edges with an `rdf:Statement` per telling as in SCAT's export, an `rdf:List` path, an n-ary waiver record) and measures: M1 the distinct outputs over 20 builds in shuffled order with fresh blank nodes; M2 whether parse then serialize reproduces the bytes; M3 the distinct outputs over five `PYTHONHASHSEED` values in separate processes; M4 the lines changed by editing one description. For A it measures SCAT's page form with an own writer and PyYAML for the frontmatter (not scat-tools' code), and four hand-edited variants.

Command (the packages come through uv for this run only; nothing is added to `pyproject.toml`):

```
uv run --with rdflib==7.6.0 --with PyLD==3.3.0 --with PyYAML==6.0.5 python docs/trade-studies/spikes/ts3/roundtrip.py
```

Output (quoted as run on 2026-12-20; the run pins its own PYTHONHASHSEED and was repeated six times with identical output; with random blank-node labels the number of distinct outputs varies from run to run, so it is reported as 1 or "more than 1"):

```
versions: rdflib 7.6.0, PyLD 3.3.0, PyYAML 6.0.5
A Frontmatter + Markdown table (PyYAML 6.0.5, own writer of SCAT's page form)
  M1 distinct outputs over 20 shuffled builds: 1
  M2 parse then write reproduces the bytes: True
  M3 distinct outputs over 5 PYTHONHASHSEED values: 1 (no hash-ordered container is written)
  hand-edited (CRLF line ends): written back unchanged: False; second pass stable: True
  hand-edited (unquoted description): the parser refuses the file (YAML: a colon inside an unquoted value)
  hand-edited (keys reordered): written back unchanged: False; second pass stable: True
  hand-edited (table re-padded by an editor): written back unchanged: False; second pass stable: True
  hand-edited variants that are rewritten or refused: 4 of 4
  M4 lines changed by editing one description: 2
  size of the page: 422 bytes

Model: IRI-only (ANT-like)
B Turtle (rdflib serializer)
  M1 distinct over 20 shuffled builds: 1; M2 parse then serialize reproduces bytes: True (triple count kept: True); M3 distinct over 5 hash seeds: 1; M4 lines changed by one edit: 2; size 1375 bytes
C JSON-LD (rdflib, keys sorted)
  M1 distinct over 20 shuffled builds: 1; M2 parse then serialize reproduces bytes: True (triple count kept: True); M3 distinct over 5 hash seeds: more than 1; M4 lines changed by one edit: 2; size 2959 bytes
D Canonical N-Quads, URDNA2015 (PyLD)
  M1 distinct over 20 shuffled builds: 1; M2 parse then serialize reproduces bytes: True (triple count kept: True); M3 distinct over 5 hash seeds: 1; M4 lines changed by one edit: 2; size 2817 bytes

Model: blank-node (SCAT-like)
B Turtle (rdflib serializer)
  M1 distinct over 20 shuffled builds: more than 1; M2 parse then serialize reproduces bytes: True (triple count kept: True); M3 distinct over 5 hash seeds: more than 1; M4 lines changed by one edit: 2; size 1411 bytes
C JSON-LD (rdflib, keys sorted)
  M1 distinct over 20 shuffled builds: more than 1; M2 parse then serialize reproduces bytes: True (triple count kept: True); M3 distinct over 5 hash seeds: more than 1; M4 lines changed by one edit: 2; size 3164 bytes
D Canonical N-Quads, URDNA2015 (PyLD)
  M1 distinct over 20 shuffled builds: 1; M2 parse then serialize reproduces bytes: True (triple count kept: True); M3 distinct over 5 hash seeds: 1; M4 lines changed by one edit: 2; size 3191 bytes
```

Reading of the output. (1) With named records only, Turtle and canonical N-Quads are byte-stable in every measurement, and JSON-LD is stable across builds but not across hash seeds, though its keys are sorted. (2) With blank nodes, as in SCAT's own Turtle export, rdflib's Turtle and JSON-LD give different bytes for the same model across builds and across hash seeds; only the canonicalised N-Quads stay at 1. With fixed blank-node labels, parse then serialize reproduces the bytes for all three and one edit changes 2 lines in all four forms, so the weakness is the labels, not the syntax. (3) The page form is byte-stable when the tool writes it, but every hand-edited variant tried was rewritten on the first save or refused by the parser: SCAT's design accepts this (a hand edit is normalised once, and the second pass is stable). (4) PyLD 3.3.0 refused `RDFC10`, the name the README on its main branch gives, and accepted `URDNA2015`, the algorithm RDFC-1.0 standardises; the changelog lists RDFC-1.0 under an unreleased 4.0.0; the spike uses URDNA2015. (5) Limit of the spike: it measures one small model and rdflib 7.6.0 only; the page form was written by an own writer, not by scat-tools' code, so A's determinism rests on a surrogate and carries lower confidence.

## Alternatives

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | Frontmatter with Markdown tables: SCAT's page form, read and written by SCAT's own code, with PyYAML | scat-tools@ae1ba7d; PyYAML 6.0.5 | reuse as is |
| B | Deterministic Turtle: ant-rdf's writer over rdflib's Turtle serializer, with named records | ant-rdf@d71b34e; rdflib 7.6.0 | reuse as is |
| C | JSON-LD 1.1 written by rdflib's JSON-LD serializer, with PyLD for processing | rdflib 7.6.0; PyLD 3.3.0 | reuse as is |
| D | Canonical N-Quads: any RDF written as canonical N-Quads (URDNA2015, the algorithm RDFC-1.0 standardises) by PyLD | PyLD 3.3.0 | reuse as is |
| E | Authoring surface plus canonical exchange form: people edit SCAT's pages (A); records are exchanged and hashed as canonical N-Quads (D); an adapter between them is built, reusing rdflib 7.6.0 for the graph | scat-tools@ae1ba7d; PyLD 3.3.0; rdflib 7.6.0 | build |

E is the build alternative: SCAT and ANT pull opposite ways (hand editing against byte determinism), which suggests two forms with two jobs, so the combination is scored here and not left to the joint study. E is scored on the evidence of A and D, since its adapter is unbuilt and no spike measured it, so its scores carry the least confidence of the five. The seed alternatives of the D-1 record (section 9.2) are all kept: frontmatter plus Markdown tables is A, deterministic Turtle is B, and "another declared exchange form" is C (JSON-LD, a W3C Recommendation with a maintained processor) and D (a canonical form, added because the spike showed the blank-node weakness of B and C). Not offered: RDF/XML and N3 (no advantage over B and C), and a binary form (no hand review). TriG, Turtle's dataset form, is a variant of B and D for a graph per scope; it is noted for the joint study, not scored.

## Criteria and weights

Gates: (1) the form must be readable and writable by a library that is installable today with a pinned version; (2) it must carry UTF-8 text, quotation marks and backslashes without loss. All four alternatives pass both gates (the spike's round trip kept every triple), so none is eliminated.

The weights are the analyst's proposals, each with its reason, and are the ACE's to change.

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Fit to SCAT's behaviour | 0.15 | oracle | mission G3, mission R-4, mission R-11, C-080, C-082, K-074, O-054, P-6 | SCAT is the regression oracle, but the form is a physical layer under the behaviour, so below the determinism weight |
| C2 | Fit to ANT's needs | 0.15 | ant | mission G4, mission R-5, mission R-6, G-1, G-3, G-4, AC-1 to AC-4 | ANT is the second pairing and needs n-ary records, scopes and waivers |
| C3 | Determinism and byte round trip | 0.20 | other | TS-3, review K5, D-1 input 19 | the study's own question; ANT's CI gate depends on it, so the largest weight |
| C4 | Diff-ability for review | 0.10 | other | TS-3, review K5 | changes are reviewed as diffs in both pairings |
| C5 | Hand-editing and readability | 0.10 | other | TS-2, mission R-4, mission R-7 | SCAT edits by hand; the evidence says ANT forbids it, so the weight is moderate |
| C6 | Reuse, stability and maintenance | 0.15 | reuse | mission R-12 | reuse is the first answer, and the stability record is the evidence |
| C7 | Reversibility | 0.10 | reversibility | mission R-12, D-1 input 19, AC-10 | the cost of undoing the choice; an exchange form is easier to undo than a store |
| C8 | Carrying X_P beside X_D and a coupling constraint | 0.05 | other | X-1, X-38, mission R-11, D-1 input 1 | the form must not blur the two factors; TS-4 decides where X_P lives, so a small weight here |

## Scores and reasons

<!-- scores:begin -->
| Criterion | Weight | A Frontmatter with Markdown tables | B Deterministic Turtle | C JSON-LD 1.1 | D Canonical N-Quads | E Authoring surface plus canonical exchange form |
|---|---|---|---|---|---|---|
| C1 Fit to SCAT's behaviour | 0.150 | 5: SCAT's own page form; the oracle already runs on it | 2: not SCAT's form and not for hand editing; SCAT's own export is Turtle but unstable with blank nodes | 2: not SCAT's form; hand-editable but unfamiliar to its users | 1: unreadable to SCAT's users and no part of its behaviour | 4: SCAT's pages stay as they are; only an adapter to the exchange form is added |
| C2 Fit to ANT's needs | 0.150 | 2: table rows are binary; n-ary waivers and scopes need new conventions | 5: ANT's form: per case and perspective files, named records, byte determinism enforced in CI | 4: complete for RDF and has named graphs in 1.1, but ANT's tools work on Turtle | 3: carries every ANT record and gives CI byte stability, but ANT's review artefact needs text a person reads | 3: ANT's records go out canonically, but a waiver or a scope is authored as its own page with frontmatter and list fields, a convention E must add as A would |
| C3 Determinism and byte round trip | 0.200 | 3: the writer is deterministic (spike M1, M2, M3), but 4 of 4 hand-edited variants are rewritten or refused on first save; lower confidence, since the spike used a surrogate writer, not scat-tools' own | 3: 1 distinct output with named records, but with blank nodes the builds and the hash seeds give different bytes (spike M1, M3) | 2: the spec has no canonical form; output differed across hash seeds even with keys sorted (spike M3) | 5: 1 distinct output in every spike measurement, with and without blank nodes | 4: the exchange form is byte-stable (spike, D); pages are normalised on first save as in A |
| C4 Diff-ability for review | 0.100 | 5: line oriented; one edited description changes 2 lines (spike M4) | 4: 2 lines per edit, but with fresh blank nodes every rebuild differs, so a rebuilt file is all noise (spike M1) | 3: 2 lines per edit (spike M4), but 2959 bytes against 1375 for the same model, nested, and unstable across hash seeds (spike M3) | 4: one line per triple and 2 lines per edit, but sorted lines move when names change | 4: pages diff as lines; the canonical form diffs as one line per triple; two forms to review |
| C5 Hand-editing and readability | 0.100 | 5: written to be edited by hand in Obsidian (page-contracts) | 2: readable to a trained reader; ANT forbids hand edits of Turtle | 3: plain JSON in any editor, but verbose and nested | 1: not meant to be read or edited | 5: people edit the page form; the exchange form is never edited |
| C6 Reuse, stability and maintenance | 0.150 | 3: PyYAML is stable, but scat-tools has a tag (v0.1.0) and no release, no licence file and no user beyond us | 4: rdflib is released, active, BSD-3 and a pySHACL dependency; ant-rdf has no release | 4: rdflib and PyLD are released and active; PyLD has 1,684 dependent repositories | 3: a W3C Recommendation, but PyLD 3.3.0 offers URDNA2015 only; RDFC-1.0 is in an unreleased 4.0.0 that adds an rdflib dependency and breaks the N-Quads interface | 2: two forms and our own adapter to maintain, on top of A's marks (no licence) and D's PyLD limit |
| C7 Reversibility | 0.100 | 3: the form is bespoke; leaving it means rewriting the reader and the writer | 4: a W3C standard that any RDF tool reads; leaving it costs a parse and a write | 4: a W3C Recommendation and plain JSON; leaving it is a parse and a write | 4: the simplest RDF syntax; leaving it is a parse and a write | 3: either half can be dropped alone, but the adapter binds them |
| C8 Carrying X_P beside X_D and a coupling constraint | 0.050 | 3: status sits beside the domain fields, so requiredFrom reads in one place, but the format does not keep X_P apart | 4: status is a triple on the record; X_P can sit in its own file or graph | 4: named graphs can hold X_P apart from X_D | 3: quads give a graph per scope or per factor, with no support for a field's required status | 3: status stays a frontmatter field; the exchange form carries X_P as its own graph |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| **A Frontmatter with Markdown tables** | **3.55** | 1 |
| B Deterministic Turtle | 3.45 | 3 |
| C JSON-LD 1.1 | 3.10 | 4 |
| D Canonical N-Quads | 3.10 | 4 |
| E Authoring surface plus canonical exchange form | 3.50 | 2 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: A Frontmatter with Markdown tables.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Fit to SCAT's behaviour: 0.00 B; 0.12 A
- C2 Fit to ANT's needs: 0.00 A; 0.18 B
- C3 Determinism and byte round trip: 0.00 A; 0.24 E; 0.43 D
- C4 Diff-ability for review: 0.00 E; 0.05 A
- C5 Hand-editing and readability: 0.00 B; 0.07 A
- C6 Reuse, stability and maintenance: 0.00 E; 0.11 A; 0.23 B
- C7 Reversibility: 0.00 A; 0.18 B
- C8 Carrying X_P beside X_D and a coupling constraint: 0.00 A; 0.14 B

Random weights (Dirichlet(1), 50000 draws, seed 0): A 45.6%; B 37.3%; C 1.0%; D 4.9%; E 11.2%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): A 31.6%; B 26.4%; C 5.6%; D 3.5%; E 33.0%.
Both perturbed (50000 draws, seed 2): A 29.1%; B 27.4%; C 13.0%; D 6.9%; E 23.6%.

Most uncertain cell (E Authoring surface plus canonical exchange form on C6 Reuse, stability and maintenance), varied over 1 to 3:

| Score | A Frontmatter with Markdown tables | B Deterministic Turtle | C JSON-LD 1.1 | D Canonical N-Quads | E Authoring surface plus canonical exchange form | Winner |
|---|---|---|---|---|---|---|
| 1 | 3.55 | 3.45 | 3.10 | 3.10 | 3.35 | A |
| 2 | 3.55 | 3.45 | 3.10 | 3.10 | 3.50 | A |
| 3 | 3.55 | 3.45 | 3.10 | 3.10 | 3.65 | E |

Also varied: E Authoring surface plus canonical exchange form on C2 Fit to ANT's needs, over 2 to 4:

| Score | A Frontmatter with Markdown tables | B Deterministic Turtle | C JSON-LD 1.1 | D Canonical N-Quads | E Authoring surface plus canonical exchange form | Winner |
|---|---|---|---|---|---|---|
| 2 | 3.55 | 3.45 | 3.10 | 3.10 | 3.35 | A |
| 3 | 3.55 | 3.45 | 3.10 | 3.10 | 3.50 | A |
| 4 | 3.55 | 3.45 | 3.10 | 3.10 | 3.65 | E |

Also varied: E Authoring surface plus canonical exchange form on C3 Determinism and byte round trip, over 3 to 5:

| Score | A Frontmatter with Markdown tables | B Deterministic Turtle | C JSON-LD 1.1 | D Canonical N-Quads | E Authoring surface plus canonical exchange form | Winner |
|---|---|---|---|---|---|---|
| 3 | 3.55 | 3.45 | 3.10 | 3.10 | 3.30 | A |
| 4 | 3.55 | 3.45 | 3.10 | 3.10 | 3.50 | A |
| 5 | 3.55 | 3.45 | 3.10 | 3.10 | 3.70 | E |

Also varied: E Authoring surface plus canonical exchange form on C4 Diff-ability for review, over 3 to 5:

| Score | A Frontmatter with Markdown tables | B Deterministic Turtle | C JSON-LD 1.1 | D Canonical N-Quads | E Authoring surface plus canonical exchange form | Winner |
|---|---|---|---|---|---|---|
| 3 | 3.55 | 3.45 | 3.10 | 3.10 | 3.40 | A |
| 4 | 3.55 | 3.45 | 3.10 | 3.10 | 3.50 | A |
| 5 | 3.55 | 3.45 | 3.10 | 3.10 | 3.60 | E |

Also varied: A Frontmatter with Markdown tables on C1 Fit to SCAT's behaviour, over 3 to 5:

| Score | A Frontmatter with Markdown tables | B Deterministic Turtle | C JSON-LD 1.1 | D Canonical N-Quads | E Authoring surface plus canonical exchange form | Winner |
|---|---|---|---|---|---|---|
| 3 | 3.25 | 3.45 | 3.10 | 3.10 | 3.50 | E |
| 4 | 3.40 | 3.45 | 3.10 | 3.10 | 3.50 | E |
| 5 | 3.55 | 3.45 | 3.10 | 3.10 | 3.50 | A |

Also varied: B Deterministic Turtle on C3 Determinism and byte round trip, over 2 to 5:

| Score | A Frontmatter with Markdown tables | B Deterministic Turtle | C JSON-LD 1.1 | D Canonical N-Quads | E Authoring surface plus canonical exchange form | Winner |
|---|---|---|---|---|---|---|
| 2 | 3.55 | 3.25 | 3.10 | 3.10 | 3.50 | A |
| 3 | 3.55 | 3.45 | 3.10 | 3.10 | 3.50 | A |
| 4 | 3.55 | 3.65 | 3.10 | 3.10 | 3.50 | B |
| 5 | 3.55 | 3.85 | 3.10 | 3.10 | 3.50 | B |
<!-- robustness:end -->

Robustness verdict: not robust: A leads E by only 0.05 and wins 45.6% of random weightings (B 37.3%, E 11.2%, D 4.9%, C 1.0%); E leads if one of its cells rises by one point on C2 (to 4), C3 (to 4), C6 (to 3) or C4 (to 5), and E, A and the rest swap places under both perturbed (E 23.6%, A 29.1%); a one-point drop in A's score on C1 (to 4) lets E lead (3.50 against 3.40); B leads if its score on C3 rises to 4 (3.65 against 3.55), or if the weight of C2 exceeds 0.18, C6 exceeds 0.23, C7 exceeds 0.18 or C8 exceeds 0.14; D leads if the weight of C3 exceeds 0.43.

## Assumptions about the other studies

The studies run in parallel, so this one assumes only the seed alternatives of the D-1 record (section 9.2).

- Serialization is separate from the store. If TS-2 keeps the Markdown vault with a derived graph (SCAT as is), A is the store's own form and the question left for TS-3 is the exchange form of the derived graph, where B or D leads on determinism; E reduces to A as the authoring surface with the exchange form of the derived graph, and the choice between A and E becomes whether to add that exchange form. If TS-2 keeps deterministic Turtle per scope (ant-rdf as is), B is the store and TS-3 reduces to confirming it; the recommendation changes to B, since E's second form is then the store itself. If TS-2 picks a quad store with a graph per scope, the exchange form is TriG or N-Quads, which favours D, and E over A. If TS-2 picks an event log with projections, the log's own record form is settled there and this study scores only the projections.
- TS-4 (where process state lives): a separate file or records in the store mean the same form is written twice, which A and B handle and which the criteria do not separate; fields in the record favour A (status already sits in frontmatter, X-38).
- TS-1 (conformance engine): an engine that reads a graph (SHACL via a validator) reads any form after a parse, so TS-1 does not change this ranking; a rule catalogue in code reads A directly, which helps A a little on C1. Neither changes which alternative leads.
- Under the leading alternative of each other study, the recommendation here changes only if TS-2 chooses Turtle or a quad store, as stated; the joint study reconciles this.

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides, and records the decision in `WP2-decisions.md`. The recommendation is A, with E offered beside it as the ACE's choice: A is the default if the adapter that E needs is not wanted. The two are within 0.05 (A 3.55, E 3.50, B 3.45), and under random weights A wins 45.6%, B 37.3% and E 11.2%; with scores perturbed as well, E rises to 23.6% against A's 29.1%. E's cells that matter (C2, C3, C4, C6) rest on A's and D's evidence and on no measurement of the adapter itself: its round trip between pages and canonical N-Quads was not run, so E's position is the least certain of the five. SCAT and ANT pull opposite ways (SCAT edits by hand and tolerates normalisation; ANT forbids hand edits and demands byte determinism), so a single form is a compromise; E is the answer if the ACE wants both properties, and its added cost is the adapter and a second form to maintain.

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A Frontmatter with Markdown tables | recommended | highest weighted score (3.55); the only form SCAT's oracle runs on, but weak on n-ary records and on byte determinism after hand edits; the default if no adapter is wanted | scat-tools still has no GitHub release (it has the tag v0.1.0) and no licence file when the base takes a dependency on its reader; or ANT needs n-ary record kinds the page conventions cannot carry |
| B Deterministic Turtle | not recommended | third (3.45); ANT's own form, but not hand-editable and unstable once blank nodes are used | TS-2 selects deterministic Turtle per scope as the store; or the spike is repeated on the base's own blank-node model and gives one distinct output |
| C JSON-LD 1.1 | not recommended | joint fourth (3.10); no canonical form, verbose, unstable across hash seeds | a pairing needs a web or JSON-only consumer of the records; or rdflib's JSON-LD output stays the same over five hash seeds |
| D Canonical N-Quads | not recommended | joint fourth (3.10); the only form stable with blank nodes, but no hand reading, so it is half of E | the joint study keeps an exchange form separate from the authoring surface and rejects an adapter; or PyLD 4.0.0, unreleased and listed in its changelog as adding RDFC-1.0 and an rdflib dependency, is released and breaks the N-Quads interface the spike used |
| E Authoring surface plus canonical exchange form | not recommended | second (3.50), 0.05 behind A and offered with A as the ACE's choice; its lead cells rest on no measurement of the adapter | the ACE wants byte determinism and hand editing together; or the adapter is built and its round trip on SCAT's regression vault is byte-stable; or ANT's dry-run review needs a canonical file in CI |

Consequences for the other studies: if the ACE chooses A or E, the process state of TS-4 shares the page form; the base must define a reader contract for the status field and the table (mission D-2), since SCAT's code reads it today. If TS-2 stores deterministic Turtle, E collapses to B. For the mission: scat-tools has no licence file, which blocks any reuse of its reader in this public repository until one is added (proposed amendment candidate under mission R-10, for the chief engineer).

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| The tables equal the script output | `uv run python docs/trade-studies/ts3_scoring.py --check` | pass |
| Sections, alternatives, stability, criteria, evidence ids, sources, recommendation | `uv run python docs/trade-studies/check_studies.py --root docs/trade-studies` | see the unit report |
| The spike's output equals the quoted output | the command under "Spike: round trip and determinism" | pass at the time of writing, 2026-12-20 |

## Sources

- [A, E] scat-tools@ae1ba7d:contracts/page-contracts.md accessed 2026-12-20 - page form, frontmatter, the Edges told table
- [A] scat-tools@ae1ba7d:src/scat_tools/vault.py accessed 2026-12-20 - the reader of frontmatter with PyYAML
- [A] scat-tools@ae1ba7d:pyproject.toml accessed 2026-12-20 - version 0.2.0.dev0, no licence field
- [A] https://api.github.com/repos/DynamicalSystemsGroup/scat-tools/releases accessed 2026-12-20 - no releases
- [A] https://api.github.com/repos/DynamicalSystemsGroup/scat-tools/tags?per_page=5 accessed 2026-12-20 - tags exist, v0.1.0 first
- [A] https://api.github.com/repos/DynamicalSystemsGroup/scat-tools/commits?per_page=1 accessed 2026-12-20 - last commit on the default branch
- [A] https://pypi.org/project/PyYAML/ accessed 2026-12-20 - release 6.0.5 of 2026-12-15, MIT
- [A] https://api.github.com/repos/yaml/pyyaml/commits?per_page=1 accessed 2026-12-20 - last commit 2026-12-14
- [A] https://pypi.org/pypi/python-frontmatter/json accessed 2026-12-20 - component option, 1.3.0
- [A] https://pypi.org/pypi/markdown-it-py/json accessed 2026-12-20 - component option, 4.4.0
- [B] ant-rdf@d71b34e:src/ant_rdf/serialize.py accessed 2026-12-20 - the deterministic Turtle writer
- [B] ant-rdf@d71b34e:tests/test_serialize_determinism.py accessed 2026-12-20 - the byte-identity tests
- [B] ant-rdf@d71b34e:.github/workflows/compile.yml accessed 2026-12-20 - the CI determinism gate
- [B] ant-rdf@d71b34e:pyproject.toml accessed 2026-12-20 - version 0.1.0, rdflib dependency
- [B] ant-rdf@d71b34e:LICENSE-CODE accessed 2026-12-20 - Apache-2.0
- [B] https://api.github.com/repos/mzargham/ant-rdf/releases accessed 2026-12-20 - no releases
- [B, C] https://pypi.org/pypi/rdflib/json accessed 2026-12-20 - 7.6.0 of 2026-02-13, BSD-3-Clause, release dates
- [B, C] https://api.github.com/repos/RDFLib/rdflib/commits?per_page=1 accessed 2026-12-20 - last commit 2026-12-20
- [B, C] https://api.github.com/repos/RDFLib/rdflib/issues?state=all&per_page=3&sort=updated accessed 2026-12-20 - issue activity
- [B, C] https://github.com/RDFLib/rdflib accessed 2026-12-20 - licence, stars, 8.0.0 in development
- [B] https://pypi.org/pypi/pyshacl/json accessed 2026-12-20 - pySHACL requires rdflib, an independent adopter
- [C, D, E] https://pypi.org/pypi/PyLD/json accessed 2026-12-20 - 3.3.0 of 2026-09-02, BSD-3-Clause
- [C, D, E] https://github.com/digitalbazaar/pyld accessed 2026-12-20 - README describes version 4 with RDFC10 default; BSD-3-Clause
- [C, D, E] https://raw.githubusercontent.com/digitalbazaar/pyld/master/CHANGELOG.md accessed 2026-12-20 - 4.0.0 unreleased (RDFC10, rdflib dependency, breaking N-Quads change); 3.3.0 of 2026-09-02
- [C, D] https://api.github.com/repos/digitalbazaar/pyld/commits?per_page=1 accessed 2026-12-20 - last commit 2026-12-14
- [C, D] https://github.com/digitalbazaar/pyld/network/dependents accessed 2026-12-20 - 1,684 repositories, 192 packages
- [C] https://www.w3.org/TR/json-ld11/ accessed 2026-12-20 - Recommendation of 2020-07-16
- [C] https://rdflib.readthedocs.io/en/stable/ accessed 2026-12-20 - the formats rdflib parses and serializes
- [D, E] https://www.w3.org/TR/rdf-canon/ accessed 2026-12-20 - Recommendation of 2024-05-21, deterministic blank node labels
- [general] https://www.w3.org/TR/rdf12-turtle/ accessed 2026-12-20 - Turtle 1.2 is a Working Draft, no canonical form stated
