# WP35-C1: trace

The coverage harness (D-1) and the matrix fragment's form (D-3), in `notes/mission-3/research/reuse/roundtrip/coverage/`, on branch WP35-C1 from dev at `9a1b151f0` (WP33-U6 merged by gate pm15-7). Briefs: `work-packages/briefs/wp35-common.txt` and `wp35-c1-brief.txt`. No private source was opened.

## What was read

- `AGENTS.md`; `work-packages/WP35-scope-of-work.md`, whole; `WP35-decisions.md`, every row; `MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:08, 02:09 and 02:22; glossary section 8.
- WP33's `roundtrip/README.md`, `compare.py`, `compare_worker.py`, `app/fishery_app.py`, `app/worker_app.py`, `node/configure.py`, `tests/conftest.py`, `tests/test_compare.py`, `tests/test_app.py`, `run.sh`; `proofs/README.md`, sections 1 and 2.
- `tests/contract_examples/fishery.py`, read and transcribed, not imported; `tests/support/harness.py`; the clauses C-B1.12, C-B5.14, C-B5.17, C-B5.25 to C-B5.27, C-B5.33 and C-B5.34 in `notes/mission-2/architecture/contracts/`.
- Prior art (R-6), public, read Fri 01 Jan 2027:
  - CometBFT v0.38.17, `abci/tests/test_cli/` (https://github.com/cometbft/cometbft/tree/v0.38.17/abci/tests/test_cli). `test.sh` feeds a script of ABCI calls (`ex1.abci`) to `abci-cli batch` against a running example application, and compares the output with a committed expected file (`ex1.abci.out`), failing on any difference.
  - CometBFT v0.38.17, `test/e2e/README.md` (https://github.com/cometbft/cometbft/blob/v0.38.17/test/e2e/README.md). Networks are described by TOML manifests (data), a runner starts them in Docker and submits transactions, and Go tests then check invariants through the RPC, treating the network as a black box.

## Calls, with their reasons

1. **Wrap WP33 and adopt the prior art's shape; do not adopt either tool.** The `abci-cli` script drives the application with no node, so it does not test the engine's path (entry, the batch, the indices, the commit). Its expected column is fixed text, not a second engine's result. The e2e runner needs Docker and several nodes, which the scope's non-goals and R-10 exclude. Both give the shape that is adopted: a sequence held as data, played against a running node through its RPC, compared line by line with an expected column, with a non-zero exit on any difference. The expected column here is `spec/`'s, as in WP33.
2. **Generalize by subclassing, with no edit to WP33.** `GameApp` subclasses `FisheryApp`. It replaces the run, wraps the evaluator so the request is resolved on the game's inputs (WP33's `inputs` name the bay), and rewrites the reply's outcome with the game's reading. WP33's request path, including the sequence index, the events and the data's form, runs unchanged. I weighed copying the request branch of `_finalize` (about 20 lines) and rejected it: it would fork WP33's engine path. No edit to WP33's files was needed.
3. **A request transaction names its case.** That way WP33's `draft` never falls back to the bay. The transactions' bytes differ from WP33's, and the outcomes are the same.
4. **One module per game** (`sequences/<game>.py`): it builds the game and names its sequences, `<game>.<sequence>`. The brief asks for the declaration in the sequence module. Several sequences on one game (C2 to C6) then share one declaration.
5. **The fishery is transcribed without the forecasting option**, and so without `stock_recovers`, which only that option guards. This keeps the module under size. The test holds the transcription to its source: the base column equals WP33's `compare.on_base()`, which uses the imported example. A mutation (a regrowth rate of 0.49) made that comparison false.
6. **R-1 is tested in WP33's form.** One node outcome, the stale harvest's move, is altered to applied: only line 5 differs, the count reads "10 calls, 1 differ", and the status is 1.
7. **Two limits are named in the README for the units that need them** (02:22 rule, part 1). They are harness limits, not design gaps: receipts and outside changes go to the game's one case (C5, several cases), and WP33's `outcome` takes one n from a resolution's events. Each is lifted by subclassing `GameApp`. The options were to lift them now, or in the unit that first needs them, with its sequence as the test. C1 has no sequence that reaches either, so the second is chosen. No design gap was found, and no past trade is touched.

## The checks

Targeted tests, Fri 01 Jan 2027, 02:58 (coverage's tests and WP33's `test_compare.py`, with the three pins):

```text
........                                                                 [100%]
8 passed in 0.22s
```

The fishery's run through the node, 02:58:24 to 02:58:44: 10 calls, 0 differ, exit status 0, with the same ten lines as WP33's. It is pasted whole in `coverage/matrix-c1.md`.

Checks on the coverage folder, 03:00:

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip/coverage
8 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip/coverage
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip/coverage
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip/coverage (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.66s
```

Section 8 was also read by eye against the folder's prose.
