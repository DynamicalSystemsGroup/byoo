# WP15 decisions

The calls made for the physical architecture (WP15, recast by the chief engineer's instruction of 23:27 in `MISSION-2-decisions.md`), and its approval.

| Time (America/New_York) | Decision | Words or basis | Outcome |
|---|---|---|---|
| Sat 26 Dec 2026, 23:32 | **WP15 scope approved (the ACE, under the mandate)** | "WP15's scope, the physical architecture, is approved as written, with OD1 closed as default (b) and the Agent's defaults as listed; execution waits on its precondition." Basis: his instruction (23:27) and statements (23:03, 23:28); a fresh review found no blocker, one major and seven minors, all applied | Approved at dev 1baf9a88 plus this file. Execution starts once WP14d is at good enough and its extra review round is closed. The base commit is recorded when it starts. The fold of WP17 is carried to him as a proposal in D-8 |
| Sun 27 Dec 2026, 01:52 | **WP15 starts; base recorded (ACE)** | Precondition met: WP14d at good enough (f576c5cc) and its extra review round closed (math re-check CONVERGED at 9a1bd504; its one new minor fixed in U33, b964d757) | **Base: b964d757.** Every WP15 commit is prefixed `WP15` from here, so `git revert` of the WP15 set leaves WP14d intact. A fresh PM runs WP15 (rotation at the package boundary); it works in a worktree on branch `WP15-int` while WP14d's full check runs from the main checkout, and merges to dev after that check ends. |
