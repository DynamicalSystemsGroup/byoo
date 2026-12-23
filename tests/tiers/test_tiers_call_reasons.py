"""A value of the wrong kind handed to a call of the tiers part by hand gets one bounded reason in place of the
interpreter's error (WP6b-A14f-2).

The calls raised an `AttributeError` for a value that has not a part they read, and a `TypeError` for one that is no
iterable, no mapping or has no length. They raise the same class still, so every `except` that caught it does; the
reason is also a `ValueError`, as every reason of the package is, and its text is one printable line of at most
`TEXT_BOUND` characters that names the kind of the value as `byoo.shown` writes it (a class named with a newline is
shown escaped, a class named with a million characters is cut), never the value's own `repr` or `str`: no method of the
value runs. Only the read of the value is guarded: what a collaborator's own method raises is raised as it was.

The author's own hostile objects (an iterable whose `__iter__` raises) are not here: they raise their own exception.
"""

from __future__ import annotations

import types

import pytest

from byoo.process import PermissionRule, Permissions, ProcessOntology
from byoo.shown import TEXT_BOUND
from byoo.tiers import (
    Finding,
    InMemoryLedger,
    Tier,
    TierSet,
    Waiver,
    WaiverDesk,
    WaiverRoute,
    WaiverRule,
    apply_waivers,
    not_waivable,
    waiver_finding,
)

T0 = "2026-01-01T00:00:00+00:00"
AT = "2026-01-02T00:00:00+00:00"
TICKS: list[str] = []


class Probe:
    """A value of no kind any place reads, whose text methods are recorded when they run: a reason names the kind of
    a value and never asks the value for its own text."""

    def _ran(name):
        def method(self, *a):
            TICKS.append(name)
            return name

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    del _ran


class Plain:
    pass


VALUES = {
    "none": lambda: None,
    "int": lambda: 5,
    "object": Plain,
    "newline-kind": lambda: type("x\ny", (), {})(),
    "big-kind": lambda: type("n" * 10**6, (), {})(),
    "bidi-kind": lambda: type("a\u202eb\u2066c", (), {})(),
}
A = Tier("a", False, True, False)
B = Tier("b", True, False, False)


def tiers():
    return TierSet((A, B))


def ledger():
    return InMemoryLedger([Waiver("c", "s", "j", "p", T0)])


def desk(**kw):
    onto = ProcessOntology(permissions=(PermissionRule(role="r", action="waive", allow=True),))
    held = {"ledger": InMemoryLedger(), "permissions": Permissions(onto), "tiers": tiers()} | kw
    return WaiverDesk(
        held["ledger"],
        held["tiers"],
        held["permissions"],
        route=held.get("route"),
        admissibility=held.get("admissibility"),
    )


RULE = WaiverRule("a", "waive", "j", "x", "rule", "record")


def route(**kw):
    args = {"tiers": tiers(), "rules": [RULE], "rule_tiers": {"c": "a"}} | kw
    return WaiverRoute(**args)


PARAMS = {"rule": "c", "record": "s"}
ATTACH = {"j": "because"}
FOUND = types.SimpleNamespace(id="c", record="s", tier="a")


def entry(**kw):
    held = {"action": "waive", "parameters": PARAMS, "attachments": (1,), "actor": "p", "at": T0}
    return types.SimpleNamespace(**(held | kw))


def waive(v, **kw):
    return desk(**kw).waive("r", v, "j", "p", AT)


# each: the call with the wrong value at one place, the class the call raised before, the values that are not wrong
CALLS = {
    "waiver_finding": (lambda v: waiver_finding(v), AttributeError, ()),
    "not_waivable finding": (lambda v: not_waivable(v, B), AttributeError, ()),
    "not_waivable tier": (lambda v: not_waivable(Finding("c", "s", "b"), v), AttributeError, ()),
    "apply_waivers findings": (
        lambda v: apply_waivers(v, ledger(), tiers(), at=AT),
        TypeError,
        (),
    ),
    "apply_waivers a finding": (
        lambda v: apply_waivers([v], ledger(), tiers(), at=AT),
        AttributeError,
        (),
    ),
    "apply_waivers tiers": (
        lambda v: apply_waivers([Finding("c", "s", "a")], ledger(), v, at=AT),
        AttributeError,
        (),
    ),
    "apply_waivers ledger": (
        lambda v: apply_waivers([Finding("c", "s", "a")], v, tiers(), at=AT),
        AttributeError,
        (),
    ),
    "desk finding": (lambda v: waive(v), AttributeError, ()),
    "desk tiers": (lambda v: waive(Finding("c", "s", "a"), tiers=v), AttributeError, ()),
    "desk ledger": (lambda v: waive(Finding("c", "s", "a"), ledger=v), AttributeError, ()),
    "desk permissions": (
        lambda v: waive(Finding("c", "s", "a"), permissions=v),
        AttributeError,
        (),
    ),
    "desk route": (lambda v: waive(Finding("c", "s", "a"), route=v), AttributeError, ("none",)),
    "desk admissibility": (
        lambda v: waive(Finding("c", "s", "a"), admissibility=v),
        AttributeError,
        ("none",),
    ),
    "ledger append": (lambda v: InMemoryLedger().append(v), AttributeError, ()),
    "ledger records": (lambda v: InMemoryLedger(v), TypeError, ()),
    "route tiers": (lambda v: route(tiers=v), AttributeError, ()),
    "route rules": (lambda v: route(rules=v), TypeError, ()),
    "route a rule": (lambda v: route(rules=[v]).rules_for("waive"), AttributeError, ()),
    "route rule tiers": (lambda v: route(rule_tiers=v), TypeError, ()),
    "route tier map": (lambda v: route(tier_map=v), TypeError, ("none",)),
    "route tier_of": (lambda v: route().tier_of(v), AttributeError, ()),
    "route match tiers": (lambda v: route().match("waive", v, "c", "s"), TypeError, ()),
    "route match rules": (
        lambda v: route().match("waive", ["a"], "c", "s", v),
        TypeError,
        ("none",),
    ),
    "route check parameters": (
        lambda v: route().check("waive", v, ATTACH, "p", [FOUND], AT),
        AttributeError,
        (),
    ),
    "route check attachments": (
        lambda v: route().check("waive", PARAMS, v, "p", [FOUND], AT),
        AttributeError,
        (),
    ),
    "route check findings": (
        lambda v: route().check("waive", PARAMS, ATTACH, "p", v, AT),
        TypeError,
        (),
    ),
    "route check a finding": (
        lambda v: route().check("waive", PARAMS, ATTACH, "p", [v], AT),
        AttributeError,
        (),
    ),
    "route ledger trajectory": (lambda v: route().ledger(v, []), TypeError, ()),
    "route ledger records": (lambda v: route().ledger([entry()], v), TypeError, ()),
    "route ledger an entry": (lambda v: route().ledger([v], []), AttributeError, ()),
    "route ledger attachments": (
        lambda v: route().ledger([entry(attachments=v)], []),
        TypeError,
        (),
    ),
    "route ledger a record": (
        lambda v: route().ledger([entry()], [v]),
        AttributeError,
        (),
    ),
    "route marked findings": (
        lambda v: route().marked(v, ledger(), at=AT),
        TypeError,
        (),
    ),
    "route marked a finding": (
        lambda v: route().marked([v], ledger(), at=AT),
        AttributeError,
        (),
    ),
}
ROWS = [
    pytest.param(call, value, id=f"{call}-{value}")
    for call, (_, _, fine) in CALLS.items()
    for value in VALUES
    if value not in fine
]


