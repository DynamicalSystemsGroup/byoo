"""The version of a state is written by the content of what it holds, through the base kind, and a state and its copy have one.

`state_version` is the hash of a text. The text of a state must be a function of what the state holds, read by the
base type's own operations, never of the identity of an object and never of a method an author wrote:

- a state that holds a subclass of a plain kind (a mapping, a list, a tuple, a set, a frozen set, a deque, a text, a
  number, bytes, a date, a decimal ...) has the version of the state that holds the plain value;
- a deque, a set or a frozen set (of tuples as well) was written by identity, so the port's copy of a state, which is
  a new object, had another version (the judge, which keeps its verdict by the digest, judged the state again at every
  trial), and a set was written in the order it happens to iterate, which depends on the order it was filled in;
- a mapping's keys were put in order by a method of the key (`json` sorts them), so a key that is a text subclass, a
  number subclass or an object of the author's made `Step.trial` and `Step.land` raise the author's error.

The probes of the A18b review (`keys.py`, `keys_step.py`, `keys_step2.py`, `ver_sub.py`, `sets.py`, `misc2.py`) are
the cases below, with the kinds and the places they left out.
"""

from __future__ import annotations

import copy
import datetime
import enum
import fractions
import hashlib
import ipaddress
import json
from collections import Counter, OrderedDict, defaultdict, deque
from zoneinfo import ZoneInfo

import pytest
from step_kit import make, req
from step_kit import put as put_request
from support import sizes

from byoo.process import Refusal
from byoo.step import InMemoryTrialPort, Landing, Trial
from byoo.step.state import plain_copy, state_version, version_text

CALLS: list[str] = []


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


def subclass(base):
    """A subclass of `base` whose own methods record that they ran (and raise), but whose hash is the base's."""
    ns = {
        m: loud(m)
        for m in (
            "__iter__",
            "__len__",
            "__getitem__",
            "__repr__",
            "__str__",
            "__lt__",
            "__gt__",
            "__le__",
            "__ge__",
            "__eq__",
            "__reduce_ex__",
            "__deepcopy__",
            "items",
            "keys",
            "values",
        )
    }
    ns["__hash__"] = base.__hash__ if base.__hash__ is not None else None
    return type(f"Loud{base.__name__}", (base,), ns)


class Letters(enum.StrEnum):
    RED = "red"


class Level(enum.IntEnum):
    ONE = 1


def is_version(text):
    return isinstance(text, str) and len(text) == 64 and set(text) <= set("0123456789abcdef")


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def version_of(note):
    return caught(state_version, "s", {"b1": {"type": "book", "note": note}})


# ---- a state that holds a subclass has the version of the state that holds the plain value

NOON = datetime.datetime(2026, 12, 23, 12, 0, 0, tzinfo=datetime.UTC)

SUBCLASSES = {
    "a mapping": (lambda: subclass(dict)(a=1, b=[2]), lambda: {"a": 1, "b": [2]}),
    "an ordered mapping": (
        lambda: subclass(OrderedDict)([("b", 1), ("a", 2)]),
        lambda: OrderedDict([("b", 1), ("a", 2)]),
    ),
    "a list": (lambda: subclass(list)([1, [2]]), lambda: [1, [2]]),
    "a tuple": (lambda: subclass(tuple)((1, (2,))), lambda: (1, (2,))),
    "a set of whole numbers": (lambda: subclass(set)({3, 1, 2}), lambda: {1, 2, 3}),
    "a set of tuples": (lambda: subclass(set)({(1, 2), (3, 4)}), lambda: {(1, 2), (3, 4)}),
    "a frozen set": (lambda: subclass(frozenset)({1, 2}), lambda: frozenset({1, 2})),
    "a frozen set of tuples": (
        lambda: subclass(frozenset)({(1, 2)}),
        lambda: frozenset({(1, 2)}),
    ),
    "a deque": (lambda: subclass(deque)([1, 2]), lambda: deque([1, 2])),
    "a deque with a bound": (
        lambda: subclass(deque)([1, 2], maxlen=5),
        lambda: deque([1, 2], maxlen=5),
    ),
    "a byte array": (lambda: subclass(bytearray)(b"ab"), lambda: bytearray(b"ab")),
    "a text": (lambda: subclass(str)("red"), lambda: "red"),
    "a whole number": (lambda: subclass(int)(3), lambda: 3),
    "a float": (lambda: subclass(float)(1.5), lambda: 1.5),
    "bytes": (lambda: subclass(bytes)(b"ab"), lambda: b"ab"),
    "a member of an enumeration of texts": (lambda: Letters.RED, lambda: "red"),
    "a member of an enumeration of numbers": (lambda: Level.ONE, lambda: 1),
}


