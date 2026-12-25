"""The bound of a detail and the texts of a refusal against the reviewer's second round (probes p4, p9, p10, p13, p7):
a text enumeration's member is a plain `str` in found, where and required; an enumeration member in a key position
runs no hash or equality of its own; a class with a metaclass that raises on attribute access is read through its
class dictionaries; the texts' budget charges what it reserves; the marker of a cut container survives a JSON round
trip; an int enumeration's member is charged by its digits.
"""

from __future__ import annotations

import collections
import dataclasses
import enum
import json
import re
from pathlib import Path
from typing import ClassVar

import pytest
from shown_api import REFUSAL_BYTES, Raised, attempt, bound, bounded_module
from shown_api import bounded_text as shown_text
from shown_hostile import ARMED, TRIPWIRE
from shown_oracle import text_size
from support import sizes

from byoo.shown import TEXT_BOUND, TEXT_SHOWN

SRC = Path(__file__).resolve().parents[2] / "src" / "byoo"


def bound_refusal(*args):
    return bounded_module().bound_refusal(*args)


def bound_texts(*args):
    return bounded_module().bound_texts(*args)


# ---- B1: found, where and required are plain texts, whatever a text enumeration's member is ------------------


class Plain(enum.StrEnum):
    A = "a"


class Mixed(str, enum.Enum):
    A = "a"


class Empty(enum.StrEnum):
    E = ""


class Loud(str, enum.Enum):
    """A member whose every method ticks the tripwire and raises, once armed."""

    A = "a"

    def __len__(self) -> int:
        if ARMED["on"]:
            TRIPWIRE.tick("Loud.__len__")
            raise RuntimeError("len ran")
        return 1

    def __bool__(self) -> bool:
        if ARMED["on"]:
            TRIPWIRE.tick("Loud.__bool__")
            raise RuntimeError("bool ran")
        return True

    def __eq__(self, other: object) -> bool:
        if ARMED["on"]:
            TRIPWIRE.tick("Loud.__eq__")
            raise RuntimeError("eq ran")
        return self is other

    __hash__ = str.__hash__


MEMBERS = {"StrEnum": Plain.A, "str mixin": Mixed.A, "empty": Empty.E, "hostile": Loud.A}


@pytest.mark.parametrize("part", [0, 1, 2], ids=["found", "where", "required"])
@pytest.mark.parametrize("label", sorted(MEMBERS))
def test_b1_found_where_required_are_exactly_plain_texts_for_a_text_enum_member(label, part):
    member = MEMBERS[label]
    args: list[object] = ["f", "w", "r"]
    args[part] = member
    TRIPWIRE.reset()
    ARMED["on"] = True
    try:
        got = attempt(bound_refusal, *args, None, None)
    finally:
        ARMED["on"] = False
    assert not isinstance(got, Raised), got
    kinds = [type(x) for x in got[:3]]
    assert kinds == [str, str, str], kinds
    assert got[part] == shown_text(member)
    assert TRIPWIRE.count == 0, TRIPWIRE.names


@pytest.mark.parametrize("label", sorted(MEMBERS))
def test_b1_a_cause_that_is_a_text_enum_member_stays_that_member_and_runs_nothing(label):
    member = MEMBERS[label]
    TRIPWIRE.reset()
    ARMED["on"] = True
    try:
        got = attempt(bound_refusal, "f", "w", "r", member, None)
    finally:
        ARMED["on"] = False
    assert not isinstance(got, Raised), got
    assert got[3] is member
    assert TRIPWIRE.count == 0, TRIPWIRE.names


def test_b1_bound_texts_runs_no_truthiness_test_on_a_member():
    TRIPWIRE.reset()
    ARMED["on"] = True
    try:
        got = attempt(bound_texts, Loud.A, "x", None)
    finally:
        ARMED["on"] = False
    assert not isinstance(got, Raised), got
    assert got[1] == "x" and got[2] is None and TRIPWIRE.count == 0, TRIPWIRE.names


# ---- B2: an enumeration member in a key position runs none of its own hash or equality ---------------------


class LoudPlain(enum.Enum):
    A = 1
    B = 2

    def __hash__(self):
        if ARMED["on"]:
            TRIPWIRE.tick("hash")
            raise RuntimeError("hash ran")
        return hash(self._name_)

    def __eq__(self, other):
        if ARMED["on"]:
            TRIPWIRE.tick("eq")
            raise RuntimeError("eq ran")
        return self is other


