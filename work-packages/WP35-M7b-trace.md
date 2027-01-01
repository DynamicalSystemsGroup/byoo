# WP35-M7b: trace

The unit: replay through the actuator worker halts the node (C6's finding 1), traded and proved (briefs `briefs/wp35-common.txt` and `briefs/wp35-m7b-brief.txt`, at dev `7015c2232`). Branch `WP35-M7b`, cut from `WP35-C6` at `94938d0ae` in its own worktree. Its page is `notes/mission-3/research/mitigations/replay.md`; its proof is `proofs/replay_app.py` with `proofs/replay_test.py`. All times are from `TZ=America/New_York date`, Fri 01 Jan 2027.

## What was read

- `AGENTS.md`; both briefs; `WP35-scope-of-work.md`; `WP35-decisions.md` (all rows); `MISSION-3-decisions.md`, 02:08, 02:09 and 02:22.
- C6's driver, sequence and tests (`coverage/c6.py`, `sequences/gating.py`, `tests/test_c6.py`) and C6b's fragment and trace (branch `WP35-C6b`, `9db033395`); C1's `drive.py` and `game_app.py`; WP33's `compare.py`, `compare_worker.py`, `app/fishery_app.py`, `app/worker.py`, `app/worker_app.py`, `app/readings.py`; `tests/support/world.py` (`EmulatedWorld`, `Sensor`).
- The mitigation pages `refusals.md` (option (a)), `readings.md` (P-4), `worker.md` (W-1, WR-6), with M4's `readings_app.py`.
- WP32's `../reuse/blockchain.md` (CometBFT, Would change), `../reuse/recommendation.md` (sections 1 and 2), `../reuse/event-sourcing-workflow.md` (the family, Temporal); the design record's `trade-studies/oracle.md` for the record's form; `whole-design-review.md`'s packet for the item's form.
- Contracts: C-B5.16, C-B5.28, C-B5.33 to C-B5.35, C-B1.1 to C-B1.16, C-P1.9, C-P4.6, C-B3.17. Glossary section 8, by eye.
- Public sources, read 04:34 to 04:36: the six of the page's section 2 (CometBFT v0.38.17's `abci++_methods.md`; Connect's `README.md` and `abci/preblock/oracle/README.md`, and the archived repository's page; Pyth's pull integration on EVM and pull updates pages; Fowler's Event Sourcing; Temporal's Workflow definition).

No private source was opened, and no command was run inside a reference clone.

## Calls and their reasons

1. **The two layers.** The PM relayed C6's review at 04:43: the recorded halt is the app hash covering the emulated world (WP33's `app_hash`), before any read. This unit had reasoned the same from the code at 04:34 (the hash covers `run.world`, which the worker writes; the replaying application starts from a fresh world) and built the check into the proof: `Unhashed` leaves the world out of the hash, and `unhashed(game, left)` gives the replay a fresh world (as the harness does) or the world as the first run left it (as a real restart would). Both still depart, at a request that reads a write. The page states both layers, adds option (f), and the packet item carries both.
2. **The pick proved on C6's own worker application.** `Recorded` subclasses `GameWorkerApp`; the run's world becomes the readings held, set from each reading's records with their tokens (through `EmulatedWorld`'s own store, whose class docstring names `record`, `put` and `held` as the representation). The system of record is a second run's world, which the worker and the reader act on. No harness file is edited.
3. **The reader in the worker's broadcast.** `Sensing` commits a reading before each request the harness sends, so `compare_worker.on_node` runs unchanged.
4. **One source for the reader.** The reading carries every record of the system of record under one bound source, so one form serves both games; each game's sensors then read their own variables from what is held.
5. **Both games.** The fishery is run as well as the call for bids, at the PM's note that its halt is not the tender's alone.
6. **The engines question answered no**, with the reason in the page's section 5; WP32's trade is not weighed again. One row of it (readings entering the order listed under option 1 only) is named as belonging to every replaying option.
7. **New gaps (02:22).** G-Y1 (a reading older than the request) traded in the page; G-Y2 (the app hash covering the system of record) is WP33's harness fault, reported for a fix forward in WP33.

## M7e, the fix forward (from 05:16)

Brief `briefs/wp35-m7e-brief.txt`; branch `WP35-M7e`, cut from `WP35-M7b` at `95c4e826b`. M7b's fresh review failed on the trade (`WP35-decisions.md`, 05:12); its code, numbers and runs stood. Read: `time.md`, sections 4 and 5; `fourth-form.md` (the re-estimate); `WP32-decisions.md`, 19:30; the packet's L-1 row. Calls:

1. **(g) added**, M5's shape, and weighed on every criterion; (a) and (e) each move to 4 on criterion 3 on L-1's ground; T and (f) to 4 on criterion 6. M7b's tables are kept as the record. The sweep and both 20,000-draw sets were rerun at seed 4 (a scratch script, not kept). (g) leads (e) by 0.05; the draws split, and the page says so.
2. **No text for (g)**: each clause of the brief is read in the page's section 6, on M5's reading of the estimate's answer. The packet item becomes a row for sight.
3. **The engines section rewritten**: the finding belongs to engines that replay their inputs; WP32 stands on L-1 (19:30). M7b's WP32 row correction is withdrawn (the ACE's correction of his own addition, 05:12).
4. **Smaller fixes**: C-B5.34's text says "every reading"; C-B1.3 and C-B1.4 added; G-Y1's remainder stated; G-Y2's file is U5b's `worker_app.py` and C6's `GameWorkerApp`; the unhashed cases now assert the halt (rerun 05:18:34 to 05:21:01, 6 passed). Cut: the flip table's restated line, this trace's old call 8, (e)'s nine pasted rows. (g)'s proof is M7f's and is not built here.

