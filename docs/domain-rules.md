# SCAT's rules, classified (WP5b D-1)

Every rule id of SCAT's check catalogue (`packages/scat-tools/src/scat_tools/checks/problem.py`, `SEVERITY`), with what it tests, its tier and status behaviour, its kind in the sense of the domain contract (DC-10, DC-11), and whether it can be a **plain shape**. The OD2 call of the ACE (`work-packages/WP5b-decisions.md`) is that every rule is classified, with evidence, and that this classification is the TS-1 trigger. Nothing here moves code. The table is the data; `docs/domain-rules.py` reads it against the code and prints the counts below.

```
uv run --frozen docs/domain-rules.py
```

The script fails if a registered id has no row, a row names an unknown id, an id has two rows, a registered function emits an id `SEVERITY` lacks (or the reverse), a row's severity or status behaviour disagrees with the code, a cited code line does not hold the id, a cited test file does not mention it, or the counts below differ from the counts it computes.

## Counts

<!-- counts:begin -->
```
rule ids: 32 (registered functions: 29)
plain shape: 24 (SHACL Core 19, SHACL-SPARQL 5)
plain shape with no loader dependency: 5
of the plain shapes, a relay of a loader verdict: 1 (SCAT-MODE-CONFIG)
judging shapes over today's graph: 23 (plain shapes 24, less the shipped relay)
judging shapes once the loader states facts: 4
relays (each a plain shape over a loader-verdict fact the loader states): 4 (shipped: SCAT-MODE-CONFIG; of the eight: 3)
the 32 ids: judging over today's graph 23 + judging once the loader states facts 4 + relays 4 + not tried 1 = 32
no shape equals the check: 0
engine route: shape 31 (proven equal by the differential test), function 1
not on the engine: SCAT-RECORDS
locality: record 9, neighbourhood 18 (1 hop: 14, 2 hops: 4), global 5
severity: error 16, warning 5, by status 11
status behaviour: none 20, threshold 10, ladder 1, done-only 1
TS-1: closed as A (WP5e-decisions): each of the 31 rules ported is a pySHACL shape over the graph and the loader's facts (SCAT-RECORDS, added by WP5d, is not tried); no rule form of byoo's own is built
```
<!-- counts:end -->

Issued: SCAT-FM-PARSE, SCAT-FM-REQUIRED, SCAT-FM-TYPE, SCAT-FM-STATUS, SCAT-FM-CLAIMTYPE, SCAT-FM-KIND, SCAT-FM-SHAPE, SCAT-NAME, SCAT-FIELD, SCAT-ATTR-DISALLOWED, SCAT-ATTR, SCAT-ATTR-LINK, SCAT-LINK-DANGLING-BODY, SCAT-LINKPAGE, SCAT-BROADER, SCAT-CAP, SCAT-MODE-CONFIG, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE, SCAT-NOEDGES, SCAT-UNCODED, SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-TABLE-TYPE, SCAT-TABLE-LAYERS, SCAT-END-NOLINK, SCAT-END-NOPAGE, SCAT-END-NOTNODE, SCAT-LINK-NOTINTABLE, SCAT-STATEMENT, SCAT-NARRATIVE-PARTS, SCAT-RECORDS. Withdrawn: none.

## How a rule is classified

