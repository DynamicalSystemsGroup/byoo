"""The version of a state is written without running a method of any value it holds (`state_version`).

The version is a hash of the stage and the records written as JSON. A value JSON cannot hold used to be written by
its own `repr`: a record that held an object whose `repr` raises made the step raise, and one whose `repr` is a
million characters was written out whole. The state is plain data by this port's convention, yet the port takes
whatever the author puts in it (its seed, or what an operation writes), so every entry that asks for the version
is driven here with such values: the port, a trial and a landing of the step, a landing that writes one and the
trial after it. The value is written as its kind and identity; the standard kinds that hold their content
(bytes, a number, a set of plain members, a date) are written as before; the version of ordinary records is the
same text as ever (pinned below: fixed records and a seeded set, their expected values made by the code before
the change).
"""

from __future__ import annotations

import hashlib
import random
from datetime import UTC, date, datetime, timedelta, tzinfo
from decimal import Decimal

import pytest
from step_kit import make, req
from step_kit import put as put_request
from support import sizes

from byoo.process import Refusal, RefusalKind
from byoo.shown import TEXT_BOUND
from byoo.step import InMemoryTrialPort, Landing, Trial
from byoo.step.state import state_version

CALLS: list[str] = []


class Raising:
    def __repr__(self):
        CALLS.append("repr")
        raise RuntimeError("the repr of a value ran")


class Million:
    def __repr__(self):
        CALLS.append("repr")
        return "x" * sizes.FAR_OVER_TEXT


VALUES = {"a repr that raises": Raising, "a repr of a million characters": Million}
PLACES = {
    "a field": lambda v: {"note": v()},
    "the status": lambda v: {"status": v()},
    "a list": lambda v: {"note": [1, v()]},
    "a mapping in a list": lambda v: {"note": [{"deep": {"k": v()}}]},
    "a tuple": lambda v: {"note": (v(),)},
    "a set": lambda v: {"note": {v()}},
}
ENTRIES = ("trial", "land")


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def seeded(extra):
    """A shelf holding one book with `extra` fields, held as it is (no JSON round trip)."""
    book = {"type": "book", "title": "A title", "colour": "red", **extra}
    return InMemoryTrialPort(stage="", records={"b1": book})


def one_line(text):
    return isinstance(text, str) and len(text) <= TEXT_BOUND and "\n" not in text


