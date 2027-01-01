# Matrix fragment: WP35-C7b

- **Unit:** C7b, C7's follow-up on the ACE's three calls and C7's fresh review. (1) Entry tags each request it submits with an HMAC (SHA-256) under the run's key over the request less its tag, in `credentials_app.Intake`'s form; `Carrier` verifies it at CheckTx, ProcessProposal and FinalizeBlock, and C6's `EntryApp` is now an alias of it. (2) A failed identification is refused at entry and takes no index: entry returns `{"entry": {"kinds", "names"}}` in place of a request, `carrier.on_node` makes its line beside the node, and the lines where `spec/` gives it an index are tagged as F-4's known gap, with exit 0 for exactly those lines. (3) M7c's and M3's proofs re-pinned; `GameWorkerApp._finalize` reads its decision inside the loop over new moves.
- **Command:** as each fragment gives it, with the three pins and `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027, 05:55:30 to 06:07:08, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID. The whole outputs are in the unit's scratch and not kept.

## The summary lines that moved

Every other run of matrix-c7 was rerun and kept its line: `actors.py dock_gate.lost` and `.status`, `drive_entry.py tender.tie`, `route_choice_entry.refused` and `stock_gauging_entry.refused` (4 calls, 3 differ, CheckTx's refusals), `c5.py harbour.jobs`, `.counted` and `.bound`, `c6.py worker gating.worker` and `worker fishery.fixed`, `c6.py replay gating.worker` (`738e743f39ab04b3`), and `queries.py`'s three. `drive.py`'s and `fourth_run.py`'s runs do not use the carrier and were not rerun.

| Run | Summary line | Moved, and why |
|---|---|---|
| `actors.py dock_gate.calls` | 10 calls, 10 differ (10 the known spec/ gap, F-4); exit 0 | was 0 differ: line 0 (`tok-none`) is refused at entry, and the nine after it differ in n alone, by 1 |
| `actors.py review_desk.desk` | 21 calls, 1 differ (1 the known spec/ gap, F-4); exit 0 | was 0: line 20 (`tok-zed`) is refused at entry, the last call |
| `drive_entry.py tender.bids` | 14 calls, 9 differ (3 the known spec/ gap, F-4); exit 1 | was 2: line 5 (`tok-nobody`) is refused at entry; lines 7 and 9 differ in n alone; lines 6, 8, 10 and 11 differ in n and in their chain links too, since the base's refusal entry at 5 is not in the node's chain (L-6); 12 and 13 are CheckTx's, as before |
| `c5.py harbour.cases` | 10 calls, 2 differ (2 the known spec/ gap, F-4), both forms; 0 asks; same, same, same | was 0: line 8 (`zed`) is refused at entry; line 9 differs in n alone |
| `c6.py carried gating.index` | 13 calls, 7 differ (7 the known spec/ gap, F-4); no credential in the node's files; exit 0 | was 0: lines 6 and 7 (`none`, `down`) are refused at entry; lines 8 to 12 differ in n alone, by 2 |
| `c6.py entry gating.entry` | 7 calls, 6 differ (2 the known spec/ gap, F-4) | the same count; lines 1 and 2 now tagged |
| `c6.py replay gating.index` | 13 calls, 7 differ (7 known); app hash `67236b3676aaa0be` both runs; 11 results, 7 ledger entries, the last `d09b8121dfc1f531` | was `d5a9f4f64290044a`, 13 results, 9 entries: the two refusals no longer take an index or an entry |

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.2 | a direct submission past entry, `gating.index`'s second request with a claimed actor `https://id.test#cy` and the roles `runs the call` and a tag not made under the key, is refused at CheckTx with code 5, `not from intake`; so are the same request with no tag and WP33's form carrying its credential; a request entry tagged commits with code 0. FinalizeBlock refuses an untagged request with no index, ProcessProposal rejects a block holding one, and a carrier under another run's key refuses a good request | `tests/test_c7b.py::test_c_b5_2_a_forged_direct_submission_is_refused_at_checktx_through_the_node` (the node), `::test_finalize_block_refuses_an_untagged_request_with_no_index_and_another_runs_key_is_refused` | passes |
| C-B4.4 (corrects matrix-c7) | matrix-c7's "passes" held for driver traffic only: nothing stopped a request carrying a credential from being sent to the node. Now CheckTx refuses one (code 5), so no credential enters a block on the node's own terms | as C-B5.2 (the WP33-form case) | passes |
| C-B5.29 | a failed identification is refused at entry and takes no index, as M7a designed: `credential not verified` and `authority unreachable` at `gating.index` 6 and 7, `tender.bids` 5, `dock_gate.calls` 0, `review_desk.desk` 20, `harbour.cases` 8, `gating.entry` 1 and 2. Where `spec/` gives the refusal an index, the later lines differ in n alone, tagged as F-4's known gap (its identification half) | the runs above; `tests/test_c7b.py::test_c_b5_29_a_failed_identification_is_refused_at_entry_and_takes_no_index`, `::test_the_known_gap_sets_exit_0_for_exactly_its_lines` | differs: F-4, known; exit 0 where only those lines differ |
| M7c's proof (`entries_test`) | the "before" case now reads C6's worker writing the carried path's entries (F-14 is in C6 since C7); `Entries` is a recorder of what `GameWorkerApp` raises; `entry_run` skips a call refused at entry | `proofs/entries_test.py`, 5 passed | passes |
| M3's proof (`refusals_test`) | the CheckTx pins read F-15's JSON log (`kinds`); `Recorded.check_tx` reads the kinds from it, and `Recorded.finalize_block` folds its results into WP33's hash as `FisheryApp.finalize_block` does | `proofs/refusals_test.py`, 6 passed | passes |

