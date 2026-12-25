# WP9b — Scope of work: the repository's front doors (D-11)

| | |
|---|---|
| **Status** | DRAFT |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP9b-scope-of-work.md`, on `dev` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted verbatim with its time in `work-packages/WP9b-decisions.md`. |
| **Acceptance record** | The ACE's acceptance, quoted verbatim with its time in the same file, on a fresh reviewer's report. The chief engineer reads the three documents in M4 and accepts by merging it. |
| **Precondition** | WP9a's parked units and CLI-NAME are on `dev` (default 1). |

**Numbering.** G, D and R ids are local to this document; "mission D-11" is `MISSION-2.md`'s. Terms are used in `MISSION-2.md`'s sense; `glossary.yaml` holds only the first mission's.

## Purpose

`AGENTS.md`, `README.md` and the PM-rotation line of `ORG.md` were drafted with the Mission 2 documents, before M4's contents were settled. M4 closes Mission 1 and is the first thing the chief engineer merges under Mission 2, so the first two files a stranger opens must be true of the repository as M4 leaves it. **The problem this package solves:** make the front doors short, current and honest at M4, pointing to the mission documents rather than repeating them (mission D-11).

## Goals

- **G1. Current.** Every path, command, name and state the three documents assert matches the repository at M4, including the `byoo` command that replaces `byoo-surface`.
- **G2. Pointing, not repeating.** Each document says what a reader needs to start and where the governing document is; what `MISSION-2.md`, `ORG.md` or the work-packages README hold is linked, not copied.
- **G3. Right for the reader.** `AGENTS.md` serves an agent beginning work; `README.md` a user trying byoo; neither carries the other's matter.
- **G4. Read cold.** A reviewer with no history finds them clear and consistent with each other and with `ORG.md`.

## Non-goals

- `README.md`'s refresh to the delivered Mission 2 state, and its description of designs not yet built: phase 7.
- The MkDocs site and its front page: phase 4.
- Any other change to `ORG.md`, to `MISSION-2.md` or its companions, to the guides, or to any code, test or script. A fault found outside the three documents goes to the PM as a finding.
- Rewriting the design's description (the three levels, the five parts): it stays as short as it is, pointing to `MISSION-2.md`, and is corrected only if it misstates it.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `AGENTS.md`, checked and corrected against M4 | G1 to G3 |
| D-2 | `README.md`, checked and corrected against M4: status, install, first run and package table as M4 delivers them | G1 to G3 |
| D-3 | The PM-rotation line of `ORG.md`, checked against the practice in `.claude/agents/pm.md` and the driver log, and corrected | G1, G2 |
| D-4 | `work-packages/WP9b-review.md`: a fresh reviewer's cold read, the check results of R-1 to R-5 and the findings and their fixes | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Every file, folder and document path the three documents name exists | A script over the Markdown links and code-quoted paths; its output is in D-4 |
| R-2 | Every command a document tells a reader to run runs as written from a fresh clone and does what the document says; the command a user types is `byoo` | Each command run in an empty environment (`uv sync --frozen --all-packages`, the first guide path, `byoo --help`, `scripts/check.sh --checks`); no `byoo-surface` as a command name, only as a distribution or path |
| R-3 | Nothing repeats `MISSION-2.md`: no requirement, goal, phase or deliverable of the mission is restated beyond a one-line pointer, and no fact appears in two of the three documents | The reviewer's read, each repeat listed; the line count of each document before and after |
| R-4 | `README.md` states M4's state (what ships, what does not, that Mission 2 is the work in hand and where it is described) and not Mission 2's future as achieved; every claim of capability is one a guide path demonstrates | The reviewer ticks each README claim against a guide or test; none rests on a Mission 2 deliverable |
| R-5 | The three documents agree with each other and with `ORG.md`, `work-packages/README.md`, `INDEX.md`, the driver log and the branching rules on roles, the rotation of the PM, the branching and the read-first order | The reviewer's consistency table in D-4; `scripts/check.sh` (and `scripts/check-refs.sh`) green |
| R-6 | Written by one writer and read cold by one fresh reviewer who has not seen the writer's brief or the drafts it replaces; findings are fixed forward in the same package, one round, the second only against R-1 to R-5 | D-4 names the reviewer's brief and what it was given |

## Blast radius

Writes only: `AGENTS.md`, `README.md`, the PM-rotation line of `ORG.md` (one table row, no other line), and `work-packages/WP9b-review.md`. `work-packages/WP9b-decisions.md` is the ACE's record, outside the radius. Reads everything, including `docs/`, `packages/*/pyproject.toml`, `scripts/`, CI configuration and the driver log. Nothing under `src/byoo/`, `packages/`, `tests/`, `docs/` or `scripts/` changes. `dsg-ant-private`: not opened.

## Good, good enough, done

- **Good:** a stranger, human or agent, opens either file, finds what to do first in under a minute, runs what it says, and is sent to the governing document for the rest; each is shorter than it was or no longer than it needs to be.
- **Good enough:** R-1 to R-6 met; D-1 to D-4 complete; `scripts/check.sh` green; the reviewer's findings fixed or each deferral reported.
- **Done:** good enough, the ACE's acceptance recorded, and the chief engineer's read in M4 raising nothing open.

## Agent's defaults

1. **Timing.** The writer starts after WP9a's six parked units and CLI-NAME land on `dev`, since the state at M4 includes them and the command a user types becomes `byoo` *(default)*. The reviewer starts after the writer's last commit.
2. **Order of work.** Checks R-1 and R-2 run first and are the writer's list of faults; prose is edited only where a check or R-3 to R-5 requires *(default)*.
3. **Size.** Each of `AGENTS.md` and `README.md` stays at or under its present length unless a missing fact earns more *(default)*.
4. **One round, then a bound.** Reviewer findings are fixed forward once; a finding that is not against R-1 to R-5 is noted for the ACE and does not reopen the package *(default)*.
5. **Wording.** Mission 2's terms are used in the sense of `MISSION-2.md`; the first mission's pairing, entry and hosting terms appear in the README only where M4's guides still use them, each marked as the first mission's *(default)*.
6. **The PM-rotation line.** Corrected to the practice the driver log and `pm.md` record, with no new rule introduced; if they disagree, the PM asks the ACE *(default)*.

## Open decisions

None. The timing, the checks and the reading are defaults above.
