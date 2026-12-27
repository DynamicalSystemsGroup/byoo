"""R-2 and R-3 on the sensing example (WP14d-U7b).

The reduced class (``logical.examples.sensing``) is declarations and slot content only, and handles the
anomaly by the process declarations alone (its conditions, guards, affordances and events). Driven through
the scripts of ``tests/functional/test_example_sensing.py`` it gives, at every step, the same value on every
port the functional step has: decisions, writes (the world), events, persisted entries, replies and the log.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, Shock
from functional.evaluate import Evaluator
from functional.examples.sensing import Post, x0
from logical.components import BASE
from logical.examples import sensing as lx
from logical.slots import fills_only_slots

JUMP = Shock({("c1", "reading_a"): 30.0, ("c1", "reading_b"): 29.5})
UNDRAWN_B = x0(a=30.0)
del UNDRAWN_B["world"][("c1", "reading_b")]
CASES = {
    "plausible reading accepted": (x0(a=12.0, b=12.0), ["accept"]),
    "a jump refuses accept, flag corroborates": (x0(a=30.0), ["accept", "flag"]),
    "confirm after corroboration": (x0(), [("reject", JUMP), "flag", "reject", "confirm"]),
    "sensor b never observed": (UNDRAWN_B, ["flag", "confirm", "reject"]),
    "b changes before confirm lands": (
        x0(a=30.0, b=29.5),
        ["flag", ("confirm", Shock({("c1", "reading_b"): 29.0}))],
    ),
    "contradicting sensor b": (x0(a=30.0, b=10.0), ["flag", "confirm", "reject"]),
    "reports logged observed": (
        x0(a=30.0, b=11.0),
        [("flag", Shock({("c1", "reading_a"): 31.0, ("c1", "reading_b"): 12.0})), "flag"],
    ),
    "corroboration exactly at the tolerance": (x0(a=30.0, b=29.0), ["flag", "reject", "confirm"]),
    "just outside the tolerance": (x0(a=30.0, b=28.9), ["flag", "confirm", "reject"]),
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


def pair(verbose):
    old, new = Post(verbose=verbose), Post(verbose=verbose)
    return old, old.binding(), new, lx.board(new)


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("verbose", [True, False])
def test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step(verbose, case):
    x, script = CASES[case]
    old, ob, new, nb = pair(verbose)
    a, b = Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)
    xs = ys = x
    for move in moves(script):
        xs, vx = a.step(xs, ask(*move))
        ys, vy = b.step(ys, ask(*move))
        assert xs == ys
        assert {k: vy[k] for k in vx} == vx
    assert new.store == old.store and bool(old.store) == verbose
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
    _, ob, _, nb = pair(False)
    assert {b.name for b in ob.reduce().blocks} <= {b.name for b in nb.reduce().blocks}
    assert nb.nulls == ob.nulls
    assert {"loss inputs", "oracle calls", "loss evaluation", "rule check"} <= nb.folded


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(Path(lx.__file__).read_text(encoding="utf-8")) == []
