"""R-2 and R-3 for the game example (WP14d-U7c): the reduced work queue gives the functional one's every value.

``logical.examples.game`` is declarations and slot content only. The scripts of the functional game tests are
replayed through both bindings, each on the evaluator, and at every resolution every port the functional resolution has
must hold the same value, except ``measure inputs.questions``, whose form is the base's (a mapping of each metric's
inputs by case, where the functional example's is its own ``stages`` and ``defects``); the measures of the
reduced example read that form, and the functional measures stay as they are. The ports FA-1 adds are not
compared. The world, the held state and the persisted entries are compared too. The game's analysis helpers
(``windows``, ``diagnose``, the potential and the expected reduction, the listings) are then run over the
reduced binding's own trajectory and must give the same results.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, Shock
from functional.evaluate import Evaluator
from functional.examples import game as g
from logical import resolution
from logical.components import BASE
from logical.declarations import Rule
from logical.examples import game as lx
from logical.slots import fills_only_slots
from support.hookup import drop, keep, own

FA1_PORTS = {"metric evaluation.processed"}
"""The ports the reduced resolution adds to the functional one's (FA-1)."""
FORM_PORTS = {"measure inputs.questions"}
"""The port whose form differs: the base's measure inputs, against the functional example's own."""

FLOW = [
    ("ana", "take", "c1"),
    ("ana", "fix", "c1", {"defects": 0}),
    ("ana", "a_y"),
    ("ana", "submit", "c1"),
    ("cy", "approve", "c1"),
    ("bo", "take", "c2"),
    ("bo", "submit", "c2"),
    ("cy", "approve", "c2"),
    ("ana", "a_y"),
]
REFUSALS = [
    ("ana", "a_y", "c1"),
    ("ana", "a_y", None, {"x": 1}),
    ("cy", "take", "c1"),
    ("ana", "take", "c9"),
    ("ana", "fix", "c1"),
    ("ana", "take", "c1"),
    ("ana", "fix", "c1", {"defects": 5}),
    ("ana", "submit", "c1"),
    ("ana", "fix", "c3", {"defects": 0}),
    ("ana", "take", "c3"),
    ("ana", "fix", "c3", {"defects": 0}),
    ("ana", "fix", "c3", {"defects": 7}),
    ("zz", "take", "c2"),
    ("ana", "bogus", "c1"),
    ("ana", "take", "c1", {"colour": "red"}),
    ("cy", "a_y"),
]
OUTSIDE = Shock({("c1", "defects"): 3})
SHOCK = [
    ("ana", "take", "c1"),
    ("ana", "fix", "c1", {"defects": 0}, OUTSIDE),
    ("ana", "fix", "c1", {"defects": 0}),
    ("bo", "take", "c2", {}, Shock(disposition="no answer")),
    ("cy", "a_y", None, {}, Shock({("c2", "defects"): 4})),
]
REDUCTION = [
    ("cy", "a_y"),
    ("ana", "take", "c2"),
    ("ana", "fix", "c2", {"defects": 2}),
    ("bo", "submit", "c2"),
    ("cy", "a_y"),
]
STALE = [
    ("ana", "take", "c1"),
    ("cy", "a_y", None, {}, Shock({("c3", "defects"): 9})),
    ("cy", "a_y"),
]
SCRIPTS = {
    "flow": FLOW,
    "refusals": REFUSALS,
    "shock": SHOCK,
    "expected reduction": REDUCTION,
    "stale measurement": STALE,
    "measurement then submit": [("ana", "take", "c2"), ("cy", "a_y"), ("ana", "submit", "c2")],
}
NO_TAKE = frozenset(t for t in g.GRANTS if t[1] != "take")
A_Y_AT_NONE = frozenset({t for t in g.GRANTS if t[1] != g.A_Y} | {("reviewer", g.A_Y, None)})
VARIANTS = {
    "plain": {},
    "quiet": {"bind": drop},
    "down": {"down": frozenset({"take"})},
    "bad game": {"nu": dict.fromkeys(g.TAU, (-1, -1, -1))},
    "no rules": {"nu": {}},
    "no take grant": {"grants": NO_TAKE},
    "a_y at no case": {"grants": A_Y_AT_NONE},
    "star role take": {"grants": NO_TAKE | {("*", "take", "*")}},
}


