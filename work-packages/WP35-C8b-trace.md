# WP35-C8b: trace

The unit: C8's two findings closed (the stray receipt's log entry, C-B5.34; option (a), C-B1.15) and the fresh review's two test fixes to C8 (brief `briefs/wp35-c8b-brief.txt`, with its update). Branch `WP35-C8b`, cut from WP35-C8 at `5d69a636e`, with dev merged in by the PM at `a57b7e5d6`. All times are from `TZ=America/New_York date`, Fri 01 Jan 2027.

## What was read

The brief and its update; `matrix-c8.md` and `WP35-C8-trace.md`; `c8.py`; `mitigations/entries.md`, section 3 (M7c's pick (c) and its n); `spec/functional/base.py` (`unmatched`, `reported`, `HeldState`), `spec/logical/components.py` (`ledger_rules`) and `spec/logical/declarations.py` (`writes`); `tests/support/world.py` (`Actuator.actuate`); contracts C-B1.15, C-B5.34 and `bindings.md`'s Interface. No new public source was needed: (a) is C8's trade, approved. No private source was opened; no command was run in a reference clone.

## Calls and their reasons

1. **All in subclasses.** WP33's `worker_app.py` and `worker.py` are not edited: `Worked` (C8's) appends a `values` attribute to each actuation event the worker acts on, and `GameWorker` (C8's) writes them through `Given`, a declaration whose `writes` gives the carried values. So nothing that (a) touches needed WP33's files.
2. **The values (a).** `writes` over the readings the attachment gave the request (after C8's hold), on the request's case, at the request's n: the engine's own inputs at its index. Computed only in FinalizeBlock, not in the proposer's copy, whose attachment is not yet made. A variable the engine gives no value for stays the system of record's to supply (the dock gate's `confirmed`), as the base's actuator supplies it. No clause's meaning moved: the values ride in the conditional write's value, and C-B1.15's fields are unchanged.
3. **The stray receipt.** At the receipt's index, `spec/`'s own path for a receipt naming no move (`unmatched`, then `reported`) feeds the game's ledger rules and the pipeline, with M7c's n (the last resolution's). Its line shows its call's entries, the receipts sent with it and its request's, as the base's line does; only dock gate has the rule.
4. **The two test fixes, as the review gave them.** The hold test is a unit test (`test_c8b.py`); `Unread` is the replay's system of record in `proved`, so every node test and run now fails if a replay reads a sensor.
5. **Size.** Code and tests 92 lines (`c8.py` 64+, 3−; `tests/test_c8b.py` 25+), in `2b932e382`; these records in a second commit.

## Runs

- Tests first, 11:58:13: the stray-receipt test failed (`['in/-', 'in/-']`) and the values test failed (54.20 for 77.59); the hold test passed, the hold being C8's. The two fixes, with two slips on the way (a game with no ledger key; `spec/`'s own actuation events carrying no ask): 3 passed at 12:00:37 (42.59 s).
- Seen to fail, files copied aside: the hold test with the hold taken out failed at 12:01:32; `test_c8.py`'s route choice case with FinalizeBlock reading the sensor failed at 12:01:34, the replay halting on "the replay read the sensor for ('a', 'route')". Both restored, checked by `diff`.
- The six sequences, 12:01:56 to 12:03:42, pasted whole in `matrix-c8b.md`. Summary lines: `dock_gate.calls` 10 calls, 1 differ (9 the known gap), 0 in decision, refusals, move and n (moved, from 3 and 7); `review_desk.desk` 21, 3 (1), 0; `route_choice.rules` 6, 0, 0; `stock_gauging.readings` 14, 6, 0 (moved, from 10); `stock_gauging.unrecorded` `silent` 3, 0, 0 and `again` 3, 0, 0. Every replay: results, ledger and app hash the same.

## Checks

With the four pins (`--with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4`), paths from the repository's root; no CometBFT process of this unit was left running:

```text
$ pytest -q notes/mission-3/research/reuse/roundtrip/coverage/tests      (12:04:35)
115 passed in 193.27s (0:03:13)
$ pytest -q notes/mission-3/research/reuse/roundtrip/tests               (12:07:49)
60 passed in 51.30s
$ pytest -q notes/mission-3/research/mitigations/proofs                  (12:08:42)
52 passed in 288.86s (0:04:48)
```

12:14:17, after staging:

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip/coverage work-packages/WP35-C8b-trace.md
64 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip/coverage
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.61s
```
