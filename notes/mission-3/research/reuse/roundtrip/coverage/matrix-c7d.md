# Matrix fragment: WP35-C7d

- **Unit:** C7d, the custodian's expiry window on entry's tag (M1's trigger 1, `../../../mitigations/profile.md`, section 2.5), in part: the unit stopped at its bound of 60 changed lines of code and tests. Built: (1) entry's tag binds an instant, `until`, now plus the custodian's window (`carrier.WINDOW`), beside the nonce; `attested` requires it. (2) CheckTx refuses an item past its instant, against the wall clock, with code 5 and log `expired`: below byoo's refusals, as "not from intake" is, with no record and no index. (4) `Carrier.seen` is `{nonce: until}`, pruned in FinalizeBlock where the instant is before the block header's time, and kept in the app hash, so a replay rebuilds it. M7a's entry path (`c6.entered`) binds the instant as it binds the nonce.
- **Left for a further unit** (the PM asked for it here during the runs, after an automated review of the code commit; it passes the stop, so it is reported, not built): (3) the judgement of an item against the block's time in PrepareProposal and ProcessProposal, and FinalizeBlock's passing over of an item past its instant (code 5, `expired`, no index); and C5's application (`C5App`), which keeps its own FinalizeBlock, so its set is not yet pruned and its items are not yet judged against the clock item's `at`. CheckTx's refusal applies to C5's application already, since it is the carrier's.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests/test_c7d.py`; the proofs add `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027: the tests and proofs 08:39:13 to 08:45:52; the sequences 08:44:28 to 08:49:41, the worker paths and M7f's `replay_g.py` again with `--with websockets==17.4` 08:50:50 to 08:52:46; on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID.

## The summary lines that moved

No summary line moved. Rerun and kept their lines: `drive_entry.py tender.bids`, `.tie`, `route_choice_entry.refused`, `stock_gauging_entry.refused`; `actors.py dock_gate.calls`, `.lost`, `.status`, `review_desk.desk`; `c6.py carried gating.index`, `entry gating.entry`, `worker gating.worker` (halts at index 7 of 10) and `worker fishery.fixed` (halts at index 3 of 18), both F-13's layer 2 as in matrix-c7; `c6.py replay gating.index` and `replay gating.worker`; `queries.py`'s three; `c5.py harbour.cases`, `.jobs` (as it stands DIFFER, DIFFER, DIFFER, the F-7 instance matrix-c7 records; on the clock item same), `.counted` and `.bound` (as it stands held, never committed: [4, 5], as matrix-c7 records), in both forms; `replay_g.py gating.worker` and `fishery.fixed`. Only the app hashes moved, which cover each nonce's instant now and differ from run to run as before: `replay gating.index` `d69d14554e8ee74c`, `replay gating.worker` `9aebd8d7685a6e03`, `replay_g.py gating.worker` `e779d9d80867107b`, `fishery.fixed` `2103428fa6b5319d`, each the same in both runs.

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.16 (what the working state may grow with) | the set of committed nonces is held for the window and pruned at each block: with a 1 s window, cy's call of `gating.index` entered again at each block, the set holds one or two nonces at each of eight blocks (heights 2 to 9: 1, 2, 1, 1, 1, 1, 1, 1); in the test, the first nonce leaves the set, and over four commits past that prune the set holds at most 3 | `tests/test_c7d.py::test_expired_and_pruned_submissions_are_refused_seen_stays_bounded_and_replays` (the node) | passes in part: bounded on the carrier; C5's application keeps its own FinalizeBlock and does not yet prune (the further unit). Whether the set belongs on the clause's list is as matrix-c7c's note reads it, for his sight |
| C-B5.29 (entry adds no refusal type) | a submission past its instant is refused at CheckTx with code 5, `expired`, as an untagged one is: no refusal type, no record (the application's pending records stay empty) and no index | the same test | passes at CheckTx; the proposal's and FinalizeBlock's side is the further unit's |
| C-B5.2 (the resent tag, after pruning) | the first call's bytes, sent again once its nonce is pruned, are refused with code 5, `expired`: a pruned nonce is always past its instant | the same test | passes |
| The keyless replay (C-B5.16; `credentials.md`, "the blocks alone") | a fresh application holding no key, given the node's stored blocks, reaches the first run's app hash and holds the same set, pruned by the stored headers' times | the same test | passes |

**Notes.** The window is the custodian's alone (`carrier.WINDOW`, 600 s here; the test sets 1 s). A game's shortening of it has no declaration slot: it would be new contract text, shaped like C-P4.12's span and C-B2.6, and is his (R-15), for the packet; it is not built. A caller whose submission expires submits again, as a new submission; C-B5.26's identity handles a repeat.

## The runs pasted

```text
$ pytest coverage/tests/test_c7d.py -q   (before the code)
FAILED ... AttributeError (carrier has no WINDOW)
$ pytest coverage/tests/test_c7d.py -q   (after)
1 passed in 5.08s
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (08:39:13)
67 passed in 304.41s (0:05:04)
$ pytest coverage/tests roundtrip/tests -q   (08:44:18)
154 passed in 92.29s (0:01:32)
$ scratch: len(seen) after each commit, 1 s window
height, len(seen) after each commit, 1 s window: [('2', 1), ('3', 2), ('4', 1), ('5', 1), ('6', 1), ('7', 1), ('8', 1), ('9', 1)]
$ drive_entry.py tender.bids
14 calls, 9 differ (9 the known spec/ gap, F-4)
$ c6.py entry gating.entry
7 calls, 6 differ (6 the known spec/ gap, F-4)
$ c6.py replay gating.index
13 calls, 7 differ (7 the known spec/ gap, F-4)
  first run app hash d69d14554e8ee74c, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  replay    app hash d69d14554e8ee74c, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  results, ledger, app hash: same, same, same
$ c5.py harbour.cases   (both forms)
10 calls, 2 differ (2 the known spec/ gap, F-4)
  results, app hash, node running: same, same, same
```

**Counts:** 25 runs; no summary line moved, only app hashes. Of the rows, 3 pass and 1 passes in part (C-B5.16, the set unpruned in C5's application); none differ. Open until the further unit: a proposer can put a pruned nonce's resend in a block, and ProcessProposal does not reject it, since it judges nothing against the block's time yet; under one honest validator CheckTx keeps it out of the pool. A record CheckTx holds was the exception: once its nonce was pruned it came back into every proposal; the fix round keeps a held record pending only while it is uncommitted and not past its instant at the header's time, so it is proposed and linked once, across a restart too (`tests/test_c7d.py::test_a_held_record_is_proposed_and_linked_once_after_its_nonce_is_pruned`).
