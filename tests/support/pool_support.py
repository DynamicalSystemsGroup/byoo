"""TI-3: the one place the tests fork worker processes (STUB for the red commit: it returns wrong answers)."""


class WorkerLost(AssertionError):
    """A worker process died from outside while a map was running."""


class WorkerTimeout(AssertionError):
    """A map did not finish within its time limit."""


def worker_cap() -> int:
    return 4


class WorkerMap:
    def __init__(self, fn, items, workers=None, recycle=4, limit=None, chunksize=1):
        self.items = list(items)

    def __enter__(self):
        return self

    def get(self) -> list:
        return []

    def __exit__(self, *exc):
        return False


def map_in_workers(fn, items, workers=None, recycle=4, limit=None, chunksize=1) -> list:
    with WorkerMap(fn, items, workers, recycle, limit, chunksize) as running:
        return running.get()
