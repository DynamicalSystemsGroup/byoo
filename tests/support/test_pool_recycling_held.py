"""TI-3b: `map_in_workers(recycle=...)` tested by what a worker HOLDS and by worker identity, never by RSS.

Gate g28 showed that `test_pool_support.py::test_without_recycling_the_peak_doubles` is a flake: `ru_maxrss` is
OS memory, decided by the allocator and the page cache (1.31x seen against the asserted 1.5x, with the counts
right). Recycling is a statement about the program, so it is asserted on the program:

* each call of the worker function appends `bytes(SIZE)` to a module-level list `HOLD` (as a real worker keeps
  its graphs) and returns `(pid, len(HOLD), bytes held, tracemalloc's traced size)`. `len(HOLD)` and the sum of
  the sizes are exact counts of what the worker process still holds, with no allocator in it; tracemalloc's
  current size is a second deterministic witness (a small `SIZE`, and a bound with a fixed slack);
* worker identity: the pids. A pid serves at most `recycle` tasks (a task is a chunk of `chunksize` items), so
  `n` items need at least `ceil(chunks / recycle)` distinct pids; with `recycle=None` there are at most
  `workers` pids and a worker's held count grows with the items it takes (the sum over pids of the largest
  held count is `n`, so with 2 workers the largest is at least `n / 2`, whatever the scheduling).

Each case runs in a child interpreter killed on a time limit (`child` of `test_pool_support.py`). The mutants
that these tests must catch (shown in the report of the unit): a helper that ignores `recycle`, and one that
recycles the workers but lets each start from a copy of a process that already holds (fork after hold).
"""

import math
from collections import defaultdict

import pytest
from support import budgets
from test_pool_support import child

SIZE = 1 << 20  # one MiB per item: small, so that tracemalloc stays cheap
SLACK = (
    512 << 10
)  # what tracemalloc sees beyond the held bytes (the list, the tuples, the pickling)
WORKERS = 2

HELD = """
SIZE = {size}
HOLD = []
def fn(i):
    import tracemalloc
    if not tracemalloc.is_tracing():
        tracemalloc.start()
    HOLD.append(bytes([i % 250 + 1]) * SIZE)  # kept by this worker, as the real workers keep their graphs
    return [os.getpid(), len(HOLD), sum(len(b) for b in HOLD), tracemalloc.get_traced_memory()[0]]
def run(n):
    return ps.map_in_workers(fn, list(range(n)), workers={workers}, recycle={recycle}, chunksize={chunksize})
print(json.dumps({{"eight": run(8), "sixteen": run(16)}}))
"""


def records(tmp_path, recycle, chunksize=1):
    body = HELD.format(size=SIZE, workers=WORKERS, recycle=recycle, chunksize=chunksize)
    out = child(body, tmp_path, workers=str(WORKERS))
    return {8: out["eight"], 16: out["sixteen"]}


def per_pid(calls):
    """pid -> the calls it served, in order."""
    served = defaultdict(list)
    for pid, held, size, traced in calls:
        served[pid].append((held, size, traced))
    return served


@pytest.mark.parametrize("chunksize", [1, 3])
@pytest.mark.parametrize("recycle", [1, 2, 4])
def test_a_recycled_worker_never_holds_more_than_its_tasks(tmp_path, recycle, chunksize):
    bound = recycle * chunksize  # items a worker takes before it is replaced
    got = records(tmp_path, recycle, chunksize)
    for n, calls in got.items():
        assert len(calls) == n, (n, calls)
        for pid, held, size, traced in calls:
            assert held <= bound, f"pid {pid} holds {held} items after {n} items: more than {bound}"
            assert size == held * SIZE, f"pid {pid}: {size} bytes held for {held} items"
            assert traced <= budgets.held_under(bound * SIZE + SLACK), (
                f"pid {pid}: tracemalloc sees {traced} bytes, bound {bound * SIZE + SLACK}"
            )
    most = {n: max(held for _, held, _, _ in calls) for n, calls in got.items()}
    if chunksize == 1:  # with one item a task, a worker that retires has held exactly `recycle`
        assert most == {8: recycle, 16: recycle}, most  # identical as the items double


@pytest.mark.parametrize("chunksize", [1, 3])
@pytest.mark.parametrize("recycle", [1, 2, 4])
def test_workers_are_replaced_one_for_one_after_their_tasks(tmp_path, recycle, chunksize):
    got = records(tmp_path, recycle, chunksize)
    for n, calls in got.items():
        served = per_pid(calls)
        chunks = math.ceil(n / chunksize)
        assert len(served) >= math.ceil(chunks / recycle), (
            f"{n} items in {chunks} tasks of at most {recycle} per worker need "
            f"{math.ceil(chunks / recycle)} pids, got {len(served)}"
        )
        for pid, mine in served.items():
            assert len(mine) <= recycle * chunksize, f"pid {pid} served {len(mine)} items"
            assert [held for held, _, _ in mine] == list(range(1, len(mine) + 1)), (
                f"pid {pid} did not start from nothing: held counts {[h for h, _, _ in mine]}"
            )


def test_without_recycling_a_worker_holds_what_it_takes(tmp_path):
    """The measurement is sensitive: with `recycle=None` the held count grows with the items (the mutant)."""
    got = records(tmp_path, None)
    for n, calls in got.items():
        served = per_pid(calls)
        assert len(served) <= WORKERS, f"{len(served)} pids for {WORKERS} workers: {sorted(served)}"
        for pid, mine in served.items():  # held counts count up: nothing is ever released
            assert [held for held, _, _ in mine] == list(range(1, len(mine) + 1)), (pid, mine)
            assert all(size == held * SIZE for held, size, _ in mine)
        peaks = {pid: len(mine) for pid, mine in served.items()}
        assert sum(peaks.values()) == n  # every item is held by the worker that took it
        most = max(peaks.values())
        assert most >= n / WORKERS, f"the busiest of {WORKERS} workers holds {most} of {n} items"
        traced = max(t for _, _, _, t in calls)
        assert traced >= most * SIZE, (
            f"tracemalloc sees {traced} bytes, the worker holds {most * SIZE}"
        )
    most = {n: max(held for _, held, _, _ in calls) for n, calls in got.items()}
    assert most[8] <= 8 <= most[16], (
        most
    )  # 8 items never give a worker more than 8; 16 give one at least 8
