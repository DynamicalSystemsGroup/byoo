# Matrix fragment: WP35-C7g

- **Unit:** C7g, C7f's remainder: C5's application (`C5App`) on the clock item (M1's trigger 1, `../../../mitigations/profile.md`, section 2.5), in part. Items (1) and (2) of the brief are built. Item (3) is not: it would have taken the unit past its stop of 60 changed lines of code and tests. What is built: (1) `C5App`'s ProcessProposal judges each item's instant against the clock item's `at`, converted from seconds to ns. It rejects a block holding an item past that instant, after the tag check (`peeled`, whose `now` is now required, so a caller can no longer leave the judgement off by leaving `now` out). Its FinalizeBlock passes over such an item: code 5, log `expired`, no index, and its nonce does not enter the set. Without the clock item, both judge by the header's time, as the carrier does. (2) The carrier's pruning is a method, `pruned`, and `C5App`'s FinalizeBlock calls it on the clock item's instant. The clock item is in the block, so a replay judges and prunes alike.
- **A halt this unit brings in, closed by C7h (C7g's fresh review):** `C5App`'s PrepareProposal runs `carrying` and `tagged_only` by the header's time, while its ProcessProposal now judges by the clock item's `at`. CometBFT v0.38.17's proposer calls ProcessProposal on its own block, and the header's time stays fixed across rounds at one height. So a held refusal whose wake comes more than the window later on an idle chain is carried and rejected at every round (a probe: statuses 2, 2, 2; before C7g, 1, 1, 1). No recheck clears it, since the record is held, not pooled, and a restart reloads it. C7h passes `at` to both.
- **Left for a further unit:** (3) a held record not yet linked, tagged again with a fresh instant when it is proposed, keeping its nonce, so that a record written to the rig's file is still linked once after a stall longer than the window (C-B5.29, C-B3.8). Also left: `C5App`'s PrepareProposal judging by the clock item's `at`. It still judges pooled requests by the header's time (`tagged_only`), which trails the clock item's instant. So an item whose instant falls between the two would be proposed, and then rejected by `C5App`'s own ProcessProposal. On a single validator the header's time stays the same across rounds at a height, so the rejection could repeat until the pool's recheck, and the recheck runs only after a commit. This needs an item pooled for about a whole window (600 s) that expires in the gap, about one block's interval. A draft of both, 25 changed lines of code and about 20 of tests, is named in the unit's trace.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests/test_c7g.py`; the proofs add `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027: the test first at 09:16:04; the sequences 09:17:10 to 09:18:17; the coverage and round-trip tests 09:16:57 to 09:18:34; the proofs 09:16:57 to 09:22:10. All on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID.

## The summary lines that moved

No summary line moved. Rerun and kept their lines: `c5.py harbour.cases` in both forms, and `c5.py harbour.jobs` ("as it stands" DIFFER, DIFFER, DIFFER, the F-7 instance matrix-c7 records; on the clock item same, same, same); `c6.py replay gating.index` (first run and replay at the same app hash, `9b3e9e0958985636`, which differs from run to run, as in matrix-c7d). On the honest path every instant is the window past its entry, so no clock item passes it.

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.16 (what the working state may grow with) | under `C5App` on the clock item with a 0.1 s window, twelve blocks 0.05 s apart, each holding a fresh request: each block is accepted, each request is committed (`seq` 12), and the set of committed nonces holds at most 2 after each block (this block's request and the one before it, whose instant is this block's) | `tests/test_c7g.py::test_c5_rejects_passes_over_and_prunes_on_the_clock_items_instant` (the application, called as the node calls it, with entry's clock and the clock item's source set by the test) | passes: bounded on the carrier (matrix-c7d) and on `C5App`. This closes matrix-c7d's "passes in part". Whether the set belongs on the clause's list is as matrix-c7c's note reads it, for his sight |
| C-B5.29 (entry adds no refusal type), `C5App`'s proposal side | a block whose clock item is past its request's instant is rejected at ProcessProposal, though every header's time is 0, so the rejection is the clock item's. FinalizeBlock passes the request over with code 5, `expired`: no index, and the set stays empty | the same test | passes at ProcessProposal and FinalizeBlock. `C5App`'s PrepareProposal still judges by the header's time (the further unit) |
| C-B5.2 (the resent tag, after pruning), in a proposer's block under `C5App` | a pruned nonce's resend is past its instant, so a block holding it is rejected under `C5App` as on the carrier (matrix-c7f) | follows from `at` strictly increasing (ProcessProposal requires `at > last`); no resend is tested | passes |

**Notes.** `C5App` judges by the clock item's instant where a block holds one, and by the header's time otherwise. Before any clock item is committed, its instant is 0 and the header's time stands in. In FinalizeBlock the clock item comes first, so the items after it are judged by its instant, and the set is pruned by it.

## The runs pasted

```text
$ pytest coverage/tests/test_c7g.py -q   (before the code, 09:16:04)
E       assert ([1, 1, 1, 1, 1, 1, ...] == [2, 1, 1, 1, 1, 1, ...]   (the block past its clock item's instant accepted)
$ pytest coverage/tests/test_c7g.py test_c7f.py test_c7d.py test_c5.py -q   (after, 09:16:10)
12 passed in 11.20s
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (09:16:57)
67 passed in 311.39s (0:05:11)
$ pytest roundtrip/coverage/tests roundtrip/tests -q   (09:16:57)
157 passed in 96.07s (0:01:36)
$ c5.py harbour.cases   (both forms)
10 calls, 2 differ (2 the known spec/ gap, F-4)
  results, app hash, node running: same, same, same
$ c5.py harbour.jobs
6 calls, 0 differ
  as it stands: results, app hash, node running: DIFFER, DIFFER, DIFFER   (F-7, as matrix-c7)
  on the clock item: same, same, same
$ c6.py replay gating.index
13 calls, 7 differ (7 the known spec/ gap, F-4)
  first run app hash 9b3e9e0958985636, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  replay    app hash 9b3e9e0958985636, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  results, ledger, app hash: same, same, same
```

**Counts:** 3 sequences run (5 forms); no summary line moved. Of the rows, 3 pass; none differ. Open until the further unit: item (3), and `C5App`'s PrepareProposal judging by the clock item's instant.
