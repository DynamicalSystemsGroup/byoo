# WP33: progress

The PM's running record of the round trip's units (append-only). The board holds each unit's state; the decisions file holds the calls.

| Time | Entry |
|---|---|
| Fri 01 Jan 2027, 00:28 | Scope approved by the ACE under the chief engineer's mandate, with its eleven defaults as one item (WP33-decisions, 00:28). |
| Fri 01 Jan 2027, 00:30 | U1 (the prior-art read) and U2 (the pinned fetch and the node's profile configuration) started in parallel, each in its own worktree (WP33-decisions, 00:29; briefs `wp33-common.txt`, `wp33-u1-brief.txt`, `wp33-u2-brief.txt`). WP33's row added to `INDEX.md`. |
| Fri 01 Jan 2027, 00:35 | U2 stopped at the tag: no stable release after 3 Feb 2025 publishes binaries; returned to the ACE (WP33-decisions, 00:35). |
| Fri 01 Jan 2027, 00:36 | The ACE ruled v0.38.17; U2 resumed (WP33-decisions, 00:36). |
| Fri 01 Jan 2027, 00:49 | U1 (`roundtrip/prior-art.md`, 132 lines; fix round `4b7e01d8e`) and U2 (`roundtrip/node/`, `tests/`, `run.sh`, `README.md`, `findings.md` with F-1; v0.38.17 fetched once, 12 tests pass against the real node) merged at `6a33e72ae` with WP28-U18 through gate pm15-2 (`check.sh --full` 4254 passed; CI green). Traces `WP33-U1-trace.md`, `WP33-U2-trace.md`. U3 may start. |
| Fri 01 Jan 2027, 01:18 | U3 (the bindings, framing, server, smoke test, size record) merged at `4ea41cbbf` through gate pm15-3 (`check.sh --full` 4254 passed, 4 skipped, 20 xfailed; CI green); reviewed in two halves, its fix round over 60 lines approved by the ACE as staged (WP33-decisions 01:06 and the ACE's row), delta-reviewed. Trace `WP33-U3-trace.md`. U4 started (WP33-decisions, the U4 brief row). |
| Fri 01 Jan 2027, 01:44 | U4 (the application and the comparison) merged at `055c2d767` through gate pm15-4 (`check.sh --full` 4254 passed, 4 skipped, 20 xfailed; CI green): the fixed sequence through the node equals the base, ten of ten, with F-2's profile point; F-3 and F-4 for his review. Trace `WP33-U4-trace.md`. U5 started. |
| Fri 01 Jan 2027, 02:21 | U5b (the actuator worker: queued replies settling on the receipts' blocks, ten of ten) merged at `52de3c29b` (gate pm15-5); U5 (the five profile points, latency at the default block interval, P-4, L-6, L-7, N-3 as F-5 to F-8) merged at `ddc894320` (gate pm15-6); CI green on both. U6 active. |
| Fri 01 Jan 2027, 02:37 | U6 (the records, the findings list and the latency at a shortened block wait) built in its worktree: `latency.py --timeout-commit` (test first); runs at 1 s, 0 s and 10 ms show each request in its own block at every setting, the default's one-second replies being the wait (10 ms: 138 ms one sender, 282 ms four), with an empty proof block after each paced request at the short waits (F-12, new, with its alternatives); `worker.md`'s findings folded into `findings.md` as F-9 to F-11 under an index of twelve; `run.sh` runs every pin and both comparisons (58 passed; 10 calls, 0 differ, twice); README restructured. Trace `WP33-U6-trace.md`. |
