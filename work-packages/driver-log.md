# Driver's log (the autonomous run)

Kept by the ACE. Two lists: what is waiting for the chief engineer, and the calls the ACE made under the mandate, each
with its basis, so he can audit them at any time. His own words are quoted in the decisions files, not here.

## The mandate (2026-12-20, verbatim in `MISSION-decisions.md`)

- **Gates:** "ACE holds them". The ACE writes or approves every package scope and amendment inside `MISSION.md`, accepts
  packages on its own independent verification, revises the breakdown, and runs spikes where evidence is missing.
- **Hand-off:** "PR per milestone". The ACE opens one PR from `dev` to `main` at each milestone, with a reviewer's guide.
  Work continues on `dev` while it waits. Only the chief engineer merges.
  1. M1: D-1 (the commonality/variability record) and the breakdown planned from it.
  2. M2: the base and the SCAT pairing (D-2, D-3, D-4, D-6).
  3. M3: the ANT pairing and the architecture note (D-5, D-7), and D-8 closed.
- **Still his before a PR:** an amendment to `MISSION.md` (R-10); anything that contradicts his recorded words; a
  trade-off his words do not settle; anything outward-facing other than pushes to `dev` and the milestone PRs (a
  merge to `main`, a tag, a release, publishing, settings of the GitHub repository).

## Waiting for the chief engineer

None.

## Calls made under the mandate

| When (New York) | Call | Basis |
|---|---|---|
| 2026-12-20 07:15 | The PM drafts scopes through bounded scope agents and the ACE approves them. This departs from the scat-tools loop, where the ACE writes them, to keep the ACE's context small | `ORG.md`, "The loop"; the tradespace practice (`PM-BRIEF.md`, "Then") |
| 2026-12-20 07:15 | scat-tools is read in place at `ae1ba7d` (a worktree outside this repository) for D-1. Bringing its code and history into byoo is done when the breakdown says what is brought, not in WP0 | The approved default ("history kept where practical"); D-1 decides what is mechanism; negative edits (no unread cargo in the tree) |
