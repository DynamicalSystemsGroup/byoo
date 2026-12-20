# Status and stage literals in src/scat_tools/checks/ (scat-tools ae1ba7d)

Scope: every place under `src/scat_tools/checks/` where a status literal (`stub`, `draft`, `done`), the
status-severity marker, or a status-dependent branch occurs. Line numbers are in the file at ae1ba7d. No stage
name from `lifecycle.toml` (project stage) occurs anywhere in `checks/`: the checks read only the per-page status,
so the stage dimension is absent from this directory. Statuses are read through `Ctx.status_of`, which validates
against `TBOX.statuses` (ctx.py:147), so the status vocabulary itself is declared in the domain TBox, not here.

## Comparisons and branches on a status (behaviour changes with status)

- src/scat_tools/checks/ctx.py:101 `status_of(page) == "done"`: severity is error at done, warning otherwise (X_D to X_P coupling for BY_STATUS rules)
- src/scat_tools/checks/ctx.py:98 `fixed != BY_STATUS`: marker test that selects the status-dependent severity path
- src/scat_tools/checks/ctx.py:145 `return "done"` for the `as_done` page: the page is judged as if its status were done
- src/scat_tools/checks/ctx.py:147 `s in TBOX.statuses`: a status is valid only if the TBox declares it
- src/scat_tools/checks/ctx.py:152 `status_of(page) is None`: a rule is silent when status is missing or invalid
- src/scat_tools/checks/completeness.py:20 `done = status == "done"`: selects the done wording and the set-status alternative
- src/scat_tools/checks/completeness.py:23 `f.required_from != "done"`: a field is required only from done (the `scat:requiredFrom` coupling, read from the TBox)
- src/scat_tools/checks/completeness.py:25 `status == "stub"`: a stub is silent about fields it has not reached
- src/scat_tools/checks/completeness.py:35 `if done` and "before you set status: done": author hint differs at done
- src/scat_tools/checks/completeness.py:38 `[edit, later] if done`: set-status escape option offered only at done
- src/scat_tools/checks/completeness.py:40 `"missing on a page with status: done"` / line 42 `required once the page is done`: message by status
- src/scat_tools/checks/attribution.py:100 `status_of(page) == "done"`: required attribution is an error at done, a warning before
- src/scat_tools/checks/attribution.py:108 `before you set status: done`: author hint by status
- src/scat_tools/checks/attribution.py:112 `[edit, later] if done`: set-status escape option only at done
- src/scat_tools/checks/attribution.py:114 / 116 `status: done` and `once the page is done`: message by status
- src/scat_tools/checks/linkpage.py:98 `ctx.status_of(narrative) == "done"`: fix routes through set-status draft then done for a done narrative
- src/scat_tools/checks/noedges.py:70 `ctx.status_of(page) == "done"`: same draft-round-trip fix text for SCAT-UNCODED
- src/scat_tools/checks/noedges.py:94 `ctx.status_of(page) != "done"`: SCAT-NOEDGES applies only to done narratives
- src/scat_tools/checks/noedges.py:25 `status != "done"`: through_draft adds the draft round trip only at done
- src/scat_tools/checks/noedges.py:111 `"done"` passed to through_draft: SCAT-NOEDGES is by definition at done
- src/scat_tools/checks/noedges.py:128 "the narrative is `done` and tells no edge": message names the stage
- src/scat_tools/checks/ends.py:229 `through_draft(page.name, ctx.status_of(page), row)`: fix text depends on status

## Rule gating through by_status (severity follows status, no literal at the call site)

- src/scat_tools/checks/statement.py:14 `ctx.by_status(page, "SCAT-STATEMENT")`: judged only when status is valid; severity by status
- src/scat_tools/checks/attribution.py:96 `ctx.by_status(page, "SCAT-ATTR")`: same for required attribution
- src/scat_tools/checks/ends.py:171 `by_status(.., "SCAT-END-NOLINK")`: row end not a link
- src/scat_tools/checks/ends.py:177 `by_status(.., "SCAT-END-NOPAGE")`: row end reaches no page
- src/scat_tools/checks/ends.py:185 `by_status(.., "SCAT-END-NOTNODE")`: row end is not a node
- src/scat_tools/checks/ends.py:196 `by_status(.., "SCAT-LINK-NOTINTABLE")`: node linked but no row end
- src/scat_tools/checks/table.py:275-277 `by_status(.., {"header": "SCAT-TABLE-HEADER", "row": "SCAT-TABLE-ROW"}[..])`: table header and row problems
- src/scat_tools/checks/table.py:290 `by_status(.., "SCAT-TABLE-TYPE")`: bad edge type
- src/scat_tools/checks/table.py:294 `by_status(.., "SCAT-TABLE-LAYERS")`: edge type does not join the end layers
- src/scat_tools/checks/problem.py:9 `BY_STATUS = "by status"`: the marker value that declares a rule's severity follows status
- src/scat_tools/checks/problem.py:19 `SCAT-FIELD`: BY_STATUS entry
- src/scat_tools/checks/problem.py:22 `SCAT-ATTR`: BY_STATUS entry
- src/scat_tools/checks/problem.py:32-40 `SCAT-TABLE-HEADER/ROW/TYPE/LAYERS`, `SCAT-END-NOLINK/NOPAGE/NOTNODE`, `SCAT-LINK-NOTINTABLE`, `SCAT-STATEMENT`: BY_STATUS entries

