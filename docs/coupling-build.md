# The coupling build map (WP5c D-1)

What WP5c does with every place in SCAT's domain files that reads a status. The table of readers is `docs/domain-rules.md`, section "Status readers" (WP5b D-6: 66 places, 206 token hits in 25 files); this document gives each place a **disposition**, the coupling element that holds its law once built, and the unit that builds it. Nothing here moves code: it is written at `dev` 770df442, before the first SCAT edit of WP5c, and the golden captures below were taken at the same commit.

```
uv run --frozen docs/coupling-build.py            check the map and print the counts
uv run --frozen docs/coupling-build.py --update   rewrite the counts block from the code
uv run --frozen docs/coupling-build.py --final    the end state of R-9: fails while any place is still to move
```

The script fails when: a reader of `docs/domain-rules.md` has no row here, or a row here that is not `moved` names no reader there; a row's form disagrees with that table; a disposition is not one defined below, or lacks its coupling element, its unit, its new home or its reason; the token hits of a file, counted by `docs/domain-rules.py` from the code, differ from the hits the rows account for at the baseline less the hits of the rows marked `moved` (so a hit that is neither declared moved nor listed fails, and so does a hit that vanished without a row saying so); an F10 place has no row, disagrees with its reader row, or its rules have no findings in the goldens at the statuses it names; or a golden differs from the manifest's hash. `--final` is R-9 and R-10 at the end of the SCAT chain.

## Dispositions

| Disposition | Meaning |
|---|---|
| `move` | to be built: the law the place holds becomes a declaration of SCAT's pairing (`coupling.ini`) read by the base's evaluator, in the unit named. The row needs a coupling element (CC-n) and a unit. |
| `moved` | done: the hits of the place are gone from the file. The row needs the new home and keeps its baseline hits, which the file's count is reduced by. The unit that moves it also edits `docs/domain-rules.md` (R-24). |
| `keep` | stays in SCAT with its reason: a call or a name that holds no status literal and no law (it asks the evaluator or the facade), or prose. |
| `left` | stays in SCAT with its reason, because it cannot move without changing the text it emits (R-10, R-26). |
| `process` | the place names process state (the status set, which types carry a status, the role voice): WP5a's, not carved here. |

A place marked `move` is a plan: the unit decides it from the code and may change it, with the row edited and the reason given in `WP5c-review.md`.

## Readers