# ---- the entries that ask for the version


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
def test_the_port_writes_a_version_of_a_state_that_holds_such_a_value(place, value):
    got = caught(seeded(place(value)).version)
    assert isinstance(got, str) and len(got) == 64, repr(got)[:100]
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_the_port_writes_a_version_of_a_stage_that_is_such_a_value(value):
    got = caught(InMemoryTrialPort(stage=value(), records={}).version)
    assert isinstance(got, str) and len(got) == 64, repr(got)[:100]
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("entry", ENTRIES)
@pytest.mark.parametrize(
    "place",
    [p for k, p in PLACES.items() if k != "the status"],
    ids=[k for k in PLACES if k != "the status"],
)
def test_the_step_answers_over_a_state_that_holds_such_a_value(place, entry, value):
    step, _ = make(port=seeded(place(value)))
    got = caught(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("entry", ENTRIES)
def test_the_step_refuses_a_status_that_is_such_a_value_and_runs_nothing_of_it(entry, value):
    step, _ = make(port=seeded({"status": value()}))
    got = caught(getattr(step, entry), req("drop", record="b1"))
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert all(one_line(p) for p in (got.found, got.where, got.required))
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_a_landing_that_writes_such_a_value_is_followed_by_a_trial_and_a_landing(value):
    def write(copy, params):
        copy.records["b2"] = {"type": "book", "title": "T", "colour": "c", "note": value()}

    step, port = make()
    step.operations["put"] = write
    first = caught(step.land, put_request({}))
    assert isinstance(first, Refusal), repr(first)[:200]
    assert first.kind is RefusalKind.DECLARATION_UNMET
    del CALLS[:]
    assert isinstance(caught(step.trial, req("look")), Trial | Refusal)
    assert isinstance(caught(step.land, req("drop", record="b1")), Landing)
    assert caught(port.version).__class__ is str
    assert CALLS == []


class Meta(type):
    """A kind whose own methods record that they ran: the version tells kinds by identity and asks none of them."""

    def __eq__(cls, other):
        CALLS.append("metaclass eq")
        return False

    def __hash__(cls):
        CALLS.append("metaclass hash")
        return 1

    def __repr__(cls):
        CALLS.append("metaclass repr")
        return "meta"


def test_the_version_of_a_value_of_a_kind_with_methods_of_its_own_runs_none_of_them():
    class Kind(metaclass=Meta):
        pass

    got = caught(state_version, "", {"a": {"v": Kind(), "w": {Kind()}, "x": [Kind(), 1]}})
    assert isinstance(got, str) and len(got) == 64, repr(got)[:100]
    assert CALLS == []


def test_the_version_of_a_time_with_a_zone_of_the_authors_kind_runs_no_method_of_the_zone():
    class Zone(tzinfo):
        def utcoffset(self, when):
            CALLS.append("utcoffset")
            return timedelta(0)

        def __repr__(self):
            CALLS.append("repr")
            return "zone"

    moment = datetime(2026, 12, 23, 7, 5, tzinfo=Zone())
    got = caught(state_version, "", {"a": {"v": moment, "w": moment.timetz()}})
    assert isinstance(got, str) and len(got) == 64, repr(got)[:100]
    assert CALLS == []


# ---- the version of ordinary records is the text it always was


def _plain(rng, depth=0):
    kinds = ["str", "int", "float", "bool", "none"] + (["list", "dict"] if depth < 3 else [])
    kind = rng.choice(kinds)
    if kind == "str":
        return rng.choice(["", "a", "b c", "é", "日本", "x" * rng.randrange(40), 'q"uo\\te', "\n"])
    if kind == "int":
        return rng.randrange(-(10**12), 10**12)
    if kind == "float":
        return rng.choice([0.0, -1.5, 1e300, rng.random() * 100])
    if kind == "bool":
        return rng.random() < 0.5
    if kind == "none":
        return None
    if kind == "list":
        return [_plain(rng, depth + 1) for _ in range(rng.randrange(4))]
    return {f"k{rng.randrange(9)}": _plain(rng, depth + 1) for _ in range(rng.randrange(4))}


def seeded_states(seed=18, n=60):
    rng = random.Random(seed)
    states = []
    for _ in range(n):
        records = {}
        for i in range(rng.randrange(1, 5)):
            body = _plain(rng, 2)
            records[f"r{i}"] = {"type": "book", "status": "open", "v": body}
        states.append((rng.choice(["", "draft", "review"]), records))
    return states


def combined(states):
    h = hashlib.sha256()
    for stage, records in states:
        h.update(state_version(stage, records).encode())
    return h.hexdigest()


FIXED = {
    "empty": ("", {}),
    "one book": ("", {"b1": {"type": "book", "title": "One", "colour": "red"}}),
    "a stage": ("review", {"b1": {"type": "book", "status": "open", "n": [1, 2.5, None, True]}}),
    "unicode": ("", {"é": {"type": "book", "title": "日本", "note": 'q"\\\n'}}),
}
LEAVES = {
    "bytes": ("", {"a": {"v": b"ab\x00"}}),
    "bytearray": ("", {"a": {"v": bytearray(b"ab")}}),
    "complex": ("", {"a": {"v": 1 + 2j}}),
    "decimal": ("", {"a": {"v": Decimal("1.50")}}),
    "ints in a set": ("", {"a": {"v": {3, 1, 2}}}),
    "a frozenset of ints": ("", {"a": {"v": frozenset({5, 7})}}),
    "a date": ("", {"a": {"v": date(2026, 12, 23)}}),
    "a naive time of day": ("", {"a": {"v": datetime(2026, 12, 23, 7, 5)}}),
    "a time in utc": ("", {"a": {"v": datetime(2026, 12, 23, 7, 5, tzinfo=UTC)}}),
    "a duration": ("", {"a": {"v": timedelta(seconds=90)}}),
}
EXPECTED_FIXED = {
    "empty": ("ca8ee45c32298f41458252c057b660b413c0ac60e47b863cb6f26afb66cdc710"),
    "one book": ("15fcd98ecacaa74ee3e6fd5c4088eabc4e893f51e305e4a26592d786b1eeece8"),
    "a stage": ("98c97097dc00d920053c6d4166c502289cce916e7b9f217f3fc7cf5b58be084f"),
    "unicode": ("3a8fb24df63899b5c210e8f631b721e03dec85c7a465cd42b551e000f9ef2bcd"),
}
EXPECTED_LEAVES = {
    "bytes": ("e6eb410680c91fc08ffe7a6d8ff14b0b23e4edcb41a2ab2fcd3bfd62fff0ccbf"),
    "bytearray": ("bcb8de44a9a9da2b8affe2734fce8d55342782f763957d0811d42c9fabd87a34"),
    "complex": ("a1b0764290b35261764ea3c7a1c1271c1978c3c155d1870946ed53fb19208137"),
    "decimal": ("5c76708908032de5d3af69622275f48d515c317ab79ccd5defdcc1f07cfcfd27"),
    "ints in a set": ("5ae602484a29752c5aadc296e057b233ba06ee6489750cc284c2026b24f97d21"),
    "a frozenset of ints": ("de5369a5b4cd0c3d83b6d2ac0445fa57f5bcffd1048d74f98f405da6fb84ba40"),
    "a date": ("9410aea9dd72ce3ef94bcba7ecd6fbd5442c44d361c5ed40c308bee668bce4e4"),
    "a naive time of day": ("bd484c9ee7ebb25baf9146c17c89d5390999e57a68b3f5cba8a860ba3cc4b145"),
    "a time in utc": ("bba035f01c48c1937826eec8ce85ed6f9a25f7afc1b2a11e728b95692e99cf5c"),
    "a duration": ("78e687ba04af96c22f36109c9b2ce117bb53f02e278112dd1d6d393561c914ad"),
}
EXPECTED_SEEDED = "c0a2bcf9a5b820ef9badc94e6b3fa4b4d0b1d9319cfdaae9ff9d4400fdf97c37"


@pytest.mark.parametrize("name", FIXED)
def test_the_version_of_ordinary_records_is_the_text_it_always_was(name):
    stage, records = FIXED[name]
    assert state_version(stage, records) == EXPECTED_FIXED[name]


@pytest.mark.parametrize("name", LEAVES)
def test_the_version_of_a_standard_kind_that_holds_its_content_is_as_it_was(name):
    stage, records = LEAVES[name]
    assert state_version(stage, records) == EXPECTED_LEAVES[name]


def test_the_version_of_sixty_seeded_ordinary_states_is_as_it_was():
    assert combined(seeded_states()) == EXPECTED_SEEDED


def test_a_state_that_holds_a_value_is_told_from_one_that_holds_another():
    one, two = Raising(), Raising()
    texts = [caught(state_version, "", {"a": {"v": v}}) for v in (one, two, one)]
    assert all(isinstance(t, str) for t in texts), texts
    assert texts[0] != texts[1]
    assert texts[0] == texts[2]
    assert CALLS == []
