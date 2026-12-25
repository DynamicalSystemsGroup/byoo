# The eight rules, classified by run (WP5e-U2, scope R-2)

WP5b classed eight of SCAT's 31 rule ids as not plain shapes **by reading**; its review says "none was tried as a shape". This record tries each of the eight, variant by variant, as a shape run by the conformance adapter (`byoo.domain.conform`, pySHACL as it is) over a records graph, and compares what the shape finds with what SCAT's check functions find. The scratch shapes here are this record's; they are not in `packages/scat-tools/ontology/rules.shacl` (WP5e-U5 merged the eight shapes there, see "After the run" at the end), and this run writes nothing under `packages/scat-tools/` or `src/`.

```
uv run python docs/rule-form/classify.py            # runs everything, prints the table, checks this file (exit 0 or 1)
uv run python docs/rule-form/classify.py --update   # rewrites the table and counts below from the run
uv run python docs/rule-form/classify.py --self-test
```

The run takes about a minute (the SCAT side about 10 s; the statement shapes about 3 s a vault).

## Result

Of the 28 variants (ways the code of the eight rules makes a finding): 3 are shapes over **today's** graph (the stand-in loader's), 19 are shapes **only once the loader also states raw facts** (L7 to L13 below), 6 are only a **relay** of a verdict the loader gives, and none is without a shape. By rule id: `SCAT-FM-SHAPE` is plain; `SCAT-TABLE-HEADER`, `SCAT-TABLE-ROW`, `SCAT-STATEMENT` and `SCAT-NARRATIVE-PARTS` are plain once the loader states their facts; `SCAT-FM-PARSE`, `SCAT-CAP-CONFIG` (one variant of four, an invalid TOML file) and `SCAT-OLD-SHAPE` (variants 2 to 5) are a relay: a plain shape over a loader-verdict fact the loader states (L7, `rec:configParse`, L13 `rec:oldShapeRemnant`), the parse or the reading of the vault being the loader's work. So none of the eight needs a rule form of byoo's own, and 4 of them judge over facts the loader states (the fifth of the old five, `SCAT-OLD-SHAPE`, became a relay in the WP5e-U5 review). The reading of WP5b ("written form: no record to put a shape on") held for the parser's rejections (front matter, TOML) and not for the table, the statements and the connected parts, once the loader tells their layout and tokens as records.

*Correction of the first version of this record.* It classed `SCAT-NARRATIVE-PARTS` as N (no shape). The review showed a plain SHACL-SPARQL shape that equals SCAT, once the loader states each end of a hop as the occurrence of a page in the narrative that tells it (L12): a property path over the hops cannot then leave the narrative. The first version tried the path only over the pages themselves (`parts_global.shacl`, kept below as the failing attempt), and wrote that the path cannot be limited to one record's hops; that holds for pages and not for occurrences.

## How a variant is tried

- **Variants** (`variants.py`): one row for each way the code makes a finding, with the line that holds the rule id and the line that decides the variant (the script fails if either has moved).
- **Probes** (`scat_side.py`): SCAT's own clean vault (`tests/checks/helpers.py:base()`, no message from any rule) with one thing changed per probe vault: 65 vaults, by-status rules at `draft` (a warning) and at `done` (an error). A variant's probes are in `classify.py` (`PROBES`); the clean vault is run for every variant, and the clean `Statements` vault for the statement rules.
- **The oracle**: SCAT's `check_vault`, the findings of the eight ids, as (rule, file, where, severity, line, column), counted with the `repeat` of each problem.
- **The graph**: `today` is the graph `tests/domain/scat_stand_in.py` builds (the loader that exists, unchanged). `facts` is that graph plus the facts below, built in `scat_side.py` from SCAT's reader, not from its check logic.
- **The shapes** (`shapes/*.shacl`, scratch): run by `conform()`, each shape names the variants it tries (`x:variant`). A trial is a shape file over a graph; its outcome is *equal* only if, on every probe of the variant and on the clean vault, the findings are the same set **and the same number**. Outcomes are in the table: *equal*, or what is missed, added, or differently placed.
- **Class**, from the trials: **S** or **Q**: a shape over today's graph equals SCAT (SHACL Core, or SHACL-SPARQL when a `sh:sparql` is in it). **S+F**, **Q+F**: equal only over the graph with facts. **V**: a *relay*: the only shape that equals SCAT is a plain shape over a loader-verdict fact the loader states; it says the loader reported no problem, the parse is the loader's work and the shape judges nothing of it. **N**: no shape equals SCAT. A relay is marked `x:relay true` in its file.
- **Judged by the shape** (`judged` of `total`): of the conditions the code tests to make the finding, how many the shape judges. It is read from the code at the cited line; the script fails if a class V or N has a shape that is said to judge, or the reverse.

