# The loader facts L1 to L13 (WP5e-U5, scope R-9)

Every one of SCAT's 31 rule ids is a pySHACL shape (Core or SPARQL) over a graph of the records of a vault and of the **facts a loader states** about it. A loader that does not state a fact does not leave the rule silent: the shape that needs it fires wrongly or misses (the classification by run shows both, `classification.md`). So the facts are a contract between a loader and the shapes. This file states the contract: each fact, what it says in the graph, and the rules that need it. `tests/domain/test_loader_facts.py` (WP5e-U6b) runs both loaders against a probe vault for each fact (`tests/domain/data/loader_fact_probes.py` writes them) and fails naming the fact a loader does not state, states differently from the other loader or states other than this document says. It reads the property and class names of the table below, so a fact added or changed here without a probe fails there.

A fact is **raw** where it says a position, a text, a count, the entries of a folder, the entries of a parsed file or the tokens of a statement: the loader tokenises and parses, and no rule's condition is decided there. Four facts also carry a **verdict** (L1, L7, L9, L13), which the four relays of the merged shapes repeat (SCAT-MODE-CONFIG, SCAT-FM-PARSE, SCAT-CAP-CONFIG's invalid-TOML variant, SCAT-OLD-SHAPE's four vault variants); they are marked *verdict*. Parsing YAML or TOML is the loader's work, not a rule's: a shape cannot read a file's text, so a relay is a plain shape over the verdict the loader states (`WP5e-decisions.md`, 18:15).

**Real loader.** The replay of the real loader (`tests/domain/test_real_loader.py`, over `scat_vault_adapter.py`) covers all 31 shapes over L1 to L13, the adapter stating L7 to L13 as it states L1 to L6. L8, L9 and L13 are about files no reader of SCAT states whole (the entries of the vault folder, `scat.toml` as a TOML parser reads it, the old-shape remnants), so the adapter reads them in one function (`vault_files`); L13's old words are SCAT's, from its migration (`scat_tools.ops.migrate`), and none is written in the adapter.

The stand-in loader is `tests/domain/scat_stand_in.py` (`records` for L1 to L6, `records_with_facts` adds L7 to L13; the loader of the real-loader differential is `tests/domain/scat_vault_adapter.py`, WP5e-U6a). Vocabulary: `rec:` is `https://w3id.org/scat/records#`. A node's name carries the vault's namespace when the nodes of several vaults share a graph.

