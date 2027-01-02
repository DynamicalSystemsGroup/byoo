# WP36-K4 trace: the round trip's four pins locked, and the notes step running what needs only them

Unit K4 of WP36 (`work-packages/briefs/wp36-k4-brief.txt`; the ACE's call in `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 22:26, after his "too in the weeds again"), on branch `WP36-K4` cut from dev at `77f24492d`, in its own worktree. Written from Fri 01 Jan 2027, 22:30 (`TZ=America/New_York date`).

## What changed

- `pyproject.toml`: a `roundtrip` dependency group (PEP 735) with the four pins exactly: `grpcio-tools==1.86.1`, `grpcio==1.86.1`, `protobuf==7.37.1`, `websockets==17.4`. It is not in `default-groups`, so `uv sync --frozen` and the specification's tests do not install it. `[project] dependencies` stays `[]`.
- `uv.lock`: regenerated with `uv lock` (22 packages resolved). It adds four packages and nothing else: `grpcio 1.86.1` (needs `typing-extensions`, already locked), `grpcio-tools 1.86.1` (needs `grpcio` and `protobuf`), `protobuf 7.37.1` and `websockets 17.4`. It also adds the group's two lists, its members and their specifiers. That is 265 lines added and none removed.
- `scripts/check.sh` and `.github/workflows/ci.yml`: the notes step runs `BYOO_LOCK_ONLY=1 uv run --frozen --group roundtrip pytest -rs notes/mission-3`. Before, it ran without `--group roundtrip`.
- `notes/mission-3/conftest.py`: `PINNED` now lists only the modules that need what the lock does not hold. The adapter needs mcp and click (`ADAPTER`). Thirty modules start a node on the cached CometBFT binary (`NODE`). The 27 modules that need only the four pins leave the list, and `ROUND_TRIP`'s reason goes with them.
- `tests/test_notes_at_the_gate.py`: check.sh and CI must run the step with `--group roundtrip`. The pinned example (`test_f2_quota.py`) must skip with the binary's reason. A new test checks that the group holds the four pins exactly, that it is not a default group, and that the runtime dependencies are empty.

## Calls, each with its reason

1. **`BYOO_LOCK_ONLY` keeps its meaning and its name.** This was the smaller choice. The variable still means "the gate's run on the lock: skip what the lock cannot supply". The four pins are now in the lock, so only mcp, click and the binary are still outside it. Retiring the variable would change check.sh, CI, the conftest and four tests. Keeping it changes only the list.
2. **Both tiers, as K0 had it.** The brief names `--full` and CI. The step runs in both tiers, because it takes about 9 s with the group (see below) and K0 added no tier logic to check.sh. So `--full` and CI run it, and the quick tier does too.
3. **Sorted by module, as the conftest already works.** A module with any test that starts a node stays skipped as a whole, with the binary's reason. That includes modules whose node tests check for the binary and skip themselves. This keeps the gate the same here, where the binary is cached, and in CI, where it is not, as K0's `test_node.py` entry did. It also keeps node runs out of the gate.
4. **No fallback when the group is missing.** If someone runs the step without `--group roundtrip`, the 27 modules fail to import and the step fails. They are not skipped, so a broken install shows up and does not hide the modules again.

## How each pinned module was sorted (by import and by run)

The K0 list had 58 modules. To sort them, every notes test was run with the group and without the binary, with the conftest's skips off. `XDG_CACHE_HOME` pointed at an empty folder in the scratch directory, so `fetch.cache_root()` found nothing, and `UV_CACHE_DIR` stayed as usual:

```
$ UV_CACHE_DIR=<uv's cache> XDG_CACHE_HOME=<empty> uv run --frozen --group roundtrip pytest -p no:cacheprovider -q --ignore=notes/mission-3/closure/adapter notes/mission-3
27 failed, 512 passed, 33 skipped, 1 xfailed, 78 errors in 16.89s    (Fri 01 Jan 2027, 22:30:30)
```

Every failure and error is the same `FileNotFoundError` for `<empty>/byoo-cometbft/v0.38.17/cometbft`: those tests start a node. No module failed to import, so the four pins cover every import. The adapter, collected on its own, fails to import `anyio`, one of its mcp pins.

| Module(s) under `notes/mission-3` | With the group, no binary | Sorted |
|---|---|---|
| `research/reuse/roundtrip/tests/test_{app,compare,framing,server,worker}.py` | 25 passed | **run** |
| `research/reuse/roundtrip/coverage/tests/`: `test_c4_sequences`, `test_c4b_rules`, `test_c5`, `test_c6`, `test_c7`, `test_c7f`, `test_c7g`, `test_c8c`, `test_c8d`, `test_c8e`, `test_c8f`, `test_c8i`, `test_c8j`, `test_carrier_copy`, `test_coverage_{c2,c3a,c3b,drive,h1,h2,h3,m7d}` | 122 passed | **run** (22 modules) |
| `research/reuse/roundtrip/coverage/tests/test_{c7b,c7c,c7d,c8,c8b}.py` | 19 passed, 14 failed (binary) | skip, `NODE` |
| `closure/fishery/tests/test_{applied,ledger,oracle,sequenced,slots}.py` | 91 passed, 4 failed and 38 errors (binary) | skip, `NODE` |
| `response-paths/fishery/**` (6 modules) | 4 passed, 2 failed and 40 errors (binary) | skip, `NODE` (the folder) |
| `research/mitigations/proofs/{entries,replay,replay_g}_test.py` | 9 passed, 7 failed (binary) | skip, `NODE` (the folder) |
| `research/mitigations/proofs/{credentials,fourth,readings,refusals,worker_batch}_test.py`, `test_duplicates.py` | 23 passed, 13 skipped by their own binary check | skip, `NODE` (the folder) |
| `research/reuse/roundtrip/tests/test_{gaps,latency,node,profile,smoke}.py` | 1 passed, 17 skipped by their own binary check | skip, `NODE` |
| `closure/adapter/tests/test_adapter.py` | does not import (`anyio`) | skip, `ADAPTER` |

So 27 modules run (147 tests) and 31 stay skipped, each with its reason. **Observation, not in scope:** because the sort is by module, the node-starting modules' other tests stay skipped too, 147 of them in the table (for example 48 in `test_oracle.py`). Sorting by test would let them run.

## The notes step, before and after

Before, as check.sh ran it (Fri 01 Jan 2027, 22:32:21), exit status 0:

```
$ BYOO_LOCK_ONLY=1 uv run --frozen pytest -rs -p no:cacheprovider notes/mission-3
221 passed, 58 skipped, 1 xfailed in 2.56s
  56 skipped: needs the round trip's uv run --with pins (grpcio-tools, grpcio, protobuf, websockets; ...)
   1 skipped: needs the cached CometBFT binary (node/fetch.py): it starts a node
   1 skipped: needs the closure adapter's uv run --with pins (...) and the cached CometBFT binary
```

After, as check.sh runs it (22:33:18), exit status 0:

```
$ BYOO_LOCK_ONLY=1 uv run --frozen --group roundtrip pytest -rs -p no:cacheprovider notes/mission-3
368 passed, 31 skipped, 1 xfailed in 9.22s
  30 skipped: needs the cached CometBFT binary (node/fetch.py): it starts a node
   1 skipped: needs the closure adapter's uv run --with pins (mcp and click) and the cached CometBFT binary: it starts nodes
```

After, as CI will see it: no binary and no fetched definitions (`XDG_CACHE_HOME` empty, 22:33:35), exit status 0:

```
365 passed, 34 skipped, 1 xfailed in 9.09s
  30 skipped: needs the cached CometBFT binary (node/fetch.py): it starts a node
   1 skipped: needs the closure adapter's uv run --with pins (mcp and click) and ...
   3 skipped: the definitions are not fetched: run node/definitions.py (run.sh does) first
```

The three extra skips are `test_definitions.py:66` and `test_generate.py:60` and `:72`. They are the modules' own checks, and they run here because the definitions are cached. The slowest test is `test_c8e.py`'s malformed-items test, at 4.2 s.

## CI's run time

Before: the last four green dev runs, read with `gh run view --json jobs`. The `tests` job is the longer of the two jobs.

| Run | Commit | `tests` job | its pytest step | its notes step |
|---|---|---|---|---|
| 53241458610 | `1a9cace9c` | 3 min 10 s | 2 min 57 s | 2 s |
| 53241264451 | `ed5770657` | 2 min 35 s | 2 min 21 s | 1 s |
| 53241029505 | `7fbbd71db` | 2 min 56 s | 2 min 47 s | 1 s |
| 53240465020 | `fda7a886b` | 3 min 21 s | 3 min 7 s | 2 s |

After: to be read from the first CI run after the PM's gate pushes K4. Expected: the notes step goes from about 2 s to about 10 s, plus the group's install (four wheels).

## Red first

`tests/test_notes_at_the_gate.py` was changed before anything else (22:32:58): 3 failed (check.sh's line, CI's line, the pinned example's reason), 3 passed. The new pyproject test passed from the start, because `pyproject.toml` had already been edited to lock the group before the test was written. After the change (22:33:18): 6 passed.

## Checks

Fri 01 Jan 2027, 22:34 to 22:41, in the worktree:

```
$ uv run --frozen ruff format --check .            537 files already formatted
$ uv run --frozen ruff check .                     All checks passed!
$ ruff check / format --check --no-force-exclude notes/mission-3/conftest.py    passed; 1 file already formatted
$ uv lock --check                                  Resolved 22 packages
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in ... (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/test_notes_at_the_gate.py tests/test_check_sh.py tests/test_check_sh_full_env.py
19 passed in 1.29s   (after git add)
$ scripts/check.sh --full                          check passed (22:35:16 to 22:41:16)
  tests        4291 passed, 4 skipped, 20 xfailed in 326.41s
  notes tests  368 passed, 31 skipped, 1 xfailed in 15.47s
  lint; format                               All checks passed!; 538 files already formatted
  lint (notes/mission-3's tested folders)    All checks passed!
  format (notes/mission-3's tested folders)  244 files already formatted
  lock, attribution, crosswalk, vocabulary (43 allowed hits), identifiers (32 allowed hits): passed
```

**At the gate:** E4c's branch adds `test_batched` to `PINNED` (WP36-decisions, 22:28). If E4c merges first, that entry has to be re-sorted by what the module starts. If it starts a node, it goes under `NODE`. If it needs only the four pins, it leaves the list.
