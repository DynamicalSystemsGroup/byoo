"""The safe formatter's reach: it is total over every input of its collection functions, bounds every text it
returns, runs nothing of a type's metaclass, shows a set by its type's name, and escapes what is unsafe to display
(the ACE's rulings of 22 Dec, 18:37 and after). The boundaries of every limit are pinned on both sides.
"""

from __future__ import annotations

import dataclasses
import enum
import inspect
import re
import subprocess
import sys
import threading
import time

import pytest
from shown_api import Raised, attempt, helper, shown
from shown_hostile import TRIPWIRE, HostileFloat, HostileInt, HostileList, HostileStr
from support import budgets, sizes

from byoo.shown import INT_DIGITS

# ---- the collection functions are total ---------------------------------------------------------------


class IterBoomStr(str):
    def __iter__(self):
        TRIPWIRE.tick("IterBoomStr.__iter__")
        raise RuntimeError("iter")


class IterBoomBytes(bytes):
    def __iter__(self):
        TRIPWIRE.tick("IterBoomBytes.__iter__")
        raise RuntimeError("iter")


class IterBoom:
    def __iter__(self):
        TRIPWIRE.tick("IterBoom.__iter__")
        raise RuntimeError("iter")

    def __len__(self) -> int:
        TRIPWIRE.tick("IterBoom.__len__")
        raise RuntimeError("len")


class Colour(enum.Enum):
    RED = 1


@dataclasses.dataclass
class Point:
    x: int = 1


def _generator():
    yield "a"
    yield "b"


# (label, build, the text each function gives: shown_names, joined, shown_list, sorted_names)
TOTAL = {
    "none": (lambda: None, "`None`", "None", "[None]", [None]),
    "int": (lambda: 5, "`5`", "5", "[5]", [5]),
    "float": (lambda: 1.5, "`1.5`", "1.5", "[1.5]", [1.5]),
    "a type": (lambda: int, "`type`", "type", "[type]", [int]),
    "an object": (lambda: object(), "`object`", "object", "[object]", None),
    "an enum member": (lambda: Colour.RED, "`Colour.RED`", "Colour.RED", None, [Colour.RED]),
    "a dataclass": (lambda: Point(), "`Point`", "Point", "[Point]", None),
    "a plain str": (lambda: "abc", "`abc`", "abc", "['abc']", ["abc"]),
    "plain bytes": (lambda: b"ab", "`b'ab'`", "b'ab'", "[b'ab']", [b"ab"]),
    "a str subclass": (lambda: IterBoomStr("abc"), "`IterBoomStr`", "IterBoomStr", None, None),
    "a bytes subclass": (
        lambda: IterBoomBytes(b"ab"),
        "`IterBoomBytes`",
        "IterBoomBytes",
        None,
        None,
    ),
    "an iterable object": (lambda: IterBoom(), "`IterBoom`", "IterBoom", None, None),
    "a list subclass": (lambda: HostileList([1]), "`HostileList`", "HostileList", None, None),
    "a generator": (lambda: _generator(), "`a` or `b`", "a, b", "['a', 'b']", ["a", "b"]),
    "a dict view": (
        lambda: {"k": 1, "j": 2}.keys(),
        "`k` or `j`",
        "k, j",
        "['k', 'j']",
        ["j", "k"],
    ),
    "a range": (lambda: range(3), "`0` or `1` or `2`", "0, 1, 2", "[0, 1, 2]", [0, 1, 2]),
    "a dict": (lambda: {"k": 1, "j": 2}, "`k` or `j`", "k, j", "['k', 'j']", ["j", "k"]),
    "a set": (
        lambda: {"b", "a", "c"},
        "`a` or `b` or `c`",
        "a, b, c",
        "['a', 'b', 'c']",
        ["a", "b", "c"],
    ),
}


