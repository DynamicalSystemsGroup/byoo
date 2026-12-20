# Hard-coded vocabulary in the core modules (scat-tools ae1ba7d)

Paths are under `src/scat_tools/`. Each line is a string literal (not a docstring), found with a Python `ast` scan for the stage names, statuses, node types, edge-type verbs, roles, claim types and kinds, then checked by hand. Prose-only uses (help text, prompts, guides) are marked "prose". Modules not listed (`contract.py`, `models.py`, `guides/__init__.py` stage names, `export.py`, `evidence.py` beyond the lines below, `rdf.py`, `scope.py` beyond the lines below, `matrices.py`, `tiers.py`, `review.py`) hold no literal equal to a listed term, except as noted.

## `__init__.py`
- stub (export name `"stub"` in `__all__`, an operation, not a status): `__init__.py:215`
- statuses `draft` in a docstring example: `__init__.py:9` (prose)
- role "coder" is not named; stage names appear only through `which_stage` / `set_stage`: `__init__.py:93-105`

## `cli.py`
- node-type name `stub` as a command: `cli.py:130`, `cli.py:490`
- narrative (argument name): `cli.py:191`, `cli.py:208`, `cli.py:260`, `cli.py:291`, `cli.py:424`
- layer letters A, C: `cli.py:233`, `cli.py:247`, `cli.py:248`, `cli.py:283` (argument metavars, not layers)
- statuses stub, draft, done (prose in help): `cli.py:119`, `cli.py:123`, `cli.py:151`, `cli.py:172`, `cli.py:187`, `cli.py:205`
- stage gating by command name (process): `cli.py:564` (UNGATED = guide, which-stage, set-stage, migrate-stakeholder)
- claim types and kinds from `marks`, not literals: `cli.py:19`

## `draw.py`
- node types stakeholder, concern, affordance, technology (COLOURS keys): `draw.py:48`, `draw.py:49`, `draw.py:50`, `draw.py:51`
- status `done` (label hides it): `draw.py:104`
- "four columns"/"layer" in prose: `draw.py:1-29`

## `evidence.py`
- narrative (dict keys): `evidence.py:193`, `evidence.py:237`

## `fix.py`
- role "coder" in the decider table and head text (process): `fix.py:6`, `fix.py:9`, `fix.py:10`, `fix.py:11`, `fix.py:13`, `fix.py:28`
- tool as decider ("conformance"): `fix.py:8`

## `graph.py`
- attribution/status words `required`, `optional` as literals: `graph.py:612`
- statuses `done` and `stub` in comments and docstrings only: `graph.py:403`, `graph.py:549`; the order itself comes from `TBOX.statuses` at `graph.py:545`, `graph.py:551`
- edge status counts per status from `TBOX.statuses`: `graph.py:537`

## `guides/__init__.py`
- attribution modes required, optional, disallowed (prose): `guides/__init__.py:31-35`
- role "coder" ("The coder's acts:"): `guides/__init__.py:126`
- "SCAT stages" heading: `guides/__init__.py:138`
- "any" stage in a transition target: `guides/__init__.py:145`
- stage names come from the parsed lifecycle block, not literals

## `marks.py`
- claim type `unclassified`: `marks.py:19`
- claim-type and kind value sets come from the TBox: `marks.py:20`, `marks.py:21`

## `plots.py`
- node types stakeholder, concern, affordance, technology (FILL keys): `plots.py:40`, `plots.py:41`, `plots.py:42`, `plots.py:43`
- statement: `plots.py:488`
- `Imputed` note convention: `plots.py:684`
- role "coder" (prose): `plots.py:587`

