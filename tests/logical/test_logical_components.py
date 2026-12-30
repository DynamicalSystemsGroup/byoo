"""The board's base components, proved on the minimal example (WP14d-U6b): R-2 and R-3 on that example.

The reduced game (``logical.examples.minimal``) is declarations and slot content only. Driven through the same
scripted requests as ``functional.examples.minimal`` it gives, at every resolution, the same value on every port
the functional resolution has: decisions, writes, events and persisted entries.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, MoveResult, Permissible, Read, Shock
from functional.evaluate import Evaluator
from functional.examples import minimal as fx
from logical import components
from logical.components import BASE
from logical.declarations import (
    Action,
    EventKind,
    GameDeclaration,
    LogRule,
    Metric,
    Metrics,
    Rule,
    nonneg,
)
from logical.examples import minimal as lx
from logical.slots import fills_only_slots
from support.hookup import drop, keep

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
DRAFT = ("ana", "write", "c1", {"text": "A first draft"})
TO_REVIEW = [DRAFT, ("ana", "write", "c1", {"text": "A first draft", "submit": True})]
ACCEPT = ("ben", "decide", "c1", {"verdict": "accept", "note": "Fine"})
SCRIPTS = {
    "to accepted": [*TO_REVIEW, ACCEPT],
    "revise and re-enter": [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "revise"})]
    + [("ana", "write", "c1", {"text": "x" * 300}), ("ana", "write", "c1", {"submit": True})],
    "refusals": [
        *TO_REVIEW,
        ("zed", "write", "c1", {"text": "t"}),
        ("ana", "write", "c9", {"text": "t"}),
        ("ana", "publish", "c1", {}),
        ("ana", "write", "c1", {"colour": "red"}),
        ("ana", "decide", "c2", {"verdict": "accept"}),
        ("ben", "decide", "c1", {"verdict": "accept", "edit": "y"}),
        ("ana", "a_y", None, {}),
    ],
    "stale on the text, decide unguarded": [
        *TO_REVIEW,
        ("ben", "decide", "c1", {"verdict": "accept"}, Shock({("c1", "text"): "Changed"})),
        ("ben", "decide", "c1", {"verdict": "accept"}),
    ],
    "empty text": [("ana", "write", "c2", {"text": ""}), ("ana", "write", "c2", {"submit": True})]
    + [("ben", "decide", "c2", {"verdict": "accept"})],
}
SHOCKS = {
    "stale": Shock({("c1", "text"): "Changed outside"}),
    "created": Shock({("c1", "text"): "Made outside"}),
    "silent": Shock(disposition="no answer"),
}


def ask(who, action, case, params=None, shock=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def never(belief):
    return False


def c2_unstarted(belief):
    return belief.positions.get("c2") is None


VARIANTS = {
    "hookup bound": {},
    "hookup unbound": {"bind": drop},
    "uncoupled": {"coupled": False},
    "uncoupled, guards kept": {"coupled": False, "guards": fx.GUARDS},
    "a guard on write only": {"guards": {"write": fx.GUARDS["write"]}},
    "bad game": {"guards": {"write": (("MUST", never),), "decide": (("MUST", never),)}},
}


def test_an_actuation_on_another_case_a_condition_read_makes_the_permissible_decision_stale():
    """As the functional example's test: a condition reading another case's position, run on the reduced game."""
    desk = fx.Desk(lx.review(guards={**fx.GUARDS, "decide": (("MUST", c2_unstarted),)}))
    ev = Evaluator(lx.board(desk), **BASE)
    x2 = X0
    for m in TO_REVIEW:
        x2, _ = ev.resolve(x2, ask(*m))
    x3, _ = ev.resolve(x2, ask("ana", "write", "c2", {"text": "Another"}))  # c2 starts
    _, values = ev.resolve(x2, ask("ben", "decide", "c1", {"verdict": "accept"}), late=x3)
    assert values["decide.decision"].reads["positions"] == x2["held"].sigma  # every position read
    assert values["actuate.move_result"].kind == "stale"


def pair(bind=keep, **kw):
    """The functional example's desk and the reduced one over the same rig slots, both bound by ``bind``."""
    old = fx.Desk(fx.Review(**kw))
    new = fx.Desk(lx.review(**kw))
    return old, bind(old.binding()), new, bind(lx.board(new))