**Plain shape** means a W3C SHACL shape that pySHACL runs as it is (TS-1, alternative A), over a graph of the records of X_D: **S** uses SHACL Core only (`sh:minCount`, `sh:in`, `sh:class`, `sh:nodeKind`, `sh:pattern`, `sh:or`, `sh:not`, `sh:qualifiedMinCount`); **Q** needs `sh:sparql` (SHACL-SPARQL: a join, an aggregate, a path). Neither needs a registered function or a rule form of our own. A rule is **F** when its shapes are plain but only once the loader states raw facts that the stand-in loader does not state (L7 to L13; WP5e-U2 tried the eight by run, `docs/rule-form/classification.md`), **V** when a variant of it is a relay: a plain shape over a loader-verdict fact the loader states (a parser's rejection; parsing YAML or TOML is the loader's work, not a rule's), and **N** when no shape equals the check (none is, by run: SCAT-NARRATIVE-PARTS was classed N by the first run and F once the loader states a page as one narrative tells it, L12). A rule is **U** when no shape was tried for it: SCAT-RECORDS (WP5d-U8, the 32nd id) judges the pages against the record store (X_P), which is no part of the graph of X_D, so it is not one of the 31 that WP5b and WP5e put on shapes and it stays on its function (route `function`); U is neither N (a shape was tried and none equals the check) nor a claim that none could. No class needs a rule form of byoo's own (WP5e-decisions, 18:15). Before WP5e-U2 the eight were classed by reading as written form (W), configuration or environment (E) and registered function (R); the run replaced those classes.

The test applied to each rule is: could the rule's findings be reproduced exactly, over the graph a loader builds from the records and nothing else, by a shape (or two shapes, one per severity)? The condition is read with its guards. Cascade guards that read only records (page is typed, status is valid) stay inside the shape. A guard that reads a fact about the source text (the table is malformed, a value was written as a list of one) is a dependency, listed in the "Needs from loader" column or, where it is the whole rule, makes the rule W.

Severity is SCAT's own: `error` blocks, `warning` does not. For DC-9 this document records the mapping error = hard and warning = soft as a proposal only (SCAT declares no sense; the tier set and sense are settled in `assembly-checks.md`, RR-55). A rule marked `by status` has one condition and two severities: a warning while the page's status is `stub` or `draft`, an error at `done` (`Ctx.severity`, `ctx.py:105-122`), and it is silent when the page's status is missing or invalid (`Ctx.by_status`, `ctx.py:175-178`). That is the eleven `BY_STATUS` rules. Status behaviour in the table is:

- `none`: one severity at every status.
- `threshold`: warning below `done`, error at `done`; no finding on a missing or invalid status (10 rules).
- `ladder`: as threshold, and silent at `stub` (the `scat:requiredFrom` cross term: a field required from `done` is not asked of a stub; `completeness.py:25-26`). SCAT-FIELD only. The fields required from `stub` (`status`, `title`) are SCAT-FM-REQUIRED, an error at every status.
- `done-only`: the rule exists only at `done` (SCAT-NOEDGES, `noedges.py:94`); its severity is fixed.

The status literals and the as-done evaluation (`check_page_at_done` reads a page's status as `done`) are the coupling constraint of the process side (X-13, X-14, X-15, X-16), not a property of these shapes; TS-1's spike reproduces `scat:requiredFrom` on 10 of 10 cases.

**Needs from loader** (a plain shape runs only if the loader gives the graph these facts; each is a build requirement on the loader, tested by the differential test of U4, whose stand-in for the loader is `tests/domain/scat_stand_in.py`):

| Code | Fact |
|---|---|
| L1 | the vault configuration (attribution mode, caps) is a record in the graph |
| L2 | raw values are kept: a null or blank field and the unparsed text of a table cell stay as literals; a value that is not text is a `rec:Structured` literal (for the link-list field `attributed_to` that mark is the loader's verdict, `link_entries(...) is None`, which SCAT-FM-SHAPE's second variant relies on) |
| L3 | table rows and statements are edge records told by their narrative |
| L4 | the loader flags a narrative whose table is malformed (the rule is silent then) |
| L5 | records are keyed by path, not by name (two files of one name stay two records), and a link whose target does not exist is kept as a reference; body links and row ends are different properties |
| L6 | the hierarchy edge: a node's `broader` link that reaches one node page of its own type, not itself, is also a `skos:broader` edge of the graph (found by U4: SCAT-BROADER's cycle and SCAT-CAP's count of top-level nodes read it; with only the raw reference a cross-type edge would join a cycle that SCAT does not report) |
| L7 | the line a front matter error names (WP5e-U5: `docs/rule-form/loader-facts.md`) |
| L8 | the entries of the vault folder, two levels down; a folder ends with `/` (WP5e-U5: `docs/rule-form/loader-facts.md`) |
| L9 | `scat.toml` as a parser reads it: whether it parsed, its top-level keys, the kind of `caps`, each entry of `caps` with its TOML type (WP5e-U5: `docs/rule-form/loader-facts.md`) |
| L13 | the old-shape remnants the vault holds (a folder, a page type, an index file, a cap key of the old name), one `rec:oldShapeRemnant` text for each kind: the loader's verdict (WP5e-U5: `docs/rule-form/loader-facts.md`) |
| L10 | the layout of a narrative's table: the header cells in order, the cells of the line after the header, the cell count and closing bar of every row (WP5e-U5: `docs/rule-form/loader-facts.md`) |
| L11 | the items of a narrative's `Statements` section: count of links, text outside the links, each link's name and what it reaches, the words between links (WP5e-U5: `docs/rule-form/loader-facts.md`) |
| L12 | the statements the grammar accepts, with each hop between two occurrences: a node for a page as one narrative tells it (`rec:occurrenceIn` the narrative, `rec:occurrenceOf` the page); a path over the hops then cannot leave the narrative (WP5e-U5: `docs/rule-form/loader-facts.md`) |

## The table

Column "Route" is `shape` for a rule that the shapes of `packages/scat-tools/ontology/rules.shacl` state and that the differential test proves equal to its function, and `function` for a rule that stays on its function (the reason is in the Constructs column). Column "Kind" is a DC-10 kind, a DC-11 family, `written form`, `configuration`, or `exception` (a rule that no DC-10 kind or DC-11 family states; the reason is in the next column).

| Id | What it tests | Severity | Status | Kind | Class | Constructs, or why not a plain shape | Loader | Code | Test | Route | Locality |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `SCAT-FM-PARSE` | the front matter of a page parses as `key: value` lines between two `---` lines | error | none | written form | V | a relay by run: the parser's rejection is the finding, and a shape cannot read YAML. The one shape that equals SCAT says the loader reported no parse problem (`rec:frontmatterError`) and needs the line the parser named (L7); it judges 0 of 1 conditions (`rule-form/classification.md`) | L7 | `frontmatter.py:43` | `test_frontmatter_rules.py` | shape | record |
| `SCAT-FM-REQUIRED` | `status` and `title`, required from `stub`, are present and not blank | error | none | field presence | S | `sh:minCount 1` with `sh:pattern` for blank text, per page type; `requiredFrom stub` selects the two fields (loop at `frontmatter.py:51-53`) | - | `frontmatter.py:76` | `test_frontmatter_rules.py` | shape | record |
| `SCAT-FM-TYPE` | `type` is one of the page types | error | none | value in value set | S | `sh:in` over the page types on the `type` literal; present-but-empty is flagged, absent is not (`frontmatter.py:106`), so a null value must survive loading | L2 | `frontmatter.py:126` | `test_frontmatter_rules.py` | shape | record |
| `SCAT-FM-STATUS` | `status` is one of the statuses | error | none | value in value set | S | `sh:in` over the status value set; the set is process state (DC-13), so the shape reads it from the process side, a cross-factor reference and not a domain declaration | - | `frontmatter.py:158` | `test_frontmatter_rules.py` | shape | record |
| `SCAT-FM-CLAIMTYPE` | a narrative's `claim_type` is in its value set | error | none | value in value set | S | `sh:in` on narratives; the value set is `scat:valueSet` in `scat.ttl` | - | `frontmatter.py:209` | `test_frontmatter_rules.py` | shape | record |
| `SCAT-FM-KIND` | a narrative's optional `kind` is in its value set | error | none | value in value set | S | `sh:in` on narratives, no `minCount` | - | `frontmatter.py:214` | `test_frontmatter_rules.py` | shape | record |
| `SCAT-FM-SHAPE` | one-line fields (`type`, `status`, `title`, `description`, `claim_type`, `kind`) are text; `attributed_to` is a list of text | error | none | written form | S | by run, SHACL Core over today's graph: a value that is not text is kept as a `rec:Structured` literal (L2), and the link-list field reads the vault's mode (L1); equal to SCAT on `fm-shape-1` and `fm-shape-2` (`rule-form/classification.md`; the reading as written form was wrong) | L1, L2 | `frontmatter.py:304` | `test_frontmatter_rules.py` | shape | neighbourhood 1 |
| `SCAT-NAME` | the page name is legal (a-z, 0-9, hyphen; at most 64; not reserved) and unique | error | none | identity unique within scope | Q | `sh:pattern`, `sh:maxLength`, `sh:not [sh:in reserved]` for legality, and for two records with one name a SHACL-AF `sh:SPARQLTarget` that selects the later page of a pair (a `sh:sparql` constraint run for every page costs a query each: 3 ms a page) with a constraint that fails every page it selects (`name_problem` at `text.py:19-34`, duplicates at `frontmatter.py:387-391`) | L5 | `frontmatter.py:424` | `test_frontmatter_rules.py` | shape | global: uniqueness of a page name over every page: two pages of one name meet only at the record of that name, and every page is within two hops of every other through the vault, so no reach short of the whole vault holds them both |
| `SCAT-FIELD` | a field required from `done` (`description`) is present | by status | ladder | field presence | S | `sh:minCount 1` under a status guard (`sh:or` over `status` not in the tier), one shape per severity, none for `stub`; this is the `scat:requiredFrom` spike of TS-1 (10 of 10 cases) | - | `completeness.py:48` | `test_field_rules.py` | shape | record |
| `SCAT-ATTR-DISALLOWED` | in `disallowed` mode no narrative has `attributed_to` and no contributor page exists | error | none | field presence | S | `sh:maxCount 0` on `attributed_to`; a contributor record is a violation by `sh:not [sh:class Contributor]` on that class; the shape set is the one the vault's mode selects | L1 | `attribution.py:61` | `test_attribution_rules.py` | shape | neighbourhood 1 |
| `SCAT-ATTR` | in `required` mode a narrative names at least one contributor | by status | threshold | field presence | S | `sh:minCount 1` on `attributed_to` under the status guard, selected by mode; the as-done run needs the status rewrite (runner) | L1 | `attribution.py:97` | `test_attribution_rules.py` | shape | neighbourhood 1 |
| `SCAT-ATTR-LINK` | each `attributed_to` entry is a link to a contributor page | error | none | reference resolves | S | `sh:nodeKind sh:IRI` and `sh:class Contributor` on each value; the three messages (not a link, no page, wrong type) are one shape and one id | L1, L5 | `attribution.py:185` | `test_attribution_rules.py` | shape | neighbourhood 1 |
| `SCAT-LINK-DANGLING-BODY` | each `[[link]]` in a body reaches a page | error | none | completeness: reference resolution | S | `sh:class Page` on the objects of the body-link property; row ends are a different property, so the exclusion at `dangling.py:182` is structural | L5 | `dangling.py:218` | `test_link_rules.py` | shape | neighbourhood 1 |
| `SCAT-LINKPAGE` | a link page names one narrative and one node, and the narrative tells that node | error | none | reference resolves | Q | `sh:class`, `sh:minCount` and `sh:or` on the two fields (Core, with a marker class for a name several pages have); that the narrative tells the node is one `sh:sparql` over the narrative's told nodes (`linkpage.py:83-90`) | L3, L5 | `linkpage.py:17` | `test_linkpage_rule.py` | shape | neighbourhood 1 |
| `SCAT-BROADER` | a node's optional `broader` is one node of its own type, not itself, and never comes back to it | error | none | exception | Q | one reference, same layer are Core per layer (`sh:class`, with a marker class for a name several pages have, which is SCAT-NAME's); self and cycle are one `sh:sparql` over the loader's hierarchy edges, `skos:broader+` back to `$this` (walk at `broader.py:63-69`); no DC-10 kind states acyclicity | L5, L6 | `broader.py:14` | `test_broader_rule.py` | shape | global: a cycle of narrower-than links can be of any length, so no reach bounds the records it runs through |
| `SCAT-CAP` | the count of top-level nodes of a layer is within the cap of the configuration | warning | none | exception | Q | an aggregate over all instances of a class against a configured number: one `sh:sparql` for each layer, with `GROUP BY` and `HAVING`, on the vault record and the top-level nodes (those with no hierarchy edge: `vaultwide.py:166-174`); the only rule whose focus is the whole vault; no DC-10 kind states a bound on a count | L1, L6 | `vaultwide.py:211` | `test_link_rules.py` | shape | global: it counts the top-level pages of a layer over the whole vault, and every page is next to the vault, so the count reads them all |
| `SCAT-MODE-CONFIG` | the attribution mode is declared in `scat.toml` and is one of three | error | none | configuration | S | `sh:minCount 1` and `sh:in` on the vault record; silent when the file is missing or unreadable (that is SCAT-CAP-CONFIG's) | L1 | `vaultwide.py:57` | `test_mode_config.py` | shape | record |
| `SCAT-CAP-CONFIG` | `scat.toml` exists, is valid TOML, `caps` is a table, each cap is an integer of 1 or more | error | none | configuration | V | by run, four variants: file missing (SHACL-SPARQL over the vault's entries, L8), `caps` not a table and a bad entry (over the parsed file's raw entries, L9) are shapes once the loader states them; not valid TOML is a relay: a plain shape over the parser's verdict the loader states (`rec:configParse`, L9) (`rule-form/classification.md`) | L8, L9 | `vaultwide.py:98` | `test_link_rules.py` | shape | neighbourhood 1 |
| `SCAT-OLD-SHAPE` | no old-shape remnant: a `timeframe` key on a narrative, or a vault with `group/`, `type: group`, `index/group.base` or `stakeholder_group_cap` | error | none | configuration | V | by run, five variants: the `timeframe` key (Core) over today's graph, and one shape on the vault (one finding for the vault), a relay of the loader's verdict (L13) on the folder, the page type, the index file and the cap key of the old name; the shape names no old word, because the stakeholder guard has no exemption for data files and the loader writes them (`rule-form/classification.md`) | L13 | `vaultwide.py:160` | `test_old_shape.py` | shape | record |
| `SCAT-NOEDGES` | a `done` coded narrative tells at least one edge (table row, statement, or linked node) | warning | done-only | completeness: connectivity | S | run as SHACL Core: an `sh:or` whose branches are the reasons the rule is silent (status not `done`, no node page linked, a row or a malformed table, a statement item that links, a node page linked by the account), a warning on the narrative (U4: it needs no `sh:sparql`); silent while the table is malformed (`noedges.py:98`), a source-text fact that the loader must supply | L3, L4, L5 | `noedges.py:135` | `test_noedges_rule.py` | shape | neighbourhood 2 |
| `SCAT-UNCODED` | a narrative links at least one node page | warning | none | completeness: connectivity | S | `sh:qualifiedValueShape [sh:class Node]` with `sh:qualifiedMinCount 1` on the body-link property | L5 | `noedges.py:91` | `test_uncoded_rule.py` | shape | neighbourhood 2 |
| `SCAT-TABLE-HEADER` | the table header row has the declared columns in order and a separator row follows | by status | threshold | written form | F | by run, once the loader states the header cells in order and the cells of the line after the header (L10); one finding for a table whatever is wrong with its header, by status; the merged shape is SHACL Core (qualified cells by position; the scratch SPARQL form was seven times slower), blind over today's graph (`rule-form/classification.md`) | L10 | `table.py:276` | `test_table_rules.py` | shape | neighbourhood 1 |
| `SCAT-TABLE-ROW` | a row has the declared number of cells and its closing bar | by status | threshold | written form | F | by run, Core once the loader states each row's cell count and closing bar (L10); over today's graph only a relay of the loader's `rec:WellFormedRow` marker equals SCAT, which judges nothing (`rule-form/classification.md`) | L10 | `table.py:276` | `test_table_rules.py` | shape | neighbourhood 1 |
| `SCAT-TABLE-TYPE` | a well-formed row's edge-type cell names an edge type | by status | threshold | value in value set | S | `sh:in` over the edge-type verbs and slugs on the edge record's type literal (`graph.py:224`); only well-formed rows become records | L2 | `table.py:290` | `test_table_rules.py` | shape | neighbourhood 1 |
| `SCAT-TABLE-LAYERS` | a row's two ends have the layers its edge type joins | by status | threshold | edge ends match declared pair | S | run as SHACL Core: per edge type, an `sh:or` of not that type and each end being in no layer or the layer the type fixes; for the two types that join two nodes of one layer, for each layer an end in it asks the other end to be in it or in none (`table.py:198-209`, `et.joins`); U4: no `sh:sparql` needed | L3, L5 | `table.py:294` | `test_table_rules.py` | shape | neighbourhood 1 |
| `SCAT-END-NOLINK` | each end of a row is one link | by status | threshold | reference cardinality | S | `sh:nodeKind sh:IRI`, `sh:minCount 1`, `sh:maxCount 1` on `from` and `to`; the text of a cell that is not a link must stay as a literal | L2, L3 | `ends.py:171` | `test_end_rules.py` | shape | neighbourhood 1 |
| `SCAT-END-NOPAGE` | each end of a row reaches a page | by status | threshold | reference resolves | S | `sh:class Page` on `from` and `to` | L3, L5 | `ends.py:177` | `test_end_rules.py` | shape | neighbourhood 1 |
| `SCAT-END-NOTNODE` | each end of a row reaches a node page, not another page type | by status | threshold | reference resolves | S | `sh:class Node` (or `sh:or` over the four layers) on `from` and `to` | L3, L5 | `ends.py:185` | `test_end_rules.py` | shape | neighbourhood 1 |
| `SCAT-LINK-NOTINTABLE` | a node the account links is an end of a row or statement of the same narrative | by status | threshold | completeness: coverage | Q | a SHACL-AF `sh:SPARQLTarget` that selects the first account link to a node page that no row end and no statement of the narrative names (`ends.py:204-215`), by status (one shape for each severity); the shape fails every link it selects (a `sh:sparql` constraint run for every link costs a query each) | L3, L5 | `ends.py:196` | `test_end_rules.py` | shape | neighbourhood 2 |
| `SCAT-STATEMENT` | each list item under `Statements` is a statement (a path of node links joined by edge-type verbs) | by status | threshold | written form | F | by run, SHACL-SPARQL once the loader states the items of the `Statements` section, their links and the words between them (L11); the seven conditions and the order the code tests them in are in the constraint, and the count of findings equals SCAT's (`rule-form/classification.md`) | L11 | `statement.py:14` | `test_statement_rule.py` | shape | neighbourhood 2 |
| `SCAT-NARRATIVE-PARTS` | a narrative's statements make one connected part | warning | none | exception | F | by run, SHACL-SPARQL (`parts_scoped.shacl`, merged with the first statement of the second part as its focus so that the line is stated) equals SCAT on 8 of 8 probes, and in the differential on chains of 5, 8 and 20 hops, a branching tree, a gap, a cycle and hops of another narrative, once the loader states each end of a hop as the occurrence of a page in the narrative that tells it (L12): a path over the hops cannot then leave the narrative. A path over the pages themselves is fooled by another narrative's hop and a chain written out has no recursion (both tried). A second route, SHACL-AF rules with `iterate_rules=True`, also equals it, which the adapter's call does not pass (`rule-form/classification.md`) | L12 | `statement.py:47` | `test_statement_rule.py` | shape | global: the statements of a narrative are one connected part only if a path of hops of any length joins them, so no reach bounds what it reads |
| `SCAT-RECORDS` | in a vault that holds a record store, each page's `status` agrees with the records of its name: no status that matches no record, no records of a page that is gone, no fork in a page's history (and no conflict markers in a frontmatter, no unreadable record file) | warning | none | exception | U | not tried as a shape: the rule judges the pages against the record store (X_P: the process side's history of status changes and renamings), which is no part of the graph of the records of X_D that the loader builds, so no shape over that graph states it; it stays on its function, which runs `scat_tools.records.reconcile`. No DC-10 kind states agreement between the pages and the record store (the note of the rule in `rules.ini` is the reason of the declared exception). It judges the same at every status and says nothing in a vault with no store (WP5d: `tests/scat_records/test_check_silent_without_store.py`). Whether the store's heads, forks and renamings, stated as loader facts of the joined graph (`byoo.records` `JoinedGraph`), would make it a plain shape is not run here | - | `records.py:205` | `tests/scat_records/test_check_findings.py` | function | global: it judges the pages against the record store, which is outside the graph of the records, and looks for records of pages that are gone; no shape states it, so it runs whole by its function |

## Locality (WP5f)

Each rule states how far it looks from the record it judges (R-11; `docs/mechanics/locality.md` is the record of the equivalence test and its times). The value is the `locality` key of the rule's section in `rules.ini`, repeated in the last column of the table above, and the script fails when the two differ:

- `record`: the record alone (a page, a row, a link, the vault).
- `neighbourhood n`: the record and the records within n hops, along references and edges, in either direction (a type marker is no reference).
- `global: <reason>`: the whole vault; the reason says why no reach bounds the rule.

A rule that states none is read as global. The declaration is read from what each shape selects and what it reads, set out below, and is made true by `tests/domain/test_locality.py` (local findings plus carried ones equal the whole run, on a seeded break for each rule id and on the recorded corpus; and for each neighbourhood rule, a break made through a neighbour at the declared distance, which a reach one hop short misses: `tests/domain/test_locality_neighbours.py`). The vault record is next to every page, so two pages are never more than two hops apart: a reach of 2 or more is, in this vault's graph, the whole set of pages (not the records they own).

| Id | Locality | What the rule reads from the record it judges |
|---|---|---|
| SCAT-FM-PARSE | record | the page's own front-matter verdict (`rec:frontmatterError`) and nothing around it |
| SCAT-FM-REQUIRED | record | the page's own `status` and `title` |
| SCAT-FM-TYPE | record | the page's own `type` |
| SCAT-FM-STATUS | record | the page's own `status` |
| SCAT-FM-CLAIMTYPE | record | the narrative's own `claim_type` |
| SCAT-FM-KIND | record | the narrative's own `kind` |
| SCAT-FM-SHAPE | neighbourhood 1 | the page's own one-line fields, and for `attributed_to` the vault's attribution mode (the narrative's `rec:vault`, then the vault's `rec:attribution`: the vault is one hop away) |
| SCAT-NAME | global: uniqueness of a page name over every page: two pages of one name meet only at the record of that name, and every page is within two hops of every other through the vault, so no reach short of the whole vault holds them both | every page of the vault: a name is unique only against all the others, and the shape selects the later of two pages of one name by a query over the whole graph |
| SCAT-FIELD | record | the page's own judged status and `description` |
| SCAT-ATTR-DISALLOWED | neighbourhood 1 | a narrative's own `attributed_to`, a contributor's own type, and the vault's attribution mode (one hop) |
| SCAT-ATTR-LINK | neighbourhood 1 | a narrative's own `attributed_to` values, the type of each page they reach (one hop), and the vault's attribution mode (one hop) |
| SCAT-ATTR | neighbourhood 1 | a narrative's own `attributed_to` and judged status, and the vault's attribution mode (one hop) |
| SCAT-LINK-DANGLING-BODY | neighbourhood 1 | a body link's own row-end mark and the page, ambiguous-name marker or name record it reaches (one hop) |
| SCAT-LINKPAGE | neighbourhood 1 | a link page's own `narrative` and `node`, the type of the page each names (one hop), and what the narrative tells (`rec:tells` on the narrative, one hop away) |
| SCAT-BROADER | global: a cycle of narrower-than links can be of any length, so no reach bounds the records it runs through | the chain of `skos:broader` links from the page back to itself, which can run through any number of pages |
| SCAT-CAP | global: it counts the top-level pages of a layer over the whole vault, and every page is next to the vault, so the count reads them all | the count of the top-level pages of a layer in the vault, which reads every page (each is next to the vault) |
| SCAT-MODE-CONFIG | record | the vault's own attribution-problem fact |
| SCAT-CAP-CONFIG | neighbourhood 1 | the vault's own entries and parse verdict, and each cap entry it holds (one hop) |
| SCAT-OLD-SHAPE | record | a narrative's own `timeframe`, and the vault's own old-shape remnants |
| SCAT-NOEDGES | neighbourhood 2 | the narrative's own judged status and table facts, its body links (one hop) and the type of each page they reach (two hops) |
| SCAT-UNCODED | neighbourhood 2 | the narrative's body links (one hop) and the type of each page they reach (two hops) |
| SCAT-TABLE-HEADER | neighbourhood 1 | the page's header and separator cell records (one hop), and its own judged status |
| SCAT-TABLE-ROW | neighbourhood 1 | the row's own cell count and closing bar, and its page's judged status (one hop) |
| SCAT-TABLE-TYPE | neighbourhood 1 | the cell's own text, and its page's judged status (one hop) |
| SCAT-TABLE-LAYERS | neighbourhood 1 | the row's own edge type, the type of the page at each end (one hop), and its page's judged status (one hop) |
| SCAT-END-NOLINK | neighbourhood 1 | the cell's own `rec:reaches`, and its page's judged status (one hop) |
| SCAT-END-NOPAGE | neighbourhood 1 | the kind of record the cell reaches (one hop), and its page's judged status (one hop) |
| SCAT-END-NOTNODE | neighbourhood 1 | the type and front-matter verdict of the page the cell reaches (one hop), and its page's judged status (one hop) |
| SCAT-LINK-NOTINTABLE | neighbourhood 2 | the link's page (one hop: status, table verdict, nodes told), the type of the node it reaches (one hop), and the earlier links of that page to the same node (two hops, through the page) |
| SCAT-STATEMENT | neighbourhood 2 | the item's page status (one hop), its links and hops (one hop), and the type of each page its links reach (two hops) |
| SCAT-NARRATIVE-PARTS | global: the statements of a narrative are one connected part only if a path of hops of any length joins them, so no reach bounds what it reads | every statement of the narrative and the hops between their ends, joined by a path of any length |
| SCAT-RECORDS | global: it judges the pages against the record store, which is outside the graph of the records, and looks for records of pages that are gone; no shape states it, so it runs whole by its function | each page's status against the record store, and the store's records of pages that are gone: the store is outside the graph of the records |

## The eight, classified by run (WP5e-U2)

Eight of 31 ids were classed not plain by reading (WP5b: written form 5, configuration or environment 2, registered function 1). WP5e-U2 tried each of their 28 variants as a shape by run (`docs/rule-form/classification.md`, `docs/rule-form/classify.py`); the counts block has the totals. The result: SCAT-FM-SHAPE is a plain shape over today's graph (S); SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT and SCAT-NARRATIVE-PARTS are plain once the loader states the facts L10 to L12 (F); SCAT-FM-PARSE, SCAT-CAP-CONFIG (its invalid-TOML variant) and SCAT-OLD-SHAPE (variants 2 to 5) have a variant that is a relay, a plain shape over a loader-verdict fact the loader states (V: L7, `configParse` of L9, `oldShapeRemnant` of L13). With the shipped SCAT-MODE-CONFIG, the 31 ids are 23 judging over today's graph, 4 judging once the loader states facts and 4 relays (the counts block; the first split of U2 read OLD-SHAPE as plain with facts, 23, 5 and 3, and was corrected by the ACE at 21:47 once L13 made it a relay). None of the eight needs a rule form (the first run classed SCAT-NARRATIVE-PARTS as having no shape; the review corrected that). Each row of the eight carries the class by run; `docs/domain-rules.py` fails if a row differs from the per-rule table of `classification.md`.

## Engine route (WP5b U4)

The route of each rule to the engine, and the evidence for it. All 31 rules are on the shapes of `packages/scat-tools/ontology/rules.shacl`: 23 of WP5b and, since WP5e-U5, the eight of the section above (SCAT-FM-SHAPE judging over today's graph; four judging shapes over the facts L10 to L12: SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT and SCAT-NARRATIVE-PARTS; and three relays, over L7, L9 and L13, which with the shipped SCAT-MODE-CONFIG make four). SCAT's check functions are not removed and SCAT's runtime is not switched to the engine: the shapes run only in the test.

- **How it is proved.** `tests/domain/test_differential.py` replays the corpus `tests/domain/data/scat_corpus.json.gz` (every call of the checks made by the 5741 tests of SCAT's suite that run on macOS: 2677 distinct calls over 1667 distinct vaults) through SCAT's functions and, for the rules the shapes state, through the conformance adapter (`byoo.domain.conform`) over a graph of the vault's records. A finding is (rule id, file, location, severity), the location being the `where` text, the line and the column that the problem names; two findings that agree in all of these are one finding. One test for each rule requires the two sides to return the same findings in every call, and the rule to fire somewhere in the corpus. A seeded defect in a shape (a status left out of a value set) fails it.
- **What is not proved.** "Same findings" means the same *distinct* findings (rule id, file, location, severity), not the same counts: the comparison of these 23 is by set, so multiplicity is hidden in the tests (WP5e-U5 added a report of the counts on both sides, and the eight are compared with multiplicity; a review probe on SCAT-ATTR-LINK found the function giving 3 findings where the shape gives 1 at one key). Message text is not compared. The corpus is what SCAT's suite checks, not every vault. Message wording and fix text are not compared (they are not data in SCAT). Findings that agree in rule, file, location and severity but are two where SCAT's function merges them with a count (`repeat`) are one: this happened once in the corpus (SCAT-ATTR-LINK, two entries of one field that fail alike).
- **The loader is the test's.** The graph is built by `tests/domain/scat_stand_in.py` from SCAT's vault reader; it states facts (types, raw field values, links and what they reach, rows and cells, the vault's configuration) and judges nothing a rule judges. It stands for the loader of D-2 until that reads a vault; the facts it needs are L1 to L6 above. **L6 is new**: the cycle of SCAT-BROADER and the count of SCAT-CAP need the hierarchy edge, which is a link that reaches a node of its own type; the graph carries it besides the raw reference.
- **The status is the process side's.** A shape that follows status reads `rec:judgedStatus`, which the process side hands to the shapes: the page's status, or `done` for the page judged as it would stand at `done`, and absent while the status is missing or invalid. No status literal is judged by the base.
- **Beyond Core and SHACL-SPARQL.** Two rules select their findings with a SHACL-AF `sh:SPARQLTarget` (SCAT-NAME, for two pages of one name; SCAT-LINK-NOTINTABLE): a query once over the graph, where a `sh:sparql` constraint would run one query for each page or link (about 3 ms each). pySHACL runs both as it is (`advanced=True`). A repository that must stay within the W3C Recommendation can write them as `sh:sparql` constraints at that cost.
- **Portability of the count.** The 23 rests on SHACL-AF (`sh:SPARQLTarget`) for SCAT-NAME and SCAT-LINK-NOTINTABLE under pySHACL `advanced=True`. An engine without AF would take those two through `sh:sparql` at about 3 ms per page or link.
- **A branch that may be dead.** In SCAT-NOEDGES the `rec:statementName` branch looked dead (an equivalent mutant) in the reviewer's mutation run; not investigated further here.
- **Classes revised by the run.** SCAT-NOEDGES and SCAT-TABLE-LAYERS were classed Q by reading and run as Core (Core 18, SPARQL 5 in the counts); L6 is a loader dependency that the reading missed (SCAT-BROADER, SCAT-CAP), so the shapes with no loader dependency are 5, not 6.
- **The eight are shapes too** (SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE, SCAT-NARRATIVE-PARTS): WP5b did not try them; WP5e-U2 did, by run, with scratch shapes (the section above), and WP5e-U5 merged them into `rules.shacl` over the loader facts L7 to L13 (`docs/rule-form/loader-facts.md`). For these eight the differential compares findings as sets and as counts (with `repeat`), over the recorded corpus in the `--full` tier and over a generated probe corpus in the fast tier; the other 23 are still compared as sets, with a report of the counts. SCAT's check functions are unchanged and still the source of SCAT's findings.

## TS-1 trigger

TS-1 (`docs/trade-studies/ts1-conformance-engine.md`) revisits A (pySHACL alone) "if the port of SCAT's 31 rule ids shows that all but at most two are shapes". By run the 31 ids split as follows. **23 judge over today's graph**: 22 of WP5b's 23 shapes (proved equal over the corpus above, 18 Core and 5 SPARQL counting SCAT-MODE-CONFIG) and SCAT-FM-SHAPE. **4 judge once the loader states facts** (SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT, SCAT-NARRATIVE-PARTS). **4 are relays** (23 + 4 + 4 = 31), each a plain shape over a loader-verdict fact the loader states: SCAT-MODE-CONFIG (`rec:attributionProblem`, shipped: `rules.shacl` `:ModeConfig` tests only that), SCAT-FM-PARSE (L7, the line of the YAML error), SCAT-CAP-CONFIG's parse variant (L9, `rec:configParse`; its other three variants judge) and SCAT-OLD-SHAPE's variants 2 to 5 (L13, `rec:oldShapeRemnant`; its first variant judges). **TS-1 is closed as A** (WP5e-decisions, 18:15): a relay is a plain shape over a loader-stated fact, parsing YAML or TOML is the loader's work and not a rule's, so every rule is a pySHACL shape (Core or SPARQL) over the graph plus the loader's facts, and no rule form of byoo's own is built. The count that the trigger tested ("all but at most two") is therefore not the question any more: no id is left outside the shapes.

## Flags

- **The count is now by run for the 23 shapes and for the eight** (the engine route and the section on the eight); the eight's classes are by run in `docs/rule-form/classification.md`, with the limits stated there (probe vaults, not the corpus).
- **Four plain rules depend on facts about the source text** (L2, L4): SCAT-FM-TYPE, SCAT-TABLE-TYPE, SCAT-END-NOLINK, SCAT-NOEDGES. If the loader loses the fact the rule is not reproducible, and it is W by the test above. The other loader codes (L1, L3, L5, L6) ask for records and references, not text.
- **SCAT-FM-STATUS reads process state** (DC-13): its value set is X_P. The shape is plain but its parameter comes from the process side; the shape file holds the three status words as SCAT's own data.
- **Mode- and config-dependent rules** (L1: the three attribution rules, SCAT-CAP, SCAT-MODE-CONFIG): shapes are chosen by the vault's declared configuration, which is a loader fact and a pairing parameter, not a domain constraint.
- **Sense (hard or soft) is not declared by SCAT.** The mapping error = hard, warning = soft is a proposal for U3 and the assembly checks (`RR-55`).
- **Cost.** The differential test takes about a minute (it replays the corpus in SCAT's environment through `uv run --package scat-tools`, with the shapes run in parallel).


## Status readers

*(WP5b D-6, requirement R-13. Added by unit U6; nothing here moves or rewords a status comparison.)*

Every place in the domain files of SCAT that reads a status, listed against a coupling element of `docs/contracts/coupling-constraints.md` (the form of CC-3 to CC-5, in the direction X_P to X_D): which X_D facet (a field, a rule, a message) reads which X_P value (a status, the order of the status set, the status of a page) and how. Part (c) builds the coupling and carves these reads out of the domain files; until then each is held by a regression test of today's behaviour (`tests/domain/test_status_readers.py`, run by `scripts/check.sh` with the other tests of `tests/`).

**What is a domain file.** `packages/scat-tools/`: `src/scat_tools/checks/**`, `tbox.py`, `tbox_view.py`, `ontology/scat.ttl`, `src/scat_tools/guides/**`, `src/scat_tools/mcp_server/prompts.py`. The process side (stage engine, `ops/`, `lifecycle.md`, the other `mcp_server` modules) is WP5a's and is not scanned. The base's own loader (`src/byoo/domain/loader.py`) hands `requiredFrom` on as opaque text and never compares it: `tests/domain/test_no_status_literal.py` holds that.

**How it is checked.** `uv run --frozen docs/domain-rules.py` (and `tests/domain/test_domain_rules_docs.py`, through pytest) scans those files for the tokens `done`, `stub`, `BY_STATUS`, `required_from`, `requiredFrom` and for the read calls `status_of`, `by_status`, `as_done`, `carries_status`, `NO_STATUS_TYPES` and `TBOX.statuses`. It fails when a file has hits and no row of the second table, when a total differs, when a listed place (file:line) holds no token, when a form, element or test named below does not exist, or when the counts block differs from the counts it computes. A hit that is not a reader (prose, a message, a fix that names an operation) is counted and accounted for in the second table, so that a new read has no place to hide.

**Forms of a read.**

| Code | Form |
|---|---|
| `F1` | declares a threshold (a field's requiredFrom, the marker, a rule's status behaviour) |
| `F2` | reads a declared threshold |
| `F3` | default threshold when none is declared |
| `F4` | by-status grading (the marker, the derived table, the severity of a finding) |
| `F5` | by-status gate (a rule judges a page only when its status is a valid one) |
| `F6` | field required from the top status (above the least) |
| `F7` | silent at the least status (the ladder's floor) |
| `F8` | a rule that applies only from the top status |
| `F9` | a page judged as if it had the top status (the substitution) |
| `F10` | message or fix wording that follows status |
| `F11` | reads the status vocabulary or the status of a page (process state) |
| `F12` | which page types carry a status |

**The two thresholds.** Of the six fields SCAT requires from a status (D-1 section 4.1 of the coupling inventory), five are required from the least status, `stub`, and so are degenerate (CC-3): `type`, `status`, `title`, `narrative`, `node`. One, `description`, is required from `done`. The thresholds are declared in SCAT's `coupling.ini` (they were `scat:requiredFrom` in `scat.ttl`), the four optional fields carry the status the old default gave them, and `tbox.py` has no default for a field with no declaration (the coupling form has none, CC-3). SCAT-FM-REQUIRED asks the evaluator whether the threshold of `status` and `title` is the least status (`frontmatter.py:52`); `type`, `narrative` and `node` are judged by SCAT-FM-TYPE and SCAT-LINKPAGE, which never read a status, so no reader of the threshold other than these two exists for them.

### The readers

| ID | Place | Form | X_D facet reads X_P value, and how | Element | Test |
|---|---|---|---|---|---|
| SR-08 | `src/scat_tools/checks/attribution.py:97` | F5 | SCAT-ATTR is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-10 | `src/scat_tools/checks/completeness.py:18` | F5 | SCAT-FIELD asks the context whether the rule applies (`by_status`, which asks the evaluator, with the hypothetical status if one is held); a missing or invalid status, or one at which the ladder is silent, means the page is not judged | CC-4 | test_a_bad_status_is_not_judged_for_description |
| SR-14 | `src/scat_tools/checks/ctx.py:48` | F9 | `Ctx(vault, as_done)`: the page to be judged as if it had the top status | CC-5 | test_status_of_as_done |
| SR-70 | `src/scat_tools/checks/ctx.py:53` | F9 | `Ctx` maps the argument `as_done` onto the hypothetical status (the page, the top of the declared status set) that it holds and hands to the evaluator | CC-5 | test_as_done_substitution |
| SR-16 | `src/scat_tools/checks/ctx.py:109` | F4 | `Ctx.severity` returns the fixed severity unless the rule is marked `BY_STATUS`, and then asks the evaluator for the tier at the page's status | CC-4 | test_by_status_grading |
| SR-67 | `src/scat_tools/checks/ctx.py:119` | F4 | `Ctx._tier` (which `severity` and `by_status` ask) reads the page's status for a by-status rule and hands it, with the hypothetical status if one is held, to the evaluator, which grades by the rule's ladder; a missing or invalid status, or an unknown file, gets the least strict tier | CC-4 | test_by_status_grading |
| SR-18 | `src/scat_tools/checks/ctx.py:160` | F11 | `Ctx.status_of`: the one read of a page's status for the rules; None when missing or invalid | PC-4 | test_by_status_gate_skips_a_bad_status |
| SR-21 | `src/scat_tools/checks/ctx.py:173` | F11 | `status_of` accepts only a member of `TBOX.statuses` | PC-4 | test_by_status_gate_skips_a_bad_status |
| SR-22 | `src/scat_tools/checks/ctx.py:175` | F5 | `Ctx.by_status`: the rule for a page whose status is valid, None otherwise | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-24 | `src/scat_tools/checks/ends.py:171` | F5 | SCAT-END-NOLINK is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-25 | `src/scat_tools/checks/ends.py:177` | F5 | SCAT-END-NOPAGE is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-26 | `src/scat_tools/checks/ends.py:185` | F5 | SCAT-END-NOTNODE is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-27 | `src/scat_tools/checks/ends.py:196` | F5 | SCAT-LINK-NOTINTABLE is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-71 | `src/scat_tools/checks/ends.py:229` | F11 | SCAT-LINK-NOTINTABLE reads the narrative's status for the steps of its fix (`around_lock`), which ask the process instance's admissibility table whether `record-edge` is refused at it | PC-4 | test_wording_follows_status |
| SR-30 | `src/scat_tools/checks/frontmatter.py:142` | F11 | SCAT-FM-STATUS judges the `status` field against `TBOX.statuses` (the value set is process state, DC-13) | DC-13 | test_status_value_set |
| SR-31 | `src/scat_tools/checks/frontmatter.py:144` | F11 | SCAT-FM-STATUS offers the nearest member of `TBOX.statuses` for a misspelt status | DC-13 | test_status_value_set |
| SR-72 | `src/scat_tools/checks/linkpage.py:96` | F11 | SCAT-LINKPAGE reads the narrative's status for the steps of its fix (`lock_steps`), which ask the process instance's admissibility table whether `record-statement` is refused at it | PC-4 | test_wording_follows_status |
| SR-73 | `src/scat_tools/checks/noedges.py:80` | F11 | SCAT-UNCODED reads the narrative's status for the steps of its fix (`lock_steps`), which ask the process instance's admissibility table whether `record-edge` is refused at it | PC-4 | test_wording_follows_status |
| SR-68 | `src/scat_tools/checks/noedges.py:104` | F8 | SCAT-NOEDGES asks the context whether the rule is in effect (`by_status`, which asks the evaluator, with the hypothetical status if one is held: a threshold at the top status in `coupling.ini`): silent at any lower or missing status | CC-3 | test_noedges_applies_only_from_done |
| SR-74 | `src/scat_tools/checks/noedges.py:121` | F11 | SCAT-NOEDGES reads the narrative's status for the steps of its fix (`around_lock`), which ask the process instance's admissibility table whether `record-edge` is refused at it | PC-4 | test_wording_follows_status |
| SR-37 | `src/scat_tools/checks/problem.py:16` | F4 | `BY_STATUS = "by status"`: the marker of a rule whose severity follows status; the rules it marks are those with a ladder in `coupling.ini` | CC-4 | test_by_status_rules_are_the_eleven |
| SR-38 | `src/scat_tools/checks/problem.py:24` | F4 | `SEVERITY` is derived from the declarations; a rule with a declared ladder (`coupling.LADDERED`) is marked `BY_STATUS` | CC-4 | test_by_status_rules_are_the_eleven |
| SR-51 | `src/scat_tools/checks/run.py:44` | F9 | `_run(..., as_done=)`: the page judged as if it had the top status | CC-5 | test_as_done_substitution |
| SR-52 | `src/scat_tools/checks/run.py:47` | F9 | `_run` hands `as_done` to the context | CC-5 | test_as_done_substitution |
| SR-53 | `src/scat_tools/checks/run.py:98` | F9 | `check_page_at_done` runs the checks with the page as `as_done` | CC-5 | test_as_done_substitution |
| SR-54 | `src/scat_tools/checks/statement.py:14` | F5 | SCAT-STATEMENT is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-55 | `src/scat_tools/checks/table.py:275` | F5 | SCAT-TABLE-HEADER and SCAT-TABLE-ROW is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-56 | `src/scat_tools/checks/table.py:290` | F5 | SCAT-TABLE-TYPE is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-57 | `src/scat_tools/checks/table.py:294` | F5 | SCAT-TABLE-LAYERS is graded by status and judged only when the status is a valid one (`by_status`) | CC-4 | test_by_status_gate_skips_a_bad_status |
| SR-58 | `src/scat_tools/tbox.py:44` | F12 | `NO_STATUS_TYPES`: the page types (index, link) that carry no status | PC-3 | test_carries_status |
| SR-59 | `src/scat_tools/tbox.py:51` | F1 | `Field.required_from`: each field of a page type carries the status from which it is required (a string the loader hands over) | CC-3 | test_required_from_table |
| SR-60 | `src/scat_tools/tbox.py:156` | F12 | `PageType.carries_status`: whether pages of the type have a status | PC-3 | test_carries_status |
| SR-69 | `src/scat_tools/tbox.py:208` | F2 | the field facet takes the threshold declared in `coupling.ini` as the field's `required_from`; a field with no declaration is refused (no default) | CC-3 | test_an_undeclared_threshold_has_no_default |
| SR-63 | `src/scat_tools/tbox.py:281` | F12 | `carries_status` set from `NO_STATUS_TYPES` for each record type | PC-3 | test_carries_status |
| SR-64 | `src/scat_tools/tbox.py:291` | F12 | `carries_status` set from `NO_STATUS_TYPES` for the index type | PC-3 | test_carries_status |
| SR-65 | `src/scat_tools/tbox_view.py:261` | F2 | the TBox view prints each required field with the status it is required from | CC-3 | test_tbox_view_prints_the_thresholds_and_the_order |
| SR-66 | `src/scat_tools/tbox_view.py:263` | F11 | the TBox view prints the status set in order (`TBOX.statuses`) | PC-4 | test_tbox_view_prints_the_thresholds_and_the_order |

### The hits, by file

`hits` is every token hit in the file; `listed` is the hits that sit on the places above; the rest is accounted for in `other`.

| File | hits | listed | other |
|---|---|---|---|
| `ontology/scat.ttl` | 16 | 0 | definition prose (148, 220); the status vocabulary: the property, the value set and its three members (270, 275, 276, 278 to 280, 286, 287: process side, WP5a) |
| `src/scat_tools/checks/__init__.py` | 2 | 0 | docstring of the package (12) |
| `src/scat_tools/checks/attribution.py` | 7 | 1 | docstring (8); the `stub` operation (170, 173, 202, 203) |
| `src/scat_tools/checks/completeness.py` | 2 | 1 | docstring (1) |
| `src/scat_tools/checks/ctx.py` | 9 | 8 | the import of the marker (10) |
| `src/scat_tools/checks/dangling.py` | 4 | 0 | docstrings and a comment (56, 110, 114); the `stub` operation (122) |
| `src/scat_tools/checks/ends.py` | 6 | 5 | the `stub` operation in a fix (75) |
| `src/scat_tools/checks/fixes.py` | 3 | 0 | the `stub` operation (26, 28) |
| `src/scat_tools/checks/frontmatter.py` | 2 | 2 | - |
| `src/scat_tools/checks/linkpage.py` | 1 | 1 | - |
| `src/scat_tools/checks/noedges.py` | 6 | 3 | docstring (1); the stub operation (85); message text (138) |
| `src/scat_tools/checks/problem.py` | 2 | 2 | - |
| `src/scat_tools/checks/run.py` | 8 | 3 | docstrings (5, 6, 90, 91) |
| `src/scat_tools/checks/statement.py` | 1 | 1 | - |
| `src/scat_tools/checks/table.py` | 5 | 3 | docstring (3) |
| `src/scat_tools/checks/text.py` | 3 | 0 | the `stub` operation (85, 103) |
| `src/scat_tools/checks/vaultwide.py` | 1 | 0 | a configuration choice text (25) |
| `src/scat_tools/guides/capture.md` | 1 | 0 | guide prose |
| `src/scat_tools/guides/code.md` | 1 | 0 | guide prose |
| `src/scat_tools/guides/plan.md` | 2 | 0 | guide prose (the `stub` tool) |
| `src/scat_tools/guides/synthesise.md` | 1 | 0 | guide prose (the `stub` tool) |
| `src/scat_tools/mcp_server/prompts.py` | 19 | 0 | role voice: what the assistant may and may not do at `done` and `stub` (process side, WP5a) |
| `src/scat_tools/tbox.py` | 9 | 9 | - |
| `src/scat_tools/tbox_view.py` | 2 | 2 | - |

### Counts

<!-- readers-counts:begin -->
```
domain files scanned: 37, with a hit: 24
token hits: 113 (at listed reader places 41, other 72)
reader places listed: 37
by form: F1 1, F2 2, F4 4, F5 11, F8 1, F9 5, F11 9, F12 4
```
<!-- readers-counts:end -->

### Flags

- **Status vocabulary in fix options** (WP5c-U6): `frontmatter.py` no longer lists the three statuses with a reason, and `dangling.py` no longer writes the born-with status: the words that name each status are declared in `coupling.ini` (`coupling.status_words`) and the born-with status is the process instance's `initial` (`coupling.INITIAL`). The text emitted is unchanged.
- **The `required_from` default is gone** (WP5c-U4): `tbox.py` reads the threshold declared in `coupling.ini` and refuses a field with none.
- **Wording that follows status** (form `F10`, WP5c-U6): the wording of SCAT-FIELD and SCAT-ATTR on each rung of their ladders is declared in `coupling.ini` (`wd-*` sections, read with the tier the evaluator gives, `coupling.wording`); the steps of the four fixes that say how to do `record-edge` or `record-statement` on a narrative at the top status are worded by the `[steps]` section and their status is read from the process instance's admissibility table (`coupling.steps`). What remains in those places is the read of the narrative's status that is handed to `coupling.steps` (SR-71 to SR-74; process state, PC-4). The text emitted is unchanged.
- **Guides and prompts hold no reader.** The hits in `guides/**` and `prompts.py` are prose; `prompts.py` is role voice (WP5a).
