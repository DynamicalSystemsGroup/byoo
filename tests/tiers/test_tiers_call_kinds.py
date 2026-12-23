"""The values a call of the tiers part is handed by hand: a value of the wrong kind at any place of a call gets one
bounded reason (a `ValueError` of one printable line, or the lookup miss the call already raised: a `KeyError` for a
tier that is not declared) and no method of the value runs; a `TypeError`, an `AttributeError`, an unbounded text or a
tick of a method of the value is a failure.

The calls and their places: `TierSet.tier`, `rank` and `more_severe` (a name that is no str is a tier that is not
declared), `InMemoryLedger` (what it is made of, `append`, `query`), `waiver_finding`, `not_waivable`, `apply_waivers`,
`WaiverDesk` (what it is made of and `waive`), `WaiverRoute` (what it is made of, `rules_for`, `tier_of`, `match`,
`check`, `ledger`, `marked`) and the fields of the `Finding` and `WaiverRule` they read. A value of a str kind (a
subclass of `str`, a member of a str enumeration) is read as its plain characters and is not wrong. The author's own
hostile objects (an iterable whose `__iter__` raises) are not here: they raise their own exception.
"""

from __future__ import annotations

import enum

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

CALLS: list[str] = []


class Probe:
    """A value of no kind any place here holds (it is no iterable): every method of it that runs is recorded."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1, "__eq__": False}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    __lt__ = _ran("__lt__")
    del _ran


class HostileText(str):
    """A subclass of `str` (a str kind: read as its plain characters) whose own methods raise."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            raise RuntimeError(f"the {name} of a name ran")

        return method

    __eq__ = _ran("__eq__")
    __ne__ = _ran("__ne__")
    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = str.__hash__
    del _ran


class Colour(enum.Enum):
    RED = "red"


class Tint(str, enum.Enum):
    RED = "red"


HOSTILE = {
    "none": lambda: None,
    "int": lambda: 5,
    "float": lambda: 1.5,
    "bytes": lambda: b"x",
    "empty list": list,
    "list of int": lambda: [5],
    "tuple of int": lambda: (5,),
    "list of probe": lambda: [Probe()],
    "empty dict": dict,
    "dict of int": lambda: {"a": 5},
    "dict int key": lambda: {5: "a"},
    "empty set": lambda: set(),
    "set of int": lambda: {5},
    "a type": lambda: int,
    "object": lambda: object(),
    "probe": lambda: Probe(),
    "hostile str": lambda: HostileText("x"),
    "surrogate": lambda: "\ud800",
    "big str": lambda: "x" * 10**6,
    "big list": lambda: list(range(10**5)),
    "enum": lambda: Colour.RED,
    "str enum": lambda: Tint.RED,
    "str": lambda: "zz",
}

ROWS: dict[str, tuple] = {}
SKIP: dict[str, object] = {}

UNHASHABLE = (
    "empty list",
    "list of int",
    "list of probe",
    "empty dict",
    "dict of int",
    "dict int key",
    "empty set",
    "set of int",
    "big list",
    "probe",
)  # a value that cannot be a key of a dict, or ticks when it is made one: not the call's to judge


def add(name, params, call, doc=(), returns_reasons=False, skip=()):
    ROWS[name] = (params, call, doc)
    SKIP[name] = skip


def ps(**kw):
    return kw


def line_problem(text):
    for line in text.split("\n"):
        if len(line) > TEXT_BOUND + 4 or not line.isprintable():
            return f"a line of {len(line)} characters, printable {line.isprintable()}"
    return None


def problem(row, param, label):
    """None when the call with `label`'s value at `param` is as the unit says, else what is wrong with it."""
    params, call, doc = ROWS[row]
    kw = {k: f() for k, f in params.items()}
    kw[param] = HOSTILE[label]()
    CALLS.clear()
    try:
        call(**kw)
        exc = None
    except Exception as e:  # noqa: BLE001
        exc = e
    if CALLS:
        return f"methods of the value ran: {CALLS[:4]}"
    if exc is None:
        return None
    if not any(c.__name__ in doc for c in type(exc).__mro__):
        return f"raised {type(exc).__name__}: {str(exc)[:120]!r}"
    first = exc.args[0] if isinstance(exc, KeyError) and exc.args else None
    if issubclass(type(first), str):
        if type(first) is not str:
            return f"the key of the miss is a {type(first).__name__}, not a plain str"
        msg = first
    else:
        msg = str(exc)
    return line_problem(msg)


ONTO = ProcessOntology(permissions=(PermissionRule(role="reviewer", action="waive", allow=True),))