## The facts a loader must state (proposed; U5 numbers and tests them in `loader-facts.md`)

L1 to L6 are `docs/domain-rules.md`'s. The eight need six more. Each is raw (a position, a text, a count, the entries of a folder or of a parsed file, the tokens of a statement), except where the table says a parser's verdict.

| Code | Fact | Needed by | Kind |
|---|---|---|---|
| L7 | the line a front matter error names (`rec:frontmatterErrorLine`; `rec:frontmatterError` is today's) | SCAT-FM-PARSE | the parser's output |
| L8 | the entries of the vault folder, two levels down (`rec:hasEntry`, a folder ends with `/`) | SCAT-CAP-CONFIG (file missing) | raw |
| L9 | `scat.toml` as a parser reads it: `rec:configParse` (`ok` or `invalid`), its top-level keys, the kind of `caps`, each entry of `caps` with its TOML type | SCAT-CAP-CONFIG (invalid TOML, not a table, a bad entry) | raw, but `configParse` is the TOML parser's verdict |
| L10 | the table's layout: the header cells in order, the cells of the line after the header, the header's line and column, the cell count and closing bar of every row | SCAT-TABLE-HEADER, SCAT-TABLE-ROW | raw |
| L11 | the items of the `Statements` section: line, count of links, text before the first and after the last, each link's name and what it reaches, each hop's words between two links | SCAT-STATEMENT | raw (tokenised) |
| L12 | the statements the grammar accepts, each hop between two **occurrences**: a node for a page as one narrative tells it (`urn:scat:occ:<narrative path>\|<page>`), with `rec:occurrenceIn` the narrative and `rec:occurrenceOf` the page; `rec:hopFrom` and `rec:hopTo` name occurrences | SCAT-NARRATIVE-PARTS | raw (the occurrence is a page as one narrative tells it), but it carries SCAT-STATEMENT's verdict: a statement is only counted if the grammar accepts it |
| L13 | the old-shape remnants the vault holds, one `rec:oldShapeRemnant` text for each of `folder`, `page-type`, `index-file`, `cap-key` (added after the run, WP5e-U5 review: the shape may not write the old words) | SCAT-OLD-SHAPE (variants 2 to 5) | the loader's verdict, repeated by a relay |

Of the facts, four are the verdicts of a loader (a parser's, or for L13 a plain reading of the vault), which the relays repeat (and are the only things the rules behind them can be stated from): L7 (the line a YAML error names, with `rec:frontmatterError` as shipped: SCAT-FM-PARSE), L9 `rec:configParse` (SCAT-CAP-CONFIG, invalid TOML), L13 `rec:oldShapeRemnant` (SCAT-OLD-SHAPE, variants 2 to 5; added by the amendment at the end of this file) and, already shipped in L1, `rec:attributionProblem` (SCAT-MODE-CONFIG, a relay in `rules.shacl`). The list U5 builds, with the rules that need each:

| Fact | SCAT-FM-PARSE | SCAT-FM-SHAPE | SCAT-OLD-SHAPE | SCAT-CAP-CONFIG | SCAT-TABLE-HEADER | SCAT-TABLE-ROW | SCAT-STATEMENT | SCAT-NARRATIVE-PARTS | SCAT-MODE-CONFIG |
|---|---|---|---|---|---|---|---|---|---|
| L1, L2 (shipped) | | yes (see the note below) | | | | | | | `rec:attributionProblem` (relay) |
| L7 | yes (relay) | | | | | | | | |
| L8 | | | | yes | | | | | |
| L9 | | | | yes (`configParse`: relay) | | | | | |
| L13 | | | yes (relay) | | | | | | |
| L10 | | | | | yes | yes | | | |
| L11 | | | | | | | yes | | |
| L12 | | | | | | | | yes | |

*Note on L2.* The loader marks a value `rec:Structured` only for a field whose value is not text; for the link-list field (`attributed_to`) that mark rests on the loader's own verdict (`link_entries(...) is None`: the value is not a list of text). `SCAT-FM-SHAPE`'s second variant reads it as a plain datatype test, which hides that verdict one step into the loader; the shape judges the mode (L1) and the mark, the loader decides the mark.

Today's graph lacks all six. A shape that reads a fact today's graph does not state does not stay silent: the cap-config shape for a missing file fires on every vault (a vault with no entry facts has no `scat.toml`), the raw table-row shape fires on every row (11 findings SCAT does not make over the probes of one variant). So each "over today's graph" cell below is a run, not an assumption.

## The table (generated)

<!-- table:begin -->
| Variant | What | Code | Over today's graph | Over the graph with facts | Class | Judged by the shape | Facts |
|---|---|---|---|---|---|---|---|
| `SCAT-FM-PARSE/1` | front matter does not parse (closing line missing, YAML error, not a mapping) | `vault.py:204` | fm_parse: same files and severities, a different place (1 not found, 1 elsewhere) | fm_parse: equal | **V** | 0 of 1 | L7 |
| `SCAT-FM-SHAPE/1` | a one-line field (type, status, title, description, claim_type, kind) is not text | `frontmatter.py:291` | fm_shape: equal | fm_shape: equal | **S** | 2 of 2 | - |
| `SCAT-FM-SHAPE/2` | the link-list field (attributed_to) is not a list of text, in a mode that allows it | `frontmatter.py:325` | fm_shape: equal | fm_shape: equal | **S** | 3 of 3 | - |
| `SCAT-OLD-SHAPE/1` | a narrative has the old key timeframe | `frontmatter.py:223` | old_shape: equal | old_shape: equal | **S** | 1 of 1 | - |
| `SCAT-OLD-SHAPE/2` | a page has type group | `vaultwide.py:141` | old_shape: misses findings (2 missed) | old_shape: equal | **V** | 0 of 1 | L13 |
| `SCAT-OLD-SHAPE/3` | the vault has a folder group/ | `vaultwide.py:139` | old_shape: misses findings (1 missed) | old_shape: equal | **V** | 0 of 1 | L13 |
| `SCAT-OLD-SHAPE/4` | the vault has the index file index/group.base | `vaultwide.py:143` | old_shape: misses findings (1 missed) | old_shape: equal | **V** | 0 of 1 | L13 |
| `SCAT-OLD-SHAPE/5` | scat.toml has the key stakeholder_group_cap | `vaultwide.py:145` | old_shape: misses findings (1 missed) | old_shape: equal | **V** | 0 of 1 | L13 |
| `SCAT-CAP-CONFIG/1` | scat.toml is missing | `vault.py:348` | cap_config: findings SCAT does not make (1 added) | cap_config: equal | **Q+F** | 1 of 1 | L8 |
| `SCAT-CAP-CONFIG/2` | scat.toml is not valid TOML | `vault.py:352` | cap_config: findings SCAT does not make (1 added) | cap_config: equal | **V** | 0 of 1 | L9 |
| `SCAT-CAP-CONFIG/3` | caps is not a table | `vault.py:374` | cap_config: findings SCAT does not make (1 added) | cap_config: equal | **S+F** | 1 of 1 | L9 |
| `SCAT-CAP-CONFIG/4` | a cap is not an integer of 1 or more | `vault.py:384` | cap_config: misses some and adds some (3 missed, 1 added) | cap_config: equal | **Q+F** | 2 of 2 | L9 |
| `SCAT-TABLE-HEADER/1` | the header has the wrong names | `graph.py:334` | table: misses findings (2 missed) | table: equal | **Q+F** | 1 of 1 | L10 |
| `SCAT-TABLE-HEADER/2` | the header has the right names in the wrong order | `graph.py:334` | table: misses findings (2 missed) | table: equal | **Q+F** | 1 of 1 | L10 |
| `SCAT-TABLE-HEADER/3` | no separator row follows the header (alone, or a row follows, or the line is not a separator) | `graph.py:335` | table: misses findings (6 missed) | table: equal | **Q+F** | 1 of 1 | L10 |
| `SCAT-TABLE-ROW/1` | a row of four cells does not end with a bar (unclosed) | `graph.py:241` | table: findings SCAT does not make (11 added); table_row_relay: equal | table: equal; table_row_relay: equal | **S+F** | 2 of 2 | L10 |
| `SCAT-TABLE-ROW/2` | a row has more than four cells (extra-cells) | `graph.py:239` | table: findings SCAT does not make (11 added); table_row_relay: equal | table: equal; table_row_relay: equal | **S+F** | 2 of 2 | L10 |
| `SCAT-TABLE-ROW/3` | a closed row has three cells (missing-note) | `graph.py:243` | table: findings SCAT does not make (11 added); table_row_relay: equal | table: equal; table_row_relay: equal | **S+F** | 2 of 2 | L10 |
| `SCAT-TABLE-ROW/4` | an unclosed row has three cells (missing-note-unclosed) | `graph.py:243` | table: findings SCAT does not make (11 added); table_row_relay: equal | table: equal; table_row_relay: equal | **S+F** | 2 of 2 | L10 |
| `SCAT-TABLE-ROW/5` | a row has fewer than three cells (too-few) | `graph.py:245` | table: findings SCAT does not make (11 added); table_row_relay: equal | table: equal; table_row_relay: equal | **S+F** | 2 of 2 | L10 |
| `SCAT-STATEMENT/1` | an item names fewer than two links | `statements.py:259` | statement: misses findings (2 missed) | statement: equal | **Q+F** | 1 of 1 | L11 |
| `SCAT-STATEMENT/2` | an item has text before its first link or after its last | `statements.py:264` | statement: misses findings (1 missed) | statement: equal | **Q+F** | 1 of 1 | L11 |
| `SCAT-STATEMENT/3` | a link of the item is not exactly one node page | `statements.py:274` | statement: misses findings (4 missed) | statement: equal | **Q+F** | 1 of 1 | L11 |
| `SCAT-STATEMENT/4` | the words between two links are not an edge type's verb | `statements.py:283` | statement: misses findings (1 missed) | statement: equal | **Q+F** | 1 of 1 | L11 |
| `SCAT-STATEMENT/5` | a hop joins node types its verb does not join (a layer jump among them) | `statements.py:294` | statement: misses findings (2 missed) | statement: equal | **Q+F** | 1 of 1 | L11 |
| `SCAT-STATEMENT/6` | a hop joins a page to itself | `statements.py:306` | statement: misses findings (1 missed) | statement: equal | **Q+F** | 1 of 1 | L11 |
| `SCAT-STATEMENT/7` | one statement tells a pair both in favour and against | `statements.py:317` | statement: misses findings (1 missed) | statement: equal | **Q+F** | 1 of 1 | L11 |
| `SCAT-NARRATIVE-PARTS/1` | the statements of a narrative make more than one connected part | `statement.py:39` | parts_bounded: misses findings (4 missed); parts_global: misses findings (4 missed); parts_rules: misses findings (4 missed); parts_scoped: misses findings (4 missed) | parts_bounded: findings SCAT does not make (2 added); parts_global: misses findings (2 missed); parts_rules: findings SCAT does not make (2 added); parts_scoped: equal | **Q+F** | 1 of 1 | L12 |

| Rule | Variants | Classes | Verdict |
|---|---|---|---|
| `SCAT-CAP-CONFIG` | 4 | Q+F, V, S+F, Q+F | relay of a loader verdict |
| `SCAT-FM-PARSE` | 1 | V | relay of a loader verdict |
| `SCAT-FM-SHAPE` | 2 | S, S | plain |
| `SCAT-NARRATIVE-PARTS` | 1 | Q+F | plain with new facts |
| `SCAT-OLD-SHAPE` | 5 | S, V, V, V, V | relay of a loader verdict |
| `SCAT-STATEMENT` | 7 | Q+F, Q+F, Q+F, Q+F, Q+F, Q+F, Q+F | plain with new facts |
| `SCAT-TABLE-HEADER` | 3 | Q+F, Q+F, Q+F | plain with new facts |
| `SCAT-TABLE-ROW` | 5 | S+F, S+F, S+F, S+F, S+F | plain with new facts |
<!-- table:end -->

## Counts (generated)

<!-- counts:begin -->
```
variants: 28 of 8 rule ids
variant class: S 3, Q 0, S+F 6, Q+F 13, V 6, N 0
plain over today's graph: 3
plain only with new loader facts: 19
relay (a plain shape over a loader-verdict fact the loader states): 6
no shape equals SCAT: 0
conditions a shape judges: 31 of 37
rule ids plain: 1
rule ids plain only with new facts: 4
rule ids with a relay variant: 3
ids with a relay variant: SCAT-CAP-CONFIG, SCAT-FM-PARSE, SCAT-OLD-SHAPE
SHACL-AF rules with iterate_rules (not the adapter's call), SCAT-NARRATIVE-PARTS: equal on 9 of 9 probes; without iteration: 7 of 9
```
<!-- counts:end -->

## The eight, one by one

### SCAT-FM-PARSE (`frontmatter.py:43`) : V

*What exceeds a plain shape.* The finding is that a file's front matter did not parse; the parse is YAML, which a shape cannot read. A page whose front matter did not parse carries `rec:frontmatterError` (the parser's reason), so a shape exists: `fm_parse.shacl`, `sh:maxCount 0` on that property. *Run.* On `fm-parse` (a YAML error with a line, a missing closing line, a non-mapping) over today's graph the shape finds the three files but not where: SCAT names the line the parser gave (`line 3` for the YAML error) and today's graph does not state it. With L7 it is equal. *Class V*: the shape says "no page reported a parse problem"; it judges nothing (0 of 1). *Fact*: L7. A relay is a plain shape over a loader-verdict fact the loader states; it is the same kind as `SCAT-MODE-CONFIG`'s shipped shape (flagged below).

### SCAT-FM-SHAPE (`frontmatter.py:315`, `:370`) : S, S

*What looked beyond a shape.* "A list of one and a text are one value in a graph, but SCAT flags the first." The loader keeps the raw value of a field (L2): text as a plain literal, any other value as a `rec:Structured` literal, so "not text" is a datatype test. *Run.* `fm_shape.shacl`, two shape groups, equal over **today's graph** on `fm-shape-1` (a list of one for `title`, a number for `status`, a mapping for `description`, a list for `type`) and on `fm-shape-2` (`attributed_to` as a string, as `[[ada]]` unquoted, as a list holding a number). In `disallowed` mode (`fm-shape-2-off`) neither finds anything, as SCAT does not: the mode is the vault's (L1), read by the path `rec:vault / rec:attribution`. *Class S*, Core only, 5 of 5 conditions judged. No new fact. The mark `rec:Structured` on `attributed_to` is the loader's verdict (see the note on L2 above). The reading by WP5b (class W) was wrong.

### SCAT-OLD-SHAPE (`frontmatter.py:248`, `vaultwide.py:160`) : S, V, V, V, V

*What exceeds a plain shape.* Two functions emit the one id; four of five variants are not about a page but about the vault, and the code joins what it found into **one** finding for the vault (one id, one file `scat.toml`, one place). Variant 1: `timeframe` on a narrative is Core over today's graph (raw keys are properties). Variants 2 to 5 (a page of the old type, the old folder, the old index file, the old cap key of `scat.toml`) are the state of folders, page types and a parsed file. The first run (WP5e-U2) tried a SPARQL union over the page types and the entries and keys of L8 and L9 (Q, Q+F, Q+F, Q+F); in the merged form that union wrote the old words into `rules.shacl`, which the stakeholder guard has no exemption for, so the review moved the verdict to the loader (L13, `rec:oldShapeRemnant`, one text for each kind of remnant, read from the vault's folders, page types and `scat.toml`) and the shape is a relay: `sh:maxCount 0` on that property, one finding for the vault whatever it holds (`old_shape.shacl`, probe `old-all` finds one). *Class*: S, V, V, V, V; the relay judges 0 of 1 conditions for each of the four. *Fact*: L13 (L8 and L9 remain for SCAT-CAP-CONFIG).
### SCAT-CAP-CONFIG (`vaultwide.py:98`) : Q+F, V, S+F, Q+F

