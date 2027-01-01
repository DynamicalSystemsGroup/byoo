# WP33-U7: trace of G-R1, the entry check moved to resolution

The unit moves the check of whether the case is held out of the round trip's entry (`CheckTx`) into the resolution at the request's index, as C-B5.7 and C-B5.29 say, under the WP33 scope and its briefs, `work-packages/briefs/wp33-common.txt` and `wp33-u7-brief.txt` (WP33-decisions, Fri 01 Jan 2027, 02:52). It writes `app/fishery_app.py`, `tests/test_app.py` and one paragraph of `findings.md` under `notes/mission-3/research/reuse/roundtrip/`, this trace and one row of `work-packages/WP33-progress.md`, in the worktree `WP33-U7`, cut from dev at `9a1b151f0`. Recorded Fri 01 Jan 2027, 02:56 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP33-decisions.md`'s U7 row; `WP35-decisions.md`'s 02:52 row.
- In `roundtrip/`: `app/fishery_app.py`, `tests/test_app.py`, `tests/test_gaps.py` (its use of `ENTRY`), `compare.py`, `run.sh`, `findings.md`'s F-4.
- WP35-M3's `proofs/refusals_app.py` and `proofs/refusals_test.py` on branch `WP35-M3`, by `git show`, not checked out; its `refusals.md`'s G-R1 paragraph.
- C-B5.7, C-B5.29 and C-B5.35 in `notes/mission-2/architecture/contracts/adapter.md`; `spec/logical/components.py`'s `intake`: it reports one kind, and "case not held" only for a draft whose form holds, so a request refused for its form at entry is never also one for a case not held.
- No source outside the repository was read. No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **Test first.** `test_a_request_on_a_case_not_held_passes_entry_and_is_refused_at_its_index`: a harvest naming the case `reef`, which the rig does not hold, gets code 0 at `CheckTx`; in `FinalizeBlock` it takes sequence index 0 and its outcome equals `spec/`'s resolution of the same draft, refused with "case not held"; the next request takes index 1 and the next $n$, so the refused request kept its index. Run before the change, it failed at entry: `assert 4 == 0` (`code: 4, log: "case not held"`).
2. **The change.** `check_tx` drops "case not held" (`AT_INDEX`) from intake's kinds and refuses only when a kind remains; `FinalizeBlock` already resolved every request through `spec/`, so the refusal at the index needed no change there. `ENTRY` loses its code 4, which entry no longer gives; codes 1 to 3 and every other path are unchanged. The module docstring's `CheckTx` line says so.
3. **The finding.** No new finding: G-R1 is WP35-M3's. F-4 gains one paragraph, "Since U7", citing it.
4. **For the PM: WP35-M3's test pins the defect.** `refusals_test.py` line 66 (branch `WP35-M3`) asserts that `FisheryApp().check_tx` gives `fa.ENTRY["case not held"]` for a case not held. After U7 that line fails (the key is gone, and the code is 0). When M3 is merged after U7, that assertion is to be turned round (code 0), or dropped: `Recorded`'s own filter of the kind then does nothing but stays harmless. It is outside this unit's files and is not edited here.
5. **The formatter.** After `run.sh`, `ruff format --check` asked to wrap one assertion of the new test; the expected outcome was moved into a local `base` instead, the same assertion. `test_app.py` was rerun after it (6 passed).

## Processes

Before `run.sh` and after it, `pgrep -fl cometbft` listed nothing. Every node was started by `configure.start` and stopped by `configure.stop` on its own PID; `run.sh` ran once.

## Runs

`run.sh` (02:54 to 02:55; exit status 0):

```text
Fri Jan  1 02:54:12 EST 2027
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/cometbft
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/proto
...........................................................              [100%]
59 passed in 49.85s
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
harvest 4 h1 unreachable            | admitted  -            queued    1  52.00 | admitted  -            queued    1  52.00 | same    block 5 seq 1
harvest 4 h1 +deferred(h1)          | admitted  -            queued    2      - | admitted  -            queued    2      - | same    block 7 seq 3
harvest 3 h2 +mismatch(h1)          | admitted  -            applied   3  52.00 | admitted  -            applied   3  52.00 | same    block 9 seq 5
harvest 4 outside=30                | admitted  -            stale     4  61.50 | admitted  -            stale     4  61.50 | same    block 12 seq 6
harvest 4                           | admitted  -            applied   5  30.00 | admitted  -            applied   5  30.00 | same    block 13 seq 7
harvest 4                           | refused   under_quota  -         6  26.00 | refused   under_quota  -         6  26.00 | same    block 14 seq 8
harvest 3 +done(h9)                 | admitted  -            applied   7  26.00 | admitted  -            applied   7  26.00 | same    block 16 seq 10
harvest 1                           | refused   under_quota  -         8  23.00 | refused   under_quota  -         8  23.00 | same    block 17 seq 11
harvest 4 h1                        | admitted  -            stale     9      - | admitted  -            stale     9      - | same    block 18 seq 12

10 calls, 0 differ
CometBFT v0.38.17, the actuator worker outside FinalizeBlock
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
harvest 4 h1 unreachable    | admitted  -            queued    1  52.00 | queued  | admitted  -            queued    1  52.00 | same    block 4
harvest 4 h1 +deferred(h1)  | admitted  -            queued    2      - | queued  | admitted  -            queued    2      - | same    block 6
harvest 3 h2 +mismatch(h1)  | admitted  -            applied   3  52.00 | queued  | admitted  -            applied   3  52.00 | same    block 8, receipt 9
harvest 4 outside=30        | admitted  -            stale     4  61.50 | queued  | admitted  -            stale     4  61.50 | same    block 10, receipt 11
harvest 4                   | admitted  -            applied   5  30.00 | queued  | admitted  -            applied   5  30.00 | same    block 12, receipt 13
harvest 4                   | refused   under_quota  -         6  26.00 | -       | refused   under_quota  -         6  26.00 | same    block 14
harvest 3 +done(h9)         | admitted  -            applied   7  26.00 | queued  | admitted  -            applied   7  26.00 | same    block 16, receipt 17
harvest 1                   | refused   under_quota  -         8  23.00 | -       | refused   under_quota  -         8  23.00 | same    block 18
harvest 4 h1                | admitted  -            stale     9      - | stale   | admitted  -            stale     9      - | same    block 19

10 calls, 0 differ
```

## Checks (Fri 01 Jan 2027, 02:56)

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
40 files already formatted
$ uv run --frozen ruff check notes/mission-3/research/reuse/roundtrip
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.58s
$ uv run --frozen <the four pins> pytest notes/mission-3/research/reuse/roundtrip/tests/test_app.py -q
6 passed in 0.24s
```
