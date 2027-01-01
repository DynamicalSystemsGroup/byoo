# WP33: decisions

Calls and approvals for the CometBFT round trip, with the engine's operating profile and a prior-art read, quoted with their times (append-only).

| Time | Decision | Detail |
|---|---|---|
| Fri 01 Jan 2027, 00:28 | **Scope approved (ACE, under the chief engineer's mandate)** | `work-packages/WP33-scope-of-work.md` as drafted by PM15 (107 lines, after a fresh drift review and a delta check, every finding applied), with its eleven defaults approved as one item, each a preferred default. It serves his allowance of 00:21 (`MISSION-3-decisions.md`) and the packet's A2 and PC1. It stays within the allowance's conditions: one pinned release checked by its published checksum; a per-user cache outside the repository; localhost only; nothing installed and no binary committed; on a mismatch, or a message definition that cannot come from the same tag, the writer stops and returns to the ACE. One wording fix, folded into U1's first commit: default 6 says "his 00:21 condition", but his words were only the allowance, and the conditions are the ACE's row on it. It should read "the 00:21 row's condition". U1 and U2 start in parallel; WP33 runs beside WP28-U18 and does not hold its gate. Its findings go to his review of the whole design. |