@pytest.mark.parametrize("label", list(TOTAL))
def test_the_four_collection_functions_are_total_and_run_nothing(label):
    build, names, joined, listed, ordered = TOTAL[label]
    value = build()
    TRIPWIRE.reset()
    # a generator is read once: one fresh value for each function
    got_names = attempt(shown.shown_names, build())
    got_joined = attempt(shown.joined, build())
    got_listed = attempt(shown.shown_list, build())
    got_sorted = attempt(shown.sorted_names, build())
    assert not isinstance(got_names, Raised), got_names
    assert got_names == names
    assert got_joined == joined
    if listed is not None:
        assert got_listed == listed
    else:
        assert isinstance(got_listed, str)
    assert isinstance(got_sorted, list)
    if ordered is not None:
        assert got_sorted == ordered
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    del value


def test_a_text_or_bytes_is_one_name_and_not_its_characters():
    assert shown.shown_names("abc") == "`abc`" and shown.shown_names(b"ab") == "`b'ab'`"
    assert shown.joined("abc") == "abc" and shown.shown_list("abc") == "['abc']"
    assert shown.sorted_names("abc") == ["abc"]
    assert shown.shown_names(["abc"]) == "`abc`"


def test_a_str_subclass_among_the_names_is_shown_by_its_types_name_and_runs_nothing():
    TRIPWIRE.reset()
    assert shown.shown_names([IterBoomStr("a"), HostileStr("b")]) == "`IterBoomStr` or `HostileStr`"
    assert TRIPWIRE.count == 0


# ---- every text it returns is bounded -------------------------------------------------------------------


class LongStr(str, enum.Enum):
    BIG = "v" * sizes.FAR_OVER_TEXT


class LongInt(enum.IntEnum):
    ONE = 1


LongType = type("T" * sizes.FAR_OVER_TEXT, (), {})


class _Boom:
    def __repr__(self) -> str:
        TRIPWIRE.tick("_Boom.__repr__")
        raise RuntimeError("repr")

    def __str__(self) -> str:
        TRIPWIRE.tick("_Boom.__str__")
        raise RuntimeError("str")


class BoomValue(enum.Enum):
    A = _Boom()


def test_an_enum_member_with_a_million_character_value_is_a_bounded_text_in_every_form():
    class Str(enum.StrEnum):
        BIG = "v" * sizes.FAR_OVER_TEXT

    for member in (Str.BIG, LongStr.BIG):
        for fn in (
            shown.plain_text,
            shown.shown_name,
            shown.shown_repr,
            shown.quoted,
            shown.bounded_text,
        ):
            got = fn(member)
            assert type(got) is str and len(got) <= 1100, (fn.__name__, len(got))
    assert shown.shown_list([Str.BIG] * 3).count("v") <= 3 * 1100
    assert len(shown.shown_list([Str.BIG] * 3)) <= 3300 + 20


def test_a_type_with_a_million_character_name_is_shown_as_a_name():
    value = LongType()
    for fn in (
        shown.plain_text,
        shown.shown_name,
        shown.shown_repr,
        shown.type_name,
        shown.bounded_text,
    ):
        got = fn(value)
        assert got == "T" * 1000 + f"... ({sizes.FAR_OVER_TEXT} characters)", fn.__name__
    assert len(shown.shown_list([value] * 3)) <= 3 * 1100
    assert len(shown.joined([value] * 3)) <= 3 * 1100 + 10
    assert shown.shown_name(shown.type_name(value)) == shown.type_name(
        value
    )  # a shown name is not cut again


def test_the_repr_of_an_enum_members_value_never_runs():
    TRIPWIRE.reset()
    got = shown.shown_repr(BoomValue.A)
    assert got.startswith("<BoomValue.A: ") and TRIPWIRE.count == 0, (got, TRIPWIRE.names)
    assert shown.plain_text(BoomValue.A) == "BoomValue.A" and TRIPWIRE.count == 0


def test_a_member_of_an_int_enumeration_is_its_number_and_its_repr_is_the_standard_one():
    assert (
        shown.plain_text(LongInt.ONE) == "1" and shown.shown_repr(LongInt.ONE) == "<LongInt.ONE: 1>"
    )


# ---- nothing of a metaclass runs ------------------------------------------------------------------------


