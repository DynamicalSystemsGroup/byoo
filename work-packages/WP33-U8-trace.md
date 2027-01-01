# WP33-U8: trace of the closing review's records fixes

The unit fixes G-1 to G-3 of `WP33-review.md` (branch WP33-review, `cf4354aa5`) under `briefs/wp33-u8-brief.txt`. Records only: no code, test, contract, `spec/`, `tests/` or `scripts/` change. Worktree `WP33-U8`, cut from dev at `e564e6feb`. Recorded Fri Jan  1 03:55:09 EST 2027.

## What was read

- `AGENTS.md`'s rules; the brief; the review's G-1 to G-3 (by `git show` from branch WP33-review).
- In `roundtrip/`: `README.md` (entry rule, Result, Latency), `findings.md` (F-2, F-4, F-12), `size.md`, `run.sh`.
- `WP33-decisions.md` (02:05, 02:38), `WP35-decisions.md` (02:49), `mitigations/profile.md` (WP35-M1's L-5 page), `WP33-progress.md`, `board.md`, `INDEX.md`, `WP33-U7-trace.md`.
- No source outside the repository; no private source; no read-only clone.

## What was run

- `sh notes/mission-3/research/reuse/roundtrip/run.sh`, once, 03:52 to 03:54: exit status 0, 60 passed, both comparisons 10 calls, 0 differ. Its output is the README's Result block (cache lines masked; uv's three environment-setup lines omitted).
- `wc -l` on the five hand files (383), the five hand tests with `tests/test_server.py` (354) and the generated files (1,150), pasted in `size.md`.
- Before and after `run.sh`, no node of mine was left running; the harness stopped each by its PID.

## Checks

`ruff format --check` on the roundtrip folder and the touched records; `check_vocabulary.py` with the prose terms and allow list; `pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py tests/scripts/test_record_pointers.py -q`. Results in the unit's report.
