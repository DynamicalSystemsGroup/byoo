"""TI-3: the one helper the tests use to run work in forked worker processes (`pool_support.py`).

Gate g21 (23 Dec 2026) showed two harness defects of the five places that forked a `multiprocessing` pool:
(1) a worker's memory grows with the items it takes (with 2 workers, `test_real_loader`'s full tier reached 4.1 to
4.3 GB each, and the memory watchdog killed them); (2) when a worker is killed from outside, the pool starts a
replacement and `map()` then waits for ever (the gate hung for 11 minutes).

`map_in_workers(fn, items, workers=None, recycle=4, limit=None, chunksize=1)` (and `WorkerMap`, the same as a
context manager whose `get()` collects the results while the caller works in between) is the fix, in one place:

* it sizes the pool by `BYOO_TEST_WORKERS` (the cap of TI-1), and never forks more;
* workers are recycled: a worker is replaced after `recycle` tasks (a task is a chunk of `chunksize` items), so a
  worker's memory stays flat however many items there are; `recycle=None` turns that off;
* results come back in the order of the items; the first exception of an item (in item order) is raised in the
  caller, with a note that names the item;
* a worker that dies abnormally (a signal, a non-zero exit) makes the call raise `WorkerLost` (an AssertionError,
  so pytest shows it as a failure) within a fraction of a second, naming the pid and the signal; `limit` (seconds
  for the whole map, default none) raises `WorkerTimeout`; whatever happens, no worker is left behind.

The cases that hang or fork run in a subprocess killed on a time limit (the rule of 23 Dec): a helper that hangs
fails here as a timeout of the child, never as a hung test run.
"""

import json
import multiprocessing
import os
import signal
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pool_support as ps
import pytest
from platform_probes import processes_with

SUPPORT = Path(__file__).resolve().parent
CHILD_TIMEOUT = (
    60  # a child past this is a hang: it is killed, with its workers, and the test fails
)

PRE = f"""
import json, multiprocessing, os, resource, signal, sys, threading, time
sys.path.insert(0, {str(SUPPORT)!r})
import pool_support as ps
D = os.environ["T_DIR"]
"""


def reap(directory: Path) -> None:
    """Stop the workers a hung child left behind: only the pids it recorded, only if still ours (by path)."""
    pidfile = directory / "pids"
    if not pidfile.exists():
        return
    recorded = {int(text) for text in pidfile.read_text().split()}
    for pid in recorded & set(processes_with(str(SUPPORT))):  # this run's own children
        os.kill(pid, signal.SIGKILL)


