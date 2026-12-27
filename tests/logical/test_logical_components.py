"""The board's base components, proved on the minimal example (WP14d-U6b): R-2 and R-3 on that example.

The reduced class (``logical.examples.minimal``) is declarations and slot content only. Driven through the same
scripted requests as ``functional.examples.minimal`` it gives, at every step, the same value on every port
the functional step has: decisions, writes, events and persisted entries.
"""

from __future__ import annotations

import ast
from dataclasses import replace
from pathlib import Path

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, Outcome, Permit, Read, Shock
from functional.evaluate import Evaluator
from functional.examples import minimal as fx
from logical import components
from logical.components import BASE
from logical.declarations import Loss, Metric, Rule
from logical.examples import minimal as lx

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
    "verbose on": {},
    "verbose off": {"verbose": False},
    "uncoupled": {"coupled": False},
    "uncoupled, guards kept": {"coupled": False, "guards": fx.GUARDS},
    "bad game": {"guards": {"write": (("MUST", never),), "decide": (("MUST", never),)}},
}


def test_a_landing_on_another_case_a_condition_read_makes_the_permit_stale():
    """As the functional example's test: a condition reading another case's position, run on the reduced class."""
    desk = fx.Desk(lx.review(guards={**fx.GUARDS, "decide": (("MUST", c2_unstarted),)}))
    ev = Evaluator(lx.board(desk), **BASE)
    x2 = X0
    for m in TO_REVIEW:
        x2, _ = ev.step(x2, ask(*m))
    x3, _ = ev.step(x2, ask("ana", "write", "c2", {"text": "Another"}))  # c2 starts
    _, values = ev.step(x2, ask("ben", "decide", "c1", {"verdict": "accept"}), late=x3)
    assert values["decide.decision"].reads["positions"] == x2["held"].sigma  # every position read
    assert values["land.answer"].kind == "stale"


def pair(verbose=True, **kw):
    """The functional example's desk and the reduced one over the same instance slots."""
    old = fx.Desk(fx.Review(**kw), verbose=verbose)
    new = fx.Desk(lx.review(**kw), verbose=verbose)
    return old, old.binding(), new, lx.board(new)


def drive(old_binding, new_binding, moves):
    """Both evaluators over the same moves; every port the functional step has is compared."""
    a = Evaluator(old_binding, **BASE_OLD)
    b = Evaluator(new_binding, **BASE)
    x = y = X0
    for move in moves:
        shock = None
        if isinstance(move[-1], Shock):
            *move, shock = move
        x, vx = a.step(x, ask(*move, shock=shock))
        y, vy = b.step(y, ask(*move, shock=shock))
        assert x == y
        assert {k: vy[k] for k in vx} == vx


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize("variant", VARIANTS)
def test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step(variant, script):
    kw = dict(VARIANTS[variant])
    verbose = kw.pop("verbose", True)
    old, ob, new, nb = pair(verbose, **kw)
    drive(ob, nb, SCRIPTS[script])
    assert new.store == old.store
    assert bool(old.store) == verbose


@pytest.mark.parametrize("name", SHOCKS)
def test_outside_change_and_silent_systems_give_the_same_values(name):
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
        "loss inputs",
        "loss evaluation",
        "rule check",
    } <= nb.folded
    assert {"logging rules", "logging pipeline"} <= nb.nulls


# R-3: the reduced example fills only slots.

SOURCE = Path(lx.__file__)


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    args = {
        a.arg
        for n in ast.walk(tree)
        if isinstance(n, ast.FunctionDef | ast.Lambda)
        for a in n.args.args
    }
    assert "i" not in args  # no function takes the input mapping of a block fill
    imported = {
        a.name
        for n in ast.walk(tree)
        if isinstance(n, ast.ImportFrom) and n.module == "functional.model"
        for a in n.names
    }
    assert not imported & {
        "Block",
        "Wire",
        "CrossWire",
        "DataType",
        "Port",
        "Step",
        "Filling",
        "Binding",
    }
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert not names & {"Block", "Wire", "CrossWire", "DataType", "Port", "Step"}
    classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    assert classes == []  # no port type, no block: declarations and slot content only


# The metric path, on a small class of this module's own (the base components for losses and rules).


def shortfall(cases):
    """The loss: how far each case's text falls below ten characters, summed."""
    return sum(max(0, 10 - len(v["text"] or "")) for v in cases.values())


def grow_shrink():
    base = lx.review()
    w = base.action("write")
    write = replace(w, rule=Rule("elementwise"))
    return replace(
        base, actions=(write, base.action("decide")), metric=Metric((Loss("shortfall", ("text",)),))
    )


def measured(decl):
    desk = fx.Desk(decl)

    def land(i):  # the systems' answer to the measurement: it lands and writes nothing
        d = i["decision"]
        if isinstance(d, Permit) and d.proposal.action == "a_y":
            return {"answer": Outcome("landed"), "world": i["world"]}
        return desk.land(i)

    def sense(i):  # the desk's adapters, also reading the losses' variables of every held case
        out, u, held = desk.observe(i), i["proposal"], i["held"]
        if out["observation"] is not None:
            keys = {(c, k) for c in held.sigma for k in decl.reads(u.action)}
            out["observation"] |= {
                k: Read(*i["world"][k], "documents", held.n) for k in keys if k in i["world"]
            }
        return out

    return desk, components.board(
        decl,
        sensors=sense,
        actuators=land,
        processors=components.oracle_calls((shortfall,)),
        custodian=components.Custodian(desk.identify, desk.persist),
    )


def test_a_metric_gives_a_measurement_and_an_elementwise_rule_refuses_a_rise():
    _, binding = measured(grow_shrink())
    ev, x, out = Evaluator(binding, **BASE), X0, []
    moves = [("ana", "write", "c1", {"text": "abcd"}), ("ana", "a_y", None, {})]
    moves += [("ana", "write", "c1", {"text": "ab"}), ("ana", "write", "c1", {"text": "abcdefgh"})]
    for m in moves:
        x, v = ev.step(x, ask(*m))
        out.append(v)
    kinds = [type(v["decide.decision"]).__name__ for v in out]
    assert kinds == ["Permit", "Permit", "Refusal", "Permit"]
    assert out[0]["loss evaluation.estimate"].delta == (
        -4.0,
    )  # ten, then six, short on the text of c1
    assert out[1]["loss evaluation.losses"].values == (
        16.0,
    )  # six on c1 and ten on the unstarted c2
    assert out[1]["loss evaluation.losses"].within == (False,)
    assert x["held"].y == ((16.0,), 1)  # the measurement at index 1
    assert out[2]["decide.decision"].refusals == (
        ("rule check", ("improvement rule broken",), ("write",)),
    )
    assert out[3]["loss evaluation.estimate"].delta == (-4.0,)
    assert [e.kind for e in out[1]["raise events.events"]] == ["decision", "measurement"]
    assert [e.kind for e in out[2]["raise events.events"]] == ["decision", "refusal"]
    assert x["held"].sigma["c1"].stage == "drafting"
