"""The records package judges every untrusted value by its exact type and reads it through the base type's own
methods: no method of a value a caller hands in runs, and what is stored is the plain text, never the subclass.

One block each, through the real entry points of the package (`normalise_instant`, `build`, `RecordStore.append`
and `status_change`, `to_turtle`, `heads_of`, `Names`, `RecordStatusReader`, `reconcile_records`):

- the instant: a text that is no time, of a `str` subclass, is refused with its own characters read and none of its
  methods run (the interpreter builds a `ValueError` with the `repr` of the text it was given);
- the kind of a value: a value is a text, an id or a list of ids, or an instant, judged by `type`, never by
  `isinstance` (which asks the value for its `__class__`);
- a list of ids is an exact `list`, `tuple`, `set`, `frozenset` or `dict` (or a generator), read by the base type's
  own iterator; a subclass of one is refused by its kind and its own `__iter__` and `items` never run;
- a text field, an id and the ids of a list are stored as plain `str`, so that nothing later (the Turtle writer, the
  reconciliation, the port) runs a method of the subclass the caller gave;
- a kind that is no text is refused before it is looked up (its `__hash__` never runs);
- a subject that is no text names no history (its `__hash__` never runs), and is refused by the field's own check.

The hostile classes tick `TRIPWIRE` first in every method that could run; a case asserts that none did, that what was
raised is a refusal of the package, and that every text is at most `TEXT_BOUND` characters on one printable line.
For ordinary values nothing changes: `ORDINARY` pins, by digest, what a seeded set of ordinary values (texts, times,
ids, the accepted containers, a store's history with renamings) gives, as it was produced by the code before this
change.
"""

from __future__ import annotations

import collections
import hashlib
import random
import unicodedata
from datetime import UTC, datetime, timedelta, timezone

import pytest
from support.hostile import CALLS, DcGetattr, TickDict, TickList, impostor

from byoo.records import (
    KINDS,
    Declaration,
    KindSpec,
    Names,
    Record,
    RecordStatusReader,
    RecordStore,
    Refused,
    StatusRead,
    StoreError,
    heads_of,
    normalise_instant,
    reconcile_records,
    to_turtle,
)
from byoo.records import kinds as kinds_module
from byoo.records.kinds import build
from byoo.shown import TEXT_BOUND

AT = "2026-01-01T00:00:00+00:00"
ID_A = "a" * 32
ID_B = "b" * 32
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


class Tripwire:
    def __init__(self) -> None:
        self.ran: list[str] = (
            CALLS  # the one record of calls, `support.hostile`'s values write in it too
        )

    def tick(self, name: str) -> None:
        self.ran.append(name)

    def reset(self) -> None:
        self.ran.clear()


TRIPWIRE = Tripwire()


def ticking(cls: type, *names: str) -> type:
    """`cls` with each of the methods `names` counting its call and then raising."""
    for name in names:

        def method(self, *a, _name=name, **k):
            TRIPWIRE.tick(f"{cls.__name__}.{_name}")
            raise RuntimeError(f"a hostile {_name} ran")

        setattr(cls, name, method)
    return cls


class TickStr(str):
    pass


ticking(
    TickStr,
    "__str__",
    "__repr__",
    "__format__",
    "__getitem__",
    "__hash__",
    "__eq__",
    "__ne__",
    "__lt__",
    "__le__",
    "__gt__",
    "__ge__",
    "__add__",
    "__iter__",
    "__contains__",
    "strip",
)


class TickInt(int):
    pass


ticking(
    TickInt,
    "__repr__",
    "__str__",
    "__format__",
    "__index__",
    "__int__",
    "__add__",
    "__eq__",
    "__hash__",
)


# the labels of the parked property test of the base, for the values it hands a driver
HOSTILE = {  # `support.hostile`'s, but for the int subclass, this file's own (its methods raise)
    name: lambda name=name: impostor(name, "sub")
    for name in (
        "a str subclass",
        "a long str subclass",
        "an int subclass",
        "a huge int subclass",
        "a float subclass",
        "a dataclass whose __getattribute__ raises",
        "a list subclass whose iteration raises",
        "a dict subclass whose items raise",
    )
}
HOSTILE["an int subclass"] = lambda: TickInt(7)
NOT_TEXT = [k for k in HOSTILE if "str subclass" not in k]
LABELS = list(HOSTILE)


def printable_line(text: str) -> bool:
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def run(fn, *args, **kwargs):
    """What `fn` returned or raised (the test reads what was raised)."""
    try:
        return fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001
        return err


