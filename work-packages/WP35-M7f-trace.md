# WP35-M7f: trace

The unit: the proof of (g), the pick of `notes/mission-3/research/mitigations/replay.md` for F-13 (briefs `briefs/wp35-common.txt` and `briefs/wp35-m7f-brief.txt`). Branch `WP35-M7f`, cut from `WP35-M7e` at `9b839c489` in its own worktree. All times are from `TZ=America/New_York date`, Fri 01 Jan 2027.

## What was read

`AGENTS.md`; both briefs; `replay.md` (sections 4 and 6, as M7e left them); `time.md`, sections 4 and 5 (M5's answer attached to the request's item; M5 built no proof app, so M7b's replay application was the base); M7b's `proofs/replay_app.py` and `replay_test.py`; C6's `c6.py`; WP33's `app/fishery_app.py`, `app/worker_app.py`, `app/worker.py`, `compare_worker.py`; `tests/support/world.py` (`EmulatedWorld`, `Sensor`, `Actuator`). No public source was needed beyond M7b's. No private source was opened, and no command was run inside a reference clone.

## Calls and their reasons

1. **The copy.** `PrepareProposal` builds a fresh application and gives it every committed block, then runs the proposal's items on it. No deep copy: the run's evaluator closes over its own application, so a copied state would resolve on the original. The committed blocks, the attachments in them, are all the copy needs; it reads no sensor while catching up.
2. **The attachment is an item before the request, not a changed request.** A changed request would have another hash, and the mempool removes committed transactions by hash, so the original would be proposed again. The proposer's added item never enters the pool (RP-1), and `CheckTx` refuses its form (WP33's `decode` knows no `attached`, code 1). It names the request's hash and the index the copy gave it.
3. **The run's world holds nothing** (`Gated`, a subclass of `EmulatedWorld` replacing `record`, as its docstring allows, set on the world the game's sensors are already bound to). In the copy a read goes to the system of record and is recorded; in `FinalizeBlock` it is served from the attachment. So the app hash's world is always empty (G-Y2) and every read in `FinalizeBlock` is counted.
4. **The window** is shown by the index: each attachment's `at` (the copy's index for the request, after this block's signals) equals the index `FinalizeBlock` gives the request.
5. **The cursor** (the PM's point, 05:29, after M7e's review): each record's token as last committed, folded in at `FinalizeBlock` from the attachment and hashed with the state. The copy starts from it and names the records changed since it. A unit test shows a proposal that never commits leaving it in place, and the next round naming the same change. The app hashes changed with it (50e19064... and 63400ab5... before). M7e's fixes (`4b170b145`) were merged in first, with no conflict (`24844ac3f`).

## Runs

- Tests first: `replay_g_test.py` at 05:24:56 with no module: `ImportError`. Then `replay_g.py`; 4 passed at 05:26:04 (32.63 s), first time. The cursor's test failed at 05:29:34 (no `changed`), then on a request that reads nothing (the call), and passed at 05:31:12 on `close`: 5 passed.
- Each node was started and stopped by its own PID (`compare.started`); none halted. At 05:26:45 and 05:31:51 the only CometBFT processes running were other sessions' (parents: a pytest in the WP35-M7e worktree, then `c5.py` in WP35-C7), not this unit's.

The runs, 05:31:17 and 05:31:30, with the cursor, whole; each ends with its exit status (the runs of 05:26, before the cursor, gave the same lines with the hashes 50e190645bbe83bb and 63400ab55161c54f):

```text
sequence gating.worker, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
cy: call                    | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
ana: bid ana 5              | admitted  -            applied   1      - | queued  | admitted  -            applied   1      - | same    block 4, receipt 5
bo: bid bo 4                | admitted  -            applied   2      - | queued  | admitted  -            applied   2      - | same    block 6, receipt 7
cy: close                   | admitted  -            applied   3      - | queued  | admitted  -            applied   3      - | same    block 8, receipt 9
cy: award                   | admitted  -            applied   4      - | queued  | admitted  -            applied   4      - | same    block 10, receipt 11

5 calls, 0 differ
a fresh application given the node's stored blocks:
  first run app hash cac11c3db7ef592c, 5 results, 0 ledger entries, the last -
  replay    app hash cac11c3db7ef592c, 5 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 8 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 16, missed 0
  readings made for their request's index: 5 of 5
  cursor: 2 records; the replay's the same: True
exit status 0
sequence fishery.fixed, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
harvest 4 h1 unreachable    | admitted  -            queued    1  52.00 | queued  | admitted  -            queued    1  52.00 | same    block 4
harvest 4 h1 +deferred(h1)  | admitted  -            queued    2      - | queued  | admitted  -            queued    2      - | same    block 6
harvest 3 h2 +mismatch(h1)  | admitted  -            applied   3  52.00 | queued  | admitted  -            applied   3  52.00 | same    block 8, receipt 9
harvest 4 outside=30        | admitted  -            stale     4  61.50 | queued  | admitted  -            stale     4  61.50 | same    block 10, receipt 11
harvest 4                   | admitted  -            applied   5  30.00 | queued  | admitted  -            applied   5  30.00 | same    block 12, receipt 13
harvest 4                   | refused   under_quota  -         6  26.00 | -       | refused   under_quota  -         6  26.00 | same    block 14
harvest 3 +done(h9)         | admitted  -            applied   7  26.00 | queued  | admitted  -            applied   7  26.00 | same    block 16, receipt 17
harvest 1                   | refused   under_quota  -         8  23.00 | -       | refused   under_quota  -         8  23.00 | same    block 18
harvest 4 h1                | admitted  -            stale     9      - | stale   | admitted  -            stale     9      - | same    block 19

10 calls, 0 differ
a fresh application given the node's stored blocks:
  first run app hash 589ecda587560cb5, 10 results, 0 ledger entries, the last -
  replay    app hash 589ecda587560cb5, 10 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 21 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 53, missed 0
  readings made for their request's index: 10 of 10
  cursor: 3 records; the replay's the same: True
exit status 0
```

## Checks

Fri 01 Jan 2027, 05:32:22 to 05:33:02, with the cursor (the first round, 05:27:25 to 05:28:45, gave the same with 4 passed); paths from the repository's root:

```text
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations work-packages/WP35-M7f-trace.md
26 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py -q
201 passed in 3.68s
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest -q notes/mission-3/research/mitigations/proofs/replay_g_test.py
5 passed in 32.85s
```
- Fri 01 Jan 2027 05:35: the fresh review's fixes applied by the PM, wording only. The attachment's values are unchecked with one validator; `changed` is unused in `FinalizeBlock` and the cannot-say path is not exercised; the replay's zero reads are structural, and what the proof asserts is that every read was served and none missed.
