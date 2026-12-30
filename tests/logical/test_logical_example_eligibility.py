"""R-2 and R-3 for the eligibility example: the reduced game gives the functional one's every value.

``logical.examples.eligibility`` is declarations and slot content only. The scripts of
``tests/functional/test_example_eligibility.py`` are replayed through both bindings, each on the evaluator, and
at every resolution every port the functional resolution has must hold the same value (the questions and raw values included:
the base's measure-input form is the example's own), and so must the world, the held state and the persisted
entries. Variants: the persisting hookup bound or not, the rule form, a second held case, and malformed measure outputs.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, Shock
from functional.evaluate import Evaluator
from functional.examples import eligibility as fx
from functional.examples.eligibility import V1, derive, initial
from logical.components import BASE
from logical.declarations import Action, Roles
from logical.examples import eligibility as lx
from logical.slots import fills_only_slots
from support.hookup import drop, keep

V2 = {"version": 2, "min_age": 18, "max_income": 36000, "intended": ("a4",)}
BAD = {**V2, "min_age": 16}
SAME = {**V1, "version": 2}
AMEND = ("ivy", "amend", "p1", {"draft": V2})
SUBMIT = ("ivy", "submit", "p1")
PASS = ("ivy", "review", "p1", {"verdict": "pass"})
FAIL = ("ivy", "review", "p1", {"verdict": "fail"})
RELEASE = ("ivy", "release", "p1")
TAKE_READING = ("oto", "a_y", None)
SCRIPTS = {
    "to release": [AMEND, SUBMIT, PASS, RELEASE, TAKE_READING, RELEASE],
    "no-op amendment, a warning": [("ivy", "amend", "p1", {"draft": SAME}), SUBMIT],
    "forced derived write": [("ivy", "amend", "p1", {"draft": V2, "changed": frozenset()})],
    "unverified and unrelated": [TAKE_READING, AMEND, ("zed", "submit", "p1"), SUBMIT],
    "own review and release": [AMEND, SUBMIT, PASS, TAKE_READING, RELEASE],
    "release guard over acceptable range": [("ivy", "amend", "p1", {"draft": BAD}), SUBMIT, PASS]
    + [TAKE_READING, RELEASE, FAIL, AMEND, SUBMIT, PASS, RELEASE, TAKE_READING, RELEASE],
    "rule refuses a rise": [AMEND, ("ivy", "amend", "p1", {"draft": BAD})],
    "bad draft first": [("ivy", "amend", "p1", {"draft": BAD})],
    "re-amendment": [AMEND, ("ivy", "amend", "p1", {"draft": SAME}), SUBMIT],
    "events and persistence": [TAKE_READING, AMEND, ("zed", "submit", "p1"), SUBMIT, PASS, RELEASE],
    "afforded and stage refusals": [
        ("ivy", "amend", "p1"),
        ("ivy", "release", "p1"),
        ("ivy", "review", "p1", {"verdict": "pass"}),
        AMEND,
        ("ivy", "amend", "p1", {"draft": V2}),
        ("ivy", "review", "p1", {"verdict": "pass"}),
        SUBMIT,
        ("ivy", "amend", "p1"),  # at review: not afforded, and its Wr {draft} is out of scope
        SUBMIT,
        FAIL,
        ("ivy", "publish", "p1"),
        ("ivy", "amend", "p9", {"draft": V2}),
        ("ivy", "a_y", "p1"),
        ("ivy", "a_y", None, {"x": 1}),
    ],
}
MALFORMED = [
    {k: v for k, v in V2.items() if k != "intended"},
    "text",
    None,
    {**V2, "min_age": True},
    {**V2, "intended": ["a4"]},  # a list, not a tuple
]
VARIANTS = {
    "hookup bound": {},
    "hookup unbound": {"bind": drop},
    "inform only": {"rules": {"amend": "inform only"}},
    "inform only, quiet": {"rules": {"amend": "inform only"}, "bind": drop},
    "no rules": {"rules": {}},
}
MEASURES = {
    "negative": lambda cases: -2,
    "unreadable": lambda cases: "n/a",
    "a bool": lambda cases: False,
    "a real": lambda cases: 0.5,
}
FA1_PORTS = {"metric evaluation.processed"}
"""The ports the reduced resolution adds to the functional one's (FA-1); every other port is compared."""


def ask(who, action, case, params=None, shock=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def pair(variant="hookup bound", **settings):
    """The functional board and the reduced one: the same rig slots, over the two games."""
    kw = dict(VARIANTS[variant])
    bind = kw.pop("bind", keep)
    old = fx.Board(fx.Eligibility(**kw), **settings)
    new = fx.Board(**settings)
    return old, bind(old.binding()), new, bind(lx.board(new, lx.eligibility(**kw)))


def same(vx, vy, where):
    assert set(vx) <= set(vy) and set(vy) - set(vx) <= FA1_PORTS, where
    for port in vx:
        assert vy[port] == vx[port], f"{where}: {port}"


def drive(ob, nb, moves, x0=None):
    """Both evaluators over the same moves; every port, the world and the held state are compared."""
    a, b = Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)
    x = y = x0 or initial()
    for n, move in enumerate(moves):
        x, vx = a.resolve(x, ask(*move))
        y, vy = b.resolve(y, ask(*move))
        assert x == y, n
        same(vx, vy, f"resolution {n} {move}")
    return x


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize("variant", VARIANTS)
def test_the_reduced_game_gives_the_same_value_on_every_port_at_every_resolution(variant, script):
    old, ob, new, nb = pair(variant)
    drive(ob, nb, SCRIPTS[script])
    assert new.store == old.store
    assert bool(old.store) == (variant not in ("hookup unbound", "inform only, quiet"))


