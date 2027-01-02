# WP37-H3: trace

A defect in WP33's round-trip harness, found by WP37-F1b (its trace, call 6). Brief: `work-packages/briefs/wp37-h3-brief.txt`. Worktree `../byoo-wt/WP37-H3`, branch `WP37-H3`, cut from `dev` at `0b9841506`. First date taken Fri 01 Jan 2027, 19:19:04.

## Read

`AGENTS.md`, the brief, `wp37-common.txt`, the WP37-H1 trace, F1b's trace (on its branch), `app/fishery_app.py`, `compare.py`, the harness's `tests/test_app.py`, and in `coverage/` `game_app.py`, `drive.py`, `c5.py`, `c8.py`, `carrier.py`, `queries.py`, the sequences' `reading` functions and `tests/test_coverage_drive.py` and `test_c5.py`. From `spec/` and `tests/`: `UnknownFact`, `Sensor` and `EmulatedWorld` (`tests/support/world.py`), the fishery example's `gauges` and `Run`. No private source opened; no command run in a reference clone.

## The defect

`fishery_app.outcome` put the bay's `stock_sonar` reading on a harvest into the outcome as it came, and `_finalize` JSON-encoded the outcome. A custom sensor that gives the unknown mark (`UnknownFact`) made FinalizeBlock raise TypeError, where `spec/` refuses the harvest as cannot be determined (`stock_sighted`). The fix: `typed(value)`, new in `fishery_app.py`, gives the mark as `{"unknown": reason}` and any other reading as it is; `outcome` types its reading with it. The node's outcome is now the base's: refused, cannot be determined, and the reading `{"unknown": "an unknown fact: the sonar is out"}`. `compare.cells` shows the typed form as `unknown` in the gauges column (it formatted every reading as a number, so it would have raised next).

## Test first

- `tests/test_app.py`, `test_a_harvest_read_as_the_unknown_mark_resolves_as_the_base_resolves_it`: the example's gauges with the sonar's view giving the mark at the stock's token (patched into `contract_examples.fishery.gauges`, so the app's run and the base's are made alike). It plays `open_season` and a harvest of 4 through `FisheryApp.finalize_block`, one block a transaction, and compares each outcome with `spec/`'s resolution encoded as `compare.on_base` encodes it. Before the fix it failed with `TypeError: Object of type UnknownFact is not JSON serializable` in `_finalize`; now it passes.
- `coverage/tests/test_coverage_h3.py`, two tests on the coverage's fishery game with the sonar giving the mark (patched into `sequences.fishery.Sensor`): `GameApp` against `drive.on_base`, and `C5App` in process (`carrier.in_process`) against `c5.on_base`. Both failed first with the same TypeError (`game_app.py` line 76 and `c5.py` line 207); both pass now.

## Every place that JSON-encodes a reading or a fact

Fixed, each with a failing test first:

