# WP28-U20: trace of the re-read of S5, S12 and S13 after the round trip

Brief: `work-packages/briefs/wp28-u20-brief.txt` (WP28-review G-2, as disposed by the ACE on Fri 01 Jan 2027, 00:12). Head read: `071d8b516`. Read: the design index's engine paragraph, WP32's trade, the round trip's README and `findings.md`, the WP35 matrices on dev, `work-packages/WP35-findings.md`, and the packet's L-3, L-8 and V11. No tool run against the node; a scratch script ran the checks' `draws` and `breakpoints` on a copy of S13's table.

| Study | What bears | Verdict |
|---|---|---|
| S5 ledger | C-B3.17 rebuild with equal hashes (`matrix-c6.md`), F-6 head of the chain of no case, F-14 no entry at a receipt, F-4 index under H | no cell moves; stands. Named: whether the node's block store is the base's (C-B3.17), with a sensitivity (A 4.25, B 3.95, C 3.15) |
| S12 adapter | refusal rows of C-B5.11 and C-B5.6 (F-15 closed at C7), entry (`credentials.md`), the listing as a query (`matrix-m7d.md`), H9 | no cell moves; stands |
| S13 image | F-1 (no binary), the node, the application and the worker as separate processes, the bindings' pins | I2, I5, I6 and I7 rescored alike for A to D (E on I6); A 3.95, B 3.55, C 3.10, D 3.60, E 2.50; no flip; stands |

S9 waits for WP35-C8b (U20b). The design index's engine paragraph is updated; its table and check stay at S1 to S13.

Named for him, not made: the node as a new binary and its route (F-1, A1's note); the reading of "one process per deployment" (C-B5.23) with a node beside the game; the block store under C-B3.17.

No private source opened.
- Fri 01 Jan 2027, 12:04, the fresh review's fixes, applied by the PM (8 lines): S13's I5 corrected (the node is its own process beside one Python process serving the application and running the worker as a thread); the C-B5.23 reading stays his to set; E's moves named; E's I2 reason corrected; the Scores table's place; S5 gains F-13's working default, F-7's timed entries and F-6's closure on the node, and C7's passing log-step row; S12 gains C7d's expiry refusal and F-2's cache refusal; the README names E's move on I6. No cell moves.