class Meta(type):
    def __eq__(cls, other):
        TRIPWIRE.tick("Meta.__eq__")
        raise RuntimeError("eq")

    def __hash__(cls):
        TRIPWIRE.tick("Meta.__hash__")
        raise RuntimeError("hash")

    def __getattribute__(cls, name):
        if name.startswith("__") and name.endswith("__") and ARMED[0]:
            TRIPWIRE.tick(f"Meta.__getattribute__({name})")
            raise RuntimeError("getattribute")
        return super().__getattribute__(name)

    @property
    def __name__(cls):  # type: ignore[override]
        TRIPWIRE.tick("Meta.__name__")
        raise RuntimeError("name")


ARMED = [False]


class WithMeta(metaclass=Meta):
    pass


class ListWithMeta(list, metaclass=Meta):
    pass


class DictWithMeta(dict, metaclass=Meta):
    pass


class EnumMeta(enum.EnumMeta):
    def __eq__(cls, other):
        TRIPWIRE.tick("EnumMeta.__eq__")
        raise RuntimeError("eq")

    def __hash__(cls):
        return id(cls)

    def __getattribute__(cls, name):
        if name in ("__str__", "__repr__", "__mro__", "__dict__", "__name__") and ARMED[0]:
            TRIPWIRE.tick(f"EnumMeta.__getattribute__({name})")
            raise RuntimeError("getattribute")
        return super().__getattribute__(name)


class MetaColour(enum.Enum, metaclass=EnumMeta):
    A = 1


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (WithMeta(), "WithMeta"),
        (ListWithMeta([1]), "ListWithMeta"),
        (DictWithMeta(a=1), "DictWithMeta"),
        ([WithMeta()], "list"),
        (MetaColour.A, "MetaColour.A"),
    ],
    ids=["object", "list subclass", "dict subclass", "inside a list", "enum"],
)
def test_nothing_of_a_metaclass_runs_and_the_text_is_the_types_name(value, text):
    ARMED[0] = True
    TRIPWIRE.reset()
    try:
        got = [fn(value) for fn in (shown.plain_text, shown.shown_name, shown.bounded_text)]
        rep = shown.shown_repr(value)
        listed = shown.shown_names([value])
    finally:
        ARMED[0] = False
    assert got == [text] * 3
    assert type(rep) is str and type(listed) is str
    assert TRIPWIRE.count == 0, TRIPWIRE.names


def test_a_metaclass_name_property_is_not_what_the_types_name_is_read_from():
    ARMED[0] = False
    TRIPWIRE.reset()
    got = [attempt(fn, WithMeta()) for fn in (shown.type_name, shown.plain_text)]
    assert got == ["WithMeta", "WithMeta"]
    assert TRIPWIRE.count == 0, TRIPWIRE.names


# ---- a set shows its type's name, and every text is the same whatever the hash seed -----------------------


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (set(), "set"),
        ({1}, "set"),
        (frozenset(), "frozenset"),
        (frozenset({"a"}), "frozenset"),
        ([{1}], "list"),
    ],
)
def test_a_set_or_frozenset_is_shown_by_its_types_name(value, text):
    assert (
        shown.plain_text(value) == text
        and shown.shown_repr(value) == text
        and shown.shown_name(value) == text
    )


_SEED_PROGRAM = """
import sys
from byoo import shown
class A:
    pass
items = {"b", "a", "zz", "k" * 5, A(), 3, 1.5, (1, 2), None, "é", b"x", frozenset({"q"})}
print(shown.plain_text(items))
print(shown.shown_names(items))
print(shown.joined(items))
print(shown.shown_list(items))
print([shown.shown_repr(x) for x in shown.sorted_names(items)])
print(shown.shown_names(set("abcdefghij" * 3), limit=4))
print(shown.shown_names(frozenset(range(3000)), limit=5))
"""


def test_every_text_built_from_a_set_is_the_same_whatever_the_hash_seed():
    outs = set()
    for seed in ("0", "1", "2", "3", "4"):
        run = subprocess.run(
            [sys.executable, "-c", _SEED_PROGRAM],
            capture_output=True,
            text=True,
            env={"PYTHONHASHSEED": seed, "PATH": ""},
            check=False,
        )
        assert run.returncode == 0, run.stderr
        outs.add(run.stdout)
    assert len(outs) == 1, outs


