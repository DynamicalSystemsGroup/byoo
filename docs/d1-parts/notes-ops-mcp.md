# Notes: src/scat_tools/mcp_server/ and src/scat_tools/ops/ at scat-tools ae1ba7d

Paths are relative to the scat-tools root. Rows are in `rows-ops-mcp.csv` (ids O-001 to O-104).

## Findings (where the process machine lives)

- The stage machine is generic. `mcp_server/stage.py` reads stages, per-stage tools, prompts and transitions from `guides.instance()` (the `yaml lifecycle` block of `contracts/lifecycle.md`, loaded in `guides/__init__.py:56`), so stage names are not literals in `stage.py` (`stage.py:77,81,567`). Transition choice is `stage.py:321-324` and `327-358`; the move and its stage-file write are `361-416`; the gate is `223-233`.
- Declared, not coded: the stage list, which tools and prompts each stage offers, the transitions, `decides` (who) and the predicate kind (`detect` or `person`) of each exit. Coded, not declared: `READING` (`stage.py:36-45`), `STAGE_TOOLS` (`34`), the `unknown` pseudo-stage (`33`), the rule that a detect predicate only advises (`378-386`), the signature requirement (`367-377`), the consent protocol (`429-496`). Nothing enforces who the person is: `by` is a free signature slot (`stage.py:501-504`).
- The refusal of status `done` exists in two places with two meanings. `mcp_server/server.py:69-91` refuses `done`, and leaving `done`, for the assistant (a role permission, hard-coded; the same for `merge`/`rename` apply at `175-219`). `ops/status.py:207-210` refuses `done` for anyone only when `check_page_at_done` shows errors (a coupling of status to the domain's required fields). `ops/status.py:175-182` checks the status against `TBOX.statuses` (the domain TBox declares statuses).
- A `done` narrative blocks writes by hard-coded status test in three ops: `ops/edges.py:319,479`, `ops/statement.py:44`. `merge` and `rename` deliberately let it change and only report it (`merge.py:294-295,628-631`, `rename.py:298-301`).
- The reader server never consults the stage (`reader.py:1-6`); `reader.TOOLS` (`25`) and `stage.READING` (`stage.py:36-45`) are the same eight names written twice.
- Duplicated mechanism: `merge._try_out`/`rename._try_out` (`merge.py:438-468`, `rename.py:129-157`) and `merge._write`/`rename._write` (`merge.py:661-696`, `rename.py:160-203`); single frontmatter-line edit in `broader.py:71-107` and `status.py:211-258`.

## Hard-coded vocabulary per module

### mcp_server/__init__.py
- none (docstring only).

### mcp_server/__main__.py
- src/scat_tools/mcp_server/__main__.py:14-16 help text: "narrative", "done" (assistant never sets done).
- src/scat_tools/mcp_server/__main__.py:24 env value `read` (mode).

### mcp_server/detects.py
- src/scat_tools/mcp_server/detects.py:11 detect name string "every narrative is done and the whole-vault check has no errors".
- src/scat_tools/mcp_server/detects.py:19 node type literal `"narrative"`.
- src/scat_tools/mcp_server/detects.py:20 status literal `"done"`.

### mcp_server/gate.py
- none (HTTP status 401 and header names only).

### mcp_server/prompts.py
- src/scat_tools/mcp_server/prompts.py:6 roles: coder, human user, CLI tools, AI assistant, organiser.
- src/scat_tools/mcp_server/prompts.py:10 statuses `stub`, `draft`, never `done`.
- src/scat_tools/mcp_server/prompts.py:13-15 `done`; narrative; node page; merge, rename, split are the coder's.
- src/scat_tools/mcp_server/prompts.py:25 roles: coder, organiser (stage move), whoever sets up the vault.
- src/scat_tools/mcp_server/prompts.py:27 stage move only on the person's word.
- src/scat_tools/mcp_server/prompts.py:41-51 loop steps Interpreting, Authoring, Coding, Reviewing, Done; node layers via "path of two to four nodes".
- src/scat_tools/mcp_server/prompts.py:65-73 review-before-done loop; `done`.
- src/scat_tools/mcp_server/prompts.py:82-84 four parts of a node page.
- src/scat_tools/mcp_server/prompts.py:92-93 status `stub`.
- src/scat_tools/mcp_server/prompts.py:121 `done` narrative stays done after merge.

### mcp_server/reader.py
- src/scat_tools/mcp_server/reader.py:25 tool names overview, find, item, narrative, statements, plot, follow, report_section.
- src/scat_tools/mcp_server/reader.py:26 scopes whole, narrative, trace, evidence, sense, cites.
- src/scat_tools/mcp_server/reader.py:31-33 layers stakeholder, concern, affordance, technology.
- src/scat_tools/mcp_server/reader.py:36 link words holds, threatens, is addressed by.
- src/scat_tools/mcp_server/reader.py:83 plot names size, start-and-end, narrative, statements.
- src/scat_tools/mcp_server/reader.py:251,254-255,257 node-type literal `"narrative"` (layer filter).
- src/scat_tools/mcp_server/reader.py:347 frontmatter fields `kind`, `claim_type`.
- src/scat_tools/mcp_server/reader.py:113-115 report outline paths `report/report.yaml`, `views/*/report.yaml`.
- src/scat_tools/mcp_server/reader.py:157 section heading `statements`.

### mcp_server/server.py
- src/scat_tools/mcp_server/server.py:22-24 `views`, outputs table, plot, both; formats png, svg.
- src/scat_tools/mcp_server/server.py:25 roles: CLI tools, human user, AI assistant.
- src/scat_tools/mcp_server/server.py:65-67,70,75,81,86,88 status literals `stub`, `draft`, `done`; "coder sets done in Obsidian (A7)".
- src/scat_tools/mcp_server/server.py:95 node types stakeholder, concern, affordance, technology, narrative, contributor.
- src/scat_tools/mcp_server/server.py:129,140,150,160,171,196 "refuses a narrative that is done"; `draft`.
- src/scat_tools/mcp_server/server.py:182-190,210-218 merge and rename apply refused: "that is the coder's act".
- src/scat_tools/mcp_server/server.py:290 claim_type values actual, hypothetical, unclassified; kind scenario, architecture.
- src/scat_tools/mcp_server/server.py:325 edge types holds, addressed-by, provided-by.
- src/scat_tools/mcp_server/server.py:357-358 directions up, down, both.
- src/scat_tools/mcp_server/server.py:391 node types in review.
- src/scat_tools/mcp_server/server.py:412 attribution mode `disallowed`.
- src/scat_tools/mcp_server/server.py:447-487 prompt names code-a-narrative, explain-a-problem, review-before-done, draft-a-node-page, fill-in-node-pages, look-for-duplicates.
- src/scat_tools/mcp_server/server.py:490 resource `scat://assistant-rules`.
- src/scat_tools/mcp_server/server.py:501 tool names `record_edge`, `remove_edge`.

### mcp_server/stage.py
- src/scat_tools/mcp_server/stage.py:32 file name `lifecycle.toml`.
- src/scat_tools/mcp_server/stage.py:33 pseudo-stage `unknown`.
- src/scat_tools/mcp_server/stage.py:34 tools `which_stage`, `set_stage`.
- src/scat_tools/mcp_server/stage.py:36-45 READING: overview, find, item, narrative, statements, plot, follow, report_section.
- src/scat_tools/mcp_server/stage.py:47-48 roles: CLI tools, human user, AI assistant.
- src/scat_tools/mcp_server/stage.py:147,151,301,380 predicate kinds `detect`, `person`.
- src/scat_tools/mcp_server/stage.py:132-133 transition fields id, to (`any` wildcard at 132 and 323), decides, trigger, from, dir, predicate.
- src/scat_tools/mcp_server/stage.py:164 CLI `scat set-stage --to <stage> --by <name>`.
- src/scat_tools/mcp_server/stage.py:178-181,194 text: "the person decides which stage".
- src/scat_tools/mcp_server/stage.py:373-377 signature `by` required.
- src/scat_tools/mcp_server/stage.py:384-385 "a detect predicate only advises".
- src/scat_tools/mcp_server/stage.py:431 WAIT 90 seconds.
- src/scat_tools/mcp_server/stage.py:477-482 elicitation form (confirm, name).
- src/scat_tools/mcp_server/stage.py:501-504 signature text.
- src/scat_tools/mcp_server/stage.py:524-553 stage tool descriptions.
- src/scat_tools/mcp_server/stage.py:560,567 guide resource name `index`.

### ops/__init__.py
- src/scat_tools/ops/__init__.py:3-14 operation names set_broader, record_edge, remove_edge, index, link_page, merge, migrate_stakeholder, rename, record_statement, remove_statement, set_status, read_status, stub, stub_links, where_used.

### ops/broader.py
- src/scat_tools/ops/broader.py:16 op name `set-broader`.
- src/scat_tools/ops/broader.py:17-18 field `broader`.
- src/scat_tools/ops/broader.py:38 node types via TBOX.layers.
- src/scat_tools/ops/broader.py:54-60 same-type rule.
- src/scat_tools/ops/broader.py:76 frontmatter delimiter `---`.

### ops/common.py
- src/scat_tools/ops/common.py:20 `scat.toml`.

### ops/edges.py
- src/scat_tools/ops/edges.py:5 `done`, `draft`.
- src/scat_tools/ops/edges.py:31 narrative via TBOX.table_type.slug.
- src/scat_tools/ops/edges.py:32-36 edge types, layers via TBOX.
- src/scat_tools/ops/edges.py:81,84-85,89 `draft`, `done`, set-status command.
- src/scat_tools/ops/edges.py:209 `record-statement`, `remove-statement`.
- src/scat_tools/ops/edges.py:214-215 scat.toml `edges = "statements"`.
- src/scat_tools/ops/edges.py:239,370 op names `record-edge`, `remove-edge`.
- src/scat_tools/ops/edges.py:319,479 `page.status == "done"` gate.
- src/scat_tools/ops/edges.py:396 node check TBOX.layers.

### ops/files.py
- none.

### ops/index.py
- src/scat_tools/ops/index.py:14 TYPES from TBOX.layers and table type.
- src/scat_tools/ops/index.py:15-17 columns `kind`, `claim_type` for the narrative type.
- src/scat_tools/ops/index.py:18 folder `index`.
- src/scat_tools/ops/index.py:33 columns file.name, title, `status`, description.
- src/scat_tools/ops/index.py:37 filter `note.type`.

### ops/linkpage.py
- src/scat_tools/ops/linkpage.py:20-22 op `link-page`, folder LINK_TYPE, narrative via TBOX.
- src/scat_tools/ops/linkpage.py:27 frontmatter `type`, `narrative`, `node`.
- src/scat_tools/ops/linkpage.py:35-37,50,62,69 `"narrative"`, `"node"`.
- src/scat_tools/ops/linkpage.py:89 `scat record-statement`.

### ops/merge.py
- src/scat_tools/ops/merge.py:11,59,98-99,266,304 `done` narratives stay done.
- src/scat_tools/ops/merge.py:45-48 op `merge`, narrative via TBOX, node types via TBOX.layers.
- src/scat_tools/ops/merge.py:111-114 contributor, narrative.
- src/scat_tools/ops/merge.py:294 `page.status == "done"` (reporting only).
- src/scat_tools/ops/merge.py:513 TBOX.table.index_of("note").
- src/scat_tools/ops/merge.py:609 `status` field untouched.
- src/scat_tools/ops/merge.py:620 CONTRIBUTOR, LINK_TYPE.
- src/scat_tools/ops/merge.py:628-631 done note.

### ops/migrate.py
- src/scat_tools/ops/migrate.py:23-26 `migrate-stakeholder`, `group`, `stakeholder`, `stakeholder_group_cap`, `index`.
- src/scat_tools/ops/migrate.py:28-31 regexes for `type: group`, caps table.
- src/scat_tools/ops/migrate.py:57-58 `note.type == "group"`, `Groups`, `Stakeholders`.
- src/scat_tools/ops/migrate.py:143 `scat.toml`.

### ops/names.py
- src/scat_tools/ops/names.py:9-13 reserved names, MAX_NAME 64.
- src/scat_tools/ops/names.py:18 STUBBABLE from TBOX.layers, table type, CONTRIBUTOR.

### ops/rename.py
- src/scat_tools/ops/rename.py:40 op `rename`.
- src/scat_tools/ops/rename.py:7 contributor.
- src/scat_tools/ops/rename.py:51,85-86,298-301 `done` narratives stay done.
- src/scat_tools/ops/rename.py:96-98 `title:` field.

### ops/result.py
- src/scat_tools/ops/result.py:17 `read-status` to `status`.
- src/scat_tools/ops/result.py:27 rule id SCAT-DONE-REFUSED (comment).
- src/scat_tools/ops/result.py:58 comment: "set-status done".
- src/scat_tools/ops/result.py:61-63,110 attribution `mode`.
- src/scat_tools/ops/result.py:72 `"kind": "operation"`.
- src/scat_tools/ops/result.py:134-184 narrative, edge type slug, from, to.

### ops/statement.py
- src/scat_tools/ops/statement.py:18-20 ops `record-statement`, `remove-statement`, narrative via TBOX.
- src/scat_tools/ops/statement.py:21-25 verbs via TBOX.edge_types; example verbs holds, is addressed by.
- src/scat_tools/ops/statement.py:44-48 `status == "done"` gate; `draft`.
- src/scat_tools/ops/statement.py:128 TBOX.layers.

### ops/status.py
- src/scat_tools/ops/status.py:21 scopes page, neighborhood, vault.
- src/scat_tools/ops/status.py:23-24 `status` key regex.
- src/scat_tools/ops/status.py:53,59 TBOX.statuses; `other`.
- src/scat_tools/ops/status.py:55-57,63 LINK_TYPE, `contributor`.
- src/scat_tools/ops/status.py:71-72 kind `status`, operation `status`.
- src/scat_tools/ops/status.py:115,174 ops `read-status`, `set-status`.
- src/scat_tools/ops/status.py:141 SCAT-DONE-REFUSED.
- src/scat_tools/ops/status.py:143,150,165,207,224,226 `draft`, `done`, `status`, `type`.
- src/scat_tools/ops/status.py:180-181 text defining stub, draft, done ("signed off by the coder").
- src/scat_tools/ops/status.py:199 TBOX.page_types carries_status.

### ops/stub.py
- src/scat_tools/ops/stub.py:28-29 STAKEHOLDER = TBOX.layers[0], narrative via TBOX.
- src/scat_tools/ops/stub.py:35 `type: {slug}`, `status: stub`, `title`.
- src/scat_tools/ops/stub.py:34 marks `claim_type`, `kind`.
- src/scat_tools/ops/stub.py:94-100,108 attribution modes `required`, `optional`, `disallowed`; SCAT-ATTR-DISALLOWED; contributor.
- src/scat_tools/ops/stub.py:117 type `index`.
- src/scat_tools/ops/stub.py:128 edge types via TBOX.
- src/scat_tools/ops/stub.py:179-185 row `from`, `to`; layers via edge types.

### ops/where_used.py
- src/scat_tools/ops/where_used.py:22 op `where-used`.
- src/scat_tools/ops/where_used.py:30,41,75,106 `status` field.
- src/scat_tools/ops/where_used.py:125-130 `done` narratives note.
- src/scat_tools/ops/where_used.py:131-141 layer caps via vault config.