def texts_of(got) -> list[str]:
    if not issubclass(type(got), Exception):
        return []
    if isinstance(got, Refused):
        return [got.found, got.where, got.required, str(got), *([got.cause] if got.cause else [])]
    if isinstance(got, Exception):
        return [str(got.args[0]) if isinstance(got, KeyError) and got.args else str(got)]
    return []


REFUSALS = (Refused, StoreError)


def held(label: str, outcomes: dict[str, object], *, allow: tuple[type, ...] = REFUSALS) -> None:
    """Nothing of the hostile value ran; every exception is a refusal of the package; every text is bounded."""
    assert not TRIPWIRE.ran, (label, TRIPWIRE.ran[:5])
    for site, got in outcomes.items():
        if issubclass(
            type(got), Exception
        ):  # by type: a returned value may be the hostile one itself
            assert isinstance(got, allow), (label, site, type(got).__name__, str(got)[:120])
        for text in texts_of(got):
            assert isinstance(text, str), (label, site)
            assert len(text) <= TEXT_BOUND, (label, site, len(text))
            assert printable_line(text), (label, site, text[:80])


@pytest.fixture(autouse=True)
def _reset():
    TRIPWIRE.reset()
    yield
    TRIPWIRE.reset()


@pytest.fixture
def store(tmp_path):
    return RecordStore(tmp_path / "records", None, actor=lambda: "alice")


def waiver(**over):
    fields = {"constraint": "c", "subject": "s", "justification": "j", "at": AT}
    return {**fields, **over}


def change(**over):
    fields = {"at": AT, "subject": "s", "to": "t"}
    return {**fields, **over}


def is_exactly_str(value) -> bool:
    return type(value) is str


# ---- R1: the instant -------------------------------------------------------------------------------------


# each entry is tried with one impostor of each kind; every one is tried at the rule every entry asks (`_is_text`,
# `_id_items`). The entries that read a name of a history (`heads_of`, `Names`, the status reader) and the Turtle
# writer's test of a value have exact tests of their own and keep their every impostor.
@pytest.mark.parametrize("label", ["a str subclass"])
def test_an_instant_that_is_a_str_subclass_and_no_time_is_refused_and_none_of_its_methods_runs(
    label, store
):
    v = HOSTILE[label]()
    got = {
        "normalise_instant": run(normalise_instant, v),
        "build at": run(build, KINDS, "Waiver", waiver(at=v)),
        "build expires": run(build, KINDS, "Waiver", waiver(expires=v)),
        "append at": run(store.append, "Waiver", **waiver(at=v)),
        "status_change at": run(store.status_change, "s", "t", at=v),
    }
    held(label, got)
    for site, outcome in got.items():
        assert isinstance(outcome, Refused), (site, type(outcome).__name__)


def test_an_instant_that_is_a_str_subclass_and_a_time_is_read_as_its_own_characters(store):
    v = TickStr("2026-03-04T05:06:07+02:00")
    expected = "2026-03-04T03:06:07+00:00"
    got = run(normalise_instant, v)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert got == expected and is_exactly_str(got)
    record = run(store.append, "Waiver", **waiver(at=v))
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(record, Record) and record["at"] == expected


# ---- R3: judged by type, never by isinstance --------------------------------------------------------------


def test_a_value_whose_attributes_raise_is_refused_at_every_kind_of_field_and_none_of_it_runs(
    store,
):
    v = DcGetattr()
    got = {
        "normalise_instant": run(normalise_instant, v),
        "text": run(build, KINDS, "Waiver", waiver(constraint=v)),
        "text choices": run(build, KINDS, "Renaming", {"at": AT, "from": "a", "to": "b", "how": v}),
        "id": run(build, KINDS, "Participation", {"at": AT, "who": "w", "role": "r", "signoff": v}),
        "ids": run(build, KINDS, "StatusChange", change(after=v)),
        "ids member": run(build, KINDS, "StatusChange", change(after=[v])),
        "instant": run(build, KINDS, "Waiver", waiver(at=v)),
        "append": run(store.append, "Waiver", **waiver(subject=v)),
        "status_change": run(store.status_change, v, "t"),
    }
    held("a dataclass whose __getattribute__ raises", got)
    for site, outcome in got.items():
        assert isinstance(outcome, Refused), (site, type(outcome).__name__)


def test_a_record_compared_with_a_value_whose_attributes_raise_runs_none_of_them():
    record = Record("Waiver", {"at": AT})
    same = run(lambda: record == DcGetattr())
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert same is False, repr(same)


# ---- R4: a list of ids is an exact container, read by its own base type --------------------------------