def test_a_set_is_read_in_sorted_order_and_its_first_names_are_the_least():
    assert shown.shown_names({"b", "a", "c"}) == "`a` or `b` or `c`"
    assert shown.joined(frozenset({3, 1, 2})) == "1, 2, 3"
    assert shown.shown_names(frozenset(f"t{i:04}" for i in range(2000)), limit=3) == (
        "`t0000` or `t0001` or `t0002` and 1997 more"
    )


def test_sorted_names_orders_texts_first_then_the_rest_by_their_text():
    class A:
        pass

    got = shown.sorted_names([10, "b", 2, A(), "a", 9, None])
    assert [type(x) for x in got[:2]] == [str, str] and got[:2] == ["a", "b"]
    assert [shown.plain_text(x) for x in got[2:]] == sorted(["10", "2", "9", "A", "None"])


# ---- the limits of plain data, on both sides -----------------------------------------------------------------


def test_plain_data_of_199_items_is_shown_and_of_200_is_its_types_name():
    assert shown.plain_text([0] * 199) == repr([0] * 199)
    assert shown.plain_text([0] * 200) == "list"
    assert shown.plain_text({i: i for i in range(99)}) == repr({i: i for i in range(99)})
    assert shown.plain_text({i: i for i in range(100)}) == "dict"


def _nest(levels: int, kind=list):
    value: object = 1
    for _ in range(levels):
        value = kind([value]) if kind is list else (value,)
    return value


@pytest.mark.parametrize("kind", [list, tuple])
def test_plain_data_12_levels_deep_is_shown_and_13_levels_deep_is_its_types_name(kind):
    """The value inside the innermost container is a level too."""
    assert shown.plain_text(_nest(11, kind)) == repr(_nest(11, kind))
    assert shown.plain_text(_nest(12, kind)) == repr(_nest(12, kind))
    assert shown.plain_text(_nest(13, kind)) == kind.__name__


def test_plain_data_of_2000_characters_is_shown_and_of_2001_is_its_types_name():
    assert shown.plain_text(["x" * 1996]) == repr(["x" * 1996]) and len(repr(["x" * 1996])) == 2000
    assert shown.plain_text(["x" * 1997]) == "list"
    assert shown.plain_text(["x" * 900, "y" * 900, "z"]) == repr(["x" * 900, "y" * 900, "z"])
    assert shown.plain_text(["x" * 1000, "y" * 1000]) == "list"


def test_nested_bytes_of_1000_are_shown_and_of_1001_are_the_lists_type_name():
    assert shown.plain_text([b"x" * 1000]) == repr([b"x" * 1000])
    assert shown.plain_text([b"x" * 1001]) == "list"
    assert (
        shown.plain_text(b"x" * 1000) == repr(b"x" * 1000)
        and shown.plain_text(b"x" * 1001) == "1001 bytes"
    )


def test_a_nested_int_of_200_bits_is_shown_and_of_201_bits_is_the_lists_type_name():
    assert shown.plain_text([2**199]) == repr([2**199]) and shown.plain_text([-(2**199)]) == repr(
        [-(2**199)]
    )
    assert shown.plain_text([2**200]) == "list" and shown.plain_text([-(2**200)]) == "list"


@pytest.mark.parametrize(
    "subclass",
    [HostileStr("a"), HostileInt(1), HostileFloat(1.5), type("S", (str,), {})("x")],
    ids=["str", "int", "float", "quiet str"],
)
def test_a_subclass_of_a_plain_kind_anywhere_in_plain_data_makes_it_its_types_name(subclass):
    TRIPWIRE.reset()
    assert shown.plain_text([subclass]) == "list" and shown.plain_text({"k": subclass}) == "dict"
    assert shown.plain_text((1, [subclass])) == "tuple"
    assert TRIPWIRE.count == 0


