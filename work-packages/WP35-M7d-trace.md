# WP35-M7d trace: the listing through the node

Unit M7d (PM15's brief `work-packages/briefs/wp35-m7d-brief.txt`): C2's gap, the listing does not reach the node (C-B5.3, C-B5.37, C-P6). Branch WP35-M7d, cut from WP35-C2 at `cb46ab1d0`, in its own worktree. Started Fri 01 Jan 2027, 04:36.

## Read

- `AGENTS.md` (Rules); the briefs `wp35-common.txt`, `wp35-c-common.txt`, `wp35-m7d-brief.txt`; `WP35-scope-of-work.md` whole; `WP35-decisions.md` (all rows); `MISSION-3-decisions.md` rows 02:08, 02:09 and 02:22.
- `coverage/README.md`, `drive.py`, `game_app.py`, `actors.py`, `sequences/dock_gate.py`, `sequences/review_desk.py`, `matrix-c2.md`, `tests/`; WP33's `app/fishery_app.py`, `compare.py`, `bindings/server.py` (a kind with no method gets its empty response, so a `query` method is enough).
- The contracts: `adapter.md` C-B5.3, C-B5.4, C-B5.22, C-B5.37; `parts.md` C-P6.1 to C-P6.8. `spec/logical/listing.py` and `spec/logical/components.py` (`Row`, `Rows`); `tests/contract_examples/test_contract_review_desk.py` (the listing's tests, read).
- Public sources, read Fri 01 Jan 2027, 04:36: CometBFT v0.38.17 `spec/abci/abci++_methods.md` (Query's fields; height 0 is the latest committed block) and `spec/abci/abci++_app_requirements.md` (the query connection answers from a read-only copy of the state after the last `Commit`; queries are local), <https://github.com/cometbft/cometbft/tree/v0.38.17/spec/abci>; Cosmos SDK v0.50.13 `baseapp/abci.go` (`Query` routes by path; `CreateQueryContext` reads a branch of the last committed store), <https://github.com/cosmos/cosmos-sdk/blob/v0.50.13/baseapp/abci.go>.

## Calls

1. **Adopt CometBFT's query path (C2's option (a)).** `ListingApp` subclasses C2's `ActorApp` (no edit to WP33's files, `drive.py`, `game_app.py` or C2's files) with `query` at the path `/listing`, the credential as data. Reason: the engine's own read path, as the sources above give it.
2. **The query reads the state the last `Commit` left**, kept at `commit`, with that block's height, not the state `FinalizeBlock` is building. Reason: the v0.38.17 requirements' query state, and C-B5.37's "the state the last fixed index left". The emulated world is read live; the driver queries only once each call is committed, when the two agree.
3. **The binding is caught from the fresh run** (a wrapped `game.run`), since `GameApp` replaces the run's evaluator. Reason: no edit to `game_app.py`.
4. **The base's listing at a point is a fresh run through the calls up to the request before it**, then `spec/`'s `listing.evaluate`. Reason: the base shares no state with the node (R-1); steps after that request go with the next one on both sides, so a receipt or regrowth before a listing cannot split them.
5. **A row is compared whole** (verdict, warnings, reasons, checks not evaluated, values, estimate, plays' texts) and printed short. Reason: R-1 without a wide table.
6. **A third sequence, `plays`**, runs the desk with five plays (a role, a stage, both, neither, two at one address), C-B5.3's playbook test form. Reason: the desk's own two plays reach neither a play without a role nor two at one address.
7. **A new gap, reported and traded, not deferred (02:22):** `spec/`'s listing calls the measure's oracle for the assessment's row, against C-B5.3; three options, (a) recommended, in `matrix-m7d.md`. It lies in `spec/`, outside WP35's blast radius, so it goes to the PM.

## Runs

- Test first: `tests/test_coverage_m7d.py` failed at collection (no `queries`) before the module was written, then 7 passed; the coverage tests, 19 passed.
- Through the node (Fri 01 Jan 2027, 04:39:22 to 04:39:35), pasted whole in `matrix-m7d.md`: `dock_gate` 3 calls, 0 differ, 4 listings of 6 rows, 0 differ; `review_desk` 3 calls, 0 differ, 8 listings of 20 rows, 0 differ; `plays` 1 call, 0 differ, 4 listings of 11 rows, 0 differ; each exit status 0. Nodes were started and stopped by `compare.started`, by their own PIDs.
- The oracle count (04:39:40): one editor's listing of the desk calls `outstanding` once; a referee's, none.

## Checks

Run Fri 01 Jan 2027, 04:40, in the worktree:

- `uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip/coverage`: 17 files already formatted.
- `uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip/coverage`: All checks passed!
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip/coverage`: no listed word (13 terms, 0 allowed hits); with `--base work-packages`, no hit in this trace; with `--allow scripts/vocabulary-prose-allow.txt` over the default tree: no listed word (13 terms, 43 allowed hits), exit 0. Section 8 read by eye in the fragment and this trace.
- `uv run --frozen pytest tests/scripts/test_no_local_paths.py -q`: 2 passed.
- `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests -q`: 19 passed.

No private source opened.
