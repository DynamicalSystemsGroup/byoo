# WP9b: the writer's notes for the reviewer

The writer's checks and changes under `WP9b-scope-of-work.md` (approved 25 Dec 13:53). Branch `wp9b-writer`, cut from `origin/dev` at e89f6b67 (includes gate64, 3fa0e677). Written Fri 25 Dec 2026, 19:29 (New York).

## Checks

**R-1, paths.** A script over each document's Markdown link targets and code-quoted paths (anything with a `/` or a file extension), resolved from the repository root; globs counted. Before and after, every target in `AGENTS.md` and `README.md` exists, except:

- `GLOSSARY.md` and `MISSION.md` in AGENTS's scat-tools rule: relative to `packages/scat-tools/`, where both exist.
- `work-packages/WPn-decisions.md`: a pattern (`n` is the package number), not a path.
- `~/.claude/skills/CLAUDE.md` and the four skills: outside the repository; `ls ~/.claude/skills/` shows all five.
- `work-packages/*-decisions.md` (27 matches) and `packages/*-entry/` (3 matches): globs.

In `ORG.md`, the PM row's one path, `.claude/agents/pm.md`, exists; so does `work-packages/driver-log.md`, which the new row cites. Outside the row (not in the blast radius, left for the PM): `MISSION-decisions.md`, `WPn-decisions.md`, `driver-log.md` and `pm.md` are short forms of paths under `work-packages/` and `.claude/agents/`; `scat-tools/ORG.md` and `work-packages/PM-BRIEF.md` are in the reference repositories, not here.

**R-2, commands.** Run in a fresh clone of this branch at e89f6b67 in the session scratchpad, load about 2:

| Command | Result |
|---|---|
| `uv sync --frozen --all-packages` | exit 0, 1 s |
| `uv run byoo --help` | exit 0; usage line `byoo [-h] [--instance INSTANCE] ...`, lists `entries` to `whoami` |
| `uv run byoo-surface --help` | `Failed to spawn: byoo-surface` (no such command, as CLI-NAME intends) |
| The agentic path, `docs/guide/agentic.md`, every command in an empty folder with the clone's `.venv` activated | every exit status as the guide says: 0 throughout, 3 for the agent's refused sign-off; the trial's handle listed by `outstanding` and landed by `--trial=`; the final trajectory carries "p. 52" |
| `scripts/check.sh --checks` | exit 0, "check passed", 10 s |
| `scripts/check-refs.sh` (R-5 names it) | exit 0; scat-tools ae1ba7de and ant-rdf d71b34ea ok |

Before committing, in the worktree: `uv run ruff format --check .` (1014 files already formatted), `uv run pytest tests/architecture tests/close -q` (38 passed), and `scripts/check.sh --checks` again (passed). No test reads the three documents' text; tests that name `AGENTS.md` use it only as a file that exists.

**Faults the checks found.** The paths and commands all held. The faults were in what the documents say: see the changes below.

## Changes, with reasons

Line counts: `AGENTS.md` 63 to 55; `README.md` 54 to 55; `ORG.md` 65 to 65 (one row changed).

**`README.md`**