def test_the_count_of_a_shown_name_is_recognised_between_1001_and_20_digits_only():
    head = "h" * 1000
    assert shown.shown_name(head + "... (1001 characters)") == head + "... (1001 characters)"
    assert len(head + "... (1000 characters)") == 1021
    again = shown.shown_name(
        head + "... (1000 characters)"
    )  # a count not over 1000 is no shown name
    assert again == head + "... (1021 characters)"
    twenty = "1" + "0" * 19
    text = head + f"... ({twenty} characters)"
    assert shown.shown_name(text) == text
    twenty_one = "1" + "0" * 20
    text = head + f"... ({twenty_one} characters)"
    assert shown.shown_name(text) == head + f"... ({len(text)} characters)"


def test_the_digits_of_an_int_are_decided_at_4300_and_not_by_the_interpreter():
    assert shown.plain_text(10 ** (INT_DIGITS - 1)) == "1" + "0" * (INT_DIGITS - 1)
    assert shown.plain_text(10**INT_DIGITS) == f"an int of {INT_DIGITS + 1} digits"
    assert shown.plain_text(-(10 ** (INT_DIGITS - 1))) == "-1" + "0" * (INT_DIGITS - 1)


# ---- escaping ----------------------------------------------------------------------------------------------

# the A6c-3 review widened the set to every character `str.isprintable` rejects (it was the control, bidirectional
# and surrogate classes only: a no-break space, a soft hyphen, a zero-width space, a byte-order mark, a private-use
# or an unassigned code point were shown raw)
ESCAPED = {c for c in range(0x110000) if not chr(c).isprintable()}


def _expected(code: int) -> str:
    ch = chr(code)
    return ascii(ch)[1:-1] if code in ESCAPED else ch


def test_every_class_of_unsafe_character_is_written_as_python_writes_it_and_no_other_changes():
    chars = [c for c in range(0x110000) if c != 0x5C]  # the backslash is below
    text = "".join(chr(c) for c in chars)
    want = "".join(_expected(c) for c in chars)
    assert shown.plain_text(text) == want


@pytest.mark.parametrize(
    ("raw", "shown_as"),
    [
        ("\n", "\\n"),
        ("\t", "\\t"),
        ("\r", "\\r"),
        ("\x00", "\\x00"),
        ("\x1b", "\\x1b"),
        ("\x7f", "\\x7f"),
        ("\x85", "\\x85"),
        ("\u2028", "\\u2028"),
        ("\u2029", "\\u2029"),
        ("\u202e", "\\u202e"),
        ("\u200f", "\\u200f"),
        ("\u2066", "\\u2066"),
        ("\ud800", "\\ud800"),
        ("\udfff", "\\udfff"),
    ],
)
def test_the_named_characters_are_written_in_their_backslash_forms(raw, shown_as):
    assert shown.plain_text("a" + raw + "b") == "a" + shown_as + "b"
    assert shown.bounded_text("a" + raw + "b") == "a" + shown_as + "b"
    assert shown.shown_name("a" + raw + "b") == "a" + shown_as + "b"
    assert shown.quoted("a" + raw + "b") == "`a" + shown_as + "b`"
    assert shown.shown_names([raw]) == "`" + shown_as + "`"
    assert shown.joined([raw, raw]) == shown_as + ", " + shown_as
    assert shown.shown_repr("a" + raw + "b") == "'a" + shown_as + "b'"


def test_ordinary_text_letters_emoji_and_the_backslash_are_unchanged():
    for text in (
        "plain",
        "caf\u00e9",
        "\u4e2d\u6587",
        "\U0001f600",
        "a\\b",
        "\\n",
        "\\x1b",
        " ~",
    ):
        assert shown.plain_text(text) == text and shown.shown_name(text) == text, text


def test_the_escaping_is_for_display_and_is_not_one_to_one_but_it_is_idempotent():
    assert (
        shown.plain_text("\n") == shown.plain_text("\\n") == "\\n"
    )  # not reversible: the backslash is not doubled
    for text in ("a\nb", "\x00\u2028\ud800", "x" * 5000 + "\n", "\u202e" * 600):
        once = shown.shown_name(text)
        assert shown.shown_name(once) == once, text
        assert shown.plain_text(shown.plain_text(text)) == shown.plain_text(text)
        once = shown.bounded_text(text)
        assert shown.bounded_text(once) == once, text


