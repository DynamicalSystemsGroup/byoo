# WP21 — Scope of work: the documentation site's scope

| | |
|---|---|
| **Status** | DRAFT (28 Dec 2026, 01:44, by the PM). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP21-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP21-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP21-decisions.md`. The chief engineer's own act is his merge of milestone M6's pull request, which closes phase 0 |
| **Mission** | `MISSION-3.md`: G9, D-4, R-14, and its defaults on the glossary's move and on the diagrams; the closing plan's WP21 row and its section 1 (`work-packages/MISSION-2-closing-plan.md`); Mission 2's documentation survey (`notes/mission-2/audits/docs.md`); WP19's hand-over rows (`work-packages/WP19-carve-list.md`, "Hand-off to the documentation") |

## Purpose

Mission 3 builds a documentation site (phase 6, D-9) for four audiences: designers, players, governance and the custodian. Before that, phase 5's examples and guides need to know where their pages go, and WP19 has already handed the documentation four concepts that left the design (contexts of use, the crew-station picture, the custodian's duties, building an emulated world). No code for the site starts before its design is accepted (R-18), and the first design step is phase 6's own opening sprint. This package gives that sprint its input: the site's information architecture by audience, the minimum first release, what is generated and from what, the checks the build must pass, and where every concept the closing plan and WP19 handed over will live. It writes no site. It also does the one piece of phase 0 that the mission's defaults assign to the documentation source and that no other package owns (WP20 leaves it out): moving the approved glossary and its crosswalk to where the site will read them (OD1). The closing plan's WP21 row says the package writes no code; this scope departs from it in two small ways, a test of the record (D-2) and the move's edit of `scripts/check.sh` (D-3), and says so here.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| Q3 | the `dev` head when the first unit branches | The state the scope record is written against. The move unit waits for WP20's acceptance, because WP20's approved scope, its terms file and its test of the replacement terms read the glossary's sections 8 and 9 by the old path; its readers are recomputed when the move unit starts |

## Goals

- **G1. An information architecture by audience.** The site's tree is laid out, in the Diátaxis quadrants (tutorials, how-to guides, explanation, reference) for designers, players, governance and the custodian (mission G9), in the glossary's words. Each page has its audience, its quadrant, what feeds it (existing paths, or the phase that writes its source), whether it is generated, and the phase that writes it.
- **G2. A minimum first release.** The smallest set of pages that meets the mission's D-9, R-11, R-14 and R-21 (a guide for each preconfigured game, run as a test) and phase 6's acceptance, with the later pages marked as later.
- **G3. What is generated, and from what.** Each generated page (the API reference, the crosswalk, the slot and hookup contracts, the design records' glossaries and requirements trace, the listing views the seat-view figures come from, the example gallery, the command-line and MCP reference) names its source, its generator and where the generator lives, and the byte-for-byte or strict check that keeps it current, and the phase that builds it. The approved glossary is not generated: its page includes it as it is, with a check that the page equals its source.
- **G4. Every handed-over concept has a page.** Each of the closing plan's 18 concepts and each row of WP19's hand-off has a page of the tree or a stated reason that it is not documentation; the examples (mission D-5, D-8, and the R-20 table of each game's world model, rules and profile), the template game (D-13) and the live-application loop (G11: CI/CD, and CA/CP for players and governance) have theirs.
- **G5. The checks the build must pass.** The strict build, the docstring lint, the guides' code run as tests and the link check are each stated with where it runs (`scripts/check.sh --full` and CI's checks job), what it needs and the phase that adds it. Nothing is configured now (mission R-18).
- **G6. The approved glossary and its crosswalk are in the documentation source.** They move, with their history, to `docs/vocabulary/`, with the site's page for each named, every live reader of the old paths updated, and each old path that history cites left as a pointer. The three figures of `docs/images/` are already where the mission's default puts them and stay.

## Non-goals

- Building the site, configuring MkDocs, writing any page, a generator or a check of the site's build (phase 6, after the opening sprint's design is accepted). The sprint's design is recorded in the mission's D-6 and D-12, extended; this record is only its input.
- Choosing among tools. The mission fixes MkDocs, Material and mkdocstrings (R-14); anything else the site needs (a link checker, a gallery, versioned docs) is a recorded trade study of phase 6's sprint (R-18), and this scope only lists what the checks must do.
- Publishing the site, and hosting it (his acts; mission non-goal). Versioned documentation is a later page and a phase 6 trade study.
- Changing the glossary or editing the crosswalk's content: both move as they are. The renaming of code and records is WP20's, and the words of the glossary are the chief engineer's.
- A graphical interface or a hosted service (mission non-goals).
- Merges to `main`, tags, releases and settings: the chief engineer's.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The scope record**, `notes/mission-3/documentation-scope.md`: the audiences; the tree; the page table (page, audience, quadrant, fed by, generated, phase, first release); the first release; the concept map (the closing plan's 18 concepts and WP19's hand-off rows to pages); what is generated and from what; the checks; the sources that move; the questions phase 6's opening sprint must answer | G1 to G5 |
| D-2 | **The check of the record**, `tests/scripts/test_documentation_scope.py`: reads the page table and the concept map and fails on a page without an audience, quadrant, source or phase; a source path that does not exist; a concept without a page or a reason; an audience that lacks a tutorial or how-to page, or an explanation page; a first release that leaves out a mission requirement's page (D-9's generated reference, glossary and crosswalk; R-11's served example, command line and image; R-14's strict build and tested guides; R-21's three guides); and a generated page without its source, its generator's path (existing, or the phase that writes it) and its check | G1, G3, G4 |
| D-3 | **The move**: the approved glossary (to `docs/vocabulary/glossary.md`) and the crosswalk folder (to `docs/vocabulary/crosswalk/`, so that the glossary's relative link to it holds) moved with `git mv`; a one-line pointer at `notes/mission-2/glossary-draft.md` and a `README.md` pointer in `notes/mission-2/crosswalk/`, which the history records cite; every live reader updated (`scripts/check.sh` runs the crosswalk build by path); the checks green. The vocabulary check's allow table (WP20) takes the moved files if its scan reaches `docs/` | G6 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The page table gives every page an audience from {designer, player, governance, custodian, all}, a Diátaxis quadrant, the paths or the phase of its source, a generated flag and the phase that writes it, and each of the four audiences has at least a how-to or a tutorial and an explanation page | D-2's test |
| R-2 | The first release is a marked subset of the table that covers the mission's D-9 (generated API reference, glossary and crosswalk), R-11 (a served example, with its command line and its image), R-14 (strict build; code in guides run as tests) and R-21 (a guide for each of the three preconfigured games) | D-2's test; the record's coverage table |
| R-3 | Each of the closing plan's concepts 1 to 18, and each row of WP19's hand-off table (concepts 1, 3, 5 and 10), appears in the concept map with a page, or with a stated reason it is not documentation | D-2's test against the closing plan's table and the carve list's hand-off table |
| R-4 | Each generated page names its source file, its generator (existing, with its path, or to be written, with the phase), and its check; every existing generator it names exists at its path, and each keeps its own currency check (a `--check` or a test; the glossary renderers' is a test) | D-2's test for the paths; `scripts/check.sh --full` for the checks |
| R-5 | Each build check of G5 is stated with where it runs, what it needs and the phase that adds it, and none is configured by this package (`mkdocs.yml` and a `docs` dependency group do not exist after it) | A listing of the tree; the record's table |
| R-6 | The glossary and the crosswalk are at their new paths and `git ls-files docs/images` is the three figures; every tracked file outside the history set (`work-packages/**`, `MISSION-2*.md`, `MISSION-3.md`; `notes/directions/` is a live reader to update) that named an old path names the new one, and the pointers exist; no path created under `docs/` is a deleted row of `work-packages/WP18-pruning-list.md`; the crosswalk's `--check`, the vocabulary check and `scripts/check.sh --full` pass; `git log --follow` reaches each moved file's history | The checks named; `tests/scripts/test_pruning_list.py`; `git log --follow` on each moved file; a search of tracked files for the old paths, outside the history set |
| R-7 | The record's prose uses the glossary's words (audiences are designers, players, governance and the custodian; no *operator*, *socket* or *instance* outside quotation), no word of section 8 in the retired sense and no name of section 9; and it says plainly that the first mission's engine and documentation it draws on are read at `b19acf7a` and at `f2d8fcec`, the last commit before the pruning, and are not in the tree | A fresh vocabulary review of the record by sense; the record's source list |
| R-8 | The method holds as in WP19: units of about 600 lines or fewer, test first with red and green runs pasted, each reviewed fresh, a `ci/<unit>` branch run green before merge to `dev` and `dev` green after, no merged worktree or unit branch left, no package or unit id in added source lines, no `Co-Authored-By` or 'generated by' line | `git log` and the units' reports; `scripts/check.sh` (`--full` at each gate); CI |

## Definition of good

- A designer, a player, the custodian and a member of governance can each find their path through the site on one page of the record, and phase 6's opening sprint can start from the record without re-surveying.
- The first release is small enough to build in phase 6 and complete enough that every preconfigured game has its guide.
- A page is generated wherever its source is already structured data, so that the docs cannot say what the specification does not.

## Definition of good enough

- D-1 to D-3 delivered; R-1 to R-8 met with the evidence listed.
- `scripts/check.sh --full` and CI on `dev` green.
- A fresh review of the whole package, bounded to R-1 to R-8, finds no open defect.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. The package then waits for milestone M6, the chief engineer's merge.

## Suggested units (the PM's call after approval; not a requirement)

- **U0**: Q3; the record's skeleton from Mission 2's survey (`notes/mission-2/audits/docs.md`) recast in the glossary's words and the mission's audiences; the checker, test first; the page table with its sources.
- **U1**: the concept map (the closing plan's 18 concepts and WP19's four rows), the generated pages' table, the first release.
- **U2**: the build checks' table and the questions for phase 6's sprint; the fresh vocabulary review of the record.
- **U3** (after WP20's acceptance): the move (D-3), test first: the readers of the old paths, then the move, then the checks.

Each unit is small. The record is about 400 lines.

## Blast radius

Owned: `notes/mission-3/documentation-scope.md`, `tests/scripts/test_documentation_scope.py`, and for the move the glossary draft and `notes/mission-2/crosswalk/` and the live files that name their paths: at the draft `.claude/agents/pm.md`, `AGENTS.md` (path only), `notes/directions/README.md`, `notes/directions/glossary-complex-example.md`, `pyproject.toml` (a comment) and `scripts/check.sh` (the one reader by path), with whatever WP20 adds (its test and terms file), recomputed when the move unit starts; `work-packages/` for this package's own records. Not owned: `MISSION-3.md` (approved: its path resolves through the pointer), the history records (13 files cite the old paths; the pointers are the only change), WP20's renaming, the content of `spec/` and `tests/` beyond the paths the move names, and anything outside the repository.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **The audiences** are the mission's four (designers, players, governance, the custodian) and "all"; Mission 2's survey called players *operators* and governance *command*, and the record uses the glossary's words.
2. **The tree** starts from Mission 2's survey (Home; three tutorials; how-to guides by audience; explanation; examples; reference) as the record's starting point, changed where the mission changed it: the guides for the three preconfigured games (R-21), the template game's CI/CD and CA/CP guide (D-13, R-19), the contexts-of-use page without a mode, and the reference's contract pages by slot and hookup.
3. **The record lives** at `notes/mission-3/documentation-scope.md`, beside the code inventory, because it is a design input, not documentation; phase 6's opening sprint takes it as its input and records its design in D-6 and D-12, and what the site keeps moves into the site's own source.
4. **The page table is Markdown** in the record, with fixed columns, read by the checker; paths in "fed by" are repository paths, or `phase N` for a source that does not yet exist.
5. **First-mission documentation** (`docs/guide/`, `docs/reference/generate.py`, `docs/release/`, deleted in `9b35fa06`) is read at `f2d8fcec`, the commit before the pruning, as `work-packages/WP18-pruning-list.md` says, for the shape of its pages and its generate-and-diff pattern; nothing is copied back.
6. **The move's paths and order.** The glossary goes to `docs/vocabulary/glossary.md` (the word *draft* does not travel; it is the approved glossary) and the crosswalk folder to `docs/vocabulary/crosswalk/`, by `git mv`, with the glossary's one relative link left valid and no edit to its content. The destinations avoid `docs/reference/` and `docs/glossary/`, which WP18's pruning list records as deleted and its kept test refuses to see again. The crosswalk's build script moves with its source and keeps its `--check`; phase 6's configuration excludes the script and the Turtle file from the published site (`exclude_docs`, a question on the sprint's list). Pointers: a one-line file at the glossary's old path and a `README.md` in the old crosswalk folder, because history cites `glossary-draft.md` (10 times), `crosswalk/build.py` (8), `crosswalk/sources.md` and the folder. The move waits for WP20's acceptance (Reference commit). WP20 does not do the move, and its sentence on the architecture review is read as concerning the stale status lines.
7. **What is generated** follows Mission 2's survey and the inventory, corrected for what the approved glossary changed: the glossary page is the moved approved glossary, included as it is, with a check that the page equals its source (the glossary is hand-written and changed only by the chief engineer's ruling); the crosswalk page from its Turtle file by `crosswalk/build.py`; the design records' glossaries and requirements from the two `glossary.yaml` files and the `requirements.yaml` files, as an explanation page of the design records; the contracts from the specification; the component map and trace from their generators; the seat-view figures from the listing views in `tests/support/` (`seats.py`, `seat_figures.py`) until the documentation generator takes them; the API reference from docstrings by mkdocstrings; the example pages and gallery from the examples, with the R-20 table; the command-line and MCP reference from the served game's own description. The generators of Mission 2 (`spec/functional/` and `spec/logical/` `glossary.py`, `requirements.py`, `figures.py`; `spec/physical/component_map.py`, `trace.py`) are the documentation generators of the mission's defaults and each keeps its own currency check.
8. **The checks** are those of Mission 2's survey recast for R-14: `mkdocs build --strict`, ruff's `D` rules with the NumPy convention on the public API, the guides' code run by pytest, and a link check; the tools beyond MkDocs, Material and mkdocstrings are phase 6's trade study.
9. **The fresh review** of the record covers its vocabulary by sense (R-7) and its sources; the package check and a fresh review of the whole package are run before the package goes to the ACE. Progress and board are kept as WP19's are, and briefs go under `work-packages/briefs/`.

## Open decisions (for the supervisor)

- **OD1.** Where the move of the approved glossary and its crosswalk to the documentation source (D-3) belongs. The mission's defaults put it in phase 0, and no other package owns it. Options: **(a)** in this package, as its last unit after WP20's acceptance (recommended: it is small, its readers are the documentation's, and the scope record fixes its destination); **(b)** its own package, so that WP21 stays a scope and a record only, with D-3, G6, R-6 and default 6 leaving this document.

*(The defaults above await the ACE's one approval.)*