## Runs

- Tests first: `replay_test.py` at 04:36:17 with the module held aside: `ModuleNotFoundError: No module named 'replay_app'`. Then the module; the two tests without the node passed at 04:36:22, and all six at 04:38:22 (112.83 s).
- After the layer-2 variants were added: six passed at 04:43:55 (145.72 s), pasted in the page.
- Each node was started and stopped by its own PID (`compare.started`); every wait was on the node's state (a commit, the RPC, the replayed sequence index).
- The trade's numbers: a scratch script, not kept (the page's Robustness).

The fishery's run, 04:39:42 to 04:41:15, whole but for the panics' full hashes, cut at "Got"; its last line is the exit status:

```text
2027-01-01T09:39:42+00:00 | sequence fishery.fixed

today, as C6 ran it:
  first run app hash dfc028fe14b517d5, 10 results, 0 ledger entries, the last -
  replay    app hash 25b2b7a1529b56ba, 2 results, 0 ledger entries, the last -
  the node halts at sequence index 3 of 18: panic: block.AppHash does not match AppHash after replay. Got ...
  results, ledger, app hash: DIFFER, same, DIFFER
  replay agrees: False

today, the world out of the app hash, the replay on a fresh world:
  first run app hash 63400ab55161c54f, 10 results, 0 ledger entries, the last -
  replay    app hash ca25857ba17ddf67, 7 results, 0 ledger entries, the last -
  the node halts at sequence index 13 of 18: panic: block.AppHash does not match AppHash after replay. Got ...
  results, ledger, app hash: DIFFER, same, DIFFER
  replay agrees: False
  first divergence (request, first run, replay): (2, ['admitted', [], 'queued', 1, 52.0], ['admitted', [], 'queued', 1, 40.0])

the same, the replay meeting the world as left:
  first run app hash 63400ab55161c54f, 10 results, 0 ledger entries, the last -
  replay    app hash 794b30a1e20e2365, 2 results, 0 ledger entries, the last -
  the node halts at sequence index 3 of 18: panic: block.AppHash does not match AppHash after replay. Got ...
  results, ledger, app hash: DIFFER, same, DIFFER
  replay agrees: False
  first divergence (request, first run, replay): (2, ['admitted', [], 'queued', 1, 52.0], ['refused', [[['not admissible'], ['under_quota']]], None, 1, 23.0])

option (e), readings as their own transactions:
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 3, receipt 4
harvest 4 h1 unreachable    | admitted  -            queued    1  52.00 | queued  | admitted  -            queued    1  52.00 | same    block 6
harvest 4 h1 +deferred(h1)  | admitted  -            queued    2      - | queued  | admitted  -            queued    2      - | same    block 9
harvest 3 h2 +mismatch(h1)  | admitted  -            applied   3  52.00 | queued  | admitted  -            applied   3  52.00 | same    block 12, receipt 13
harvest 4 outside=30        | admitted  -            stale     4  61.50 | queued  | admitted  -            stale     4  61.50 | same    block 15, receipt 16
harvest 4                   | admitted  -            applied   5  30.00 | queued  | admitted  -            applied   5  30.00 | same    block 18, receipt 19
harvest 4                   | refused   under_quota  -         6  26.00 | -       | refused   under_quota  -         6  26.00 | same    block 21
harvest 3 +done(h9)         | admitted  -            applied   7  26.00 | queued  | admitted  -            applied   7  26.00 | same    block 24, receipt 25
harvest 1                   | refused   under_quota  -         8  23.00 | -       | refused   under_quota  -         8  23.00 | same    block 27
harvest 4 h1                | admitted  -            stale     9      - | stale   | admitted  -            stale     9      - | same    block 29

10 calls, 0 differ
a fresh application given the node's stored blocks:
  first run app hash 384302db79bccb73, 10 results, 0 ledger entries, the last -
  replay    app hash 384302db79bccb73, 10 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  replay agrees: True
exit status 0
```

## Checks

Fri 01 Jan 2027, 04:48:00 to 04:50:31, on the worktree before the commit; the vocabulary line's paths are shown from the repository's root:

```text
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations
23 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py -q
201 passed in 2.98s
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest notes/mission-3/research/mitigations/proofs/replay_test.py -q
6 passed in 145.30s (0:02:25)
```

M7e's checks, Fri 01 Jan 2027, 05:21:17 to 05:21:24 (paths from the repository's root):

```text
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations work-packages/WP35-M7b-trace.md
24 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py -q
201 passed in 3.10s
```
- Fri 01 Jan 2027 05:28: the fresh review's fixes applied by the PM: the packet item shows (g) and (e) side by side with no lean, the margin, the hinge and (g)'s proof as M7f's, and is a default he may overturn (the ACE, 05:22). Section 3's recommendation and section 6's hinge and C-B1.5 ground were added, and criterion 4's flip reads "at or above 0.5".