*What exceeds a plain shape.* The file's state. Four variants: the file is missing (the vault's entries, L8: Q+F, over today's graph the shape fires on every vault); it is not valid TOML (a parser's rejection: **V**, a relay of `rec:configParse`, L9; a shape cannot parse the file, and with the parse failed there is nothing raw to read); `caps` is not a table (the kind of the value, L9: S+F); an entry is not an integer of 1 or more (each entry as written with its TOML type: `true` is a boolean, `2.5` a float, `0` and `"3"` fail, one result for each bad layer, with the layer as the result's path: Q+F). On `cap-4` (four bad entries) SCAT gives four findings and the shape four. Today's graph states the usable caps (`rec:cap_<layer>`) and nothing of the unusable ones (L1 is itself judged: an entry the loader drops is a verdict). *Class*: one variant (an invalid TOML file) is a relay, a plain shape over `rec:configParse`; the other three judge. *Facts*: L8, L9.

### SCAT-TABLE-HEADER (`table.py:276`) : Q+F, Q+F, Q+F

*What exceeds a plain shape.* Nothing in the rule: the layout of the header is text. Over today's graph there is no header record (the loader marks a malformed table and says nothing else), so the shape is blind (2 findings missed on the names probe at both statuses). With L10 (the header cells in order, and the cells of the line after the header) one shape states the three variants: a header cell at each of the four places equal to its name (any case), no fifth cell, a separator cell for each cell of the line after the header, each made of dashes and at most a colon at either end. One finding for a table, as SCAT keeps one problem for the header: `header-both` (wrong names and a bad separator) is one finding in SCAT and one in the shape. By status as the other table rules. *Class* Q+F, 3 of 3 conditions judged. *Fact*: L10.

### SCAT-TABLE-ROW (`table.py:276`) : S+F ×5

*What exceeds a plain shape.* Over today's graph a shape **exists and is equal**: the loader marks a row that has four cells and a closing bar as `rec:WellFormedRow`, and `table_row_relay.shacl` says every row is so marked (all five variants, both statuses). It is a relay: the loader judged the row, the shape repeats it (0 of 2 conditions judged), as `SCAT-MODE-CONFIG` does. With L10 (the cell count and closing bar of each row) `table.shacl` judges both conditions (a closing bar; four cells) and is equal too (S+F, 2 of 2). The class takes the shape that judges. The cut of the line into cells (bars, escapes, `[[ ]]`) stays the loader's. *Fact*: L10.

### SCAT-STATEMENT (`statement.py:14`) : Q+F ×7

*What exceeds a plain shape.* A grammar over text, and the cascade the code applies to an item: an item is tested for its count of links, its outer text, its links, and only then each hop for its verb, its two node types and its two pages, and a pair told both ways last. With L11 (the tokens of an item as records) the seven conditions are each a SPARQL pattern (`statement.shacl`, produced from the TBox's edge types by `shapes/gen_statement.py`, one constraint for each severity) and the cascade is a `FILTER NOT EXISTS`. *Run.* Equal on every probe of every variant (both statuses for the first and the third), including the **number** of findings: an item with two names that are no node page gives two findings in SCAT, and two in the shape (`stmt-not-node-two`). *Findings about the engine*: a SHACL-SPARQL constraint may not contain `VALUES` (pySHACL refuses the shape), so the verbs, their node types and their sense are written as `IN` lists; the query is 14 KB and pySHACL parses it for each focus node, which is about 3 s a vault (U5's corpus replay will meet it). Over today's graph the shape is blind (it has no item to see). *Class* Q+F, 1 of 1 conditions judged for each variant. *Fact*: L11. The loader tokenises the section (items, links, words); it does not judge a word, a layer or a pair.

### SCAT-NARRATIVE-PARTS (`statement.py:47`) : Q+F

*What exceeds a plain shape.* The number of connected parts of the subgraph that **one** narrative tells: a closure over the hops of one record. Four shapes were tried (`shapes/parts_*.shacl`). `parts_global.shacl` walks a property path over the **pages** the hops join: a path takes a predicate, not a filter, so on `parts-cross` (two parts of one narrative joined by a hop another narrative tells) it finds nothing where SCAT finds one. `parts_bounded.shacl` writes the chain of hops out, up to three: no recursion, so on `parts-chain` (one part joined through five hops) it finds a finding SCAT does not make. `parts_scoped.shacl` walks the same path over the **occurrences** of L12, a node for a page as one narrative tells it: no hop of another narrative touches those nodes, so the path stays in the narrative, and the shape is plain SHACL-SPARQL (`FILTER NOT EXISTS { ?x (^rec:hopFrom/rec:hopTo|^rec:hopTo/rec:hopFrom)* ?y }`). *Runs.* `parts_scoped` is equal to SCAT on all eight probes of the variant and the clean vault: two parts, one part, another narrative's hop joining two parts, a chain of five written out of order, three parts, a chain of seven written in reverse, a chain of five plus another narrative's hop, and two narratives each of one part over the same pages. Over today's graph there are no hops and the shape is blind. The place SCAT names (the line of the second part's first statement) is not stated by the shape, so the comparison is made without it (flag 4). *Class Q+F*, 1 of 1 conditions judged. *Fact*: L12 (occurrences). *Second route.* With **SHACL-AF rules** (a closure the rules write into the data, then a shape over it: `parts_rules.shacl`) and the engine's `iterate_rules=True` the findings equal SCAT's on all 9 probes (7 of 9 without the iteration: the chains fail). That route is not a plain shape (rules write triples into the data graph) and the adapter's call does not pass `iterate_rules`; it is kept as the second route, not the class.

