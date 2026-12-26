"""The named codecs' exact-kind check answers as the base's does.

The named codecs import nothing but the standard library (R-4, `test_named_forms.py`), so `byoo_surface.forms` keeps
its own check of whether a type is one of a few kinds, beside the base's `byoo.kinds_of.kind_among`. Both compare by
identity, never by membership or `==`: those ask the type's own `__eq__`, which its metaclass defines, so a class
could say it is a tuple or a number.

For each value of the impostor catalogue and of each real kind, and for each set of kinds the surface asks about, the
two checks give the same answer; a value of a real kind is among the kinds that list its type and no others; and
neither check runs a method of the value or of its metaclass.
"""

from __future__ import annotations

from typing import Any

import pytest
from byoo_surface import forms
from support.hostile import CALLS, IMPOSTORS, quiet

from byoo.kinds_of import kind_among

# the sets of kinds the base and the surface ask about by a value's exact type
KINDS: list[tuple[type, ...]] = [
    (list, tuple),
    (int, float),
    (int, float, bool, type(None)),
    (set, frozenset),
    (list, tuple, dict, set, frozenset),
    (dict,),
    (str,),
]

# a value of each real kind, and the kind it is
REAL: dict[str, tuple[Any, type]] = {
    "none": (None, type(None)),
    "a bool": (True, bool),
    "an int": (1, int),
    "a float": (1.5, float),
    "a str": ("x", str),
    "bytes": (b"x", bytes),
    "a list": ([1], list),
    "a tuple": ((1,), tuple),
    "a dict": ({"a": 1}, dict),
    "a set": ({1}, set),
    "a frozenset": (frozenset({1}), frozenset),
}

POSING = "an object of a kind whose metaclass says it equals every kind"


def answers(value: Any) -> list[tuple[bool, bool]]:
    """For each set of kinds, the surface's answer and the base's, for the type of `value`; no method may run."""
    quiet()
    got = [
        (forms._kind_among(type(value), kinds), kind_among(type(value), kinds)) for kinds in KINDS
    ]
    assert CALLS == []
    return got


@pytest.mark.parametrize("name", list(IMPOSTORS))
def test_the_two_checks_agree_on_each_impostor(name: str) -> None:
    for surface, base in answers(IMPOSTORS[name]("x")):
        assert surface is base


def test_a_kind_whose_metaclass_says_it_equals_every_kind_is_none_of_them() -> None:
    value = IMPOSTORS[POSING]("x")
    assert type(value) == list and type(value) in (int, float)  # the metaclass says so
    assert answers(value) == [(False, False)] * len(KINDS)


@pytest.mark.parametrize("name", list(REAL))
def test_a_value_of_a_real_kind_is_among_exactly_the_kinds_that_list_it(name: str) -> None:
    value, kind = REAL[name]
    expected = [kind in kinds for kinds in KINDS]  # a builtin type's `==` is its identity
    assert answers(value) == [(e, e) for e in expected]
