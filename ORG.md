# How the team runs

This follows tradespace's organisation (`DynamicalSystemsGroup/tradespace`, `work-packages/PM-BRIEF.md`) as scat-tools
made it leaner (`scat-tools/ORG.md`). The chief engineer, 2026-12-20, verbatim: "another aspect is the organization of
actors, from me to the ace, to PMs, to activity specific agents. i am not saying you need to force all this other stuff
into the mission but it is still constitutive for this project".

## The chain

**Chief engineer → ACE → PM → activity-specific agents.** Each level reports to the one above it, and no level is
skipped.

| Role | Who | Model |
|---|---|---|
| **Chief engineer** (the supervisor, accountable; the product owner) | Michael Zargham, `mzargham` | — |
| **ACE** (assistant to the chief engineer; the driver; the product manager) | The main Claude session | the main session's model |
| **PM** (the scrum master) | Its own session in the app, following `.claude/agents/pm.md`, offered by the ACE and started on the chief engineer's click; replaced by a fresh session when its context grows large and, from Mission 2, at each phase boundary, by draining: the old PM finishes its units in flight and starts nothing new, and stops when it holds none (`work-packages/driver-log.md`). Until 2026-12-20 16:55 the PM ran as a subagent of the ACE (see below) | Sonnet |
| **Activity-specific agents** | Fresh subagents the PM instantiates per unit, each bound to one task and one scope: researcher, trade analyst, ontology designer, developer, test engineer, writer, reviewer | Sonnet, or Haiku for mechanical work. Opus only on the ACE's word, for a named reason |

In the chief engineer's words (2026-12-20, `work-packages/MISSION-decisions.md`): "i am the product owner (Chief Engineer), you the ACE are the product manager and the PM is a scrum master". The product owner decides what is built (the mission and its amendments) and accepts each milestone by merging its PR; the product manager holds scopes, priorities and package acceptance and is the owner's interface; the scrum master runs delivery: the pipeline of units, the merge gate and the board, clearing blockers.

Acceptance reviews run in a fresh context, never the one that built the work.

## Who answers what

- **Activity-specific agents** answer how their task is done inside its brief. They do not leave their brief without
  the PM's approval.
- **The PM** decides how a unit is built inside its scope, the order of units, which agent owns which files, fixes to
  defects against a stated requirement, and procedural merge conflicts.
- **The ACE** decides the rest inside the approved mission, and logs each call with its evidence in
  `work-packages/driver-log.md` for the chief engineer's review. That covers details a scope leaves open, conflicts
  between packages, dependencies (`pyproject.toml` and `uv.lock` are the ACE's), whether a problem is a defect or a
  question about the bar, physical-architecture decisions (`notes/architecture-practice.md`), and spikes where
  evidence is missing. Under the chief engineer's mandate of 2026-12-20 (`MISSION-decisions.md`) the ACE holds every package's scope and
  acceptance gates (in Mission 2, except the architecture review at M5, which is the chief engineer's), and opens a PR from `dev` to `main` at each milestone (`driver-log.md`).
- **The chief engineer** decides the mission and its amendments, and accepts each milestone by merging its PR.
  Before then he hears only problem-level questions, one at a time, with what was tried and plain options.

**Escalation** (his words, from tradespace): "don't just stop and complain to me. interrogate and resolve if possible,
escalate to me only once there is no path forward that you can stand behind."

## The loop

1. The PM, through a bounded scope agent, drafts a one-page scope (`scope-of-work` shape) with a **blast radius**: the files it owns and nothing else.
   The PM checks it against the scope rules (`.claude/agents/pm.md`). The ACE approves it under the mandate and records the approval in `WPn-decisions.md`.
2. The PM splits the package into units, each with one tight scope and one set of files. Units with disjoint files run in
   parallel, each in its own worktree.
3. An activity-specific agent builds each unit. A fresh reviewer checks it by running the stated checks and the thing
   itself. Defects against a stated requirement are fixed and re-reviewed without asking anyone.
4. The PM checks the unit against the rest, merges it into `dev`, and pushes. A red head on `dev` is fixed forward by
   the unit that owns it.
5. The ACE verifies the package independently and takes it to its acceptance gate. The ACE revises the breakdown if
   the package taught something.

## Rules carried from tradespace and scat-tools

- **State lives in files**: scopes, the board, the decisions files and the driver log. A PM handover is this file, `pm.md`,
  the board, the log and a one-page note. Briefs are kept short and current, not grown by appended handovers.
- **Reviews run the thing.** Reading the code is not a review.
- **Negative edits are welcome.** Everything must earn its place, including what is already there.
- **Hygiene.** A worktree is removed once its unit is pushed. A branch is deleted once it is merged. No scratch is left in the tree.
- **Limits.** Nothing outside this repository and the session scratchpad is changed. No merge to `main`, no tag and no
  publishing except by the chief engineer or as his mandate allows. No test or record is weakened. No AI attribution.

**Where the PM runs (from 2026-12-20 16:54, the chief engineer's choice, `work-packages/MISSION-decisions.md`).** The PM is its own session in the app, not a subagent of the ACE: a session is woken by every report of its own agents, so it can run the pipeline without stalls. The ACE and the PM stay distinct roles ("i don't want to collapse the ACE and PM because they occupy different roles"). The PM runs the full unit loop: implementer, fresh reviewer, merge gate into `dev`, board. The ACE approves scopes, accepts packages, makes calls under the mandate, opens milestone PRs and is the chief engineer's interface; it watches the PM session's reports and the worktrees and corrects drift. The chief engineer can open the PM session and watch it.
