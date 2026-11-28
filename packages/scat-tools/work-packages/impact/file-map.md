# File map

Kept by the change consultant (`.claude/agents/change-consultant.md`). For each package in flight, the files it owns.
The PM checks a unit's blast zone against this map before dispatch; an overlap is reported at once. Refreshed on
2026-11-26 at `dev` 6183e29 (WP23 accepted, D-143), from `work-packages/plan.md`, `board.md`, the scopes `WP24.md` to
`WP26.md` and `impact/WP23.md`, `impact/WP24.md`. It was stale since WP17 (2026-11-25). Words follow `GLOSSARY.md`. Paths
are in `scat-kg-tools` unless a repository is named.

## Packages in flight

Nothing on `dev` is owned by a unit now. WP1 to WP23 are accepted or merged; WP22 and WP23 are on `dev` (D-141, D-143).
The remote branches `wp17/build`, `wp18/build`, `wp20/build`, `wp20/u2` to `u8` are 0 commits ahead of `origin/dev`
(merged; delete at the next branch clean-up). The spikes `spike/analysis`, `spike/chat-path`, `spike/layout`,
`spike/node-pages`, `spike/obsidian-plugin` are never merged and own `research/` folders only.

| Package | State | Owns (files) |
|---|---|---|
| WP20-UC1 chat-path UA-A | queued, waits on the chief engineer's sitting | `acceptance/` (new reports only); no source file. PM-only: `board.md`, `metrics.jsonl`. |
| WP24 node-page help and merge | built, in acceptance (WP25 and WP26 remain after it) | By map `impact/WP24.md`: `src/scat_kg/views.py` (or new view modules), `src/scat_kg/ops/merge.py` (new), `src/scat_kg/__init__.py`, `cli.py`, `src/scat_kg/mcp_server/{server,prompts}.py`, `contracts/{assistant,page-contracts,architecture,machine-interface}.*`, `skills/scat-coding/SKILL.md`, `docs/{norms,coding,analysis}.md`, `docs/reference/{cli,api,mcp}.md`, `acceptance/reviewers-guide.md`, `research/node-pages/` (new vault), tests (`tests/views/`, `tests/ops/`, `tests/mcp_server/`, `tests/skills/`, `tests/docs/test_norms.py`, `test_mcp_tools.py` `TOOLS`, schema tests), `GLOSSARY.md` and `MISSION.md` G4 only by an ACE call. |
| WP25 docs: coding approaches, facilitating (C14, C15) | not scoped; after WP23 and WP24 | Expected: `mkdocs.yml`, `docs/{coding,chat-path,ide,leave-no-trace,planning,facilitate-scenarios,facilitate-architectures}.md`, new pages, `docs/assets/`. |
| WP26 prompt-residue sweep and user-test loops | draft scope; after WP25 | Every user-facing page, the skill text, CLI help and messages, template pages (`wp26/template`), `acceptance/`. |

PM-only files for every package: `work-packages/board.md`, `work-packages/metrics.jsonl`. ACE-only: `decisions/log.md`,
`work-packages/plan.md`, `candidates.md`, `pyproject.toml`, `uv.lock`.

## Files owned by no package

