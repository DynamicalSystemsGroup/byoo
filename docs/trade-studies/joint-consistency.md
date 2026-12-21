# Joint consistency of TS-1 to TS-4

Question: TS-1, TS-2, TS-3, TS-4
Script: joint_scoring.py
Decision: pending

Status: a joint view for the ACE (WP2 D-4). It recommends and records no decision. Prepared 2026-12-20. It is the reconciliation of three studies written in parallel from the D-1 seed alternatives: `ts1-conformance-engine.md`, `ts2-ts4-canonical-store-and-process-state.md` (the study that is mission D-6; two stages, TS-2 and TS-4) and `ts3-serialization.md`. The scores are those of the studies, imported by `joint_scoring.py`, not retyped. The ranking by sums is a reading aid; the ACE decides, and records each decision in `WP2-decisions.md` (WP2 default 14).

## What the ACE decides jointly

Four choices are in play: the conformance engine (TS-1), the canonical store (TS-2), where process state lives (TS-4) and the serialization (TS-3). The studies each recommend one alternative. The decision that cannot be made one study at a time is **the pair of the store and the serialization** (TS-2 with TS-3): the recommended Turtle store (ant-rdf as it is) and the recommended pages form pull in opposite directions (see "The recommended set, pair by pair"). Whether that pair is merely costly or cannot stand depends on one judgement the ACE holds: whether SCAT's pages must remain the canonical, hand-written form of the records. The other choices can be made on their own studies: TS-1 and TS-4 are compatible with every recommended alternative of the others, or costly only in ways that do not change which alternative leads.

## The studies' own recommendations