T = Tier
TS = lambda: TierSet((T("a", True, False, False), T("b", False, True, False)))
add("tiers.TierSet.tier", ps(name=lambda: "a"), lambda name: TS().tier(name), doc=("KeyError",))
add("tiers.TierSet.rank", ps(name=lambda: "a"), lambda name: TS().rank(name), doc=("KeyError",))
add(
    "tiers.TierSet.more_severe",
    ps(a=lambda: "a", b=lambda: "b"),
    lambda a, b: TS().more_severe(a, b),
    doc=("KeyError",),
)
WV = lambda: Waiver("c", "s", "j", "p", "2026-01-01T00:00:00+00:00")
add(
    "tiers.Waiver()",
    ps(
        constraint=lambda: "c",
        subject=lambda: "s",
        justification=lambda: "j",
        by=lambda: "p",
        at=lambda: "2026-01-01T00:00:00+00:00",
        expires=lambda: None,
    ),
    lambda **kw: Waiver(**kw).id,
    doc=("ValueError",),
)
add(
    "tiers.Waiver.in_force",
    ps(at=lambda: "2026-01-02T00:00:00+00:00"),
    lambda at: WV().in_force(at),
    doc=("ValueError",),
)
add(
    "tiers.InMemoryLedger()",
    ps(records=list),
    lambda records: InMemoryLedger(records),
    doc=("ValueError",),
)
add(
    "tiers.InMemoryLedger(entry)",
    ps(x=WV),
    lambda x: InMemoryLedger([WV(), x]),
    doc=("ValueError",),
)
add(
    "tiers.InMemoryLedger.query",
    ps(constraint=lambda: "c", subject=lambda: "s"),
    lambda constraint, subject: InMemoryLedger([WV()]).query(constraint, subject),
    doc=("ValueError",),
)
add(
    "tiers.InMemoryLedger.append",
    ps(w=WV),
    lambda w: InMemoryLedger().append(w),
    doc=("ValueError",),
)


class F:  # a finding as the step's judge reports it
    def __init__(s, id="c", record="s", tier="a"):
        s.id, s.record, s.tier = id, record, tier


add(
    "tiers.waiver_finding",
    ps(finding=lambda: F()),
    lambda finding: waiver_finding(finding),
    doc=("ValueError",),
)
add(
    "tiers.waiver_finding(attr)",
    ps(id=lambda: "c", record=lambda: "s", tier=lambda: "a"),
    lambda id, record, tier: waiver_finding(F(id, record, tier)),
    doc=("ValueError",),
)
add(
    "tiers.Finding()",
    ps(constraint=lambda: "c", subject=lambda: "s", tier=lambda: "a"),
    lambda **kw: apply_waivers(
        [Finding(**kw)], InMemoryLedger([WV()]), TS(), at="2026-01-02T00:00:00+00:00"
    ),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.not_waivable",
    ps(finding=lambda: Finding("c", "s", "a"), tier=lambda: T("a", True, False, False)),
    lambda finding, tier: not_waivable(finding, tier),
    doc=("ValueError",),
)
add(
    "tiers.apply_waivers",
    ps(
        findings=lambda: [Finding("c", "s", "a")],
        ledger=lambda: InMemoryLedger([WV()]),
        tiers=TS,
        at=lambda: "2026-01-02T00:00:00+00:00",
    ),
    lambda findings, ledger, tiers, at: apply_waivers(findings, ledger, tiers, at=at),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.apply_waivers(entry)",
    ps(x=lambda: Finding("c", "s", "a")),
    lambda x: apply_waivers(
        [Finding("c", "s", "b"), x], InMemoryLedger([WV()]), TS(), at="2026-01-02T00:00:00+00:00"
    ),
    doc=("ValueError", "KeyError"),
)
PERM = lambda: Permissions(ONTO)
AFIND = lambda: Finding("c", "s", "b")
add(
    "tiers.WaiverDesk.waive",
    ps(
        role=lambda: "reviewer",
        finding=AFIND,
        justification=lambda: "j",
        by=lambda: "p",
        at=lambda: "2026-01-02T00:00:00+00:00",
        expires=lambda: None,
    ),
    lambda **kw: WaiverDesk(InMemoryLedger(), TS(), PERM()).waive(**kw),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverDesk.waive(finding field)",
    ps(constraint=lambda: "c", subject=lambda: "s", tier=lambda: "b"),
    lambda **kw: WaiverDesk(InMemoryLedger(), TS(), PERM()).waive(
        "reviewer", Finding(**kw), "j", "p", "2026-01-02T00:00:00+00:00"
    ),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverDesk()",
    ps(
        ledger=lambda: InMemoryLedger(),
        tiers=TS,
        permissions=PERM,
        action=lambda: "waive",
        route=lambda: None,
        admissibility=lambda: None,
    ),
    lambda **kw: WaiverDesk(**kw).waive("reviewer", AFIND(), "j", "p", "2026-01-02T00:00:00+00:00"),
    doc=("ValueError", "KeyError"),
)
RULES = lambda: [WaiverRule("b", "a7", "j", None, "rule", "record")]
add(
    "tiers.WaiverRoute()",
    ps(tiers=TS, rules=RULES, rule_tiers=lambda: {"rule": "b"}, tier_map=lambda: None),
    lambda **kw: WaiverRoute(**kw),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute(rule entry)",
    ps(x=lambda: RULES()[0]),
    lambda x: WaiverRoute(TS(), [x], {"rule": "b"}, None).rules_for("a7"),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute(WaiverRule field)",
    ps(
        tier=lambda: "b",
        action=lambda: "a7",
        justification=lambda: "j",
        expiry=lambda: None,
        constraint=lambda: "rule",
        record=lambda: "record",
    ),
    lambda **kw: WaiverRoute(TS(), [WaiverRule(**kw)], {"rule": "b"}, None).check(
        "a7", {"rule": "rule", "record": "r"}, {"j": "t"}, "p", [], "2026-01-02T00:00:00+00:00"
    ),
    doc=("ValueError", "KeyError"),
)


