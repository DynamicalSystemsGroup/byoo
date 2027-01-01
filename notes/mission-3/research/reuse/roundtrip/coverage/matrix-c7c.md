# Matrix fragment: WP35-C7c

- **Unit:** C7c, C7b's fix-forward from its fresh review. (1) M3's refusal record on the carrier path: entry writes the record of a failed identification to the rig's file, flushed, and submits it under its tag; CheckTx records its own form refusals as M3's `Recorded` does, and the driver sends the wake; PrepareProposal puts the records first; FinalizeBlock links each in the chain of no case, with no index, through a refusal event of no case run through the game's ledger rule, its head in the app hash. A line refused at entry reads its record's entry, marked `(no case)`. (2) The exact tagging rule, against a contract base: `spec/` over the sequence with the calls refused at entry, by entry or CheckTx, left out (`carrier.without`, `carrier.known`). (3) The tag covers a nonce, and the nonces the blocks hold are kept in the state (`Carrier.seen`), so a resent request is refused. (4) A restart in a new process holding no key.
- **Command:** as each fragment gives it, with the three pins and `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027, 07:27:32 to 07:32:29, and C5's four again 07:33:43 to 07:34:57 after the fix of `066f33ef8`, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID. The whole outputs are in the unit's scratch and not kept.

## The summary lines that moved

Rerun and kept their lines: `actors.py dock_gate.lost` and `.status`, `drive_entry.py tender.tie`, `c5.py harbour.cases` (both forms; its line 8 now reads its record), `.jobs`, `.counted` and `.bound`, `c6.py worker gating.worker` (halts at index 7 of 10) and `worker fishery.fixed` (halts at index 3 of 18), both F-13's layer 2 as in matrix-c7, and `queries.py`'s three. `drive.py`'s and `fourth_run.py`'s runs do not use the carrier and were not rerun. Every app hash now covers the nonces, random per submission, so a hash differs from run to run; each replay compares within its run.

| Run | Summary line | Moved, and why |
|---|---|---|
| `drive_entry.py tender.bids` | 14 calls, 9 differ (9 the known spec/ gap, F-4); exit 0 | was 2 known, exit 1. Line 5 reads its record, `refusal 8ea905<-`, the first in the chain of no case (1). Lines 6, 8, 10 and 11, whose hashes move because `spec/` links the refusal `e05cc3` into t1's chain, are the contract base's rows (2). Lines 12 and 13, CheckTx's, have the base's kinds and their records, linked after line 5's (1, 2). No difference is left unexplained |
| `drive_entry.py route_choice_entry.refused`, `stock_gauging_entry.refused` | 4 calls, 3 differ (3 the known spec/ gap, F-4); exit 0 | were 0 known, exit 1: lines 1 and 2 are CheckTx's with their records; line 3 is the contract base's row, in the stock's case the level 46.00 that `refusals.md`, section 8, reads as the contract's (2) |
| `c6.py entry gating.entry` | 7 calls, 6 differ (6 the known spec/ gap, F-4); exit 0 | was 2 known. Lines 1 and 2, refused by M7a's entry, now read records (1); lines 3 and 4 read CheckTx's kinds from F-15's log and their records (1); lines 5 and 6 are the contract base's (2) |
| `actors.py dock_gate.calls`, `review_desk.desk`; `c6.py carried gating.index` | as before: 10, 1 and 7 known; exit 0 | the summaries stand, and the entry lines are now known by their records, not by the reading's form: `dock_gate.calls` 0 `refusal f97082<-`, `review_desk.desk` 20 `refusal 03426f<-`, `gating.index` 6 and 7 `c3c7f7<99a4d9`, `7a79ae<c3c7f7`, after the chain of no case's earlier entry (1, 2) |
| `c6.py replay gating.index` | app hash `ef1438e31034454d` both runs; 13 results, 9 ledger entries, the last `d09b8121dfc1f531`; same, same, same | was `67236b3676aaa0be`, 11 results, 7 entries: the two records are results and write two refusal entries, and the hash covers the chain of no case's head and the nonces |
| `c6.py replay gating.worker`; `replay_g.py gating.worker`, `fishery.fixed` | app hashes `70f1b08a9b387f3d`, `5dff510bdfc36c1e`, `e887919dcbe8d455`, each the same in both runs | were `738e743f39ab04b3`, `206ca674e7b947da`, `ef44c343f8c0acb2`: the nonces are in the hash (3) |

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B3.8 (an event with no index) | a request refused at entry, by identification or by intake's form at CheckTx, is linked in the chain of no case, in turn: `tender.bids` 5, then 12 and 13, each naming the one before; t1's chain is unchanged (line 6 links `<3cf808`); three entries of no case in the game's ledger; a fresh application given the stored blocks rebuilds the same ledger and app hash. Where the game's ledger keeps no refusal (the dock gate, the review desk, the harbour), the engine links the event's own entry | `tests/test_c7c.py::test_c_b3_8_entry_and_checktx_refusals_land_in_the_chain_of_no_case_and_a_replay_rebuilds_them` (the node); the runs above | passes; closes matrix-c7b's differs (F-6, the node's) |
| C-B5.29 | each refusal at entry is replied to at once and takes no index; its event carries its two instants, no actor and no credential, and moves only the chain of no case's head, which is in the app hash; a block of records alone carries C5's clock item | the runs above; `::test_a_block_of_records_alone_on_the_clock_item_is_proposed_and_accepted` | passes on the node; `spec/`'s index for the same call is F-4, known, exit 0 |
| C-B5.2 (the resent tag) | the first call of `gating.index`, as its block holds it, sent again after the run is refused at CheckTx with code 5, `resent`; the nonces of committed requests and records are in the state, and PrepareProposal and ProcessProposal refuse a seen one as they refuse an untagged one | `::test_c_b5_2_a_resent_tag_is_refused_through_the_node_and_after_a_keyless_restart_in_a_new_process` | passes |
| The keyless replay (C-B5.16; `credentials.md`, "the blocks alone") | a new Python process with `carrier.KEY = None` starts the node on the first run's home, replays its blocks to the first run's app hash and sequence index, and refuses the resent call again, from the rebuilt nonces | the same test | passes |
| F-4's tagging (matrix-c7b's D1) | the exact rule tags `gating.index` 6 and 7 and `review_desk.desk` 20 only with the node's own record; with the reading cleared they are untagged, and one altered line alone counts | `::test_the_contract_base_tags_an_entry_line_only_with_its_record_and_masks_nothing`; `tests/test_c7b.py::test_a_line_checktx_refused_is_known_by_its_record_and_without_one_counts` | passes |

**Notes.** The record's numbers and the nonces are new counted state in the app hash, as M3's page reads `r` (the engine's bookkeeping, for his sight). The nonce set grows without bound in this harness; M1's trigger 1 prunes it by expiry on M5's clock item. M7f's `Proposed` (`replay_g.py`) does not carry records: its sequences refuse nothing at entry. C6's CheckTx lines now read CheckTx's kinds from F-15's log, where C6 showed the log alone.

## The runs pasted

```text
$ pytest coverage/tests -q   (07:40:30)
90 passed in 36.30s
$ pytest roundtrip/tests -q
60 passed in 49.87s
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (07:35:16)
67 passed in 297.38s (0:04:57)
$ drive_entry.py tender.bids   (07:28:35)
close tok-nobody                    | refused   credential   -         5 refusal e05cc3<3cf808 | refused   credential   -         - refusal 8ea905<- (no case) | DIFFERS block entry seq - known spec/ gap (F-4)
bid bo 4 tok-bo                     | admitted  -            applied   6 bid by bo d5a7b8<e05cc3 | admitted  -            applied   5 bid by bo 689f8e<3cf808 | DIFFERS block 8 seq 5 known spec/ gap (F-4)
close tok-cy                        | refused   any_bid      -         8 refusal 5243f1<- | refused   any_bid      -         7 refusal 78f50e<- | DIFFERS block 10 seq 7 known spec/ gap (F-4)
bid ana 0 tok-ana                   | refused   bid ana      -        12 refusal 4978bc<- | refused   bid ana      -         - refusal a75661<8ea905 (no case) | DIFFERS block CheckTx seq - known spec/ gap (F-4)
bid ana 1 tok-ana                   | refused   bid ana      -        13 refusal b66db3<4978bc | refused   bid ana      -         - refusal 331f6e<a75661 (no case) | DIFFERS block CheckTx seq - known spec/ gap (F-4)
14 calls, 9 differ (9 the known spec/ gap, F-4)
exit status 0
$ c6.py entry gating.entry   (07:30:59)
none: close                         | refused   credential   -         1      - | refused   -            -         - refusal 52f7bc<- (no case) | DIFFERS at entry: credential not verified [base: credential not verified] known spec/ gap (F-4)
cy: frob                            | refused   frob         -         3      - | refused   frob         -         - refusal 5e4d90<70a379 (no case) | DIFFERS at CheckTx code 3: {"check": "intake", "kinds": ["undeclared action"], "names": ["frob"]} [base: undeclared action] known spec/ gap (F-4)
7 calls, 6 differ (6 the known spec/ gap, F-4)
$ c6.py replay gating.index   (07:31:08)
13 calls, 7 differ (7 the known spec/ gap, F-4)
  first run app hash ef1438e31034454d, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  replay    app hash ef1438e31034454d, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  results, ledger, app hash: same, same, same
$ c5.py harbour.cases   (07:33:43)
harvest 1 cove zed                  | refused   credential   -         8      - | refused   credential   -         - refusal a9ac2e<- (no case) | DIFFERS block entry seq - known spec/ gap (F-4)
10 calls, 2 differ (2 the known spec/ gap, F-4)   (as it stands, and on the clock item)
```

**Counts:** 23 runs, then C5's four again; 8 summary lines moved, each for the reason given, and the entry lines of 4 more read their records. Of the rows, 5 pass and none differ.
