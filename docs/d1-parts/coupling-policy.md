# WP1-U5: coupling inventory (R-5) and policy-in-code inventory (R-6)

Direction convention: `X_P -> X_D` means process state (status, stage) constrains or determines domain records, and `X_D -> X_P` the reverse (domain content gates a status move).

Source: scat-tools at ae1ba7d (`ontology/scat.ttl`, `contracts/`, `src/scat_tools`). Rows: `rows-coupling.csv` (ids `X-n`) and `rows-policy.csv` (ids `P-n`). In the coupling file the `reason` field holds `direction`, `declared_at`, `enforced_at` and `expressible` as semicolon-separated key=value pairs, then a sentence.

## Frame

State X = X_D x X_P. X_D is the domain record (pages, fields, tables). X_P is the process state: the status of each page (stub, draft, done) and the project stage (`lifecycle.toml`). A cross term is any place where status or stage changes what is valid in a domain record, or the reverse.

## Counts

- `grep -c requiredFrom ontology/scat.ttl` = 9 lines (15, 217, 222, 227, 232, 258, 263, 302, 333), equal to the nine of the scope. Six are uses on fields (X-1 to X-6: type, status, title, description, narrative, node); three are prose or declaration (X-7 header comment, X-8 definition of `scat:requiredField`, X-9 declaration of the property). Only `description` has threshold `done`; the other five have threshold `stub`, so they are required at every status and carry no live coupling. A field with no `requiredFrom` defaults to `done` (`tbox.py:217`); no field currently relies on that default.
- `"done"` string literals under `checks/` and `ops/`: 23 `Constant` nodes equal to `'done'` on 22 distinct lines (a line holds two), counted with Python `ast` over every `.py` under `checks/` and `ops/` at ae1ba7d (script `scratchpad/u5ast.py`; a quoted-literal regex finds the same 22 lines); in 11 files (attribution 1, completeness 2, ctx 2, frontmatter 2, linkpage 1, noedges 5, edges 2, merge 1, statement 1, status 2, where_used 1). Others outside those directories: `statements.py:477,548`, `draw.py:104`, `mcp_server/detects.py:20`, `mcp_server/server.py:70,81`, `tbox.py:217`. All are covered by rows.
- Coupling rows: 42 (X-42 is the derived edge status, `graph.py:543-551`, added after review). Policy rows: 54. Coverage script `scratchpad/u5cov.py` (every quoted `done` literal line in `checks/` and `ops/` inside a row range): all 22 lines (23 nodes) are inside a row range, 0 uncovered.
- Note: noedges.py:69-70 (SCAT-UNCODED fix text, rows X-41 and P-54) was missed in the first pass; STAGE_TOOLS (P-33) is kept as mechanism with the reason in the row.

## Coupling inventory

Cross terms found, by kind.

