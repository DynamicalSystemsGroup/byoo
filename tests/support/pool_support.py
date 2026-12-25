"""TI-3: the one place the tests fork worker processes (ACE, 23 Dec 2026, after gate g21).

Five test files and scripts used to build a `multiprocessing` pool each. Gate g21 showed two defects of that:

* a worker's memory grows with the items it takes (with two workers `test_real_loader`'s full tier reached
  4.1 to 4.3 GB each, and the memory watchdog killed them);
* when a worker was killed from outside, the pool started a replacement and `map()` waited for ever (the gate
  hung for 11 minutes).

`map_in_workers(fn, items, workers=None, recycle=4, limit=None, chunksize=1)` is the fix, for all five:

* the pool never has more workers than `worker_cap()` (`BYOO_TEST_WORKERS`, the cap of TI-1); `workers=None`
  asks for the cap (at most the CPU count and, with items, their number); an explicit `workers` is cut to the cap;
* a worker is replaced after `recycle` tasks (a task is a chunk of `chunksize` items), so its memory stays flat
  however many items there are; `recycle=None` turns this off;
* results come back in the order of the items; the first exception in item order is raised in the caller, with a
  note that names the item (an exception that cannot cross the process boundary becomes a `RuntimeError`);
* a worker that dies abnormally (a signal, a non-zero exit) makes the call raise `WorkerLost`, naming its pid and
  signal, within a fraction of a second; `limit` (seconds for the whole map, default none) raises
  `WorkerTimeout`. Both are AssertionErrors, so pytest shows them as failures. Whatever happens, the workers
  are stopped before the call returns.

`WorkerMap` is the same as a context manager, for a caller that works while the workers run:
`with WorkerMap(fn, items) as running: ...; results = running.get()`.

The items and `fn` reach the workers by fork (they are inherited, not pickled), so a lambda or a local function
is fine; only the results are pickled. The pool is the standard `multiprocessing` pool of the fork context (so
the stub of `test_worker_cap.py` that records the size asked for still works); the helper only adds the watch.

This module imports the standard library only: the sites reach it with
`sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))` (tests/ is not a package), and two of
them are scripts that run in SCAT's environment. `worker_cap` below is the same text as the sites' own (checked
in `tests/domain/test_worker_cap.py`).
"""

import contextlib
import copy
import multiprocessing
import multiprocessing.context
import os
import pickle
import signal
import threading
import time
import traceback

TICK = 0.02  # seconds between looks at the workers while waiting for a result
CLEANUP = 10  # seconds the pool may take to stop before its workers are killed one by one


class WorkerLost(AssertionError):
    """A worker process died from outside (a signal, a non-zero exit) while a map was running."""


class WorkerTimeout(AssertionError):
    """A map did not finish within its time limit."""


def worker_cap() -> int:
    """The cap on test worker processes: BYOO_TEST_WORKERS, a positive integer; default 4, at most 64."""
    text = os.environ.get("BYOO_TEST_WORKERS", "")
    try:
        n = int(text)
    except (
        ValueError
    ):  # not an integer, or digits beyond int()'s length limit: a huge number clamps
        text = text.strip()
        return 64 if text.isascii() and text.isdigit() and text.strip("0") else 4
    return min(n, 64) if n > 0 else 4


# What a worker holds: set by the pool's initializer, in the worker (inherited by fork, never pickled).
_FN = None
_ITEMS = None


def _init(fn, items):
    global _FN, _ITEMS
    _FN, _ITEMS = fn, items


def _run(indices):
    """A chunk of items, in a worker: a list of ("ok", result), ending at the first failing item with
    ("error", index, pickled exception or None, text, traceback)."""
    done = []
    for index in indices:
        try:
            done.append(("ok", _FN(_ITEMS[index])))
        except Exception as exc:  # noqa: BLE001 - every failure of an item goes back to the caller, naming it
            blob = None
            try:
                blob = pickle.dumps(exc)
                pickle.loads(
                    blob
                )  # it must also come back out (our own worker's exception: trusted)
            except Exception:  # noqa: BLE001
                blob = None
            done.append(
                ("error", index, blob, f"{type(exc).__name__}: {exc}", traceback.format_exc())
            )
            break
    return done