def _hashable(make_value):
    try:
        hash(make_value())
    except TypeError:
        return False
    return True


PLACES = {
    "a field": lambda v: v,
    "a list member": lambda v: [1, v],
    "a tuple member": lambda v: (v, 2),
    "a mapping value": lambda v: {"k": v},
    "a deque member": lambda v: deque([v]),
    "a set member": lambda v: {v},
    "a frozen set member": lambda v: frozenset({v}),
    "a key beside a text key": lambda v: {v: 1, "z": 2},
    "a key beside a tuple key": lambda v: {v: 1, ("t",): 2},
    "a key alone": lambda v: {v: 1},
    "a part of a tuple key": lambda v: {(v, 1): 2, ("t",): 3},
    "a deep place": lambda v: {"a": [{"b": (v,)}]},
}


def combinations(table):
    out = []
    for kind, (sub, plain) in table.items():
        for place, wrap in PLACES.items():
            try:
                wrap(sub())
                wrap(plain())
            except (
                TypeError
            ):  # not hashable: a mapping or a list cannot be a key or a member of a set
                continue
            out.append(pytest.param(sub, plain, wrap, id=f"{kind} as {place}"))
    return out


@pytest.mark.parametrize(("sub", "plain", "wrap"), combinations(SUBCLASSES))
def test_the_version_of_a_state_that_holds_a_subclass_is_that_of_the_state_that_holds_the_plain_value(
    sub, plain, wrap
):
    held = (
        wrap(sub()),
        wrap(plain()),
    )  # both alive at once: an identity is never that of a value freed before
    got, want = version_of(held[0]), version_of(held[1])
    assert is_version(want), repr(want)[:100]
    assert got == want
    assert CALLS == []


# ---- a state and its copy have one version

EXACT = {
    "a deque": lambda: deque([1, "a", (2, 3)]),
    "a deque with a bound": lambda: deque([1, 2], maxlen=4),
    "an empty deque": lambda: deque(),
    "a deque of mappings": lambda: deque([{"k": [1]}, {"j": (2,)}]),
    "a deque in a deque": lambda: deque([deque([1]), deque([2], maxlen=2)]),
    "a set of tuples": lambda: {(1, 2), (3, "a"), ()},
    "a set of texts": lambda: {"a", "b", "c", "dd"},
    "a set of mixed members": lambda: {1, "a", (1, 2), 2.5, None, b"x", frozenset({3})},
    "a frozen set of tuples": lambda: frozenset({(1, 2), (3, 4)}),
    "a frozen set of frozen sets": lambda: frozenset({frozenset({1}), frozenset({2, 3})}),
    "a byte array": lambda: bytearray(b"ab\x00"),
    "a default mapping": lambda: defaultdict(list, k=[1], j=[2]),
    "an ordered mapping": lambda: OrderedDict([("b", 1), ("a", [2])]),
    "a tuple key": lambda: {("a", 1): 1, ("b",): 2},
    "a frozen set key": lambda: {frozenset({1, 2}): 1, frozenset({3}): 2},
    "a time of day": lambda: NOON,
    "a time of day of a named zone": lambda: datetime.datetime(
        2026, 12, 23, 12, tzinfo=ZoneInfo("Europe/Paris")
    ),
    "a time of the day": lambda: datetime.time(7, 5),
    "an address": lambda: ipaddress.ip_address("10.0.0.1"),
    "a tuple that holds a time of day": lambda: (1, NOON),
    "a fraction of whole numbers of 5000 digits": lambda: fractions.Fraction(
        sizes.PAST_INT_DIGITS, 3
    ),
    "a range of whole numbers of 5000 digits": lambda: range(
        sizes.PAST_INT_DIGITS, sizes.PAST_INT_DIGITS + 3
    ),
    "a set with a whole number of 5000 digits": lambda: {1, sizes.PAST_INT_DIGITS},
}


COPIES = [
    pytest.param(PLACES[n], make_value, id=f"{n}-{kind}")
    for kind, make_value in EXACT.items()
    for n in PLACES
]


