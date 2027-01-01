# WP35: decisions

Calls and approvals for capability coverage on the round trip and a mitigation for each named gap, quoted with their times (append-only).

| Time | Decision | Detail |
|---|---|---|
| Fri 01 Jan 2027, 02:13 | **The scope drafted (PM15's calls, low-level)** | `WP35-scope-of-work.md` is drafted from `MISSION-3-decisions.md` 02:08 and 02:09 and the ACE's two requests. Coverage comes first, in units C1 to C6; then the mitigations, in units M1 to M7; then S, the summary. A fresh drift review found four blocking gaps, all fixed. (B1) Where `spec/` builds a capability only in part, the base column is stated: count-rule batches are resolved one at a time in block order, and replay is compared against the node's first run; C-P4.12's memory of spent identities is a "cannot run" row. (B2) Clock-bound sequences are recorded as instances of F-7, then rerun on M5's clock item. (B3) Concurrent coverage units write their own matrix fragments, and the PM numbers their findings in merge order, avoiding the U5 and U5b clash. (B4) The list of gaps closes when S begins, not at the coverage gate: later gaps are mitigated in M7, and any found after S begins are reported as deferrals. The nits were fixed. The delta check passed apart from M1 prejudging F-2, now stated as the ACE's 02:05 call. F-9 to F-11 are in scope by the 02:08 row's own words (default 4). Open decisions: none. |
