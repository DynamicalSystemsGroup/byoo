"""TI-3: the one place the tests fork worker processes (ACE, 23 Dec 2026, after gate g21).

Five test files and scripts used to build a `multiprocessing` pool each. Gate g21 showed two defects of that:

* a worker's memory grows with the items it takes (with two workers `test_real_loader`'s full tier reached
  4.1 to 4.3 GB each, and the memory watchdog killed them);
* when a worker was killed from outside, the pool started a replacement and `map()` waited for ever (the gate
  hung for 11 minutes).

`map_in_workers(fn, items, workers=None, recycle=4, limit=None, chunksize=1)` is the fix, for all five:

* never more than `worker_cap()` workers exist at once (`BYOO_TEST_WORKERS`, the cap of TI-1); `workers=None`
  asks for the cap (at most the CPU count and, with items, their number); an explicit `workers` is cut to the cap;
* a worker is replaced after `recycle` tasks (a task is a chunk of `chunksize` items), so its memory stays flat
  however many items there are; `recycle=None` turns this off;
* results come back in the order of the items; the first exception in item order is raised in the caller, with a
  note that names the item, also a `SystemExit` or `KeyboardInterrupt` that `fn` raises (an exception, or a
  result, that cannot cross the process boundary becomes a `RuntimeError`);
* a worker that dies abnormally (a signal, a non-zero exit) makes the call raise `WorkerLost`, naming its pid and
  signal, within a fraction of a second; `limit` (seconds for the whole map, default none) raises
  `WorkerTimeout`. Both are AssertionErrors, so pytest shows them as failures. Whatever happens, the workers
  are stopped before the call returns.

`WorkerMap` is the same as a context manager, for a caller that works while the workers run:
`with WorkerMap(fn, items) as running: ...; results = running.get()`.

No fork while a thread runs (TQ1-U1a, ACE 24 Dec 2026): the helper starts no thread. Every worker is forked by the
caller's own thread, in `__enter__` or while the caller waits in `get()`; a worker takes its chunks itself from a
shared counter, so the workers run on while the caller works, and one that retires is replaced the next time the
caller waits. (The standard pool forked its replacements from a handler thread while two more ran: a child forked
while another thread holds a lock can deadlock, and Python 3.12 warns of it.) Each worker sends its results down a
pipe of its own, so a killed worker leaves no shared channel half written; the counter's lock, if it held it, only
stops the other workers, and the caller (which reads the counter without the lock) has already raised `WorkerLost`.

The items and `fn` reach the workers by fork (they are inherited, not pickled), so a lambda or a local function
is fine; only the results are pickled. The workers are `Process`es of the fork context; `WorkerMap.workers` is the
size asked for (the stub of `test_worker_cap.py` records it where the map starts, and forks nothing).

This module imports the standard library only: the sites reach it through pytest's `pythonpath` (tests/ is not a
package), and two of them are scripts that run in SCAT's environment and put this folder on their path themselves. The sites import `worker_cap` below and hold no copy of
it (checked in `tests/domain/test_worker_cap.py`).
"""

import multiprocessing
import multiprocessing.connection
import os
import pickle
import signal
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


def _run(fn, items, indices):
    """A chunk of items, in a worker: a list of ("ok", result), ending at the first failing item with
    ("error", index, pickled exception or None, text, traceback)."""
    done = []
    for index in indices:
        try:
            done.append(("ok", fn(items[index])))
        except BaseException as exc:  # noqa: BLE001 - every failure of an item goes back to the caller, naming it
            # (SystemExit and KeyboardInterrupt too: a worker ended by them would hold the chunk it took)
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


def _packed(k, done, indices) -> bytes:
    """Chunk `k`'s outcome, pickled; a result that cannot be pickled becomes the error of its item."""
    try:
        return pickle.dumps((k, done))
    except Exception:
        for at, (index, got) in enumerate(zip(indices, done, strict=False)):
            try:
                pickle.dumps(got)
            except Exception as exc:  # noqa: BLE001 - any failure to pickle is the item's error
                text = f"the result cannot be pickled: {type(exc).__name__}: {exc}"
                return pickle.dumps((k, [*done[:at], ("error", index, None, text, "")]))
        raise


