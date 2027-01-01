"""R-2 and R-3 on the traceability example (WP14d-U7b).

The reduced game (``logical.examples.traceability``) is declarations and slot content only. Driven through
the scripts of ``tests/functional/test_example_traceability.py`` under each variant its tests use, it gives,
at every resolution, the same value on every port the functional resolution has: decisions, writes (the world), events,
persisted entries, replies, and the ledger stores.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

import pytest
from functional import base as ex
from functional.base import BASE as BASE_OLD
from functional.base import Act, Belief, HeldState, Permissible, Read, Shock, UnknownFact, refused
from functional.evaluate import Evaluator
from functional.examples.traceability import (
    GUARDS,
    Ev,
    Office,
    Req,
    Trace,
    all_evidenced,
    shortfall,
    untraced,
)
from logical import components
from logical.components import BASE, rule_check
from logical.declarations import Action
from logical.examples import traceability as lx
from logical.slots import fills_only_slots

REQS = {"R1": Req(0.9, 1), "R2": Req(5.0, 1)}
REVISED = {"R1": Req(0.99, 2), "R2": Req(5.0, 1)}
X0 = {"world": {("c1", "requirements"): (REQS, 1)}, "held": HeldState({"c1": None, "c2": None})}
EVIDENCE = {"R1": Ev("ev-1", 0.97, 1), "R2": Ev("ev-2", 4.0, 1)}
TO_ATTEST = [
    ("ash", "open", "c1"),
    ("ash", "record", "c1", {"evidence": EVIDENCE}),
    ("ash", "submit", "c1"),
    ("ivy", "pass", "c1"),
]
ATTEST = ("eli", "attest", "c1", {"attestation": "Meets intent; R2 accepted at 4.0"})
TAKE_READING = ("eli", "a_y", None)
REOPEN = ("eli", "reopen", "c1")
MOVED = Shock({("c1", "requirements"): REVISED})
STALE_ATTEST = [*TO_ATTEST, (*ATTEST, MOVED)]
FRESH = {"evidence": {**EVIDENCE, "R1": Ev("ev-3", 0.995, 2)}}
PARTIAL = ("ash", "record", "c1", {"evidence": {"R1": EVIDENCE["R1"]}})
BARE = [
    ("ash", "open", "c2"),
    ("ash", "submit", "c2"),
    ("ivy", "pass", "c2"),
    (*ATTEST[:2], "c2", ATTEST[3]),
]
SCRIPTS = {
    "to closed and measured": [*TO_ATTEST, ATTEST, TAKE_READING],
    "wrong roles and stages": [
        *TO_ATTEST,
        ("ash", *ATTEST[1:]),
        ("ivy", *ATTEST[1:]),
        ("ash", "a_y", None),
        ("ivy", "a_y", None),
        ("ash", "open", "c9"),
        ("ash", "reopen", "c1"),
        ("eli", "record", "c1", {"evidence": {}}),
    ],
    "engineer early": [*TO_ATTEST[:2], ATTEST, ("eli", *TO_ATTEST[1][1:]), ("eli", "submit", "c1")],
    "partial and absent evidence": [TO_ATTEST[0], PARTIAL, *TO_ATTEST[2:], ATTEST]
    + [TO_ATTEST[0], *TO_ATTEST[2:], ATTEST],
    "no requirements record": BARE,
    "blank attestation": [*TO_ATTEST, ("eli", "attest", "c1", {"attestation": ""})],
    "stale attest, re-check": [*STALE_ATTEST, ATTEST, ("ash", "reopen", "c1")],
    "reopen without a change": [*TO_ATTEST, ATTEST, REOPEN],
    "outside change reported, one rerun record": [
        *STALE_ATTEST,
        REOPEN,
        ("ash", "record", "c1", FRESH),
        *TO_ATTEST[2:],
        ATTEST,
    ],
    "no change, then measurement": [*TO_ATTEST, ATTEST, TAKE_READING],
    "reported once over two resolutions": [*STALE_ATTEST, ATTEST, REOPEN],
    "unverified request ends the resolution": [*STALE_ATTEST, ("zed", "open", "c2"), REOPEN],
    "reported on a resolution about another case": [*STALE_ATTEST, ("ash", "open", "c2")],
    "measurements": [TAKE_READING, *TO_ATTEST, TAKE_READING, (*ATTEST, MOVED), TAKE_READING],
    "measurement stale on a changed record": [
        *TO_ATTEST,
        (*TAKE_READING, MOVED),
        (*TAKE_READING, Shock({("c2", "requirements"): REQS})),
    ],
    "malformed drafts": [
        ("ash", "open", "c1", {"x": 1}),
        ("ash", "publish", "c1"),
        ("ash", "a_y", "c1"),
        ("ash", "a_y", None, {"x": 1}),
        ("ash", "open", "c1"),
    ],
    "ledger with refusals": [
        *STALE_ATTEST,
        REOPEN,
        ("ivy", "submit", "c1"),
        ("zed", "open", "c2"),
    ],
    "silent systems of record": [*TO_ATTEST, (*ATTEST, Shock(disposition="no receipt"))],
    "evidence of another shape": [TO_ATTEST[0], ("ash", "record", "c1", {"evidence": None})],
}
VARIANTS = {
    "default": {},
    "rules gone": {"rules": {}},
    "record elementwise": {"rules": {"record": "elementwise"}},
    "bad game": {
        "guards": {**GUARDS, "attest": (("MUST", all_evidenced), ("MUST NOT", all_evidenced))}
    },
    "no preparer grants": {"grants": frozenset()},
    "star role": {
        "grants": lx.GRANTS - {("engineer", "attest", "attest")} | {("*", "attest", "attest")}
    },
}


def scaled(cases):
    """A shortfall measure whose values fall between epsilon 0.5 and 0.6."""
    return 0.55 * shortfall(cases)


def malformed(cases):
    """A measure whose output is none of a non-negative number: refused (F-B29)."""
    return -1


def counted(cases):
    """A measure that gives an integer where a real is read."""
    return int(shortfall(cases))


def at_epsilon(cases):
    """A measure that gives exactly the shortfall's acceptable range (0.5): not over it."""
    return 0.5


