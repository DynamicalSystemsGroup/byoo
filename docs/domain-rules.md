# SCAT's rules, classified (WP5b D-1)

Every rule id of SCAT's check catalogue (`packages/scat-tools/src/scat_tools/checks/problem.py`, `SEVERITY`), with what it tests, its tier and status behaviour, its kind in the sense of the domain contract (DC-10, DC-11), and whether it can be a **plain shape**. The OD2 call of the ACE (`work-packages/WP5b-decisions.md`) is that every rule is classified, with evidence, and that this classification is the TS-1 trigger. Nothing here moves code. The table is the data; `docs/domain-rules.py` reads it against the code and prints the counts below.

```
uv run --frozen docs/domain-rules.py
```

The script fails if a registered id has no row, a row names an unknown id, an id has two rows, a registered function emits an id `SEVERITY` lacks (or the reverse), a row's severity or status behaviour disagrees with the code, a cited code line does not hold the id, a cited test file does not mention it, or the counts below differ from the counts it computes.

## Counts

<!-- counts:begin -->
```
rule ids: 31 (registered functions: 27)
plain shape: 23 (SHACL Core 16, SHACL-SPARQL 7)
plain shape with no loader dependency: 6
not plain: 8 (written form 5, configuration or environment 2, registered function 1)
severity: error 16, warning 4, by status 11
status behaviour: none 19, threshold 10, ladder 1, done-only 1
TS-1 trigger (all but at most two plain): not met (8 not plain)
```
<!-- counts:end -->

## How a rule is classified

**Plain shape** means a W3C SHACL shape that pySHACL runs as it is (TS-1, alternative A), over a graph of the records of X_D: **S** uses SHACL Core only (`sh:minCount`, `sh:in`, `sh:class`, `sh:nodeKind`, `sh:pattern`, `sh:or`, `sh:not`, `sh:qualifiedMinCount`); **Q** needs `sh:sparql` (SHACL-SPARQL: a join, an aggregate, a path). Neither needs a registered function or a rule form of our own. A rule is **not plain** when its finding is about how the source is written (**W**, which waits for the written form that storage chooses: domain contract, Open points 1), about a file or directory outside the records (**E**), or needs a computation that no shape states (**R**).

The test applied to each rule is: could the rule's findings be reproduced exactly, over the graph a loader builds from the records and nothing else, by a shape (or two shapes, one per severity)? The condition is read with its guards. Cascade guards that read only records (page is typed, status is valid) stay inside the shape. A guard that reads a fact about the source text (the table is malformed, a value was written as a list of one) is a dependency, listed in the "Needs from loader" column or, where it is the whole rule, makes the rule W.

Severity is SCAT's own: `error` blocks, `warning` does not. For DC-9 this document records the mapping error = hard and warning = soft as a proposal only (SCAT declares no sense; the tier set and sense are settled in `assembly-checks.md`, RR-55). A rule marked `by status` has one condition and two severities: a warning while the page's status is `stub` or `draft`, an error at `done` (`Ctx.severity`, `ctx.py:95-101`), and it is silent when the page's status is missing or invalid (`Ctx.by_status`, `ctx.py:149-152`). That is the eleven `BY_STATUS` rules. Status behaviour in the table is:

- `none`: one severity at every status.
- `threshold`: warning below `done`, error at `done`; no finding on a missing or invalid status (10 rules).
- `ladder`: as threshold, and silent at `stub` (the `scat:requiredFrom` cross term: a field required from `done` is not asked of a stub; `completeness.py:25-26`). SCAT-FIELD only. The fields required from `stub` (`status`, `title`) are SCAT-FM-REQUIRED, an error at every status.
- `done-only`: the rule exists only at `done` (SCAT-NOEDGES, `noedges.py:94`); its severity is fixed.