def one_line(text: str) -> bool:
    return len(text) <= TEXT_BOUND and text.isprintable()


@pytest.mark.parametrize(("call", "value"), ROWS)
def test_a_value_of_the_wrong_kind_gets_a_bounded_reason_of_the_class_the_call_raised(call, value):
    run, before, _ = CALLS[call]
    wrong = VALUES[value]()
    with pytest.raises(before) as raised:
        run(wrong)
    exc = raised.value
    assert isinstance(exc, ValueError)
    text = str(exc)
    assert one_line(text), f"{len(text)} characters, printable {text.isprintable()}"
    assert "object has no attribute" not in text and "is not iterable" not in text
    if value == "newline-kind":
        assert "x\\ny" in text


@pytest.mark.parametrize("call", sorted(CALLS))
def test_no_method_of_a_value_of_the_wrong_kind_runs(call):
    run = CALLS[call][0]
    TICKS.clear()
    probe = Probe()
    try:
        run(probe)
    except (AttributeError, TypeError, ValueError):
        pass
    assert TICKS == []


def test_a_waiver_that_cannot_be_ordered_leaves_the_ledger_as_it_was():
    held = ledger()
    before = held.records()
    for bad in (types.SimpleNamespace(id="i"), types.SimpleNamespace(id="j", at=None)):
        with pytest.raises(ValueError):
            held.append(bad)
        assert held.records() == before
    assert held.append(Waiver("c", "s", "j", "q", AT)) == Waiver("c", "s", "j", "q", AT).id
    assert len(held.records()) == 2


def test_a_reason_is_raised_in_place_of_the_error_not_after_it():
    with pytest.raises(AttributeError) as raised:
        waiver_finding(None)
    assert raised.value.__cause__ is None
    assert raised.value.__suppress_context__


def test_what_a_collaborator_raises_is_raised_as_it_was():
    boom = types.SimpleNamespace(check=lambda action: (_ for _ in ()).throw(AttributeError("mine")))
    with pytest.raises(AttributeError, match="^mine$"):
        waive(Finding("c", "s", "a"), route=None, admissibility=boom)
    odd = types.SimpleNamespace(append=lambda w: (_ for _ in ()).throw(TypeError("mine")))
    with pytest.raises(TypeError, match="^mine$"):
        waive(Finding("c", "s", "a"), ledger=odd)
    rows = types.SimpleNamespace(query=lambda c, s: (_ for _ in ()).throw(AttributeError("mine")))
    with pytest.raises(AttributeError, match="^mine$"):
        apply_waivers([Finding("c", "s", "a")], rows, tiers(), at=AT)


N = 5000


def test_a_list_of_five_thousand_is_read_whole_at_each_entry_point():
    findings = [Finding(f"c{i}", f"s{i}", "a" if i % 2 else "b") for i in range(N)]
    got = apply_waivers(findings, InMemoryLedger(), tiers(), at=AT)
    assert [r.finding for r in got] == findings
    steps = [types.SimpleNamespace(id=f"c{i}", record=f"s{i}", tier="a") for i in range(N)]
    held = route(rule_tiers={f"c{i}": "a" for i in range(N)})
    assert len(held.marked(steps, InMemoryLedger(), at=AT)) == N
    assert held.check("waive", {"rule": "c7", "record": "s7"}, ATTACH, "p", steps, AT) is None
    rules = [WaiverRule("a", f"act{i}", "j", None, "rule", "record") for i in range(N)]
    assert len(WaiverRoute(tiers(), rules, {}).rules) == N
    assert len(WaiverRoute(tiers(), rules, {}).rules_for("act4999")) == 1
    records = [
        types.SimpleNamespace(action="waive", name=f"n{i}", content="x") for i in range(1, N)
    ]
    records.insert(0, types.SimpleNamespace(action="waive", name="j", content="because"))
    long = entry(attachments=tuple(range(N)))
    assert [w.justification for w in route().ledger([long], records)] == ["because"]