def tiny(cases):
    """A measure that gives a value in (0, 0.1], over the untraced acceptable range (0) and under the shortfall's."""
    return 0.05


RAISING = (untraced, lambda cases: 1 / 0)  # a measure that raises: a code failure (C-B5.10)
MEASURES = {
    "exactly the acceptable range": (at_epsilon, at_epsilon),
    "a value in (0, 0.1]": (tiny, tiny),
    "scaled shortfall": (untraced, scaled),
    "a malformed output": (untraced, malformed),
    "integer outputs": (counted, counted),
    "a measure that raises": RAISING,
}
OVER_EPSILON = ("measurements", "to closed and measured", "no change, then measurement")


def ask(who, action, case, params=None, shock=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
        "receipt input": {"receipts": ()},
    }


def pair(measures=None, **kw):
    """The functional office and the reduced one over the same rig slots.

    A default variant leaves the reduced game to its own tables; a varied one gives both the same values.
    """
    extra = {} if measures is None else {"measures": measures}
    old = Office(Trace(**kw), **extra)
    new = Office(Trace(**kw), **extra)
    reduced = lx.board(new, lx.trace(**kw) if kw else None)
    return old, old.binding(), new, reduced


def resolution_both(a, b, x, y, move):
    shock = None
    if isinstance(move[-1], Shock):
        *move, shock = move
    x, vx = a.resolve(x, ask(*move, shock=shock))
    y, vy = b.resolve(y, ask(*move, shock=shock))
    assert x == y
    assert {k: vy[k] for k in vx} == vx
    return x, y


def drive(old_binding, new_binding, moves, x0=X0):
    a, b = Evaluator(old_binding, **BASE_OLD), Evaluator(new_binding, **BASE)
    x = y = x0
    for move in moves:
        x, y = resolution_both(a, b, x, y, move)