def test_the_bound_counts_the_escaped_text_for_a_name():
    assert shown.shown_name("\n" * 500) == "\\n" * 500  # 1000 characters once escaped
    assert shown.shown_name("\n" * 501) == "\\n" * 500 + "... (1002 characters)"
    assert (
        shown.shown_name("\n" * sizes.LONG_TEXT)
        == "\\n" * 500 + f"... ({2 * sizes.LONG_TEXT} characters)"
    )


def test_the_bound_counts_the_escaped_text_for_a_text():
    assert shown.bounded_text("\n" * 2000) == "\\n" * 2000
    assert (
        shown.bounded_text("\n" * 2001) == "\\n" * 1950 + "... (first 3900 shown, 4002 characters)"
    )


def test_a_cut_never_falls_inside_an_escape_sequence():
    name = shown.shown_name("a" * 999 + "\x1b")  # the escape would run from character 999 to 1002
    assert name == "a" * 999 + "... (1003 characters)"
    text = shown.bounded_text(
        "a" * 3899 + "\u2028" + "b" * 200
    )  # the escape runs from 3899 to 3904
    assert text == "a" * 3899 + "... (first 3899 shown, 4105 characters)"
    assert (
        shown.shown_name("a" * 996 + "\x1b" + "b" * 10)
        == "a" * 996 + "\\x1b" + "... (1010 characters)"
    )
    assert shown.shown_name("a" * 997 + "\x1b" + "b" * 10) == "a" * 997 + "... (1011 characters)"
    assert shown.shown_name(shown.shown_name("a" * 999 + "\x1b")) == name
    assert shown.bounded_text(text) == text


def test_a_name_that_is_a_type_or_an_enum_member_is_escaped_too():
    kind = type("a\nb\x1b", (), {})
    assert shown.plain_text(kind()) == "a\\nb\\x1b" and shown.type_name(kind()) == "a\\nb\\x1b"

    odd = enum.Enum("Odd", {"a\nb": 1})
    assert "\n" not in shown.plain_text(odd) and "\n" not in shown.shown_repr(odd(1))


def test_text_inside_plain_data_is_escaped_as_repr_escapes_it():
    assert shown.plain_text(["a\nb", {"k\t": "\u2028"}]) == repr(["a\nb", {"k\t": "\u2028"}])
    assert "\n" not in shown.plain_text(["a\nb"]) and "\u2028" not in shown.plain_text(["\u2028"])


def test_no_hostile_text_comes_out_with_a_character_that_is_unsafe_to_display():
    for text in ("\n" * 7, "\x1b[31m red", "line\u2028two", "\u202edrawer", "bad\ud800"):
        for fn in (
            shown.plain_text,
            shown.bounded_text,
            shown.shown_name,
            shown.quoted,
            shown.shown_repr,
        ):
            out = fn(text)
            assert not any(ord(c) in ESCAPED for c in out), (fn.__name__, text, out)
        assert not any(ord(c) in ESCAPED for c in shown.shown_names([text, [text]]))


# ---- one order for sorted_names: texts by the raw text, the rest after them by their text ------------------


def test_texts_sort_by_the_text_itself_whether_or_not_other_values_are_among_them():
    assert shown.sorted_names(["[", "\x01"]) == ["\x01", "["]
    assert shown.sorted_names(["[", "\x01", 1]) == ["\x01", "[", 1]
    assert shown.sorted_names(["b", "\n", "a", None, 3]) == ["\n", "a", "b", 3, None]
    assert shown.shown_names({"[", "\x01", 2}) == "`\\x01` or `[` or `2`"


# ---- a cut is never inside an escape, at every offset ----------------------------------------------------

RUNS = ["\x01", "\n", "\u202e", "\x85", "\ud800", "\u2028", "\x7f"]
_PARTIAL = re.compile(r"\\(?:x[0-9a-f]?|u[0-9a-f]{0,3})?$")


