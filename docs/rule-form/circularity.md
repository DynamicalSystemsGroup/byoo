# The oracle is not the loader: where the stand-in asks SCAT's checks (WP5e R-14, R-18)

The differential test of WP5b (`tests/domain/test_differential.py`) proves that the shapes return what SCAT's check functions return. Its input graph is built by the stand-in loader (`tests/domain/scat_stand_in.py`), and the stand-in asks SCAT's check context (`Ctx`, `scat_tools/checks/ctx.py`) for part of what it states. So the oracle takes part in building the input it is judged on. This record lists every such call, by file and line, and says what the adapter (`tests/domain/scat_vault_adapter.py`) does instead. The adapter reaches a vault through SCAT's `read_vault` and the readers of SCAT's loading layer, imports nothing from `scat_tools.checks` and makes no call to `Ctx`; `tests/domain/test_real_loader.py` replays the differential over it, for all 31 shapes over the loader facts L1 to L13 (WP5e-U6b: the adapter states L7 to L13 as it states L1 to L6).

Lines are those of `scat_records.py` (the file is now `scat_stand_in.py`) and `scat_differential.py` on branch WP5e-U6a, from `3ba27274`. Check them with

```
grep -n "scat_tools.checks\|ctx\." tests/domain/scat_records.py
grep -n "ctx\|Ctx\|is_missing\|PAGE_TYPES" tests/domain/scat_records.py
```