def same_stores(old, new):
    assert new.stores == old.stores
    assert new.seen == old.seen


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize("variant", VARIANTS)
def test_the_reduced_game_gives_the_same_value_on_every_port_at_every_resolution(variant, script):
    old, ob, new, nb = pair(**VARIANTS[variant])
    drive(ob, nb, SCRIPTS[script])
    same_stores(old, new)


@pytest.mark.parametrize(
    "moves", [[TO_ATTEST[0], TO_ATTEST[2], TAKE_READING], [(*TAKE_READING, MOVED), TAKE_READING]]
)
def test_a_stored_evidence_record_of_another_shape_gives_the_same_value_on_every_port(moves):
    """Log's rerun over it never under-reports: every requirement, with why (C-K2.3)."""
    x0 = {"world": {**X0["world"], ("c1", "evidence"): (None, 1)}, "held": X0["held"]}
    old, ob, new, nb = pair()
    drive(ob, nb, moves, x0)
    same_stores(old, new)
    why = "the observation gives 'evidence' a value of the shape NoneType, not a mapping of Ev"
    rerun = [{"rerun": ("R1", "R2"), "cannot be determined": why}] if MOVED in moves[0] else []
    assert [z.payload for z in old.stores["rerun records"]] == rerun


# U: a key whose text cannot be read (neither ordered nor shown), though it can be logged
U = type("Unshown", (str,), dict.fromkeys(["__str__", "__repr__"], lambda self: 1 / 0))("U")
CUT = tuple.__new__  # an entry built around its constructor, with too few fields
# P: a key with no canonical form, neither shown nor ordered
P = type("Plain", (), dict.fromkeys(["__str__", "__repr__"], lambda self: 1 / 0))()
O = object()  # shown, but with no canonical form either
# a mapping whose entries cannot be read
BROKEN = type(
    "Broken",
    (Mapping,),
    {
        "__getitem__": lambda s, k: len(None),
        "__iter__": lambda s: iter("k"),
        "__len__": lambda s: 1,
    },
)
R2, EV1 = {"R2": REQS["R2"]}, EVIDENCE["R1"]  # a requirement and an evidence record that fit
NAN = float("nan")  # a number Log's hash refuses, as it does infinity
DEEP, CYCLE = [], []  # nested too deep to serialise, and a list that holds itself
for _ in range(3000):
    DEEP = [DEEP]
CYCLE.append(CYCLE)
PAST = 0  # nested 64 deep: in its parameters' mapping, one level past the bound
for _ in range(64):
    PAST = [PAST]
SHAPES = {"evidence": "a mapping of Ev", "requirements": "a mapping of Req or none"}
ODD = {  # a record of another shape, stored, and the requirements written outside at open (C-K2.3)
    "an evidence entry with no rev": ({"evidence": {"R1": 5}}, REVISED, ("R1", "R2")),
    "requirements as a list": ({}, ["R1"], ()),
    "requirements as text": ({}, "x", ()),
    "a requirement with no rev": ({"evidence": EVIDENCE}, {"R1": 3}, ("R1",)),
    "a requirement's rev as text": ({"evidence": EVIDENCE}, {"R1": Req(0.9, "2")}, ("R1",)),
    "a requirement's rev as none": ({"evidence": EVIDENCE}, {"R1": Req(0.9, None)}, ("R1",)),
    "an evidence rev as text": ({"evidence": {"R1": Ev("e", 0.97, "1")}}, REVISED, ("R1", "R2")),
    "an evidence value as text": ({"evidence": {"R1": Ev("e", "a", 1)}}, REVISED, ("R1", "R2")),
    "an evidence entry cut short": ({"evidence": {"R1": CUT(Ev, ("e",))}}, REVISED, ("R1", "R2")),
    "a requirements entry cut short": ({"evidence": EVIDENCE}, {"R1": CUT(Req, (0.9,))}, ("R1",)),
    "a requirement's id that cannot be shown": ({"evidence": EVIDENCE}, {U: 3}, (U,)),
    "a requirement's id with no canonical form": ({"evidence": EVIDENCE}, {**R2, P: 3}, ("R2",)),
    "a requirement's id that is a bare object": ({"evidence": EVIDENCE}, {**R2, O: 3}, ("R2",)),
    "an evidence id with no canonical form": ({"evidence": {P: EV1}}, REVISED, ("R1", "R2")),
    "a requirement's id that is not finite": ({"evidence": EVIDENCE}, {**R2, NAN: 3}, ("R2",)),
}