@pytest.mark.parametrize("char", RUNS, ids=[f"U+{ord(c):04X}" for c in RUNS])
def test_a_name_is_never_cut_inside_an_escape_at_any_offset(char):
    for offset in range(8):
        for width in (1, 2, 3):
            text = "a" * (1000 - offset) + char * width + "b" * 20
            got = shown.shown_name(text)
            head = got.split("... (", 1)[0] if got != text else got
            assert not _PARTIAL.search(head), (offset, width, head[-12:])
            assert shown.shown_name(got) == got


@pytest.mark.parametrize("char", RUNS, ids=[f"U+{ord(c):04X}" for c in RUNS])
def test_a_text_is_never_cut_inside_an_escape_at_any_offset(char):
    for offset in range(8):
        for width in (1, 2, 3):
            text = "a" * (3900 - offset) + char * width + "b" * 300
            got = shown.bounded_text(text)
            head = got.split("... (first", 1)[0]
            assert not _PARTIAL.search(head), (offset, width, head[-12:])
            assert shown.bounded_text(got) == got


# ---- a metaclass instance and a subclass of a collection go through the collection functions as one name ----


class DictSub(dict):
    def __iter__(self):
        TRIPWIRE.tick("DictSub.__iter__")
        raise RuntimeError("iter")


@pytest.mark.parametrize("fn", ["shown_names", "joined", "shown_list", "sorted_names"])
def test_a_metaclass_instance_passed_as_a_collection_runs_no_metaclass_method(fn):
    ARMED[0] = True
    TRIPWIRE.reset()
    try:
        got = attempt(getattr(shown, fn), WithMeta())
    finally:
        ARMED[0] = False
    assert not isinstance(got, Raised), got
    assert TRIPWIRE.count == 0, TRIPWIRE.names


def test_a_dict_subclass_is_one_name_and_not_read_as_its_keys():
    TRIPWIRE.reset()
    value = DictSub(a=1, b=2)
    assert shown.shown_names(value) == "`DictSub`" and shown.joined(value) == "DictSub"
    assert shown.shown_list(value) == "[DictSub]" and shown.sorted_names(value) == [value]
    assert shown.shown_names({"a": 1, "b": 2}) == "`a` or `b`"
    assert TRIPWIRE.count == 0, TRIPWIRE.names


# ---- a range and a dict view are counted by their length, not walked -----------------------------------------


def _within(seconds: float, fn, *args, **kwargs):
    """`fn(*args)`, or a `Raised` when it has not returned in `seconds` (a walk of a huge range is no answer)."""
    box: list = []
    worker = threading.Thread(target=lambda: box.append(attempt(fn, *args, **kwargs)), daemon=True)
    worker.start()
    worker.join(seconds)
    return box[0] if box else Raised(TimeoutError("not returned"))


def test_a_huge_range_or_a_dict_view_is_counted_and_not_walked():
    got = _within(2, shown.shown_names, range(10**12), limit=3)
    assert got == "`0` or `1` or `2` and 999999999997 more"
    assert (
        _within(2, shown.joined, range(10**30), limit=2) == "0, 1 and " + str(10**30 - 2) + " more"
    )
    count = len(range(5, 10**12, 3))
    assert (
        _within(2, shown.shown_list, range(5, 10**12, 3), limit=2)
        == f"[5, 8, and {count - 2} more]"
    )
    assert (
        shown.shown_names(range(0), limit=3) == ""
        and shown.shown_names(range(3, 0, -1)) == "`3` or `2` or `1`"
    )
    assert (
        _within(2, shown.joined, {i: 0 for i in range(1005)}.keys(), limit=2)
        == "0, 1 and 1003 more"
    )


def _endless():
    i = 0
    while True:
        yield i
        i += 1


def test_an_endless_generator_is_read_to_a_cap_and_the_rest_is_named_without_a_count():
    assert _within(5, shown.shown_names, _endless(), limit=3) == "`0` or `1` or `2` and more"
    assert _within(5, shown.joined, _endless(), limit=2) == "0, 1 and more"
    assert _within(5, shown.shown_list, _endless(), limit=2) == "[0, 1, and more]"
    got = _within(10, shown.sorted_names, _endless())
    assert not isinstance(got, Raised) and 1000 <= len(got) <= 2 * sizes.FAR_OVER_TEXT


