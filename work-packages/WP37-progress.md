# WP37: progress

The running record of the response paths' units. The board holds each unit's state, the decisions file holds the calls, and each unit's trace (`WP37-*-trace.md`) holds its checks. The ACE wrote this record at WP37's acceptance, from `git log --first-parent dev` and `WP37-decisions.md`, on Sat 02 Jan 2027, 01:12.

| Time | Entry |
|---|---|
| Fri 01 Jan 2027, 09:01 | Scope approved by the ACE under the chief engineer's mandate. A1 and B1 issued. |
| Fri 01 Jan 2027, 09:39 | Gate pm15-17, merged at `d995f5eb3`: A1 and B1, the prior art for paths A and B. |
| Fri 01 Jan 2027, 10:43 | Gate pm15-18, merged at `4e0e889e3`: A2 and B2, the trades, and S, the synthesis. |
| Fri 01 Jan 2027, 18:50 | Gate pm15-30, merged at `340017265`: F1 (N5, N2 rung 0, stress 7 and 8 in part), F2 (N7), H1 and H2 (the harness's listing cell and `known`). |
| Fri 01 Jan 2027, 19:38 | Gate pm15-33, merged at `78f3001a1`: F2b, N8's drain guard. |
| Fri 01 Jan 2027, 19:56 | Gate pm15-34, merged at `91bc25284`: F1b, N2's band and latch, N3's recovery and N6's playbook part. |
| Fri 01 Jan 2027, 20:09 | Gate pm15-35, merged at `f27e29ba1`: H3, the harness's unknown-reading crash. |
| Fri 01 Jan 2027, 21:22 | Gate pm15-37, merged at `0cff0d556`: F1c, N1, N6's chain part and N10's in-game part. |
| Fri 01 Jan 2027, 22:00 | Gate pm15-38, merged at `f321dfb6f`: F2c, N8's version-boundary replay. |
| Fri 01 Jan 2027, 22:34 | Gate pm15-39, merged at `a8bdc1c17`: F2d and N9, a dispute settled by a role the governance game declares, reworded to his 22:05 answer. |
| Sat 02 Jan 2027, 01:03 | Gate pm15-44, merged at `c04b8e8db`: C, with N4 cited from WP36-E3c's run and N11 shown. The test driver's overflow crash is fixed. |
| Sat 02 Jan 2027, 01:12 | The H20 wording brought to his 22:26 answer (`c394893e7`). The acceptance review ran the node-pinned tests: 54 passed. WP37 accepted (WP37-decisions). |