@pytest.mark.parametrize("draft", MALFORMED)
def test_intake_refuses_a_draft_outside_x_draft_on_both(draft):
    old, ob, new, nb = pair()
    drive(ob, nb, [("ivy", "amend", "p1", {"draft": draft})])
    assert new.store == old.store


@pytest.mark.parametrize("name", MEASURES)
def test_malformed_measure_outputs_refuse_the_same_way(name):
    old, ob, new, nb = pair(measure=MEASURES[name])
    drive(ob, nb, [TAKE_READING, AMEND, SUBMIT])
    assert new.store == old.store


def test_a_changed_that_was_never_read_cannot_be_determined_on_both():
    """No case set, so the systems of record derive no ``changed``: submit's SHOULD condition cannot be determined."""
    x = initial()
    world = {k: v for k, v in x["world"].items() if k[1] not in ("cases", "changed")}
    old, ob, new, nb = pair()
    drive(ob, nb, [AMEND, SUBMIT, PASS], {"world": world, "held": x["held"]})
    assert new.store == old.store
    ev = Evaluator(nb, **BASE)
    y, _ = ev.resolve({"world": world, "held": x["held"]}, ask(*AMEND))
    _, v = ev.resolve(y, ask(*SUBMIT))
    assert v["decide.decision"].warnings == (("cannot be determined", "changes_something"),)


def test_the_metric_reads_every_held_case_on_both():
    x = initial()
    world = {**x["world"], **{("p2", k): v for (_, k), v in x["world"].items()}}
    world[("p2", "draft")] = (BAD, 2)
    x0 = {"world": derive(world), "held": HeldState({"p1": None, "p2": None})}
    old, ob, new, nb = pair()
    drive(ob, nb, [AMEND, TAKE_READING, ("ivy", "amend", "p2", {"draft": V2}), TAKE_READING], x0)
    assert new.store == old.store


def test_a_late_change_makes_the_permissible_decision_stale_on_both():
    _, ob, _, nb = pair()
    x = drive(ob, nb, [AMEND])
    a, b = Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)
    for move, other in ((SUBMIT, ("ivy", "amend", "p1", {"draft": SAME})), (TAKE_READING, AMEND)):
        later, _ = a.resolve(x, ask(*other))
        _, vx = a.resolve(x, ask(*move), late=later)
        _, vy = b.resolve(x, ask(*move), late=later)
        same(vx, vy, f"late {move}")
        # submit writes no variable, so it is applied; the assessment's write is y, so it is stale
        assert vy["actuate.move_result"].kind == ("applied" if move == SUBMIT else "stale")
    y = drive(ob, nb, [SUBMIT, PASS, TAKE_READING], x)
    later, _ = a.resolve(y, ask(*TAKE_READING))
    _, vx = a.resolve(y, ask(*RELEASE), late=later)
    _, vy = b.resolve(y, ask(*RELEASE), late=later)
    same(vx, vy, "late release")
    assert vy["actuate.move_result"].kind == "stale"


def test_an_unsupported_rule_form_is_refused_when_the_game_is_declared():
    with pytest.raises(ValueError, match="directional"):
        lx.eligibility(rules={"amend": "directional"})


def test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one():
    for variant in ("hookup bound", "hookup unbound"):
        _, ob, _, nb = pair(variant)
        assert [b.name for b in nb.reduce().blocks] == [b.name for b in ob.reduce().blocks]
        assert nb.nulls == ob.nulls and nb.folded == ob.folded
        # the FA-1 resolution has no coupling C-K4:binding to switch off (its wires stay with an execute)
        assert nb.filling.off == ob.filling.off - {"C-K4:binding"}


def reading():
    """The game with ``view``, a read of the draft and the released result, granted under the empty roles slot."""
    base = lx.eligibility()
    stages = (None, "amend", "review", "released")
    view = Action("view", frozenset(), stages, kind="read", rel=frozenset({"draft", "released"}))
    roles = Roles(None, base.roles.grants | {("none", "view", "*")})
    return replace(base, actions=(*base.actions, view), roles=roles)


def test_a_declared_rel_a_read_returns_the_values_the_world_holds():
    ev = Evaluator(lx.board(fx.Board(), reading()), **BASE)
    x, _ = ev.resolve(initial(), ask(*AMEND))
    nxt, v = ev.resolve(x, ask("ivy", "view", "p1"))
    seen = v["observation.observation"]
    assert seen[("p1", "draft")].value == V2 and seen[("p1", "released")].value == V1
    assert seen[("p1", "draft")].token == x["world"][("p1", "draft")][1]
    assert v["actuate.move_result"].kind == "applied" and v["actuate.move_result"].written == ()
    assert nxt["world"] == x["world"]
    assert nxt["held"].sigma == x["held"].sigma


# R-3: the reduced example fills only slots (the checker is tested in test_logical_slots).

SOURCE = Path(lx.__file__)


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(SOURCE.read_text(encoding="utf-8")) == []
