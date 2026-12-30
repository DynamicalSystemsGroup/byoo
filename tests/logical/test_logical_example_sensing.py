"""R-2 and R-3 on the sensing example (WP14d-U7b).

The reduced game (``logical.examples.sensing``) is declarations and slot content only, and handles the
anomaly by the process declarations alone (its conditions, guards, affordances and events). Driven through
the scripts of ``tests/functional/test_example_sensing.py`` it gives, at every resolution, the same value on every
port the functional resolution has: decisions, writes (the world), events, persisted entries, replies and the log.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, Pos, Shock
from functional.evaluate import Evaluator
from functional.examples.sensing import Post, x0
from logical import components, oracles
from logical.components import BASE
from logical.declarations import Action, Roles
from logical.examples import sensing as lx
from logical.slots import fills_only_slots
from support.hookup import keep, own

JUMP = Shock({("c1", "reading_a"): 30.0, ("c1", "reading_b"): 29.5})
UNDRAWN_B = x0(a=30.0)
del UNDRAWN_B["world"][("c1", "reading_b")]
CASES = {
    "plausible reading accepted": (x0(a=12.0, b=12.0), ["accept"]),
    "a jump refuses accept, flag corroborates": (x0(a=30.0), ["accept", "flag"]),
    "confirm after corroboration": (x0(), [("reject", JUMP), "flag", "reject", "confirm"]),
    "sensor b never observed": (UNDRAWN_B, ["flag", "confirm", "reject"]),
    "b changes before confirm actuates": (
        x0(a=30.0, b=29.5),
        ["flag", ("confirm", Shock({("c1", "reading_b"): 29.0}))],
    ),
    "contradicting sensor b": (x0(a=30.0, b=10.0), ["flag", "confirm", "reject"]),
    "reports logged observed": (
        x0(a=30.0, b=11.0),
        [("flag", Shock({("c1", "reading_a"): 31.0, ("c1", "reading_b"): 12.0})), "flag"],
    ),
    "corroboration exactly at the acceptable range": (
        x0(a=30.0, b=29.0),
        ["flag", "reject", "confirm"],
    ),
    "just outside the acceptable range": (x0(a=30.0, b=28.9), ["flag", "confirm", "reject"]),
    "anomaly exactly at the plausible change": (x0(a=15.0), ["accept", "flag"]),
    "refusals": (
        x0(),
        ["confirm", "reject", ("accept", Shock(disposition="no answer")), "accept"],
    ),
}


def ask(action, shock=None, who="wes", case="c1", params=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def moves(script):
    return [m if isinstance(m, tuple) else (m, None) for m in script] + [
        ("accept", None, "zed"),
        ("accept", None, "wes", "c9"),
        ("accept", None, "wes", "c1", {"x": 1}),
        ("publish", None),
    ]


def pair(bind):
    """The functional post and the reduced one, each bound by ``bind`` (a post binds no persisting hookup itself)."""
    old, new = Post(), Post()
    return old, bind(old.binding(), old), new, bind(lx.board(new), new)


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("hooked", [True, False])
def test_the_reduced_game_gives_the_same_value_on_every_port_at_every_resolution(hooked, case):
    x, script = CASES[case]
    old, ob, new, nb = pair(own if hooked else keep)
    a, b = Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)
    xs = ys = x
    for move in moves(script):
        xs, vx = a.resolve(xs, ask(*move))
        ys, vy = b.resolve(ys, ask(*move))
        assert xs == ys
        assert {k: vy[k] for k in vx} == vx
    assert new.store == old.store and bool(old.store) == hooked
    assert new.stores == old.stores
    assert new.seen == old.seen


def test_the_anomaly_is_handled_by_declarations_alone():
    decl = lx.watch()
    assert decl.metric is None and decl.tau("flag", None, {}).stage == "corroborating"
    flow = {a.name: (a.at, a.guards) for a in decl.actions}
    assert flow["flag"] == (("monitoring",), (("MUST", "anomalous"),))
    assert flow["accept"] == (("monitoring",), (("MUST NOT", "anomalous"),))
    assert flow["confirm"] == (("corroborating",), (("MUST", "corroborated"),))
    assert flow["reject"] == (("corroborating",), (("MUST", "contradicted"),))
    assert [e.kind for e in decl.events] == ["flagged"]
    written = {a.name: a.written({}) for a in decl.actions}  # Wr: the scope check's input
    assert written == {
        "accept": {"accepted"},
        "flag": set(),
        "confirm": {"accepted"},
        "reject": set(),
    }


def test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one():
    _, ob, _, nb = pair(keep)
    assert {b.name for b in ob.reduce().blocks} <= {b.name for b in nb.reduce().blocks}
    assert nb.nulls == ob.nulls
    assert {"measure inputs", "oracle calls", "metric evaluation", "rule check"} <= nb.folded


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(Path(lx.__file__).read_text(encoding="utf-8")) == []


def test_a_late_move_of_another_case_does_not_make_the_move_stale_on_either():
    """Positions are read for the move's case only (sigma_reads is ``case``), whatever else is held."""
    x = x0(a=30.0)
    x["world"] |= {("c2", k): v for (_, k), v in x["world"].items()}
    x["held"] = HeldState({"c1": Pos("monitoring"), "c2": Pos("monitoring")})
    _, ob, _, nb = pair(keep)
    a, b = Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)
    other, _ = a.resolve(x, ask("flag", case="c2"))
    assert other["held"].sigma["c2"].stage == "corroborating"
    _, vx = a.resolve(x, ask("flag"), late=other)
    _, vy = b.resolve(x, ask("flag"), late=other)
    assert {k: vy[k] for k in vx} == vx
    assert vy["actuate.move_result"].kind == "applied" and vy["actuate.move_result"].written == ()
    _, vz = a.resolve(x, ask("flag", case="c2"), late=other)
    _, vw = b.resolve(x, ask("flag", case="c2"), late=other)
    # the late move put c2 where flag leads: flag changes nothing there, so it is applied without the stale test
    assert vz["actuate.move_result"].kind == vw["actuate.move_result"].kind == "applied"