| Study | Recommended | Score | Runner-up | Robustness (the study's verdict) |
|---|---|---|---|---|
| TS-1 conformance engine | C Mixture: pySHACL plus one declared rule form | 3.74 | A pySHACL as is, 3.64 | not robust: C and A are the same engine; the lead rests on a runner that is not built |
| TS-2 canonical store | B Deterministic Turtle per scope (ant-rdf as it is) | 3.58 | E Event files in git with projections, 3.36 | not robust: B wins 43.6% of random weightings |
| TS-3 serialization | A Frontmatter with Markdown tables, with E beside it | 3.55 | E Authoring surface plus canonical exchange form, 3.50 | not robust: A leads E by 0.05 and wins 45.6% of random weightings |
| TS-4 process state (under TS-2 B) | R Records in the store | 3.62 | P Separate file, 3.34 | robust to its uncertain cell, 47.6% of random weightings |

## Dependency table

For each ordered pair of studies, what a choice in the first constrains in the second, and why. The matrix below says which alternatives that constraint bites.

| From | To | What the choice constrains | Why |
|---|---|---|---|
| TS-1 engine | TS-2 store | whether the store must hand the engine a graph, files or pages | pySHACL and rudof read an rdflib graph, Jena reads files, SCAT's catalogue reads Markdown pages (`ts1`, Assumptions) |
| TS-2 store | TS-1 engine | whether the engine reads a derived graph or the stored one, and how many times it runs | a vault derives its graph; Turtle per scope and event files give a stored graph one scope at a time; a quad store needs the TBox added to each named graph; an event log needs a projection first |
| TS-1 engine | TS-3 serialization | whether a parse step stands between the form and the engine | an RDF engine reads any RDF form after a parse; the catalogue reads pages and nothing else |
| TS-3 serialization | TS-1 engine | whether the engine's rules see pages or triples | a form with no pages forces the catalogue to be given a page-shaped view; the forms Jena and rudof read natively were not examined in TS-1 |
| TS-1 engine | TS-4 process state | who merges X_P with X_D for a coupling check such as `requiredFrom` | the check needs both in one graph or one runner: the runner of TS-1 C is where the merge belongs; bare pySHACL needs code beside it; the catalogue reads a state file as SCAT does |
| TS-4 process state | TS-1 engine | whether any merge is needed at all | fields in the record need none; a separate file or records in the store need a merge; history must first be projected into a graph |
| TS-2 store | TS-3 serialization | whether the exchange form is the store's own form or a second, derived one | Turtle is both for TS-2 B; pages are both for TS-2 A; N-Quads is the dump of a quad store; for an event log or event files every form is a projection |
| TS-3 serialization | TS-2 store | who may write the records and in which form they are canonical | ant-rdf's Turtle is written only by its CLI and is byte-checked in CI; pages are edited by hand; one record set cannot have both as its canonical form |
| TS-2 store | TS-4 process state | where process records can live and whether two clones can both move a stage | a store of files merges as text; a binary store directory or a SQLite log cannot be merged by git (the spikes of TS-2 and TS-4) |
| TS-4 process state | TS-2 store | whether the store must hold append-only, attributable process records | records in the store need a store with a graph or file for X_P and one writer per record; a separate file or a field does not |
| TS-3 serialization | TS-4 process state | whether n-ary process records (a waiver with its author, justification and expiry) have a native shape | RDF forms have it; table rows are binary and need a convention |
| TS-4 process state | TS-3 serialization | whether the same form is written twice | fields in the record favour pages (status already sits in frontmatter, X-38); a separate file or records in the store write a second form beside the first |

## Compatibility matrix

Every alternative of each study against every alternative of each of the others: 135 cells. A cell is `compatible` (the two can be held together at no cost the studies did not already score), `costly` (they can, at an extra cost the reason names) or `incompatible` (they cannot both hold, for the reason given). The matrix is the analyst's reading of the studies' own statements and spikes; where a study did not examine a point, the reason says so. Short names are those of the studies' Alternatives tables, copied under "Alternatives as the studies name them".

### The grid

<!-- grid:begin -->
TS-1 (rows) by TS-2 (columns):

| TS-1 \ TS-2 | TS-2 A Markdown vault with derived graph | TS-2 B Deterministic Turtle per scope | TS-2 C Quad store, graph per scope | TS-2 D Event log with projections | TS-2 E Event files in git with projections |
|---|---|---|---|---|---|
| TS-1 A pySHACL as is | compatible | compatible | costly | costly | compatible |
| TS-1 B SCAT rule catalogue as is | compatible | costly | costly | costly | costly |
| TS-1 C Mixture: pySHACL plus one declared rule form | compatible | compatible | costly | costly | compatible |
| TS-1 D rudof (pyrudof) | compatible | compatible | costly | costly | compatible |
| TS-1 E Apache Jena SHACL | costly | compatible | costly | costly | compatible |

TS-1 (rows) by TS-3 (columns):

| TS-1 \ TS-3 | TS-3 A Frontmatter with Markdown tables | TS-3 B Deterministic Turtle | TS-3 C JSON-LD 1.1 | TS-3 D Canonical N-Quads | TS-3 E Authoring surface plus canonical exchange form |
|---|---|---|---|---|---|
| TS-1 A pySHACL as is | compatible | compatible | compatible | compatible | compatible |
| TS-1 B SCAT rule catalogue as is | compatible | costly | costly | costly | costly |
| TS-1 C Mixture: pySHACL plus one declared rule form | compatible | compatible | compatible | compatible | compatible |
| TS-1 D rudof (pyrudof) | compatible | compatible | costly | costly | costly |
| TS-1 E Apache Jena SHACL | costly | compatible | costly | costly | costly |

TS-1 (rows) by TS-4 (columns):

| TS-1 \ TS-4 | TS-4 P Separate file | TS-4 Q Fields in the record | TS-4 R Records in the store | TS-4 S Version-control history |
|---|---|---|---|---|
| TS-1 A pySHACL as is | costly | compatible | costly | costly |
| TS-1 B SCAT rule catalogue as is | compatible | compatible | costly | costly |
| TS-1 C Mixture: pySHACL plus one declared rule form | compatible | compatible | compatible | costly |
| TS-1 D rudof (pyrudof) | costly | compatible | costly | costly |
| TS-1 E Apache Jena SHACL | costly | compatible | costly | costly |

TS-2 (rows) by TS-3 (columns):

| TS-2 \ TS-3 | TS-3 A Frontmatter with Markdown tables | TS-3 B Deterministic Turtle | TS-3 C JSON-LD 1.1 | TS-3 D Canonical N-Quads | TS-3 E Authoring surface plus canonical exchange form |
|---|---|---|---|---|---|
| TS-2 A Markdown vault with derived graph | compatible | costly | costly | costly | compatible |
| TS-2 B Deterministic Turtle per scope | costly | compatible | costly | costly | costly |
| TS-2 C Quad store, graph per scope | costly | costly | costly | compatible | costly |
| TS-2 D Event log with projections | costly | compatible | costly | compatible | costly |
| TS-2 E Event files in git with projections | costly | compatible | costly | compatible | costly |

TS-2 (rows) by TS-4 (columns):

| TS-2 \ TS-4 | TS-4 P Separate file | TS-4 Q Fields in the record | TS-4 R Records in the store | TS-4 S Version-control history |
|---|---|---|---|---|
| TS-2 A Markdown vault with derived graph | compatible | compatible | costly | costly |
| TS-2 B Deterministic Turtle per scope | compatible | compatible | compatible | costly |
| TS-2 C Quad store, graph per scope | costly | compatible | costly | costly |
| TS-2 D Event log with projections | costly | costly | costly | costly |
| TS-2 E Event files in git with projections | compatible | costly | compatible | costly |

TS-3 (rows) by TS-4 (columns):

| TS-3 \ TS-4 | TS-4 P Separate file | TS-4 Q Fields in the record | TS-4 R Records in the store | TS-4 S Version-control history |
|---|---|---|---|---|
| TS-3 A Frontmatter with Markdown tables | compatible | compatible | costly | compatible |
| TS-3 B Deterministic Turtle | compatible | compatible | compatible | compatible |
| TS-3 C JSON-LD 1.1 | compatible | compatible | costly | compatible |
| TS-3 D Canonical N-Quads | costly | costly | compatible | compatible |
| TS-3 E Authoring surface plus canonical exchange form | compatible | compatible | costly | compatible |
<!-- grid:end -->

### Counts

<!-- counts:begin -->
| Pair of studies | Cells | Compatible | Costly | Incompatible |
|---|---|---|---|---|
| TS-1 by TS-2 | 25 | 12 | 13 | 0 |
| TS-1 by TS-3 | 25 | 14 | 11 | 0 |
| TS-1 by TS-4 | 20 | 8 | 12 | 0 |
| TS-2 by TS-3 | 25 | 8 | 17 | 0 |
| TS-2 by TS-4 | 20 | 8 | 12 | 0 |
| TS-3 by TS-4 | 20 | 15 | 5 | 0 |
| All | 135 | 65 | 70 | 0 |
<!-- counts:end -->

### Every cell with its reason

<!-- detail:begin -->
| First | Second | Cell | Reason or extra cost |
|---|---|---|---|
| TS-1 A | TS-2 A | compatible | pySHACL reads the rdflib graph that SCAT derives from the vault |
| TS-1 A | TS-2 B | compatible | ant-rdf's Turtle parses to an rdflib graph, one scope at a time |
| TS-1 A | TS-2 C | costly | a graph is exported per named graph and the TBox added to each, as the spike did |
| TS-1 A | TS-2 D | costly | a projection of the log must be assembled into a graph before each run |
| TS-1 A | TS-2 E | compatible | the committed Turtle projection parses to an rdflib graph |
| TS-1 B | TS-2 A | compatible | the catalogue runs on SCAT's pages and derived graph as it is |
| TS-1 B | TS-2 B | costly | no pages in the store: the 31 rules need a page-shaped view, a Markdown cache that is a vault in all but name |
| TS-1 B | TS-2 C | costly | no pages in a quad store: the same page-shaped view must be generated for every run |
| TS-1 B | TS-2 D | costly | no pages in a log: the same page-shaped view must be projected from events |
| TS-1 B | TS-2 E | costly | no pages in event files: the same page-shaped view must be projected beside the events |
| TS-1 C | TS-2 A | compatible | the runner reads the derived graph and applies the code rules to the pages |
| TS-1 C | TS-2 B | compatible | the runner reads the parsed Turtle of each scope |
| TS-1 C | TS-2 C | costly | the runner assembles a graph per named graph and adds the TBox to each |
| TS-1 C | TS-2 D | costly | the runner reads a projection that it must first build |
| TS-1 C | TS-2 E | compatible | the runner reads the committed Turtle projection |
| TS-1 D | TS-2 A | compatible | reads the derived graph, once the binding installs (it failed to import on this host) |
| TS-1 D | TS-2 B | compatible | reads the parsed Turtle of each scope, once the binding installs |
| TS-1 D | TS-2 C | costly | a graph per named graph is assembled first; rudof was not run on one |
| TS-1 D | TS-2 D | costly | a projection is assembled into a graph first; rudof was not run on one |
| TS-1 D | TS-2 E | compatible | reads the committed Turtle projection, once the binding installs |
| TS-1 E | TS-2 A | costly | the derived graph is written to a file for the JVM subprocess on every run |
| TS-1 E | TS-2 B | compatible | Jena reads the Turtle files of a scope directly |
| TS-1 E | TS-2 C | costly | named graphs are dumped to files for the JVM on every run |
| TS-1 E | TS-2 D | costly | a projection is exported to files for the JVM on every run |
| TS-1 E | TS-2 E | compatible | Jena reads the committed Turtle projection files directly |
| TS-1 A | TS-3 A | compatible | pySHACL reads the graph SCAT already derives from pages |
| TS-1 A | TS-3 B | compatible | Turtle parses to the graph the engine reads |
| TS-1 A | TS-3 C | compatible | rdflib parses JSON-LD to the graph the engine reads |
| TS-1 A | TS-3 D | compatible | N-Quads parse to the graph the engine reads |
| TS-1 A | TS-3 E | compatible | the exchange form parses to a graph, and the pages derive one as in A |
| TS-1 B | TS-3 A | compatible | pages are what the catalogue reads, as it is |
| TS-1 B | TS-3 B | costly | Turtle holds no pages: the rules need a page-shaped view generated from it |
| TS-1 B | TS-3 C | costly | JSON-LD holds no pages: the same page-shaped view is generated |
| TS-1 B | TS-3 D | costly | N-Quads hold no pages: the same page-shaped view is generated |
| TS-1 B | TS-3 E | costly | the pages are the authoring surface, but records that arrive as N-Quads need pages materialised first |
| TS-1 C | TS-3 A | compatible | the runner applies code rules to page data and shapes to the derived graph |
| TS-1 C | TS-3 B | compatible | the runner reads the parsed graph |
| TS-1 C | TS-3 C | compatible | the runner reads the parsed graph |
| TS-1 C | TS-3 D | compatible | the runner reads the parsed graph |
| TS-1 C | TS-3 E | compatible | the runner reads pages and the parsed exchange form alike |
| TS-1 D | TS-3 A | compatible | reads the graph that SCAT derives from pages, once the binding installs |
| TS-1 D | TS-3 B | compatible | Turtle is read directly by an RDF engine |
| TS-1 D | TS-3 C | costly | a Turtle file is written from JSON-LD first; TS-1 did not check rudof on it |
| TS-1 D | TS-3 D | costly | a Turtle file is written from N-Quads first; TS-1 did not check rudof on it |
| TS-1 D | TS-3 E | costly | a Turtle file is written from the exchange form first; not checked |
| TS-1 E | TS-3 A | costly | pages derive to a graph and a file is written for the JVM on every run |
| TS-1 E | TS-3 B | compatible | Jena reads Turtle files directly |
| TS-1 E | TS-3 C | costly | a Turtle file is written from JSON-LD first; TS-1 did not check Jena on it |
| TS-1 E | TS-3 D | costly | a Turtle file is written from N-Quads first; TS-1 did not check Jena on it |
| TS-1 E | TS-3 E | costly | a Turtle file is written from the exchange form first; not checked |
| TS-1 A | TS-4 P | costly | the process file is merged into the graph in code before the shapes run, as the spike merged the TBox |
| TS-1 A | TS-4 Q | compatible | status sits in the record, in one graph, so no merge is needed |
| TS-1 A | TS-4 R | costly | two graphs are merged in code before the shapes run |
| TS-1 A | TS-4 S | costly | history is projected into a graph first, and a bare engine has nothing to do the projecting |
| TS-1 B | TS-4 P | compatible | it is SCAT's own way: rules read lifecycle.toml beside the pages |
| TS-1 B | TS-4 Q | compatible | it is SCAT's own way: rules read the page status |
| TS-1 B | TS-4 R | costly | process records in a graph need a reader the page-and-state-file rules do not have |
| TS-1 B | TS-4 S | costly | the rules do not read history, so a projection is written |
| TS-1 C | TS-4 P | compatible | the runner merges the two sources, which is where the merge belongs |
| TS-1 C | TS-4 Q | compatible | status sits in the record, so no merge is needed |
| TS-1 C | TS-4 R | compatible | the runner joins process records to domain records through one interface |
| TS-1 C | TS-4 S | costly | the runner would host the projection of history, code the base adds |
| TS-1 D | TS-4 P | costly | the process file is merged into the graph in code first; rudof was not run on it |
| TS-1 D | TS-4 Q | compatible | status sits in the record, in one graph |
| TS-1 D | TS-4 R | costly | two graphs are merged in code first; rudof was not run on it |
| TS-1 D | TS-4 S | costly | history is projected into a graph first |
| TS-1 E | TS-4 P | costly | the process file is merged into a file for the JVM on every run |
| TS-1 E | TS-4 Q | compatible | status sits in the record, in one file the JVM reads |
| TS-1 E | TS-4 R | costly | two graphs are merged and written to a file for the JVM on every run |
| TS-1 E | TS-4 S | costly | history is projected and written to a file for the JVM on every run |
| TS-2 A | TS-3 A | compatible | the pages are the store's own form |
| TS-2 A | TS-3 B | costly | an exchange export of the derived graph, in a form TS-3 found unstable with blank nodes |
| TS-2 A | TS-3 C | costly | an exchange export of the derived graph, with no canonical form |
| TS-2 A | TS-3 D | costly | an exchange export with canonicalisation that the vault itself never uses |
| TS-2 A | TS-3 E | compatible | pages stay the authoring surface and the derived graph is exchanged canonically: E's premise |
| TS-2 B | TS-3 A | costly | TS-3 A beside a Turtle store needs a converter (TS-2, Assumptions): pages are hand-edited and the store is written only by ant-rdf's CLI, so every edit is converted and regenerated; it is incompatible only if pages must be the canonical hand-written form of the same records |
| TS-2 B | TS-3 B | compatible | it is the store's own form: TS-3 reduces to confirming it |
| TS-2 B | TS-3 C | costly | a second form derived from the Turtle files, with no canonical form |
| TS-2 B | TS-3 D | costly | a second form derived from the Turtle files, by a PyLD step beside rdflib |
| TS-2 B | TS-3 E | costly | TS-3 says E collapses to B: the N-Quads half is redundant and the pages half is a read-back into the store that TS-2 could not score |
| TS-2 C | TS-3 A | costly | pages cannot carry a graph per scope without a new convention |
| TS-2 C | TS-3 B | costly | Turtle holds one graph; TriG for a graph per scope is noted in TS-3 and not scored |
| TS-2 C | TS-3 C | costly | JSON-LD can carry named graphs, but it is written from the quads with no canonical form |
| TS-2 C | TS-3 D | compatible | N-Quads is the quad store's own dump form |
| TS-2 C | TS-3 E | costly | the exchange half is N-Quads, but the pages adapter over a store with no pages is the cost TS-3 priced into E |
| TS-2 D | TS-3 A | costly | pages would be a projection of the log, written and then edited back through events |
| TS-2 D | TS-3 B | compatible | a Turtle projection of the log is the natural reviewable form |
| TS-2 D | TS-3 C | costly | a second projection, with no canonical form |
| TS-2 D | TS-3 D | compatible | canonical N-Quads of a projection, hashable and stable |
| TS-2 D | TS-3 E | costly | the exchange half is N-Quads, but the pages adapter over a log with no pages is the cost TS-3 priced into E and TS-2 did not score |
| TS-2 E | TS-3 A | costly | pages would be a projection beside the event files, edited back through events |
| TS-2 E | TS-3 B | compatible | TS-2 E projects to deterministic Turtle, committed |
| TS-2 E | TS-3 C | costly | a second projection, with no canonical form |
| TS-2 E | TS-3 D | compatible | canonical N-Quads of the projection, hashable and stable |
| TS-2 E | TS-3 E | costly | the exchange half is N-Quads, but the pages adapter over event files with no pages is the cost TS-3 priced into E and TS-2 did not score |
| TS-2 A | TS-4 P | compatible | lifecycle.toml beside the vault, SCAT as it is |
| TS-2 A | TS-4 Q | compatible | status in page frontmatter, SCAT as it is |
| TS-2 A | TS-4 R | costly | the vault has no process record type; a records file beside the pages is new |
| TS-2 A | TS-4 S | costly | a check cannot read a status from history |
| TS-2 B | TS-4 P | compatible | a sorted file beside the Turtle merges as text unless the hunks touch |
| TS-2 B | TS-4 Q | compatible | a status field in a Turtle record is possible; TS-4 scores the mixing of the factors |
| TS-2 B | TS-4 R | compatible | ANT's waiver records are the model, and TS-4 is scored under B |
| TS-2 B | TS-4 S | costly | a check cannot read a status from history |
| TS-2 C | TS-4 P | costly | a file and a store are joined in code (TS-4 D8 falls to 2) |
| TS-2 C | TS-4 Q | compatible | status is a field of a record in the quad store |
| TS-2 C | TS-4 R | costly | a binary store directory cannot be merged, so two clones cannot both move the stage (D5 falls to 1), and leaving costs a dump (D7 falls to 2) |
| TS-2 C | TS-4 S | costly | a check cannot read a status from history |
| TS-2 D | TS-4 P | costly | a file beside a binary SQLite log, joined in code |
| TS-2 D | TS-4 Q | costly | a status as a field of an event payload is visible only in the projection |
| TS-2 D | TS-4 R | costly | StageMoved, StatusSet and Signed events are native, but the SQLite recorder cannot be merged by two clones (spike) and needs an export to files |
| TS-2 D | TS-4 S | costly | a check cannot read a status from history, though the log holds it |
| TS-2 E | TS-4 P | compatible | a file beside the event files merges as text |
| TS-2 E | TS-4 Q | costly | a status field is visible only in the projection; the events carry the changes |
| TS-2 E | TS-4 R | compatible | each move is an event file naming actor, time and reason (TS-4 D4 rises to 5) |
| TS-2 E | TS-4 S | costly | a check cannot read a status from history, though the events are files in git |
| TS-3 A | TS-4 P | compatible | a stage file is its own small form beside the pages |
| TS-3 A | TS-4 Q | compatible | status already sits in frontmatter (X-38) |
| TS-3 A | TS-4 R | costly | table rows are binary: ANT's n-ary waivers and process records need new conventions |
| TS-3 A | TS-4 S | compatible | git history holds any form |
| TS-3 B | TS-4 P | compatible | a Turtle process file is written as ant-rdf writes its records |
| TS-3 B | TS-4 Q | compatible | a status field in a Turtle record is a triple |
| TS-3 B | TS-4 R | compatible | ANT's waiver records are Turtle |
| TS-3 B | TS-4 S | compatible | git history holds any form |
| TS-3 C | TS-4 P | compatible | a small JSON-LD file is read by rdflib |
| TS-3 C | TS-4 Q | compatible | a status field in a JSON-LD record is a property |
| TS-3 C | TS-4 R | costly | append-only records over bytes that vary across hash seeds give noisy diffs |
| TS-3 C | TS-4 S | compatible | git history holds any form |
| TS-3 D | TS-4 P | costly | the stage cannot be read or edited by hand in N-Quads |
| TS-3 D | TS-4 Q | costly | a status field is unreadable to the people who set it |
| TS-3 D | TS-4 R | compatible | append-only records are sorted lines that merge and diff well |
| TS-3 D | TS-4 S | compatible | git history holds any form |
| TS-3 E | TS-4 P | compatible | the stage sits in the pages surface and is exchanged canonically |
| TS-3 E | TS-4 Q | compatible | status in frontmatter is hashed in the exchange form |
| TS-3 E | TS-4 R | costly | n-ary process records need a page form through the adapter, which is A's weakness |
| TS-3 E | TS-4 S | compatible | git history holds any form |
<!-- detail:end -->

### Alternatives as the studies name them

<!-- alternatives:begin -->
From `ts1-conformance-engine.md`:

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | pySHACL as is: the shapes are the rules; severity from `sh:severity`; fixes, waivers and cross-record rules in the base's code | pyshacl 0.40.2 with rdflib 7.6.0 | reuse as is |
| B | SCAT's rule catalogue as is: rules as registered Python functions, severity by status in code | scat-tools@ae1ba7d | reuse as is |
| C | Mixture: pySHACL for rules that are shapes, registered functions for rules that are not, and one declared rule form (a rule record naming id, tier, threshold, form and waivability) that the base's runner applies to both | pyshacl 0.40.2 with rdflib 7.6.0 and our runner | build |
| D | rudof as a SHACL engine through its Python binding | pyrudof 0.3.50 | reuse as is |
| E | Apache Jena SHACL through its command-line tool | jena-shacl 6.4.0 | reuse as is |

From `ts2-ts4-canonical-store-and-process-state.md`:

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | Markdown vault with derived graph (SCAT as it is) | scat-tools 0.2.0.dev0 at ae1ba7d | reuse as is |
| B | Deterministic Turtle per scope (ant-rdf as it is) | ant-rdf 0.1.0 at d71b34e, with rdflib 7.6.0 | reuse as is |
| C | Quad store, one graph per scope | pyoxigraph 0.5.14 (Oxigraph v0.5.14) | reuse as is |
| D | Event log with projections | eventsourcing 9.5.10, SQLite recorder | reuse as is |
| E | Event files in git with projections | own code over git and rdflib 7.6.0 | build |
| P | Separate file (SCAT's `lifecycle.toml` as it is) | scat-tools 0.2.0.dev0 at ae1ba7d | reuse as is |
| Q | Fields in the record (SCAT's page `status` as it is) | scat-tools 0.2.0.dev0 at ae1ba7d | reuse as is |
| R | Records in the store (ANT's waiver records as they are) | ant-rdf 0.1.0 at d71b34e | reuse as is |
| S | Version-control history (signed commits and tags) | git 2.56.1 | reuse as is |
| Alternative | Source content | Markdown cache | Canonical rendered model | Trajectory | Hard-wires SCAT's vault? |
| A | Hand-edited Markdown pages with frontmatter, accounts in the page bodies | The vault is the cache and the source in one | Built in memory on each call; a Turtle export only on request | Git history of the vault; `lifecycle.toml` moves in git | Yes: it is the vault, and every reader and check is written against it, so it hard-wires the vault unless D-6 justifies it |
| B | External material registered by content hash as a record; the file by reference | None read back: briefs and the wiki are Markdown compiled one way from the Turtle and never edited | Deterministic Turtle per perspective, byte-identical for the same model | Git history of the Turtle, append-only waiver files, CI regeneration diff | No: it does not hard-wire the vault; it fixes a file layout that the base would keep behind the store interface |
| C | Records in a source graph; blobs outside the store | Generated on demand from the graph, not stored | Quads in an on-disk directory, one graph per scope | None kept by the store: needs a committed N-Quads dump or a log beside it | No: it does not hard-wire the vault; the interface is quads and graphs |
| D | The payload of events (text added, revised) | A projection, rebuilt from the log | The projections, a read model derived from the log | The log is the trajectory | No: it does not hard-wire the vault; the interface is events and projections |
| E | The payload of event files | A projection written beside the events | A projection to deterministic Turtle, committed | The event files and git history | No: it does not hard-wire the vault; git is a transport, not an interface |
| Alternative | Where stage, statuses and signatures live | Attributable writes (review K5) | Two clones moving a stage (spike) |
| A | Stage in `lifecycle.toml`; statuses in page frontmatter; a signature is the `set_by` value | Commit authorship and `attributed_to` on narratives; a hand edit leaves no event | One state file: a conflict unless both moves are identical |
| B | No stage in ant-rdf; waivers as records in files per date and target; statuses are domain (G-9); a stage and signatures would be new process records in a graph or file of their own | Commit authorship and `waivedBy`; CLI is the only writer | A sorted file merges clean unless the hunks touch; two moves of one triple conflict (spike); moves written as appended records merge clean and leave a fork |
| C | A graph of its own for X_P | None in the store; needs a log or commit authorship | Binary store: cannot be merged, one clone wins by hand |
| D | Events StageMoved, StatusSet, Signed in the log | Every write is an event with actor and position | The SQLite recorder is a binary file, so two clones cannot merge it (spike); the log would need an export to files |
| E | Event files | One signed file per write | Merges clean, leaves a fork a check must flag |

From `ts3-serialization.md`:

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | Frontmatter with Markdown tables: SCAT's page form, read and written by SCAT's own code, with PyYAML | scat-tools@ae1ba7d; PyYAML 6.0.5 | reuse as is |
| B | Deterministic Turtle: ant-rdf's writer over rdflib's Turtle serializer, with named records | ant-rdf@d71b34e; rdflib 7.6.0 | reuse as is |
| C | JSON-LD 1.1 written by rdflib's JSON-LD serializer, with PyLD for processing | rdflib 7.6.0; PyLD 3.3.0 | reuse as is |
| D | Canonical N-Quads: any RDF written as canonical N-Quads (URDNA2015, the algorithm RDFC-1.0 standardises) by PyLD | PyLD 3.3.0 | reuse as is |
| E | Authoring surface plus canonical exchange form: people edit SCAT's pages (A); records are exchanged and hashed as canonical N-Quads (D); an adapter between them is built, reusing rdflib 7.6.0 for the graph | scat-tools@ae1ba7d; PyLD 3.3.0; rdflib 7.6.0 | build |
<!-- alternatives:end -->

## The recommended set, pair by pair

The individually recommended alternatives are TS-1 C, TS-2 B, TS-3 A and TS-4 R. Beside it is the same set with TS-3 E in place of A, because TS-3 offers E beside A as the ACE's choice.

<!-- recommended:begin -->
Recommended set: TS-1 C TS-2 B TS-3 A TS-4 R.

| Pair | Cell | Reason or extra cost |
|---|---|---|
| TS-1 C with TS-2 B | compatible | the runner reads the parsed Turtle of each scope |
| TS-1 C with TS-3 A | compatible | the runner applies code rules to page data and shapes to the derived graph |
| TS-1 C with TS-4 R | compatible | the runner joins process records to domain records through one interface |
| TS-2 B with TS-3 A | costly | TS-3 A beside a Turtle store needs a converter (TS-2, Assumptions): pages are hand-edited and the store is written only by ant-rdf's CLI, so every edit is converted and regenerated; it is incompatible only if pages must be the canonical hand-written form of the same records |
| TS-2 B with TS-4 R | compatible | ANT's waiver records are the model, and TS-4 is scored under B |
| TS-3 A with TS-4 R | costly | table rows are binary: ANT's n-ary waivers and process records need new conventions |

Weighted scores: TS-1 3.74; TS-2 3.58; TS-3 3.55; TS-4 3.62; sum 14.49; costly pairs 2; incompatible pairs 0.

Recommended set with TS-3 E in place of A: TS-1 C TS-2 B TS-3 E TS-4 R.

| Pair | Cell | Reason or extra cost |
|---|---|---|
| TS-1 C with TS-2 B | compatible | the runner reads the parsed Turtle of each scope |
| TS-1 C with TS-3 E | compatible | the runner reads pages and the parsed exchange form alike |
| TS-1 C with TS-4 R | compatible | the runner joins process records to domain records through one interface |
| TS-2 B with TS-3 E | costly | TS-3 says E collapses to B: the N-Quads half is redundant and the pages half is a read-back into the store that TS-2 could not score |
| TS-2 B with TS-4 R | compatible | ANT's waiver records are the model, and TS-4 is scored under B |
| TS-3 E with TS-4 R | costly | n-ary process records need a page form through the adapter, which is A's weakness |

Weighted scores: TS-1 3.74; TS-2 3.58; TS-3 3.50; TS-4 3.62; sum 14.44; costly pairs 2; incompatible pairs 0.
<!-- recommended:end -->

Findings on the recommended set:

1. **Costly, and incompatible on a strict reading: TS-2 B with TS-3 A.** The store that TS-2 recommends writes deterministic Turtle that only ant-rdf's CLI writes; the serialization that TS-3 recommends is SCAT's pages, which people edit by hand. TS-2's own Assumptions say that if frontmatter with Markdown tables leads, "B needs a converter for it, but the recommended store does not change", so the matrix marks the pair `costly`: every page edit is converted into the store and regenerated, and TS-2 could not score that read-back. TS-3 reads the pair more strictly ("if TS-2 keeps deterministic Turtle per scope (ant-rdf as is), B is the store and TS-3 reduces to confirming it; the recommendation changes to B"), and TS-2 says that under B SCAT's authors lose hand editing of pages. The two readings differ in one thing: on the matrix reading the pages are a converted authoring form, on the strict reading they must be the canonical hand-written form of the same records, which a store written only by a CLI cannot be. The headline verdict below rests on this one judgement, and the ranking gives both readings.
2. **Costly: TS-3 A with TS-4 R.** Records in the store are append-only, attributable and n-ary (ANT's waivers); a Markdown table row is binary, so the pages form needs new conventions for them (TS-3 C2 scores A at 2). The cost is the conventions.
3. **Costly: TS-2 B with TS-3 E, and TS-3 E with TS-4 R.** E is the alternative that joins hand editing to byte determinism, so with a Turtle store its N-Quads half is redundant (TS-3 says E collapses to B) and its pages half is a read-back into the store that TS-2 could not score. With records in the store, the pages half also has to carry n-ary process records. These two costs are the price of keeping SCAT's authors on pages.
4. **Compatible:** TS-1 C with TS-2 B, TS-3 A or E and TS-4 R, and TS-2 B with TS-4 R. TS-1 C is compatible with the recommended store: the runner reads the parsed Turtle of each scope, and joins process records to domain records. It is costly with TS-2 C (quad store) and TS-2 D (event log), where it must assemble a graph per run.

## Combinations and their ranking

Every alternative of each study is combined with every alternative of each other study (500 combinations, not only the top ones, so that no near-leader is missed). A combination with an incompatible pair is removed; on the matrix reading none is, and the strict reading, which removes the combinations that hold TS-2 B with TS-3 A, is shown beside it. The rest are ranked by the sum of their four weighted scores; TS-4 is scored under the TS-2 alternative of the combination where the TS-4 study has a conditional run (B, E and C) and otherwise by its base totals, which are scored under B (so TS-4's totals under TS-2 A and D carry that assumption). The sum is a reading aid: the four weighted scores are on one 1 to 5 scale but come from four sets of weights, each the ACE's to change, so differences of a few hundredths are not distinctions.

<!-- ranking:begin -->
Combinations: 500 (every alternative of each study with every other). Removed for an incompatible pair: 0. Surviving: 500.

The 10 highest sums of the surviving combinations (sum of the four weighted scores; the penalised column subtracts 0.10 per costly pair and is a sensitivity, not part of the ranking):

| Rank | TS-1 | TS-2 | TS-3 | TS-4 | Sum | Costly pairs | Penalised |
|---|---|---|---|---|---|---|---|
| 1 | C | B | A | R | 14.49 | 2 | 14.29 |
| 2 | C | B | E | R | 14.44 | 2 | 14.24 |
| 3 | C | E | A | R | 14.43 | 2 | 14.23 |
| 4 | C | B | B | R | 14.39 | 0 | 14.39 |
| 5 | A | B | A | R | 14.39 | 3 | 14.09 |
| 6 | C | E | E | R | 14.38 | 2 | 14.18 |
| 7 | A | B | E | R | 14.34 | 3 | 14.04 |
| 8 | C | E | B | R | 14.33 | 0 | 14.33 |
| 9 | A | E | A | R | 14.33 | 3 | 14.03 |
| 10 | A | B | B | R | 14.29 | 1 | 14.19 |

The five highest penalised sums:

| Rank | TS-1 | TS-2 | TS-3 | TS-4 | Sum | Costly pairs | Penalised |
|---|---|---|---|---|---|---|---|
| 1 | C | B | B | R | 14.39 | 0 | 14.39 |
| 2 | C | E | B | R | 14.33 | 0 | 14.33 |
| 3 | C | B | A | R | 14.49 | 2 | 14.29 |
| 4 | C | B | E | R | 14.44 | 2 | 14.24 |
| 5 | C | E | A | R | 14.43 | 2 | 14.23 |

Strict reading (pages must be the canonical hand-written form, so TS-2 B with TS-3 A is incompatible): 480 combinations survive; the highest sums are:

| Rank | TS-1 | TS-2 | TS-3 | TS-4 | Sum | Costly pairs | Penalised |
|---|---|---|---|---|---|---|---|
| 1 | C | B | E | R | 14.44 | 2 | 14.24 |
| 2 | C | E | A | R | 14.43 | 2 | 14.23 |
| 3 | C | B | B | R | 14.39 | 0 | 14.39 |

Where the sets of this study stand among the surviving combinations:

| Set | Rank by sum | Sum | Costly pairs |
|---|---|---|---|
| Recommended set (TS-1 C TS-2 B TS-3 A TS-4 R) | 1 | 14.49 | 2 |
| Recommended set with TS-3 E in place of A (TS-1 C TS-2 B TS-3 E TS-4 R) | 2 | 14.44 | 2 |
<!-- ranking:end -->

## What changes if a study's leading option changes

For each alternative of each study, the best surviving combination that holds it. Where the row of the leading alternative equals the best overall, a change of that study's lead moves the joint view by the figure in the column "Behind the best by".

<!-- lead-change:begin -->
The best surviving combination (by sum) that holds each alternative of each study, and what it changes in the others. Best overall: TS-1 C TS-2 B TS-3 A TS-4 R, sum 14.49.

| Study | Held alternative | Best surviving combination | Sum | Behind the best by | Costly pairs |
|---|---|---|---|---|---|
| TS-1 | A pySHACL as is | TS-2 B TS-3 A TS-4 R | 14.39 | 0.10 | 3 |
| TS-1 | B SCAT rule catalogue as is | TS-2 B TS-3 A TS-4 R | 13.17 | 1.32 | 4 |
| TS-1 | C Mixture: pySHACL plus one declared rule form | TS-2 B TS-3 A TS-4 R | 14.49 | 0.00 | 2 |
| TS-1 | D rudof (pyrudof) | TS-2 B TS-3 A TS-4 R | 13.27 | 1.22 | 3 |
| TS-1 | E Apache Jena SHACL | TS-2 B TS-3 A TS-4 R | 14.07 | 0.42 | 4 |
| TS-2 | A Markdown vault with derived graph | TS-1 C TS-3 A TS-4 R | 13.97 | 0.52 | 2 |
| TS-2 | B Deterministic Turtle per scope | TS-1 C TS-3 A TS-4 R | 14.49 | 0.00 | 2 |
| TS-2 | C Quad store, graph per scope | TS-1 C TS-3 A TS-4 R | 14.02 | 0.47 | 4 |
| TS-2 | D Event log with projections | TS-1 C TS-3 A TS-4 R | 14.21 | 0.28 | 4 |
| TS-2 | E Event files in git with projections | TS-1 C TS-3 A TS-4 R | 14.43 | 0.06 | 2 |
| TS-3 | A Frontmatter with Markdown tables | TS-1 C TS-2 B TS-4 R | 14.49 | 0.00 | 2 |
| TS-3 | B Deterministic Turtle | TS-1 C TS-2 B TS-4 R | 14.39 | 0.10 | 0 |
| TS-3 | C JSON-LD 1.1 | TS-1 C TS-2 B TS-4 R | 14.04 | 0.45 | 2 |
| TS-3 | D Canonical N-Quads | TS-1 C TS-2 B TS-4 R | 14.04 | 0.45 | 1 |
| TS-3 | E Authoring surface plus canonical exchange form | TS-1 C TS-2 B TS-4 R | 14.44 | 0.05 | 2 |
| TS-4 | P Separate file | TS-1 C TS-2 B TS-3 A | 14.21 | 0.28 | 1 |
| TS-4 | Q Fields in the record | TS-1 C TS-2 B TS-3 A | 13.67 | 0.82 | 1 |
| TS-4 | R Records in the store | TS-1 C TS-2 B TS-3 A | 14.49 | 0.00 | 2 |
| TS-4 | S Version-control history | TS-1 C TS-2 B TS-3 A | 13.83 | 0.66 | 3 |
<!-- lead-change:end -->

Reading the table:

- **TS-1.** Holding TS-1 A in place of C costs 0.10 and changes nothing in the other studies (B, E, R remain): the engine choice is separable, and the study's own advice stands that A and C are one engine and the question is whether to build the runner. TS-1 B, D and E cost 1.32, 1.22 and 0.42 respectively and force costly pairs with every store that holds no pages.
- **TS-2.** Holding TS-2 B leaves TS-3 at A (costly) on the matrix reading, or at E or B on the strict one. Holding TS-2 E (event files) is 0.06 behind the best, with two costly pairs and TS-3 A; TS-2 A, C and D trail by 0.52, 0.47 and 0.28.
- **TS-3.** Holding TS-3 A keeps the store at B on the matrix reading; on the strict reading A forces the store away from B (to event files, 14.43). Holding TS-3 B is 0.10 behind on the sum and has no costly pair; E is 0.05 behind.
- **TS-4.** R leads under every best combination; P is the next at 0.28 behind. No change of the other three leads moves it.

## Joint verdict

Joint verdict: on the matrix reading the individually recommended alternatives (TS-1 C, TS-2 B, TS-3 A, TS-4 R) are jointly feasible but costly: two pairs are costly (TS-2 B with TS-3 A, a converter; TS-3 A with TS-4 R, n-ary records) and none is incompatible, and that set is first by sum (14.49); on the strict reading (pages must be the canonical hand-written form) TS-2 B with TS-3 A is incompatible, the recommended set is not jointly feasible and the joint recommendation differs, to TS-3 B or E; the clean reading is TS-1 C, TS-2 B, TS-3 B and TS-4 R (14.39, no costly pair, first by the penalised sensitivity), and the ACE chooses between that and the costly set as one decision with the store.

Two cautions on the figures. First, the sum of a combination with TS-2 B and TS-3 E is not meaningful: TS-3 itself says that under a Turtle store E collapses to B, so B alone (14.39, no costly pair) is the honest reading of that region, and E's 14.44 is not a distinct, better option. Second, the margins are 0.05 to 0.10 while TS-2 and TS-3 are both not robust, so the sums settle nothing; they only show that no combination with fewer costly pairs gives up more than 0.10.

What the choices are:

- **TS-1 C, TS-2 B, TS-3 B, TS-4 R** (14.39, no costly pair) is the store alone, ANT's own form, with no adapter. Its cost is the one TS-2 names as an amendment candidate (mission R-10): SCAT's authors lose hand editing of pages, unless a later study or the SCAT pairing supplies an authoring surface.
- **TS-1 C, TS-2 B, TS-3 A, TS-4 R** (14.49, two costly pairs) keeps SCAT's authors on hand-edited pages with a converter into the Turtle store, and conventions for n-ary process records on pages. Neither study measured the converter or the conventions.
- **TS-3 E in place of A** keeps pages as the authoring surface with a canonical exchange form, at the cost of an adapter we build, with a Turtle store it collapses to the converter above, and its cells rest on A's and D's evidence, so it has the least evidence behind it.
- **TS-2 E with TS-3 A** (event files, 14.43) is a near-tie with two costly pairs, a code base we would own and nothing yet uses it; it is not a recommendation.

What the ACE decides jointly, then: (1) whether SCAT's hand editing of Markdown pages is part of the first release (a converter or adapter, costly) or is deferred (TS-3 B alone); (2) given that, TS-2 and TS-3 together; (3) TS-1 and TS-4 on their own studies, with the engine's runner as the only code the base adds on that side.

## The joint recommendation against the mission

Checked for the joint reading TS-1 C, TS-2 B, TS-4 R with TS-3 B or with TS-3 A or E through a converter or adapter (where the answer differs, the row says which).

| Mission item | Holds? | How, and what is not shown |
|---|---|---|
| mission R-3 (assembly rejects a malformed ontology or an incompatible pair, with a reason) | holds as a design, not measured | the runner of TS-1 C applies declared rules to shapes and to code rules alike and reports each with its tier; an incompatible pair is a rule of the same kind. The runner is not built; the spike measured only the SHACL half of `requiredFrom` (10 of 10 cases) |
| mission R-5 (the ANT pairing is assembled with no change to the base's code) | holds with TS-3 B; at risk with TS-3 A or E | ANT's own form is TS-2 B (Turtle per scope, scopes as files), its shapes run unchanged on pySHACL (TS-1), its waivers are TS-4 R's records, and n-ary records are native to RDF forms. Under TS-3 A or E the n-ary records and waivers need new conventions on pages (costly pair above) |
| mission R-7 (storage from recorded trade-offs; the base does not hard-wire SCAT's vault unless D-6 justifies it) | holds | TS-2 B does not hard-wire the vault (the interface is records in scopes). Pages come in only as an authoring surface of the SCAT pairing (TS-3 E), behind the store interface, not as the base's form. TS-2 A and TS-1 B, which are written against the vault, are the alternatives that would hard-wire it |
| mission R-11 (X = X_D x X_P; separate by default; a declared coupling constraint checked by the generic mechanism) | holds as a design, partly measured | TS-4 R keeps process state in records of its own, so the factors are separate by default (OD-8). SCAT's `requiredFrom` is the one declared coupling: a rule record names the threshold on the ordered status set, and the runner of TS-1 C reads X_D and X_P together through one interface and applies it. The SHACL form of the rule was measured; the declared threshold, the runner and the join of two graphs were not |
| mission R-12 (reuse first; build only what no stable tool does well enough) | holds, with three builds named | reused as they are: pySHACL, rdflib, ant-rdf's form and waiver records, PyLD for canonical N-Quads. Built: the runner and the rule record (TS-1 C), the process record types (TS-4 R), and, under TS-3 E, the pages adapter. Each study says why; the studies find no stable tool that already does the coupling (TS-2, default 19) |

**The SCAT coupling and the ANT needs, traced through the joint reading.** `requiredFrom` is a threshold on the status order (X-1 to X-12): in the joint reading the status is a process record (TS-4 R) in a graph of its own, the page's required fields are domain data (X_D) in the record (TS-2 B, TS-3), and the runner (TS-1 C) joins them to check the rule. ANT's scopes are per-scope files or graphs (TS-2 B), its n-ary records and waivers are RDF records (TS-3 B, TS-4 R), and its tiers are shape severities plus the rule record's tier and waivability (TS-1 C). Nothing in the chain is SCAT's or ANT's vocabulary; each is declared by a pairing.

**Not scored by any study, and carried to the ACE.** SCAT keeps a page's status in frontmatter, where authors set it; under TS-4 R the status is a process record. Whether the pages adapter (TS-3 E) maps a page's status field to a process record on every write, and what a hand edit of that field then means for attributable writes (review K5), is an open piece of the SCAT pairing. TS-2 and TS-4 scored where records live, TS-3 scored the form; none scored the write path from a hand-edited page into a store of process records. It is the largest cost hidden under the pair TS-3 E with TS-4 R, and the reason that pair is marked costly.

## TS-5 against the joint reading

Added by WP5d unit U3 (2026-12-20). TS-5 (`ts5-records-store-layout-serialisation-and-command.md`) is not a row of the matrix above: its three questions, the layout of the records store, the serialisation of its records and the command's interface, sit inside the choices the ACE made for D-6 (iv-a), which is TS-2 B for the records, TS-4 R, and pages (TS-3 A) for X_D. This section checks the ACE's decisions on TS-5 (`work-packages/WP5d-decisions.md`, the three TS-5 rows of 17:55) against D-6 (iv-a), TS-1 and TS-3, pair by pair, and says where the letter of an earlier text differs. It adds no generated table, so `joint_scoring.py` is unchanged.

The alternatives, as TS-5 names them (the layout (a), the serialisation (b), the command (c)):

- (a) One canonical file `.byoo/records.ttl`, records sorted by time and id, rewritten on append, git's default merge
- (a) One append-only file, new records at the end, git's built-in `merge=union` committed in `.gitattributes`
- (a) One file per record, `.byoo/records/<id>.ttl`, never rewritten
- (a) ant-rdf's layout as it is: one file per date and target, `<date>-<slug>.ttl`, written by its writer
- (a) One canonical sorted file with a sorting merge driver named in `.gitattributes` and configured in each clone
- (a) One file, one line per record, sorted by id alone (hash order), git's default merge
- (b) rdflib's Turtle serializer as it is (`Graph.serialize(format="turtle")`)
- (b) ant-rdf's writer (`write_turtle`: rdflib's serializer, then right-stripped lines and one trailing newline)
- (b) A writer of our own, one block per record, predicates in sorted order, own escaping
- (b) A line-based form: one statement per record, still valid Turtle
- (c) Subcommands of the base's own `python -m byoo.records`, the command being the interface
- (c) A subcommand of SCAT's `scat` (`scat records ...`)
- (c) An MCP tool in SCAT's `scat-mcp` server
- (c) A Python API in `byoo.records`, with `python -m byoo.records` as a thin command over it

The ACE's decisions: (a) one file per record under `<vault>/.byoo/records/`; (b) rdflib's serializer as it is, with instants as typed `xsd:dateTime` in the `+00:00` form rdflib reads back (this departs from the study's lead, its own block writer); (c) a Python API with `python -m byoo.records` as a thin command.

| Pair | What TS-5's decision says | Consistent? | How, and what is not shown |
|---|---|---|---|
| D-6 (iv-a) with (a) | records of one scope are deterministic Turtle in git, appended by a command, one directory per vault | yes, in intent; the letter differs | D-6 says "a Turtle file per scope"; a directory of one file per record is still Turtle in git beside the pages, appended only, with no converter and no page rewritten. The scope's text that follows from it is R-12's "the file is plain UTF-8 Turtle" and its parse test, the default path `records.ttl` and "the file is tracked", D-6's "a Turtle file per scope" and R-8's `init` (a marker file for an empty store); the scope's defaults already allow "a layout of several files under `.byoo/`". Not shown: the load time at ten times the largest real vault's record count (the ACE's trigger: revisit if loading a vault's records takes over 1 s at ten times the largest real vault's record count; WP5d-U5 measures that count on SCAT's sample vaults and states the figure, and loads all records once per check run, with no index). Measured at 5000 files: loading 1.4 to 7.2 s across runs on two machines, `git status` under 0.1 s |
| TS-2 B with (a) | TS-2 B is "deterministic Turtle per scope (ant-rdf as it is)" | consistent as a form, not as "as it is" | the form holds (per-scope Turtle, files in git, a command as the only writer, no hand edits). The layout is not ant-rdf's: TS-5 measured ant-rdf's layout as it is and found a same-day same-target conflict (10 of 10) and a writer that overwrites (`write_text`), so TS-2's reuse claim for B holds for the form and the serializer, not for the waiver layout or writer. This qualifies TS-2 B; it does not change which store TS-2 recommends. The ACE recorded the overwrite for WP6 |
| TS-4 R with (a) and (c) | process records in the store, append-only, attributable, one writer | yes | one file per record is never rewritten, so an append-only store is visible to git and the API is the one append path with no edit or remove. TS-4's trigger, two clones moving a stage that leave a fork a check cannot detect, was measured by U1 and did not occur: every clean merge of same-subject appends gave exactly one fork finding, in every layout that merges |
| TS-1 with (b) | the engine reads an rdflib graph; the store is read by the same rdflib | yes | pySHACL (TS-1 A and C) requires rdflib, which is also the serializer and the reader of the store, so one library carries the engine, the export and the store; the ACE kept the instants typed so that shapes can compare dates. Not shown: that a shape over the joined graph compares the typed instants as the ACE expects (part (c) of WP5, not built) |
| TS-3 with (b) | TS-3 scored forms for the whole model: pages (A) or deterministic Turtle (B); D-6 (iv-a) keeps pages for X_D and Turtle for X_P | yes | the store's form is TS-3 B restricted to X_P, and pages stay TS-3 A for X_D, so the costly pair of this study (TS-2 B with TS-3 A, a converter) does not arise: nothing converts between them and the structure graph is a one-way export. TS-5 measured that ant-rdf's writer changes nothing on rdflib's output on these records (same 11304 bytes), so TS-3's B (ant-rdf's writer over rdflib) and TS-5's (b) are the same bytes here |
| TS-3 B's blank-node finding with (b) | TS-3 found rdflib's Turtle unstable once blank nodes are used | yes | every store record is a named node (no blank node), and TS-5 measured one output over 5 hash seeds with shuffled input. The export's own blank nodes (tellings) are WP5d unit U2's, outside the store |
| (b) with ANT's instants | ANT's records carry `xsd:date` and instants from Python's `isoformat` | yes | ant-rdf's `_lit` writes an aware datetime with `isoformat`, which for UTC is the `+00:00` form the ACE chose, so an ANT instant and a store instant read alike. ANT's day-granular `date` and `expires` (`xsd:date`) against the store's seconds is a mapping for the ANT pairing (WP6), not shown here |
| (c) with the mission | the base has a command and an API and holds no SCAT code; SCAT calls the API | yes | mission R-1 and R-5 hold: the API and the command run for any pairing with no SCAT import; a `scat records` command is not added now (it would be refused at every stage until WP5a's admissibility table declares it), and U7 may propose that |

Where the decisions and the earlier texts differ in letter, they do not conflict in intent: (1) D-6 "a Turtle file per scope" against a directory of files (amended by the ACE); (2) TS-2 B "ant-rdf as it is" against a layout of our own (TS-5's measurements qualify B's reuse score; the store is the same kind); (3) the scope's "an instant in UTC to the second" against the notation `+00:00` instead of `Z` (the same instant; the id hashes the form written). No inconsistency with TS-1 or TS-3 was found. What is not shown: rdflib's byte stability across versions (the ACE's test covers the locked version), the GitHub web merge (it does not matter under one file per record), and the load time of records at ten times the largest real vault's count (the ACE's trigger for L3; WP5d-U5 states the count).

## Proposed amendment candidates and findings (for the ACE, mission R-10 and WP2 default 19)

- The SCAT authors' hand-editing path (above) is a candidate for a later study or an addition to the SCAT pairing; it is not a change to the mission here.
- TS-3 found that scat-tools has no licence file, which blocks reuse of its reader in this public repository until one is added; it is for the chief engineer through the ACE.
- TS-5 found that ant-rdf's `write_turtle` replaces a file (`write_text`), so a second waiver of one target on one day overwrites the first; the ACE recorded it for WP6 (the ANT pairing) in `WP5d-decisions.md`, and ant-rdf is read only here.
- No tool-level finding changes a mission item.

## Checks on this joint view

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output; the verdict line agrees with the matrix | `uv run python docs/trade-studies/joint_scoring.py --check` | pass |
| Every alternative of every study appears; a `Joint verdict:` line; R-11 | `uv run python docs/trade-studies/check_studies.py --root docs/trade-studies --require-joint` | pass |
| The checker does not itself compare pairs of recommended alternatives with the matrix | `joint_scoring.py --check` requires the verdict to say `not jointly feasible` and `differs` when the recommended set holds an incompatible pair, to name `costly` when it holds a costly one, and to give the `strict reading` when it holds none | pass |

## Sources

- docs/trade-studies/ts1-conformance-engine.md, ts2-ts4-canonical-store-and-process-state.md and ts3-serialization.md on this branch, with their scripts `ts1_scoring.py`, `ts2_ts4_scoring.py` and `ts3_scoring.py`: the scores, weights, assumptions and spikes this view reads.
- `docs/trade-studies/ts5-records-store-layout-serialisation-and-command.md` and `ts5_scoring.py` (WP5d unit U3), and the TS-5 rows of `work-packages/WP5d-decisions.md`: the decisions read in the section on TS-5.
- `work-packages/WP2-scope-of-work.md` (R-11, default 14), `MISSION.md` (D-6, R-3, R-5, R-7, R-11, R-12) and `work-packages/MISSION-decisions.md` (OD-8 and its follow-up): the requirements the view is checked against.