def _work(fn, items, chunks, taken, lock, out, recycle):
    """A worker: take the next chunk from the shared counter, send its outcome, and retire after `recycle`."""
    tasks = 0
    while recycle is None or tasks < recycle:
        with lock:
            k = taken.value
            if k >= len(chunks):
                break
            taken.value = k + 1
        out.send_bytes(_packed(k, _run(fn, items, chunks[k]), chunks[k]))
        tasks += 1
    out.close()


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
        self._readers: dict = {}  # an open result pipe -> its worker
        self._outcomes: dict = {}  # chunk number -> its outcome, until it is collected
        self._ctx = self._taken = self._lock = self._t0 = None
        self._done = False
        size = max(1, chunksize)
        self._chunks = [
            range(i, min(i + size, len(self.items))) for i in range(0, len(self.items), size)
        ]

    def __enter__(self):
        self._t0 = time.monotonic()
        self._ctx = multiprocessing.get_context("fork")
        self._taken = self._ctx.RawValue("q", 0)  # the next chunk to take; one task per chunk
        self._lock = self._ctx.Lock()  # taken by the workers only: the caller reads without it
        self._refill()
        return self

    def _fork(self):
        """Start one worker, from the caller's thread (the helper runs no thread of its own)."""
        reader, writer = self._ctx.Pipe(duplex=False)
        args = (self.fn, self.items, self._chunks, self._taken, self._lock, writer, self.recycle)
        process = self._ctx.Process(target=_work, args=args, daemon=True)
        process.start()
        writer.close()  # the worker holds the only writer: its pipe ends when it does
        self.started.append(process)
        self._readers[reader] = process

    def _refill(self):
        """Replace the workers that retired, while chunks are left to take, never above `workers` at once."""
        running = sum(1 for process in self.started if process.exitcode is None)
        left = len(self._chunks) - self._taken.value  # read without the lock a lost worker may hold
        for _ in range(min(self.workers - running, left)):
            self._fork()

    def _lost(self):
        for process in self.started:
            code = process.exitcode
            if code is not None and code != 0:  # 0 is a worker retiring after `recycle` tasks
                how = f"signal {_signal_name(code)}" if code < 0 else f"exit status {code}"
                raise WorkerLost(
                    f"a worker process was lost (pid {process.pid}, {how}) "
                    f"while a map over {len(self.items)} items was running"
                )

    def _wait(self):
        """Wait at most a tick for an outcome or a worker's end; keep the outcomes that came."""
        live = [process.sentinel for process in self.started if process.exitcode is None]
        for ready in multiprocessing.connection.wait([*self._readers, *live], timeout=TICK):
            if ready not in self._readers:
                continue  # a worker ended: `_lost` and `_refill` look at it
            try:
                blob = ready.recv_bytes()
            except EOFError:  # the worker is done and its pipe is empty
                del self._readers[ready]
                ready.close()
                continue
            k, done = pickle.loads(blob)  # our own worker's outcome: trusted
            self._outcomes[k] = done

    def get(self) -> list:
        out = []
        for k in range(len(self._chunks)):
            while k not in self._outcomes:
                self._lost()
                if self.limit is not None and time.monotonic() - self._t0 > self.limit:
                    raise WorkerTimeout(
                        f"a map over {len(self.items)} items did not finish within {self.limit} s "
                        f"({len(out)} items done)"
                    )
                self._refill()
                self._wait()
            for got in self._outcomes.pop(k):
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
        self._done = True
        return out

    def _stop(self, broken):
        # a map that finished: its workers are leaving (no chunk is left); any other: stop them now
        if self._done and not broken:
            for process in self.started:
                process.join(CLEANUP)
        for process in self.started:  # whatever is still running
            if process.exitcode is None:
                process.kill()
            process.join(CLEANUP)
        for reader in self._readers:
            reader.close()
        self._readers.clear()

    def __exit__(self, exc_type, exc, tb):
        if self._ctx is not None:
            self._stop(broken=exc_type is not None)
        return False


def map_in_workers(fn, items, workers=None, recycle=4, limit=None, chunksize=1) -> list:
    """`fn` over `items` in worker processes, in order; see the module text."""
    with WorkerMap(fn, items, workers, recycle, limit, chunksize) as running:
        return running.get()
