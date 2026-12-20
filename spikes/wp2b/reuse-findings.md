# WP2b-U4: reuse probe findings (R-8)

What exists that a pages <-> Turtle converter could reuse, from real runs of `spikes/wp2b/reuse.py`.

Run: `uv run --with rdflib --with pydantic --with pyyaml python spikes/wp2b/reuse.py` (exit 0; about 40 s).
Environment: Python 3.12.12, rdflib 7.6.0, pydantic 2.14.4, PyYAML 6.0.5; byoo `1a4eecc1` (carries
`packages/scat-tools`); ant-rdf `d71b34e` (read only). Each probe runs 5 times, each in a fresh process
with `PYTHONHASHSEED` 0, 1, 2, 3, 4242, and prints the sha256 prefix of the bytes emitted. "raw" is the
bytes written; "canon" is the sorted N-Triples of `rdflib.compare.to_canonical_graph`.
Sample set: contracts examples (14 .md files, 13 pages read), spike (20), koi (36), node-pages (210).
Not run here: the converter itself, round trip, or page-file-order variation (those are U1 to U3).

## Headline

1. rdflib's Turtle serializer is byte-deterministic for IRI-only graphs whatever the insertion order and hash
   seed. Blank nodes are not uniformly a problem. A single blank node written inline (`[ ... ]`, a lone
   `rdf:List` head, a lone top-level blank subject) stays deterministic (checked: 3 seeds, 1 hash each).
   Output varies when the graph has several blank nodes that are top-level subjects or are referenced more than
   once: their labels are random per process and the serializer's order follows them (checked: 3 top-level
   blank subjects, differing hashes across seeds; 1 blank node referenced twice, 3 hashes for 3 seeds).
2. `scat_tools.rdf.export_rdf` is byte-deterministic on the vaults with no blank nodes (spike 20, node-pages
   210: 0 bnodes) and **non-deterministic on the two that have them** (contracts examples: 10 bnodes; koi: 28).
   The construct that does it is the `rdf:Statement` reification of each telling (`BNode()`, subject only,
   never an object): one per telling, so many top-level blank subjects. In koi all 28 blank nodes are of this
   kind (counted: each has rdf:type rdf:Statement and no incoming reference). The `rdf:List` cells of
   `scat:Statement` paths are blank nodes too, but each list is referenced once and is written inline, so by
   the single-bnode check above they are not by themselves the cause; I did not isolate the contracts-examples
   case (10 bnodes) into tellings versus lists. Its output is canonical-stable (1 distinct hash on all four
   vaults) after `to_canonical_graph`.
3. ant-rdf's `write_turtle` is byte-deterministic and idempotent on a parsed committed store file, but only
   because ant-rdf's model records use IRIs only (no bnodes) and the writer sorts multi-valued lists.
4. So a deterministic store needs one thing none of the three supplies: stable identifiers for the telling
   reifications (mint IRIs for them, or canonicalise and relabel before writing).

## Per tool

### rdflib: Turtle serializer (`Graph.serialize(format="turtle")`)

Covers: the Turtle writer (prefixes, subject grouping, sorted predicates and objects) and the Turtle parser.
Evidence:
- IRI graph, 180 triples, triples inserted in 5 different shuffled orders: raw hash `653d1cd851543a5f` x5.
- Synthetic graph with `rdf:List` heads plus 12 independent top-level blank subjects (120 triples): raw 5 distinct hashes (`30a8363d...`, `a0f02620...`,
  `f695857c...`, `f4d5e658...`, `270ab018...`).
- Parse the Turtle `export_rdf` wrote for the 20-page vault and serialize again: output byte-identical to the
  input (`same_as_input: 1`), hash `95368fd8e3388839` x5. Serialization is idempotent when there are no bnodes.

Verdict: **reuse** for IRI-only graphs (the Turtle writer and reader the converter needs). **Reuse with
wrapper** where blank nodes occur (the wrapper must remove the bnodes or relabel them, below).

### rdflib: canonicalisation (`rdflib.compare.to_isomorphic`, `to_canonical_graph`)

