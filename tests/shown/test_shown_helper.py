"""WP6b-1 A6c: the one bounded-text helper (`byoo.shown`), its numbers and its safe formatter (ACE 22 Dec
13:27, 13:38, 13:43). The numbers are the ACE's; the formatter never raises and never runs a method of its value.
"""

from __future__ import annotations

import time

import pytest
from shown_api import (
    bounded_text,
    helper,
    plain_text,
    quoted,
    shown,
    shown_name,
    shown_names,
    shown_repr,
)
from shown_hostile import (
    HOSTILE,
    NAMES,
    REPR_SLEEP,
    TRIPWIRE,
    HostileFloat,
    HostileInt,
    HostileStr,
)
from support import budgets, sizes

from byoo.shown import ENTRIES, INT_DIGITS


def test_the_numbers_are_the_aces():
    assert (shown.TEXT_BOUND, shown.TEXT_SHOWN, shown.NAME_SHOWN, shown.ENTRIES) == (
        4000,
        3900,
        1000,
        1000,
    )
    assert shown.INT_DIGITS == 4300
    # the numbers of the bound of a refusal belong to the module that bounds one, and are defined only there
    for name in ("NODES", "DEPTH", "INT_BITS", "REFUSAL_BYTES"):
        assert not hasattr(helper(), name), name


def test_the_helper_imports_nothing_of_byoo_so_the_surface_may_import_it_without_a_cycle():
    import ast
    import inspect

    tree = ast.parse(inspect.getsource(helper()))
    imported = {
        (n.module if isinstance(n, ast.ImportFrom) else a.name).split(".")[0]
        for n in ast.walk(tree)
        if isinstance(n, (ast.Import, ast.ImportFrom))
        for a in (n.names if isinstance(n, ast.Import) else [n])
        if not (isinstance(n, ast.ImportFrom) and n.level)
    }
    assert "byoo" not in imported


# ---- the three cuts


def test_a_text_is_whole_up_to_4000_characters_and_cut_beyond_to_3900_and_its_length():
    assert bounded_text("x" * 4000) == "x" * 4000
    assert bounded_text("x" * 4001) == "x" * 3900 + "... (first 3900 shown, 4001 characters)"
    assert (
        bounded_text("x" * sizes.FAR_OVER_TEXT)
        == "x" * 3900 + f"... (first 3900 shown, {sizes.FAR_OVER_TEXT} characters)"
    )
    assert bounded_text("") == ""


def test_a_name_is_whole_up_to_1000_characters_and_cut_beyond_to_1000_and_its_length():
    assert shown_name("n" * 1000) == "n" * 1000
    assert shown_name("n" * 1001) == "n" * 1000 + "... (1001 characters)"
    assert (
        shown_name("n" * sizes.FAR_OVER_TEXT)
        == "n" * 1000 + f"... ({sizes.FAR_OVER_TEXT} characters)"
    )
    assert quoted("n" * 1001) == "`" + "n" * 1000 + "... (1001 characters)`"


def test_names_are_listed_in_backticks_up_to_1000_then_and_n_more():
    assert shown_names(["a", "b"]) == "`a` or `b`"
    assert shown_names(["a", "b", "c"], sep=", ") == "`a`, `b`, `c`"
    assert shown_names([]) == ""
    long = shown_names([f"t{i}" for i in range(1002)])
    assert long.startswith("`t0` or `t1` or ") and long.endswith("`t999` and 2 more")
    assert shown_names([f"t{i}" for i in range(1000)]).endswith("`t999`")
    assert "more" not in shown_names([f"t{i}" for i in range(1000)])


