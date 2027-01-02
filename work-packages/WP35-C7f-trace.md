# WP35-C7f trace

C7d's remainder, an item's instant judged in the proposal path (brief `briefs/wp35-c7f-brief.txt`, with C7d's), on branch `WP35-C7f`, cut from `WP35-C7d` at `e19fef765`. Times from `TZ=America/New_York date`, Fri 01 Jan 2027; the first recorded, 08:57:17, is the first test run.

## What was read

Repository files only: `AGENTS.md`; the C7f and C7d briefs; C7d's trace and `matrix-c7d.md`; `coverage/carrier.py` (`_once`, `tagged_only`, `carrying`, `peeled`, `finalize_block`, `item`, `in_process`), `c5.py` (`C5App` and its clock item), `tests/test_c7c.py` and `test_c7d.py`, and `sequences/harbour.py`. The prior art is M1's, as C7d's trace has it (CometBFT's ABCI++ requirements; the Cosmos SDK's ADR-070). No new public source was needed. No private source was opened, and no command was run in a reference clone.

## Calls and their reasons

1. **One test for what is called.** The application is called as the node calls it, with each request's `time` set, as `test_c7c.py` calls `process_proposal` and `prepare_proposal`. A block at time 0 is accepted, so the rejection is the instant's. Through a node the header's time trails the wall clock and never passes a 600 s window, so the judgement cannot be reached there without a forged proposer.
2. **Each phase's own time.** `peeled` takes the instant (`now`, 0 by default, so `C5App`'s call is unchanged) and rejects where any item is forged or past it. `tagged_only` judges pooled requests by its own request's time, so `C5App`, which calls it, leaves them out too. FinalizeBlock gives an item past the header's time code 5, `expired`, and does not call `_finalize`, so no index is taken and no nonce enters the set.
3. **`carrying()` left alone.** The PM's message during the unit said C7d's review had found held records returning to proposals once their nonce is pruned, that the fix (`carrying()` keeping only records with `until >= now`, with `prepare_proposal` passing `now`) is being made on WP35-C7d and will be merged into C7f, and asked that `carrying()` and its call not be edited. The first draft had threaded `now` through `_once`, `carrying` and `prepare_proposal`. It was undone before any commit, and pooled requests are judged inside `tagged_only` instead, so `prepare_proposal` is untouched. No committed line of C7f touches `carrying()` or its call.
4. **The stop.** The first draft of all three items came to 68 changed lines of code (`carrier.py` 46, `c5.py` 22) and 54 of tests, against the stop of 60. It was cut to items (1) and (2) on the carrier, plus `C5App`'s PrepareProposal through `tagged_only`: 26 lines of code and 34 of tests. Left for a further unit: item (3), `C5App` judging against the clock item's `at` in its three phases and pruning its set there. That draft was about 24 lines of code (`c5.py` 22, with the carrier's pruning made a method `C5App` can call) and about 20 of tests (twelve blocks over a 0.1 s window, the set staying under its count and the first nonce pruned).

## Runs and checks

- Written first: `tests/test_c7f.py`. It failed at the ProcessProposal assertion (`[1, 1] == [1, 2]`: the block past its instants was accepted), then passed (1 passed in 0.19s). Once the test was tightened to fit the stop, it was run again with the code stashed away, and failed at the same assertion.
- Not vacuous, a scratch run (not kept): at time 0 the same proposals hold the request (carrier 1, `C5App` 1, and 2 on the clock item, with its clock item).
- Coverage and round-trip tests with the three pins, 09:00:41 to 09:02:15: 155 passed (C7d's 154 and this one).
- The proofs with the four pins (`mitigations/proofs`, WP33's `test_app`, `test_gaps`, `test_worker`), 09:00:41 to 09:05:49: 67 passed in 307.25s.
- Sequences through the node, 09:02:29 to 09:04:08: no summary moved; the listing is in `matrix-c7f.md`.
- Checks: `ruff format --check` and `ruff check --no-force-exclude` clean on `coverage/`; the vocabulary check clean (13 terms, 43 allowed hits).
- Size: code and tests 60 lines (`carrier.py` 18+, 8−; `tests/test_c7f.py` 34+), in the first commit, `6b186bc31`; the records (`matrix-c7f.md`, this trace) in the second.
- Fri 01 Jan 2027, 09:13, fix round (the PM, after C7f's fresh review): `carrying()` judges the pool's records by `_past` as well, since a pooled record past its instant was still proposed and the proposer's own ProcessProposal rejected the block. The test's PrepareProposal assertion now covers entry's pooled record too; it failed before the fix. About 6 lines of code and tests.