def ask(who, action, case=None, params=None, shock=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def unpack(move):
    shock, move = None, list(move)
    if isinstance(move[-1], Shock):
        shock = move.pop()
    move += [None] * (3 - len(move)) if len(move) < 3 else []
    return move, shock


def make(variant="plain"):
    """A functional floor and the reduced one over the same rig slots."""
    kw = dict(VARIANTS[variant])
    queue = g.WorkQueue(**{k: v for k, v in kw.items() if k in ("nu", "grants")})
    rest = {k: v for k, v in kw.items() if k in ("bind", "down")}
    return Bound(queue=queue, **rest), Reduced(queue=queue, **rest)


@dataclass
class Bound(g.Floor):
    """The functional floor, whose binding ``bind`` then sets (the persisting hookup as it is, or unbound)."""

    bind: Callable = keep

    def binding(self):
        return self.bind(super().binding(), self)


@dataclass
class Reduced(Bound):
    """The same rig slots; its binding is the reduced game's, on the queue's nu and grants."""

    def binding(self):
        return self.bind(lx.board(self, lx.work_queue(self.queue.nu, self.queue.grants)), self)


def grants_of(ev):
    """The grants of a reduced binding (it keeps its declarations), None for any other."""
    decl = getattr(ev.binding, "decl", None)
    return decl.roles.grants if decl else None


@pytest.fixture
def reduced(monkeypatch):
    """The game's helpers on the reduced binding: the evaluator's base, and the grants its role check reads."""
    functional = g._grants
    monkeypatch.setattr(g, "BASE", BASE)
    monkeypatch.setattr(g, "_grants", lambda ev: grants_of(ev) or functional(ev))
    yield


def same(vx, vy, where):
    assert set(vx) <= set(vy) and set(vy) - set(vx) <= FA1_PORTS, where
    for port in set(vx) - FORM_PORTS:
        assert vy[port] == vx[port], f"{where}: {port}"
    assert (vx["measure inputs.questions"] is None) == (vy["measure inputs.questions"] is None), (
        where
    )


def drive(f_old, f_new, moves, x0=None):
    a, b = Evaluator(f_old.binding(), **BASE_OLD), Evaluator(f_new.binding(), **BASE)
    x = y = x0 or g.x0()
    for n, move in enumerate(moves):
        move, shock = unpack(move)
        x, vx = a.resolve(x, ask(*move, shock=shock))
        y, vy = b.resolve(y, ask(*move, shock=shock))
        assert x == y, n
        same(vx, vy, f"resolution {n} {move}")
    return x


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize("variant", VARIANTS)
def test_the_reduced_game_gives_the_same_value_on_every_port_at_every_resolution(variant, script):
    old, new = make(variant)
    drive(old, new, SCRIPTS[script])
    assert new.store == old.store
    assert bool(old.store) == (variant != "quiet")


def test_the_reduced_questions_carry_the_base_form_and_the_same_measure_values():
    _, new = make()
    ev = Evaluator(new.binding(), **BASE)
    _, v = ev.resolve(g.x0(), ask("ana", "take", "c1"))
    now, as_if, reads = v["measure inputs.questions"]
    assert now[0]["c1"]["σ"].stage == "queued" and as_if[0]["c1"]["σ"].stage == "doing"
    assert now[2]["c3"] == {"defects": 1}
    assert (
        tuple(v["oracle calls.raw"].now) == (9, 0, 2)
        and reads == v["metric evaluation.estimate"].reads
    )


@pytest.mark.parametrize("move", [("ana", "take", "c1"), ("cy", "a_y")])
def test_an_outside_change_between_the_checks_and_actuation_makes_the_move_stale_on_both(move):
    old, new = make()
    a, b = Evaluator(old.binding(), **BASE_OLD), Evaluator(new.binding(), **BASE)
    x = g.x0()  # a record the move read changes in the state it actuates on
    other, _ = a.resolve(x, ask("cy", "a_y", None, shock=Shock({("c1", "defects"): 5})))
    _, vx = a.resolve(x, ask(*move), late=other)
    _, vy = b.resolve(x, ask(*move), late=other)
    same(vx, vy, move)
    # take writes no variable, so it is applied; the assessment's write is y, so its stale test holds
    assert vy["actuate.move_result"].kind == {"take": "applied", "a_y": "stale"}[move[1]]


def test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one():
    old, new = make()
    ob, nb = old.binding(), new.binding()
    assert [b.name for b in nb.reduce().blocks] == [b.name for b in ob.reduce().blocks]
    assert nb.nulls == ob.nulls and nb.folded == ob.folded
    assert nb.filling.off == ob.filling.off and not nb.folded


# The analysis helpers, run over the reduced binding's own trajectory.


def same_run(p, q):
    assert q.trajectory == p.trajectory and q.shocks == p.shocks and q.ages == p.ages
    assert len(q.resolutions) == len(p.resolutions)
    for n, (vx, vy) in enumerate(zip(p.resolutions, q.resolutions, strict=True)):
        same(vx, vy, f"play resolution {n}")
    assert q.floor.store == p.floor.store


@pytest.mark.parametrize(
    "kw",
    [{"seed": 0}, {"seed": 1}, {"seed": 2}, {"outside": 0.5}, {"lag": 2}, {"nu": "bad"}],
    ids=["seed 0", "seed 1", "seed 2", "outside change", "stale listings", "bad game"],
)
def test_windows_and_diagnose_give_the_same_results_on_the_reduced_runs_trajectory(reduced, kw):
    kw = dict(kw)
    bad = kw.pop("nu", None)  # the bad game: its rule rests at the start, so it has no window
    queue = g.WorkQueue(nu=dict.fromkeys(g.TAU, (-1, -1, -1))) if bad else g.WorkQueue()
    old, new = g.Floor(queue=queue, **kw), Reduced(queue=queue, **kw)
    p = g.play(old)
    q = g.play(new)
    same_run(p, q)
    assert g.windows(q.floor.store) == g.windows(p.floor.store)
    assert bool(g.windows(q.floor.store)) != bool(bad)
    assert g.measured(q.floor.store) == g.measured(p.floor.store) == g.measured_from_replies(q)
    assert g.diagnose(q) == g.diagnose(p)


def test_the_potential_and_the_exact_analysis_hold_on_the_reduced_run(reduced):
    q = g.play(Reduced())
    d = g.diagnose(q)
    assert d.failed == () and d.followed == dict.fromkeys(d.followed, True)
    assert all(w.residual == (0, 0, 0) for w in g.windows(q.floor.store))
    measured = [g.potential(L) for L, _ in g.measured(q.floor.store)]
    assert measured == sorted(measured, reverse=True) and measured[0] == 22 and measured[-1] == 0
    assert g.improving(q.floor, q.trajectory[-1]) == []
    assert len(g.reachable(q.floor)) == 100


def test_marden_s_condition_and_the_reachable_states_agree_on_both_bindings(reduced):
    old, new = g.Floor(), Reduced()
    states = g.reachable(old)
    assert g.reachable(new) == states and list(g.marden(new, states)) == []
    law = g.defect_on("c2")
    assert list(g.marden(new, states, law)) == list(g.marden(old, states, law)) != []


def test_the_expected_reduction_counts_only_actuated_estimates_on_the_reduced_run(reduced):
    floor = Reduced()
    ev, x = Evaluator(floor.binding(), **BASE), g.x0()
    for who, action, *rest in [*REDUCTION[:3], ("bo", "submit", "c2"), ("cy", "a_y")]:
        x, _ = ev.resolve(x, g.ask(who, Act(action, *(rest or [None]))))
    refused = [z for z in floor.store if z.env.kind == "refusal" and z.env.n == 2]
    assert refused and refused[0].payload["decision"].refusals[0][0] == "rule check"
    (w,) = g.windows(floor.store)
    assert w.expected == (2, -1, 0) and w.residual == (0, 0, 0)


def test_the_potential_change_is_the_estimate_on_the_reduced_binding(reduced):
    old, new = g.Floor(), Reduced()
    a, b = Evaluator(old.binding(), **BASE_OLD), Evaluator(new.binding(), **BASE)
    x, _ = a.resolve(g.x0(), g.ask("ana", Act("take", "c2")))
    menu = [*g.menu(frozenset({"worker"}), x, g.WorkQueue().grants), Act("approve", "c2")]
    menu += [Act(g.A_Y), None]
    assert [g.phi(b, x, "ana", u) for u in menu] == [g.phi(a, x, "ana", u) for u in menu]
    assert [g.successor(b, x, "ana", u) for u in menu] == [
        g.successor(a, x, "ana", u) for u in menu
    ]
    gains = set()
    for u in menu[:-3]:
        _, out = b.resolve(x, g.ask("ana", u))
        if out["actuate.move_result"] and out["actuate.move_result"].kind in g.APPLIED:
            gains.add(g.potential(out["metric evaluation.estimate"].delta))
    assert gains == {-2, -1, 0}


@pytest.mark.parametrize("variant", ["plain", "no take grant"])
def test_listings_follow_the_reduced_game_s_grants(reduced, variant):
    old, new = make(variant)
    x = g.x0()
    ev = g._quiet(new)
    expected = g.better_replies(g._quiet(old), x, "ana")
    assert g.better_replies(ev, x, "ana") == expected
    assert (expected == []) == (variant == "no take grant")
    assert g.offers(ev, x) == g.offers(g._quiet(old), x)


def test_the_analysis_data_name_the_reduced_deployment_s_objects(reduced):
    new = Reduced()
    data = new.analysis_data()
    assert tuple(data) == g.ANALYSIS_DATA and data["initial state"] == g.x0()
    assert (
        data["observer's fidelity"] == new.observation
        and data["persistence"]["persisting hookup bound"] is True
    )


@pytest.mark.parametrize(("bind", "bound"), [(keep, True), (own, True), (drop, False)])
def test_the_reduced_deployment_s_hookup_datum_follows_the_binding_the_evaluation_uses(bind, bound):
    new = Reduced()
    data = new.analysis_data(bind(new.binding(), new))
    assert data["persistence"] == {"persisting hookup bound": bound, "N_B": ()}
    assert tuple(data) == g.ANALYSIS_DATA


@pytest.mark.parametrize(("bind", "bound"), [(keep, True), (drop, False)])
def test_the_hookup_datum_follows_a_loop_binding_whose_hookup_is_unbound_after_the_floor_is_made(
    bind, bound
):
    """A ``LoopBinding`` that is not the floor's own, with its hookup bound or left unbound afterwards."""
    floor = g.Floor()
    used = bind(resolution.full(), floor)
    assert type(used) is resolution.LoopBinding
    assert (used.binds["verbose persistence"] is not None) is bound
    data = floor.analysis_data(used)
    assert data["persistence"] == {"persisting hookup bound": bound, "N_B": ()}
    assert tuple(data) == g.ANALYSIS_DATA


def test_a_default_call_of_the_reduced_deployment_s_analysis_data_equals_one_with_its_own_binding():
    new = Reduced()
    assert new.analysis_data() == new.analysis_data(new.binding())


def test_the_game_s_tables_are_declared_in_the_example_and_equal_the_functional_ones():
    for name in ("TAU", "SCOPE", "MU", "GRANTS", "RANK", "LAMBDA"):
        assert getattr(lx, name) == getattr(g, name), name
        assert getattr(lx, name) is not getattr(g, name), f"{name} is imported, not declared"
    assert lx.NU == g.NU


def test_the_defaults_of_work_queue_are_the_functional_queue_s_declarations():
    queue = g.WorkQueue()
    assert lx.work_queue() == lx.work_queue(queue.nu, queue.grants)
    assert lx.work_queue().roles.grants == frozenset(queue.grants)
    assert {a.name: a.rule for a in lx.work_queue().actions} == {
        a: Rule("directional", queue.nu[a]) for a in queue.nu
    }


# R-3: the reduced example fills only slots (the checker is tested in test_logical_slots).

SOURCE = Path(lx.__file__)


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(SOURCE.read_text(encoding="utf-8")) == []