CONTAINERS = {  # `support.hostile`'s, each holding one id
    name: lambda name=name: impostor(name, ID_A)
    for name in (
        "a list subclass",
        "a tuple subclass",
        "a set subclass",
        "a frozenset subclass",
        "a dict subclass",
    )
}


@pytest.mark.parametrize("kind", ["a dict subclass"])
def test_a_subclass_of_a_container_is_refused_as_a_list_of_ids_by_its_kind_and_none_of_it_runs(
    kind, store
):
    v = CONTAINERS[kind]()
    got = {
        "build": run(build, KINDS, "StatusChange", change(after=v)),
        "append": run(store.append, "StatusChange", **change(after=v)),
    }
    held(kind, got)
    for site, outcome in got.items():
        assert isinstance(outcome, Refused), (site, type(outcome).__name__)
        assert outcome.required == "a list of record ids", outcome.required


@pytest.mark.parametrize("label", ["a dict subclass whose items raise"])
def test_a_hostile_list_or_dict_subclass_is_refused_and_none_of_it_runs(label):
    v = HOSTILE[label]()
    got = {"build": run(build, KINDS, "StatusChange", change(after=v))}
    held(label, got)
    assert isinstance(got["build"], Refused)


def test_the_ids_in_a_list_that_are_str_subclasses_are_stored_as_plain_texts_in_order():
    ids = [TickStr(ID_B), TickStr(ID_A), TickStr(ID_B)]
    got = run(build, KINDS, "StatusChange", change(after=ids))
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got, Record), repr(type(got))
    assert got["after"] == (ID_A, ID_B)
    assert all(is_exactly_str(i) for i in got["after"])


# ---- R4 (round 2): the exact standard collections are lists of ids too ------------------------------------


class TickDeque(collections.deque):
    pass


ticking(TickDeque, "__iter__", "__len__", "__getitem__", "__contains__")


class LyingDict(dict):
    """A dict whose own iteration raises: the stock view of it iterates the table, not the dict's methods."""


ticking(LyingDict, "__iter__", "__len__")


class AuthorView:
    """An iterable of an author, handed in as the keys of a dict (it is none of the standard kinds)."""

    def __iter__(self):
        TRIPWIRE.tick("AuthorView.__iter__")
        raise RuntimeError("iter")


def after_of(raw):
    got = run(build, KINDS, "StatusChange", change(after=raw))
    assert isinstance(got, Record), repr(got)[:200]
    return got.get("after")


STANDARD = {  # `support.hostile`'s, built from the ids
    name: lambda ids, name=name: impostor(name, ids)
    for name in ("a deque", "a deque with a maxlen", "the keys of a dict", "the values of a dict")
}


@pytest.mark.parametrize("kind", STANDARD)
def test_an_exact_deque_or_dict_view_of_ids_is_a_list_of_ids_as_a_list_of_them_is(kind):
    ids = [ID_B, ID_A, ID_B]
    assert after_of(STANDARD[kind](ids)) == after_of(ids) == (ID_A, ID_B)
    assert not TRIPWIRE.ran


@pytest.mark.parametrize("kind", ["a deque"])
def test_an_exact_deque_or_dict_view_with_a_bad_id_is_refused_as_that_bad_id_is_in_a_list(kind):
    ids = [ID_A, "not an id", 5]
    want = run(build, KINDS, "StatusChange", change(after=ids))
    got = run(build, KINDS, "StatusChange", change(after=STANDARD[kind](ids)))
    assert isinstance(want, Refused) and isinstance(got, Refused), (want, got)
    assert (got.found, got.where, got.required) == (want.found, want.where, want.required)
    assert got.required == "record ids (32 hex digits)"


def test_a_deque_subclass_is_refused_by_its_kind_and_none_of_it_runs():
    got = run(build, KINDS, "StatusChange", change(after=TickDeque([ID_A])))
    held("a deque subclass", {"build": got})
    assert isinstance(got, Refused) and got.required == "a list of record ids"


def test_the_stock_view_of_a_dict_subclass_is_read_by_the_views_own_iterator_and_none_of_it_runs():
    view = LyingDict({ID_A: 1, ID_B: 2}).keys()
    assert after_of(view) == (ID_A, ID_B)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]


def test_a_view_that_an_author_made_is_refused_by_its_kind_and_none_of_it_runs():
    class AuthorDict(dict):
        def keys(self):
            return AuthorView()

    got = run(build, KINDS, "StatusChange", change(after=AuthorDict({ID_A: 1}).keys()))
    held("an author's view", {"build": got})
    assert isinstance(got, Refused) and got.required == "a list of record ids"