@pytest.mark.parametrize("odd", ODD)
def test_a_record_of_another_shape_gives_the_same_value_on_every_port(odd):
    """Its guards and metrics cannot be determined; Log's rerun never under-reports, with why."""
    stored, written, rerun = ODD[odd]
    x0 = {**X0, "world": {**X0["world"], **{("c1", k): (v, 1) for k, v in stored.items()}}}
    opened = (*TO_ATTEST[0], Shock({("c1", "requirements"): written}))
    old, ob, new, nb = pair()
    drive(ob, nb, [opened, *TO_ATTEST[2:], TAKE_READING, ATTEST], x0)
    same_stores(old, new)
    k, v = ("evidence", stored["evidence"]) if written is REVISED else ("requirements", written)
    found = type(v).__name__  # and, in a mapping, its first entry that does not fit
    if isinstance(v, dict) and (key := next((k for k in v if not isinstance(k, str)), None)):
        found += f" whose key is of type {type(key).__name__}"  # by its type alone, never its value
    elif isinstance(v, dict) and "R1" in v:
        found += f" whose entry 'R1' is of type {type(v['R1']).__name__}"
    why = f"the observation gives {k!r} a value of the shape {found}, not {SHAPES[k]}"
    assert [z.payload for z in old.stores["rerun records"]] == [{"rerun": rerun, CBD: why}]


@pytest.mark.parametrize(
    "value",
    [{"evidence": {P: EV1}}, {"evidence": O}]
    + [{"evidence": {**EVIDENCE, "R1": Ev("e", float(x), 1)}} for x in ("nan", "inf")]
    + [{"evidence": DEEP}, {"evidence": CYCLE}, {"evidence": PAST}, {"evidence": BROKEN()}],
)
def test_a_move_giving_a_value_that_cannot_be_logged_is_a_malformed_draft_on_both_bindings(value):
    """Its refusal is logged, so it carries no move whose value has no canonical form."""
    old, ob, new, nb = pair()
    drive(ob, nb, [TO_ATTEST[0], ("ash", "record", "c1", value)])
    same_stores(old, new)
    assert old.stores["case log"][-1].payload["decision"].refusals[0][1] == ("malformed draft",)


def test_the_nesting_bound_is_fixed_whatever_the_recursion_limit():
    """A value within the bound can be logged and one past it cannot, with the interpreter's limit raised too."""
    assert ex.loggable(PAST) and not ex.loggable({"evidence": PAST})
    limit = sys.getrecursionlimit()
    sys.setrecursionlimit(5000)
    try:
        old, ob, new, nb = pair()
        drive(ob, nb, [TO_ATTEST[0], ("ash", "record", "c1", {"evidence": DEEP})])
        same_stores(old, new)
        assert old.stores["case log"][-1].payload["decision"].refusals[0][1] == ("malformed draft",)
    finally:
        sys.setrecursionlimit(limit)


@pytest.mark.parametrize("script", OVER_EPSILON)
@pytest.mark.parametrize("measures", MEASURES)
def test_other_measures_give_the_same_values_on_every_port(measures, script):
    """The measures are bound slots: the metrics' conditions and acceptable ranges read their outputs alike."""
    old, ob, new, nb = pair(measures=MEASURES[measures])
    drive(ob, nb, SCRIPTS[script])
    same_stores(old, new)


