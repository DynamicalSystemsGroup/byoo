# WP36-E4c: trace

C-B3.18's one-batch fixture through the node (`work-packages/briefs/wp36-e4c-brief.txt` and `wp36-common.txt`; approved by the ACE, WP36-decisions, 21:01). Worktree `../byoo-wt/WP36-E4c`, branch `WP36-E4c`, from `dev` at `1ecb3940b`. No private source opened; no reference clone run.

## Read

`AGENTS.md`; the two briefs; `notes/mission-3/closure/README.md` (its C-B3 and C-P4 rows, gap 9, the E4 and E4b sections); `fishery/sequenced.py`, `fishery/tests/test_sequenced.py` and `fishery/ledger.py`; `work-packages/WP36-E4b-trace.md`; WP36-decisions rows 21:00, 21:01, 22:12 and 22:15; C-B3.18 and item (b) (`bindings.md`), C-P4.7 and C-P4.8 (`parts.md`); WP35-C5's count rule (`coverage/c5.py`, `C5App._batch`, `on_node`); the harness's `carrier.py`, `game_app.py`, `actors.py`, `c6.py` (`GameWorkerApp`, `Carried`), `c8.py` (`Worked`, `GameWorker`), `mitigations/proofs/replay_g.py` (`Proposed`), WP33's `app/fishery_app.py`, `app/worker_app.py`, `app/worker.py`, `compare.py` and `node/configure.py`; `fishery/declaration.py`'s grants and actors; `notes/mission-3/conftest.py` (K0's `PINNED`); the glossary's section 8.

## Calls, each with its reason

1. **A module of its own.** `fishery/batched.py` and `fishery/tests/test_batched.py` are new; no shared code file changes. `Batched` is `Stamped` with WP35-C6's `GameWorkerApp` as a second base, so E4b's stamping runs unchanged on the worker application, and each receipt settles its write at its own index, where the entries its settling raises take the receipt's index, batch and place.
2. **The worker application, not (g).** `c8.Worked` (option (g)) closes each batch at its first request: its `PrepareProposal` copy breaks there, and its `ProcessProposal` rejects a second request. Batches of several requests under (g) would mean rewriting both. C-B3.18's fields do not depend on the replay's reads, so the fixture runs on WP33-U5b's worker application as C6 put it on any game, the one the C-P4 row cites for C-P4.7's lone receipt. The worker is `c8.GameWorker`, acting on the application's own emulated world, as C6's `acting` does.
3. **The count rule** (C-P4.8), as `C5App._batch` holds it. A batch is held until it holds three requests and receipts, and the item that meets the count closes it. Entry's records go first in a proposal, in no batch. `ProcessProposal` takes records alone, or records then one whole batch. `Stamped` counts the batches by the blocks that carry a sequenced item, so under the count a batch's number is its block's among those.
4. **The fixture's sequence.** Every action is a write or a read, and on the worker application a write is queued until its receipt. The worker sends each receipt with `broadcast_tx_commit` and waits, so at most one actuation may be open at once, or its receipt would wait past the RPC's timeout for a count it cannot meet. So the sequence is: the opening with two requests refused by role (the visitor's and the scientist's harvests), sent without waiting; the stranger's request refused at entry; and, once the worker's receipt of the opening is in the pool (`unconfirmed_txs`), two more refused requests, sent without waiting. The receipt and the two requests make one batch, in pool order: C-B3.18's test, a refusal at entry, then a receipt and two requests in one batch.
5. **Entry's record made when sent.** The first run built every call through entry before the node started, so the refusal's record took an arrival before the first batch's block. `on_node` now puts each group through entry when it sends it. The test asserts that the refusal's arrival falls between the two batches' block times.
6. **No base comparison.** C-B3.18's test needs none: it asks for each sequenced entry's fields and the refusal's, which the tests read from the ledger. The worker path can be compared with the base, as C6 and C8 do with `compare_worker.same` on the settled state; this fixture does not repeat that. The run prints each call's decision, move, $n$, block and index, and the worker's receipt. (Corrected in round A: the first reason given, that the lines would differ by the filling, did not hold.)
7. **Instants.** Each item's arrival and source instant is still its block's time, as in E4b: M5's clock item is not built (the candidate's section 4, the clock item among the engine's inputs; G-T1). So gap 9 stands; E4c does not move it. Version 2 is still put in `COVERED` only inside `covering()` (E4b-G1, the candidate's base defect 27).
8. **Rows.** The C-B3 row drops the fixture from its not-run list and names it in its working part (E4c), with `test_batched.py` beside `test_sequenced.py` as what a real component passes. C-B3 stays working in part: C-B3.16's other four operations are missing (E5). No row's status changes, so the counts line stands. No missing row is turned.
9. **Lock-only gate: reported to the PM.** `notes/mission-3/conftest.py`'s `PINNED` (K0) must list `closure/fishery/tests/test_batched.py` with `ROUND_TRIP`, as it lists `test_sequenced.py`. Without it, `BYOO_LOCK_ONLY=1` collection fails with `ModuleNotFoundError: No module named 'google'`, as I checked (22:25). That file is outside this unit's folder, so I reported it, not edited it. The line is `"closure/fishery/tests/test_batched.py": ROUND_TRIP,`.
10. **C-P4.13.** The fixture's batches hold several requests, so a test can tell C-P4.13's two values apart (the state the previous index left, against the batch's opening state), which the C-P4 row says E4b's null test cannot. Reported to the PM, who took it into round A. (Corrected in round A: it had read as out of scope and not acted on.)

## Tests first

`test_batched.py` before the module (22:21:26): `ModuleNotFoundError: No module named 'batched'`, at collection. With the module (22:22:24 to 22:22:30): `3 passed`. The in-process `ProcessProposal` test came after, as a guard against mutant 3, and passed on the code (22:22:50).

Three mutants of `batched.py` (22:23:04 to 22:24:20), the module put back after each (`cmp` clean):

```text
== mutant 1: no hold, the pool proposed whole
4 failed in 4.92s
== mutant 2: a count of two
FAILED test_c_p4_8_a_proposal_short_of_the_count_or_past_it_is_rejected
ERROR (the three tests on the node's fixture: the first group's third request never closes a batch)
1 failed, 3 errors in 64.08s (0:01:04)
== mutant 3: ProcessProposal takes any block
FAILED test_c_p4_8_a_proposal_short_of_the_count_or_past_it_is_rejected
1 failed, 3 passed in 5.04s
```

## Checks

`batched.py`'s run, 22:24:54 to 22:24:59, exit status 0, and `test_batched.py -v`, 22:24:59 to 22:25:04, `4 passed in 4.87s`, are pasted in `fishery/README.md`. E4b's `test_sequenced.py` (22:25:24 to 22:25:37): `18 passed in 12.19s`. Each node was started and stopped by its own PID (`compare.serving`); no node of this unit's was left running.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
28 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.49s
$ uv run --frozen pytest tests/scripts/test_record_pointers.py -q
5 passed in 15.15s
```

Lines (`git diff --cached --numstat`, the trace and the pasted run beside): `batched.py` 159, `test_batched.py` 86, `closure/README.md` 4 added and 1 removed, `fishery/README.md` 43, of which 22 are the pasted run and tests: 293 in all, 271 without the pastes, against the brief's 100 to 130 and the 600 stop. The trace, 57 lines, is beside. The module is larger than the estimate: it needs the worker's thread, sends without waiting, waits on the pool and on each request's commit, and prints the run; the count rule itself is 15 lines.

## Round A

From the fresh review (PM15: pass with fixes), test first:

1. **Rows** (F1). The C-P4 row names E4c's evidence for C-P4.8: a count of three closes each batch at its third sequenced item on the worker application, with a receipt counted alongside requests. It cites `test_c_p4_8_*` and `test_c_p4_13_*`. Its C-P4.13 clause now says E4c's batches of several separate the two values. Gap 9 says "E4b's and E4c's paths" and adds that under a count with no time closure a receipt waits for traffic, so the fixture keeps one actuation open. Gap 14 names E4c for C-B3.18. The E4c section lists the rows C-B3 and C-P4 and gaps 9 and 14 as changed.
2. **The last wait** (F2). `settled(w)` raises a RuntimeError carrying the worker's own error as soon as the worker stops. Before, a commit stall past CometBFT's 10 s ended 76 s later in "the node gave no answer in time". A receipt result of none now raises a RuntimeError, not a TypeError. A new test covers both without a node.
3. **C-P4.13** (the PM's call). A new test through the node checks that $n$ goes up by one within each batch: 0, 1 and 2, then 3 and 4 after the receipt. The batch's opening state would give 0, 0 and 0, then 3 and 3.
4. **Trace.** Calls 6 and 10 are corrected as above. K0's `PINNED` line for `test_batched.py` goes in at the gate, as the PM said.

Failing first (22:41:37 to 22:41:43): `1 failed, 5 passed`, the failure `module 'batched' has no attribute 'settled'`. The C-P4.13 test passed on the code as it stood: it reads the fixture's run and changes nothing. With `settled` (22:41:52 to 22:41:58): `6 passed in 5.16s`. `batched.py`'s run, 22:42:11 to 22:42:16, exits 0, with the same lines as before, times and hashes apart. The run and the tests are re-pasted in `fishery/README.md`.

Lines (`git diff --numstat`, additions plus removals, the trace and the re-paste beside): `closure/README.md` 8, `batched.py` 18, `test_batched.py` 17, and in `fishery/README.md` 2 of prose (the run's heading): 45, against about 24 and the 60 stop. The rest of `fishery/README.md`'s 26 is the re-paste, 24 lines.
