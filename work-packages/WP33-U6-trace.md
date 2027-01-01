# WP33-U6: trace of the records, the findings list and the latency at a shortened block wait

The unit (D-7, with one measurement inside R-6) writes under `notes/mission-3/research/reuse/roundtrip/`: `latency.py` and `node/configure.py` (a `timeout_commit` setting, test first), `compare.py` (passes it through), `tests/test_latency.py`, `run.sh`, `README.md`, `findings.md` and `worker.md`; and one index row in `notes/mission-3/research/reuse/README.md`. It works under the WP33 scope and its briefs, `work-packages/briefs/wp33-common.txt` and `wp33-u6-brief.txt`, in the worktree `WP33-U6`, cut from dev at `ddc894320` with U5 and U5b merged. Recorded Fri 01 Jan 2027, 02:36 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs, and the common brief again when its standing rule (MISSION-3-decisions, Fri 01 Jan 2027, 02:22) was added; `WP33-decisions.md` whole, in particular 01:44, 02:02, 02:05 (both rows) and 02:06 (both rows).
- In `roundtrip/`: `README.md`, `findings.md`, `worker.md`, `run.sh`, `latency.py`, `compare.py`'s `serving` and `started`, `node/configure.py`, `tests/test_latency.py`, `tests/test_node.py`, `tests/test_profile.py`'s idle wait, and every test and module for references to findings by number.
- `notes/mission-3/research/reuse/README.md` and `tests/scripts/test_research_record.py`: that test reads `notes/mission-3/research/README.md`, not the reuse record's, and no test reads the reuse record's README, so its index table took one row.
- `whole-design-review.md`'s L-5 and PC1 rows and `recommendation.md`'s running-cost row and its conditions for reopening, for what the latency bears on.
- No source outside the repository was read. No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **The setting is a parameter, test first.** `configure(binary, home, timeout_commit=None)` and `node_home` set `[consensus] timeout_commit` only when given; `compare.serving` and `latency.measure` pass it on; `latency.py --timeout-commit` sets it. Three tests were written first and seen to fail (`measure() got an unexpected keyword argument 'timeout_commit'`, and the same for `node_home`): the node's config carries 0s and 10ms as given, and the tag's 1s when none is given.
2. **An empty-block count.** To answer "no empty block beyond the proof block", `measure` now also returns the blocks after the season's block that carry no request (read from `status` after 3 s idle), and the table gains a column. The short-run test asserts at least the one proof block.
3. **The default rerun.** The 01:51 run predates the column, so the default was rerun at 02:26 for its empty blocks; it is cited in the README beside the 01:51 run and pasted whole below, so each setting keeps one table in the README.
4. **The profile's block wait is unchanged.** At 0 s and 10 ms every request still takes its own block, but a paced sender gets an empty proof block after nearly every request. The profile's and gaps' tests state their idle waits and L-7's lag at 1 s, and the comparison is not about speed, so the round trip keeps the tag's 1 s and `configure.py`'s setting and the profile's text stand. The trade of the wait for phase 4 is a new finding, F-12, with its alternatives, under the standing rule of 02:22; it proposes 10 ms with the empty blocks accepted, a revisable default.
5. **The findings' fold.** `worker.md`'s F-5, F-6 and F-7 moved into `findings.md` as F-9, F-10 and F-11, text unchanged but for their numbers and F-10's clause in its heading; `worker.md` keeps a pointer and its limit. No test or module named those numbers. `findings.md` opens with an index of all twelve. F-3 gains one paragraph: exercised since, by the worker. F-2's revisit triggers are kept as `870d404f8` wrote them.
6. **The one command.** `run.sh` holds the four pins in one variable and runs `compare_worker.py` after `compare.py`; the README's How to run gives it and the latency command apart, with their run times.

## Processes

Before the first run and after the last, `pgrep -fl cometbft` listed nothing. Every node was started by `configure.start` and stopped by `configure.stop` on its own PID; the three latency runs and `run.sh` ran one at a time.

## Runs

```text
Fri 01 Jan 2027, 02:26 EST | MacBookPro18,2, Apple M1 Max, macOS 26.5.2, Python 3.12.12
CometBFT v0.38.17, one validator, create_empty_blocks = false, timeout_commit = 1s, 200 harvests a run
| batch rule | senders | blocks | empty blocks | median (ms) | 95th percentile (ms) |
|---|---|---|---|---|---|
| null | 1 | 200 | 1 | 1044 | 1088 |
| null | 4 | 200 | 1 | 4162 | 4229 |
| count of 4 | 4 | 50 | 1 | 1037 | 1065 |
```

The 0 s run (02:22 to 02:24), the 10 ms run (02:24 to 02:25) and `run.sh` (02:34 to 02:36: 58 passed; both comparisons 10 calls, 0 differ; exit status 0) are pasted whole in the README.

## Checks (Fri 01 Jan 2027, 02:36)

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
40 files already formatted
$ uv run --frozen ruff check notes/mission-3/research/reuse/roundtrip
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/tests/test_latency.py -q
5 passed
```