def test_late_actuations_give_the_same_values():
    """The functional test's checks of the positions read being stale-tested, on both bindings."""
    _, ob, _, nb = pair()
    ev = [Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)]
    x = [e.resolve(X0, ask(*TO_ATTEST[0]))[0] for e in ev]
    for m in TO_ATTEST[1:3]:
        x = [e.resolve(s, ask(*m))[0] for e, s in zip(ev, x, strict=True)]
    later = [e.resolve(s, ask(*TO_ATTEST[3]))[0] for e, s in zip(ev, x, strict=True)]
    got = [
        e.resolve(s, ask("ivy", "redirect", "c1"), late=lt)
        for e, s, lt in zip(ev, x, later, strict=True)
    ]
    assert got[0][1]["actuate.move_result"].kind == got[1][1]["actuate.move_result"].kind == "stale"
    assert {k: got[1][1][k] for k in got[0][1]} == got[0][1]
    other = [e.resolve(s, ask("ash", "open", "c2"))[0] for e, s in zip(ev, x, strict=True)]
    got = [
        e.resolve(s, ask("ivy", "redirect", "c1"), late=o)
        for e, s, o in zip(ev, x, other, strict=True)
    ]
    assert (
        got[0][1]["actuate.move_result"].kind == got[1][1]["actuate.move_result"].kind == "applied"
    )
    assert (
        got[0][1]["actuate.move_result"].written == got[1][1]["actuate.move_result"].written == ()
    )
    assert {k: got[1][1][k] for k in got[0][1]} == got[0][1]


def test_a_rule_refusal_reads_the_same_on_both_bindings():
    """An elementwise rule on record refuses a rising estimate (inform only never does)."""
    _, ob, _, nb = pair(rules={"record": "elementwise"})
    drive(ob, nb, TO_ATTEST[:2])
    ev = Evaluator(nb, **BASE)
    x, _ = ev.resolve(X0, ask(*TO_ATTEST[0]))
    _, values = ev.resolve(x, ask(*TO_ATTEST[1]))
    assert values["decide.decision"].refusals == (
        ("rule check", ("improvement rule broken",), ("record",)),
    )


def reading():
    """The game with ``view``, a read of the requirements and the evidence, granted to the engineer."""
    base = lx.trace(grants=lx.GRANTS | {("engineer", "view", "*")})
    view = Action("view", frozenset(), (None, *lx.SCOPE), kind="read", rel=frozenset(lx.BETA))
    return replace(base, actions=(*base.actions, view))


def test_a_declared_rel_a_read_returns_the_values_the_world_holds():
    decl = reading()
    ev = Evaluator(lx.board(Office(), decl), **BASE)
    x = X0
    for move in TO_ATTEST[:2]:
        x, _ = ev.resolve(x, ask(*move))
    nxt, v = ev.resolve(x, ask("eli", "view", "c1"))
    seen = v["observation.observation"]
    assert seen[("c1", "requirements")].value == REQS and seen[("c1", "evidence")].value == EVIDENCE
    assert v["actuate.move_result"].kind == "applied" and v["actuate.move_result"].written == ()
    assert nxt["world"] == x["world"]


def test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one():
    _, ob, _, nb = pair()
    old, new = ob.reduce(), nb.reduce()
    assert {b.name for b in old.blocks} <= {b.name for b in new.blocks}
    assert nb.nulls == ob.nulls and not nb.folded