def route():
    return WaiverRoute(TS(), RULES(), {"rule": "b"}, None)


add(
    "tiers.WaiverRoute.rules_for",
    ps(action=lambda: "a7"),
    lambda action: route().rules_for(action),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.tier_of",
    ps(rule=lambda: RULES()[0]),
    lambda rule: route().tier_of(rule),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.match",
    ps(
        action=lambda: "a7",
        tiers=lambda: ["b"],
        constraint=lambda: "rule",
        subject=lambda: "r",
        rules=lambda: None,
    ),
    lambda **kw: route().match(**kw),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.check",
    ps(
        action=lambda: "a7",
        params=lambda: {"rule": "rule", "record": "r"},
        attachments=lambda: {"j": "text"},
        actor=lambda: "p",
        findings=list,
        at=lambda: "2026-01-02T00:00:00+00:00",
    ),
    lambda **kw: route().check(**kw),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.check(finding entry)",
    ps(x=lambda: F()),
    lambda x: route().check(
        "a7", {"rule": "rule", "record": "r"}, {"j": "text"}, "p", [x], "2026-01-02T00:00:00+00:00"
    ),
    doc=("ValueError", "KeyError"),
)


class Ent:
    def __init__(
        s, action="a7", parameters=None, attachments=(), actor="p", at="2026-01-02T00:00:00+00:00"
    ):
        s.action, s.parameters, s.attachments, s.actor, s.at = (
            action,
            parameters if parameters is not None else {"rule": "rule", "record": "r"},
            attachments,
            actor,
            at,
        )


class Rec:
    def __init__(s, action="a7", name="j", content="text"):
        s.action, s.name, s.content = action, name, content


add(
    "tiers.WaiverRoute.ledger",
    ps(trajectory=lambda: [Ent(attachments=(1,))], process_records=lambda: [Rec()]),
    lambda **kw: route().ledger(**kw),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.ledger(entry)",
    ps(x=lambda: Ent(attachments=(1,))),
    lambda x: route().ledger([x], [Rec()]),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.ledger(record)",
    ps(x=Rec),
    lambda x: route().ledger([Ent(attachments=(1,))], [x]),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.marked",
    ps(
        findings=lambda: [F(tier="b")],
        ledger=lambda: InMemoryLedger([WV()]),
        at=lambda: "2026-01-02T00:00:00+00:00",
    ),
    lambda **kw: route().marked(**kw),
    doc=("ValueError", "KeyError"),
)
add(
    "tiers.WaiverRoute.marked(finding entry)",
    ps(x=lambda: F(tier="b")),
    lambda x: route().marked([x], InMemoryLedger(), at="2026-01-02T00:00:00+00:00"),
    doc=("ValueError", "KeyError"),
)


def skipped(row, param):
    skip = SKIP[row]
    return skip.get(param, ()) if isinstance(skip, dict) else skip


CELLS = [
    (r, p, h)
    for r, (pms, _c, _d) in ROWS.items()
    for p in pms
    for h in HOSTILE
    if h not in skipped(r, p)
]


@pytest.mark.parametrize(
    ("row", "param", "label"), CELLS, ids=[f"{r}|{p}|{h}" for r, p, h in CELLS]
)
def test_a_value_of_the_wrong_kind_is_one_bounded_reason_and_none_of_its_methods_run(
    row, param, label
):
    assert problem(row, param, label) is None


@pytest.mark.parametrize("row", list(ROWS))
def test_the_call_of_each_row_with_the_values_it_is_meant_for_is_accepted(row):
    params, call, _doc = ROWS[row]
    call(**{k: f() for k, f in params.items()})