@pytest.mark.parametrize(("place", "make_value"), COPIES)
def test_a_state_and_its_copy_have_one_version(place, make_value):
    try:
        note = place(make_value())
    except TypeError:
        note = {"fallback": make_value()}
    records = {"b1": {"type": "book", "note": note}}
    got = caught(state_version, "s", records)
    assert is_version(got), repr(got)[:100]
    assert caught(state_version, "s", records) == got
    assert caught(state_version, "s", plain_copy(records)) == got
    assert caught(state_version, "s", copy.deepcopy(records)) == got
    assert InMemoryTrialPort("s", records).version() == got
    assert CALLS == []


@pytest.mark.parametrize("make_value", EXACT.values(), ids=EXACT)
def test_the_version_the_port_writes_is_the_same_each_time_it_is_asked(make_value):
    port = InMemoryTrialPort(stage="s", records={"b1": {"type": "book", "note": make_value()}})
    versions = {port.version() for _ in range(3)}
    assert len(versions) == 1
    assert InMemoryTrialPort("s", port.copy().records).version() in versions


def filled(order):
    out = set()
    for member in order:
        out.add(member)
    return out


def test_a_set_has_one_version_whatever_the_order_it_was_filled_in():
    # these whole numbers share a slot in a small set, so each order puts them in another position
    forward, backward = filled((1, 9, 17, 25)), filled((25, 17, 9, 1))
    assert list(forward) != list(backward)
    assert version_of(forward) == version_of(backward)
    assert version_of(frozenset(forward)) == version_of(frozenset(backward))
    assert version_of({(1, 2), (9, 8), (17, 3)}) == version_of({(17, 3), (9, 8), (1, 2)})


def test_a_deque_is_told_from_a_list_a_set_a_byte_array_and_a_deque_of_another_order_or_bound():
    kinds = [
        deque([1, 2]),
        deque([2, 1]),
        deque([1, 2], maxlen=3),
        deque([1]),
        [1, 2],
        {1, 2},
        frozenset({1, 2}),
        bytearray(b"\x01\x02"),
    ]
    texts = [version_of(k) for k in kinds]
    assert all(is_version(t) for t in texts), [repr(t)[:60] for t in texts]
    assert len(set(texts)) == len(kinds)


def test_a_set_is_told_from_a_set_of_other_members():
    texts = [
        version_of(s) for s in ({1, 2}, {1, 3}, {"1", "2"}, {(1, 2)}, {(1, 3)}, set(), frozenset())
    ]
    assert len(set(texts)) == 7 and all(is_version(t) for t in texts)


def test_the_version_of_a_state_that_holds_a_set_of_tuples_with_a_subclass_is_stable():
    """The port's copy of such a state is a new set each time: the version it writes does not change (matrix2, A18b)."""
    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "note": {(subclass(int)(3), "a")}}}
    )
    assert port.version() == port.version()
    assert port.version() == version_of_port(port)


def version_of_port(port):
    return state_version(port.stage, port.copy().records)


# ---- a key is put in order without a method of the key

KEYS = {
    "a text subclass that compares": lambda: subclass(str)("a"),
    "a whole number subclass that compares": lambda: subclass(int)(1),
    "a float subclass that compares": lambda: subclass(float)(1.5),
    "a member of an enumeration of texts": lambda: Letters.RED,
    "a member of an enumeration of numbers": lambda: Level.ONE,
    "a tuple that holds a text subclass": lambda: (subclass(str)("a"), 1),
    "a frozen set that holds a text subclass": lambda: frozenset({subclass(str)("a")}),
}
SHAPES = {
    "two keys": lambda k: {k: 1, "zz": 2},
    "two keys of numbers": lambda k: {k: 1, 99: 2},
    "three keys": lambda k: {k: 1, "b": 2, "c": 3},
    "a key alone": lambda k: {k: 1},
    "nested": lambda k: {"x": {k: 1, "y": 2}},
    "beside a tuple key": lambda k: {k: 1, ("t",): 2, "u": 3},
}


@pytest.mark.parametrize("shape", SHAPES.values(), ids=SHAPES)
@pytest.mark.parametrize("key", KEYS.values(), ids=KEYS)
def test_a_key_that_is_a_subclass_is_put_in_order_without_running_a_method_of_it(key, shape):
    got = version_of(shape(key()))
    assert is_version(got), repr(got)[:100]
    assert CALLS == []
    assert got == version_of(plain_copy(shape(key()), None, "the state", True))


class Obj:
    """An object of an author's class, with the methods that order and compare a key."""

    def __init__(self, label="o"):
        self.label = label

    __lt__ = loud("lt")
    __gt__ = loud("gt")
    __eq__ = loud("eq")
    __repr__ = loud("repr")
    __str__ = loud("str")

    def __hash__(self):
        return id(self) >> 4