class LoudText(str, enum.Enum):
    A = "a"
    B = "b"

    def __hash__(self):
        if ARMED["on"]:
            TRIPWIRE.tick("hash")
            raise RuntimeError("hash ran")
        return hash(self.value)

    def __eq__(self, other):
        if ARMED["on"]:
            TRIPWIRE.tick("eq")
            raise RuntimeError("eq ran")
        return self is other


class LoudInt(int, enum.Enum):
    A = 1

    def __hash__(self):
        if ARMED["on"]:
            TRIPWIRE.tick("hash")
            raise RuntimeError("hash ran")
        return 1

    def __eq__(self, other):
        if ARMED["on"]:
            TRIPWIRE.tick("eq")
            raise RuntimeError("eq ran")
        return self is other


class LoudEq(int, enum.Enum):
    """The standard hash of an int, an equality of its own."""

    A = 1

    def __eq__(self, other):
        if ARMED["on"]:
            TRIPWIRE.tick("eq")
            raise RuntimeError("eq ran")
        return self is other

    __hash__ = int.__hash__


class Std(enum.Enum):
    A = 1
    B = 2


class StdText(enum.StrEnum):
    A = "a"


class StdInt(enum.IntEnum):
    A = 1


def _armed(fn, *args):
    TRIPWIRE.reset()
    ARMED["on"] = True
    try:
        return attempt(fn, *args)
    finally:
        ARMED["on"] = False


LOUD_KEYS = {
    "enum": lambda: {LoudPlain.A: 1, LoudPlain.B: 2},
    "text enum": lambda: {LoudText.A: 1, LoudText.B: 2},
    "int enum": lambda: {LoudInt.A: 1},
    "in a tuple key": lambda: {(LoudText.A, 1): 1, (LoudText.B, 2): 2},
    "in a frozenset key": lambda: {frozenset({LoudPlain.A}): 1},
    "a set's element": lambda: {LoudPlain.A, LoudPlain.B},
    "a frozenset's element": lambda: frozenset({LoudText.A, LoudText.B}),
    "equality of its own, hash of its kind": lambda: {LoudEq.A: "a", 1: "b"},
    "a set changed by a long text": lambda: {LoudPlain.A, ("x" * 5000,)},
    "a frozenset changed by a long text": lambda: frozenset({LoudText.B, ("x" * 5000,)}),
}


@pytest.mark.parametrize("label", sorted(LOUD_KEYS))
def test_b2_a_member_whose_class_defines_hash_or_eq_runs_neither_in_a_detail(label):
    value = LOUD_KEYS[label]()
    got = _armed(bound, value)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert not isinstance(got, Raised) and got != "a value", got
    refused = _armed(bound_refusal, "f", "w", "r", None, [value, {"k": value}])
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert not isinstance(refused, Raised) and refused[4] != "a value", refused[4]


def test_b2_such_a_member_as_a_dict_key_is_its_types_name_and_two_are_told_apart():
    got = _armed(bound, {LoudPlain.A: 1, LoudPlain.B: 2})
    assert got == {"LoudPlain": 1, "LoudPlain #2": 2}, got
    got = _armed(bound, {(LoudText.A, 1): "x"})
    assert got == {("LoudText", 1): "x"}, got


def test_b2_a_member_with_the_standard_hash_and_equality_stays_a_key_and_the_dict_is_the_same_object():
    for value in (
        {Std.A: 1, Std.B: 2},
        {StdText.A: 1},
        {StdInt.A: 1},
        {(StdText.A, 1): 2},
        {Std.A, Std.B},
        frozenset({StdInt.A}),
    ):
        assert bound(value) is value
    long = {Std.A: "x" * 5000}
    got = bound(long)
    assert list(got) == [Std.A] and next(iter(got)) is Std.A and len(got[Std.A]) <= 4000


# ---- B3: a metaclass that raises on attribute access is never asked anything -------------------------------


class Meta(type):
    def __getattribute__(cls, name):
        if ARMED["on"]:
            TRIPWIRE.tick("Meta.__getattribute__:" + name)
            raise RuntimeError(name)
        return type.__getattribute__(cls, name)


class Opaque(metaclass=Meta):
    pass


@dataclasses.dataclass
class MetaData(metaclass=Meta):
    a: object = 1
    b: object = 2