def reading(*extra):
    """The game with ``view``, a read of both readings, and the executes ``extra``, granted to the officer."""
    base = lx.watch()
    stages = ("monitoring", "corroborating")
    view = Action(
        "view", frozenset(), stages, kind="read", rel=frozenset({"reading_a", "reading_b"})
    )
    names = ("view", *(e.name for e in extra))
    grants = base.roles.grants | {("watch officer", n, "*") for n in names}
    actions = (*base.actions, view, *extra)
    return replace(base, actions=actions, roles=Roles(base.roles.mu, frozenset(grants)))


def test_a_declared_rel_a_read_returns_the_values_the_world_holds():
    post = Post()
    ev = Evaluator(lx.board(post, reading()), **BASE)
    x = x0(a=12.0, b=11.5)
    nxt, v = ev.resolve(x, ask("view"))
    seen = v["observation.observation"]
    assert seen[("c1", "reading_a")].value == 12.0 and seen[("c1", "reading_b")].value == 11.5
    assert seen[("c1", "reading_a")].source == "sensor a"
    assert v["actuate.move_result"].kind == "applied" and v["actuate.move_result"].written == ()
    assert nxt["world"] == x["world"]
    assert nxt["held"].sigma == x["held"].sigma


def test_a_consider_execute_runs_its_process_and_changes_neither_the_world_nor_the_positions():
    consider = oracles.execute("consider", at=("monitoring", "corroborating"))
    post = Post()
    binding = lx.board(post, reading(consider))
    process = {"consider": lambda scoped: tuple(("seen", it.now) for it in scoped.items)}
    oracle_calls = components.oracle_calls((), process)
    binding = replace(binding, binds={**binding.binds, "oracle calls": oracle_calls})
    ev = Evaluator(binding, **BASE)
    x = x0(a=30.0)
    for before in (x, ev.resolve(x, ask("flag"))[0]):
        nxt, v = ev.resolve(before, ask("consider"))
        assert v["actuate.move_result"].kind == "applied" and v["actuate.move_result"].written == ()
        assert nxt["world"] == before["world"]
        assert nxt["held"].sigma == before["held"].sigma and nxt["held"].y == before["held"].y
        assert nxt["held"].n == before["held"].n + 1
