"""The fishery played against the shape check (6.1 (c)): C-K2.3, C-B5.9 and C-P1.13.

A game may declare the shape of each kind of fact. The state check reads it: a move whose update gives a fact a value
of the wrong shape is refused as not admissible, and a condition that reads a fact an observation gave such a value
reads as cannot be determined; each names the fact and the shape found, never the value. A game that declares no
shape plays as before.
"""

from __future__ import annotations

from dataclasses import fields, replace
from decimal import Decimal

import pytest
from functional.base import Act, Belief, HeldState, Permissible, Pos, Read, UnknownFact, Unreadable
from logical import components, oracles
from logical.declarations import Coupling, GameDeclaration, Undetermined, with_declared_reads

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


def test_an_integer_under_a_real_shape_is_admitted():
    """C-K2.3: an integer counts as a real, so the integer 10 under a real shape is admitted."""
    assert type(harvest(planted(), quota=10)) is Permissible


def test_a_truth_value_under_an_integer_shape_cannot_be_determined_naming_the_fact_and_the_shape():
    """C-K2.3: a truth value is never a number, so true under an integer shape is refused, naming the fact and the
    shape found."""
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


def test_a_record_read_absent_under_a_declared_shape_is_an_unknown_fact_not_a_value_of_a_shape():
    """C-K2.3, C-P2.6: a quota with no record, read through the declared reads, leaves ``under_quota`` cannot be
    determined as an unknown fact; the reason names no shape."""
    decl = planted()
    world = {(CASE, k): (v, 1) for k, v in START.items() if k != "quota"}
    move = Act("harvest", CASE, {"haul": 3.0})
    i = {"move": move, "held": HeldState({CASE: Pos("open")}), "world": world}
    seen = with_declared_reads(lambda i: {"observation": {}}, decl, "records")(i)["observation"]
    assert (seen[(CASE, "quota")].value, seen[(CASE, "quota")].token) == (
        UnknownFact("an unknown fact: no record of 'quota'"),
        0,
    )
    i = {"move": move, "positions": {CASE: Pos("open")}, "afforded": True, "observation": seen}
    v = components.state_check(decl)(i)["verdict"]
    assert ("cannot be determined", "under_quota") in zip(v.kinds, v.names)
    assert v.reasons["under_quota"] == "an unknown fact: no record of 'quota'"


NO_CATCH = "an unknown fact: no record of 'catch'"


def checked(decl: GameDeclaration, fact: str, reason: str):
    """The state check's verdict on a harvest of three on the bay, ``fact`` the unknown mark with ``reason``."""
    seen = {**START, "stock_sonar": 40.0, "stock_trawl": 40.0, fact: UnknownFact(reason)}
    i = {"move": Act("harvest", CASE, {"haul": 3.0}), "positions": {CASE: Pos("open")}}
    obs = {(CASE, k): Read(v, 1, "records", 0) for k, v in seen.items()}
    return components.state_check(decl)(i | {"afforded": True, "observation": obs})["verdict"]


def over_unknown(decl: GameDeclaration, fact: str, reason: str):
    """The state check of a harvest of three on the bay, ``fact`` the unknown mark with ``reason``."""
    v = checked(decl, fact, reason)
    return v.kinds, v.names, dict(v.reasons)


def passed(state, params, time) -> dict:
    """A planted move update: the harvest's, passing the prior catch through."""
    return {"catch": state["catch"], "stock": state["stock"] - params["haul"]}


@pytest.mark.parametrize("coupled", [False, True])
@pytest.mark.parametrize(
    "update, shapes", [(None, False), (None, True), (passed, False), (passed, True)]
)
def test_an_update_that_reads_an_unknown_prior_leaves_what_the_move_writes_cannot_be_determined(
    update, shapes, coupled
):
    """C-P2.6: the update is not applied; the posterior catch is unknown with the mark's reason, coupled or not."""
    c = lambda f: f["catch"] if isinstance(f["catch"], Undetermined) else f["catch"] <= f["quota"]
    bound = Coupling(
        "the bound", "under_quota", {"catch": float, "quota": float}, lambda v: True, c
    )
    decl = replace(planted(shapes=shapes, update=update), couplings=(bound,) if coupled else ())
    want = (("cannot be determined",), ("under_quota",), {"under_quota": NO_CATCH})
    assert over_unknown(decl, "catch", NO_CATCH) == want


def test_an_update_whose_read_facts_are_all_known_is_applied_as_before():
    """C-P2.6: a mark on a fact the update does not read leaves ``under_quota`` met on the posterior."""
    gone = "an unknown fact: no record of 'stock_trawl'"
    want = (("cannot be determined",), ("stock_sighted",), {"stock_sighted": gone})
    assert over_unknown(planted(), "stock_trawl", gone) == want


def test_a_posterior_value_that_is_the_unknown_mark_cannot_be_read_with_its_reason():
    """C-P2.6: the posterior read of the mark is cannot be determined with its reason."""
    x = Belief(CASE, {}, {}, None, params={}, posterior={"catch": UnknownFact(NO_CATCH)})
    with pytest.raises(Unreadable, match=NO_CATCH):
        x.after("catch")


def test_a_metric_over_an_unknown_fact_is_not_measured_and_reads_cannot_be_determined_with_the_marks_reason():
    """C-P2.6: the assessment's measure is not called; overcatch is cannot be determined with the first mark's reason."""
    marks = {k: UnknownFact(f"an unknown fact: no record of {k!r}") for k in ("quota", "catch")}
    obs = {(CASE, k): Read(v, 1, "records", 0) for k, v in {**START, **marks}.items()}
    i = {"move": Act("a_y", None, {}), "after": components.ALLOWED, "observation": obs}
    q = components.measure_inputs(fishery())(i | {"positions": {CASE: Pos("open")}})
    raw = components.oracle_calls((lambda cases: pytest.fail("the measure was called"),))(q)
    m = components.metric_evaluation(fishery())(raw)["metrics"]
    want = (("cannot be determined",), ("overcatch",), {"overcatch": NO_CATCH})
    assert (m.kinds, m.names, dict(m.reasons)) == want


def test_a_forecast_over_an_unknown_fact_is_not_called_and_its_guard_warns_with_the_marks_reason():
    """C-P2.6: stock_recovers warns cannot be determined with the mark's reason, not the forecast's failure."""
    v = checked(fishery(forecasting=True), "stock", gone := "an unknown fact: no record of 'stock'")
    assert ("cannot be determined", "stock_recovers") in v.warnings
    assert v.reasons["stock_recovers"] == gone


def test_the_expected_metric_over_an_unknown_fact_is_not_measured_and_reads_cannot_be_determined():
    """C-P2.6: the execute's measure is not called; its answer has no value and overcatch is cannot be determined."""
    obs = {
        (CASE, k): Read(v, 1, "records", 0)
        for k, v in {**START, "catch": UnknownFact(NO_CATCH)}.items()
    }
    never = (lambda c: pytest.fail("the measure was called"),)
    move = Act("harvest", CASE, {"haul": 3.0})
    (got,) = oracles.expected_metric(fishery(), never, {CASE: Pos("open")}, obs, move).answers
    r = got.ruling
    assert (got.value, r.status, r.kinds, r.names, dict(r.reasons)) == (
        None,
        "refused",
        ("cannot be determined",),
        ("overcatch",),
        {"overcatch": NO_CATCH},
    )
