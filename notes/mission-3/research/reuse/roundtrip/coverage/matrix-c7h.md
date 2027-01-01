# Matrix fragment: WP35-C7h

- **Unit:** C7h, C7g's remainder (M1's trigger 1, `../../../mitigations/profile.md`, section 2.5). Both items of the brief are built, and the halt C7g's fresh review named is closed. (1) A held refusal record not yet linked is tagged again each time it is proposed: the same record and nonce, a fresh instant (the window past the proposal's instant), and entry's tag under the live key (`signed`). So a record is still linked once after a stall longer than the window. It leaves `held` once a committed block links it. Replay reads the committed block and needs no key. A restart reloads `held` from the rig's file, and the replay from height 0 drops the linked records again. C7f's filter on the pool's records is unchanged. (2) `C5App`'s PrepareProposal judges by the clock item's `at`, in ns, as its ProcessProposal does. It passes that instant to both `carrying` and `tagged_only`, and falls back to the header's time without the clock item. So an item whose instant falls between the header's time and `at` is left out, not proposed and then rejected by `C5App`'s own ProcessProposal.
- **The halt closed (C7g's fresh review):** CometBFT v0.38.17's proposer calls ProcessProposal on its own block, and the header's time stays fixed across rounds at one height. Before this unit, a held refusal whose wake came more than the window later on an idle chain was carried by the header's time and rejected by the clock item's at every round. The test below reproduces it on the code before this unit (statuses 2, 2, 2) and passes on it (1, 1, 1). Both items are needed: without the fresh instant the record would be left out and never linked; without `at` in PrepareProposal it would be tagged by the header's time and still rejected.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests/test_c7g.py`; the proofs add `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027: the tests first at 09:24:43 and 09:32:17; the sequences 09:26:42 to 09:27:50; the coverage and round-trip tests 09:32:45 to 09:34:22; the proofs 09:32:45 to 09:37:49. All on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID.

## The summary lines that moved

No summary line moved. Rerun and kept their lines: `c5.py harbour.cases` in both forms, and `c5.py harbour.jobs` ("as it stands" DIFFER, DIFFER, DIFFER, the F-7 instance matrix-c7 records; on the clock item same, same, same); `c6.py replay gating.index` (first run and replay at the same app hash, `1f84737b56ce8978`, which differs from run to run, as in matrix-c7d). C7h's fresh review reran, with their lines unchanged, `drive_entry.py route_choice_entry.refused` and `stock_gauging_entry.refused` (4 calls, 3 differ, 3 the known gap, each) and `tender.bids` (14 calls, 9 differ, 9 the known gap); these carry CheckTx records, so the retag runs on every held record through the node, and `at` judges every proposal on the clock item. What the honest path never reaches are the edges: a record past its window, and an item expiring between the header's time and `at`; the tests reach those.

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.29 (entry adds no refusal type; a refusal record is not lost), after a stall longer than the window | under `C5App` on the clock item, a held record written at t, then a wake at t + 700 s with a 600 s window: three rounds at one height, the header's time fixed, each proposal carries the record tagged again and each is accepted by the proposer's own ProcessProposal. The committed block links it once, and `held` is then empty, so the next proposal carries nothing | `tests/test_c7g.py::test_a_held_record_past_its_instant_is_carried_accepted_and_linked_once` (the application, called as the node calls it, with entry's clock and the clock item's source set by the test) | passes. This closes matrix-c7g's open item (3) and the halt its review named |
| C-B3.8 (one refusal, one entry in the chain of no case), across a restart | a restart reloads the record from the rig's file; replaying the committed block links it once and drops it from `held` | the same test | passes |
| C-B5.29, `C5App`'s proposal side | `C5App`'s PrepareProposal leaves out a request past the clock item's `at` though live by the header's time (0); a block holding it, built by hand, is rejected at ProcessProposal and passed over at FinalizeBlock (code 5, `expired`) | `tests/test_c7g.py::test_c5_rejects_passes_over_and_prunes_on_the_clock_items_instant` | passes at PrepareProposal, ProcessProposal and FinalizeBlock. This closes matrix-c7g's "PrepareProposal still judges by the header's time" |

**Notes.** C7f's check that `C5App` leaves out a pooled request past the header's time now sets the clock item's source past it too, since on the clock item `C5App` judges by `at`, not by the header's time. A record tagged again keeps its nonce, so the nonce check and the pruning stand as matrix-c7d and matrix-c7g have them.

## The runs pasted

```text
$ pytest coverage/tests/test_c7g.py -q   (the code before this unit, 09:24:43 and 09:32:17)
E       assert [b'{"clock": ...'] == []   (C5App's PrepareProposal proposed the request past `at`)
E       assert ([2, 2, 2] == [1, 1, 1]   (the held record rejected at every round)
$ pytest coverage/tests/test_c7g.py test_c7f.py test_c7d.py test_c5.py -q   (after, 09:32:29)
13 passed in 11.36s
$ pytest roundtrip/coverage/tests roundtrip/tests -q   (09:32:45)
158 passed in 96.69s (0:01:36)
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (09:32:45)
67 passed in 302.84s (0:05:02)
$ c5.py harbour.cases   (both forms)
10 calls, 2 differ (2 the known spec/ gap, F-4)
  results, app hash, node running: same, same, same
$ c5.py harbour.jobs
6 calls, 0 differ
  as it stands: results, app hash, node running: DIFFER, DIFFER, DIFFER   (F-7, as matrix-c7)
  on the clock item: same, same, same
$ c6.py replay gating.index
13 calls, 7 differ (7 the known spec/ gap, F-4)
  first run app hash 1f84737b56ce8978, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  replay    app hash 1f84737b56ce8978, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  results, ledger, app hash: same, same, same
```

**Counts:** 3 sequences run (5 forms); no summary line moved. Of the rows, 3 pass; none differ. Nothing of the brief is left open.
