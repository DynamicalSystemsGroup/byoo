"""The fishery played against the shape check (6.1 (c)): C-K2.3, C-B5.9 and C-P1.13.

A game may declare the shape of each kind of fact. The state check reads it: a move whose update gives a fact a value
of the wrong shape is refused as not admissible, and a condition that reads a fact an observation gave such a value
reads as cannot be determined; each names the fact and the shape found, never the value. A game that declares no
shape plays as before.
"""

from __future__ import annotations

from dataclasses import fields, replace
from decimal import Decimal

from functional.base import Permissible, Read
from logical.declarations import GameDeclaration

from contract_examples.fishery import CASE, START, UPDATES, Run, fishery

SHAPES = {k: float for k in ("stock", "catch", "quota", "stock_sonar", "stock_trawl")}
"""Every fact of the bay is a real number."""


def as_decimal(state, params, time) -> dict:
    """A planted move update: the harvest's, with the catch given as a decimal, a value of the wrong shape."""
    return {
        "catch": Decimal(str(state["catch"] + params["haul"])),
        "stock": max(0.0, state["stock"] - params["haul"]),
    }


def as_none(state, params, time) -> dict:
    """A planted move update: the harvest's, with the catch given as None, a value of the wrong shape."""
    return {"catch": None, "stock": max(0.0, state["stock"] - params["haul"])}


def planted(*, shapes=True, update=None, **more) -> GameDeclaration:
    """The fishery with its facts' shapes declared (or not), ``more`` overriding some, and its harvest's update
    planted where given."""
    decl = fishery()
    if update is not None:
        decl = replace(decl, updates=replace(UPDATES, moves={"harvest": update}))
    return replace(decl, shape={**SHAPES, **more}) if shapes else decl


def harvest(decl: GameDeclaration, **start):
    """Open the season on a bay starting at ``start`` and harvest three; the decision."""
    run = Run(decl, {**START, **start})
    run.do("open_season")
    return run.do("harvest", params={"haul": 3.0})["decide.decision"]


def refusals(d) -> set:
    """The refusals of a decision as (kind, name) pairs; none for a permissible decision."""
    return {kn for _, kinds, names in getattr(d, "refusals", ()) for kn in zip(kinds, names)}


def test_a_move_whose_update_gives_a_value_of_the_wrong_shape_is_refused_naming_the_fact_and_the_shape_not_the_value():
    """C-K2.3, C-B5.9: the catch given as a decimal where the catch is a real is not admissible."""
    d = harvest(planted(update=as_decimal))
    assert refusals(d) == {("not admissible", "catch")}
    why = d.reasons["catch"]
    assert "'catch'" in why and "Decimal" in why and "3" not in why


def test_a_value_of_the_wrong_shape_an_observation_gave_reads_as_cannot_be_determined_with_that_reason():
    """C-K2.3, C-B5.9: a quota observed as true, read by the MUST guard ``under_quota``, refuses as cannot be determined."""
    d = harvest(planted(), quota=True)
    assert refusals(d) == {("cannot be determined", "under_quota")}
    why = d.reasons["under_quota"]
    assert "'quota'" in why and "bool" in why and "True" not in why


def test_a_value_of_the_right_shape_is_admitted_as_with_no_shape_declared():
    """C-K2.3, C-B5.9: a declared shape that every value meets changes nothing."""
    assert "shape" in {f.name for f in fields(GameDeclaration)}
    shaped, plain = harvest(planted()), harvest(planted(shapes=False))
    assert type(shaped) is type(plain) is Permissible and shaped.reasons == {}


def test_a_game_that_declares_no_shape_is_unchanged():
    """The shape is optional, and none is declared by default: the planted values play as before the check."""
    default = {f.name: f for f in fields(GameDeclaration)}.get("shape")
    assert default is not None and default.default_factory() == {}
    assert fishery().shape == {}
    assert refusals(harvest(planted(shapes=False, update=as_decimal))) == set()
    assert refusals(harvest(planted(shapes=False), quota=True)) == {
        ("not admissible", "under_quota")
    }  # a catch of 3 against a quota read as true: compared as a value, as before


def test_each_update_applies_a_value_of_the_wrong_shape_as_given_and_the_state_check_refuses_it():
    """C-P1.13: no refusal arises at an update; the move is refused, and the observed value cannot be determined."""
    decl = planted(update=as_decimal)
    given = decl.writes("harvest", {"haul": 3.0}, {"stock": 40.0, "catch": 0.0}, 1)
    assert given["catch"] == Decimal("3.0")
    borne, _ = decl.bearing({(CASE, "stock_sonar"): Read("forty", 1, "sonar", 0)})
    assert borne[(CASE, "stock")].value == "forty"
    d = harvest(decl, quota=True)
    assert refusals(d) == {("not admissible", "catch"), ("cannot be determined", "under_quota")}
    assert "Decimal" in d.reasons["catch"] and "bool" in d.reasons["under_quota"]


def test_an_integer_is_a_real_and_a_truth_value_is_never_a_number():
    """C-K2.3: the integer 10 under a real shape is admitted; true under an integer shape is refused, naming the
    fact and the shape found."""
    assert type(harvest(planted(), quota=10)) is Permissible
    d = harvest(planted(quota=int), quota=True)
    assert refusals(d) == {("cannot be determined", "under_quota")}
    why = d.reasons["under_quota"]
    assert "'quota'" in why and "bool" in why and "True" not in why


def test_a_move_whose_update_gives_none_where_a_real_is_declared_is_refused_naming_the_fact_and_the_shape():
    """C-K2.3, C-B5.9: None is checked like any value."""
    d = harvest(planted(update=as_none))
    assert ("not admissible", "catch") in refusals(d)
    why = d.reasons["catch"]
    assert "'catch'" in why and "NoneType" in why
