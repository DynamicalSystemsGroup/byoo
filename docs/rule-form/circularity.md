# The oracle is not the loader: where the stand-in asks SCAT's checks (WP5e R-14, R-18)

The differential test of WP5b (`tests/domain/test_differential.py`) proves that the shapes return what SCAT's check functions return. Its input graph is built by the stand-in loader (`tests/domain/scat_records.py`), and the stand-in asks SCAT's check context (`Ctx`, `scat_tools/checks/ctx.py`) for part of what it states. So the oracle takes part in building the input it is judged on. This record lists every such call, by file and line, and says what the adapter (`tests/domain/scat_vault_adapter.py`) does instead. The adapter reaches a vault only through SCAT's `read_vault`, imports nothing from `scat_tools.checks` and makes no call to `Ctx`; `tests/domain/test_real_loader.py` replays the differential over it, for the 23 shapes over L1 to L6 only for now; WP5e-U6b makes it 31, with L7 to L13 stated by the adapter.

Lines are those of `scat_records.py` and `scat_differential.py` on branch WP5e-U6a, from `3ba27274`. Check them with

```
grep -n "scat_tools.checks\|ctx\." tests/domain/scat_records.py
grep -n "ctx\|Ctx\|is_missing\|PAGE_TYPES" tests/domain/scat_records.py
```

