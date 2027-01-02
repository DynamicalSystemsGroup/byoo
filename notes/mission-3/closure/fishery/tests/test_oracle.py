"""WP36-E3a: the oracle's execute job with its bound (C-B2); each test names its clause.

One run of the cached CometBFT v0.38.17 on 127.0.0.1, the node started and stopped by its own PID
(WP33's ``compare.started``), then a replay of its stored blocks by a fresh application. The tests of
assembly need no node (the ACE, ``WP36-decisions.md``, 18:04).
"""

import inspect
import json
import subprocess
import sys
import threading
import time
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import oracle as o
import pytest

CANNOT, MALFORMED, FAILED = "cannot be determined", "malformed measure output", "code failure"


@pytest.fixture(scope="module")
def run():
    return o.played()


def readings(rows):
    return [r[0][4] for r in rows]


def test_c_b2_1_one_row_per_state_in_its_order_through_the_node(run):
    lines, status, _, rows = run
    assert status == 0 and lines[-5] == f"{len(o.STEPS)} calls, 0 differ", "\n".join(lines)
    assert readings(rows)[1:4] == ["4,0", "4,0; 7.6,8", "4,0; 7.6,8; 8.6,13"]
    assert [r[0][:3] for r in rows[1:4]] == [["admitted", [], "applied"]] * 3


def test_c_b2_2_a_plain_callable_drops_in():
    assert not {"names", "version"} & set(dir(o.project))
    assert o.face().oracle is o.project and o.face().bound == o.DECLARED


class Unread:
    """An engine whose report of its names raises."""

    names = property(lambda self: 1 / 0)

    def __call__(self, batch):
        return [(0.0, 0.0)] * len(batch)


class Lying(list):
    """An output that says it is one row long."""

    def __len__(self):
        return 1


class Hidden:
    """An engine whose name, signature and form cannot be read."""

    __signature__ = property(lambda self: 1 / 0)

    def __getattr__(self, name):
        raise RuntimeError(name)

    def __repr__(self):
        raise RuntimeError("no form")

    def __call__(self, batch):
        return [(0.0, 0.0)] * len(batch)


Unnamed = type("Unnamed", (type,), {"__name__": property(lambda c: 1 / 0)})


class Nameless(Hidden, metaclass=Unnamed):
    """An engine whose type's name cannot be read through its metaclass either."""


class Sly(str):
    """A name that is its own slice and its own text, and whose form cannot be shown."""

    def __str__(self):
        return self

    def __getitem__(self, i):
        return self

    def __repr__(self):
        raise RuntimeError("no form")


class Fault(Exception, metaclass=Unnamed):
    """An engine's fault whose type's name cannot be read."""


class Vast(Exception, metaclass=type("Vast", (type,), {"__name__": Sly("v" * 2**20)})):
    """An engine's fault whose type's name is a megabyte long."""


class Ge(float):
    """A measure that says it is not negative."""

    def __ge__(self, other):
        return True


class Seven(float):
    """A measure that reads as 7 when made a float."""

    def __float__(self):
        return 7.0


class Row(list):
    """A row, or an output, that says it holds two items."""

    def __len__(self):
        return 2


class Unreadable(Row):
    """A row, or an output, whose items raise when read."""

    def __iter__(self):
        raise RuntimeError("no items")


Says = type("Says", (type,), {"__eq__": lambda c, o: True, "__hash__": type.__hash__})
Denies = type("Denies", (type,), {"__eq__": lambda c, o: 1 / 0, "__hash__": type.__hash__})
"""Metaclasses whose classes say they equal any type they are compared with, or raise when compared."""


KINDS = {81: (type("F", (float,), {})(1.0), 0.0), 82: (type("I", (int,), {})(1), 0.0)}
KINDS |= {
    83: (Decimal(1), 0.0),
    84: type("L", (list,), {})([0.0, 0.0]),
    85: type("T", (tuple,), {})((0.0, 0.0)),
    87: (Says("S", (), {"__float__": lambda x: 1.0})(), 0.0),
    90: Denies("D", (list,), {})([0.0, 0.0]),
}
"""Each kind the plain-type rule excludes, otherwise well formed: a float, an int, a list and a tuple
subclass, a Decimal, a measure that says it is a float and a row that raises when compared."""
SHOWN = ["a float subclass", "an int subclass", "Decimal", "a list subclass", "a tuple subclass"]
SHOWN += ["says", "denies"]


DIFFER = "reported names that differ from the declaration"


