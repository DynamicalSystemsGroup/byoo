"""The world model's three updates of the state of play, each possibly empty, and each change's kind (C-P1.9 to C-P1.12).

A move's update is declared under a name of the world model's own and joined to an action by name (C-K2.5); a forecast
runs only where a condition declares it reads one (C-K2.3); an observation's update is the one way a reading bears on
the facts (C-B1.12). The planted cases here run one three-fact game, ``a``, ``b`` and ``c``, over the emulated world.
"""

from __future__ import annotations

import dataclasses
import inspect
from dataclasses import fields, replace

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Pos, Shock
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, GameDeclaration, Roles, Updates
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor, resolution_instant

CASE = "k"
START = {"a": 1.0, "b": 2.0, "c": 3.0}


def tau(action, at, p):
    return Pos("s")


class Rig:
    """The three-fact game bound to the emulated world; ``seen`` lists what each update was given."""

    def __init__(self, updates: Updates, *, asks=None, supply=None, wr=("a",), update="bump"):
        self.seen: list = []
        if updates.moves and not updates.writes:  # each move update declares the kinds it writes
            updates = replace(updates, writes=dict.fromkeys(updates.moves, frozenset(wr)))
        if updates.moves and not updates.reads:  # and the prior facts it reads
            updates = replace(updates, reads=dict.fromkeys(updates.moves, frozenset(wr)))
        conds = (Condition("asks", lambda x: True, frozenset({"a", "b", "c"}), **(asks or {})),)
        self.decl = GameDeclaration(
            "three facts",
            (
                Action(
                    "bump",
                    frozenset({"by"}),
                    ("s",),
                    wr=frozenset(wr),
                    guards=(("MUST", "asks"),),
                    update=update,
                ),
            ),
            tau,
            {"s": {"a", "b", "c"}},
            conds,
            updates=updates,
        )
        self.world = EmulatedWorld({(CASE, k): v for k, v in START.items()})
        self.binding = emulated_bind(
            self.decl,
            [Sensor("rec", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world, supply=supply),
            components.Custodian(lambda i: {"actor": ex.Who("w"), "verdict": ex.ALLOWED}),
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": {}, "held": HeldState({CASE: Pos("s")})}

    def do(self, by=1.0):
        i = {
            "request": {"credential": "any", "draft": Act("bump", CASE, {"by": by})},
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        }
        self.x, v = self.ev.resolve(self.x, i)
        return v


def bump_a(state, params, time):
    return {"a": state["a"] + params["by"]}


def test_a_game_with_all_three_updates_empty_runs_as_before():
    rig = Rig(
        Updates(),
        supply=lambda w, case, action, p: {"a": 10.0, "b": 20.0},
        wr=("a", "b"),
        update=None,
    )
    assert rig.decl.updates == Updates() == Updates({}, None, None)
    v = rig.do()
    assert v["actuate.move_result"] == ex.MoveResult("applied", ("a", "b"))  # no change recorded
    assert v["observation.reports"] == ()
    assert "forecasts" not in v["decide.decision"].reads
    assert rig.world.values() == {(CASE, "a"): 10.0, (CASE, "b"): 20.0, (CASE, "c"): 3.0}


BANNED = ("spread", "weight", "prob", "variance")


def test_no_declaration_or_record_of_the_base_has_a_spread_weight_or_probability():
    """C-P1.12: every dataclass the base defines, in the records and in the declarations, is swept."""
    from functional import base
    from logical import declarations

    forms = {
        c: tuple(f.name for f in fields(c)) if dataclasses.is_dataclass(c) else c._fields
        for m in (base, declarations)
        for _, c in inspect.getmembers(m, inspect.isclass)
        if c.__module__ == m.__name__ and (dataclasses.is_dataclass(c) or hasattr(c, "_fields"))
    }
    swept = {c.__name__ for c in forms}
    assert swept >= {"Belief", "Report", "Assessment", "Permissible", "Refusal", "Event", "Change"}
    assert swept >= {"Updates", "Condition", "Action", "GameDeclaration"}
    assert not [
        (c.__name__, n) for c, names in forms.items() for n in names if any(b in n for b in BANNED)
    ]


def test_a_game_keeping_a_spread_as_an_ordinary_kind_of_fact_assembles_and_runs():
    decl = GameDeclaration(
        "spread kept",
        (Action("widen", frozenset({"by"}), ("s",), wr=frozenset({"spread"}), update="widen"),),
        tau,
        {"s": {"spread"}},
        updates=Updates(
            {"widen": lambda s, p, t: {"spread": s["spread"] + p["by"]}},
            writes={"widen": frozenset({"spread"})},
            reads={"widen": frozenset({"spread"})},
        ),
    )
    assert decl.writes("widen", {"by": 2.0}, {"spread": 1.0}, 0) == {"spread": 3.0}


def test_a_stub_update_is_given_exactly_the_inputs_named():
    seen = {}

    def move(state, params, time):
        seen["move"] = (dict(state), dict(params), time)
        return {"a": 0.0}

    def forecast(state, interval):
        seen["forecast"] = (dict(state), interval)
        return {"a": 9.0}

    def observation(state, var, reading):
        seen.setdefault("observation", []).append((var, reading))
        return {}

    rig = Rig(
        Updates({"bump": move}, forecast, observation),
        asks={"forecast": frozenset({"a"}), "over": 4},
    )
    rig.do(by=2.0)
    assert seen["move"] == (
        START,
        {"by": 2.0},
        0,
    )  # the state of play, the parameters, the move's time n
    assert seen["forecast"] == (START, 4)  # the state of play and the interval asked for
    var, reading = seen["observation"][
        0
    ]  # the state of play, then the reading with its source and time
    assert (var, reading) == (
        "a",
        ex.Read(1.0, 1, "rec", 0, "emulated read", resolution_instant(0)),
    )


def test_an_observation_touching_one_of_three_facts_leaves_the_other_two():
    def observation(state, var, reading):
        return {"b": reading.value * 10} if var == "b" else {}

    rig = Rig(
        Updates({}, None, observation), update=None, wr=("a",), supply=lambda w, c, a, p: {"a": 0.0}
    )
    seen = rig.do()["observation.observation"]
    assert seen[CASE, "b"] == ex.Read(
        20.0, 1, "rec", 0, "emulated read", resolution_instant(0)
    )  # the touched fact: the update's value, the reading's source and time
    assert seen[CASE, "a"] == ex.Read(
        1.0, 1, "rec", 0, "emulated read", resolution_instant(0)
    ) and seen[CASE, "c"] == ex.Read(3.0, 1, "rec", 0, "emulated read", resolution_instant(0))
    assert set(seen) == {(CASE, "a"), (CASE, "b"), (CASE, "c")}


def test_a_move_with_an_empty_update_overwrites_nothing_the_systems_of_record_do_not_supply():
    rig = Rig(Updates({"bump": lambda s, p, t: {}}), supply=lambda w, c, a, p: {"a": 5.0, "b": 6.0})
    assert rig.decl.writes("bump", {"by": 1.0}, START, 0) == {}
    rig.do()
    assert rig.world.values()[(CASE, "a")] == 5.0 and rig.world.values()[(CASE, "c")] == 3.0
    nothing = Rig(
        Updates({"bump": lambda s, p, t: {}}), wr=("a",), supply=lambda w, c, a, p: {"a": 7.0}
    )
    nothing.do()
    assert nothing.world.values() == {(CASE, "a"): 7.0, (CASE, "b"): 2.0, (CASE, "c"): 3.0}


def test_no_forecast_runs_without_a_condition_asking_and_one_that_asks_reaches_no_fact():
    calls = []

    def forecast(state, interval):
        calls.append(interval)
        return {"a": 99.0, "b": 98.0}

    quiet = Rig(Updates({"bump": bump_a}, forecast))
    quiet.do()
    assert calls == []
    asked = Rig(Updates({"bump": bump_a}, forecast), asks={"forecast": frozenset({"a"}), "over": 2})
    tokens = {k: asked.world.record(k)[1] for k in asked.world.held()}
    v = asked.do()
    assert calls == [2]
    got = v["decide.decision"].reads["forecasts"]["asks"]
    assert got == ex.Change(
        "forecast", CASE, {"a": 99.0}, 2
    )  # only the kinds asked, with its kind, on the reads
    assert asked.world.values()[(CASE, "a")] == 2.0  # the move's update wrote a, not the forecast
    assert asked.world.values()[(CASE, "b")] == 2.0  # and the forecast of b reached nothing
    assert all(
        asked.world.record((CASE, k))[1] == tokens[CASE, k] for k in "bc"
    )  # no write touched them


def test_each_kind_is_on_its_change_in_the_order_they_come():
    def observation(state, var, reading):
        return {"c": reading.value + 1} if var == "a" else {}

    rig = Rig(
        Updates({"bump": bump_a}, lambda s, i: {"a": s["a"] * 2}, observation),
        asks={"forecast": frozenset({"a"}), "over": 1},
    )
    v = rig.do()
    kinds = [r.kind for r in v["observation.reports"]]  # the reading's bearing on the facts, first
    kinds += [
        c.kind for c in v["decide.decision"].reads["forecasts"].values()
    ]  # then the check that asked
    kinds += [c.kind for c in v["actuate.move_result"].changes]  # then the move
    assert kinds == ["observation", "forecast", "move"]
    assert v["actuate.move_result"].changes == (ex.Change("move", CASE, {"a": 2.0}, 0),)
    assert [e.kind for e in v["raise events.events"] if e.reported] == ["observation"]


def test_an_action_naming_an_undeclared_update_is_refused_at_assembly():
    with pytest.raises(
        ValueError, match="names the update 'bump', which the world model does not declare"
    ):
        Rig(Updates())
    with pytest.raises(ValueError, match="reads a forecast and the world model declares none"):
        Rig(Updates({"bump": bump_a}), asks={"forecast": frozenset({"a"})})


def declared(update, stage="s", **kw):
    """One action naming ``update``, with the update's kinds and a role or stage of the game as given."""
    return GameDeclaration(
        "planted",
        (
            Action(
                "bump",
                frozenset({"by"}),
                (stage,),
                wr=kw.pop("wr", frozenset({"a"})),
                update=update,
            ),
        ),
        tau,
        kw.pop("scope", {stage: {"a", "b"}}),
        updates=Updates(
            {update: bump_a},
            writes={update: kw.pop("kinds", frozenset({"a"}))},
            reads={update: frozenset({"a"})},
        ),
        **kw,
    )


def test_a_move_update_named_for_a_role_or_a_stage_is_refused_naming_the_part():
    roles = Roles({"claim": {"owner"}}, frozenset({("owner", "bump", "s")}))
    with pytest.raises(ValueError, match="update 'owner' is named for a role"):
        declared("owner", roles=roles)
    with pytest.raises(ValueError, match="update 's' is named for a stage"):
        declared("s")
    declared("bump_a")  # a name of the world model's own assembles


def test_an_update_whose_kinds_lie_outside_its_actions_wr_or_its_stages_scope_is_refused_at_assembly():
    with pytest.raises(ValueError, match="update 'u' writes 'c' beyond the scope of step 's'"):
        declared("u", wr=frozenset({"a", "c"}), kinds=frozenset({"a", "c"}))
    with pytest.raises(
        ValueError, match="update 'u' writes 'b', which action 'bump' does not write"
    ):
        declared("u", kinds=frozenset({"a", "b"}))
    with pytest.raises(ValueError, match="update 'u' declares no kinds"):
        replace_kinds = declared("u")
        GameDeclaration(
            "none", replace_kinds.actions, tau, {"s": {"a"}}, updates=Updates({"u": bump_a})
        )


def beyond_rig() -> Rig:
    return Rig(
        Updates({"bump": lambda s, p, t: {"a": 5.0, "c": 0.0}}, writes={"bump": frozenset({"a"})})
    )


def test_an_update_that_gives_a_fact_beyond_its_declared_kinds_is_refused_not_admissible_by_the_state_check():
    rig = beyond_rig()
    before = rig.world.values()
    v = rig.do()
    assert v["decide.decision"].refusals == (("state check", ("not admissible",), ("c",)),)
    assert v["actuate.move_result"] is None
    assert rig.world.values() == before and rig.x["held"].sigma[CASE] == Pos("s")


def test_a_bare_rig_that_applies_only_what_it_is_given_gets_the_refusal_through_resolve():
    """The refusal is the specification's, at the state check: the actuator is never given the move."""
    rig = beyond_rig()
    given = []

    def bare(i):
        given.append(
            i["decision"]
        )  # applies only what it is given: a permissible decision, as it comes
        if isinstance(i["decision"], ex.Permissible):
            rig.world.write(CASE, {"a": 5.0, "c": 0.0})
        return {"move_result": None, "world": rig.world.snapshot()}

    binding = components.board(
        rig.decl,
        sensors=rig.binding.binds["observation"],
        actuators=bare,
        custodian=components.Custodian(lambda i: {"actor": ex.Who("w"), "verdict": ex.ALLOWED}),
    )
    before = rig.world.values()
    request = {"credential": "any", "draft": Act("bump", CASE, {"by": 1.0})}
    _, v = Evaluator(binding, **BASE).resolve(
        rig.x,
        {
            "request": request,
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        },
    )
    assert v["decide.decision"].refusals == (("state check", ("not admissible",), ("c",)),)
    assert not any(isinstance(d, ex.Permissible) for d in given)
    assert rig.world.values() == before


def test_writes_with_no_state_is_refused_where_the_action_names_a_move_update():
    """A declared move update never vanishes: with no state of play to apply it to, ``writes`` refuses."""
    rig = Rig(Updates({"bump": bump_a}))
    with pytest.raises(ValueError, match="needs the state of play"):
        rig.decl.writes("bump", {"by": 1.0})
    assert rig.decl.writes("bump", {"by": 1.0}, START, 0) == {"a": 2.0}