The status literals and the as-done evaluation (`check_page_at_done` reads a page's status as `done`) are the coupling constraint of the process side (X-13, X-14, X-15, X-16), not a property of these shapes; TS-1's spike reproduces `scat:requiredFrom` on 10 of 10 cases.

**Needs from loader** (a plain shape runs only if the loader gives the graph these facts; each is a build requirement on the loader, tested by the differential test of U4):

| Code | Fact |
|---|---|
| L1 | the vault configuration (attribution mode, caps) is a record in the graph |
| L2 | raw values are kept: a null or blank field and the unparsed text of a table cell stay as literals |
| L3 | table rows and statements are edge records told by their narrative |
| L4 | the loader flags a narrative whose table is malformed (the rule is silent then) |
| L5 | records are keyed by path, not by name (two files of one name stay two records), and a link whose target does not exist is kept as a reference; body links and row ends are different properties |

## The table

Column "Kind" is a DC-10 kind, a DC-11 family, `written form`, `configuration`, or `exception` (a rule that no DC-10 kind or DC-11 family states; the reason is in the next column).

| Id | What it tests | Severity | Status | Kind | Class | Constructs, or why not a plain shape | Loader | Code | Test |
|---|---|---|---|---|---|---|---|---|---|
| `SCAT-FM-PARSE` | the front matter of a page parses as `key: value` lines between two `---` lines | error | none | written form | W | the finding is that no record could be read from the file; there is no node to validate | - | `frontmatter.py:42` | `test_frontmatter_rules.py` |
| `SCAT-FM-REQUIRED` | `status` and `title`, required from `stub`, are present and not blank | error | none | field presence | S | `sh:minCount 1` with `sh:pattern` for blank text, per page type; `requiredFrom stub` selects the two fields (loop at `frontmatter.py:51-53`) | - | `frontmatter.py:82` | `test_frontmatter_rules.py` |
| `SCAT-FM-TYPE` | `type` is one of the page types | error | none | value in value set | S | `sh:in` over the page types on the `type` literal; present-but-empty is flagged, absent is not (`frontmatter.py:106`), so a null value must survive loading | L2 | `frontmatter.py:132` | `test_frontmatter_rules.py` |
| `SCAT-FM-STATUS` | `status` is one of the statuses | error | none | value in value set | S | `sh:in` over the status value set; the set is process state (DC-13), so the shape reads it from the process side, a cross-factor reference and not a domain declaration | - | `frontmatter.py:168` | `test_frontmatter_rules.py` |
| `SCAT-FM-CLAIMTYPE` | a narrative's `claim_type` is in its value set | error | none | value in value set | S | `sh:in` on narratives; the value set is `scat:valueSet` in `scat.ttl` | - | `frontmatter.py:219` | `test_frontmatter_rules.py` |
| `SCAT-FM-KIND` | a narrative's optional `kind` is in its value set | error | none | value in value set | S | `sh:in` on narratives, no `minCount` | - | `frontmatter.py:224` | `test_frontmatter_rules.py` |
| `SCAT-FM-SHAPE` | one-line fields (`type`, `status`, `title`, `description`, `claim_type`, `kind`) are text; `attributed_to` is a list of text | error | none | written form | W | the finding is how the YAML was written: a list of one (`[x]`) and `x` are one value in a graph, but SCAT flags the first (`frontmatter.py:304-305`) and a list inside a list (`:365`) is a quoting slip | - | `frontmatter.py:314` | `test_frontmatter_rules.py` |
| `SCAT-NAME` | the page name is legal (a-z, 0-9, hyphen; at most 64; not reserved) and unique | error | none | identity unique within scope | Q | `sh:pattern`, `sh:maxLength`, `sh:not [sh:in reserved]` for legality, and one `sh:sparql` for two records with one name (`name_problem` at `text.py:19-34`, duplicates at `frontmatter.py:387-391`) | L5 | `frontmatter.py:434` | `test_frontmatter_rules.py` |
| `SCAT-FIELD` | a field required from `done` (`description`) is present | by status | ladder | field presence | S | `sh:minCount 1` under a status guard (`sh:or` over `status` not in the tier), one shape per severity, none for `stub`; this is the `scat:requiredFrom` spike of TS-1 (10 of 10 cases) | - | `completeness.py:46` | `test_field_rules.py` |
| `SCAT-ATTR-DISALLOWED` | in `disallowed` mode no narrative has `attributed_to` and no contributor page exists | error | none | field presence | S | `sh:maxCount 0` on `attributed_to`; a contributor record is a violation by `sh:not [sh:class Contributor]` on that class; the shape set is the one the vault's mode selects | L1 | `attribution.py:60` | `test_attribution_rules.py` |
| `SCAT-ATTR` | in `required` mode a narrative names at least one contributor | by status | threshold | field presence | S | `sh:minCount 1` on `attributed_to` under the status guard, selected by mode; the as-done run needs the status rewrite (runner) | L1 | `attribution.py:96` | `test_attribution_rules.py` |
| `SCAT-ATTR-LINK` | each `attributed_to` entry is a link to a contributor page | error | none | reference resolves | S | `sh:nodeKind sh:IRI` and `sh:class Contributor` on each value; the three messages (not a link, no page, wrong type) are one shape and one id | L1 | `attribution.py:183` | `test_attribution_rules.py` |
| `SCAT-LINK-DANGLING-BODY` | each `[[link]]` in a body reaches a page | error | none | completeness: reference resolution | S | `sh:class Page` on the objects of the body-link property; row ends are a different property, so the exclusion at `dangling.py:182` is structural | L5 | `dangling.py:217` | `test_link_rules.py` |
| `SCAT-LINKPAGE` | a link page names one narrative and one node, and the narrative tells that node | error | none | reference resolves | Q | `sh:class` and `sh:maxCount 1` on the two fields (Core); that the narrative tells the node is a `sh:sparql` join over its row ends and statements (`linkpage.py:83-90`) | L3 | `linkpage.py:16` | `test_linkpage_rule.py` |
| `SCAT-BROADER` | a node's optional `broader` is one node of its own type, not itself, and never comes back to it | error | none | exception | Q | one reference, same layer, not self are Core per layer; the cycle is a `sh:sparql` with the path `broader+` back to `$this` (walk at `broader.py:63-69`); no DC-10 kind states acyclicity | - | `broader.py:14` | `test_broader_rule.py` |
| `SCAT-CAP` | the count of top-level nodes of a layer is within the cap of the configuration | warning | none | exception | Q | an aggregate over all instances of a class against a configured number: one `sh:sparql` with `GROUP BY` and `HAVING` on the vault record (`vaultwide.py:166-174`); the only rule whose focus is the whole vault; no DC-10 kind states a bound on a count | L1 | `vaultwide.py:211` | `test_link_rules.py` |
| `SCAT-MODE-CONFIG` | the attribution mode is declared in `scat.toml` and is one of three | error | none | configuration | S | `sh:minCount 1` and `sh:in` on the vault record; silent when the file is missing or unreadable (that is SCAT-CAP-CONFIG's) | L1 | `vaultwide.py:57` | `test_mode_config.py` |
| `SCAT-CAP-CONFIG` | `scat.toml` exists, is valid TOML, `caps` is a table, each cap is an integer of 1 or more | error | none | configuration | E | two variants are shapes (`caps` not a table, a cap not an integer of 1 or more: `sh:datatype`, `sh:minInclusive`); the other two (file missing, not valid TOML: `vaultwide.py:109-114`) are the state of a file, with no record to validate; one id, so the id is not plain | - | `vaultwide.py:98` | `test_link_rules.py` |
| `SCAT-OLD-SHAPE` | no old-shape remnant: a `timeframe` key on a narrative, or a vault with `group/`, `type: group`, `index/group.base` or `stakeholder_group_cap` | error | none | configuration | E | the `timeframe` key (`frontmatter.py:233`) and `type: group` pages are shapes (`sh:maxCount 0`, `sh:in`); a folder and an index file on disk (`vaultwide.py:139,143`) are directory state, outside the records; two functions emit this id | - | `vaultwide.py:160` | `test_old_shape.py` |
| `SCAT-NOEDGES` | a `done` coded narrative tells at least one edge (table row, statement, or linked node) | warning | done-only | completeness: connectivity | Q | `sh:sparql` over the edge records told by the narrative under the guards `status = done` and coded; silent while the table is malformed (`noedges.py:98`), a source-text fact that the loader must supply | L3, L4 | `noedges.py:125` | `test_noedges_rule.py` |
| `SCAT-UNCODED` | a narrative links at least one node page | warning | none | completeness: connectivity | S | `sh:qualifiedValueShape [sh:class Node]` with `sh:qualifiedMinCount 1` on the body-link property | L5 | `noedges.py:83` | `test_uncoded_rule.py` |
| `SCAT-TABLE-HEADER` | the table header row has the declared columns in order and a separator row follows | by status | threshold | written form | W | the layout of Markdown text (`table.py:40-88`); no record exists until a table is read | - | `table.py:276` | `test_table_rules.py` |
| `SCAT-TABLE-ROW` | a row has the declared number of cells and its closing bar | by status | threshold | written form | W | the layout of Markdown text (`table.py:91-155`: unclosed row, wrong cell count) | - | `table.py:276` | `test_table_rules.py` |
| `SCAT-TABLE-TYPE` | a well-formed row's edge-type cell names an edge type | by status | threshold | value in value set | S | `sh:in` over the edge-type verbs and slugs on the edge record's type literal (`graph.py:224`); only well-formed rows become records | L2 | `table.py:290` | `test_table_rules.py` |
| `SCAT-TABLE-LAYERS` | a row's two ends have the layers its edge type joins | by status | threshold | edge ends match declared pair | Q | per edge type, `sh:or` over its admissible (from, to) pairs with `sh:class`, or one `sh:sparql` joining the pair list (`table.py:198-209`, `et.joins`) | L3 | `table.py:294` | `test_table_rules.py` |
| `SCAT-END-NOLINK` | each end of a row is one link | by status | threshold | reference cardinality | S | `sh:nodeKind sh:IRI`, `sh:minCount 1`, `sh:maxCount 1` on `from` and `to`; the text of a cell that is not a link must stay as a literal | L2, L3 | `ends.py:171` | `test_end_rules.py` |
| `SCAT-END-NOPAGE` | each end of a row reaches a page | by status | threshold | reference resolves | S | `sh:class Page` on `from` and `to` | L3, L5 | `ends.py:177` | `test_end_rules.py` |
| `SCAT-END-NOTNODE` | each end of a row reaches a node page, not another page type | by status | threshold | reference resolves | S | `sh:class Node` (or `sh:or` over the four layers) on `from` and `to` | L3 | `ends.py:185` | `test_end_rules.py` |
| `SCAT-LINK-NOTINTABLE` | a node the account links is an end of a row or statement of the same narrative | by status | threshold | completeness: coverage | Q | `sh:sparql`: a body-linked node with no told edge end in the narrative (`ends.py:204-215`) | L3, L5 | `ends.py:196` | `test_end_rules.py` |
| `SCAT-STATEMENT` | each list item under `Statements` is a statement (a path of node links joined by edge-type verbs) | by status | threshold | written form | W | a grammar over text (`statement.py:34`, `statements.parse`); a record exists only when the item parses, so what is flagged is the item that did not | - | `statement.py:14` | `test_statement_rule.py` |
| `SCAT-NARRATIVE-PARTS` | a narrative's statements make one connected part | warning | none | exception | R | connected components of the subgraph of the edges one narrative tells: a path in `sh:sparql` cannot be limited to the edges told by `$this`, and a count of components is not a shape; this is the one rule that needs a registered function (`statement.py:39-40`, `statements.components`) | L3 | `statement.py:47` | `test_statement_rule.py` |

## The rules that are not plain shapes

Eight of 31 (the counts block has the totals).

- **Written form (W), five.** SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT. Each says that the source text is not in the written form. After parsing there is no record of the wrong form to put a shape on. They are not constraints on X_D; they belong with the written form that storage (TS-2, TS-3) decides, as the domain contract records (Open points 1). They are not kinds of DC-10.
- **Configuration or environment (E), two.** SCAT-CAP-CONFIG and SCAT-OLD-SHAPE. Each has variants that are shapes and variants about a file or a directory (a missing or invalid `scat.toml`, a `group/` folder, an index file). One id, so the id is not plain; the shape variants can still be shapes once the id is split in the registry (a call for U3, not made here).
- **Registered function (R), one.** SCAT-NARRATIVE-PARTS: connectivity of the subgraph one narrative tells.

## TS-1 trigger

TS-1 (`docs/trade-studies/ts1-conformance-engine.md`) revisits A (pySHACL alone) "if the port of SCAT's 31 rule ids shows that all but at most two are shapes". By this classification 23 of 31 are plain shapes (16 Core, 7 SPARQL), so 8 are not: the trigger is not met and C (pySHACL plus the declared rule form) stands. Of the 8, only one (SCAT-NARRATIVE-PARTS) needs a registered function; the five written-form rules wait for the storage choice and the two configuration rules turn on splitting their ids, so the declared rule form is certainly needed for the one and for the status-and-tier declaration of all 31, and the rest is decided as storage and the registry are.

## Flags

- **The count is by construction, not yet by run.** What has been run is the `scat:requiredFrom` spike (TS-1, 10 of 10). Each other S or Q is a reading of the code and its tests; the differential test of U4 (R-7) settles it and may move a rule from Q or S to not plain. The loader facts L1 to L5 are the places it is most likely to move.
- **Four plain rules depend on facts about the source text** (L2, L4): SCAT-FM-TYPE, SCAT-TABLE-TYPE, SCAT-END-NOLINK, SCAT-NOEDGES. If the loader loses the fact the rule is not reproducible, and it is W by the test above. The other loader codes (L1, L3, L5) ask for records and references, not text.
- **SCAT-FM-STATUS reads process state** (DC-13): its value set is X_P. The shape is plain but its parameter comes from the process side.
- **Mode- and config-dependent rules** (L1: the three attribution rules, SCAT-CAP, SCAT-MODE-CONFIG): shapes are chosen by the vault's declared configuration, which is a loader fact and a pairing parameter, not a domain constraint.
- **Sense (hard or soft) is not declared by SCAT.** The mapping error = hard, warning = soft is a proposal for U3 and the assembly checks (`RR-55`).
