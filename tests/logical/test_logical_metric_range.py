"""A metric's range has no default (C-P3.3), and what C-P3.5 and C-P3.8 leave to the game (R-11).

A metric declared with no range is refused, naming it. No potential is required, and one a game provides is a
function from its metrics to the nonnegative reals. A change of zero is admitted under an elementwise rule.
"""

from __future__ import annotations

import itertools
from dataclasses import fields

import pytest
from contract_examples.route_choice import ROUTES, TRAVELLERS, declaration, phi
from logical import oracles
from logical.declarations import GameDeclaration, Metric, Rule


def test_a_metric_declared_with_no_range_is_refused_naming_it():
    with pytest.raises(
        ValueError, match=r"C-P3\.3: the metric 'overcatch' declares no acceptable range"
    ):
        Metric("overcatch", ("catch", "quota"))


def test_a_metric_declared_with_a_range_of_zero_is_not_a_metric_with_none():
    assert Metric("overcatch", ("catch", "quota"), eps=0.0).eps == 0.0


def test_a_game_that_provides_no_potential_assembles():
    d = declaration()
    assert isinstance(d, GameDeclaration) and len(d.metric.metrics) == len(TRAVELLERS)


def test_a_game_that_provides_a_potential_assembles_and_the_declaration_has_no_slot_for_one():
    """C-P3.8: no potential is required or declared; the game's own is a function of its metrics' inputs to the reals."""
    states = [dict(zip(TRAVELLERS, rs, strict=True)) for rs in itertools.product(ROUTES, repeat=3)]
    assert "potential" not in {f.name for f in fields(GameDeclaration)}
    assert all(phi(state) >= 0 for state in states)


def test_a_change_of_zero_is_admitted_under_an_elementwise_rule_and_a_rise_is_not():
    rule = Rule("elementwise")
    assert oracles.rule_holds(rule, (0.0, 0.0, 0.0))
    assert oracles.rule_holds(rule, (0.0, -1.0, 0.0))
    assert not oracles.rule_holds(rule, (0.0, 0.5, 0.0))