## The TS-1 position, restated

TS-1 revisited "pySHACL alone" if all but at most two of the 31 rule ids are shapes. By run the 31 ids split as follows. **23 judge over today's graph**: 22 of WP5b's 23 shapes, and `SCAT-FM-SHAPE`. **4 judge once the loader states facts**: `SCAT-TABLE-HEADER`, `SCAT-TABLE-ROW`, `SCAT-STATEMENT`, `SCAT-NARRATIVE-PARTS`. **4 are relays** (23 + 4 + 4 = 31), each a plain shape over a loader-verdict fact the loader states: `SCAT-MODE-CONFIG` (`rec:attributionProblem`, shipped, in the 23 of WP5b), `SCAT-FM-PARSE` (L7, the line of the YAML error), `SCAT-CAP-CONFIG`'s parse variant (L9, `rec:configParse`; its other three variants judge) and `SCAT-OLD-SHAPE`'s variants 2 to 5 (L13, `rec:oldShapeRemnant`; its first variant judges). **TS-1 is closed as A** (WP5e-decisions, 18:15): a relay is a plain shape over a loader-stated fact, parsing YAML or TOML is the loader's work and not a rule's, so every rule is a pySHACL shape (Core or SPARQL) over the graph plus the loader's facts, and no rule form of byoo's own is built. The run's part in that is which ids are relays and which facts they read; the call that a relay is a shape was the ACE's.