@pytest.mark.parametrize(
    ("oracle", "kind"),
    [
        (type("Five", (Unread,), {"names": 5})(), DIFFER),
        (Unread(), DIFFER),
        pytest.param(Hidden(), DIFFER, id="hidden"),
        pytest.param(Nameless(), DIFFER, id="nameless"),
        pytest.param(type("Named", (Unread,), {"__name__": Sly("e")})(), DIFFER, id="sly"),
        (42, "no call"),
        (lambda: [(0.0, 0.0)], "a signature that does not take a batch"),
    ],
)
def test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle(oracle, kind):
    with pytest.raises(o.Refused) as found:
        o.assemble(oracle)
    assert found.value.kind == kind and "depletion" in str(found.value)


def test_c_b2_3_assembly_checks_without_calling_the_oracle():
    """His ruling of 19:30 (oracle sweep #4): the call, signature, names, version and bound are
    checked, and the engine is never called; a wrong shape is C-B2.4's, on every real call."""
    calls = []
    assert o.assemble(lambda batch: calls.append(batch)).bound == o.CUSTODIAN and calls == []


def test_c_b2_3_reported_names_or_version_that_differ_are_refused():
    def told(batch):
        return [(0.0, 0.0)] * len(batch)

    told.names, told.version = o.METRICS, o.d.VECTOR_VERSION
    assert o.assemble(told).oracle is told  # a conforming report assembles
    told.names = ("depletion", "overcatch")
    with pytest.raises(o.Refused, match="reported names"):
        o.assemble(told)
    told.names, told.version = o.METRICS, "2"
    with pytest.raises(o.Refused, match="reported version"):
        o.assemble(told)


def test_c_b2_4_malformed_output_refused_on_every_call_through_the_node(run):
    _, _, _, rows = run
    assert readings(rows)[4] == "; ".join([MALFORMED] * 4)  # NaN, negative, one too many, too few
    assert readings(rows)[5] == f"{MALFORMED}; {MALFORMED}"  # a row short: the whole call


@pytest.mark.parametrize(
    "out",
    [None, {"raised": "x"}, [(0.0, 0.0)] * 2_500_000, [("x" * 2**20, 0.0)], [(True, 0.0)]]
    + [[(10**4000, 0.0)], Lying([(0.0, 0.0)] * 2_500_000)],
    ids=["none", "a fault's form", "2.5M rows", "a 1 MB string", "a bool", "a long int", "lying"],
)
def test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed(out):
    """The proposer's record of an engine's output is never its raw output (the 09:55 rule): a block
    holds at most the batch's shape, and the resolution reads it as malformed measure output."""
    app = SimpleNamespace(oracle=o.Bounded(lambda batch: out, o.DECLARED), current="t")
    app.answers = {"t": o.OracleApp._ask(app, {"params": {"levels": "30"}})}
    assert len(json.dumps(app.answers["t"])) < 100
    scoped = SimpleNamespace(items=(None,))
    assert all(isinstance(r, o.ex.Malformed) for r in o.OracleApp._hook(app, scoped))
    assert all(isinstance(r, o.ex.Malformed) for r in o.checked(1, out))  # and the base alike


@pytest.mark.parametrize(
    ("out", "reads"),
    [
        ([(Ge(-1.0), 0.0)], None),
        ([(Seven(1.0), 0.0)], None),
        ([Row([0.0] * 3)], None),
        ([Row([0.0])], None),
        ([Row([0.0] * 2_500_000)], None),
        ([Unreadable()], None),
        (Unreadable([(0.0, 0.0)]), None),
        *(([r], None) for r in KINDS.values()),
        (KINDS[84].__class__([(0.0, 0.0)]), None),
    ],
    ids=[
        "says not negative",
        "subclass",
        "3 as 2",
        "1 as 2",
        "2.5M as 2",
        "a row",
        "output",
        *SHOWN,
        "a list subclass output",
    ],
)
def test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike(out, reads):
    """The 09:55 rule: a measure read once, as a float, and a row or output read at most one item
    past its shape, the same on the base as in the block; what cannot be read is malformed."""
    app = SimpleNamespace(oracle=o.Bounded(lambda batch: out, o.DECLARED), current="t")
    app.answers = {"t": json.loads(json.dumps(o.OracleApp._ask(app, {"params": {"levels": "30"}})))}
    assert len(json.dumps(app.answers["t"])) < 100
    one = SimpleNamespace(items=(SimpleNamespace(now={}),))
    node, base = o.OracleApp._hook(app, one), o.hooked(app.oracle)(one)
    assert app.oracle.asked[1] == 2  # one reader: the proposer and the base's hook both through it
    assert [r if isinstance(r, tuple) else None for r in (*node, *base)] == [reads, reads]