@dataclasses.dataclass(frozen=True)
class MetaFrozen(metaclass=Meta):
    a: object = 1


class MetaTuple(collections.namedtuple("MetaTuple", ["a", "b"]), metaclass=Meta):
    __slots__ = ()


def test_b3_an_object_whose_class_has_a_hostile_metaclass_is_left_as_it_is_and_nothing_runs():
    value = Opaque()
    got = _armed(bound, [value, {"k": value}])
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert not isinstance(got, Raised) and got[0] is value and got[1]["k"] is value, got


def test_b3_a_dataclass_with_a_hostile_metaclass_is_read_by_its_fields_and_cut_when_long():
    short, long = MetaData(), MetaData("x" * 5000, [1])
    got = _armed(bound, [short, long])
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert not isinstance(got, Raised) and got != "a value", got
    assert got[0] is short and type(got[1]) is MetaData
    a = object.__getattribute__(got[1], "a")
    assert len(a) <= 4000 and a.endswith("5000 characters)")
    assert object.__getattribute__(got[1], "b") == [1]


def test_b3_a_namedtuple_with_a_hostile_metaclass_keeps_its_type_when_a_field_is_cut():
    held = MetaTuple("x" * 5000, 1)
    got = _armed(bound, [held])
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert not isinstance(got, Raised) and got != "a value", got
    assert type(got[0]) is MetaTuple and tuple.__getitem__(got[0], 1) == 1
    assert len(tuple.__getitem__(got[0], 0)) <= 4000


def test_b3_a_hostile_metaclass_class_in_a_key_position_is_its_types_name():
    got = _armed(bound, {Opaque(): 1, MetaFrozen(): 2})
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert got == {"Opaque": 1, "MetaFrozen": 2}, got


@dataclasses.dataclass
class WithClassVars:
    kept: object
    shared: ClassVar[int] = 3
    only_init: dataclasses.InitVar[int] = 0


def test_b3_a_class_variable_and_an_init_only_variable_are_no_fields_of_a_dataclass():
    value = WithClassVars("x" * 5000)
    got = bound([value])
    assert type(got[0]) is WithClassVars
    held = object.__getattribute__(got[0], "__dict__")
    assert set(held) == {"kept"} and len(held["kept"]) <= 4000
    short = WithClassVars("y")
    assert bound(short) is short


# ---- B5: the texts' budget charges what it reserves --------------------------------------------------------


def _charged(parts: tuple[str | None, ...]) -> int:
    return sum(4 if p is None else text_size(p) for p in parts)


@pytest.mark.parametrize("n", list(range(TEXT_BOUND - 10, TEXT_BOUND + 1)))
def test_b5_a_trailing_none_is_reserved_at_the_four_bytes_it_is_charged(n):
    got = bound_texts(*["q" * TEXT_BOUND] * 12, "a" * n, None)
    assert got[-1] is None
    assert _charged(got) <= REFUSAL_BYTES, _charged(got)


@pytest.mark.parametrize("n", [0, 1, TEXT_BOUND - 5, TEXT_BOUND])
def test_b5_a_refusal_with_no_cause_and_long_texts_is_within_the_budget(n):
    texts = ["q" * TEXT_BOUND, "r" * TEXT_BOUND, "s" * n]
    found, where, required, cause, detail = bound_refusal(*texts, None, ["z" * TEXT_BOUND] * 40)
    total = (
        text_size(found)
        + text_size(where)
        + text_size(required)
        + 4
        + len(json.dumps(detail, ensure_ascii=False, separators=(",", ":")).encode())
    )
    assert cause is None and total <= REFUSAL_BYTES, total


# ---- (a) the marker of a cut container is the same after a JSON round trip -----------------------------------


def test_a_a_cut_list_is_left_as_it_is_after_a_json_round_trip():
    cut = bound(list(range(5000)))
    back = json.loads(json.dumps(cut))
    assert back[-1] == "and 4000 more"
    again = bound(back)
    assert again == back and again[-1] == "and 4000 more"


def test_a_a_cut_dict_is_left_as_it_is_after_a_json_round_trip():
    cut = bound({f"k{i}": i for i in range(5000)})
    back = json.loads(json.dumps(cut))
    again = bound(back)
    assert again == back and list(again.items())[-1] == ("and 4000 more", None)