def test_the_items_of_a_dict_are_pairs_and_no_list_of_ids():
    got = run(build, KINDS, "StatusChange", change(after={ID_A: 1}.items()))
    assert isinstance(got, Refused), repr(got)[:200]
    assert got.required == "a list of record ids", got.required
    assert not TRIPWIRE.ran


def test_a_huge_deque_of_ids_is_read_once_and_gives_the_ids_sorted():
    ids = [f"{i:032x}" for i in range(10**6)]
    got = after_of(collections.deque(ids))
    assert got == tuple(ids)


NOT_IDS = {  # a value whose members are no ids, and the first of them, as the refusal shows it
    "bytes": (b"abc", "97"),
    "bytearray": (bytearray(b"ab"), "97"),
    "range": (range(3), "0"),
    "range of two digits": (range(5, 15), "10"),
}


@pytest.mark.parametrize(
    ("raw", "found"), [NOT_IDS["range of two digits"]], ids=["range of two digits"]
)
def test_bytes_and_a_range_are_refused_as_ids_that_are_no_ids_as_they_were(raw, found):
    got = run(build, KINDS, "StatusChange", change(after=raw))
    assert isinstance(got, Refused), repr(got)[:200]
    assert (got.found, got.where, got.required) == (
        found,
        "StatusChange field `after`",
        "record ids (32 hex digits)",
    )


@pytest.mark.parametrize("raw", [b"", bytearray(), range(0)], ids=["bytes", "bytearray", "range"])
def test_an_empty_bytes_or_range_is_no_ids_as_it_was(raw):
    got = run(build, KINDS, "StatusChange", change(after=raw))
    assert isinstance(got, Record) and "after" not in got.fields, repr(got)[:200]


# ---- R5: what is stored is the plain text -------------------------------------------------------------------


def test_a_text_field_that_is_a_str_subclass_is_stored_as_a_plain_text():
    got = run(build, KINDS, "Waiver", waiver(constraint=TickStr("c"), subject=TickStr("s")))
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got, Record), repr(type(got))
    assert got["constraint"] == "c" and got["subject"] == "s"
    assert is_exactly_str(got["constraint"]) and is_exactly_str(got["subject"])


def test_a_choice_that_is_a_str_subclass_is_stored_as_a_plain_text():
    got = run(
        build, KINDS, "Renaming", {"at": AT, "from": "a", "to": "b", "how": TickStr("carries")}
    )
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got, Record), repr(type(got))
    assert got["how"] == "carries" and is_exactly_str(got["how"])


def test_an_id_that_is_a_str_subclass_is_stored_as_a_plain_text():
    got = run(
        build, KINDS, "Participation", {"at": AT, "who": "w", "role": "r", "signoff": TickStr(ID_A)}
    )
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got, Record), repr(type(got))
    assert got["signoff"] == ID_A and is_exactly_str(got["signoff"])


def test_a_record_made_of_str_subclasses_is_written_read_and_reconciled_with_none_of_them_run(
    store,
):
    subject, to = TickStr("page"), TickStr("draft")
    first = run(store.status_change, subject, to, by=TickStr("kim"))
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(first, Record), repr(first)[:200]
    record_text = run(to_turtle, first)
    found = run(reconcile_records, store.records(), {"page": "draft"})
    status = run(RecordStatusReader(store).read_status_marked, subject)
    again = run(store.status_change, subject, TickStr("review"), from_=TickStr("draft"))
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(record_text, str) and "page" in record_text
    assert isinstance(status, StatusRead), repr(status)[:200]
    assert found == (), found
    assert status.status == "draft" and status.source == "record"
    assert isinstance(again, Record) and again["after"] == (first.id,)
    for record in (first, again):
        for value in record.fields.values():
            for item in value if isinstance(value, tuple) else (value,):
                assert is_exactly_str(item), (type(item).__name__, record.kind)


# ---- R6: a kind that is no text is refused before it is looked up -----------------------------------------


@pytest.mark.parametrize("label", ["a huge int subclass"])
def test_a_record_whose_kind_is_no_text_is_refused_as_not_in_the_registry_without_hashing_it(label):
    try:
        record = Record(HOSTILE[label](), {"at": AT})
    except Exception:  # noqa: BLE001 (a value that cannot be held by a record at all)
        return
    got = {
        "to_turtle": run(to_turtle, record),
        "field_types": run(KINDS.field_types, record.kind),
        "getitem": run(KINDS.__getitem__, record.kind),
        "contains": run(KINDS.__contains__, record.kind),
        "build": run(build, KINDS, record.kind, {"at": AT}),
    }
    held(label, got, allow=(Refused, StoreError, KeyError))
    assert isinstance(got["to_turtle"], StoreError), type(got["to_turtle"]).__name__
    assert got["contains"] is False
    assert isinstance(got["build"], Refused)


