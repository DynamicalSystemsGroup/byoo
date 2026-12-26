# WP14: decisions

Calls and approvals for WP14 (the interface contracts and the architecture review package, phase 2, mission D-3), each quoted with its time from `TZ=America/New_York date`.

| When | Decision | Detail | Effect |
|---|---|---|---|
| Sat 26 Dec 2026, 05:46 | **Scope approved (ACE, under the chief engineer's mandate)** | `work-packages/WP14-scope-of-work.md` as on dev at 0e284595: G1 to G6, U1 to U6 with U5r (the fit check's contract revisions as their own unit, the ACE's change), D-1 to D-7, R-1 to R-12, and the nine Agent's defaults approved as one item. Drafted by PM9's scope agent, fresh-checked READY (6 minor fixed at 2e9f9914). Precondition met: WP13 accepted (`WP13-decisions.md`, this time). No open decision: the cut, the seven recommendations and the items held to M5 are the chief engineer's at the review. | WP14 starts with U1, staffed by PM9. |
| Sat 26 Dec 2026, 05:55 | **U2 to U4 start from U1's reviewed commit (ACE)** | U1 (7ec3938e) passed its delta check; gate71's Linux run is in progress. As in WP13, U2, U3 and U4 start now from U1's reviewed commit on disjoint files rather than waiting for the merge; PM9 reports its context use now, so the rotation question does not hold them. | Writing runs ahead of the gate. |
| Sat 26 Dec 2026, 05:55 | **PM9's rotation point (ACE)** | PM9 reports about 70% of its context used, compacted once. Its unit writers and reviewers run inside its session, so draining now would strand U2 to U4. Call: PM9 carries U2, U3 and U4 through review and their gate to dev, then writes its handover (`pm-handover.md`, `pm9-notes.md`) and drains; the ACE proposes PM10 for U5 onwards at that point. | WP14 changes PM at a quiet point, after U2 to U4 land. |
