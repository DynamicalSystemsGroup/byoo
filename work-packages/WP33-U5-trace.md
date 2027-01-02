# WP33-U5: trace of the profile's tests, latency and the gaps

The unit writes `notes/mission-3/research/reuse/roundtrip/`: `tests/test_profile.py`, `tests/test_gaps.py`, `tests/test_latency.py`, one test in `tests/test_app.py`, the count hook in `app/fishery_app.py`, `app/readings.py` (a test-only world model), `latency.py`, `compare.py`'s node harness (`started`, `serving`, `rpc`), `run.sh`'s header, F-5 to F-8 in `findings.md`, and the README's profile, latency and gaps sections. It works under the WP33 scope (D-4, D-5; R-5 to R-9; defaults 4, 8 and 10) and its briefs, `work-packages/briefs/wp33-common.txt` and `wp33-u5-brief.txt`, in the worktree `WP33-U5`, cut from dev at `c0325c2b7`. Started Fri 01 Jan 2027, 01:47 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP33-scope-of-work.md` whole; `WP33-decisions.md` (all rows); `MISSION-3-decisions.md`, 00:21, 00:22 and the rows of 14:46 (8.6) and 15:47 (Q3); `WP28-decisions.md`, 00:16, 00:18 and 00:19; `whole-design-review.md` (A2, PC1, the L-1 to L-8 table, and the paragraph on W-1 and N-3); `roundtrip/` as U4 left it (README, findings, `run.sh`, `app/fishery_app.py`, `compare.py`, `node/configure.py`, `bindings/server.py`, the tests); `tests/contract_examples/fishery.py`; in `spec/`, a search for fusion and for the fourth rule form (`spec/logical/declarations.py`); the clauses C-P1.9, C-P4.8, C-P4.10 to C-P4.12, C-B2.6, C-B3.8, C-B5.29, C-B5.31, C-B5.34 and C-B5.35.
- Public, at the tag v0.38.17, read Fri 01 Jan 2027 at about 01:48: `spec/consensus/bft-time.md` (a block's time) and `docs/introduction/README.md` (commit and conflicting blocks). Nothing downloaded; no binary run but the cached one.
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **The harness moved into `compare.py`**: `started(app, home, ready)` and `serving(app)` start the node by its own PID and stop it, and `main()` uses them; the tests and `latency.py` share them. `_rpc` became `rpc`.
2. **The count rule is a test setting**, `FisheryApp(close_at=n)`: `PrepareProposal` takes the first n items in the mempool's order, and `ProcessProposal` accepts at most n. It caps a block; holding a batch open until the count is met is not examined (the README says why).
3. **R-6's expected idle height** is the last request's block plus one: the empty block that carries the last app hash. Observed, and asserted twice over 4 s.
4. **R-5's large transaction** is a 50 kB receipt naming no move, which changes nothing. It is sent by GET in the URL's hex.
5. **P-4 by a test-only world model** (`app/readings.py`), since `spec/` has no fusion form: readings as their own transactions, held by variable and sensor, a fusion declared for the stock and none for a depth.
6. **L-6 and L-7 use test-only subclasses** of the application (`Chained`, `Timed`), so the application gains no hook for them. The head of the chain of no case is kept in memory, outside the app hash, since `CheckTx` is not replayed.
7. **Latency: three runs**, each on a fresh node: the null with one sender, the null with four, and a count of four with four senders. Harvests of 0.01 with their own identities, so that every request is admitted.

## Test first

Each test was written before its code and seen to fail for its reason: `test_profile.py`, 5 errors (`compare` had no `serving`); the count rule's test in `test_app.py`, 1 failed (no `close_at`); `test_gaps.py` and `test_latency.py`, collection errors (no `app.readings`, no `latency`). Then the code: all passed on their first run. L-6 and L-7 need no new code beyond the test's subclasses. The lag behind L-7's assertion was measured once by hand at 01:50: 1.05 to 1.19 s while busy, 4.05 s after 5 s idle.

## Checks

```text
$ uv run ... python notes/mission-3/research/reuse/roundtrip/latency.py     (01:51 to 01:59; pasted whole in the README)
| null | 1 | 200 | 1038 | 1093 |
| null | 4 | 200 | 4160 | 4293 |
| count of 4 | 4 | 50 | 1036 | 1088 |
$ sh notes/mission-3/research/reuse/roundtrip/run.sh     (01:59)
49 passed in 50.28s
10 calls, 0 differ
$ pgrep -fl byoo-cometbft/v0.38.17/cometbft
(none: no node left running)
$ XDG_CACHE_HOME=<an empty folder> uv run ... pytest tests/test_profile.py tests/test_gaps.py tests/test_latency.py -rs
1 passed, 9 skipped     (each skip names the unfetched binary)
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
35 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed
$ git diff --exit-code c0325c2b7 -- uv.lock pyproject.toml scripts spec tests docs/vocabulary
(no difference)
```