SOURCE = Path(lx.__file__)


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(SOURCE.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize(("reqs", "held"), [(None, False), ({}, True)])
def test_absent_requirements_are_not_evidenced_and_an_empty_record_is(reqs, held):
    obs = {("c1", "requirements"): Read(reqs, 1, "r", 0), ("c1", "evidence"): Read({}, 1, "r", 0)}
    assert lx.all_evidenced(Belief("c1", {}, obs, None)) is held


MARK = UnknownFact("an unknown fact: no record of 'evidence'")
MARKED = {**X0, "world": {**X0["world"], ("c1", "evidence"): (MARK, 1)}}
CBD, BAD, FAIL = "cannot be determined", "malformed measure output", "code failure"
WHY = {CBD: MARK.reason, FAIL: "the measure raised ZeroDivisionError"}
WHY[BAD] = "the measure gave a number that is not finite or is negative"
LATE = {CBD: "the measure could not say: TimeoutError"}


def late(cases):
    """A measure that times out: it cannot say (C-B2.5)."""
    raise TimeoutError


UNSURE = {  # an inform-only rule (record) over an estimate with no value (C-K4.7)
    "an unknown input": ({}, MARKED, ((CBD, "untraced"), (CBD, "shortfall")), WHY),
    "a malformed output": ({"measures": (untraced, malformed)}, X0, ((BAD, "shortfall"),), WHY),
    "a measure that raises": ({"measures": RAISING}, X0, ((FAIL, "shortfall"),), WHY),
    "a measure that times out": ({"measures": (untraced, late)}, X0, ((CBD, "shortfall"),), LATE),
}


@pytest.mark.parametrize("case", UNSURE)
def test_an_inform_only_rule_warns_on_an_estimate_with_no_value_and_the_move_goes_on(case):
    kw, x0, warned, why = UNSURE[case]
    _, ob, _, nb = pair(**kw)
    drive(ob, nb, TO_ATTEST[:2], x0)
    ev = Evaluator(nb, **BASE)
    y, v = ev.resolve(ev.resolve(x0, ask(*TO_ATTEST[0]))[0], ask(*TO_ATTEST[1]))
    d = v["decide.decision"]
    assert isinstance(d, Permissible) and y["world"][("c1", "evidence")][0] == EVIDENCE
    assert (d.warnings, d.reasons) == (warned, {n: why[k] for k, n in warned if k in why})


@pytest.mark.parametrize(("says", "verdict"), [("refuse", "refused"), ("allow", "allowed")])
def test_an_inform_only_estimate_with_no_value_asks_the_bindings_handler(says, verdict):
    seen, u = [], Act("record", "c1", {"evidence": EVIDENCE})
    est = refused([(CBD, "untraced")], reasons={"untraced": MARK.reason})
    check = rule_check(lx.trace(), lambda *a: seen.append(a) or says)
    v = check({"move": u, "estimate": est})["verdict"]
    assert seen == [(u, ("SHOULD", "untraced"), MARK.reason)]
    assert (v.status, v.kinds, v.warnings) == (verdict, est.kinds[: says == "refuse"], ())


def test_a_handler_bound_on_the_board_is_asked_by_the_rule_check_under_inform_only():
    seen, office = [], Office(measures=(untraced, malformed))
    b = lx.board(office)
    nb = components.board(
        b.decl,
        sensors=b.binds["observation"],
        actuators=office.actuate,
        oracle_calls=b.binds["oracle calls"],
        custodian=components.Custodian(office.identify, pipeline=office.ledger_pipeline),
        handler=lambda *a: seen.append(a) or "refuse",
    )
    ev = Evaluator(nb, **BASE)
    _, v = ev.resolve(ev.resolve(X0, ask(*TO_ATTEST[0]))[0], ask(*TO_ATTEST[1]))
    assert v["decide.decision"].refusals == (("rule check", (BAD,), ("shortfall",)),)
    assert [a[1] for a in seen] == [("SHOULD", "shortfall")]


def test_a_measure_that_raises_refuses_as_a_code_failure_under_an_elementwise_rule():
    """C-B5.10: the exception is the metric's reason, on both bindings."""
    _, ob, _, nb = pair(RAISING, rules={"record": "elementwise"})
    drive(ob, nb, TO_ATTEST[:2])
    ev = Evaluator(nb, **BASE)
    _, v = ev.resolve(ev.resolve(X0, ask(*TO_ATTEST[0]))[0], ask(*TO_ATTEST[1]))
    assert v["decide.decision"].refusals == (("rule check", (FAIL,), ("shortfall",)),)
