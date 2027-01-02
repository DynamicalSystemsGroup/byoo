# Matrix fragment: WP35-C7b

- **Unit:** C7b, C7's follow-up on the ACE's three calls and C7's fresh review. (1) Entry tags each request it submits with an HMAC (SHA-256) under the run's key over the request less its tag, in `credentials_app.Intake`'s form; `Carrier` verifies it at CheckTx, PrepareProposal (only tagged requests are proposed) and ProcessProposal, not at FinalizeBlock (the ACE's revised call), and C6's `EntryApp` is now an alias of it. (2) A failed identification is refused at entry and takes no index: entry returns `{"entry": {"kinds", "names"}}` in place of a request, `carrier.on_node` makes its line beside the node, and the lines where `spec/` gives it an index are tagged as F-4's known gap, with exit 0 for exactly those lines. (3) M7c's and M3's proofs re-pinned; `GameWorkerApp._finalize` reads its decision inside the loop over new moves. The review's fixes: dev merged in, with M7f's `replay_g.Proposed` checking the tag at ProcessProposal and folding its results into the hash; `carrier.known` tags an entry refusal where the kinds match and either the readings are equal or the base's reading is a state, not a ledger entry (`<kind> <hash><<hash>`): F1 as narrowed by the PM, a revisable default that C7c replaces by judging the node's reading against its own record in the chain of no case.
- **Command:** as each fragment gives it, with the three pins and `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027, 05:55:30 to 06:07:08, and after the review's fixes 06:25:59 to 06:37:18, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID. The whole outputs are in the unit's scratch and not kept.

## The summary lines that moved

Every other run of matrix-c7 was rerun and kept its line: `actors.py dock_gate.lost` and `.status`, `drive_entry.py tender.tie`, `route_choice_entry.refused` and `stock_gauging_entry.refused` (4 calls, 3 differ, CheckTx's refusals), `c5.py harbour.jobs`, `.counted` and `.bound`, `c6.py worker gating.worker` and `worker fishery.fixed`, `c6.py replay gating.worker` (`738e743f39ab04b3`), and `queries.py`'s three. `drive.py`'s and `fourth_run.py`'s runs do not use the carrier and were not rerun.

| Run | Summary line | Moved, and why |
|---|---|---|
| `actors.py dock_gate.calls` | 10 calls, 10 differ (10 the known spec/ gap, F-4); exit 0 | was 0 differ: line 0 (`tok-none`) is refused at entry, and the nine after it differ in n alone, by 1. Line 0 is tagged: the base's `-/-` is the badges' state, which the node cannot show for a call it gives no resolution |
| `actors.py review_desk.desk` | 21 calls, 1 differ (1 the known spec/ gap, F-4); exit 0 | was 0: line 20 (`tok-zed`) is refused at entry, the last call; tagged by the reading proxy; the base also links decision `674606` into m1's chain, which the node does not write (F-6, C7c) |
| `drive_entry.py tender.bids` | 14 calls, 9 differ (2 the known spec/ gap, F-4); exit 1 | was 2: line 5 (`tok-nobody`) is refused at entry. For an identification refusal `spec/` identifies at the index and links the refusal into the case's chain (`spec/functional/base.py:1106`; `spec/logical/components.py:195`, `736`, `757`; `sequences/tender.py:134`), so the base writes `refusal e05cc3<3cf808` at 5 and the node writes none: line 5 is not tagged (F1; the node's missing record, F-6, below). Lines 7 and 9 differ in n alone (tagged); lines 6, 8, 10 and 11 differ in n and in the hashes that move with it; 12 and 13 are CheckTx's, as before. C3b's C-B3.8 row is about intake-form refusals, whose move is None and which `spec/` links in the chain of no case; both readings are right |
| `c5.py harbour.cases` | 10 calls, 2 differ (2 the known spec/ gap, F-4), both forms; 0 asks; same, same, same | was 0: line 8 (`zed`) is refused at entry; line 9 differs in n alone |
| `c6.py carried gating.index` | 13 calls, 7 differ (7 the known spec/ gap, F-4); no credential in the node's files; exit 0 | was 0: lines 6 and 7 (`none`, `down`) are refused at entry; lines 8 to 12 differ in n alone, by 2 |
| `c6.py entry gating.entry` | 7 calls, 6 differ (2 the known spec/ gap, F-4) | the same count; lines 1 and 2 now tagged |
| `c6.py replay gating.index` | 13 calls, 7 differ (7 known); app hash `67236b3676aaa0be` both runs; 11 results, 7 ledger entries, the last `d09b8121dfc1f531` | was `d5a9f4f64290044a`, 13 results, 9 entries: the two refusals no longer take an index or an entry |

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.2 | a direct submission past entry, `gating.index`'s second request with a claimed actor `https://id.test#cy` and the roles `runs the call` and a tag not made under the key, is refused at CheckTx with code 5, `not from intake`; so are the same request with no tag and WP33's form carrying its credential; a request entry tagged commits with code 0. On the proposal path, for the carrier, C5's application and C6's worker application, ProcessProposal rejects a block holding a forged or an untagged request and PrepareProposal leaves such a request out; a carrier under another run's key refuses a good request at CheckTx | `tests/test_c7b.py::test_c_b5_2_a_forged_direct_submission_is_refused_at_checktx_through_the_node` (the node), `::test_proposals_hold_only_tagged_requests_and_another_runs_key_is_refused` | passes |
| C-B4.4 (corrects matrix-c7) | matrix-c7's "passes" held for driver traffic only: nothing stopped a request carrying a credential from being sent to the node. Now CheckTx refuses one (code 5), so no credential enters a block on the node's own terms | as C-B5.2 (the WP33-form case) | passes |
| C-B5.29 | a failed identification is refused at entry and takes no index, as M7a designed: `credential not verified` and `authority unreachable` at `gating.index` 6 and 7, `tender.bids` 5, `dock_gate.calls` 0, `review_desk.desk` 20, `harbour.cases` 8, `gating.entry` 1 and 2. Where `spec/` gives the refusal an index, the later lines differ in n alone, tagged as F-4's known gap (its identification half); the refusal's own line is tagged unless the base's reading there has a ledger entry's form, as at `tender.bids` 5 (F1; C-B3.8's row). The test is on the reading's form, a proxy: it misses `gating.index` 6 and 7 and `review_desk.desk` 20, where the base links a record the reading does not show | the runs above; `tests/test_c7b.py::test_c_b5_29_a_failed_identification_is_refused_at_entry_and_takes_no_index`, `::test_the_known_gap_sets_exit_0_for_exactly_its_lines` | differs: F-4, known; exit 0 where only those lines differ |
| C-B3.8 (an identification refusal) | the contract links each refusal in a chain; `spec/` links this one in its case's chain at its index, and the node records no entry refusal anywhere | `tender.bids` 5; also `gating.index` 6 and 7 (refusal entries `6d8715`, `3bec89` in t1's chain) and `review_desk.desk` 20 (decision `674606` in m1's chain), tagged by the reading proxy since those readings do not show the ledger; `tests/test_c7b.py::test_an_entry_refusal_is_known_with_a_state_reading_and_not_with_a_ledger_entry` | differs: F-6, the node's; closed by C7c |
| M7c's proof (`entries_test`) | the "before" case now reads C6's worker writing the carried path's entries (F-14 is in C6 since C7); `Entries` is a recorder of what `GameWorkerApp` raises; `entry_run` skips a call refused at entry | `proofs/entries_test.py`, 5 passed | passes |
| M3's proof (`refusals_test`) | the CheckTx pins read F-15's JSON log (`kinds`); `Recorded.check_tx` reads the kinds from it, and `Recorded.finalize_block` folds its results into WP33's hash as `FisheryApp.finalize_block` does | `proofs/refusals_test.py`, 6 passed | passes |

**Notes.** A committed block is trusted on replay, so FinalizeBlock does not check the tag and a replay needs neither the key nor an authority (M7a's keyless replay, `credentials.md`'s "the blocks alone"): with one validator the proposer is our own node, and ProcessProposal holds the check before commit. The `gating.worker` replay through the worker holds 3 ledger entries against the first run's 2, and the node halts at index 7 of 10: F-13's layer 2, as in matrix-c7. C7 carries the identified claims in `roles`, where M7a carries the roles its `Authority` maps them to: a default. Intake's form still runs after identification, at CheckTx, so a call both unidentified and malformed is refused as unidentified. The lines CheckTx refuses are F-4's form half and are not tagged; whether to tag them is the ACE's.

## The runs pasted

```text
$ pytest coverage/tests -q   (after the review's fixes)
86 passed in 4.55s
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (06:28:29, dev merged: replay_g's included)
67 passed in 298.66s (0:04:58)
$ python proofs/replay_g.py gating.worker   (06:33:38)
  first run app hash 206ca674e7b947da, 5 results, 2 ledger entries, the last 4626cdb0a325ebc6
  replay    app hash 206ca674e7b947da, 5 results, 2 ledger entries, the last 4626cdb0a325ebc6
$ python proofs/replay_g.py fishery.fixed   (06:34:03)
  first run app hash ef44c343f8c0acb2, 10 results, 0 ledger entries, the last -
  replay    app hash ef44c343f8c0acb2, 10 results, 0 ledger entries, the last -

$ actors.py dock_gate.calls; actors.py review_desk.desk; drive_entry.py tender.bids   (06:36:27 to 06:37:18, F1 narrowed)
tok-none enter                      | refused   credential   -         0    -/- | refused   credential   -         -      - | DIFFERS block entry seq - known spec/ gap (F-4)
10 calls, 10 differ (10 the known spec/ gap, F-4)
exit status 0
tok-zed decide                      | refused   x            -        20 revision | refused   x            -         -      - | DIFFERS block entry seq - known spec/ gap (F-4)
21 calls, 1 differ (1 the known spec/ gap, F-4)
exit status 0
close tok-nobody                    | refused   credential   -         5 refusal e05cc3<3cf808 | refused   credential   -         -      - | DIFFERS block entry seq -
14 calls, 9 differ (2 the known spec/ gap, F-4)
exit status 1

c6.py carried gating.index
none: close                         | refused   credential   -         6      - | refused   credential   -         -      - | DIFFERS at entry: credential not verified [base: credential not verified] known spec/ gap (F-4)
down: close                         | refused   credential   -         7      - | refused   credential   -         -      - | DIFFERS at entry: authority unreachable [base: authority unreachable] known spec/ gap (F-4)
13 calls, 7 differ (7 the known spec/ gap, F-4)
drive_entry.py tender.bids
close tok-nobody                    | refused   credential   -         5 refusal e05cc3<3cf808 | refused   credential   -         -      - | DIFFERS block entry seq -
bid bo 4 tok-bo                     | admitted  -            applied   6 bid by bo d5a7b8<e05cc3 | admitted  -            applied   5 bid by bo 689f8e<3cf808 | DIFFERS block 7 seq 5
call tok-cy                         | admitted  -            applied   7      - | admitted  -            applied   6      - | DIFFERS block 8 seq 6 known spec/ gap (F-4)
14 calls, 9 differ (2 the known spec/ gap, F-4)
```

**Counts:** 21 runs rerun, then 9 after the review's fixes (`tender.bids`, `gating.index` carried and replay, `gating.entry`, `gating.worker`, `dock_gate.calls`, `review_desk.desk`, `harbour.cases`, `harbour.jobs`); 7 summary lines moved, each by C-B5.29, and F1, as narrowed, leaves `tender.bids` 5 alone untagged. Of the rows, 4 pass and 2 differ (F-4, known; F-6, the node's).