`decisions/log.md` (append only), accepted readouts under `research/` (`research/node-pages/` gains a vault under WP24
only), `acceptance/reports/` (past reports; new ones are added), `work-packages/WP1.md` to `WP23.md` and the `RS` scopes,
`MISSION.md` and `GLOSSARY.md` (changed only by the chief engineer's merge or an ACE-logged call), `ORG.md`, the agent
role files, the template repository (WP26 only).

## Overlaps found

| Files | Between | Kind | Recommendation |
|---|---|---|---|
| `docs/coding.md`, `docs/planning.md`, `docs/facilitate-*.md` | WP24, WP25 | shared | WP24 first (plan order); WP24 limits itself to the node-page lines in `coding.md` and `analysis.md`. WP25 branches from WP24's merge. |
| `docs/*`, `skills/scat-coding/SKILL.md`, `mcp_server/prompts.py`, CLI help | WP24, WP26 | shared | WP26 sweeps what WP24 wrote; WP26 starts after WP25. No parallel run. |
| `contracts/assistant.md`, SKILL.md, `prompts.RULES` | units inside WP24 | same text in three files | One unit at a time; the drift tests join them. |
| `cli.py`, `server.py`, `__init__.py`, `machine-interface.*`, `docs/reference/*` | units inside WP24 | serialised | Each unit adds its entry after the last is merged (the WP17 rule). |
| `MISSION.md` G4 | WP24 | amendment | The chief engineer's mission; ACE rules whether merge is inside G4 before approval. |
| `tests/docs/conftest.py` `TEMPLATE_COMMIT` | WP24 snippets, WP26 template fixes | pin | Moves only with a template commit; WP24 does not touch the template. |

## Ordering rules inside WP24 (files two units write)

| File | Writers, in order |
|---|---|
| `src/scat_kg/cli.py`, `__init__.py`, `mcp_server/server.py` | evidence, copy-share, merge, review view |
| `contracts/machine-interface.*`, `docs/reference/*` | the same order; the unit adding an operation writes its entry |
| `contracts/assistant.md`, SKILL.md, `prompts.py` | rules and prompt unit (A), then the merge and review rules unit (B) |
| `docs/norms.md`, `contracts/page-contracts.md` | norm unit only |

## Branch check at 6183e29

`git diff --stat origin/dev...<branch>` for every remote branch: the merged unit branches show nothing; the five spikes touch
`research/` only (plus old copies of `impact/file-map.md` and `impact/WP16.md` on `spike/chat-path`, never merged: no
conflict). `spike/node-pages` holds RS4's notes (throwaway `merge.py` rewrites links in every page, contributor and index
pages included: not to be carried into the tool). No overlap with a unit of WP24.


## WP41 to WP52 (the last-mile run; D-254)

Added by the PM, 2026-11-28, from the impact maps `WP41.md` to `WP50.md` and the scopes `WP31`, `WP51`, `WP52`. The planned order:
**WP41 → WP42 → WP43 → WP44 → WP46 → WP50 → WP45 → WP47 → WP31 → WP49 → WP48 → WP51 → WP52.** Every package runs alone on `dev`
(no two in parallel on the same file); each rebases on the last. Paths are in `scat-tools` unless the template is named.

### Who edits what (files two or more packages write)