def test_names_are_joined_as_names_up_to_1000_then_and_n_more():
    assert shown.joined(["a", "b", "c"]) == "a, b, c"
    assert shown.joined(["a", "b"], " | ") == "a | b"
    assert shown.joined([]) == ""
    assert shown.joined(["x" * 1001]) == "x" * 1000 + "... (1001 characters)"
    got = shown.joined([f"t{i}" for i in range(1002)])
    assert got.endswith("t999 and 2 more") and got.count(", ") == 999
    assert shown.joined([f"t{i}" for i in range(1000)]).endswith("t999")
    assert shown.joined(["a", "b", "c"], limit=2) == "a, b and 1 more"
    assert shown.joined(7) == "7" and shown.joined(object()) == "object"
    assert shown.joined("abc") == "abc" and shown.joined(None) == "None"


def test_a_list_of_names_is_written_as_repr_writes_it_up_to_1000_then_and_n_more():
    assert shown.shown_list(["a", "b"]) == "['a', 'b']"
    assert shown.shown_list(("a", "b"), "()") == "('a', 'b')"
    assert shown.shown_list(("a",), "()") == "('a',)"
    assert shown.shown_list([]) == "[]" and shown.shown_list((), "()") == "()"
    assert shown.shown_list(["q" * 1001]) == repr(["q" * 1000 + "... (1001 characters)"])
    got = shown.shown_list([f"t{i}" for i in range(1002)])
    assert got.endswith("'t999', and 2 more]") and got.startswith("['t0', 't1', ")
    assert shown.shown_list(["a", "b", "c"], limit=2) == "['a', 'b', and 1 more]"
    assert shown.shown_list(5) == "[5]" and shown.shown_list("ab") == "['ab']"


def test_names_are_sorted_as_texts_with_the_rest_after_by_their_text_and_nothing_raises():
    assert shown.sorted_names({"b", "a", "c"}) == ["a", "b", "c"]
    assert shown.sorted_names(["b", 1, "a", None]) == ["a", "b", 1, None]
    assert shown.sorted_names([]) == []
    assert shown.sorted_names(5) == [5] and shown.sorted_names("ab") == ["ab"]
    assert shown.sorted_names([10, 2, 9]) == [
        10,
        2,
        9,
    ]  # numbers sort by their text, as the docstring says
    TRIPWIRE.reset()
    shown.sorted_names([HostileStr("a"), "b", HostileInt(1)])
    assert TRIPWIRE.count == 0, TRIPWIRE.names


def test_a_hundred_thousand_names_are_listed_in_well_under_a_second():
    start = time.perf_counter()
    text = shown_names(frozenset(f"t{i}" for i in range(100_000)))
    assert time.perf_counter() - start < budgets.seconds(1)
    assert text.endswith(f"and {100_000 - ENTRIES} more") and len(text) < 20_000


def test_each_name_of_a_list_is_shown_as_a_name():
    text = shown_names(["a", "b" * 1001])
    assert text == "`a` or `" + "b" * 1000 + "... (1001 characters)`"


# ---- the safe formatter: the text of a plain scalar, the type's name for anything else


@pytest.mark.parametrize(
    ("value", "text"),
    [
        ("abc", "abc"),
        ("", ""),
        (7, "7"),
        (-7, "-7"),
        (0, "0"),
        (1.5, "1.5"),
        (float("nan"), "nan"),
        (float("inf"), "inf"),
        (float("-inf"), "-inf"),
        (-0.0, "-0.0"),
        (True, "True"),
        (False, "False"),
        (None, "None"),
        ([1], "[1]"),
        ((1,), "(1,)"),
        ({1: 2}, "{1: 2}"),
        ({1}, "set"),
        (frozenset(), "frozenset"),
        (b"abc", "b'abc'"),
        (b"x" * 1001, "1001 bytes"),
        (bytearray(b"a"), "1 bytes"),
        (bytearray(sizes.HUGE_TEXT), f"{sizes.HUGE_TEXT} bytes"),
        (object(), "object"),
        (len, "builtin_function_or_method"),
        (int, "type"),
    ],
)
def test_the_exact_types_text_for_scalars_and_the_types_name_for_anything_else(value, text):
    assert plain_text(value) == text
    assert shown_name(value) == text