**Count, as found.** The first command prints 14 lines: 2 imports and 12 lines that call `ctx.` (the scope's "13" counts one more). The second prints 35 lines that name the check context or a check helper: the 14, the construction `Ctx(vault, as_done)` (:107), 3 uses of `is_missing` (:98, :141, :189), 1 use of `PAGE_TYPES` (:41), and 16 lines that only carry `ctx` as an argument or parameter (:142, :146, :152, :176, :190, :191, :197, :204, :234, :248, :250, :257, :267, :276, :279, :293). The scope's "19 lines use check helpers" does not match any single count; the table below accounts for all 35.

## 1. The stand-in (`scat_records.py`)

| Line | Call into SCAT's check logic | What it answers | What the adapter does instead |
|---|---|---|---|
| 30 | `from scat_tools.checks.ctx import PAGE_TYPES, Ctx` | the import of the check context and of its page-type list | no import from `scat_tools.checks`; the scan in `test_real_loader.py` (`-k no_oracle_input`) fails on one |
| 31 | `from scat_tools.checks.text import is_missing` | the import of the catalogue's Empty rule | `is_empty` in the adapter, stated again from the fact it carries (L2: absent, null, blank text or an empty list) |
| 41 | `PAGE_TYPES` | which page-type keys of `scat.ttl` become classes of the graph | `PAGE_TYPES` in the adapter, from `scat_tools.tbox.TBOX` (every page type but `index`, the layers first); the T-box is the vocabulary, not a check |
| 98, 141, 189 | `is_missing(v)` | whether a value is stated as no content (`rec:Empty`), whether a link field is empty, whether `broader` is stated | `is_empty(v)` |
| 107 | `Ctx(vault, as_done)` | the construction of the check context for the vault | none; the adapter holds the `Vault` of `read_vault` and the page to judge as done |
| 130, 297 | `ctx.typed(page)` | readable front matter and a `type` that is a Markdown page type: the page gets its class; `broader` is read only of a typed page | `typed(page)`: `page.frontmatter_error is None and page.type_key in PAGE_TYPES` |
| 150, 151 | `ctx.status_of(page)` | the status a status rule reads: the page's own if one of the statuses, `done` for the page judged as done (`rec:judgedStatus`) | `judged_status(page, as_done)`, the statuses from `TBOX.statuses` |
| 153 | `ctx.row_ends(page)` | the (line, column) of every character of the `from` and `to` cells, to mark a body link as a row end | `row_ends(reading)` from the table reading |
| 174 | `ctx.is_narrative(page)` | whether the page is a typed narrative | `is_narrative(page)` |
| 198, 287, 300 | `ctx.vault.by_name` | the pages of a name (the `Vault` that `read_vault` returned, held by the context) | `vault.by_name`, the same data taken from the `Vault` itself |
| 210, 259 | `ctx.reading(page)` | a narrative's table, read by `scat_tools.graph.read_table` on the page's body, for a narrative only | `reading(page)`: the same call of `read_table` on the body, for a narrative only |
| 301 | `ctx.type_key(pages[0])` | the type key of the page `broader` reaches, None when not a Markdown page type | `pages[0].type_key != page.type_key`: the page's own property (equal for a page that is typed) |
| the 16 lines that pass `ctx` along | the context is an argument of `reference`, `resolve`, `link_list`, `table_facts`, `told_names`, `broader_valid` | nothing of their own | the functions take the `Vault`, which is all they read of the context |

## 2. The differential (`scat_differential.py`)

These are not input builders. They are the oracle's side, and the part of the harness that is not the graph.

| Line | Use | Side | In the replay over the adapter |
|---|---|---|---|
| 28, 202 | `checks_run._run(...)`: SCAT's check functions, the oracle | oracle | run first, by `record_oracle` in `test_real_loader.py`, and recorded before any stub of `Ctx` is installed |
| 29, 214 | `NODE_TYPES`: whether a call runs the vault rules (`whole_run`) | oracle's scope of a call | used by `compare` to decide which findings belong to a call, the same rule on every side |
| 30, 147 | `REGISTRY`: rule metadata (ids, tiers, status behaviour) handed to `conform` | output of the shapes, not the input graph | shared: the severity of a shape's finding by status is read from SCAT's registry, as in the oracle. Not an input; named here so it is not a hidden dependency |
| 185 | `scat_records.records(...)`: the stand-in builds the input | input | the replay builds the stand-in's graphs only to compare them with the adapter's (and to keep WP5b's result); the findings over the adapter's graphs are the ones that answer R-14 |

## 3. What the adapter still shares with SCAT

The adapter imports from `scat_tools`: `read_vault` (the loader), and `graph.read_table`, `graph.account_links`, `statements.section_links`, `vault.entry_target`, `vault.link_entries`, `tbox.TBOX`, `tbox.ttl_text`. None is in `scat_tools.checks`; none builds a `Ctx` (the stub test shows it for every vault of the corpus). But the check functions call the same table reader, statement reader and link readers. So **a defect in one of those readers is common to the oracle and to the input of the shapes**, and the differential cannot see it. `read_vault` itself does not read tables or statements: they are read from the page body by `read_table` and `section_links`, which `scat_tools.graph.load` also uses. This is the nearest thing to the "loader" that exists in SCAT for the table facts (L3, L4), and `-k no_oracle_input` keeps it a reader and not a check. A reader of ours, independent of SCAT's, would be a different loader; the scope's OD4 chose SCAT's.

**How "only through `read_vault`" is read (ACE call, `WP5e-decisions.md`, 19:16).** It means that the adapter takes its facts from SCAT's loading layer, which is `read_vault` and the readers it and the loader call for tables, statements, account links and link entries, and never from SCAT's check layer (`scat_tools.checks`, `Ctx`). The shared readers make the differential blind to a defect inside them. That circularity is accepted and stated here; SCAT's own reader tests cover those readers, and they run in the `--full` tier. It is revisited if a later unit replaces a shared reader with byoo's own.

Importing any `scat_tools` module runs `scat_tools/__init__.py`, which imports `scat_tools.checks` (line 43). That is not a use of the check context: importing builds no `Ctx`. The scan therefore does not follow the package's own `__init__`, and the stub test is what shows that no `Ctx` is made.

## 4. The result of the replay

Over the corpus of 2677 calls (1667 vaults, 1690 graphs), the adapter's graph is, triple for triple, the stand-in's: no loader fact is missing, no shape is defective and the stand-in is not defective (`test_real_loader.py` prints the table; its two expected tables are empty). The adapter is a statement of the same questions without the check context, over the same table reader; so the replay shows that nothing in the oracle's *context* was needed to build the input, and it cannot show more than that. What would make the real loader differ from the stand-in (L7 to L12 of the rule classification: raw facts about the front matter's line, folder entries, the TOML as read, the table's layout, the statement tokens) is not asked of the 23 plain shapes compared here; those facts are the subject of `loader-facts.md` and `test_loader_facts.py`, which wait on WP5e-U5 and the ACE's re-scope.