Covers: graph isomorphism and a deterministic relabelling of blank nodes (`cb...` labels from a hash of the
graph structure). Evidence: on the bnode graph the raw hashes differ x5 but the canon hash is
`c85bd23651eb6322` x5; on all four SCAT vaults canon is 1 distinct hash x5 (see per-vault lines below).
The 210-page vault (523 triples) canonicalises within the run's time. Caveat: it fixes the *graph*, not the
Turtle text. Serializing the canonical graph with the Turtle serializer is a candidate way to get stable bytes,
but this probe only hashed sorted N-Triples; whether canonical-graph Turtle is byte-stable was not measured
and is U2's to measure. Canonicalisation cost grows with bnode count; nothing here tests a large store.

Verdict: **reuse** as the comparison oracle ("same graph?") for the round trip, and **reuse with wrapper**
as a way to stabilise bnode labels before writing (to be confirmed by U2).

### `scat_tools.rdf.export_rdf` (and `build`)

Covers: the pages to graph half of the converter, one-way, structure only. It writes node pages as
`skos:Concept` (title, description, status, `skos:broader`), narratives (title, description, kind, claim type,
body links to nodes), edges as plain triples plus one `rdf:Statement` per telling, and each Statement path as
a `scat:Statement` with two `rdf:List`s. It says so itself: page bodies ("the accounts") are not written, and
nothing reads it back. It reads pages through `read_vault`.
Evidence (raw, 5 seeds; triples; bnodes from a separate count):

| vault | triples | bnodes | raw | canon |
|---|---|---|---|---|
| contracts examples | 159 | 10 | NONDETERMINISTIC (5 distinct) | 1 (`880b687e7f0bdac1`) |
| spike (20) | 54 | 0 | 1 (`95368fd8e3388839`) | 1 (`1dde63ad9ff5ec06`) |
| koi (36) | 445 | 28 | NONDETERMINISTIC (5 distinct) | 1 (`18613da0b63e3dba`) |
| node-pages (210) | 523 | 0 | 1 (`d5b6d3ca3ae552d1`) | 1 (`363d0e2085f3e2c1`) |

The pattern follows the presence of blank nodes (the telling reifications) in these four vaults. The page-file-order variation R-4 asks for was not applied here
(`read_vault` sorts; U2 measures it). Not covered by it: frontmatter keys beyond title, description, status,
broader, kind, claim_type; Markdown tables as tables (only the edges and statements derived from them);
narrative prose; row order; the graph to pages direction.

Verdict: **reuse with wrapper** for the pages to Turtle direction (it is the existing, tested mapping and it
shows what the store holds today), after changing or wrapping the bnodes for determinism. **Not suitable as
the converter**: it is lossy by design and one-way. Its mapping is the starting point of the loss inventory
(U3), not a round-trippable format. Changing `scat_tools` is out of scope; the change would be a wrapper
here or a later proposal to SCAT.

### `scat_tools.export.export_edges`

Covers: the three edge-type tables written as CSV and generated Markdown (16 files per vault), refusing where
the view refuses. It is a view export, not RDF and not the page format. Evidence: raw hash 1 distinct x5 on
all four vaults (`b85f2f0a907e4989` contracts, `ab6b3917c0edd97c` spike and node-pages, `e9e263146f01e28f`
koi), 0 refused. Note spike and node-pages share a hash: their edge tables are identical (both empty or the
same, not investigated). Its `_markdown`/`_csv` helpers show SCAT's own table-writing conventions (names as
plain text, no `[[links]]`), which the page writer should match.

Verdict: **not suitable** as converter part (different output); **reuse as reference** for table
conventions, and as an input to R-3's behaviour comparison (its tables are a deterministic check of "same
edges").

### `scat_tools.vault.read_vault`

Covers: the page reader half: path, name, frontmatter mapping (YAML), key line numbers, body with LF endings,
body links with line and column, a pydantic model per page type, and frontmatter errors. Evidence: hash of
pages' (path, name, fields, body, links) 1 distinct x5 on all four vaults (pages read: 13, 20, 36, 210;
frontmatter keys 54, 108, 162, 994). It does not parse the Markdown tables (the Statements and edge tables
come from `statements.read` and `graph.load`), does not keep original text byte-for-byte (the body is
normalised to LF; the mapping is as YAML parsed it, so quoting and key order of the source are not kept),
and does not write pages.