OBJECT_SHAPES = {
    "one key beside a text": lambda a, b: {a: 1, "z": 2},
    "two keys": lambda a, b: {a: 1, b: 2},
    "three keys": lambda a, b: {a: 1, b: 2, "z": 3},
    "a part of a tuple key": lambda a, b: {(a, 1): 1, (b, 2): 2},
    "a member of a set": lambda a, b: {a, b},
    "a member of a deque": lambda a, b: deque([a, b]),
    "a value": lambda a, b: {"k": a, "j": b},
}


@pytest.mark.parametrize("shape", OBJECT_SHAPES.values(), ids=OBJECT_SHAPES)
def test_an_object_of_an_authors_kind_is_written_and_put_in_order_without_a_method_of_it(shape):
    one, two = Obj(), Obj()
    state = shape(one, two)
    got = version_of(state)
    assert is_version(got), repr(got)[:100]
    assert CALLS == []
    assert version_of(shape(one, two)) == got  # the same objects: the same version
    assert version_of(shape(Obj(), Obj())) != got  # other objects: another


def seeded_port(extra):
    book = {"type": "book", "title": "A title", "colour": "red", **extra}
    return InMemoryTrialPort(stage="", records={"b1": book})


@pytest.mark.parametrize("entry", ("trial", "land"))
@pytest.mark.parametrize("shape", SHAPES.values(), ids=SHAPES)
@pytest.mark.parametrize("key", KEYS.values(), ids=KEYS)
def test_the_step_answers_over_a_state_that_holds_such_a_key(key, shape, entry):
    """Probe `keys_step.py`: the step raised the key's own error (the version is read before the port is asked)."""
    step, _ = make(port=seeded_port({"note": shape(key())}))
    got = caught(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Trial if entry == "trial" else Landing), repr(got)[:200]
    assert CALLS == []


@pytest.mark.parametrize("entry", ("trial", "land"))
@pytest.mark.parametrize("shape", OBJECT_SHAPES.values(), ids=OBJECT_SHAPES)
def test_the_step_refuses_a_state_that_holds_an_object_of_an_authors_kind_and_runs_nothing_of_it(
    shape, entry
):
    """Probe `keys_step2.py`: the step raised the object's own error, where it refuses the state."""
    step, _ = make(port=seeded_port({"note": shape(Obj(), Obj())}))
    got = caught(getattr(step, entry), req("look"))
    assert isinstance(got, Refusal), repr(got)[:200]
    assert CALLS == []


HUGE = {
    "a fraction": lambda: fractions.Fraction(sizes.PAST_INT_DIGITS, 3),
    "a range": lambda: range(sizes.PAST_INT_DIGITS, sizes.PAST_INT_DIGITS + 3),
    "a slice": lambda: slice(sizes.PAST_INT_DIGITS, None, 2),
}


@pytest.mark.parametrize("name", HUGE)
def test_two_values_of_equal_content_past_the_limit_on_digits_have_one_version(name):
    held = (HUGE[name](), HUGE["a fraction" if "fraction" in name else name]())
    one, other = version_of(held[0]), version_of(held[1])
    assert is_version(one), repr(one)[:100]
    assert one == other
    assert version_of(HUGE[name]()) != version_of("another")
    assert CALLS == []


COUNTER_PLACES = {
    "a field": lambda v: v,
    "beside a tuple key": lambda v: {"c": v, (1,): 0},
    "in a part held in two places": lambda v: {"a": [v, 1] * 600, "b": 1},
    "in a deque": lambda v: deque([v]),
    "in a set's tuple key": lambda v: {(1, 2): v, ("x",): v},
}


@pytest.mark.parametrize("place", COUNTER_PLACES.values(), ids=COUNTER_PLACES)
def test_a_counter_is_written_under_its_tag_in_every_place(place):
    """A18f: an exact Counter is written as the mapping it holds under the one key `<Counter>` (A18e wrote it as that mapping)."""
    plain = version_text(["s", {"b1": {"type": "book", "note": place({"a": 2, "b": 1})}}])
    body, tagged = '{"a": 2, "b": 1}', '{"<Counter>": {"a": 2, "b": 1}}'
    text = plain.replace(body, tagged).replace(json.dumps(body)[1:-1], json.dumps(tagged)[1:-1])
    expected = hashlib.sha256(text.encode()).hexdigest()
    one = version_of(place(Counter(a=2, b=1)))
    assert is_version(one), repr(one)[:100]
    assert one == expected
