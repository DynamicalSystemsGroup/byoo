# WP26 progress (PM13)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 14:13: U0 and U1 built, both in fresh review

- **U0** (`b176d4ab`): the batches table's sent cells (`af18d1ab`, `e2bc5b4d`); the check reads each sent request, and its items' index cells, at the sent commit, and a sent request may gain only one Ruled row. 91 passed; red run shown; a raised Version in a scratch copy stays green. 290 added lines against about 250, under the cap.
- **U1** (`37cf7421`): seven contracts raised one minor each (C-P1 0.3, C-P2 0.4, C-P5 0.2, C-K1 0.2, C-K2 0.3, C-B1 0.3, C-B5 0.4); new C-P1.9 to .12, C-B1.12, C-B5.24; lines in world model, rules and role, with the crosswalk; the trace table `WP26-U1-trace.md`. The move's update sits in the world model (C-P1.9), keeping C-P1.4.
- **PM's call:** R-7's greps are empty on U1. The brief's wider grep also hit "estimator" in the crosswalk's ML pipeline note, which predates WP26 and lies outside R-7's set; R-7 governs and the note stays.

## Wed 30 Dec 2026, 14:07: U0 and U1 started

- **Scope:** approved by the ACE at 14:02 (`WP26-decisions.md`); R-9 amended at `cc0e2de7` (a sent request changes only by its Ruled header row), reported to the ACE. All five requests are now sent: request 1 at `af18d1ab`, requests 2 to 5 at `e2bc5b4d` (14:03), so no request has Version cells to raise.
- **Started, in parallel (disjoint files):** U0, the batches table's sent cells and the check that reads each sent request, and its items' index cells, at its sent commit (`briefs/wp26-u0-brief.txt`); U1, batch 1's contract text and glossary lines, with the trace table for his review (`briefs/wp26-u1-brief.txt`). U1 merges only after his recorded review and after U0.