| Fact | What the loader states | Properties and classes | Kind | Rules that need it |
|---|---|---|---|---|
| L1 | the vault's configuration is a record | `rec:Vault`; `rec:attribution` (the mode when usable), `rec:cap_<layer>` (a cap that is an integer of 1 or more), `rec:attributionProblem` (`key-missing`, `bad-value`); every page `rec:vault` it | raw; `attributionProblem` is a *verdict* | SCAT-FM-SHAPE (second variant), SCAT-ATTR-DISALLOWED, SCAT-ATTR, SCAT-ATTR-LINK, SCAT-CAP, SCAT-MODE-CONFIG (the relay of the verdict) |
| L2 | raw values are kept | one `rec:<key>` property for each front matter key; text as a plain literal, a null or blank as `rec:Empty`, any other value as `rec:Structured` (JSON text); for `attributed_to` the mark is the loader's verdict that the value is not a list of text | raw | SCAT-FM-TYPE, SCAT-FM-SHAPE, SCAT-TABLE-TYPE, SCAT-END-NOLINK |
| L3 | table rows and statements are edge records told by their narrative | `rec:Row` (`rec:tableRow` from the page, `rec:n`, `rec:line`, `rec:column`), `rec:WellFormedRow`, cells (`rec:Cell`, `rec:holds`, `rec:cellText`), `rec:tellsNode`, `rec:tells`, `rec:statementName` | raw | SCAT-LINKPAGE, SCAT-NOEDGES, SCAT-TABLE-LAYERS, SCAT-END-NOLINK, SCAT-END-NOPAGE, SCAT-END-NOTNODE, SCAT-LINK-NOTINTABLE |
| L4 | a narrative whose table is malformed is marked | `rec:tableMalformed` | raw | SCAT-NOEDGES |
| L5 | records are keyed by path; a link whose target does not exist is kept; body links and row ends differ | `rec:Page` nodes by path, `rec:named`, `rec:BodyLink` (`rec:bodyLink`, `rec:linkName`, `rec:reaches`, `rec:line`), `rec:AmbiguousName`, `rec:accountLink` | raw | SCAT-NAME, SCAT-ATTR-LINK, SCAT-LINK-DANGLING-BODY, SCAT-LINKPAGE, SCAT-BROADER, SCAT-NOEDGES, SCAT-UNCODED, SCAT-TABLE-LAYERS, SCAT-END-NOPAGE, SCAT-END-NOTNODE, SCAT-LINK-NOTINTABLE |
| L6 | the hierarchy edge: a node's `broader` that reaches one node page of its own type, not itself | `skos:broader` beside the raw `rec:broader` | raw (a derived edge) | SCAT-BROADER, SCAT-CAP |
| L7 | the line a front matter error names | `rec:frontmatterErrorLine` (page to an integer), beside the shipped `rec:frontmatterError` (the parser's reason) | *verdict* of the YAML parser | SCAT-FM-PARSE (the relay: no page may state `rec:frontmatterError`; the line is where the finding is) |
| L8 | the entries of the vault folder, two levels down, hidden names left out | `rec:hasEntry` (vault to text; a folder ends with `/`) | raw | SCAT-CAP-CONFIG (the file `scat.toml` is missing) |
| L9 | `scat.toml` as a TOML parser reads it | `rec:configParse` (`ok` or `invalid`), `rec:configKey` (each top-level key), `rec:capsKind` (the TOML kind of `caps`), `rec:capEntry` (a `rec:layer` and a `rec:value`, typed as TOML typed it: `true` is a boolean, `2.5` a float) | raw; `configParse` is a *verdict* of the TOML parser | SCAT-CAP-CONFIG (`configParse` is the relay for an invalid file; `capsKind` and `capEntry` for `caps` not a table and a bad entry) |
| L10 | the layout of a narrative's table | `rec:tableHeaderLine`, `rec:tableHeaderColumn` (page); `rec:headerCell` (page to a `rec:HeaderCell` with `rec:at` and `rec:cellText`, in order); `rec:separatorCell` (page to a `rec:SeparatorCell`, the cells of the line after the header); `rec:cellCount` and `rec:closed` on every `rec:Row` | raw | SCAT-TABLE-HEADER, SCAT-TABLE-ROW |
| L11 | the items of the `Statements` section as tokens | `rec:StatementItem` (`rec:inPage`, `rec:line`, `rec:linkCount`, `rec:leadText`, `rec:trailText`); its links `rec:ItemLink` (`rec:linkOf`, `rec:pos`, `rec:linkName`, `rec:reaches`); its hops `rec:Hop` (`rec:hopOf`, `rec:fromLink`, `rec:toLink`, `rec:word`, the words between two links) | raw (tokenised) | SCAT-STATEMENT |
| L12 | the statements the grammar accepts, each hop between two occurrences | `rec:Statement` (`rec:inNarrative`, `rec:n`, `rec:line`), `rec:ToldHop` (`rec:inStatement`, `rec:hopFrom`, `rec:hopTo`); the **occurrence node** `urn:occ:<ns><narrative>:<page>` (`rec:Occurrence`, `rec:occurrenceIn` the narrative page, `rec:occurrenceOf` the page): one node for each (narrative, page), so that no hop of another narrative touches it | raw, but a statement is stated only if the grammar accepts it (the verdict of SCAT-STATEMENT's grammar) | SCAT-NARRATIVE-PARTS |
| L13 | the old-shape remnants the vault holds: one `rec:oldShapeRemnant` text (`folder`, `page-type`, `index-file`, `cap-key`) for each kind it holds of the old name of the stakeholder layer | `rec:oldShapeRemnant` (vault to text) | *verdict* of the loader, read from the vault's folders, page types and `scat.toml`; written in plain words in the loader because the stakeholder guard has no exemption for data files, so the shape names none | SCAT-OLD-SHAPE (variants 2 to 5, a relay) |

## By rule

The eight of WP5e (shapes in `packages/scat-tools/ontology/rules.shacl`, proved equal to SCAT's checks by `tests/domain/test_differential.py`):

| Rule | Class by run | Facts |
|---|---|---|
| SCAT-FM-PARSE | relay (one variant) | L7 |
| SCAT-FM-SHAPE | judging shape over today's graph (two variants) | L1, L2 |
| SCAT-OLD-SHAPE | variant 1 judges over today's graph (`rec:timeframe`, L2); variants 2 to 5 are a relay of the loader's verdict (one finding for the vault) | L2, L13 |
| SCAT-CAP-CONFIG | one variant is a relay (invalid TOML), three judge (four variants) | L8, L9 |
| SCAT-TABLE-HEADER | judging over loader facts (three variants, one finding for a table) | L10 |
| SCAT-TABLE-ROW | judging over loader facts (five variants) | L10 |
| SCAT-STATEMENT | judging over loader facts (seven variants, the code's order) | L11 |
| SCAT-NARRATIVE-PARTS | judging over loader facts (one variant; any length of chain, the first statement of the second part is the focus) | L12 |
| SCAT-MODE-CONFIG | relay of a verdict (shipped) | L1 (`rec:attributionProblem`) |

The other 22 judging shapes need L1 to L6, as `docs/domain-rules.md` lists for each rule.

## What a loader must not do

- **Judge a rule's condition.** The loader tokenises (the cells of a row, the items and links of a section, the entries of a folder, a parsed file) and states a parser's verdict where only a parser can; it does not decide that a header's names are wrong, that a verb is not an edge type, that a cap is too small, or that the statements make two parts. The four verdicts it states for the relays (`rec:attributionProblem`, `rec:frontmatterErrorLine` with `rec:frontmatterError`, `rec:configParse`, `rec:oldShapeRemnant`) are the parsers' own or, for L13, a plain reading of the vault's folders, page types and `scat.toml`; L12 states only the statements the grammar accepts, and the shape judges whether they make two parts.
- **Read through SCAT's check functions.** A loader takes its facts from SCAT's loading layer (`read_vault` and the readers it calls) and not from `scat_tools.checks` or `Ctx` (`WP5e-decisions.md`, 19:16; `circularity.md` states what the stand-in still calls).
- **Merge occurrences.** If the two ends of a hop are the page itself rather than the page as one narrative tells it, a path over the hops leaves the narrative and a hop another narrative tells joins two parts of this one. `tests/domain/test_differential.py -k seeded` shows the comparison failing for exactly that loader.

## How the shapes read them (merged form)

- **SCAT-NARRATIVE-PARTS** takes the first statement of the second part as its focus: `?first` is the statement of the narrative with the least `rec:n`, a statement is joined to it if a path of `^rec:hopFrom/rec:hopTo` and `^rec:hopTo/rec:hopFrom` steps, any number of them (`*`), reaches one of its occurrences from one of the first's, and the focus is the earliest statement not joined. No rules, no iteration (`iterate_rules` stays off). Coverage by the probe corpus: chains of 5, 8 and 20 hops, a branching tree, a star, a cycle, a chain with a gap, and a hop told by another narrative.
- **SCAT-TABLE-HEADER** is Core: a header cell qualified by its position (`rec:at`) and its text (case-insensitive) for each of the four names, no cell at a position above three, and a separator cell whose text is dashes with at most a colon at either end.
- **The statement shape** is generated from the TBox's edge types (spellings, the layers a verb joins, its sense) by `docs/rule-form/shapes/gen_statement.py --plain`; `test_differential.py` fails if the text in `rules.shacl` is not what the script writes.
