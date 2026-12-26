# WP13: decisions

Calls and approvals for WP13 (the architecture, phase 2, mission D-2), each quoted with its time from `TZ=America/New_York date`.

| When | Decision | Detail | Effect |
|---|---|---|---|
| Sat 26 Dec 2026, 02:44 | **OD1 resolved (chief engineer)** | Asked as one question with three options, he chose: "WP13 proposes, I decide (Recommended)". WP13 proposes the minimum-viable-product cut, with options and costs for each of its three parts, and he decides at the architecture review (M5). | D-5 stays; WP13 proceeds as drafted. |
| Sat 26 Dec 2026, 02:44 | **Scope approved (ACE, under the chief engineer's mandate)** | `work-packages/WP13-scope-of-work.md` as merged into dev, with OD1's answer folded in: G1 to G5, U1 to U6, D-1 to D-6, R-1 to R-11, and the nine Agent's defaults approved as one item. Drafted by PM8 and fresh-checked (2 blocking and 8 minor findings fixed; delta check READY). Records only: the units write under `notes/mission-2/architecture/`. | WP13 starts with U1 (the functional architecture), staffed by the next PM. |
| Sat 26 Dec 2026, 02:57 | **U3's clone rule break (ACE)** | U3's writer ran read-only commands (`ls`, `grep`, `find`, `git log`) from inside the `gds-core` clone, against the brief. PM9 checked: nothing was written (`.git/index` last modified 2 Sep). No action on the clone. Every later WP13 brief that reads a clone says, in its first lines: read by absolute path with the Read tool or `git --git-dir=<clone>/.git show`; never `cd` into a clone, and never run a command with a clone as its working directory. | Recorded; the briefs tightened. |