1. The opening said byoo *is* the abstract base class of Mission 2's design. It now says Mission 2 is making it one, and introduces the list and figures as "the design, in brief". R-4: the design is not built at M4. The description itself is unchanged (a non-goal).
2. Status: 0.1.0 is "closed as delivered"; it is served over "the `byoo` command line"; Mission 2 is "the work in hand", supersedes the first mission, builds from 0.1.0, and until it lands 0.1.0 is what runs. R-4 (M4's state), directions 55 to 57.
3. Getting started: added `uv run byoo --help` after the sync. R-2: the command a user types is `byoo`, and README named no command. This is the one added line.
4. Dropped "the agentic path is the shortest". It is the longest getting-started page (agentic 413 lines and 29 commands; heavy 290 and 23; light 306 and 22). It stays the path README names first.
5. Marked *entry* as a first-mission term beside *pairing* (scope default 5), since the package table uses it.
6. Package table: `byoo-surface` is now "the `byoo` command and MCP server over the base (the first mission's package name)". R-2: it had read as the surface's name.
7. "How it is built" is now a pointer to `ORG.md`, `work-packages/README.md` and `AGENTS.md`, instead of restating that agents work in gated packages, which AGENTS says (R-3).

**`AGENTS.md`**

1. The opening paragraph restated the five parts and the Mission 2 document list, both in README, and Mission 2's MVP aim (R-3). It now points to README and keeps only the terms line. The links to the primer and the prior-art index moved into the "governs; informative" sentence.
2. Removed the Organisation table. It repeated `MISSION-2.md`'s "How the work is organised" almost word for word, and its scrum-master row repeated ORG's PM row (R-3). Read-first item 1 now says that ORG holds the roles, who decides what, and the PM's rotation.
3. scat-tools rule: dropped the hash `ae1ba7d`, which README's package table carries (R-3).
4. Tooling: "Python 3.12 with uv" became "Install as README.md says", since README states the Python and uv requirement (R-3).
5. Where state lives: added `notes/mission-2/` with the research index. Phase 1 is accepted, and phase 2 starts from its record. This missing fact earns one row.

**`ORG.md`, the PM row**

The row now reads: its own session, following `pm.md`, offered by the ACE and started on the chief engineer's click; replaced when its context grows large and, from Mission 2, at each phase boundary, by draining (the old PM finishes its units in flight, starts nothing new, and stops when it holds none), citing the driver log. Reasons:

- "started by the ACE" was not the practice. The driver log's standing rule is "PM rotation waits on his click", and PM8's card waits on the chief engineer.
- The session name `byoo-pm` was the first PM session's. Later PMs are PM5 to PM8 in the driver log.
- Draining was missing. It is recorded in both sources: the driver log's "PM rotation is done by draining" paragraph, and `pm.md`'s "finish the units in flight and start nothing new".

**Do the two sources agree?** They agree on the context trigger and on draining. Neither states the phase-boundary trigger as a rule. `pm.md` has only the context trigger. The driver log applied a phase boundary once, rotating PM7 at "phase 0's end". The phase-boundary trigger comes from `MISSION-2.md` ("How the work is organised") and the row's earlier text, so it is kept, and no new rule was added. This is a gap in `pm.md`, not a conflict between the two sources.

Left as it was: "Until 2026-12-20 16:55". ORG's last paragraph and `MISSION-decisions.md` give 16:54 for the decision. The session may have started a minute later, and nothing in the records settles it.

## User-facing `byoo-surface` left, and why

- README's package table names `byoo-surface` as the distribution and folder `packages/byoo-surface/`, marked as the first mission's package name. R-2 allows it as a distribution or path, and it is what M4 ships.
- The guides' settings (`BYOO_SURFACE_INSTALLED`, `_STORE`, `_INSTANCE`, `_BINDINGS`, `_TOKEN`, `_HTTP` and others), and the operator guide's image paths such as `/var/lib/byoo-surface/store`: these are in `docs/guide/`, outside the blast radius, and M4 still ships them. Mission 2 renames them ("No `byoo-surface`", `MISSION-2.md`, Decisions). README does not repeat them.

## Findings outside the blast radius, for the PM

- `.claude/agents/pm.md` tells the PM to read `MISSION.md` (the first mission), not `MISSION-2.md`, and states no phase-boundary rotation.
- `work-packages/README.md` gives the mission's decisions file as `MISSION-decisions.md`; Mission 2's is `MISSION-2-decisions.md`.
- The read-first orders differ. `pm.md` reads `architecture-practice.md` second and `AGENTS.md` fourth; `AGENTS.md` lists it fourth.
- `ORG.md` outside the PM row: the short-form paths listed under R-1.