def _tracking(started):
    """A fork context of this map's own whose workers are all recorded in `started` (so none is ever missed)."""
    ctx = copy.copy(multiprocessing.get_context("fork"))

    class Tracked(multiprocessing.context.ForkProcess):
        def start(self):
            super().start()
            started.append(self)

    ctx.Process = Tracked
    return ctx


def _signal_name(code):
    try:
        return signal.Signals(-code).name
    except ValueError:
        return str(-code)


class WorkerMap:
    """`fn` over `items` in worker processes (see the module text); `get()` collects the results in order."""

    def __init__(self, fn, items, workers=None, recycle=4, limit=None, chunksize=1):
        self.fn, self.items = fn, list(items)
        cap = worker_cap()
        if workers is None:
            workers = min(cap, os.cpu_count() or 1, max(1, len(self.items)))
        self.workers = max(1, min(workers, cap))
        self.recycle, self.limit, self.chunksize = recycle, limit, chunksize
        self.started: list = []
        self.pool = None
        self._results = None
        self._t0 = None

    def __enter__(self):
        self._t0 = time.monotonic()
        ctx = _tracking(self.started)
        self.pool = ctx.Pool(
            self.workers,
            initializer=_init,
            initargs=(self.fn, self.items),
            maxtasksperchild=self.recycle,
        )
        size = max(1, self.chunksize)
        chunks = [range(i, min(i + size, len(self.items))) for i in range(0, len(self.items), size)]
        self._results = self.pool.imap(_run, chunks)  # one task per chunk: `recycle` counts chunks
        return self

    def _lost(self):
        for process in self.started:
            code = process.exitcode
            if code is not None and code != 0:  # 0 is a worker retiring after `recycle` tasks
                how = f"signal {_signal_name(code)}" if code < 0 else f"exit status {code}"
                raise WorkerLost(
                    f"a worker process was lost (pid {process.pid}, {how}) "
                    f"while a map over {len(self.items)} items was running"
                )

    def get(self) -> list:
        out = []
        chunks = -(-len(self.items) // max(1, self.chunksize))
        for _ in range(chunks):
            while True:
                self._lost()
                if self.limit is not None and time.monotonic() - self._t0 > self.limit:
                    raise WorkerTimeout(
                        f"a map over {len(self.items)} items did not finish within {self.limit} s "
                        f"({len(out)} items done)"
                    )
                try:
                    chunk = self._results.next(timeout=TICK)
                    break
                except multiprocessing.TimeoutError:
                    continue
            for got in chunk:
                if got[0] == "ok":
                    out.append(got[1])
                    continue
                _, index, blob, text, trace = got
                exc = pickle.loads(blob) if blob else RuntimeError(text)
                exc.add_note(
                    f"raised in a worker while handling item {index}: {self.items[index]!r:.200}"
                )
                exc.add_note(f"in the worker:\n{trace}")
                raise exc
        return out

    def _stop(self, broken):
        # terminate() first: it stops the pool replacing workers, and ends the pool's threads
        stopper = threading.Thread(target=self.pool.terminate, daemon=True)
        stopper.start()
        if broken:
            # a failed map: stop every worker, then free the queue lock a killed reader may hold
            # (terminate() waits on it); held by a dead worker or free, it is released either way
            time.sleep(0.3)  # the pool has stopped starting workers by now
            for process in self.started:
                if process.exitcode is None:
                    process.kill()
            for process in self.started:
                process.join(CLEANUP)
            with contextlib.suppress(Exception):
                lock = self.pool._inqueue._rlock
                lock.acquire(False)
                lock.release()
        stopper.join(CLEANUP)
        for process in self.started:  # whatever the pool left running
            if process.exitcode is None:
                process.kill()
            process.join(CLEANUP)

    def __exit__(self, exc_type, exc, tb):
        if self.pool is not None:
            self._stop(broken=exc_type is not None)
        return False


def map_in_workers(fn, items, workers=None, recycle=4, limit=None, chunksize=1) -> list:
    """`fn` over `items` in worker processes, in order; see the module text."""
    with WorkerMap(fn, items, workers, recycle, limit, chunksize) as running:
        return running.get()