def test_a_record_whose_kind_is_a_str_subclass_is_looked_up_as_its_own_characters():
    v = TickStr("Waiver")
    assert run(KINDS.__contains__, v) is True
    spec = run(KINDS.__getitem__, v)
    types = run(KINDS.field_types, v)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(spec, KindSpec) and isinstance(types, dict), (spec, types)
    assert spec.name == "Waiver" and "constraint" in types
    record = run(build, KINDS, v, waiver())
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(record, Record) and is_exactly_str(record.kind) and record.kind == "Waiver"


# ---- R7: a subject that is no text names no history ----------------------------------------------------------


@pytest.mark.parametrize("label", NOT_TEXT)
def test_a_subject_that_is_no_text_is_refused_by_the_field_and_names_no_history(label, store):
    v = HOSTILE[label]()
    records = store.records()
    names = Names(records)
    got = {
        "status_change": run(store.status_change, v, "t"),
        "heads_of": run(heads_of, records, v),
        "heads_of names": run(heads_of, records, v, names),
        "resolve": run(names.resolve, v),
        "is_retired": run(names.is_retired, v),
    }
    held(label, got)
    assert isinstance(got["status_change"], Refused), type(got["status_change"]).__name__
    assert got["status_change"].where == "StatusChange field `subject`"
    assert got["status_change"].required == "a text"
    assert got["heads_of"] == () and got["heads_of names"] == ()
    assert got["is_retired"] is False


@pytest.mark.parametrize("label", NOT_TEXT)
def test_the_status_of_a_subject_that_is_no_text_is_the_fallback_and_none_of_it_runs(label, store):
    v = HOSTILE[label]()
    reader = RecordStatusReader(store, fallback="none")
    got = run(reader.read_status_marked, v)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got, StatusRead), repr(got)[:200]
    assert got.status == "none" and got.source == "fallback"


def test_a_subject_that_is_a_str_subclass_names_the_history_of_its_own_characters(store):
    first = store.status_change("page", "draft")
    v = TickStr("page")
    heads = run(heads_of, store.records(), v)
    resolved = run(Names(store.records()).resolve, v)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert heads == (first,) and resolved == "page" and is_exactly_str(resolved)


# ---- a Record made by hand holds plain texts, whatever it was given -----------------------------------------


class TextStr(str):
    """A text whose text methods tick the tripwire and raise; its hash and equality are the text's (it may be a
    key of a dictionary a caller holds)."""


ticking(
    TextStr,
    "__str__",
    "__repr__",
    "__format__",
    "__getitem__",
    "__add__",
    "__iter__",
    "__lt__",
    "__gt__",
    "strip",
)


def hand_change(subject, to, *, at=AT, **more):
    return Record("StatusChange", {"at": at, "subject": subject, "to": to, **more})


def test_a_record_made_by_hand_holds_plain_texts_for_its_kind_its_names_and_its_values():
    after = TickList([TextStr(ID_B), TextStr(ID_A)])
    record = run(
        Record,
        TextStr("StatusChange"),
        {TextStr("at"): TextStr(AT), TextStr("subject"): TextStr("s"), "to": "t", "after": after},
    )
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(record, Record), repr(record)[:200]
    assert is_exactly_str(record.kind) and record.kind == "StatusChange"
    assert all(is_exactly_str(k) for k in record.fields), list(record.fields)
    assert record["after"] == (ID_B, ID_A)
    for value in record.fields.values():
        for item in value if isinstance(value, tuple) else (value,):
            assert is_exactly_str(item), type(item).__name__
    twin = run(
        Record,
        "StatusChange",
        {"at": AT, "subject": "s", "to": "t", "after": (ID_B, ID_A)},
    )
    assert run(lambda: record == twin) is True
    assert run(hash, record) == hash(twin)
    assert record.id == twin.id
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]


def test_a_record_made_by_hand_from_a_dict_subclass_reads_it_by_the_dicts_own_methods():
    got = run(Record, "Waiver", TickDict(at=AT, subject="s"))
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got, Record), repr(got)[:200]
    assert dict(got.fields) == {"at": AT, "subject": "s"}