def test_an_int_of_4300_digits_is_written_and_one_of_4301_is_named_by_its_digits():
    assert plain_text(10 ** (INT_DIGITS - 1)) == "1" + "0" * (INT_DIGITS - 1)
    assert plain_text(10**INT_DIGITS) == f"an int of {INT_DIGITS + 1} digits"
    assert plain_text(10 ** (INT_DIGITS - 1) - 1) == "9" * (INT_DIGITS - 1)
    assert (
        plain_text(10**INT_DIGITS - 1) == "9" * INT_DIGITS
    )  # 4300 digits: the limit itself is written
    assert plain_text(-(10**INT_DIGITS)) == f"an int of {INT_DIGITS + 1} digits"
    assert plain_text(sizes.PAST_INT_DIGITS) == f"an int of {INT_DIGITS + 701} digits"
    assert plain_text(sizes.PAST_INT_DIGITS - 1) == f"an int of {INT_DIGITS + 700} digits"
    assert plain_text(10**100_000) == "an int of 100001 digits"
    assert plain_text(1 << 100_000) == "an int of 30103 digits"


def test_an_int_is_decided_by_this_limit_and_not_the_interpreters(monkeypatch):
    """Python's own limit may be 0 (none) or lower: the text is the same."""
    import sys

    old = sys.get_int_max_str_digits()
    try:
        sys.set_int_max_str_digits(0)
        assert plain_text(sizes.PAST_INT_DIGITS) == f"an int of {INT_DIGITS + 701} digits"
        sys.set_int_max_str_digits(640)
        assert plain_text(10**1000) == "an int of 1001 digits"  # never raises, whatever the limit
    finally:
        sys.set_int_max_str_digits(old)


def test_a_list_nested_100000_deep_is_named_and_raises_nothing():
    x: list = []
    for _ in range(100_000):
        x = [x]
    assert plain_text(x) == "list" and shown_name(x) == "list" and bounded_text(x) == "list"


def test_a_subclass_of_a_built_in_kind_is_its_types_name_and_no_method_of_it_runs():
    """The ACE's ruling (22 Dec 18:37): only the exact built-in kinds are written as they are; a subclass, a
    list or dict subclass among them, shows its type's name."""
    TRIPWIRE.reset()
    assert plain_text(HostileStr("abc")) == "HostileStr"
    assert plain_text(HostileInt(7)) == "HostileInt"
    assert plain_text(HostileFloat(1.5)) == "HostileFloat"
    assert plain_text(HostileInt(sizes.PAST_INT_DIGITS)) == "HostileInt"
    assert shown_name(HostileStr("n" * 1001)) == "HostileStr"
    assert shown_repr(HostileStr("a'b")) == "HostileStr"
    assert plain_text(["a", HostileStr("b")]) == "list"
    assert plain_text(type("L", (list,), {})(["a"])) == "L"
    assert plain_text(type("D", (dict,), {})(a=1)) == "D"
    assert TRIPWIRE.count == 0, TRIPWIRE.names


def test_an_enum_member_is_its_own_text():
    import enum

    class K(enum.StrEnum):
        A = "alpha"

    class P(enum.Enum):
        X = 1

    assert plain_text(K.A) == "alpha" and plain_text(P.X) == "P.X"
    assert shown_repr(P.X) == "<P.X: 1>"


def test_a_member_of_an_enumeration_with_its_own_str_or_repr_is_its_types_name():
    import enum

    class Loud(enum.Enum):
        A = 1

        def __str__(self):
            TRIPWIRE.tick("Loud.__str__")
            raise RuntimeError("str")

        def __repr__(self):
            TRIPWIRE.tick("Loud.__repr__")
            raise RuntimeError("repr")

    TRIPWIRE.reset()
    assert (
        plain_text(Loud.A) == "Loud"
        and shown_repr(Loud.A) == "Loud"
        and shown_name(Loud.A) == "Loud"
    )
    assert TRIPWIRE.count == 0