def test_a_a_cut_inside_a_nested_detail_survives_the_round_trip_and_a_refusal_rebuilt_from_it():
    detail = {"a": [list(range(3000)), "x" * 5000], "b": {f"{i}": i for i in range(1200)}}
    cut = bound(detail)
    back = json.loads(json.dumps(cut))
    assert bound(back) == back
    assert bound_refusal("f", "w", "r", None, back)[4] == back


def test_a_a_text_that_reads_like_the_marker_inside_a_short_list_is_left_alone():
    for value in (["a", "and 3 more"], ["and 1 more"], {"and 2 more": None, "b": 1}):
        assert bound(value) == value


def test_a_the_text_after_a_full_list_that_reads_like_a_marker_is_not_added_to():
    value = [*range(1000), "and 5 more"]
    got = bound(value)
    assert got == value, got[-3:]


def test_a_a_marker_like_entry_is_one_only_in_its_place_and_only_as_a_text():
    got = bound(["and 5 more", "y" * 5000])
    assert len(got) == 2 and got[0] == "and 5 more"
    got = bound({"a": "y" * 5000, "and 3 more": 5})
    assert list(got) == ["a", "and 3 more"] and got["and 3 more"] == 5
    got = bound({"a" * 5000, "and 5 more"})
    assert len(got) == 2 and "and 5 more" in got


# ---- (c) an int enumeration's member is charged by its digits ---------------------------------------------


class Big(enum.IntEnum):
    HUGE = sizes.PAST_INT_DIGITS
    NEARLY = 10**3900
    ONE = 1


def test_c_a_huge_int_enum_member_is_shown_by_its_bits_and_its_detail_is_json_writable():
    got = bound(Big.HUGE)
    assert got == f"an int of {sizes.PAST_INT_DIGITS.bit_length()} bits", got
    detail = bound([Big.HUGE, Big.NEARLY, Big.ONE])
    assert json.dumps(detail) and detail[0] == got
    refused = bound_refusal("f", "w", "r", None, {"k": [Big.HUGE, Big.NEARLY]})
    assert json.dumps(refused[4])


def test_c_a_member_within_the_bits_is_kept_and_charged_its_digits():
    assert bound(Big.NEARLY) is Big.NEARLY
    assert bound(Big.NEARLY, size=100) == "an int of 3901 digits"


def test_c_a_huge_int_enum_member_as_a_key_is_its_bits_text():
    got = bound({Big.HUGE: 1, Big.ONE: 2})
    assert got == {f"an int of {sizes.PAST_INT_DIGITS.bit_length()} bits": 1, Big.ONE: 2}, got


# ---- (d) every noqa in the two modules gives its reason on its line ---------------------------------------


@pytest.mark.parametrize("name", ["bounded.py", "shown.py"])
def test_d_every_noqa_gives_its_reason_on_its_line(name):
    bare = [
        f"{name}:{i}: {line.strip()}"
        for i, line in enumerate((SRC / name).read_text().splitlines(), 1)
        if re.search(r"#\s*noqa", line) and not re.search(r"#\s*noqa:\s*[A-Z0-9, ]+\s+\S", line)
    ]
    assert bare == []


# ---- (e) killers: the boundary of a detail text and the plain type of a scalar subclass ----------------------


def test_e_a_detail_text_of_4000_characters_stays_whole_and_one_more_is_cut():
    whole = "a" * TEXT_BOUND
    assert bound([whole]) == [whole]
    cut = bound(["a" * sizes.over(TEXT_BOUND)])[0]
    assert (
        cut
        == "a" * TEXT_SHOWN + f"... (first {TEXT_SHOWN} shown, {sizes.over(TEXT_BOUND)} characters)"
    )
    assert bound(whole) is whole


def test_e_a_scalar_subclass_in_a_detail_becomes_the_plain_value():
    class I(int):
        pass

    class F(float):
        pass

    class S(str):
        pass

    got = bound([I(5), F(1.5), S("x"), I(2**70)])
    assert [type(x) for x in got] == [int, float, str, int], [type(x) for x in got]
    assert got == [5, 1.5, "x", 2**70]


def test_e_the_module_imports_nothing_of_byoo_but_the_formatter():
    text = (SRC / "bounded.py").read_text()
    imports = set(re.findall(r"^(?:from|import) (byoo[\w.]*)", text, re.MULTILINE))
    assert imports == {"byoo.shown"}, imports