def test_the_history_of_records_made_by_hand_of_texts_that_are_subclasses_runs_none_of_them():
    s, a, b = TextStr("page"), TextStr("draft"), TextStr("review")
    first, second = hand_change(s, a), hand_change(s, b, at="2026-01-02T00:00:00+00:00")
    forked = (first, second)
    got = {
        "findings": run(reconcile_records, list(forked), {s: None}),
        "findings with a page": run(reconcile_records, [first], {s: b}, initial=a),
        "reader": run(RecordStatusReader(forked).read_status_marked, s),
        "names": run(lambda: Names([first]).resolve(s)),
        "turtle": run(to_turtle, first),
    }
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got["findings"], tuple) and len(got["findings"]) == 1, got["findings"]
    assert isinstance(got["findings with a page"], tuple), got["findings with a page"]
    assert isinstance(got["turtle"], str), repr(got["turtle"])[:200]
    assert got["names"] == "page" and is_exactly_str(got["names"])
    assert type(got["reader"]).__name__ == "ForkFound", repr(got["reader"])[:200]


@pytest.mark.parametrize("label", [k for k in NOT_TEXT if "list subclass" not in k])
def test_a_record_made_by_hand_with_a_value_that_is_no_text_is_not_written_and_none_of_it_runs(
    label,
):
    value = HOSTILE[label]()
    try:
        record = Record("Waiver", {"at": AT, "constraint": value})
    except Exception:  # noqa: BLE001 (a value a record cannot hold at all)
        return
    got = run(to_turtle, record)
    held(label, {"to_turtle": got})
    assert isinstance(got, StoreError), type(got).__name__


# ---- every impostor at the rule every entry asks

IDS_IMPOSTORS = {
    **CONTAINERS,
    **{
        k: HOSTILE[k]
        for k in ("a list subclass whose iteration raises", "a dict subclass whose items raise")
    },
}
READ = {  # an exact collection is read as its members, in order, by its own type's iterator
    **{k: lambda k=k: STANDARD[k]([ID_A, "not an id", 5]) for k in STANDARD},
    **{k: lambda k=k: NOT_IDS[k][0] for k in NOT_IDS},
}


@pytest.mark.parametrize("label", LABELS)
def test_the_text_rule_judges_every_impostor_by_its_type_alone(label):
    assert kinds_module._is_text(HOSTILE[label]()) is ("str subclass" in label)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]


@pytest.mark.parametrize("kind", IDS_IMPOSTORS)
def test_the_ids_rule_refuses_every_subclass_of_a_container_and_none_of_it_runs(kind):
    assert kinds_module._id_items(IDS_IMPOSTORS[kind]()) is None
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]


@pytest.mark.parametrize("kind", READ)
def test_the_ids_rule_reads_an_exact_collection_as_its_members(kind):
    raw = READ[kind]()
    assert kinds_module._id_items(raw) == list(raw)


# ---- each entry judges the kind at the package's one rule for it, never by a check of its own

INSTANT = {  # the entries that read an instant
    "normalise_instant": lambda v, r, s: normalise_instant(v),
    "build": lambda v, r, s: build(KINDS, "Waiver", waiver(at=v)),
    "append": lambda v, r, s: s.append("Waiver", **waiver(at=v)),
    "status_change": lambda v, r, s: s.status_change("s", "t", at=v),
}
KIND = {  # the entries that look up a kind (`r` is a record of that kind)
    "to_turtle": lambda v, r, s: to_turtle(r),
    "field_types": lambda v, r, s: KINDS.field_types(v),
    "getitem": lambda v, r, s: KINDS[v],
    "contains": lambda v, r, s: v in KINDS,
    "build": lambda v, r, s: build(KINDS, v, {"at": AT}),
}
IDS = {  # the entries that read a list of ids
    "build": lambda v, r, s: build(KINDS, "StatusChange", change(after=v)),
    "append": lambda v, r, s: s.append("StatusChange", **change(after=v)),
}
ROUTES = [  # each entry, the rule it asks (`_is_text` of a text, `_id_items` of a list of ids), the value kept
    pytest.param(rule, kept, call, id=f"{what}, {site}")
    for what, rule, kept, calls in (
        ("the instant", "_is_text", "a str subclass", INSTANT),
        ("the kind", "_is_text", "a huge int subclass", KIND),
        ("the ids", "_id_items", "a dict subclass", IDS),
    )
    for site, call in calls.items()
]


