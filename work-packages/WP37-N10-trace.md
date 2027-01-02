# WP37-N10: trace

A bound no float holds, refused in N9's second game, not a crash (the 09:55 rule). Worktree `../byoo-wt/WP37-N10`, branch `WP37-N10`, cut from dev at `d842efec2` (origin/dev's tip then). Written Fri 01 Jan 2027, 23:09 (`TZ=America/New_York date`).

## Why

`math.isfinite` on an int too large for a float raises OverflowError rather than answering False. This is base defect 34 (`notes/mission-3/design/candidate.md`), the same overflow as in `spec/logical/clock.py`'s `duration_iso`. In `f2/revision.py`, `proposal_formed` called `math.isfinite(b)` on the proposal's `bound`, so a bound of `10**400` raised out of the check. The fix follows the closure oracle's `measure`: it catches OverflowError, so a too-large int reads as not finite.

## What changed

- `notes/mission-3/response-paths/fishery/f2/revision.py`: `proposal_formed`'s finiteness test sits in a `try`, and OverflowError gives `real = False`.
- `notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py`: `test_n9_a_bound_no_float_holds_is_refused_not_a_crash` calls `proposal_formed` on a stub with version `"2"` and bound `10**400`, and expects False. It runs in process: no node starts.

## Red (Fri 01 Jan 2027, about 23:04, before the fix)

```
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 \
    pytest -q -p no:cacheprovider tests/test_f2_revision.py -k no_float_holds
>       real = isinstance(b, int | float) and not isinstance(b, bool) and math.isfinite(b)
E       OverflowError: int too large to convert to float
revision.py:91: OverflowError
FAILED tests/test_f2_revision.py::test_n9_a_bound_no_float_holds_is_refused_not_a_crash
1 failed, 11 deselected in 0.20s
```

## Green (Fri 01 Jan 2027, 23:05 to 23:08)

```
$ (same command, -k no_float_holds)
1 passed, 11 deselected in 0.18s
$ (same pins) pytest -q -p no:cacheprovider tests        # the f2 folder, three node runs on the cached CometBFT
24 passed in 189.77s (0:03:09)
```

The nodes were started and stopped by the harness, each by its own PID.

## Numstat (code and tests; this trace is beside the count)

```
4	1	notes/mission-3/response-paths/fishery/f2/revision.py
8	0	notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py
```
