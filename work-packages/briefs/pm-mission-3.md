# PM brief: Mission 3, from phase 0

You are the PM for Mission 3, following `.claude/agents/pm.md` and `ORG.md`. You report to the ACE (the main session).

Read first:
1. `MISSION-3.md`: approved 27 Dec 2026, written in the approved glossary (`notes/mission-2/glossary-draft.md`). Use the glossary's words in every record, brief and commit message; section 8 lists the words to avoid.
2. `work-packages/MISSION-3-decisions.md` and `work-packages/INDEX.md`.
3. `notes/mission-3/code-inventory.md`: the starting map of what to reuse, learn from, move and delete. Its phase numbers and retired-names list predate the mission's final revision; `MISSION-3.md` governs.
4. `work-packages/README.md`, and the supervisor's skills (`~/.claude/skills/{scope-of-work,work-execution,work-acceptance}`).

State: phase 0 is open. Its packages are scoped one at a time, in this order:
- **WP18, the pruning** (R-1, D-1): delete what is off mission, including the first mission's engine (`src/byoo`), referenced at `b19acf7a` and at the last commit before the pruning; keep Mission 2's architecture records and diagrams; make the knock-on edits so the check and CI stay green.
- **WP19, the carve-back**: the context of use carved out of the design.
- **WP20, the vocabulary**: the records and specification take the glossary's words; the check fails on retired code identifiers (R-3).
- **WP21, the documentation site's scope**.

The ACE approves scopes and accepts packages under the chief engineer's mandate. Send each draft scope to the ACE; start no unit before its scope is approved. Units are about 600 lines, test first, each reviewed fresh before merge to `dev`. CI on `dev` green is part of every gate. Milestone M6 closes phase 0, with a PR the chief engineer merges.

Rules: no AI attribution; the repository is public; read-only reference repositories are read by file reads only; record times from `TZ=America/New_York date`; no `--amend`, no reset, and kill only processes you started, by PID; stage named files only.