**Count, as found.** The first command prints 14 lines: 2 imports and 12 lines that call `ctx.` (the scope's "13" counts one more). The second prints 35 lines that name the check context or a check helper: the 14, the construction `Ctx(vault, as_done)` (:107), 3 uses of `is_missing` (:98, :141, :189), 1 use of `PAGE_TYPES` (:41), and 16 lines that only carry `ctx` as an argument or parameter (:142, :146, :152, :176, :190, :191, :197, :204, :234, :248, :250, :257, :267, :276, :279, :293). The scope's "19 lines use check helpers" does not match any single count; the table below accounts for all 35.

## 1. The stand-in (`scat_stand_in.py`)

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

### The facts L7 to L13 of the stand-in (appended by WP5e-U5, `scat_stand_in.py`)

The stand-in's `loader_facts` builds `Ctx(vault, as_done)` (:532) and passes it to the builders of L10 to L12. What each asks of it, and what the adapter does instead:

| Line | Call into SCAT's check logic | What it answers | What the adapter does instead |
|---|---|---|---|
| 391 to 395 (L10) | `ctx.vault.pages`, `ctx.reading(page)` | the pages; a narrative's table as `read_table` reads it | `vault.pages`; `reading(page)` of the adapter (L5 above) |
| 424 to 428, 458 (L11) | `ctx.vault.pages`, `ctx.reading(page)`, `resolve(ctx, ...)` | the same; what a name reaches | the same, `resolve(vault, ...)` |
| 468 to 485 (L12) | `ctx.vault.by_name`, `ctx.type_key(page)`, `NODE_TYPES` (imported from `scat_tools.checks.ctx`) | which pages a name reaches; the type of a page when it is a Markdown page type; the four layers | `vault.by_name`; `page.type_key` when it is in `PAGE_TYPES`; `NODE_TYPES = TBOX.layers` (the T-box's four layers) |
| L7, L8, L9, L13 (`front_matter_facts`, `folder_facts`, `config_facts`, `old_shape_facts`) | none: these builders read `vault.pages`, `vault.root` and the files | the line a front matter error names, the folder's entries, `scat.toml` as TOML parsed it, the old-shape remnants | the same facts from `vault_files` (below) and `read_vault`'s pages and configuration |

## 2. The differential (`scat_differential.py`)

These are not input builders. They are the oracle's side, and the part of the harness that is not the graph.

| Line | Use | Side | In the replay over the adapter |
|---|---|---|---|
| 28, 202 | `checks_run._run(...)`: SCAT's check functions, the oracle | oracle | run first, by `record_oracle` in `test_real_loader.py`, and recorded before any stub of `Ctx` is installed |
| 29, 214 | `NODE_TYPES`: whether a call runs the vault rules (`whole_run`) | oracle's scope of a call | used by `compare` to decide which findings belong to a call, the same rule on every side |
| 30, 147 | `REGISTRY`: rule metadata (ids, tiers, status behaviour) handed to `conform` | output of the shapes, not the input graph | shared: the severity of a shape's finding by status is read from SCAT's registry, as in the oracle. Not an input; named here so it is not a hidden dependency |
| 185 | `scat_stand_in.records(...)`: the stand-in builds the input | input | the replay builds the stand-in's graphs only to compare them with the adapter's (and to keep WP5b's result); the findings over the adapter's graphs are the ones that answer R-14 |

## 3. What the adapter still shares with SCAT

The adapter imports from `scat_tools`: `read_vault` (the loader), and `graph.read_table`, `graph.account_links`, `graph._cells` (the cells of a line: the separator row, L10), `statements` (`section_links`, and for L11 and L12 `section`, `parse`, `link_target` and the item and link patterns), `vault.entry_target`, `vault.link_entries`, `vault.blank_code`, `tbox.TBOX`, `tbox.ttl_text`, and `OLD`, `OLD_CAP_KEY` and `INDEX` of `ops.migrate` (the words of L13, below). None is in `scat_tools.checks`; none builds a `Ctx` (the stub test shows it for every vault of the corpus). But the check functions call the same table reader, statement reader and link readers. So **a defect in one of those readers is common to the oracle and to the input of the shapes**, and the differential cannot see it. `read_vault` itself does not read tables or statements: they are read from the page body by `read_table` and `section_links`, which `scat_tools.graph.load` also uses. This is the nearest thing to the "loader" that exists in SCAT for the table facts (L3, L4), and `-k no_oracle_input` keeps it a reader and not a check. A reader of ours, independent of SCAT's, would be a different loader; the scope's OD4 chose SCAT's.

**How "only through `read_vault`" is read (ACE call, `WP5e-decisions.md`, 19:16).** It means that the adapter takes its facts from SCAT's loading layer, which is `read_vault` and the readers it and the loader call for tables, statements, account links and link entries, and never from SCAT's check layer (`scat_tools.checks`, `Ctx`). The shared readers make the differential blind to a defect inside them. That circularity is accepted and stated here; SCAT's own reader tests cover those readers, and they run in the `--full` tier. It is revisited if a later unit replaces a shared reader with byoo's own.

**The files no reader states (L8, L9, L13).** `read_vault` keeps the markdown pages and an interpretation of `scat.toml` (its mode, its usable caps, whether it parsed); it does not keep the entries of the vault folder, the top-level keys of `scat.toml`, the kind of `caps` or the type TOML gave each entry, and it does not say what old-shape remnant a folder or a file is. Those facts are about the files themselves, so the adapter reads them, in ONE function, `vault_files(root)`: it takes the vault's root and nothing else, returns the entries of the folder (two levels down, hidden names left out, a folder ending with `/`) and the bytes of `scat.toml`, and is the only function of the adapter that touches a file. The scan of `test_real_loader.py` (`-k no_oracle_input`) used to refuse every file-reading name in the adapter; it now refuses them outside `vault_files` and checks that the reader takes only the root and uses no check logic. This is a narrowing of the scan's rule, not of its purpose (no check logic in the input), made because the contract of WP5e-U6b (the adapter states L8, L9, L13) cannot be met by `read_vault` alone. L9's verdict (does the file parse) is `read_vault`'s (`config.problem`); the parse of the keys and entries is the same `tomllib` call as `read_vault`'s own.

**What was looked at in SCAT's loading layer before any file was read (ACE condition).** For each of L8, L9 and L13, the surfaces of the loading layer that could state it, and what each lacks:

- *L8, the entries of the vault folder.* `read_vault` walks the folder (`os.walk`, hidden folders and the templates folder skipped) and keeps only the Markdown files: `Vault.pages` (files that are pages) and `Vault.non_pages` (paths of `.md` files that are not pages). It keeps no folder, no file of another suffix, no name under a hidden folder; `Vault.root` is the only trace of the rest. `VaultConfig` is about `scat.toml` and has no entries. Nothing in the loading layer lists a folder.
- *L9, `scat.toml` as a TOML parser reads it.* `VaultConfig` (`vault.py`) keeps `problem` (`missing`, `invalid-toml` or `bad-value`), `detail` (the parser's reason, or `caps` as TOML shows it), `caps` (the usable entries: an integer of 1 or more, for the layers of `CAP_LAYERS` only), `caps_bad` (the unusable ones as `repr` strings, again for `CAP_LAYERS` only), `attribution`, `attribution_problem`, `attribution_detail`, `templates_folder` and `statements_only`. `read_mode(root)` and `read_statements_only(root)` return one key each. Missing: the top-level keys, the TOML kind of `caps` (`problem == "bad-value"` says only that it is not a table, with a `repr`), the entries of layers outside `CAP_LAYERS`, and the TOML type of an entry (a `repr` is not a type: `true` and `1` differ, but the `repr` of a string and of a name do not). **L9's verdict, whether the file parses, is taken from `config.problem` (`invalid-toml`; `missing` states nothing).** Only the rest is parsed again, from the bytes of `vault_files`, by the same `tomllib` call as `_read_config`.
- *L13, the old-shape remnants.* `ops.migrate._inspect(root)` plans a migration: it is private, it walks the vault for its own purpose, and it refuses (a problem, no plan) when the old and the new names both exist, where SCAT's rule still finds the remnant. `ops.migrate._has_caps` tests that the NEW cap key is present, not the old one. `VaultConfig` keeps no top-level key but those it reads. `Vault.pages` states each page's `type`, which is used (`page.type`). The folder and the index file are facts of L8's entries; the old cap key is a fact of the bytes of `scat.toml`. Nothing in the loading layer states the remnants as a verdict, so `old_shape_facts` restates the detection from L8's entries, the pages' types and the file's bytes.

**The boundary.** The adapter's boundary is SCAT's loading layer plus `vault_files` for the listed facts L8, L9 and L13, never the check layer.

**What the replay cannot show for SCAT-OLD-SHAPE variants 2 to 5.** `old_shape_facts` restates the check's four old-shape tests outside `vault_files` (a folder, a page type, an index file, a cap key), so the differential compares two separately written copies of the same detection: it is not independent evidence for that relay. What the probes of `test_loader_facts.py` add is that each of the four kinds is stated alone and all together, as `loader-facts.md` says.

**Where L13's words come from.** SCAT's old-shape detection (`checks/vaultwide.py`, in the check layer) names the old words and cannot be called by the adapter. The words also live in SCAT's migration, `ops/migrate.py` (`OLD`, `OLD_CAP_KEY`, `INDEX`), which SCAT's stakeholder guard exempts by name (`ALLOWED` in `packages/scat-tools/tests/test_stakeholder_guard.py`) and which is not the check layer. The adapter imports those three names; it writes no old word. The detection (a folder of that name, a page whose type is that name, an index file, a cap key at the top of `scat.toml`) is stated again from the folder's entries, the pages' types and the file's bytes, which is what the verdict of L13 is. The probe vaults of L13 need the old words on disk: they are recorded in `tests/domain/data/loader_fact_probes.json.gz` (written by `loader_fact_probes.py`), and the scanners cannot read inside gzip; the words in the recorded probes come from the SCAT constants, and no old word is written in the generator.

Importing any `scat_tools` module runs `scat_tools/__init__.py`, which imports `scat_tools.checks` (line 43). That is not a use of the check context: importing builds no `Ctx`. The scan therefore does not follow the package's own `__init__`, and the stub test is what shows that no `Ctx` is made.

## 4. The result of the replay

The replay covers all 31 rules over L1 to L13 (WP5e-U6b). Over the corpus of 2787 calls (1753 vaults, 1776 graphs: the 2677 calls of SCAT's suite and the 110 of the probe corpus that makes each of the eight fire), the adapter's graph is, triple for triple, the stand-in's (0 graphs differ), and for each of the 31 rules the oracle, the shapes over the stand-in's graph and the shapes over the adapter's graph find the same: the two expected tables are empty, so no loader fact is missing, no shape is defective and the stand-in is not defective. Every rule fires. The totals (distinct findings of a rule in a call, summed over the calls; the three sides are equal for each rule):

| Class of rule (`classification.md`) | Rules | Findings, each side |
|---|---|---|
| judging over L1 to L6 | 23 | 3125 |
| judging over loader facts (SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT, SCAT-NARRATIVE-PARTS) | 4 | 285 |
| relays of a verdict (SCAT-FM-PARSE, SCAT-OLD-SHAPE, SCAT-CAP-CONFIG, SCAT-MODE-CONFIG) | 4 | 94 |

`test_real_loader.py` prints the table by rule (the slow tier, `BYOO_FULL=1`; about 6 minutes for the replay) and runs a quick subset of the probe corpus in the fast tier with the same empty tables.

What the replay shows is that nothing in the oracle's *context* was needed to build the input, and that the adapter and the stand-in state the same facts; it cannot show more. Both build their tables and statements with the same readers of SCAT (section 3), so a defect inside one of those readers is common to the three sides. `tests/domain/test_loader_facts.py` is the other check on the facts: a probe vault for each of L1 to L13, run by both loaders, read back against what `loader-facts.md` says.