Sluggish = type("Sluggish", (type,), {"__name__": property(lambda c: time.sleep(1))})


class Slowly(Exception, metaclass=Sluggish):
    """An engine's fault whose type's name takes a second to read through its metaclass."""


@pytest.mark.parametrize(
    "fault", [Fault(), Vast(), Slowly()], ids=["unnamed", "a 1 MB name", "slow"]
)
def test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block(fault):
    def engine(batch):
        raise fault

    start, app = time.monotonic(), SimpleNamespace(oracle=o.assemble(engine), current="t")
    app.answers = {"t": json.loads(json.dumps(o.OracleApp._ask(app, {"params": {"levels": "30"}})))}
    assert len(json.dumps(app.answers["t"])) < 100
    one = SimpleNamespace(items=(SimpleNamespace(now={}),))
    base = o.ex.supplied(o.hooked(app.oracle), one)  # the base's boundary on its hook
    node = o.ex.supplied(o.OracleApp._hook, app, one)
    assert o.ex.unmeasured(node) == o.ex.unmeasured(base) == FAILED
    assert time.monotonic() - start < 2 * o.DECLARED  # no engine code read past the bound


ADVERSE = {
    89: (Seven(1.0), 0.0),
    99: (Ge(-1.0), 0.0),
    88: Row([0.0] * 3),
    86: Unreadable(),
    **KINDS,
}


def test_c_b2_4_adversarial_rows_read_alike_through_the_node(monkeypatch):
    """Planted adversarial rows through the node beside the base: 0 differ, and no crash."""
    monkeypatch.setattr(o, "PLANTED", {**o.PLANTED, **ADVERSE})
    given = ("89", "99", "88", "86", *map(str, KINDS))
    lines, status, _, rows = o.played([o.STEPS[0], *map(o._p, given), o.STEPS[-1]])
    assert status == 0 and f"{len(given) + 2} calls, 0 differ" in lines, "\n".join(lines)
    assert readings(rows)[1:-1] == [MALFORMED] * len(given)


def test_c_b2_5_three_types_told_apart_on_one_oracle_through_the_node(run):
    _, _, _, rows = run
    assert readings(rows)[1] == "4,0" and readings(rows)[4].startswith(MALFORMED)
    assert readings(rows)[6:9] == [FAILED, CANNOT, CANNOT]  # a fault; at the bound, twice


def test_c_b2_6_the_game_s_shorter_bound_through_the_node_and_no_stall(run):
    """Level 96 answers within the custodian's bound but after the game's: cannot be determined, its
    late answer held for no one; 97 never answers, and the harvest after it resolves."""
    lines, _, _, rows = run
    time.sleep(o.LATE)
    assert o.DECLARED < o.LATE < o.CUSTODIAN and readings(rows)[7:9] == [CANNOT, CANNOT]
    assert o.face().late and all(type(a) is tuple for a in o.face().late)  # read rows, not faults
    assert rows[9][0][:3] == ["admitted", [], "applied"]
    assert lines[-2:] == [
        "  the oracle asked in the replay: 0 times",
        "  results, app hash, node running: same, same, same",
    ]


@pytest.mark.parametrize(
    ("bound", "shown"),
    [
        (2.0, "2"),
        ("0.3", "'0.3'"),
        (True, "True"),
        pytest.param(10**400, "1000", id="a long int"),
        pytest.param(Hidden(), "<Hidden", id="hidden"),
        pytest.param(Nameless(), "a Nameless", id="nameless"),
    ],
)
def test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly(bound, shown):
    with pytest.raises(o.Refused, match=f"a bound of {shown}") as found:
        o.assemble(o.project, declared=bound)
    assert found.value.oracle == "project"
    assert o.assemble(o.project).bound == o.CUSTODIAN  # none declared: the custodian's


def test_c_b2_7_the_oracle_sees_only_its_batch_through_the_node(run):
    assert list(inspect.signature(o.project).parameters) == ["batch"]
    assert o.SEEN and all(set(s) == {"stock"} for batch in o.SEEN for s in batch)


def test_c_b2_8_an_answer_moves_nothing_through_the_node(run):
    """No answer is written as a reading or an observation: after eight projections, four of them of
    other stock levels, the harvest reads the stock the season opened on."""
    _, _, _, rows = run
    assert rows[9][0][4] == rows[0][0][4] == 40.0


