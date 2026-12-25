"""`byoo.kinds_of`, the rules the parts of the base share when a call is handed a value by hand (WP6b-A14f-1): a str
kind is read as its plain characters and no method of the value runs; "none given" is none or an empty builtin; many
reasons are joined into a text of at most the bound, whole data kept elsewhere; a raise of an operation becomes a
bounded line of a class that the old `except` still catches, and a raise of a collaborator's own code is told apart.
"""

from __future__ import annotations

import enum
import sys
import types
from collections import deque
from pathlib import Path
from typing import ClassVar

import pytest

from byoo.kinds_of import bounded_lines, is_empty, kept_as, raised_by, str_kind_text
from byoo.shown import TEXT_BOUND

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))  # tests/ is not a package

from platform_probes import os_error_for


class Loud(str):
    """A str kind whose methods would tick if anything ran them."""

    ticks: ClassVar[list[str]] = []

    def __str__(self):
        Loud.ticks.append("str")
        return "loud"

    def __eq__(self, other):
        Loud.ticks.append("eq")
        return True

    __hash__ = str.__hash__

    def __repr__(self):
        Loud.ticks.append("repr")
        return "loud"


class Tint(str, enum.Enum):
    RED = "red"


@pytest.mark.parametrize(
    ("value", "text"),
    [("a", "a"), ("", ""), (Loud("abc"), "abc"), (Tint.RED, "red"), (str.__new__(Loud, "é"), "é")],
    ids=["str", "empty", "subclass with methods", "str enum", "unicode subclass"],
)
def test_a_str_kind_is_its_plain_characters_and_no_method_of_it_runs(value, text):
    Loud.ticks.clear()
    assert str_kind_text(value) == text
    assert type(str_kind_text(value)) is str
    assert Loud.ticks == []


@pytest.mark.parametrize(
    "value", [None, 5, b"a", ["a"], ("a",), {"a"}, object(), types.SimpleNamespace()]
)
def test_anything_that_is_no_str_kind_has_no_text(value):
    assert str_kind_text(value) is None


@pytest.mark.parametrize(
    "value", [None, 0, 0.0, False, "", b"", bytearray(), [], (), {}, set(), frozenset()]
)
def test_none_and_the_empty_builtins_are_empty(value):
    assert is_empty(value) is True


class Falsy:
    ticks = 0

    def __bool__(self):
        Falsy.ticks += 1
        return False


@pytest.mark.parametrize(
    "value",
    [1, "a", [0], (None,), {"a": 1}, Falsy(), deque(), range(0), True, types.SimpleNamespace()],
)
def test_anything_else_is_not_empty_and_no_method_of_it_runs(value):
    Falsy.ticks = 0
    assert is_empty(value) is False
    assert Falsy.ticks == 0


def test_lines_that_fit_are_all_shown_one_to_a_line():
    assert bounded_lines(["a", "b", 3], "reasons") == "a\nb\n3"
    assert bounded_lines([], "reasons") == ""
    assert bounded_lines(["a", "b"], "reasons", sep="; ") == "a; b"


@pytest.mark.parametrize("n", [999, 1000, 1001, 5000])
def test_lines_that_do_not_fit_are_named_by_their_count_in_a_last_line(n):
    parts = [f"RR-1: found {k}; where somewhere; required something" for k in range(n)]
    text = bounded_lines(parts, "reasons")
    assert len(text) <= TEXT_BOUND
    *lines, last = text.split("\n")
    assert lines == parts[: len(lines)]
    assert last == f"... ({n - len(lines)} more reasons)"
    assert 0 < len(lines) < n


def test_a_single_line_longer_than_the_bound_is_cut_to_what_fits_and_the_rest_are_counted():
    text = bounded_lines(["x" * 10**6, "y", "z"], "reasons")
    assert len(text) <= TEXT_BOUND
    assert text.endswith("... (2 more reasons)")
    assert text.startswith("xxxx")
    assert len(bounded_lines(["x" * 10**6], "reasons")) <= TEXT_BOUND


def test_only_the_lines_that_are_shown_are_read():
    class Costly:
        reads = 0

        def __str__(self):
            Costly.reads += 1
            return "c" * 1000

    bounded_lines([Costly() for _ in range(2000)], "reasons")
    assert Costly.reads <= 6


def test_an_operation_of_the_caller_is_told_from_a_raise_of_a_collaborator():
    def collaborator():
        raise TypeError("its own")

    def of_the_operation():
        try:
            nothing = None
            return nothing()  # type: ignore[misc]
        except TypeError as error:
            return raised_by(error)

    def of_the_collaborator():
        try:
            collaborator()
        except TypeError as error:
            return raised_by(error)

    def through_one_helper():
        def helper():
            five = 5
            return five()  # type: ignore[operator]

        try:
            helper()
        except TypeError as error:
            return raised_by(error), raised_by(error, 2)

    assert of_the_operation() is True
    assert of_the_collaborator() is False
    assert through_one_helper() == (False, True)


def test_an_error_kept_is_of_the_class_of_the_old_one_and_of_the_classes_asked_with_a_bounded_text():
    try:
        {}["k" * 10**6]
    except KeyError as old:
        new = kept_as(old, "bounded", ValueError)
    assert isinstance(new, KeyError)
    assert isinstance(new, ValueError)
    assert str(new) == "bounded"
    assert new.args == ("bounded",)
    assert type(new).__name__ == "KeyError"


def test_an_os_error_keeps_its_fields_and_a_parser_error_keeps_its_class(tmp_path):
    import configparser

    old = os_error_for(tmp_path / "no-such-file")  # the platform's own error for a missing file
    new = kept_as(old, "gone")
    assert isinstance(new, FileNotFoundError)
    assert (new.errno, new.filename) == (old.errno, old.filename)
    assert str(new) == "gone"
    parser = configparser.Error("long " * 100)
    assert isinstance(kept_as(parser, "short"), configparser.Error)
    assert str(kept_as(parser, "short")) == "short"