**Notes.** The `gating.worker` replay through the worker holds 3 ledger entries against the first run's 2, and the node halts at index 7 of 10: F-13's layer 2, as in matrix-c7. C7 carries the identified claims in `roles`, where M7a carries the roles its `Authority` maps them to: a default. Intake's form still runs after identification, at CheckTx, so a call both unidentified and malformed is refused as unidentified. The lines CheckTx refuses are F-4's form half and are not tagged; whether to tag them is the ACE's.

## The runs pasted

```text
$ pytest coverage/tests/test_c7b.py proofs/entries_test.py proofs/refusals_test.py -q
17 passed in 30.39s
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (05:58:53)
56 passed in 119.63s
$ pytest proofs/replay_test.py proofs/replay_g_test.py -q   (dev's M7b and M7f proofs, copied in and removed)
11 passed in 178.55s
$ pytest coverage/tests -q
86 passed in 4.82s

c6.py carried gating.index
none: close                         | refused   credential   -         6      - | refused   credential   -         -      - | DIFFERS at entry: credential not verified [base: credential not verified] known spec/ gap (F-4)
down: close                         | refused   credential   -         7      - | refused   credential   -         -      - | DIFFERS at entry: authority unreachable [base: authority unreachable] known spec/ gap (F-4)
13 calls, 7 differ (7 the known spec/ gap, F-4)
drive_entry.py tender.bids
call tok-cy                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
close tok-nobody                    | refused   credential   -         5 refusal e05cc3<3cf808 | refused   credential   -         -      - | DIFFERS block entry seq - known spec/ gap (F-4)
bid bo 4 tok-bo                     | admitted  -            applied   6 bid by bo d5a7b8<e05cc3 | admitted  -            applied   5 bid by bo 689f8e<3cf808 | DIFFERS block 7 seq 5
14 calls, 9 differ (3 the known spec/ gap, F-4)
```

**Counts:** 21 runs rerun; 7 summary lines moved, each by C-B5.29. Of the rows, 4 pass and 1 differs (F-4, known).