| ID | Form | Place at U0 | Hits | Disposition | Built as | Unit | New home, or the reason it stays |
|---|---|---|---|---|---|---|---|
| SR-01 | F1 | `ontology/scat.ttl:217` | 2 | moved | CC-3 | U4 | `[th-field-type]` of `coupling.ini` declares the threshold of the field `type`; the annotation left `scat.ttl` |
| SR-02 | F1 | `ontology/scat.ttl:222` | 2 | moved | CC-3 | U4 | `[th-field-status]` of `coupling.ini` declares the threshold of the field `status`; the annotation left `scat.ttl` |
| SR-03 | F1 | `ontology/scat.ttl:227` | 2 | moved | CC-3 | U4 | `[th-field-title]` of `coupling.ini` declares the threshold of the field `title`; the annotation left `scat.ttl` |
| SR-04 | F6 | `ontology/scat.ttl:232` | 2 | moved | CC-3 | U4 | `[th-SCAT-FIELD]` of `coupling.ini` declares the threshold of the field `description`; the annotation left `scat.ttl` |
| SR-05 | F1 | `ontology/scat.ttl:258` | 2 | moved | CC-3 | U4 | `[th-field-narrative]` of `coupling.ini` declares the threshold of the field `narrative`; the annotation left `scat.ttl` |
| SR-06 | F1 | `ontology/scat.ttl:263` | 2 | moved | CC-3 | U4 | `[th-field-node]` of `coupling.ini` declares the threshold of the field `node`; the annotation left `scat.ttl` |
| SR-07 | F1 | `ontology/scat.ttl:333` | 1 | moved | CC-3 | U4 | the property declaration left `scat.ttl`; the thresholds are the `th-field-*` and `th-SCAT-FIELD` sections of `coupling.ini` |
| SR-08 | F5 | `src/scat_tools/checks/attribution.py:96` | 1 | keep | CC-4 | U4 | the call stays and names no status: `Ctx.by_status` is the gate and U4 makes its body ask the evaluator |
| SR-09 | F10 | `src/scat_tools/checks/attribution.py:100` | 3 | move | CC-7 | U6 | wording per rung of the rule's ladder, declared with the pairing; the text emitted is unchanged byte for byte |
| SR-10 | F5 | `src/scat_tools/checks/completeness.py:15` | 1 | keep | CC-4 | U4 | the call to `status_of` stays: a missing or invalid status is not judged, and the supply of a page's status is a process fact, not a law |
| SR-11 | F10 | `src/scat_tools/checks/completeness.py:20` | 2 | move | CC-7 | U6 | wording per rung of the rule's ladder, declared with the pairing; the text emitted is unchanged byte for byte |
| SR-12 | F6 | `src/scat_tools/checks/completeness.py:23` | 2 | moved | CC-3 | U4 | `coupling.graded_field(key)` asks the evaluator whether the field's requirement is in effect at every status (`coupling.ini`) |
| SR-13 | F7 | `src/scat_tools/checks/completeness.py:25` | 1 | moved | CC-4 | U4 | `coupling.tier_at("SCAT-FIELD", status)`: the ladder `ld-SCAT-FIELD` is silent at the least status |
| SR-14 | F9 | `src/scat_tools/checks/ctx.py:45` | 1 | keep | CC-5 | U5 | the parameter name `as_done` stays so that no caller changes (scope default); `Ctx` maps it onto the hypothetical status (SR-70) |
| SR-15 | F9 | `src/scat_tools/checks/ctx.py:47` | 1 | moved | CC-5 | U5 | `Ctx.as_done` (the substituted page) is gone; `Ctx.hypothetical` holds the record and the status the base's evaluator is handed (`coupling.EVALUATOR`, `byoo.coupling.evaluate_as_if`). The two reads of the argument that fed it remain, as SR-70 |
| SR-16 | F4 | `src/scat_tools/checks/ctx.py:98` | 1 | keep | CC-4 | U4 | the marker stays as the gate: `SEVERITY` marks a rule that has a ladder in `coupling.ini`, and `Ctx.severity` then asks the evaluator (`coupling.tier_at`) for the tier |
| SR-17 | F4 | `src/scat_tools/checks/ctx.py:101` | 1 | moved | CC-4 | U4 | `coupling.tier_at(rule, status)` by the rule's ladder; the literal is gone. The read of the page's status that feeds it remains, as SR-67 |
| SR-18 | F11 | `src/scat_tools/checks/ctx.py:139` | 1 | keep | PC-4 | U5 | the definition line of `Ctx.status_of` stays: the one read of a page's status that the evaluator is given as its `status_of` |
| SR-19 | F9 | `src/scat_tools/checks/ctx.py:144` | 1 | moved | CC-5 | U5 | `status_of` answers through the base's substitution (`byoo.coupling.overlay` over the recorded status, for the one hypothetical record); the identity test of the substituted page is gone |
| SR-20 | F9 | `src/scat_tools/checks/ctx.py:145` | 1 | moved | CC-5 | U5 | the literal `done` is gone: the status substituted is `coupling.TOP`, the top of the declared status set, handed to the evaluator |
| SR-21 | F11 | `src/scat_tools/checks/ctx.py:147` | 1 | process | PC-4 | - | the value set of statuses is the process ontology's (DC-13, WP5a); `Ctx.status_of` keeps asking the facade for the set |
| SR-22 | F5 | `src/scat_tools/checks/ctx.py:149` | 1 | keep | CC-4 | U4 | `Ctx.by_status` and its call of `status_of` keep their names; the body asks the evaluator whether the rule applies |
| SR-23 | F5 | `src/scat_tools/checks/ctx.py:152` | 1 | moved | CC-4 | U5 | `Ctx.by_status` asks `Ctx._tier` whether the rule applies, which reads the page's status once (SR-67) and hands it, with the hypothetical status, to the evaluator |
| SR-24 | F5 | `src/scat_tools/checks/ends.py:171` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-25 | F5 | `src/scat_tools/checks/ends.py:177` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-26 | F5 | `src/scat_tools/checks/ends.py:185` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-27 | F5 | `src/scat_tools/checks/ends.py:196` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-28 | F10 | `src/scat_tools/checks/ends.py:229` | 1 | left | PC-14 | U6 | the steps `run set-status draft first, and done after` follow the refusal of `record-edge` at `done`, which is SCAT's operation layer (WP5a). The admissibility table that would yield them is part of SCAT's pairing bundle, which U10 builds after U6; moving the text before that has nothing to read it from. Decided again in U6 from the code (scope, Fix texts) |
| SR-29 | F2 | `src/scat_tools/checks/frontmatter.py:52` | 2 | moved | CC-3 | U4 | `coupling.graded_field(key)`: the evaluator says whether the field's requirement is in effect at every status |
| SR-30 | F11 | `src/scat_tools/checks/frontmatter.py:148` | 1 | process | DC-13 | - | the status value set is the process ontology's; the check reads it from the facade (WP5a) |
| SR-31 | F11 | `src/scat_tools/checks/frontmatter.py:150` | 1 | process | DC-13 | - | the status value set is the process ontology's; the check reads it from the facade (WP5a) |
| SR-32 | F10 | `src/scat_tools/checks/linkpage.py:98` | 2 | left | PC-14 | U6 | the fix steps follow the refusal of `record-statement` at `done`, an operation of SCAT's own process layer; same reason as SR-28 |
| SR-33 | F10 | `src/scat_tools/checks/noedges.py:25` | 1 | left | PC-14 | U6 | the steps that go through `draft` and back follow the refusal of `record-edge` at `done`; same reason as SR-28 |
| SR-34 | F10 | `src/scat_tools/checks/noedges.py:70` | 2 | left | PC-14 | U6 | the fix steps follow the refusal of `record-edge` at `done`; same reason as SR-28 |
| SR-35 | F8 | `src/scat_tools/checks/noedges.py:94` | 1 | moved | CC-3 | U4 | `th-SCAT-NOEDGES` of `coupling.ini`, read through `coupling.tier_at`; the literal is gone. The read of the page's status that feeds it remains, as SR-68 |
| SR-36 | F8 | `src/scat_tools/checks/noedges.py:111` | 1 | left | PC-14 | U6 | passes the top status to `through_draft` as the status its message speaks of; the message is the text of SR-33 and moves with it or not at all |
| SR-37 | F4 | `src/scat_tools/checks/problem.py:15` | 1 | keep | CC-4 | U4 | the marker stays: it names the rules that carry a ladder in `coupling.ini`, and `SEVERITY` and every finding stay as the golden capture says |
| SR-38 | F4 | `src/scat_tools/checks/problem.py:24` | 1 | keep | CC-4 | U4 | `SEVERITY` is derived from `rules.ini` and from the ladders of `coupling.ini` (`coupling.LADDERED`); every finding stays as the golden capture says |
| SR-39 | F1 | `src/scat_tools/checks/rules.ini:86` | 1 | moved | CC-4 | U4 | `[ld-SCAT-FIELD]` of `coupling.ini` (silent, warning, error) |
| SR-40 | F1 | `src/scat_tools/checks/rules.ini:113` | 1 | moved | CC-4 | U4 | `[ld-SCAT-ATTR]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-41 | F1 | `src/scat_tools/checks/rules.ini:171` | 1 | moved | CC-3 | U4 | `[th-SCAT-NOEDGES]` of `coupling.ini` (a threshold at the top status) |
| SR-42 | F1 | `src/scat_tools/checks/rules.ini:186` | 1 | moved | CC-4 | U4 | `[ld-SCAT-TABLE-HEADER]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-43 | F1 | `src/scat_tools/checks/rules.ini:197` | 1 | moved | CC-4 | U4 | `[ld-SCAT-TABLE-ROW]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-44 | F1 | `src/scat_tools/checks/rules.ini:208` | 1 | moved | CC-4 | U4 | `[ld-SCAT-TABLE-TYPE]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-45 | F1 | `src/scat_tools/checks/rules.ini:219` | 1 | moved | CC-4 | U4 | `[ld-SCAT-TABLE-LAYERS]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-46 | F1 | `src/scat_tools/checks/rules.ini:229` | 1 | moved | CC-4 | U4 | `[ld-SCAT-END-NOLINK]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-47 | F1 | `src/scat_tools/checks/rules.ini:239` | 1 | moved | CC-4 | U4 | `[ld-SCAT-END-NOPAGE]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-48 | F1 | `src/scat_tools/checks/rules.ini:249` | 1 | moved | CC-4 | U4 | `[ld-SCAT-END-NOTNODE]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-49 | F1 | `src/scat_tools/checks/rules.ini:259` | 1 | moved | CC-4 | U4 | `[ld-SCAT-LINK-NOTINTABLE]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-50 | F1 | `src/scat_tools/checks/rules.ini:269` | 1 | moved | CC-4 | U4 | `[ld-SCAT-STATEMENT]` of `coupling.ini` (warning, then error at the top status); the `status_*` keys left `rules.ini` |
| SR-51 | F9 | `src/scat_tools/checks/run.py:43` | 1 | keep | CC-5 | U5 | the parameter name `as_done` stays for callers; `_run` hands it on to the context |
| SR-52 | F9 | `src/scat_tools/checks/run.py:46` | 1 | keep | CC-5 | U5 | the parameter name `as_done` stays for callers; `_run` hands it on to the context |
| SR-53 | F9 | `src/scat_tools/checks/run.py:97` | 1 | keep | CC-5 | U5 | `check_page_at_done` keeps its name and signature (R-8); its body names the page as `as_done`, which `Ctx` maps onto the hypothetical status the evaluator is handed (SR-70) |
| SR-54 | F5 | `src/scat_tools/checks/statement.py:14` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-55 | F5 | `src/scat_tools/checks/table.py:275` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-56 | F5 | `src/scat_tools/checks/table.py:290` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-57 | F5 | `src/scat_tools/checks/table.py:294` | 1 | keep | CC-4 | U4 | the call to `ctx.by_status` stays and names no status |
| SR-58 | F12 | `src/scat_tools/tbox.py:43` | 2 | process | PC-3 | - | which page types carry a status is process state (PC-3) declared by the process ontology (WP5a); tbox.py is not in WP5c's regions |
| SR-59 | F1 | `src/scat_tools/tbox.py:50` | 1 | keep | CC-3 | U4 | the TBox facade keeps its attribute values (OD1(a), R-23): the value now comes from `coupling.ini`, the attribute stays |
| SR-60 | F12 | `src/scat_tools/tbox.py:155` | 1 | process | PC-3 | - | which page types carry a status is process state (PC-3) declared by the process ontology (WP5a); tbox.py is not in WP5c's regions |
| SR-61 | F2 | `src/scat_tools/tbox.py:204` | 2 | moved | CC-3 | U4 | read through `coupling.FIELD_THRESHOLDS`, built from `coupling.ini` |
| SR-62 | F3 | `src/scat_tools/tbox.py:208` | 3 | moved | CC-3 | U4 | no default: `coupling.FIELD_THRESHOLDS[key]` raises for a field with no declaration; the facade's attribute is the declared value (SR-69) |
| SR-63 | F12 | `src/scat_tools/tbox.py:281` | 2 | process | PC-3 | - | which page types carry a status is process state (PC-3) declared by the process ontology (WP5a); tbox.py is not in WP5c's regions |
| SR-64 | F12 | `src/scat_tools/tbox.py:291` | 2 | process | PC-3 | - | which page types carry a status is process state (PC-3) declared by the process ontology (WP5a); tbox.py is not in WP5c's regions |
| SR-65 | F2 | `src/scat_tools/tbox_view.py:261` | 1 | keep | CC-3 | U4 | the view prints the facade's `required_from` and the value is unchanged (R-23) |
| SR-66 | F11 | `src/scat_tools/tbox_view.py:263` | 1 | process | PC-4 | - | prints the status set in order from the facade; the set is the process ontology's |
| SR-67 | F4 | `src/scat_tools/checks/ctx.py:101` | 1 | keep | CC-4 | U4 | the read of the page's status that `Ctx._tier` hands to the evaluator, with the hypothetical status when one is held (`severity` and `by_status` both ask `_tier`); split from SR-17 when the literal `done` was moved |
| SR-68 | F8 | `src/scat_tools/checks/noedges.py:94` | 1 | keep | CC-3 | U4 | the read of the page's status that SCAT-NOEDGES hands to the evaluator; split from SR-35 when the literal `done` was moved |
| SR-69 | F2 | `src/scat_tools/tbox.py:208` | 1 | keep | CC-3 | U4 | the facade's `required_from` keyword, which takes the declared threshold; split from SR-62 when the default was removed |
| SR-70 | F9 | `src/scat_tools/checks/ctx.py:47` | 2 | keep | CC-5 | U5 | the two reads of the argument `as_done` that were `self.as_done = as_done`: `Ctx` maps it onto the hypothetical status (the page, `coupling.TOP`); split from SR-15 when the attribute was removed |

## Other hits

| ID | File | Lines at U0 | Hits | Kind | With | Disposition | Reason |
|---|---|---|---|---|---|---|---|
| O-01 | `ontology/scat.ttl` | 15, 16 | 3 | comment | SR-07 | moved | the comment on `requiredFrom` was rewritten without it (the thresholds are in `coupling.ini`) |
| O-02 | `ontology/scat.ttl` | 149 | 1 | definition prose | - | keep | the definition of a concern-affordance pair says `done`; prose of the domain, no read of a status |
| O-03 | `ontology/scat.ttl` | 221 | 2 | definition prose | - | process | the definition of the `status` field lists the status values: vocabulary of the process side (WP5a) |
| O-04 | `ontology/scat.ttl` | 271, 276, 277, 279, 280, 281, 287, 288 | 13 | status vocabulary | - | process | the property, the value set and its three members: process side (WP5a) |
| O-05 | `ontology/scat.ttl` | 302 | 2 | definition prose | SR-07 | moved | the definition of `scat:requiredField` was rewritten (the ACE's requirement) and no longer names the status or `scat:requiredFrom` |
| O-06 | `ontology/scat.ttl` | 334 | 1 | definition prose | SR-07 | moved | the definition of the property left `scat.ttl` with its declaration |
| O-07 | `src/scat_tools/checks/__init__.py` | 12 | 2 | docstring | - | keep | describes `check_page_at_done`, which stays |
| O-08 | `src/scat_tools/checks/attribution.py` | 8 | 2 | docstring | - | keep | describes the rule's behaviour, which the ladder keeps |
| O-09 | `src/scat_tools/checks/attribution.py` | 108, 112, 114, 115, 116 | 6 | fix and message text | SR-09 | move | the text of SR-09: wording per rung (U6) |
| O-10 | `src/scat_tools/checks/attribution.py` | 168, 171, 200, 201 | 4 | the `stub` operation | - | keep | `scat stub` is an operation, not a status |
| O-11 | `src/scat_tools/checks/completeness.py` | 1 | 1 | docstring | - | keep | docstring that describes the rule, which the ladder keeps true |
| O-12 | `src/scat_tools/checks/completeness.py` | 26 | 1 | comment | SR-13 | moved | the comment on the silent rung went with SR-13 |
| O-13 | `src/scat_tools/checks/completeness.py` | 35, 38, 40, 41, 42 | 6 | fix and message text | SR-11 | move | the text of SR-11: wording per rung (U6) |
| O-14 | `src/scat_tools/checks/ctx.py` | 7 | 1 | import | SR-37 | keep | the import of the marker stays with the marker (SR-16) |
| O-15 | `src/scat_tools/checks/ctx.py` | 96 | 1 | docstring | SR-16 | moved | the docstring of `severity` was reworded with it, without the status words |
| O-16 | `src/scat_tools/checks/ctx.py` | 142 | 2 | docstring | SR-20 | moved | the docstring of `status_of` was reworded with it (U5), without the literal |
| O-17 | `src/scat_tools/checks/dangling.py` | 55 | 1 | docstring | V-3 | keep | describes the typeless variant |
| O-18 | `src/scat_tools/checks/dangling.py` | 109, 113, 121 | 3 | docstring, comment and the `stub` operation | - | keep | `scat stub` is an operation, not a status |
| O-19 | `src/scat_tools/checks/ends.py` | 75 | 1 | the `stub` operation | - | keep | `scat stub` is an operation, not a status |
| O-20 | `src/scat_tools/checks/fixes.py` | 23, 25 | 3 | the `stub` operation | - | keep | `scat stub` is an operation, not a status |
| O-21 | `src/scat_tools/checks/linkpage.py` | 95, 97 | 3 | fix and message text | SR-32 | left | the fix and message text of SR-32, left with it for the reason given there |
| O-22 | `src/scat_tools/checks/noedges.py` | 1 | 1 | docstring | - | keep | docstring that describes the rules, which the declarations keep true |
| O-23 | `src/scat_tools/checks/noedges.py` | 23, 28, 30, 31 | 6 | fix text and docstring | SR-33 | left | the fix text and docstring of SR-33, left with it for the reason given there |
| O-24 | `src/scat_tools/checks/noedges.py` | 67, 69 | 3 | fix text | SR-34 | left | the fix text of SR-34, left with it for the reason given there |
| O-25 | `src/scat_tools/checks/noedges.py` | 77 | 1 | the `stub` operation | - | keep | `scat stub` is an operation, not a status |
| O-26 | `src/scat_tools/checks/noedges.py` | 128 | 1 | message text | SR-35 | left | the finding says the narrative is `done` and tells no edge; the rule has one rung (the top), so there is no wording per rung to declare, and the text is emitted unchanged |
| O-27 | `src/scat_tools/checks/problem.py` | 13, 14, 22 | 4 | comments | SR-37 | moved | the comments on the marker were reworded without the status words |
| O-28 | `src/scat_tools/checks/run.py` | 5, 6, 89, 90 | 5 | docstrings | - | keep | describe `check_page_at_done`, which stays |
| O-29 | `src/scat_tools/checks/table.py` | 3 | 2 | docstring | - | keep | describes the rules' ladder, which the declaration keeps true |
| O-30 | `src/scat_tools/checks/text.py` | 84, 101 | 3 | the `stub` operation | - | keep | `scat stub` is an operation, not a status |
| O-31 | `src/scat_tools/checks/vaultwide.py` | 25 | 1 | configuration choice text | - | left | the text of a configuration choice says `done`; emitted byte for byte, and it is about the vault's attribution mode, not a coupling |
| O-32 | `src/scat_tools/guides/capture.md` | 4 | 1 | guide prose | - | keep | prose; holds no reader |
| O-33 | `src/scat_tools/guides/code.md` | 7 | 1 | guide prose | - | keep | prose; holds no reader |
| O-34 | `src/scat_tools/guides/plan.md` | 7 | 2 | guide prose | - | keep | prose (the `stub` tool); holds no reader |
| O-35 | `src/scat_tools/guides/synthesise.md` | 7 | 1 | guide prose | - | keep | prose (the `stub` tool); holds no reader |
| O-36 | `src/scat_tools/mcp_server/prompts.py` | 52, 55, 85, 89, 98, 100, 102, 111, 126, 129, 134, 139, 147, 159 | 19 | role voice | - | process | what the assistant may and may not do at `done` and `stub`: the process side's voice (WP5a) |
| O-37 | `src/scat_tools/checks/frontmatter.py` | 63, 66, 67 | 3 | status vocabulary in fix options | V-1 | left | see V-1 in the F10 places |
| O-38 | `src/scat_tools/checks/frontmatter.py` | 160, 162 | 2 | status vocabulary in fix options | V-2 | left | see V-2 in the F10 places |
| O-39 | `src/scat_tools/checks/dangling.py` | 56 | 1 | born-with status | V-3 | left | see V-3 in the F10 places |

## F10 places

The places of `WP5b-review.md` R-18 (R-10): the six readers of form F10 and the three places that write the status vocabulary into fix options. `Rules` are the rules whose findings carry the text; `Statuses` are the goldens in which each of them must have findings, so that the wording on both sides of the status is captured (the script reads `golden/manifest.json`). `tests/coupling/test_scat_oracle.py -k fix_text` (U4, U6) compares the text itself.

| ID | Place at U0 | Rules | Statuses | Disposition | Reason (V rows) |
|---|---|---|---|---|---|
| F10-SR-09 | `src/scat_tools/checks/attribution.py:100` | SCAT-ATTR | draft, done | move | the row SR-09 |
| F10-SR-11 | `src/scat_tools/checks/completeness.py:20` | SCAT-FIELD | draft, done | move | the row SR-11 |
| F10-SR-28 | `src/scat_tools/checks/ends.py:229` | SCAT-LINK-NOTINTABLE | draft, done | left | the row SR-28 |
| F10-SR-32 | `src/scat_tools/checks/linkpage.py:98` | SCAT-LINKPAGE | draft, done | left | the row SR-32 |
| F10-SR-33 | `src/scat_tools/checks/noedges.py:25` | SCAT-NOEDGES, SCAT-LINK-NOTINTABLE | done | left | the row SR-33 |
| F10-SR-34 | `src/scat_tools/checks/noedges.py:70` | SCAT-UNCODED | draft, done | left | the row SR-34 |
| F10-V-1 | `src/scat_tools/checks/frontmatter.py:63-67` | SCAT-FM-REQUIRED | done | left | The fix options of a missing `status` name the three statuses, each with a reason ("just started", "being written", "finished; the tool judges the page as done first and refuses while it would fail"). The wording per status is SCAT's lifecycle vocabulary; the process ontology is WP5a's file and has no field for wording per status, and adding one is outside WP5c. The text is emitted unchanged. |
| F10-V-2 | `src/scat_tools/checks/frontmatter.py:160-162` | SCAT-FM-STATUS | invalid | left | The fix options of a misspelt `status` name the three statuses with a reason; same reason as V-1. |
| F10-V-3 | `src/scat_tools/checks/dangling.py:56` | SCAT-LINK-DANGLING-BODY | done | left | The born-with status `stub` written by the typeless-file fix is the least status of the set; a pairing's choice of the status a new page is born with is process state (WP5a, the stage that creates a page). The text is emitted unchanged. |

## Hits by file at the baseline

`Hits` is every token hit of `docs/domain-rules.py` in the file at U0: the readers and the other hits above add up to it.

| File | Hits |
|---|---|
| `ontology/scat.ttl` | 35 |
| `src/scat_tools/checks/__init__.py` | 2 |
| `src/scat_tools/checks/attribution.py` | 16 |
| `src/scat_tools/checks/completeness.py` | 14 |
| `src/scat_tools/checks/ctx.py` | 17 |
| `src/scat_tools/checks/dangling.py` | 5 |
| `src/scat_tools/checks/ends.py` | 6 |
| `src/scat_tools/checks/fixes.py` | 3 |
| `src/scat_tools/checks/frontmatter.py` | 9 |
| `src/scat_tools/checks/linkpage.py` | 5 |
| `src/scat_tools/checks/noedges.py` | 18 |
| `src/scat_tools/checks/problem.py` | 6 |
| `src/scat_tools/checks/rules.ini` | 12 |
| `src/scat_tools/checks/run.py` | 8 |
| `src/scat_tools/checks/statement.py` | 1 |
| `src/scat_tools/checks/table.py` | 5 |
| `src/scat_tools/checks/text.py` | 3 |
| `src/scat_tools/checks/vaultwide.py` | 1 |
| `src/scat_tools/guides/capture.md` | 1 |
| `src/scat_tools/guides/code.md` | 1 |
| `src/scat_tools/guides/plan.md` | 2 |
| `src/scat_tools/guides/synthesise.md` | 1 |
| `src/scat_tools/mcp_server/prompts.py` | 19 |
| `src/scat_tools/tbox.py` | 14 |
| `src/scat_tools/tbox_view.py` | 2 |

## Golden captures

Taken at `dev` 770df442 with the check code unchanged, by one command (the same command with `--check` compares instead of writing, and `tests/coupling/test_coupling_build_docs.py` runs it):

```
uv run --frozen --package scat-tools python tests/coupling/capture_findings.py
```

Input is the corpus of WP5b's differential test (`tests/domain/data/scat_corpus.json.gz`, 2677 calls over 1667 distinct vaults: every call of the checks that SCAT's suite makes). Output, in `tests/coupling/golden/`, is the findings with every field SCAT reports (rule id, severity, file, line, column, field, where, message, repeat, the fix as data and the rendered text):

- `recorded.json.gz`: each recorded call replayed as recorded (including every call that judges a page as done, R-8).
- `status-stub`, `status-draft`, `status-done`, `status-invalid` `.json.gz`: for each distinct vault, every page that has a `status:` line in its front matter is given that status (`invalid` is the word `bogus`) and the whole vault is checked. Pages with no `status:` line stay as they are and stand for the missing status.
- `manifest.json`: the sha-256 of the corpus and of each golden, the counts, and for each golden the findings by rule and the number of distinct fix texts by rule (the F10 coverage the script reads).

The output is deterministic (strings tabled in first-seen order, sorted keys, no gzip timestamp); two runs give the same bytes. U4 to U6 compare their findings with these files (`tests/coupling/test_scat_oracle.py`, R-7, R-8, R-10).

## Counts

<!-- counts:begin -->
```
readers in the map: 70 (move 2, moved 30, keep 25, left 5, process 8)
other-hit rows: 39 (move 2, moved 7, keep 19, left 8, process 3)
F10 places: 9 (move 2, moved 0, keep 0, left 7, process 0)
token hits: 206 at the baseline, moved 55, expected now 151
```
<!-- counts:end -->

## Flags

1. **`scat.ttl:302` and R-9.** Resolved in U4 (the ACE's requirement at the U0 review): the definition of `scat:requiredField` was rewritten and no longer names the status or `scat:requiredFrom` (O-05, `moved`), and `scat.ttl` has no `scat:requiredFrom` left.
2. **The four admissibility-driven fix texts** (SR-28, SR-32, SR-33, SR-34, with SR-36) are `left` here because the admissibility table that would yield "go through `draft` and back" is part of SCAT's pairing bundle (U10), which comes after U6. If U6 finds a path, the rows change and the review says so.
3. **V-1 to V-3** name statuses in fix options and are `left`: moving them needs wording per status in the process ontology (WP5a's file).
4. **`prompts.py`** (14 places, 19 hits) is role voice and listed `process`; it is not in WP5c's regions.
