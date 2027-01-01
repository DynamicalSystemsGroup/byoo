# Matrix fragment: WP35-C7f

- **Unit:** C7f, C7d's remainder: an item's instant judged in the proposal path (M1's trigger 1, `../../../mitigations/profile.md`, section 2.5), in part. The unit stopped at its bound of 60 changed lines of code and tests. Built on the carrier: (1) ProcessProposal rejects a block holding a request or record past its instant, judged against the block's time (`request.time`), after the tag check (`peeled`'s `now`). PrepareProposal leaves out a pooled request past its instant, judged against its own request's time, in `tagged_only`, so C5's application (`C5App`), which calls it, leaves it out too. (2) FinalizeBlock passes over an item past the header's time: code 5, log `expired`, no index and no record (the set of committed nonces does not take its nonce). The header's time is in the block, so a replay judges alike.
- **Not touched:** `carrying()`, and its call in `prepare_proposal`. The PM's message during the unit said C7d's fresh review found held records returning to proposals once their nonce is pruned, and that the fix, `carrying()` keeping only records with `until >= now`, is being made on WP35-C7d and merged into C7f. So the held records a proposal carries first are that fix's to judge. The pool's records were not: C7f's fresh review found one past its instant still proposed, and the proposer's own ProcessProposal rejecting the block. The PM's fix round adds the same `_past` judgement to the pool's records in `carrying()`, and the test now leaves entry's pooled record out as well.
- **Left for a further unit:** (3) `C5App` judging against the clock item's `at` in its PrepareProposal, ProcessProposal and FinalizeBlock, and pruning its set of committed nonces there. As built, C5's application leaves a pooled request past its instant out, judged by the header's time, but its ProcessProposal does not yet judge the instant (it calls `peeled` with none), its FinalizeBlock does not pass an item over, and its set is not pruned. So C-B5.16's "passes in part" stands as matrix-c7d has it. The draft of (3) was about 24 lines of code (`c5.py` 22, the carrier's pruning made a method) and 20 of tests (a run of twelve blocks over a 0.1 s window, the set staying under its count).
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests/test_c7f.py`; the proofs add `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027: the test first at 08:57:17; the coverage and round-trip tests 09:00:41 to 09:02:15; the sequences 09:02:29 to 09:04:08; the proofs 09:00:41 to 09:05:49. All on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID.

## The summary lines that moved

No summary line moved. Rerun and kept their lines: `drive_entry.py tender.bids`, `c6.py entry gating.entry`, `c6.py replay gating.index` (first run and replay at the same app hash, `11386aae13764063`; the app hash covers each nonce's instant and differs from run to run, as in matrix-c7d), `c5.py harbour.cases` in both forms, and `c5.py harbour.jobs` (as it stands DIFFER, DIFFER, DIFFER, the F-7 instance matrix-c7 records; on the clock item same). On the honest path every instant is the window (600 s) past its entry, so no block's time passes it.

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.29 (entry adds no refusal type), the proposal's side | a block holding entry's record and cy's request, both past their instants, is rejected at ProcessProposal, and the same block at time 0 is accepted. The request from the pool is left out of PrepareProposal's proposal. FinalizeBlock passes over both with code 5, `expired`: no index (`seq` stays 0), no record (the set stays empty) and no refusal type | `tests/test_c7f.py::test_a_block_past_an_instant_is_rejected_left_out_and_passed_over_on_the_carrier_and_c5` (the application, called as the node calls it) | passes on the carrier. C5's application leaves the request out of its proposal in both forms, but does not yet judge at ProcessProposal or FinalizeBlock (the further unit) |
| C-B5.2 (the resent tag, after pruning), in a proposer's block | a pruned nonce's resend is past its instant, so a block holding it is rejected, not only refused at CheckTx: the gap matrix-c7d left open | the same test | passes on the carrier. C5's application, the further unit |
| C-B5.16 (what the working state may grow with) | unchanged from matrix-c7d: bounded on the carrier; C5's application does not yet prune | matrix-c7d's test | passes in part, as matrix-c7d has it (the further unit) |

**Notes.** The judgement uses each phase's own time: PrepareProposal its request's, ProcessProposal and FinalizeBlock the block header's. An item the proposer saw as live can be passed over in FinalizeBlock only if the header's time passes its instant, which the proposer's own PrepareProposal judges first, for requests, held records and pooled records alike (the fix round). A request left out stays in the pool until the pool's recheck evicts it (CheckTx, wall clock, C7d).

## The runs pasted

```text
$ pytest coverage/tests/test_c7f.py -q   (before the code, 08:57:17)
E       assert [1, 1] == [1, 2]   (ProcessProposal accepted the block past its instants)
$ pytest coverage/tests/test_c7f.py -q   (after)
1 passed in 0.19s
$ scratch: the same proposals at time 0 (not kept as a test): not vacuous
carrier at 0: 1
c5 False at 0: 1
c5 True at 0: 2
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (09:00:41)
67 passed in 307.25s (0:05:07)
$ pytest roundtrip/coverage/tests roundtrip/tests -q   (09:00:41)
155 passed in 93.46s (0:01:33)
$ drive_entry.py tender.bids
14 calls, 9 differ (9 the known spec/ gap, F-4)
$ c6.py entry gating.entry
7 calls, 6 differ (6 the known spec/ gap, F-4)
$ c6.py replay gating.index
13 calls, 7 differ (7 the known spec/ gap, F-4)
  first run app hash 11386aae13764063, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  replay    app hash 11386aae13764063, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  results, ledger, app hash: same, same, same
$ c5.py harbour.cases   (both forms)
10 calls, 2 differ (2 the known spec/ gap, F-4)
  results, app hash, node running: same, same, same
$ c5.py harbour.jobs
6 calls, 0 differ
  as it stands: results, app hash, node running: DIFFER, DIFFER, DIFFER   (F-7, as matrix-c7)
  on the clock item: same, same, same
```

**Counts:** 5 sequences run; no summary line moved. Of the rows, 2 pass on the carrier (C5's side is the further unit) and 1 stays in part; none differ. Open until the further unit: under `C5App` a proposer's block holding an item past its instant is not rejected, since its ProcessProposal judges nothing against the clock item's instant yet.