1. Status threshold on required fields (X_P -> X_D). `scat:requiredFrom` (X-1 to X-9), read at `tbox.py:213-218`, enforced by `checks/completeness.py` (done threshold, SCAT-FIELD) and `checks/frontmatter.py:45-95` (stub threshold). Code compares the status by equality with the literals `done` and `stub`; the status order in `scat.ttl:271-277` is never used to compare, so a `draft` threshold would not work without a code change (X-11, X-12). Expressible as a declared coupling constraint of a pairing: yes, if the base provides an ordered status set and a "required from status s" constraint kind.
1b. Derived edge status (X_P -> X_D): an edge's status is the least advanced status of the narratives that tell it (`graph.py:543-551`, X-42); a cross term from record status into a derived record property.
2. Severity follows status (X_P -> X_D). 11 rules are marked BY_STATUS (`problem.py:19,22,32-40`) and `ctx.py:95-101` makes them warnings until `done`, errors at `done` (X-13, X-14); table, end, statement and attribution rules call `ctx.by_status` (X-17 to X-21). Expressible: yes. The rule list is data of the pairing; the ladder is generic.
3. Rule applies only from a status (X_P -> X_D): SCAT-NOEDGES at `done` (X-22). Expressible: yes, same constraint family.
4. Status hypothesis (X_P -> X_D, counterfactual): `ctx.as_done` and `check_page_at_done` (X-15, X-16). Expressible with base support: the base must run the domain checks under a hypothetical status.
5. Done guard (X_D -> X_P): `set_status` refuses `done` while errors at `done` stand, SCAT-DONE-REFUSED (X-30, X-31). The only place where the domain record gates a status transition. Expressible: yes, as a transition guard whose predicate calls the domain checker; the base needs a guard hook.
6. Done lock (X_P -> X_D admissibility): `record_edge`, `remove_edge`, `record_statement`, `remove_statement` refuse a `done` narrative (X-23 to X-27, hard-coded in four places, `statements.py` twice). Merge and rename rewrite a `done` narrative's text and keep its status (X-28), a permissive cross term. Expressible: yes, as an action x status admissibility table in the process ontology plus a declared exemption for merge and rename; the guard hook is base.
7. Stage gates actions (X_P stage -> admissible actions that write X_D): `stage.py:223-233` and the per-stage tools lists in `contracts/lifecycle.md:50-171` (X-33, X-34). The table is already data; only `READING` (see P-34) is a code constant. No domain term appears, so this is process-internal gating of the action set. Expressible: yes.
8. Status to stage advice (X_P -> X_P): `detects.py` narratives_done reads page statuses and the check result to say the move to synthesise is open (X-35). Advice only: `lifecycle.md:9` states stage never sets status and status never sets stage (X-36). Expressible: partly; a declared detect needs a reader function from the pairing.
9. Where X_P lives: the status value set sits in the domain TBox (`scat.ttl:271-295`) and the status field is a domain field (X-38); new pages are born `stub` (X-37, `ops/stub.py:35`, `dangling.py:56`); `NO_STATUS_TYPES` says which record types carry a status (X-39). This is not a constraint but the placement the mission's factor separation (OD-8) has to undo. Expressible: yes, by declaring status vocabulary, initial status and status-bearing types in the process ontology.
10. Non-constraints listed to show they were checked: the assistant's refusal to set or leave `done` (role x transition, inside X_P, X-32), `where_used` note (X-29), node labels in `draw.py` (X-40).

Not found: no check or operation reads the project stage to change the validity of a record; stage reaches the domain only through the action table.

## Policy-in-code inventory

Every location named in `notes/inputs/prior-art-survey.md` appears in `rows-policy.csv` (the check output is in the report):

| Survey location | Rows | Class |
|---|---|---|
| refusal of done, `mcp_server/server.py` | P-1 | process |
| refusal of done, `ops/status.py` | P-2, P-3, P-4 (split), P-6 | process; value check mechanism; line editing mechanism |
| literal `"done"` across `checks/` and `ops/` | P-8 to P-32 | process literals; mixed where the module holds both domain rule and threshold |
| `STAGE_TOOLS` (`stage.py:34`) | P-33 | mechanism |
| `READING` (`stage.py:35-45`) | P-34 | process |
| attribution `MODES` (`vault.py:43`) | P-38 | domain |
| role names in prose, `prompts.py` | P-42 to P-47 | mixed (role voice is process, narrative and node guidance is domain) |
| role names in prose, `checks/vaultwide.py` | P-39 to P-41 | MODE_CHOICES domain; fix text and comment process wording |

Hardest calls: `STAGE_TOOLS` is mechanism (the two tools that read and write the stage; `lifecycle.md:50` repeats them as data), whereas `READING` is an admissibility rule over SCAT tool names, so process. `MODES` is classed domain: it states what a narrative must carry, not a lifecycle fact; its dependence on `done` is a coupling (X-21). The prompts mix roles (process) with narrative and node guidance (domain), so each is mixed with a line split.

Further locations found (not in the survey): the done locks in `statements.py` and `ops/edges.py`, `ops/statement.py`, `ops/merge.py`, `ops/where_used.py`; the literal `stub` initial status (`ops/stub.py:35`, `dangling.py:56`, `tbox.py:217` default); `draw.py:104`; `detects.py`; the signature rule of `set_stage` (`stage.py:361-410`, process); coder role wording in `checks/attribution.py`, `statement.py`, `table.py`, `noedges.py`, `ends.py`; the lifecycle instance data at `contracts/lifecycle.md:50-171`.

## Caveats

- Line ranges for `mixed` rows are approximate where the split is by sentence inside a function; the range is checked to lie inside the file, not that the split is exact to the line.
- `prompts.py` is covered at module level by sections; the role names are in prose and counted in the split, not itemised by occurrence.
- Row `reason` fields for `ontology/scat.ttl` rows classed `mixed` split the field block into domain lines and the one process line.