## Status literals that are values written, offered or required (not compared)

- src/scat_tools/checks/frontmatter.py:52 `f.required_from != "stub"`: title and status are required from the first stage (stub)
- src/scat_tools/checks/frontmatter.py:63 `("stub", "just started")`: offered status for a missing status field
- src/scat_tools/checks/frontmatter.py:64 `("draft", "being written")`: offered status
- src/scat_tools/checks/frontmatter.py:66 `"done"` with "finished; the tool judges the page as done first and refuses while it would fail": offered status, with the done gate stated
- src/scat_tools/checks/frontmatter.py:148 `v in TBOX.statuses`: SCAT-FM-STATUS tests status membership
- src/scat_tools/checks/frontmatter.py:150 `near_match(v, TBOX.statuses)`: nearest valid status offered
- src/scat_tools/checks/frontmatter.py:160 `("stub", "just started")`: offered status for an invalid status
- src/scat_tools/checks/frontmatter.py:161 `("draft", "being written")`: offered status
- src/scat_tools/checks/frontmatter.py:162 `("done", "finished")`: offered status
- src/scat_tools/checks/dangling.py:56 `"status": "stub"`: initial status written when a typeless file is made into a page
- src/scat_tools/checks/fixes.py:17 `status: str = "draft"`: default target of the set-status command
- src/scat_tools/checks/text.py:94 `status: str = "draft"`: default target in the set-status command text
- src/scat_tools/checks/linkpage.py:96 `set_status(narrative.name, 'draft')`: first step of the draft round trip
- src/scat_tools/checks/linkpage.py:97 `set_status(narrative.name, 'done')`: last step of the round trip
- src/scat_tools/checks/noedges.py:27 `set_status(page_name, "draft")`: first step of the round trip
- src/scat_tools/checks/noedges.py:28 `set_status(page_name, "done")`: last step of the round trip
- src/scat_tools/checks/noedges.py:68 `set_status(page.name, 'draft')`: round trip in SCAT-UNCODED fix
- src/scat_tools/checks/noedges.py:69 `set_status(page.name, 'done')`: round trip in SCAT-UNCODED fix
- src/scat_tools/checks/completeness.py:27 and src/scat_tools/checks/attribution.py:111 `fixes.set_status(page.name)`: default draft target, offered if the page is not finished
- src/scat_tools/checks/frontmatter.py:61 `fixes.set_status(page.name, s)` for s in the three statuses: the same offer, per status

## Documentation-only mentions (no behaviour)

- src/scat_tools/checks/__init__.py:12 `check_page_at_done` is the done check: docstring
- src/scat_tools/checks/run.py:5-6 and 89-90 docstrings of the done check (catalogue section 5)
- src/scat_tools/checks/run.py:97 `as_done=found`: the one call site that turns the done evaluation on
- src/scat_tools/checks/ctx.py:47 `as_done` attribute comment; ctx.py:96 and 142 docstrings
- src/scat_tools/checks/completeness.py:1 docstring: what `draft` and `done` require
- src/scat_tools/checks/attribution.py:8 docstring: warning before `done`, error at `done`
- src/scat_tools/checks/problem.py:8 comment: warning while `stub` or `draft`, error once `done`
- src/scat_tools/checks/table.py:3 docstring: warning at `stub` or `draft`, error at `done`
- src/scat_tools/checks/noedges.py:1, 23, 30, 67 docstring or message text naming `done` and `draft`
- src/scat_tools/checks/linkpage.py:95 message text: `record-statement` refuses a `done` narrative
- src/scat_tools/checks/vaultwide.py:25 `required` mode wording: "a `done` narrative must name who it is attributed to"