| File or area | Packages, in the planned order | Handled by the order? |
|---|---|---|
| `ontology/scat.ttl` | 41 (class), 42 (strip), 44 (link class), 46 (claim-type values) | Yes. 42's provenance test must allow the rows 44 and 46 add: written into WP42's defaults |
| `src/scat_tools/checks/`, `contracts/rule-catalogue.md`, `machine-interface.schema.json` | 41, 43, 44 (one guard), 46 (field rule), 49 (review) | Yes. 46 must not touch `checks/mention.py` (43 removes it) |
| `views.py`, `cli.py`, `mcp_server/server.py`, `__init__.py`, `machine-interface.*` | 41, 43, 44, 46, 45 (stage commands) | Yes, serialised (the WP17 rule). 46's filter must cover 44's recurrence view: **not in WP46's text; added to its defaults** |
| `contracts/assistant.md`, `skills/scat-coding/SKILL.md`, `mcp_server/prompts.py`, template `AGENTS.md` and `.claude/skills/scat-ide-setup/SKILL.md` (the assistant's rules, four copies) | 41, 43, 44 (slot guidance), 50 (pointer), 45 (stage text), 47 (one source, sync script), 31 (habits) | Yes, if each keeps what came before; the drift tests and, after 47, `sync_assistant.py` catch an undo. 47 and 31 come late on purpose |
| `contracts/lifecycle.md` | 44 (tool lists), 45 (six stages, moves), 47 (who sets status) | Yes |
| `contracts/architecture.md`, `docs/architecture.md` | 41, 50 (pointer), 47 (one file; actant tables) | Yes. 50 and 47 touch the same table: 50 adds the pointer, 47 renames the rest |
| `mkdocs.yml` (nav) | 41, 42 (provenance page), 44?, 46 (page rename), 50 (roles page), 47 (architecture), 48 (regroup by stage) | Yes: 48 last |
| `docs/` pages (the same page by many) | 41, 43, 44, 46, 50, 45, 47, 49, 48 | Yes: 48 is last and rewrites; each earlier package edits only its own lines |
| `docs/reference/{api,cli,mcp,terms}.md` | 41, 43, 44, 46, 45, 47, 49, 48 | Yes (samples are run by the docs tests, so each package must keep them green) |
| `docs/reference/terms.md`, `glossary.yml`, `GLOSSARY.md` (word cap 910) | 41, 44 (`link`), 45 (`synthesise`), 46 (`claim type`), 47 (`assistant`), 48 (core terms) | Order handles the edits, **not the cap**: 48 raises it by an ACE-logged call (WP48 defaults) |
| The template (`origin/dev`) and `TEMPLATE_COMMIT` / the tools pin | 41 (folder, key), 43 (`scat.toml` caps), 44 (notebook, skill), 46 (narratives), 45 (`lifecycle.toml`, skill), 50 (`AGENTS.md`, skill), 47 (`AGENTS.md`), 31 (skill), 48 (`README.md`) | Yes, if each package's template change is its own branch off the template's `dev` and is merged before the next package starts; **the pin moves once per package. 52 checks the final pin** |
| `tests/docs/conftest.py`, `tests/docs/test_terms.py`, `test_chat_guides.py` | 41, 44, 45, 46, 48 | Yes |
| `research/node-pages/`, `research/range/` fixtures | 41 (folder), 46 (field), 44 (merge input) | Yes |
| `acceptance/` live files (`briefs/`, `personas/`, `walkthrough-*.md`, `reviewers-guide.md`) | 41 (folder, key only), 46 (`walkthrough-manual.md`), 48 (step words), 51 (briefs, report template, new reports), 52 (reviewers-guide rewritten) | Yes. 41 to 48 edit only the lines the maps name; 51 rewrites the briefs; 52 replaces the guide |
| `MISSION.md` | 41, 46 (words), 48 (stale lines) | **Not by a package**: the chief engineer's, rebased after the merge of #9; the ACE logs any call |
| `decisions/log.md`, `board.md`, `metrics.jsonl`, `work-packages/candidates.md` | every package | Append-only or PM-only; one at a time |
| `.github/workflows/ci.yml` | 47 (one step), 52 (checked) | Yes |

### Overlaps the order does not handle (flagged; each has a stated resolution)

1. **WP50 before WP45.** The roles page covers six stages (D-235), but `contracts/lifecycle.md` and its consistency test hold five until WP45. Resolution *(default, PM)*: WP50's test reads the stage names from the page's own table; WP45 adds the three-way agreement test (WP50 defaults).
2. **WP46's filter and WP44's recurrence view.** WP46 comes after WP44 and its text names no recurrence view. Resolution: WP46 defaults say the recurrence view takes the filter.
3. **WP42's provenance test and the terms WP44 and WP46 add.** A test fixed to the TTL at the revert tag would fail on a new row. Resolution: WP42 defaults allow later rows.
4. **The terms page's word cap (910)** is shared by 41, 44, 45, 46, 47, 48. The order does not stop it being exceeded earlier than WP48. Resolution: the PM watches the count at each merge; raising it is an ACE-logged call, made once, in WP48.
5. **The template pin chain.** Nine packages move the pin. A failed template merge leaves `TEMPLATE_COMMIT` behind the next package's expectation. Resolution: no package starts until the previous one's template commit is on the template's `dev` and the pin is on `dev`.
6. **WP41 and the chief engineer's mission merge (#9).** `MISSION.md` carries the old word. Resolution: not edited by WP41; the PM lists the lines for the ACE's call after the merge.
7. **WP49 after WP31.** The habits (31) relay fix instructions that 49 may reword. Resolution: 49 runs the drift tests and the P-probes that touch fix text (a short list in its review table); no change to the order.
8. **WP31's scope names `src/scat_kg`.** The package was renamed `scat_tools` (WP37). Resolution: the WP31 Amendment corrects the path.
9. **WP47 and WP50 both touch lines with "authority".** Resolution: WP50 writes none of the word and points; WP47 retires the remaining ones in the server's strings and the docs.
10. **WP51 and WP52 depend on the whole docs set.** Findings from WP51 are trims on top of WP48's pages; WP52's public-content sweep runs after WP51's fixes, and the final pin check last.