@pytest.mark.parametrize(("rule", "kept", "call"), ROUTES)
def test_each_entry_asks_the_packages_rule_of_the_kind(rule, kept, call, store, monkeypatch):
    value = {**HOSTILE, **CONTAINERS}[kept]()
    record = Record(value, {"at": AT})
    seen = []
    real = getattr(kinds_module, rule)

    def spy(v, *args, **kwargs):
        seen.append(v)
        return real(v, *args, **kwargs)

    monkeypatch.setattr(kinds_module, rule, spy)
    run(call, value, record, store)
    assert any(v is value for v in seen), (rule, kept)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]


# ---- the ordinary values of the package are as they were -------------------------------------------------


def _outcome(label: str, fn, *args, **kwargs) -> str:
    try:
        got = fn(*args, **kwargs)
    except Refused as err:
        return (
            f"{label} REFUSED {err.found!r} {err.where!r} {err.required!r} {err.kind} {err.cause!r}"
        )
    except StoreError as err:
        return f"{label} STOREERROR {str(err)!r}"
    except Exception as err:  # noqa: BLE001
        return f"{label} RAISED {type(err).__name__} {str(err)[:300]!r}"
    if isinstance(got, Record):
        return f"{label} RECORD {got.kind} {dict(got.fields)!r} {got.id}"
    return f"{label} OK {got!r}"


def _words(rng: random.Random) -> str:
    pool = [
        "page",
        "alpha",
        "beta gamma",
        "caf\u00e9",
        "x" * 1200,
        "tab\there",
        "line\nbreak",
        "esc\x1bape",
        "nul\x00",
        "surrogate\ud800",
        "  ",
        "",
        "a'b",
        'a"b',
        "\u202ertl",
        "emoji \U0001f600",
        "n" * 4500,
    ]
    return rng.choice(pool) if rng.random() < 0.6 else "w" + str(rng.randrange(40))


def _instant(rng: random.Random):
    base = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(seconds=rng.randrange(10**7))
    kind = rng.randrange(14)
    if kind == 0:
        return base.isoformat()
    if kind == 1:
        return base.strftime("%Y-%m-%dT%H:%M:%SZ")
    if kind == 2:
        return base.astimezone(timezone(timedelta(hours=rng.randrange(-11, 12)))).isoformat()
    if kind == 3:
        return base.replace(tzinfo=None).isoformat()
    if kind == 4:
        return base.replace(microsecond=rng.randrange(1, 10**6)).isoformat()
    if kind == 5:
        return base
    if kind == 6:
        return base.replace(tzinfo=None)
    if kind == 7:
        return base.date().isoformat()
    if kind == 8:
        return rng.choice(
            ["yesterday", "", "2026-13-01T00:00:00+00:00", "2026-02-30T00:00:00Z", "x" * 5000]
        )
    if kind == 9:
        return rng.choice([None, 5, 1.5, b"2026", ["2026"], {"a": 1}, (1, 2), True])
    if kind == 10:
        return base.strftime("%Y%m%dT%H%M%S+0000")
    if kind == 11:
        return " " + base.isoformat()
    if kind == 12:
        return base.isoformat().replace("T", " ")
    return base.isoformat(timespec="minutes")


def _hex(rng: random.Random) -> str:
    return f"{rng.getrandbits(128):032x}"


def _ids(rng: random.Random):
    good = [_hex(rng) for _ in range(rng.randrange(0, 4))]
    kind = rng.randrange(12)
    if kind == 0:
        return good
    if kind == 1:
        return tuple(good)
    if kind == 2:
        return set(good)
    if kind == 3:
        return frozenset(good)
    if kind == 4:
        return dict.fromkeys(good, 1)
    if kind == 5:
        return (i for i in good)
    if kind == 6:
        return good + good[:1]
    if kind == 7:
        bad = ["", "abc", "A" * 32, "g" * 32, "a" * 31, "a" * 33, 5, None, 1.5, b"x"]
        return [*good, rng.choice(bad)]
    if kind == 8:
        return rng.choice(["a" * 32, "abc", "", 5, 1.5, True, "object"])
    if kind == 9:
        return []
    if kind == 10:
        return rng.choice([(), set(), frozenset(), {}])
    return [good, good]