def drive(old_binding, new_binding, moves):
    """Both evaluators over the same moves; every port the functional resolution has is compared."""
    a = Evaluator(old_binding, **BASE_OLD)
    b = Evaluator(new_binding, **BASE)
    x = y = X0
    for move in moves:
        shock = None
        if isinstance(move[-1], Shock):
            *move, shock = move
        x, vx = a.resolve(x, ask(*move, shock=shock))
        y, vy = b.resolve(y, ask(*move, shock=shock))
        assert x == y
        assert {k: vy[k] for k in vx} == vx


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize("variant", VARIANTS)
def test_the_reduced_game_gives_the_same_value_on_every_port_at_every_resolution(variant, script):
    kw = dict(VARIANTS[variant])
    bind = kw.pop("bind", keep)
    old, ob, new, nb = pair(bind, **kw)
    drive(ob, nb, SCRIPTS[script])
    assert new.store == old.store
    assert bool(old.store) == (bind is keep)


@pytest.mark.parametrize("name", SHOCKS)
def test_outside_change_and_silent_systems_of_record_give_the_same_values(name):
    old, ob, new, nb = pair()
    moves = [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "accept"}, SHOCKS[name])]
    drive(ob, nb, moves)
    assert new.store == old.store


def test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one():
    _, ob, _, nb = pair()
    assert [b.name for b in nb.reduce().blocks] == [b.name for b in ob.reduce().blocks]
    assert nb.nulls == ob.nulls and nb.folded == ob.folded


def test_a_part_left_null_takes_its_null_filling():
    _, _, _, nb = pair()
    assert {
        "role assignment",
        "role check",
        "measure inputs",
        "metric evaluation",
        "rule check",
    } <= nb.folded
    assert {"ledger rules", "ledger pipeline"} <= nb.nulls


# R-3: the reduced example fills only slots (the checker is tested in test_logical_slots).

SOURCE = Path(lx.__file__)


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(SOURCE.read_text(encoding="utf-8")) == []


# The metric path, on a small game of this module's own (the base components for metrics and rules).


def shortfall(cases):
    """The measure: how far each case's text falls below ten characters, summed."""
    return sum(max(0, 10 - len(v["text"] or "")) for v in cases.values())


def grow_shrink():
    base = lx.review()
    w = base.action("write")
    write = replace(w, rule=Rule("elementwise"))
    return replace(
        base,
        actions=(write, base.action("decide")),
        # exact: computed from the state itself, so the range is zero
        metric=Metrics((Metric("shortfall", ("text",), eps=0.0),)),
    )


def measured(decl):
    desk = fx.Desk(decl)

    # the move result of the systems of record for the assessment: it actuates and writes nothing
    def actuate(i):
        d = i["decision"]
        if isinstance(d, Permissible) and d.move.action == "a_y":
            return {"move_result": MoveResult("actuated"), "world": i["world"]}
        return desk.actuate(i)

    def sense(i):  # the desk's adapters, also reading the metrics' variables of every held case
        out, u, held = desk.observation(i), i["move"], i["held"]
        if out["observation"] is not None:
            keys = {(c, k) for c in held.sigma for k in decl.reads(u.action)}
            out["observation"] |= {
                k: Read(*i["world"][k], "documents", held.n, "document lookup")
                for k in keys
                if k in i["world"]
            }
        return out

    return desk, components.board(
        decl,
        sensors=sense,
        actuators=actuate,
        oracle_calls=components.oracle_calls((shortfall,)),
        custodian=components.Custodian(desk.identify, desk.persist),
    )


