# WP9b — Review report

| | |
|---|---|
| **Scope of work** | `work-packages/WP9b-scope-of-work.md` |
| **Scope approval verified** | `work-packages/WP9b-decisions.md`, row of Fri 25 Dec 2026, 13:53: the ACE's verbal approval under the chief engineer's mandate, quoted ("WP9b's scope is approved as drafted, with its six defaults"), scope as at db38d3ae. `INDEX.md` row 9b agrees (scope locked 00129fa0). Precondition: CLI-NAME is on `dev` (gate64, 3fa0e677, in the branch's base e89f6b67); `uv run byoo --help` runs |
| **Work reviewed** | Branch `wp9b-writer`, commit bcb34cc7, against `origin/dev` (merge base e89f6b67) |
| **Supervisor (accepts)** | The ACE under the mandate of `mzargham`; the chief engineer reads the three documents in M4 and accepts by merging it |
| **Acceptance record** | The ACE's acceptance, quoted with its time in `work-packages/WP9b-decisions.md`, on this report |

**The reviewer's brief and what it was given (R-6).** A fresh reviewer, cold: not given the writer's brief. Given the scope; the three delivered documents; the before state of each "for line counts only"; the checks R-1 to R-5; the diff stat; the chief engineer's directions 55 to 57 (`notes/inputs/next-mission-directions.md`); and the instruction to read `work-packages/WP9b-writer-notes.md` last, only to cross-check. Two departures, both reported as G-6: the reviewer saw the before text through `git diff` while counting lines, and ran `scripts/check-refs.sh`, which R-5 names and which runs a read-only `git status` against two reference clones.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 `AGENTS.md` | met, with G-2 to G-4 | 63 to 55 lines (734 to 642 words). R-1 and R-2 hold; the Organisation table that repeated `MISSION-2.md` and ORG's PM row is gone; read-first item 1 points to `ORG.md` for roles and rotation |
| D-2 `README.md` | met in part (G-1) | 54 to 55 lines (563 to 603 words). Status, install, first run (`uv run byoo --help` added) and package table are true at M4. One paragraph still states a Mission 2 capability as current (G-1) |
| D-3 ORG PM row | met | One line changed (`git diff origin/dev...HEAD -- ORG.md`). Consistent with the driver log's draining paragraph and its "PM rotation waits on his click" rule, and with `pm.md` (table under R-5) |
| D-4 this report | met | This file |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | Script below; every link and code-quoted path exists or is a pattern |
| R-2 | met | Fresh clone of bcb34cc7 in the scratchpad; each command below ran as written; `byoo-surface` appears only as a distribution and folder (README's package table, marked as the first mission's name) |
| R-3 | met, with G-3 and G-4 | Repeats listed below; none restates a mission requirement, goal, phase or deliverable beyond a one-line pointer. Two cross-document repeats remain (G-3) |
| R-4 | not met in part (G-1) | Claims ticked below; one sentence (README line 16) states a role-aware view of each operator's work, which rests on Mission 2's R-4, not on any 0.1.0 guide |
| R-5 | met, with G-2 | Consistency table below; `scripts/check.sh --checks` and `scripts/check-refs.sh` green; the fast tier of `scripts/check.sh` (see below) |
| R-6 | met | One writer (bcb34cc7, the only commit on the branch); this reviewer is fresh and cold, with the departures in G-6 |

### R-1: paths

A script (`r1.py`, in the session scratchpad) takes each document's Markdown link targets and code-quoted strings containing `/` or a file extension (ORG: the PM row only), resolved from the repository root, `~` expanded, globs counted:

```text
AGENTS.md  MISSING  GLOSSARY.md                          -> relative to packages/scat-tools/; exists there
AGENTS.md  OK       MISSION-2-primer.md, MISSION-2-prior-art.md, MISSION-2.md, MISSION.md, ORG.md, README.md, glossary.yaml
AGENTS.md  OK       notes/architecture-practice.md, notes/directions/, notes/inputs/, notes/mission-2/, notes/mission-2/research/README.md
AGENTS.md  OK       packages/scat-tools/, scripts/check.sh
AGENTS.md  PATTERN  work-packages/*-decisions.md         matches 27
AGENTS.md  OK       work-packages/INDEX.md, MISSION-2-breakdown.md, MISSION-2-decisions.md, MISSION-decisions.md, README.md, board.md, briefs/, driver-log.md
AGENTS.md  MISSING  work-packages/WPn-decisions.md       -> a pattern (n the package number)
AGENTS.md  OK       ~/.claude/skills/CLAUDE.md; the four skills (each directory tested: OK)
AGENTS.md  PATTERN  TZ=America/New_York date; git --git-dir=<repo>/.git show; git rev-list ...   -> commands, R-2
README.md  OK       AGENTS.md, MISSION-2-primer.md, MISSION-2-prior-art.md, MISSION-2.md, ORG.md
README.md  OK       docs/guide/README.md, docs/guide/agentic.md, docs/images/abstraction-levels.svg, docs/images/action-arena.svg
README.md  PATTERN  packages/*-entry/                    matches 3 (agentic-entry, ant-entry, glossary-entry)
README.md  OK       packages/byoo-registry/, packages/byoo-surface/, packages/scat-tools/, src/byoo/, work-packages/README.md
ORG.md     OK       .claude/agents/pm.md, work-packages/driver-log.md
```

`packages/scat-tools/GLOSSARY.md` and `packages/scat-tools/MISSION.md` exist. Package names checked against each `pyproject.toml`: `byoo-agentic`, `byoo-ant`, `byoo-glossary`, `byoo-surface`, `byoo-registry`, `scat-tools`.

### R-2: commands, from a fresh clone

`git clone` of the worktree into the scratchpad (HEAD bcb34cc7), `VIRTUAL_ENV` unset:

| Command (where the reader is told it) | Result |
|---|---|
| `uv sync --frozen --all-packages` (README) | exit 0 |
| `uv run byoo --help` (README) | exit 0; `usage: byoo [-h] [--instance INSTANCE] [--actor ACTOR] ...`, commands `entries` to `whoami` |
| The first guide path README names, `docs/guide/agentic.md`, every command in an empty folder with the clone's `.venv` activated | `entries`, `attributes`, `start`, `state` exit 0; `findings` shows 2 `GLO-GAP`; both `add_entry` landings, `waive`, the chief's `signoff` exit 0; the agent's `signoff` exits 3 with `"kind": "decider-not-allowed"`; trial, `product`, `trajectory` exit 0; `outstanding` lists the trial's handle; landing it by `--trial=` exits 0 |
| `scripts/check.sh --checks` (AGENTS, Tooling) | `check passed` (format 1015 files, lock, attribution, contracts, architecture trace, vocabulary) |
| `scripts/check.sh` (AGENTS; the fast tier) | runs; stopped by the reviewer after 15 minutes of serial pytest, see "Good enough" |
| `git rev-list --count origin/dev..origin/main` (AGENTS, Branching) | `0` |
| `TZ=America/New_York date` (AGENTS, Rules) | `Fri Dec 25 19:34:07 EST 2026` |
| `git --git-dir=<repo>/.git show` (AGENTS, Rules) | a template for reading reference clones; not run (outside byoo) |
| `uv run ruff format --check .` (in the worktree, before this report) | `1015 files already formatted` |

### R-3: repeats

Against `MISSION-2.md`:

- README's design list (three levels, five parts) and the two figures: kept by the scope's non-goal ("stays as short as it is, pointing to `MISSION-2.md`"); framed now as "the design, in brief", with `MISSION-2.md` linked in Status.
- README "aiming at a minimum viable product", "supersedes the first mission": one-line pointers to `MISSION-2.md`.
- AGENTS line 12, "Mission 2 was approved, and the freeze lifted, on 25 Dec 2026 at 13:44": `MISSION-2.md`'s status line (G-4).
- AGENTS line 42, "MkDocs with the Material theme and mkdocstrings, built strict (R-15)": one line with the requirement's id (G-4).
- Removed by the writer, correctly: AGENTS's opening restatement of the five parts and the MVP aim, and the Organisation table, which repeated `MISSION-2.md` line 104 and ORG's PM row.

Facts in two of the three documents:

- The Mission 2 document set: AGENTS line 12 links `MISSION-2-primer.md` and `MISSION-2-prior-art.md`; README lines 26 to 28 list the same three documents (G-3).
- "Mission 2 is the current work": AGENTS line 3 and README line 24 (G-3).
- No other. Install (AGENTS points to README), scat-tools' hash (README only), roles and rotation (ORG only, AGENTS points), how it is built (README points) are each stated once.

Within AGENTS (not R-3, noted under G-7): that merges to `main` are the chief engineer's is said at lines 18, 26 and 35.

Line counts: AGENTS 63 to 55; README 54 to 55 (one added line, `uv run byoo --help`, which R-2 requires; the added words frame the design as Mission 2's and state 0.1.0's status, which R-4 requires); ORG 65 to 65.

### R-4: README's claims

| Claim | Tick | Against |
|---|---|---|
| byoo turns an SOP into a service that helps the people and agents who carry it out | yes | `docs/guide/agentic.md`: an agent works, a person accepts; `tests/guide/test_guide_agentic.py` |
| Mission 2 is making it an abstract base class; the design list and figures | framed, not claimed | "Mission 2 is making it", "The design, in brief", and line 24 "until it lands, 0.1.0 is what runs" |
| byoo shows each operator what is theirs to do and why, given the state and their role | **no** (G-1) | No 0.1.0 guide demonstrates a per-role view; `outstanding` lists findings and trials, not each role's actions. This is Mission 2's R-4 ("an operator's view lists ... the actions their role holds now") |
| refuses what a MUST forbids | yes | agentic guide: the agent's sign-off refused, exit 3, run above |
| warns on what a SHOULD discourages | yes | agentic guide: `GLO-GAP` tier `warning`, "refuses nothing, and may be waived" |
| records what was done | yes | agentic guide: `trajectory`, `product` |
| 0.1.0 is the first mission's base, closed as delivered | yes at M4 | `MISSION-2.md` line 190: "M4 closes it as delivered" |
| supports RDF domain ontologies and flat process ontologies | yes | the heavy, light and agentic guides; `tests/guide/test_guide_getting_started.py` |
| ships the SCAT and ANT pairings and an agentic process on a glossary | yes | `byoo entries` in the walk lists `scat`, `ant`, `agentic-glossary` |
| serves them over the `byoo` command line and MCP | yes | `byoo --help` run above; `docs/guide/user.md` line 17 (the same operations as MCP tools); `tests/surface/test_mcp_paths.py`, `test_mcp_describe.py`; `packages/byoo-surface/src/byoo_surface/mcp/` |
| not yet on PyPI (#31) | yes | `gh issue view 31`: OPEN, "FW-49: publish byoo 0.1.0 to PyPI"; agentic guide "byoo 0.1.0 is not published" |
| Python 3.12 or later and uv | yes | `requires-python = ">=3.12"` in every `pyproject.toml` |
| the 0.1.0 guides use *pairing*, *entry*, and an operator guide about hosting, which Mission 2 gives to the custodian | yes | `docs/guide/README.md` (operator guide: "Hosting, collective use ..."); `MISSION-2.md` line 68 |
| package table | yes | names from each `pyproject.toml`; `byoo` script in `packages/byoo-surface/pyproject.toml`; `mcp` dependency there; scat-tools at `ae1ba7d` per `packages/scat-tools/NOTICE` |
| licence: Apache-2.0; `byoo-ant` adds CC0-1.0 and CC-BY-4.0; upstream scat-tools has no licence file, still open | yes | `pyproject.toml` licence fields; PC-30 is WP9a's, put to the chief engineer (`MISSION-2-breakdown.md` line 24) |

Directions 55 to 57: README introduces no Mission 2 name; `byoo-surface` appears once, as the shipped distribution, marked as the first mission's name; AGENTS and the ORG row do not name it. Apart from G-1, nothing presents Mission 2's design as built.

### R-5: consistency

| Topic | AGENTS / README / ORG row | `ORG.md` (rest) | `work-packages/README.md` | `INDEX.md` | `driver-log.md` / `pm.md` | Verdict |
|---|---|---|---|---|---|---|
| Roles | AGENTS: "chief engineer, ACE, PM, performers"; the ACE approves scopes and accepts packages; architecture review and merges to `main` are his | Chief engineer, ACE, PM, activity-specific agents; ACE holds scope and acceptance gates except the M5 review | Hierarchy: `ORG.md` | — | — | agrees, except the name "performers" (G-2) |
| PM: where and how started | ORG row: own session, following `pm.md`, offered by the ACE, started on the chief engineer's click | Last paragraph: own session since 2026-12-20 16:54 | — | — | driver log: "PM rotation waits on his click"; PM8's card waits on the chief engineer (line 167) | agrees |
| PM rotation | ORG row: on large context and, from Mission 2, at each phase boundary, by draining | — | — | — | driver log line 173: draining, old PM starts nothing new and is stopped when it holds no unit; line 139: rotation at phase 0's end; `pm.md` line 83: context trigger | agrees (`pm.md` lacks the phase trigger: outside the radius, G-7) |
| Branching | AGENTS: `dev` daily, `main` only by the chief engineer's merges of PRs from `dev`, then merge back and behind = 0 | No merge to `main` except by him; ACE opens milestone PRs | — | Milestones "merged to main" by PR | — | agrees; `rev-list` = 0 |
| Read-first order | AGENTS: ORG; MISSION-2 and breakdown; work-packages README and INDEX; architecture practice | — | Points to the skills and `ORG.md` | — | `pm.md` reads `MISSION.md` and a different order (writer's finding) | AGENTS consistent with what it governs; `pm.md` stale (G-7) |
| Decisions files | AGENTS: `WPn-decisions.md`; the mission's `MISSION-2-decisions.md` | — | "the mission's in `MISSION-decisions.md`" | Mission 2 row: `MISSION-2-decisions.md` | — | AGENTS current; `work-packages/README.md` stale (G-7) |
| Status of Mission 1 and 2 | README: 0.1.0 closed as delivered (at M4); Mission 2 the work in hand | — | — | Mission 2 approved 13:44, phases 0 and 1 in execution; first-mission row "in execution" | — | agrees at M4; the first-mission row needs closing at M4 (G-7) |

`scripts/check.sh --checks`: `check passed`. `scripts/check-refs.sh`: `ok scat-tools ae1ba7de...`, `ok ant-rdf d71b34ea...`, no FAIL.

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-6 met | not met in part | R-4 (G-1) |
| D-1 to D-4 complete | met in part | D-2 carries G-1 |
| `scripts/check.sh` green | met for a documents-only change | `--checks` passed; the fast tier's tests not run to the end (below), the tests that touch the three documents pass |
| Reviewer's findings fixed or each deferral reported | open | G-1 and G-2 proposed for the one fix round R-6 allows |

Fast tier (`scripts/check.sh`, in the fresh clone): not run to the end. Its tests step runs pytest serially; after 15 minutes the reviewer stopped its own run by PID, to keep load modest. Instead: no test reads the text of the three documents (`grep` over `tests/`: `AGENTS.md` is read only as a file by `tests/usertest/test_sandbox.py`; root `README.md` and `ORG.md` by none), and the tests that touch them pass in the fresh clone, `pytest tests/close tests/usertest/test_sandbox.py tests/guide/test_guide_links.py`: `63 passed in 11.63s`. Linux CI on `dev` after the merge is the gate for the full tier.

## Outside the scope

- **Out-of-scope changes:** `work-packages/WP9b-writer-notes.md` (75 lines), not in the blast radius (G-5). The three documents changed only where the radius allows (ORG: one row).
- **Non-goals touched:** none. Nothing under `src/byoo/`, `packages/`, `tests/`, `docs/` or `scripts/` changed. The design description's wording is unchanged; only its framing sentence changed, which R-4 requires.

## Observations (not counted as failures)

- G-6 and G-7 below.
- Cross-check with the writer's notes: their R-1 and R-2 results match this review's. The notes call phase 1 "accepted"; `INDEX.md` says phases 0 and 1 are in execution (WP10 accepted). This does not reach the delivered documents: the AGENTS row it justifies is true.

## Open decisions (for the ACE)

- **G-1.** README line 16, after the design list and outside its frame, says in the present tense that byoo shows each operator "what is theirs to do and why, given the state and their role". 0.1.0 does not; that is Mission 2's R-4. The rest of the sentence (refuse, warn, record) holds for 0.1.0. Proposed: **fix before acceptance**, one clause, such as opening the paragraph "In that design, ..." or marking the role-aware view as Mission 2's. The scope's non-goal allows correcting the description where it misstates. — options: accept as is / fix before acceptance / follow-up work package
- **G-2.** AGENTS read-first item 1 names the fourth role "performers"; ORG, which it points to, says "activity-specific agents" (`MISSION-2.md` line 104 says "performer agents"). Proposed: **fix before acceptance** in the same round, one word ("activity-specific agents"). — options: accept as is / fix before acceptance / follow-up work package
- **G-3.** Two facts in two documents: the Mission 2 document set (AGENTS line 12, README lines 26 to 28) and "Mission 2 is the current work" (AGENTS line 3, README line 24). Proposed: **accept as is**: AGENTS states precedence (governs, plans, informative) for an agent, README states purpose for a user; each is a pointer, and removing either costs its reader a hop (G3). — options: accept as is / fix before acceptance / follow-up work package
- **G-4.** AGENTS repeats `MISSION-2.md`'s approval time (line 12) and restates R-15's tooling in one line with its id (line 42). Both pre-date WP9b and are one-line pointers. Proposed: **accept as is**. — options: accept as is / fix before acceptance / follow-up work package
- **G-5.** `work-packages/WP9b-writer-notes.md` is outside the blast radius. It is a record for the reviewer and changes nothing a reader uses. Proposed: **accept as is**; it goes with the package's documents when the package lands (`work-packages/README.md`, Tracking). — options: accept as is / fix before acceptance / follow-up work package
- **G-6.** Departures in this review: the reviewer saw the before text through `git diff` while counting lines (R-6 asks that it not see "the drafts it replaces"); and it ran `scripts/check-refs.sh`, which R-5 names and which runs `git --no-optional-locks --git-dir ... status` against the scat-tools and ant-rdf clones (read only by design, but a command against repositories outside byoo). Proposed: **accept as is**: the verdicts rest on the delivered text and on runs, not on the drafts, and the script writes nothing. — options: accept as is / fix before acceptance / follow-up work package
- **G-7.** Observations outside the radius, for the PM, as one item: `MISSION-2.md` line 104 says `ORG.md` and `AGENTS.md` hold the organisation's detail, and AGENTS now only points to ORG; `work-packages/README.md` names the first mission's decisions file; `.claude/agents/pm.md` reads `MISSION.md` and states no phase-boundary rotation; `INDEX.md`'s first-mission row reads "in execution" and needs closing when M4 merges; `scripts/check.sh`'s header gives the fast tier as "about 75 seconds", but its serial tests ran past 15 minutes here; AGENTS states three times that merges to `main` are his; README grew by one line and 40 words (default 3), each earned by R-2 or R-4. Proposed: **accept as is** for WP9b; the first five go to the PM as findings, as the scope's non-goals direct. — options: accept as is / pick any to act on

## Gap dispositions

Proposed by the reviewer; the ACE decides and records them in `work-packages/WP9b-decisions.md`.

| Gap | Disposition (proposed) | Reason or follow-up |
|---|---|---|
| G-1 | fix before acceptance | R-4 and direction-level: a front door must not present Mission 2's design as built; one clause |
| G-2 | fix before acceptance | R-5; one word, same round |
| G-3 | accept as is | Pointers serving different readers |
| G-4 | accept as is | Pre-existing one-line pointers |
| G-5 | accept as is | Package record; removed at landing |
| G-6 | accept as is | Verdicts rest on runs and the delivered text |
| G-7 | accept as is | Outside the radius; to the PM as findings |

## Recommendation

**Do not recommend acceptance yet**, because R-4 is not met in one sentence (G-1): README line 16 presents a Mission 2 capability, the role-aware view of each operator's work, as what byoo does now. Everything else holds: every path exists, every command runs as written from a fresh clone (install, `byoo --help`, the whole agentic path, the checks), the PM row matches the driver log and `pm.md`, and AGENTS is shorter and points rather than repeats. G-1 and G-2 are a one-round fix of a clause and a word; after it, the second round need check only R-4 and R-5, and I would expect to recommend acceptance with G-3 to G-7 noted. If the ACE accepts G-1 as is (reading line 16 as a statement of purpose), the recommendation becomes *recommend acceptance with the listed gaps noted*.

Acceptance is the ACE's act under the mandate, recorded as named above, and the chief engineer's in M4. This report does not accept the work.