## `report.py`
- narrative (plot and scope names, WORDS keys): `report.py:84`, `report.py:85`, `report.py:145`, `report.py:197`, `report.py:643`, `report.py:726`, `report.py:730`, `report.py:744`, `report.py:789`, `report.py:792`, `report.py:950`, `report.py:957`, `report.py:967`, `report.py:1402`, `report.py:1413`, `report.py:1467`, `report.py:1815`, `report.py:1885`
- statement: `report.py:726`, `report.py:968`, `report.py:1469`, `report.py:1816`
- node types (PLAIN keys): `report.py:1493`, `report.py:1494`, `report.py:1495`, `report.py:1496`
- edge verbs holds, threatens, is addressed by, is raised by, is provided by, is undermined by, reinforces, pulls against: `report.py:1497-1509`
- layer (term key): `report.py:268`, `report.py:270`, `report.py:273`, `report.py:317`, `report.py:327`, `report.py:338`, `report.py:836`, `report.py:978`, `report.py:1246`, `report.py:1252`, `report.py:1292`, `report.py:1481`, `report.py:1817`
- code, setup (notebook cell ids and a scope name, not stages): `report.py:471`, `report.py:509`, `report.py:510`, `report.py:523`, `report.py:531`, `report.py:629`, `report.py:2059`
- link: `report.py:744`
- `Imputed:` convention: `report.py:1666`
- statuses: no status literal; "has a reading" / "empty" are slot states: `report.py:2014-2016`

## `review.py`
- narrative: `review.py:79`, `review.py:88`, `review.py:200`

## `scope.py`
- `Imputed:` convention: `scope.py:38`
- senses for, against: `scope.py:39`
- `## Statements` heading as a literal: `scope.py:140`

## `statements.py`
- heading `Statements`: `statements.py:41`
- node types affordance, concern (JUMP_HINT keys): `statements.py:95`, `statements.py:97`, `statements.py:100`, `statements.py:101`
- status `done` (process refusal): `statements.py:477`, `statements.py:548`
- role "coder" in refusal text: `statements.py:479`, `statements.py:551`
- narrative: `statements.py:404`, `statements.py:465`, `statements.py:499`, `statements.py:529`, `statements.py:564`

## `tbox.py`
- page types `narrative` (TABLE_TYPE), `link` (LINK_TYPE): `tbox.py:22`, `tbox.py:38`
- heading `Edges told`, columns from, edge-type, to, note: `tbox.py:23`, `tbox.py:25-30`
- status `done` (default for requiredFrom): `tbox.py:217`
- node types stakeholder, concern, affordance, technology (NODE_ORDER): `tbox.py:228`, `tbox.py:229`, `tbox.py:230`, `tbox.py:231`

## `tbox_view.py`
- node types (NODE_COLOUR keys): `tbox_view.py:20`, `tbox_view.py:21`, `tbox_view.py:22`, `tbox_view.py:23`
- `optional` (field requirement text): `tbox_view.py:261`
- prose about the Statements heading and layers: `tbox_view.py:159`, `tbox_view.py:171`

## `vault.py`
- attribution modes required, optional, disallowed (MODES): `vault.py:43`
- node type `stakeholder` (CAP_KEY): `vault.py:34`
- `narrative` page type (CONTRIBUTOR lookup): `vault.py:47`
- `attribution`, `caps`, `attributed_to` setting and field keys: `vault.py:32`, `vault.py:33`, `vault.py:46`

## `views.py`
- narrative (dict keys): `views.py:242`, `views.py:249`, `views.py:257`, `views.py:258`, `views.py:299`, `views.py:415`, `views.py:439`, `views.py:712`
- attribution modes required, optional, disallowed: `views.py:592`, `views.py:594`
- directions up, down, both: `views.py:50`
- role "coder" (prose in refusal): `views.py:600`

## `guides/*.md` (analyse, capture, code, plan, report, synthesise, validate)
- Covered by rows C-089 to C-095. Stage guidance prose, one file per stage; each opens with a `docs:` pointer, then `## Recognise` and `## Acts`.
- Roles named in prose: organiser (`plan.md`, `analyse.md`, `validate.md`), setup person (`plan.md`), note-taker (`capture.md`), coder (`code.md`, `synthesise.md`). Stage names are the file names; statuses are not named.
- Tool placeholders `{tool:x}`, `{prompt:x}`, `{exit:stage}` are checked against the lifecycle instance by `guides/__init__.py`.