def test_a_metric_gives_an_assessment_and_an_elementwise_rule_refuses_a_rise():
    _, binding = measured(grow_shrink())
    ev, x, out = Evaluator(binding, **BASE), X0, []
    moves = [("ana", "write", "c1", {"text": "abcd"}), ("ana", "a_y", None, {})]
    moves += [("ana", "write", "c1", {"text": "ab"}), ("ana", "write", "c1", {"text": "abcdefgh"})]
    for m in moves:
        x, v = ev.resolve(x, ask(*m))
        out.append(v)
    kinds = [type(v["decide.decision"]).__name__ for v in out]
    assert kinds == ["Permissible", "Permissible", "Refusal", "Permissible"]
    assert out[0]["metric evaluation.estimate"].delta == (
        -4.0,
    )  # ten, then six, short on the text of c1
    assert out[1]["metric evaluation.metrics"].values == (
        16.0,
    )  # six on c1 and ten on the unstarted c2
    assert out[1]["metric evaluation.metrics"].within == (False,)
    assert x["held"].y == ((16.0,), 1)  # the assessment at index 1
    assert out[2]["decide.decision"].refusals == (
        ("rule check", ("improvement rule broken",), ("write",)),
    )
    assert out[3]["metric evaluation.estimate"].delta == (-4.0,)
    assert [e.kind for e in out[1]["raise events.events"]] == ["decision", "measurement"]
    assert [e.kind for e in out[2]["raise events.events"]] == ["decision", "refusal"]
    assert x["held"].sigma["c1"].stage == "drafting"


# C-K2's token reads: the functional minimal game reads its records game-wide, the others per action.


def test_the_game_wide_token_read_is_declared_and_the_default_is_per_action():
    assert lx.review().token_reads == "game"
    assert GameDeclaration("c", (), lx.tau).token_reads == "action"


def test_a_guard_on_write_only_still_makes_decide_stale_on_a_changed_text():
    guards = {"write": fx.GUARDS["write"]}
    _, ob, _, nb = pair(guards=guards)
    moves = [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "accept"}, SHOCKS["stale"])]
    drive(ob, nb, moves)
    ev, x = Evaluator(nb, **BASE), X0
    for m in TO_REVIEW:
        x, _ = ev.resolve(x, ask(*m))
    _, v = ev.resolve(x, ask("ben", "decide", "c1", {"verdict": "accept"}, SHOCKS["stale"]))
    assert v["state check.verdict"].reads["tokens"] == {("c1", "text"): 2}
    assert v["actuate.move_result"].kind == "stale"


# C-K6: a log rule's observation variables are read by the sensor.


def ledger_game():
    base = lx.review()
    open_ = Action("open", frozenset({"request"}), (None,), lambda p: {"request": p["request"]})
    log = (LogRule("request made", "case log", ("position",), observation_variables=("request",)),)
    events = (EventKind("request made", variable="request", fields=("position",)),)
    return replace(base, actions=(open_, *base.actions), ledger=log, events=(*base.events, *events))


def test_a_sensor_reads_the_variables_a_log_rule_reads_for_the_actions_that_raise_its_event():
    d = ledger_game()
    assert "request" in d.reads("open")  # the variable trigger: open writes request
    assert "request" in d.reads("open", {"request": "R"})
    assert "request" not in d.reads("write", {"text": "t"})  # write's Wr is text
    assert "request" in d.reads("write")  # without parameters Wr is unknown: read it
    assert "request" in d.reads()  # every action's
    stage = replace(d, ledger=(LogRule("stage entered", "l", observation_variables=("note",)),))
    assert "note" in stage.reads("decide")  # a stage trigger can fire on any actuation
    action = EventKind("closed", action="decide", fields=("position",))
    by_action = replace(
        d, events=(action,), ledger=(LogRule("closed", "l", observation_variables=("n",)),)
    )
    assert "n" in by_action.reads("decide") and "n" not in by_action.reads("write")
    base = replace(d, ledger=(LogRule("actuation", "l", observation_variables=("m",)),))
    assert "m" in base.reads("write")  # an E_B kind is raised by any action