Verdict: **reuse** as the page reader of the converter. It is deterministic; what it drops (original quoting,
key order, padding) is the round-trip loss question for U1 and U3.

### ant-rdf `ant_rdf.serialize.write_turtle`

Covers: Pydantic model records to an rdflib `Dataset`, then default graph to Turtle, stripping trailing
whitespace and ensuring a single trailing newline. Determinism design: lists sorted before adding, IRI subjects
only. A dispatch table maps every model class to an adder; it is ANT-specific (Actant, Network, ...) and has no
SCAT page type. Evidence: 11 model objects (63 triples) added in 5 shuffled orders: hash `77cbd6fae882d784` x5.
Parse of the committed `instances/shared/practices.ttl` (30 triples) then `write_turtle`: hash
`0c20b0bd5a4e1c49` x5 and **byte-identical to the committed file** (`same_as_committed: 1`). Needs ant_rdf's
imports; the probe ran with rdflib, pydantic, PyYAML and also pyshacl in the environment (ant-rdf declares
pyshacl, typer and rich as dependencies). Whether `ant_rdf.serialize` imports without pyshacl was not tested.
It was imported from the read-only checkout by path, not installed.

Verdict: **reuse the technique, not the code**. The model-to-triples adders cannot serve SCAT. The
`write_turtle` normalisation (stable serializer plus trailing-space and final-newline normalisation) is about
five lines and worth copying into the converter's writer; it does not solve bnodes, because ANT avoids them
by giving every record an IRI. That points the answer for SCAT's statements and tellings: mint IRIs for them
(`export_rdf` already does so for `scat:Statement` nodes, `statement/<narrative>/<n>`, but not for the
`rdf:List` cells or the `rdf:Statement` tellings).

## Libraries for frontmatter and Markdown tables (import check only)

Each was imported and run on one line, `uv run --no-project --with <pkg>`, nothing added to the project:

| library | result on a sample | what it offers | note |
|---|---|---|---|
| python-frontmatter | importable; `{'a': 1}` | splits and writes `---` frontmatter + body | uses PyYAML; SCAT's `read_vault` already does this and keeps line numbers, which this does not |
| markdown-it-py (`.enable('table')`) | importable; 1 `table_open` token | CommonMark tokens with source line maps, GFM tables | candidate for reading tables with positions; no writer for Markdown |
| mistune (table plugin) | importable; AST type `table` | Markdown AST with tables | AST only |
| ruamel.yaml | importable; round-trip load | keeps comments, key order and quoting on dump | the candidate if a byte-faithful frontmatter writer is needed (PyYAML does not keep these) |

None writes Markdown tables back byte-for-byte; a page writer would have to template tables from the Turtle
using the conventions in `export._markdown`. This probe did not test the libraries on SCAT pages.

## Reuse list (answers mission R-12)

| Candidate | Serves as is | With changes | Not |
|---|---|---|---|
| rdflib parse and Turtle serialize | IRI-only graphs | graphs with bnodes (wrapper) | |
| rdflib.compare canonicalisation | comparison oracle | label stabiliser (confirm in U2) | |
| `scat_tools.rdf.export_rdf` | | pages to graph mapping, after bnode handling | as the converter (lossy, one-way) |
| `scat_tools.export.export_edges` | | | as converter; use as table-convention reference and behaviour check |
| `scat_tools.vault.read_vault` | page reader | | page writer (none exists) |
| ant-rdf `write_turtle` | | technique only (normalisation, sorted lists, IRI for every record) | the adders (ANT-specific) |

What nothing covers, so the converter would have to be built: the graph to pages direction; the Markdown
table writer; the frontmatter writer that keeps source quoting and key order; prose (the structure-only case
of OD2 leaves it with the pages); the n-ary records and status conventions; IRIs or other stable
identifiers for blank nodes.