def test_a_repr_is_a_quoted_bounded_text_for_text_and_as_written_for_a_scalar():
    assert shown_repr("a") == "'a'" and shown_repr(5) == "5" and shown_repr(None) == "None"
    assert shown_repr("q" * 1001) == repr("q" * 1000 + "... (1001 characters)")
    assert shown_repr([1]) == "[1]" and shown_repr(["T3"]) == "['T3']"


PLAIN = [
    [],
    (),
    (1,),
    (1, 2),
    {},
    {"a": 1, "b": [None, True, 2.5, ("x",)]},
    ["it's", 'say "hi"', "\n\t\x00", "\u4e2d\U0001f600", "\ud800"],
    [[[[1]]]],
    [float("inf"), -0.0, 10**50, -(10**50)],
]


@pytest.mark.parametrize("value", PLAIN, ids=lambda v: repr(v)[:30])
def test_plain_data_is_shown_exactly_as_repr_shows_it(value):
    assert plain_text(value) == repr(value) and shown_repr(value) == repr(value)


def test_nan_inside_a_list_is_shown_as_repr_shows_it():
    assert plain_text([float("nan")]) == "[nan]"


def test_data_too_big_or_too_deep_or_not_plain_is_shown_by_its_types_name():
    deep: list = []
    for _ in range(13):
        deep = [deep]
    assert plain_text(deep) == "list"
    assert plain_text(["x" * 3000]) == "list" and plain_text(list(range(300))) == "list"
    assert (
        plain_text([object()]) == "list"
        and plain_text({"k": b"v"}) == "{'k': b'v'}"
        and plain_text({"k": object()}) == "dict"
    )
    assert plain_text([HostileStr("a")]) == "list" and plain_text([sizes.PAST_INT_DIGITS]) == "list"
    cyc: list = []
    cyc.append(cyc)
    assert plain_text(cyc) == "list" and plain_text({"a": cyc}) == "dict"


@pytest.mark.parametrize("label", list(HOSTILE))
def test_the_formatter_never_raises_never_runs_a_method_and_is_quick(label):
    value = HOSTILE[label]()
    TRIPWIRE.reset()
    start = time.perf_counter()
    for fn in (plain_text, bounded_text, shown_name, quoted, shown_repr):
        out = fn(value)
        assert type(out) is str
    # capped below the `REPR_SLEEP` seconds a call of `SleepyRepr`'s repr takes, so that no factor lets one through
    assert time.perf_counter() - start < min(budgets.seconds(2), REPR_SLEEP), label
    assert len(bounded_text(value)) <= 4000
    assert len(shown_name(value)) <= 1100
    assert TRIPWIRE.count == 0, (label, TRIPWIRE.names)


@pytest.mark.parametrize("label", list(NAMES))
def test_a_name_is_always_a_plain_str_of_bounded_length(label):
    out = shown_name(NAMES[label]())
    assert type(out) is str and len(out) <= 1100


def test_showing_a_shown_name_again_changes_nothing_and_a_look_alike_is_still_cut():
    once = shown_name("a" * sizes.HUGE_TEXT)
    assert once == "a" * 1000 + f"... ({sizes.HUGE_TEXT} characters)" and shown_name(once) == once
    assert shown_name(shown_name("b" * 1001)) == "b" * 1000 + "... (1001 characters)"
    # a text that only looks shown (the wrong length, the count of a short text, a huge count) is cut as any other
    for fake in (
        "c" * 1000 + "... (5000 characters)" + "d" * 10,
        "e" * 1000 + "... (999 characters)",
        "f" * 1000 + "... (" + "9" * 5000 + " characters)",
        "g" * 1100 + "... (1100 characters)",
    ):
        got = shown_name(fake)
        assert (
            got != fake
            and got.startswith(fake[:1000])
            and got.endswith(f"({len(fake)} characters)")
        )