1. `app/fishery_app.py`, `outcome`: FinalizeBlock's result data, and `compare.on_base`'s encoding of the base side.
2. `coverage/game_app.py`, `outcome`: the game's `reading(v)` is typed with `fa.typed`. This covers `GameApp`'s FinalizeBlock (which `Carrier`, C6's `Carried` and `ListingApp` inherit), `drive.on_base` and `drive_entry.on_base`, and every sequence whose reading returns a reading's value as it is (`fishery`, `harbour`, `stock_gauging`, `route_choice`'s estimate).
3. `coverage/c5.py`, `outcome`: the same, for `C5App`'s own FinalizeBlock and `c5.on_base`.
4. Shown, not encoded: `compare.cells` and `coverage/drive.cells` print the typed form as `unknown`.

Checked, not this fault:

- `fishery_app.py`: CheckTx's log (check, kinds and names, all text), a receipt's `seq`, and `app_hash` (the held state's index, spent kinds and queue keys, and the receipts and outside change, which arrive as JSON).
- `app/readings.py`, `app/worker_app.py`, `app/worker.py`, `latency.py`, and the `calls` of `compare`, `drive`, `drive_entry`, `c5`, `c6` and `actors`: values that came in as JSON, move parameters from JSON requests, integer tokens, sequence indices.
- `coverage/carrier.py`: refusal records of text and integers; `_link`'s reading is text.
- `coverage/c8.py`, `_valued`: write values computed over attached records, which arrive as JSON, so no mark reaches it.
- `coverage/c5.py`, the clock item: it carries an oracle's answer, not a reading or a fact; an oracle that cannot say raises and is carried as None.
- `coverage/queries.py`, `_value`: typed in the review round (below); `default=str` stays as the fallback.
- `closure/fishery/slots.py`, `reading`: fixed in the review round (below).
- `sequences/coupled_gate.py`, `kinds`: hashes the reasons, which are text.
- Outside the harness, C8's `mitigations/proofs/replay_g.py`, `attachment`: it carries the system of record's records, not a sensor's readings, and the mark is given by a sensor's view, so it does not reach them.

No pasted run changes: no sequence in the harness gives the mark, so every existing line is as it was.

## Checks

The harness's tests with the coverage's, and the response paths' and the closure fishery's tests that drive the node, 19:18:41 to 19:24:37, with the four pins: `274 passed in 355.18s`. Then the round-trip compare (`compare.py`), 10 calls, 0 differ, exit status 0, every line same; and `compare_worker.py`, 10 calls, 0 differ, exit status 0; both done by 19:25:17. Each node was the cached CometBFT v0.38.17 on 127.0.0.1, started and stopped by `compare.serving` with its own PID; a CometBFT process started at 19:25:58 is another unit's and was not touched.

```text
$ uv run --frozen ruff format --check <the seven changed Python files>
7 files already formatted
$ uv run --frozen ruff check --no-force-exclude <the same seven>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q   # after git add
2 passed in 0.51s
```

## Size

Code and tests: 87 added and 9 removed, 96 changed lines (`fishery_app.py` and `compare.py` 14, `tests/test_app.py` 25, `coverage/` 12 and its new test 45). This trace beside.

## The review round

H3's review passed with fixes; the PM's call puts the closure's `slots.py` in H3's remit, since it reads the same mark. One new commit, tests first.

- **A, a crash.** `closure/fishery/slots.py`, `reading`: on a warned line, a census reading of the mark went into `" ".join(...)` and raised TypeError, on the base and in the node's FinalizeBlock. The head is now `unknown: <reason>`. Test: `closure/fishery/tests/test_slots.py`, `test_a_warned_line_read_as_the_unknown_mark_shows_it_as_the_base_does`, patches the census sensor to give the mark and plays the coupled sequence through `Carrier` in process beside `actors.on_base`: the node equals the base, and a line starts `unknown: <reason> `. It failed first with `TypeError: sequence item 0: expected str instance, UnknownFact found` at `slots.py` line 158.
- **B.** `coverage/queries.py`, `_value`: a value is typed with `fa.typed`, so a listing carries the mark as `{"unknown": reason}` and not as its repr text. Test: `test_coverage_h3.py`, `test_a_listing_carries_the_mark_typed_as_the_base_does`, patches review_desk's sensor so each case's reports read as the mark; m1's decide row carries the typed form, and the node's listing equals `spec/`'s, the a_y row excepted (the known gap). It failed first: the row held `"UnknownFact(reason='...')"`.

Changed lines: 41 added, 3 removed, 44 in all (`slots.py` 1, `test_slots.py` 18, `queries.py` 3, `test_coverage_h3.py` 22). This section and the two list lines beside.

Checks, with the four pins: the harness's, the coverage's, the response paths' and the closure fishery's tests, 19:43:16 to 19:49:05, `276 passed in 347.97s` (274 and the two new); `compare.py` 10 calls, 0 differ, exit status 0, by 19:49:24; each node the cached CometBFT v0.38.17 on 127.0.0.1, started and stopped by its own PID. `ruff format --check` on the four changed files: 4 files already formatted; `ruff check --no-force-exclude`: all checks passed; the vocabulary check: no listed word (13 terms, 43 allowed hits); `tests/scripts/test_no_local_paths.py` after `git add`: 2 passed.