The 22 variants that are not relays cost the loader new fact families (L8 to L12), and of those the loader decides, besides tokenising, only the accepted statements; the verdicts it states (`configParse`, the line of a front matter error, the remnants of the old shape) are the relays' facts. The share of conditions a shape judges is in the counts. The share of *detection* that moved into the loader is larger than that count says, as the loader does the tokenising (the cells of a row, the items and links of a section, the parsed TOML, the entries of a folder); none of it is judged there.

## Flagged, not fixed

1. **`SCAT-MODE-CONFIG` is a relay.** Its shipped shape (`rules.shacl`, `:ModeConfig`) is `sh:not [ sh:property [ sh:path rec:attributionProblem ; sh:minCount 1 ] ]`: the loader's code of the problem (`key-missing`, `bad-value`) is the finding, as for SCAT-FM-PARSE here. By this record's test it is class V, so the 23 shapes of WP5b include one relay (22 judging shapes and one relay). It is not changed here; the shapes file is not this unit's.
2. **L1 hides a verdict** (and L2, for the link-list field: see the note on L2): `rec:cap_<layer>` states only the usable entries. SCAT-CAP and the cap-config shape for a bad entry need the entries as written (L9).
3. **Probes are not the corpus.** Each variant is run on one to six vaults with one defect each, at both statuses where the severity depends on it. The replay over the 2677 recorded calls, with multiplicity, is U5's (R-7). Two probes that would add: a name that several pages have (ambiguous) for SCAT-STATEMENT, and a fenced or escaped bar in a row.
4. **The line of SCAT-NARRATIVE-PARTS** is not compared (see above); the statement of its place (a fact the loader would state, or a shape over the statements' lines) is left to U5.
5. **Per-focus parse cost** of the statement shape (about 3 s a vault) is pySHACL 0.40.2's, for U5.
6. **Sites in `vault.py`.** For SCAT-FM-PARSE and SCAT-CAP-CONFIG the variant's site is the line of the loader that reads the file (`vault.py`), because the check function only relays what the loader read; the emitting line in `checks/` holds the id. Both are checked for the moved line.

## After the run: the eight as merged (WP5e-U5)

U5 merged a shape for each variant into `packages/scat-tools/ontology/rules.shacl` and proved them equal to SCAT's checks, with multiplicity, by `tests/domain/test_differential.py` (the recorded corpus in the `--full` tier, a generated probe corpus in the fast tier). The scratch shapes here are the record of the run; the merged ones differ from them in three places, each for a reason found by running them over the corpus:

1. **SCAT-NARRATIVE-PARTS** takes the first statement of the second part as its focus node (a `rec:Statement`), not the narrative: the differential compares the line SCAT names (the first statement written that no chain of hops joins to the first statement of the narrative), so the shape has to say which statement. `parts_scoped.shacl` found the narrative; the merged shape finds the statement, over the same occurrence nodes (L12, `urn:occ:<narrative>:<page>`). Chains of 5, 8 and 20 hops, a branching tree, a gap, a cycle and hops told by another narrative are covered by the probe corpus.
2. **SCAT-TABLE-HEADER** is SHACL Core in the merged form, not SHACL-SPARQL: over the whole corpus the SPARQL form (`table.shacl`) cost about seven times the other eight rules together (pySHACL parses and evaluates the query for each page with a table, once for each severity); the Core form reads the same facts (L10, now with `rec:headerCell` and `rec:separatorCell` from the page to its cells) and is equal. The class in the table above is the scratch shape's.
3. **The occurrence node's name** is `urn:occ:<ns><narrative>:<page>` (percent-encoded paths; `<ns>` keeps the vaults of one graph apart), where the scratch graph used `urn:scat:occ:<narrative>|<page>`.

### Amendment (WP5e-U5 review): SCAT-OLD-SHAPE's four vault variants are a relay

The merged shape of variants 2 to 5 first read L8 and L9 and the page types with the old words spelled in `rules.shacl` from parts. That hid the words from the stakeholder guard (`tests/test_stakeholder_guard_data_files.py`, which reuses SCAT's patterns and has no exemption mechanism; SCAT's own guard excuses whole files by name, and `rules.shacl` is not one of the files it scans) and is not accepted. The loader now states the verdict as L13 (`rec:oldShapeRemnant`, one text for each kind), written in plain words in `tests/domain/scat_stand_in.py`; the shape is `sh:maxCount 0` on that property, and one finding results for a vault whatever it holds. L8 and L9 remain for SCAT-CAP-CONFIG. The classification source follows: `shapes/old_shape.shacl` holds the relay as the shape that tries variants 2 to 5 (marked `x:relay`), `variants.py` declares them 0 of 1 judged with fact L13, `scat_side.py` states L13 in its facts graph, and the table and counts above are regenerated from that run. The split of the 31 ids is 23 judging over today's graph, 4 judging once the loader states facts (SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT, SCAT-NARRATIVE-PARTS) and 4 relays (SCAT-MODE-CONFIG, SCAT-FM-PARSE, SCAT-CAP-CONFIG's parse variant, SCAT-OLD-SHAPE's variants 2 to 5).