def ordinary_lines() -> list[str]:
    rng = random.Random(20261223)
    out: list[str] = []
    for i in range(160):
        v = _instant(rng)
        out.append(_outcome(f"instant {i}", normalise_instant, v))
        out.append(_outcome(f"waiver at {i}", build, KINDS, "Waiver", waiver(at=v)))
        expires = waiver(expires=v, at="2026-01-01T00:00:00Z")
        out.append(_outcome(f"waiver expires {i}", build, KINDS, "Waiver", expires))
    for i in range(120):
        a, b, c = _words(rng), _words(rng), _words(rng)
        text = waiver(constraint=a, subject=b, justification=c, note=_words(rng))
        out.append(_outcome(f"waiver text {i}", build, KINDS, "Waiver", text))
        how = rng.choice(["carries", "retires", "other", c])
        renaming = {"at": AT, "from": a, "to": b, "how": how}
        out.append(_outcome(f"renaming {i}", build, KINDS, "Renaming", renaming))
        after = change(subject=a, to=b, after=_ids(rng))
        out.append(_outcome(f"after {i}", build, KINDS, "StatusChange", after))
        sign = rng.choice([_hex(rng), "abc", "", 5, None, "A" * 32])
        part = {"at": AT, "who": a, "role": b, "signoff": sign}
        out.append(_outcome(f"participation {i}", build, KINDS, "Participation", part))
        kind = rng.choice([a, "Waiver", "waiver", 5])
        out.append(_outcome(f"unknown kind {i}", build, KINDS, kind, {"at": AT}))
        which = rng.choice(["Waiver", a])
        out.append(_outcome(f"field types {i}", lambda k=which: sorted(KINDS.field_types(k))))
    return out


def history_lines(tmp_path) -> list[str]:
    """A store written and read: status changes under several names, renamings of both kinds, waivers; then every
    read of the history (heads, names, findings, the port)."""
    rng = random.Random(7)
    store = RecordStore(tmp_path / "ordinary", Declaration(), actor=lambda: "alice")
    pool = ["p1", "p2", "p3", "q", "caf\u00e9", "x" * 1300]
    out: list[str] = []
    clock = datetime(2026, 2, 1, tzinfo=UTC)
    for step in range(60):
        clock += timedelta(seconds=rng.randrange(1, 90))
        at = clock.isoformat()
        op = rng.randrange(6)
        subject = rng.choice(pool)
        if op <= 2:
            heads = heads_of(store.records(), subject)
            prior = rng.choice([None, "draft", "review", "done", *(str(h["to"]) for h in heads)])
            to = rng.choice(["draft", "review", "done"])
            out.append(
                _outcome(
                    f"status {step}",
                    store.status_change,
                    subject,
                    to,
                    from_=prior,
                    at=at,
                    by="kim",
                )
            )
        elif op == 3:
            other = rng.choice(pool)
            how = rng.choice(["carries", "retires"])
            fields = {"from_": subject, "to": other, "how": how, "at": at, "by": "kim"}
            out.append(_outcome(f"rename {step}", store.append, "Renaming", **fields))
        elif op == 4:
            fields = waiver(subject=subject, at=at, by="kim")
            out.append(_outcome(f"waiver {step}", store.append, "Waiver", **fields))
        else:
            prior = rng.choice([None, "draft"])
            out.append(
                _outcome(
                    f"status none {step}",
                    store.status_change,
                    subject,
                    "draft",
                    from_=prior,
                    at=at,
                )
            )
    records = store.records()
    out.append("records " + " ".join(r.id for r in records))
    names = Names(records)
    for name in [*pool, "unseen", None, 5, ""]:
        out.append(
            f"names {str(name)[:20]!r} {[h.id for h in heads_of(records, name)]!r} "
            f"{names.resolve(name)!r} {names.is_retired(name)!r}"
        )
    pages = {p: rng.choice(["draft", "review", None]) for p in pool[:4]}
    out.append("findings " + repr(reconcile_records(records, pages)))
    reader = RecordStatusReader(store, fallback="fallback")
    for name in pool:
        out.append(_outcome(f"port {name[:12]!r}", reader.read_status_marked, name))
    for r in records:
        out.append(_outcome("turtle", to_turtle, r))
    return out


ORDINARY = {
    "lines": 1200,
    "digest": "8ebf968b84b69c663b7eac4002443385d265f88551e93dc46e42b3aaece04c21",
}
HISTORY = {
    "lines": 115,
    "digest": "93ee3db969f831005edf090a060797b1fc8cc8735b4f1cde243ba553c9de7c9c",
}


def digest(lines: list[str]) -> str:
    return hashlib.sha256("\n".join(lines).encode("utf-8", "surrogatepass")).hexdigest()


def test_the_outcomes_for_ordinary_values_are_what_they_were():
    lines = ordinary_lines()
    assert (len(lines), digest(lines)) == (ORDINARY["lines"], ORDINARY["digest"])


def test_a_store_written_and_read_with_ordinary_values_is_what_it_was(tmp_path):
    lines = history_lines(tmp_path)
    assert (len(lines), digest(lines)) == (HISTORY["lines"], HISTORY["digest"])
