"""RR-67 (an aggregate over a derived value that an action writes): each part of the reason shows the constraint
and the action as the formatter shows a name, in the exact form of the text."""

from __future__ import annotations

from dataclasses import replace

import pytest

from byoo.coupling import Coupling, verify_couplings
from byoo.shown import shown_name

from .shelf import FACTS, TYPE

NAMES = {
    "plain": ("d1", "a1"),
    "newline": ("d\n1", "a\n1"),
    "esc": ("d\x1b1", "a\x1b1"),
    "bidi": ("d\u202e1", "a\u2066\u200f1"),
    "surrogate": ("d\ud8001", "a\ud8001"),
    "long": ("d" * 5000, "a" * 5000),
}


@pytest.mark.parametrize("label", NAMES)
def test_each_part_of_the_reason_shows_both_names_in_the_exact_form(label):
    constraint, action = NAMES[label]
    facts = replace(FACTS, derived=frozenset({constraint}), written_by={constraint: (action,)})
    agg = Coupling("ag", "aggregate", constraint, TYPE, "least advanced", tier="flag")
    (got,) = [r for r in verify_couplings((agg,), facts) if r.id == "RR-67"]
    c, a = shown_name(constraint), shown_name(action)
    assert got.found == f"{c} written by {a}"
    assert got.where == f"{c} and {a}"
    assert got.required == "a read-only derived value"