# Declarations of the wording the functional examples vary.


def metric_board(decl):
    """The minimal game with the shortfall metric and an elementwise rule on write, on its desk's slots."""
    write = replace(decl.action("write"), rule=Rule("elementwise"))
    decl = replace(
        decl,
        actions=(write, decl.action("decide")),
        # exact: computed from the state itself, so the range is zero
        metric=Metrics((Metric("shortfall", ("text",), eps=0.0),)),
    )
    desk = fx.Desk(decl)
    return Evaluator(
        components.board(
            decl,
            sensors=desk.observation,
            actuators=desk.actuate,
            oracle_calls=components.oracle_calls((shortfall,)),
            custodian=components.Custodian(desk.identify, desk.persist),
        ),
        **BASE,
    )


def run_refusals(decl):
    """The not-evaluated rule verdict (write after submission) and the two assessment intake refusals."""
    ev, x = metric_board(decl), X0
    for m in TO_REVIEW:
        x, _ = ev.resolve(x, ask(*m))
    _, v = ev.resolve(x, ask("ana", "write", "c1", {"text": "more"}))  # not afforded at review
    _, with_case = ev.resolve(x, ask("ana", "a_y", "c1"))
    _, with_params = ev.resolve(x, ask("ana", "a_y", None, {"x": 1}))
    return v["rule check.verdict"], with_case["intake.verdict"], with_params["intake.verdict"]


def test_the_not_evaluated_reason_and_the_assessment_case_refusal_default_to_the_bases_wording():
    d = lx.review()
    assert (d.not_evaluated, d.assessment_case) == ("an earlier check refused", "malformed draft")
    rule, with_case, with_params = run_refusals(d)
    assert (rule.status, rule.kinds) == ("not evaluated", ("an earlier check refused",))
    assert with_case.kinds == ("malformed draft",)
    assert with_params.kinds == ("malformed draft",)


def test_a_game_declares_its_own_not_evaluated_and_assessment_case_wording():
    d = replace(
        lx.review(),
        not_evaluated="the first stage refused the action",
        assessment_case="case not held",
    )
    rule, with_case, with_params = run_refusals(d)
    assert (rule.status, rule.kinds) == ("not evaluated", ("the first stage refused the action",))
    assert with_case.kinds == ("case not held",) and with_case.names == ("a_y",)
    assert with_params.kinds == ("malformed draft",)  # parameters stay malformed


# Nits.


def test_a_cond_keeps_the_type_of_what_it_is_given_and_nonneg_does_not_coerce_an_int():
    assert nonneg(3) == 3 and isinstance(nonneg(3), int)
    assert isinstance(nonneg(2.5), float) and nonneg(-1) is None and nonneg(True) is None


def test_a_pipeline_bound_while_ledger_is_null_is_refused_with_a_clear_message():
    desk = fx.Desk(lx.review())
    cust = components.Custodian(desk.identify, desk.persist, lambda i: {"entries": ()})
    with pytest.raises(ValueError, match="declares no ledger: a bound ledger pipeline"):
        components.board(
            desk.review, sensors=desk.observation, actuators=desk.actuate, custodian=cust
        )


def test_per_action_token_reads_rely_only_on_the_records_the_actions_own_guards_read():
    guards = {"write": fx.GUARDS["write"]}  # only write is guarded, on the text
    resolutions = [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "revise"})]
    tokens = {}
    for how in ("action", "game"):
        ev, x = (
            Evaluator(
                lx.board(fx.Desk(replace(lx.review(guards=guards), token_reads=how))), **BASE
            ),
            X0,
        )
        for m in resolutions[:-1]:
            x, _ = ev.resolve(x, ask(*m))
        _, v = ev.resolve(x, ask(*resolutions[-1]))
        tokens[how] = v["state check.verdict"].reads["tokens"]
    assert tokens == {"action": {}, "game": {("c1", "text"): 2}}