def child(body: str, tmp_path: Path, workers: str = "2", timeout: int = CHILD_TIMEOUT) -> dict:
    """Run `body` in a fresh interpreter (after `PRE`), killed on `timeout`; the last stdout line is its JSON."""
    env = {**os.environ, "BYOO_TEST_WORKERS": workers, "T_DIR": str(tmp_path)}
    code = PRE + textwrap.dedent(body)
    try:
        done = subprocess.run(
            [sys.executable, "-c", code],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
    except subprocess.TimeoutExpired:
        reap(tmp_path)
        pytest.fail(
            f"the child hung for {timeout} s and was killed: a lost worker must fail the map, never hang it"
        )
    assert done.returncode == 0, done.stderr[-3000:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def no_children(wait: float = 5.0) -> bool:
    end = time.time() + wait
    while time.time() < end:
        if not multiprocessing.active_children():
            return True
        time.sleep(0.05)
    return not multiprocessing.active_children()


@pytest.fixture(autouse=True)
def cap(monkeypatch):
    monkeypatch.setenv("BYOO_TEST_WORKERS", "2")


# (1) a worker killed from outside fails the map, naming it, in under 30 s

CATCH = """
t = time.time()
try:
    ps.map_in_workers(fn, list(range(12)), workers=2, recycle=3, chunksize=CHUNK)
    out = {"raised": None}
except BaseException as e:
    out = {"raised": type(e).__name__, "message": str(e), "assertion": isinstance(e, AssertionError)}
out["elapsed"] = time.time() - t
v = os.path.join(D, "victim")
out["victim"] = open(v).read() if os.path.exists(v) else "none"
out["children_left"] = len(multiprocessing.active_children())
print(json.dumps(out))
"""

SELF_KILL = """
CHUNK = {chunk}
def fn(i):
    with open(os.path.join(D, "pids"), "a") as f:
        f.write(f"{{os.getpid()}}\\n")
    if i == 5:
        with open(os.path.join(D, "victim"), "w") as f:
            f.write(str(os.getpid()))
        os.kill(os.getpid(), signal.SIGKILL)
    time.sleep(0.05)
    return i
"""

KILLED_BY_ANOTHER = """
CHUNK = {chunk}
def fn(i):
    with open(os.path.join(D, "pids"), "a") as f:
        f.write(f"{{os.getpid()}}\\n")
    if i == 2:
        with open(os.path.join(D, "victim"), "w") as f:
            f.write(str(os.getpid()))
        time.sleep(120)
    time.sleep(0.05)
    return i
def killer():
    path = os.path.join(D, "victim")
    while not os.path.exists(path) or not open(path).read():
        time.sleep(0.05)
    time.sleep(0.5)
    os.kill(int(open(path).read()), signal.SIGKILL)
threading.Thread(target=killer, daemon=True).start()
"""


@pytest.mark.parametrize("chunk", [1, 3])
@pytest.mark.parametrize(
    "how", [SELF_KILL, KILLED_BY_ANOTHER], ids=["kills-itself", "killed-by-another"]
)
def test_a_lost_worker_fails_the_map_and_is_named(tmp_path, how, chunk):
    out = child(how.format(chunk=chunk) + CATCH, tmp_path)
    assert out["raised"] == "WorkerLost", out
    assert out["assertion"], "a lost worker must show in pytest as a failure (an AssertionError)"
    assert "a worker process was lost" in out["message"], out
    assert f"pid {out['victim']}" in out["message"], out
    assert "SIGKILL" in out["message"], out
    assert out["elapsed"] < 30, out
    assert out["children_left"] == 0, "no worker is left behind"


def test_the_time_limit_fails_the_map(tmp_path):
    body = """
    def fn(i):
        with open(os.path.join(D, "pids"), "a") as f:
            f.write(f"{os.getpid()}\\n")
        time.sleep(120)
    t = time.time()
    try:
        ps.map_in_workers(fn, [1, 2, 3], workers=2, limit=1.5)
        out = {"raised": None}
    except BaseException as e:
        out = {"raised": type(e).__name__, "message": str(e), "assertion": isinstance(e, AssertionError)}
    out["elapsed"] = time.time() - t
    out["children_left"] = len(multiprocessing.active_children())
    print(json.dumps(out))
    """
    out = child(body, tmp_path)
    assert out["raised"] == "WorkerTimeout", out
    assert out["assertion"]
    assert "1.5" in out["message"]
    assert 1.4 <= out["elapsed"] < 15, out
    assert out["children_left"] == 0


# (3) the results, in order and complete; the exceptions; the clean-up


def square(i):
    return i * i


@pytest.mark.parametrize("chunksize", [1, 4])
@pytest.mark.parametrize("n", [0, 1, 7, 1000])
def test_results_come_back_in_order_and_complete(n, chunksize):
    items = list(range(n))
    assert ps.map_in_workers(square, items, workers=2, chunksize=chunksize, limit=120) == [
        i * i for i in items
    ]
    assert no_children()


def test_items_need_no_pickling_and_come_back_whole():
    items = [
        {"k": i, "f": (lambda i=i: i)} for i in range(5)
    ]  # a lambda inside an item cannot be pickled
    assert ps.map_in_workers(lambda it: it["f"]() + it["k"], items, workers=2, limit=120) == [
        0,
        2,
        4,
        6,
        8,
    ]


def raises_in_order(i):
    if i == 3:
        time.sleep(0.4)  # item 3 fails later than item 5, but it is the first in item order
        raise ValueError(f"bad {i}")
    if i == 5:
        raise KeyError("bad 5")
    return i


def test_the_first_exception_in_item_order_propagates_naming_its_item():
    with pytest.raises(ValueError, match="bad 3") as caught:
        ps.map_in_workers(raises_in_order, list(range(8)), workers=2, limit=120)
    notes = "\n".join(getattr(caught.value, "__notes__", []))
    assert "item 3" in notes, notes
    assert no_children(), "the pool is cleaned up after an exception"


class Odd(Exception):
    def __init__(self, a, b):  # pickles, but cannot be unpickled: the failure must still be shown
        super().__init__(f"{a}/{b}")
        self.args = (a,)


def raises_odd(i):
    raise Odd(i, "x")


def test_an_exception_that_cannot_cross_the_process_boundary_is_still_a_failure_naming_the_item():
    with pytest.raises(Exception) as caught:
        ps.map_in_workers(raises_odd, [7], workers=2, limit=120)
    text = f"{caught.value}\n" + "\n".join(getattr(caught.value, "__notes__", []))
    assert "Odd" in text and "item 0" in text, text
    assert no_children()


HANG = 10  # seconds: a child past this hung (the rule for hang tests: a subprocess with timeout=10)
BAD = 3  # the item whose `fn` raises

BASE_EXCEPTION = """
def fn(i):
    with open(os.path.join(D, "pids"), "a") as f:
        f.write(f"{{os.getpid()}}\\n")
    if i == {bad}:
        raise {raised}
    return i
running = ps.WorkerMap(fn, list(range({items})), workers=2)
try:
    with running:
        running.get()
    out = {{"raised": None, "notes": []}}
except BaseException as e:
    out = {{"raised": type(e).__name__, "notes": getattr(e, "__notes__", [])}}
out["alive"] = [p.pid for p in running.started if p.is_alive()]
out["children_left"] = len(multiprocessing.active_children())
print(json.dumps(out))
"""


@pytest.mark.parametrize("raised", ["SystemExit(0)", "KeyboardInterrupt()"])
def test_a_base_exception_of_an_item_propagates_naming_its_item(tmp_path, raised):
    """A BaseException that is not an Exception, raised by `fn`, fails the map like any exception of an item.

    `SystemExit(0)` used to end its worker with status 0, as if it retired, holding the chunk it took: with no
    `limit` the map then waited for ever. The map has no `limit` here; the child is killed on `HANG`."""
    items = 2 * BAD + 2  # items after the bad one, for the other worker to take
    body = BASE_EXCEPTION.format(bad=BAD, raised=raised, items=items)
    env = {**os.environ, "BYOO_TEST_WORKERS": "2", "T_DIR": str(tmp_path)}
    try:
        done = subprocess.run(
            [sys.executable, "-c", PRE + body],
            check=False,
            capture_output=True,
            text=True,
            timeout=HANG,
            env=env,
        )
        hung = False
    except subprocess.TimeoutExpired:
        reap(tmp_path)
        hung = True
    assert not hung, f"the map hung for {HANG} s after `fn` raised {raised} on item {BAD}"
    assert done.returncode == 0, done.stderr[-3000:]
    out = json.loads(done.stdout.strip().splitlines()[-1])
    assert out["raised"] == raised.split("(")[0], out
    assert any(f"item {BAD}:" in note for note in out["notes"]), out
    assert out["alive"] == [], f"workers left alive: {out}"
    assert out["children_left"] == 0, out


def test_leaving_the_context_early_leaves_no_worker():
    with ps.WorkerMap(square, list(range(50)), workers=2) as running:
        assert running is not None
    assert no_children()


def test_the_caller_works_while_the_workers_run_and_collects_after():
    def slow(i):
        time.sleep(0.2)
        return i + 1

    with ps.WorkerMap(slow, list(range(6)), workers=2, limit=120) as running:
        mine = [i * 10 for i in range(3)]  # the caller's own work, while the workers run
        got = running.get()
    assert (mine, got) == ([0, 10, 20], [1, 2, 3, 4, 5, 6])
    assert no_children()


# (4) the cap is honoured

TIMED = """
def fn(i):
    t0 = time.time()
    time.sleep(0.05)
    return [os.getpid(), t0, time.time()]
def concurrent(rows):
    pids = {{r[0] for r in rows}}
    best = 0
    for _, t0, _ in rows:
        best = max(best, len({{r[0] for r in rows if r[1] <= t0 < r[2]}}))
    return {{"seen": len(pids), "at_once": best}}
rows = ps.map_in_workers(fn, list(range(24)), workers={workers}, recycle={recycle}, limit=100)
print(json.dumps(concurrent(rows)))
"""


@pytest.mark.parametrize(
    ("cap_value", "asked", "at_once"),
    [("2", "None", 2), ("2", "8", 2), ("1", "None", 1), ("3", "2", 2)],
)
def test_no_more_workers_than_the_cap_exist_at_once(tmp_path, cap_value, asked, at_once):
    out = child(TIMED.format(workers=asked, recycle="None"), tmp_path, workers=cap_value)
    assert out["seen"] == at_once, out  # no recycling: the pids seen are the workers there were
    assert out["at_once"] == at_once, out


def test_recycled_workers_are_replaced_one_for_one(tmp_path):
    out = child(TIMED.format(workers="None", recycle=2), tmp_path, workers="2")
    assert out["at_once"] <= 2, out
    assert out["seen"] > 2, "24 items at 2 tasks per worker: workers were replaced"