class Slow(float):
    """A measure that takes a second to read as a float."""

    def __float__(self):
        time.sleep(1)
        return 1.0


# a measure whose release takes a second
Kept = type("Kept", (), {"__del__": lambda x: time.sleep(1)})


@pytest.mark.parametrize("make", [lambda: Slow(1.0), Kept], ids=["read", "released"])
def test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound(make):
    app = SimpleNamespace(oracle=o.Bounded(lambda batch: [(make(), 0.0)], o.DECLARED))
    start = time.monotonic()
    assert o.OracleApp._ask(app, {"params": {"levels": "30"}}) == ["no row"]
    assert time.monotonic() - start < 2 * o.DECLARED


class Leaves(BaseException):
    """An engine's fault outside ``Exception``."""


def writes(batch):
    batch[0]["kept"] = Kept()  # left in its batch, slow to release
    return [(1.0, 0.0)]


def leaves(batch):
    batch[0]["kept"] = Kept()
    raise Leaves


@pytest.mark.parametrize("engine", [writes, leaves], ids=["writes", "leaves"])
def test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it(engine):
    """The engine sees its own copy of the batch: what it writes there is neither read nor released
    by the base or the block, and a fault of any class is a code failure on both sides alike."""
    start, app = (
        time.monotonic(),
        SimpleNamespace(oracle=o.Bounded(engine, o.DECLARED), current="t"),
    )
    app.answers = {"t": o.OracleApp._ask(app, {"params": {"levels": "30"}})}
    one = SimpleNamespace(items=(SimpleNamespace(now={"stock": 30.0}),))
    node = o.ex.supplied(o.OracleApp._hook, app, one)
    base = o.ex.supplied(o.hooked(app.oracle), one)
    assert one.items[0].now == {"stock": 30.0}
    del one
    assert time.monotonic() - start < 2 * o.DECLARED  # nothing of the engine's released here
    reads = ((1.0, 0.0),) if engine is writes else FAILED
    assert [o.ex.unmeasured(x) or x for x in (node, base)] == [reads, reads]


RELEASED = []


class Noted:
    """An engine's measure, or its fault, that notes the thread it is released in."""

    def __del__(self):
        RELEASED.append(threading.current_thread().name)


class Dropped(Noted, Exception): ...


def returns(batch):
    return [(Noted(), 0.0)]


def drops(batch):
    raise Dropped


@pytest.mark.parametrize("engine", [returns, drops], ids=["returned", "raised"])
def test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread(engine):
    """Nothing of a returned call is kept (the rig's memory stays flat) or released by its caller."""
    bounded, end = o.Bounded(engine, o.DECLARED), time.monotonic() + 10
    RELEASED.clear()
    for _ in range(200):
        o.ex.supplied(bounded, ({"stock": 30.0},))
    while len(RELEASED) < 200 and time.monotonic() < end:
        time.sleep(0.01)
    assert RELEASED == ["releaser"] * 200


EXIT = """import sys, threading
sys.path.insert(0, sys.argv[1])
import oracle as o
printed = threading.Event()
class Stuck:
    def __del__(self):
        print(threading.current_thread().name, flush=True)
        printed.set()
        threading.Event().wait()
for _ in range(2):
    o.Bounded(lambda batch: [(Stuck(), 0.0)], o.DECLARED)(({"stock": 30.0},))
printed.wait(5)
"""
"""A rig whose engine's finalizer never returns: the first stalls the releaser once it has printed, the
second stays queued at the exit."""


def test_c_b2_6_what_is_still_queued_at_the_rig_s_exit_is_dropped_with_it():
    """At the rig's exit no queued engine object is released on MainThread, and the exit is not held."""
    argv = [sys.executable, "-c", EXIT, str(Path(o.__file__).parent)]
    run = subprocess.run(argv, capture_output=True, check=True, text=True, timeout=10)
    assert "MainThread" not in run.stdout


def test_a_faulty_block_s_flat_outside_change_is_given_code_1_not_raised_on():
    """C5's ``_decode`` gives a transaction of no form ``(None, None)``: code 1 (WP36-K5 round B)."""
    app, tx = o.OracleApp(o.GAME, None, True, o.c5.Refuses()), b'{"outside": {"stock": 12.0}}'
    (done,) = app.finalize_block(o.c5.abci.RequestFinalizeBlock(txs=[tx])).tx_results
    assert done.code == 1
