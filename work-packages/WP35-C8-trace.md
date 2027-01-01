# WP35-C8: trace

The unit: the actuator worker across the other games on (g), FinalizeBlock reading the cursor, and the "cannot say" path (briefs `briefs/wp35-common.txt`, `briefs/wp35-c-common.txt` and `briefs/wp35-c8-brief.txt`, with its update after gate pm15-18). Branch `WP35-C8`, cut from dev at `53097a852`, which holds the C7 chain. All times are from `TZ=America/New_York date`, Fri 01 Jan 2027.

## What was read

`AGENTS.md`; the three briefs; `coverage/README.md`, `c6.py`, `c5.py`, `carrier.py`, `actors.py`, `drive.py`, `game_app.py` and the four games' sequences; `matrix-c6.md` (the rows at the gate) and `matrix-c7h.md`; the C7 to C7h traces; WP35-M7f's trace, `mitigations/replay.md` (sections 4 and 6; the brief gives no path; it is at `notes/mission-3/research/mitigations/replay.md`) and `proofs/replay_g.py` with its test; WP33's `compare_worker.py`, `app/worker.py` and `app/worker_app.py`; `tests/support/world.py` and `harness.py`; `spec/` where the runs led (`settle`, `raise_events`, `writes`, `observation`); contracts C-B1.3, C-B1.4, C-B1.10, C-B1.15, C-B5.16, C-B5.25 and C-B5.34. Prior art is M7f's and M5's, adopted; no new public source was needed. No private source was opened; no command was run in a reference clone.

## Calls and their reasons

1. **One driver, `c8.py`, subclassing only.** `Worked` is M7f's `Proposed`; `GameWorker` is WP33's worker. No file of WP33's, C6's, C7's or M7f's is edited.
2. **The carrier in `Worked`.** `Proposed` predates C7c to C7h: it proposed no record, and its ProcessProposal and FinalizeBlock raised on one. `Worked` puts the records first (`carrying`), checks their place, tag, instant and nonces, passes over an item past its instant and prunes on the block's time, as `Carrier` does; the copy is of its own class. A proposal of no form is rejected where `Proposed` raised ValueError (a test).
3. **The worker on any game.** The game's own actuator (the dock gate's supplies `confirmed`), the outside change on the game's case, not the fishery's, and the world's own motion. An outside change and the reachability are taken in the call's own resolution, as `spec/`'s actuate takes them; WP33's left them for the next write, which made the dock gate's `leave` after `outside=1` differ by the harness alone.
4. **C6's settle on any game** (defects, fixed in the subclass): a receipt on its move's case (C6 put every receipt on the game's one, so review desk's moves on `m2`, `m3` and of no case never settled); an assessment's receipt (C6 read its declared writes and failed; `spec/`'s `settle` raises KeyError for a case of none, worked around by giving it a position of none for the call, O-9); the game's own pipeline (C6 wrote to gating's alone). And `spec/`'s own actuation event, of the same type as the worker's but with no key, is not waited on.
5. **The cursor read (C-B1.4).** FinalizeBlock reads `changed` as the brief says; records it does not name are served from `kept`, each record's last committed reading, in the app hash. A token of none is read as no record, whether the system of record does not hold it or gave no answer: the base sees the same.
6. **The bound (C-B1.10).** The copy reads a record up to `TRIES` = 3 times in a round, a default; no answer by then is a token of none. The base's side of `silent` is a world whose sensors find no record of the gauge.
7. **The comparison.** The tests hold every line's decision, refusals, move and n to the base (`judged`, `facts`); the readings that differ are the matrix's rows, with their findings.
8. **The new gap** (the worker's write values at time 0) is traded in the matrix and reported to the PM for a unit, under the standing rule of 02:22.
9. **Size.** Code and tests in the first commit (`c8.py` 333 lines, `tests/test_c8.py` 47; `57fb0103b`); these records in the second, as C7h's were.

## Runs

- Tests first: `tests/test_c8.py` at 10:50:52 with no module: `ModuleNotFoundError`. The first runs then failed on the harness (items 2 to 4), each fixed in turn. The no-form test failed at 11:03:48 with the guard taken out, and passed with it. 7 passed at 11:05:37 (103.60 s). After the fresh review (PM15): the no-form test parametrized over five proposals failed four at 11:46:23 (two TypeErrors, two accepted attachments), and passed at 11:46:33 with tags checked before instants and nonces, and each attachment's fields read as FinalizeBlock reads them; 11 passed in the runs below.
- The sequences, 11:05:57 to 11:07:43, pasted whole in `matrix-c8.md`. Their summary lines: `dock_gate.calls` 10 calls, 3 differ (7 the known gap), 0 in decision, refusals, move and n; `review_desk.desk` 21, 3 (1), 0; `route_choice.rules` 6, 0, 0; `stock_gauging.readings` 14, 10, 0; `stock_gauging.unrecorded` `silent` 3, 0, 0 and `again` 3, 0, 0. Every replay: results, ledger and app hash the same.

## Checks

With the four pins, which coverage/tests needs from C8 on (`--with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4`), paths from the repository's root; no CometBFT process of this unit was left running after them:

```text
$ pytest -q notes/mission-3/research/reuse/roundtrip/coverage/tests      (11:46:52, after the review's round; ruff, the vocabulary and local paths at 11:56:10 gave the lines below)
112 passed in 153.47s (0:02:33)
$ pytest -q notes/mission-3/research/reuse/roundtrip/tests               (11:49:26)
60 passed in 51.37s
$ pytest -q notes/mission-3/research/mitigations/proofs                  (11:50:19)
52 passed in 287.87s (0:04:47)
$ pytest -q notes/mission-3/research/reuse/roundtrip/coverage/tests      (11:08:35)
108 passed in 158.17s (0:02:38)
$ pytest -q notes/mission-3/research/reuse/roundtrip/tests               (11:11:14)
60 passed in 51.96s
$ pytest -q notes/mission-3/research/mitigations/proofs                  (11:12:07)
52 passed in 296.13s (0:04:56)
$ pytest -q notes/mission-3/research/reuse/roundtrip/coverage/tests/test_c8.py   (11:17:10, the test renamed)
7 passed in 108.42s (0:01:48)
```

11:13:24:

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip/coverage work-packages/WP35-C8-trace.md
62 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip/coverage
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.49s
```
