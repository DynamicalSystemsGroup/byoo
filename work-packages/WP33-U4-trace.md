# WP33-U4: trace of the application and the comparison

The unit writes `notes/mission-3/research/reuse/roundtrip/` (`app/fishery_app.py`, `compare.py`, two new test files and three extended, the server's read-error fix, one profile key in `node/configure.py`, `run.sh`, the README's application, comparison and result sections, F-2 to F-4 in `findings.md`) under the WP33 scope (D-3's application and comparison; R-4; default 5) and its briefs, `work-packages/briefs/wp33-common.txt` and `wp33-u4-brief.txt`. Worked in the worktree `WP33-U4`, cut from dev at `6e8deb62d`. Recorded Fri 01 Jan 2027, 01:29 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP33-scope-of-work.md` whole; `WP33-decisions.md` (all rows); `MISSION-3-decisions.md` 00:21, 00:22; `WP28-decisions.md` 00:16, 00:18, 00:19; `WP32-decisions.md` 19:51; `roundtrip/README.md`, `prior-art.md` (its closing pattern), `findings.md`, `run.sh`, `bindings/` and `node/configure.py` as U3 left them, their tests, U3's trace; `proofs/README.md` sections 1, 2 and 4 and `proofs/hypothesis/fishery_machine.py`; `tests/contract_examples/fishery.py`; in `spec/`, `functional/evaluate.py`, the held state, receipts, `settle`, intake's `earlier` and `decide` in `functional/base.py`, and `intake` and `raise_events` in `logical/components.py`; C-B1.14 to C-B1.16, C-B3.8 and C-B3.18 in the Mission 2 bindings contract.
- Public, read on Fri 01 Jan 2027, at the tag v0.38.17: `abci/server/socket_server.go` (how a read error is handled) and `mempool/clist_mempool.go` (the cache), between 01:10 and 01:27. Nothing downloaded; no binary but the cached one run.
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **The read-error fix follows the tag, not the brief's wording.** The brief asks that a read error in `_serve` be answered with a `ResponseException` and stored, "as v0.38.17's `abci/server/` does". At the tag, `handleRequests` answers no read error: it sends the error ("error reading message") to the connection's close and returns; only an unknown request or an application's error gets an exception. So the fix keeps the error, which `running()` raises on exit, and closes the connection with no answer. The test was written first and failed (1 failed, 2 passed), then passed. Sending an exception as well would be one line if the PM wants it.
2. **The emulated world lives in the application.** The brief has reachability and outside changes enter as transactions, so the actuator stays `spec/`'s emulated one, inside `FinalizeBlock`; the actuator worker is not built, and W-1 is named (F-3). The stock's regrowth enters as a transaction too, since the world it moves is in the application.
3. **What takes an index.** Receipts and requests take sequence indices (C-B5.33); reachability, outside changes and regrowth are the emulated world's inputs and take none. Signals wait for the next request (C-B5.31 under the null). The compared column is $n$, the resolution index; the node's block and sequence index are printed after the mark.
4. **One block a transaction.** `compare.py` waits on each transaction's commit, so every transaction takes its own block and each request its own; `PrepareProposal` still closes at the first request (tested with four transactions).
5. **Shared between the two sides**: only the inputs' shape (`inputs`) and the outcome's reading (`outcome`), so both give `spec/` the same resolution and read it alike; what is compared is the path the inputs take.
6. **The cache off (F-2).** The first run stopped at the fourth call: "tx already exists in cache". The profile gained `[mempool] cache_size = 0`, test first in `tests/test_node.py` (failed, then passed).
7. **Tests after a first draft.** `app/fishery_app.py` and `compare.py` were drafted before their tests; the tests were then run against them and failed three times on the tests' own slips and on one real defect (an outside change of no declared kind raises an event whose kind is none; it is now `reported`), all fixed before any node run.

## Review fixes (relayed by PM15; Fri 01 Jan 2027, 01:32)

1. R-4's exit status is tested: `compare.status(base, node)` gives 0 or 1 and `main()` returns it; `tests/test_compare.py` asserts 0 on the unaltered rows and 1 on the altered. The test was written first and failed (`compare` had no `status`).
2. The assertion `app.seq == held.n == 0` in the CheckTx test is removed: CheckTx never touches either, so it could not fail.
3. The README's result section says what the node's column is (`broadcast_tx_commit`'s `tx_result.data`), that events and the app hash are not compared, and that both columns share `inputs` and `outcome` and run `spec/`'s rules, so the comparison tests the engine's path, not an independent reading of the rules.

run.sh reran at 01:32: 38 passed in 10.28s, 10 calls, 0 differ; the README's pasted run is that one.

## Checks

```text
$ sh notes/mission-3/research/reuse/roundtrip/run.sh     (01:27; pasted whole in the README)
38 passed in 16.09s
10 calls, 0 differ
$ pgrep -fl byoo-cometbft/v0.38.17/cometbft
(none: no node left running)
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
30 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed
$ git diff --exit-code dev -- uv.lock pyproject.toml scripts spec tests docs/vocabulary
(no change)
```

**Size.** About 590 changed lines: code 350 (application 176, comparison 166, server and profile 18), tests 115, records about 125 with this trace.