def test_a_generator_within_the_cap_is_counted_as_before():
    assert shown.shown_names((i for i in range(10)), limit=3) == "`0` or `1` or `2` and 7 more"
    assert shown.joined((str(i) for i in range(1005)), limit=1000).endswith("and 5 more")


# ---- sorted_names reads at most the cap of any input and says when it cut ------------------------------------

SORT_CAP = 100_000


def _timed(fn, *args):
    start = time.perf_counter()
    got = _within(5, fn, *args)
    return got, time.perf_counter() - start


def test_sorted_names_of_a_huge_range_is_cut_at_the_cap_and_says_so_quickly():
    got, seconds = _timed(shown.sorted_names, range(10**12))
    assert not isinstance(got, Raised), got
    assert len(got) == SORT_CAP + 1 and got[-1] == f"and {10**12 - SORT_CAP} more", got[-1]
    assert seconds < budgets.seconds(1), seconds
    got, seconds = _timed(shown.sorted_names, range(10**12, 0, -1))
    assert not isinstance(got, Raised), got
    assert len(got) == SORT_CAP + 1 and got[-1] == f"and {10**12 - SORT_CAP} more", got[-1]
    assert seconds < budgets.seconds(1), seconds


def test_sorted_names_of_an_endless_generator_is_cut_and_the_rest_is_uncounted():
    got, seconds = _timed(shown.sorted_names, _endless())
    assert not isinstance(got, Raised), got
    assert len(got) == SORT_CAP + 1 and got[-1] == "and more", got[-1]
    assert seconds < budgets.seconds(1.5), seconds


@pytest.mark.parametrize(
    "make",
    [
        lambda: {i: 0 for i in range(SORT_CAP + SORT_CAP // 2)}.keys(),
        lambda: {i: 0 for i in range(SORT_CAP + SORT_CAP // 2)},
        lambda: list(range(SORT_CAP + SORT_CAP // 2)),
        lambda: tuple(range(SORT_CAP + SORT_CAP // 2)),
        lambda: {f"s{i:06}" for i in range(SORT_CAP + SORT_CAP // 2)},
        lambda: frozenset(f"s{i:06}" for i in range(SORT_CAP + SORT_CAP // 2)),
    ],
    ids=["dict view", "dict", "list", "tuple", "set", "frozenset"],
)
def test_sorted_names_of_a_sized_collection_over_the_cap_is_cut_and_counted(make):
    got, seconds = _timed(shown.sorted_names, make())
    assert not isinstance(got, Raised), got
    assert len(got) == SORT_CAP + 1 and got[-1] == f"and {SORT_CAP // 2} more", got[-1]
    assert seconds < budgets.seconds(2), seconds


def test_sorted_names_of_a_set_over_the_cap_keeps_its_least_names():
    got = shown.sorted_names({f"s{i:06}" for i in range(SORT_CAP + SORT_CAP // 2)})
    assert got[:-1] == [f"s{i:06}" for i in range(SORT_CAP)]


def test_sorted_names_of_what_is_within_the_cap_has_no_marker_entry():
    assert shown.sorted_names(range(3, 0, -1)) == [1, 2, 3]
    assert shown.sorted_names({"b", "a"}) == ["a", "b"]
    assert shown.sorted_names(list(range(SORT_CAP))) == sorted(range(SORT_CAP), key=str)
    assert shown.sorted_names(list(range(SORT_CAP + 1)))[-1] == "and 1 more"


# ---- the module itself -------------------------------------------------------------------------------------


def test_a_million_names_in_a_set_are_read_in_about_a_second():
    start = time.perf_counter()
    got = shown.shown_names(frozenset(f"t{i}" for i in range(3 * SORT_CAP)), limit=1000)
    assert time.perf_counter() - start < 3
    assert got.endswith(f"and {3 * SORT_CAP - 1000} more")


def test_the_module_carries_no_work_package_id_and_every_noqa_gives_its_reason():
    source = inspect.getsource(helper())
    assert "WP6" not in source and "WP5" not in source
    for line in source.splitlines():
        if "noqa" in line:
            assert "(" in line.split("noqa", 1)[1], line
