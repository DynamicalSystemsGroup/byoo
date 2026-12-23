"""The shape matrix of the tiers part (WP6b-A14f-2): every public call of `byoo.tiers` with every shape of value an honest
caller could hand it, and the hostile ones. Each case runs one call and returns its outcome as plain data:

    ["ok", <the result>, <the state after>]            the call returned
    ["raised", <the class name>, <the state after>]    the call raised (the exception is kept in `LAST`)

The same file runs at the parent (the revision before this unit) to record `tiers_matrix_parent.json`, and at the head
in `test_tiers_matrix_replay.py`, which holds the head to the parent: where the parent answered, the head gives the
same answer and the same state; where the parent raised, the head raises a subclass of the parent's class with a
bounded reason. Run as a script (`python tiers_matrix_cases.py`) it prints the outcomes as JSON.
"""

from __future__ import annotations

import collections
import dataclasses
import enum
import itertools
import json
import sys
import types
from unittest import mock

from byoo.process import PermissionRule, Permissions, ProcessOntology
from byoo.tiers import (
    Finding,
    InMemoryLedger,
    Tier,
    TierSet,
    Waiver,
    WaiverDesk,
    WaiverLedger,
    WaiverRoute,
    WaiverRule,
    apply_waivers,
    not_waivable,
    waiver_finding,
)

T0 = "2026-01-01T00:00:00+00:00"
AT = "2026-01-02T00:00:00+00:00"
LAST: list[BaseException] = []
A = Tier("a", False, True, False)  # waivable
B = Tier("b", True, False, False)  # blocks, not waivable
C = Tier("c", False, False, True)  # advisory


def tiers():
    return TierSet((A, B, C))


def waiver(**kw):
    return Waiver(
        **({"constraint": "c", "subject": "s", "justification": "j", "by": "p", "at": T0} | kw)
    )


class Text(str):
    """A subclass of `str`."""


class Tint(str, enum.Enum):
    A = "a"


class Colour(enum.Enum):
    RED = "a"


class Plain:
    """A value no place here reads."""


Newline = type("x\ny", (), {})
Big = type("n" * 10**6, (), {})


def norm(v, depth=0):
    """A result as plain data: the kind of each part (a str-enum is not a str), its characters, no address."""
    t = type(v)
    if depth > 5:
        return ["deep"]
    if v is None or t in (bool, int, float):
        return [t.__name__, v]
    if isinstance(v, str):
        return [t.__name__, str.__str__(v)]
    if isinstance(v, enum.Enum):
        return ["enum", t.__name__, str(v.name)]
    if isinstance(v, bytes):
        return ["bytes", v.hex()]
    if isinstance(v, mock.NonCallableMock):
        return ["mock", t.__name__]
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return [
            t.__name__,
            {f.name: norm(getattr(v, f.name), depth + 1) for f in dataclasses.fields(v)},
        ]
    if isinstance(v, (list, tuple)):
        return [t.__name__, [norm(x, depth + 1) for x in v]]
    if isinstance(v, (set, frozenset)):
        return [t.__name__, sorted(json.dumps(norm(x, depth + 1)) for x in v)]
    if isinstance(v, dict):
        return [t.__name__, sorted([json.dumps(norm(k)), norm(x, depth + 1)] for k, x in v.items())]
    if isinstance(v, types.SimpleNamespace):
        return ["namespace", {k: norm(x, depth + 1) for k, x in sorted(vars(v).items())}]
    return ["other"]


def run(call, state=None):
    try:
        got = call()
    except Exception as e:  # noqa: BLE001
        LAST[:] = [e]
        return ["raised", type(e).__name__, norm(state()) if state else None]
    LAST[:] = []
    return ["ok", norm(got), norm(state()) if state else None]


CASES: dict = {}


def case(name, call, state=None):
    assert name not in CASES, name
    CASES[name] = lambda: run(call, state)


# ---- shapes of a name (an action, a role, a tier name) ---------------------------------------------------------

NAMES = {
    "str": lambda: "a",
    "str-subclass": lambda: Text("a"),
    "str-enum": lambda: Tint.A,
    "enum": lambda: Colour.RED,
    "missing": lambda: "zz",
    "empty": lambda: "",
    "none": lambda: None,
    "int": lambda: 5,
    "float": lambda: 1.5,
    "bool": lambda: True,
    "bytes": lambda: b"a",
    "list": lambda: ["a"],
    "tuple": lambda: ("a",),
    "set": lambda: {"a"},
    "dict": lambda: {"a": 1},
    "object": Plain,
    "type": lambda: int,
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "newline-kind": Newline,
    "big-kind": Big,
}

# ---- the tier set ----------------------------------------------------------------------------------------------

SETS = {
    "list": lambda: [A, B],
    "tuple": lambda: (A, B),
    "generator": lambda: (t for t in (A, B)),
    "iterator": lambda: iter([A, B]),
    "deque": lambda: collections.deque([A, B]),
    "one-set": lambda: {A},
    "dict-of-tiers": lambda: {A: 1, B: 2},
    "chain": lambda: itertools.chain([A], [B]),
    "empty": list,
    "duplicate": lambda: [A, A],
    "str": lambda: "ab",
    "bytes": lambda: b"ab",
    "none": lambda: None,
    "int": lambda: 5,
    "list-of-none": lambda: [None],
    "list-of-str": lambda: ["a"],
    "list-of-duck": lambda: [
        types.SimpleNamespace(name="a", blocks=False, waivable=True, advisory=False)
    ],
    "tier-subclass": lambda: [type("MyTier", (Tier,), {})("a", False, True, False)],
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
}
for k, f in SETS.items():
    case(f"tierset:{k}", lambda f=f: TierSet(f()).tiers)

for k, f in NAMES.items():
    case(f"tierset.tier:{k}", lambda f=f: tiers().tier(f()))
    case(f"tierset.rank:{k}", lambda f=f: tiers().rank(f()))
    case(f"tierset.more_severe:first:{k}", lambda f=f: tiers().more_severe(f(), "b"))
    case(f"tierset.more_severe:second:{k}", lambda f=f: tiers().more_severe("a", f()))

# ---- the in-memory ledger --------------------------------------------------------------------------------------


def duck(**kw):
    base = {"id": "i1", "at": T0, "constraint": "c", "subject": "s"}
    return types.SimpleNamespace(**(base | kw))


WAIVERS = {
    "waiver": lambda: waiver(),
    "waiver-subclass": lambda: type("MyWaiver", (Waiver,), {})("c", "s", "j", "p", T0),
    "duck": duck,
    "duck-id-only": lambda: types.SimpleNamespace(id="i1"),
    "duck-id-and-at": lambda: types.SimpleNamespace(id="i1", at=T0),
    "duck-no-id": lambda: types.SimpleNamespace(at=T0),
    "duck-unhashable-id": lambda: duck(id=["i1"]),
    "duck-int-id": lambda: duck(id=5),
    "duck-none-at": lambda: duck(at=None),
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "autospec": lambda: mock.create_autospec(Waiver, instance=True),
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "w",
    "dict": lambda: {"id": "i1", "at": T0},
    "object": Plain,
    "newline-kind": Newline,
    "big-kind": Big,
}


def held(ledger):
    return [w.id if hasattr(w, "id") else None for w in ledger._records]


def twice(ledger, w):
    return ledger.append(w), ledger.append(w)


for k, f in WAIVERS.items():
    ledger = InMemoryLedger([waiver(at="2026-01-03T00:00:00+00:00")])
    case(
        f"ledger.append:{k}",
        lambda f=f, ledger=ledger: ledger.append(f()),
        lambda ledger=ledger: len(ledger._records),
    )
    case(
        f"ledger.append-twice:{k}",
        lambda f=f: twice(InMemoryLedger(), f()),
    )
    case(f"ledger.init-one:{k}", lambda f=f: len(InMemoryLedger([f()])._records))
    case(f"ledger.init-two-waiver:{k}", lambda f=f: len(InMemoryLedger([waiver(), f()])._records))

RECORDS = {
    "list": lambda: [waiver()],
    "tuple": lambda: (waiver(), waiver(at="2026-01-03T00:00:00+00:00")),
    "generator": lambda: (w for w in [waiver()]),
    "deque": lambda: collections.deque([waiver()]),
    "set": lambda: {waiver()},
    "dict": lambda: {waiver(): 1},
    "ledger": lambda: InMemoryLedger([waiver()]),
    "empty": list,
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "bytes": lambda: b"ab",
    "object": Plain,
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "newline-kind": Newline,
}
for k, f in RECORDS.items():
    case(f"ledger.init:{k}", lambda f=f: len(InMemoryLedger(f())._records))

for k, f in NAMES.items():
    case(
        f"ledger.query:constraint:{k}",
        lambda f=f: [w.id for w in InMemoryLedger([waiver()]).query(f())],
    )
    case(
        f"ledger.query:subject:{k}",
        lambda f=f: [w.id for w in InMemoryLedger([waiver()]).query("c", f())],
    )
case("ledger.query:none", lambda: len(InMemoryLedger([waiver()]).query()))
case("ledger.records", lambda: len(InMemoryLedger([waiver(), waiver(at=AT)]).records()))
case("ledger.iter", lambda: [w.at for w in InMemoryLedger([waiver(at=AT), waiver()])])

# ---- the collaborators of the desk -----------------------------------------------------------------------------

ONTO = ProcessOntology(permissions=(PermissionRule(role="reviewer", action="waive", allow=True),))


def namespace_ledger():
    heldw = []
    return types.SimpleNamespace(
        append=lambda w: heldw.append(w) or w.id,
        query=lambda constraint=None, subject=None: tuple(
            w
            for w in heldw
            if (constraint is None or w.constraint == constraint)
            and (subject is None or w.subject == subject)
        ),
        held=heldw,
    )


LEDGERS = {
    "in-memory": InMemoryLedger,
    "namespace": namespace_ledger,
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "autospec": lambda: mock.create_autospec(InMemoryLedger, instance=True),
    "autospec-protocol": lambda: mock.create_autospec(WaiverLedger, instance=True),
    "none": lambda: None,
    "int": lambda: 5,
    "list": list,
    "object": Plain,
    "append-only": lambda: types.SimpleNamespace(append=lambda w: w.id),
    "class-with-methods": lambda: type(
        "L", (), {"append": lambda s, w: w.id, "query": lambda s, c=None, u=None: ()}
    )(),
    "getattr-answers": lambda: type("L", (), {"__getattr__": lambda s, n: lambda *a, **k: ()})(),
}
PERMS = {
    "permissions": lambda: Permissions(ONTO),
    "namespace": lambda: types.SimpleNamespace(check=lambda role, action, **kw: None),
    "refusing-namespace": lambda: types.SimpleNamespace(
        check=lambda role, action, **kw: _refusal()
    ),
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "autospec": lambda: mock.create_autospec(Permissions, instance=True),
    "none": lambda: None,
    "int": lambda: 5,
    "object": Plain,
}
ROUTES = {
    "none": lambda: None,
    "route": lambda: route(),
    "namespace": lambda: types.SimpleNamespace(match=lambda *a: ()),
    "refusing-namespace": lambda: types.SimpleNamespace(match=lambda *a: _refusal()),
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "autospec": lambda: mock.create_autospec(WaiverRoute, instance=True),
    "int": lambda: 5,
    "object": Plain,
}
ADMIT = {
    "none": lambda: None,
    "namespace": lambda: types.SimpleNamespace(check=lambda action: None),
    "refusing-namespace": lambda: types.SimpleNamespace(check=lambda action: _refusal()),
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "int": lambda: 5,
    "object": Plain,
}


def _refusal():
    from byoo.process import Refusal, RefusalKind

    return Refusal(RefusalKind.NOT_PERMITTED, "found", "where", "required")


def rules():
    return [WaiverRule("a", "waive", "j", "x", "rule", "record")]


def route(**kw):
    args = {"tiers": tiers(), "rules": rules(), "rule_tiers": {"c": "a"}, "tier_map": None} | kw
    return WaiverRoute(**args)


FINDING = lambda: Finding("c", "s", "a")
DESK_ARGS = {
    "ledger": InMemoryLedger,
    "tiers": tiers,
    "permissions": PERMS["permissions"],
    "route": lambda: None,
    "admissibility": lambda: None,
}


def desk(**kw):
    made = {k: f() for k, f in DESK_ARGS.items()} | {k: f() for k, f in kw.items()}
    return WaiverDesk(
        made.pop("ledger"),
        made.pop("tiers"),
        made.pop("permissions"),
        route=made["route"],
        admissibility=made["admissibility"],
    )


def waive(d, role="reviewer", finding=FINDING, **kw):
    return d.waive(
        role, finding(), kw.get("justification", "j"), "p", kw.get("at", AT), kw.get("expires")
    )


def desk_state(d):
    led = d._ledger
    if hasattr(led, "held"):
        return len(led.held)
    if isinstance(led, InMemoryLedger):
        return len(led._records)
    return None


for k, f in LEDGERS.items():
    case(f"desk.ledger:{k}", lambda f=f: waive(desk(ledger=f)))
for k, f in PERMS.items():
    case(f"desk.permissions:{k}", lambda f=f: waive(desk(permissions=f)))
for k, f in ROUTES.items():
    case(f"desk.route:{k}", lambda f=f: waive(desk(route=f)))
    case(
        f"desk.route-unknown-tier:{k}",
        lambda f=f: waive(desk(route=f), finding=lambda: Finding("c", "s", "zz")),
    )
for k, f in ADMIT.items():
    case(f"desk.admissibility:{k}", lambda f=f: waive(desk(admissibility=f)))
TIER_SETS = {
    "tierset": tiers,
    "namespace": lambda: types.SimpleNamespace(tier=lambda n: A, tiers=(A,)),
    "namespace-tier-only": lambda: types.SimpleNamespace(tier=lambda n: A),
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "autospec": lambda: mock.create_autospec(TierSet, instance=True),
    "none": lambda: None,
    "list": lambda: [A, B],
    "int": lambda: 5,
    "object": Plain,
}
for k, f in TIER_SETS.items():
    case(f"desk.tiers:{k}", lambda f=f: waive(desk(tiers=f)))
    case(
        f"desk.tiers-unknown-tier-route:{k}",
        lambda f=f: waive(
            desk(tiers=f, route=ROUTES["namespace"]), finding=lambda: Finding("c", "s", "zz")
        ),
    )
for k, f in NAMES.items():
    case(f"desk.role:{k}", lambda f=f: waive(desk(), role=f()))
    case(
        f"desk.role-ns-permissions:{k}",
        lambda f=f: waive(desk(permissions=PERMS["namespace"]), role=f()),
    )
    case(
        f"desk.action:{k}",
        lambda f=f: waive(
            WaiverDesk(
                InMemoryLedger(), tiers(), types.SimpleNamespace(check=lambda r, a, **kw: None), f()
            )
        ),
    )
    case(
        f"desk.action-route:{k}",
        lambda f=f: waive(
            WaiverDesk(
                InMemoryLedger(),
                tiers(),
                types.SimpleNamespace(check=lambda r, a, **kw: None),
                f(),
                route=route(),
            )
        ),
    )

FINDINGS = {
    "finding": FINDING,
    "finding-subclass": lambda: type("MyFinding", (Finding,), {})("c", "s", "a"),
    "namespace": lambda: types.SimpleNamespace(constraint="c", subject="s", tier="a"),
    "tier-only": lambda: types.SimpleNamespace(tier="a"),
    "no-tier": lambda: types.SimpleNamespace(constraint="c", subject="s"),
    "unwaivable-tier": lambda: Finding("c", "s", "b"),
    "unwaivable-tier-tier-only": lambda: types.SimpleNamespace(tier="b"),
    "unknown-tier": lambda: Finding("c", "s", "zz"),
    "unknown-tier-tier-only": lambda: types.SimpleNamespace(tier="zz"),
    "int-fields": lambda: Finding(1, 2, "a"),
    "none-fields": lambda: Finding(None, None, "a"),
    "tier-int": lambda: Finding("c", "s", 5),
    "tier-str-enum": lambda: Finding("c", "s", Tint.A),
    "tier-str-subclass": lambda: Finding("c", "s", Text("a")),
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "a",
    "dict": lambda: {"constraint": "c", "subject": "s", "tier": "a"},
    "object": Plain,
    "newline-kind": Newline,
    "big-kind": Big,
}
for k, f in FINDINGS.items():
    case(f"desk.finding:{k}", lambda f=f: waive(desk(), finding=f), lambda: None)
    case(f"desk.finding-route:{k}", lambda f=f: waive(desk(route=ROUTES["route"]), finding=f))
    case(
        f"desk.finding-route-mock:{k}",
        lambda f=f: waive(desk(route=ROUTES["magicmock"]), finding=f),
    )
    case(
        f"desk.finding-admissibility-refuses:{k}",
        lambda f=f: waive(desk(admissibility=ADMIT["refusing-namespace"]), finding=f),
    )
    case(
        f"desk.finding-permission-refuses:{k}",
        lambda f=f: waive(desk(permissions=PERMS["refusing-namespace"]), finding=f),
    )
    case(f"waiver_finding:{k}", lambda f=f: waiver_finding(f()))
    case(f"not_waivable:{k}", lambda f=f: not_waivable(f(), B))
for k, f in {
    "tier": lambda: B,
    "namespace": lambda: types.SimpleNamespace(name="b"),
    "none": lambda: None,
    "str": lambda: "b",
    "mock": mock.Mock,
    "object": Plain,
}.items():
    case(f"not_waivable.tier:{k}", lambda f=f: not_waivable(FINDING(), f()))
case(
    "waiver_finding:step-finding",
    lambda: waiver_finding(types.SimpleNamespace(id="c", record="s", tier="a")),
)
for k, f in {
    "str": lambda: "j",
    "none": lambda: None,
    "int": lambda: 5,
    "empty": lambda: "",
    "object": Plain,
}.items():
    case(f"desk.justification:{k}", lambda f=f: waive(desk(), justification=f()))
for k, f in {
    "bad": lambda: "x",
    "none": lambda: None,
    "int": lambda: 5,
    "naive": lambda: "2026-01-02T00:00:00",
    "ok": lambda: AT,
}.items():
    case(f"desk.at:{k}", lambda f=f: waive(desk(), at=f()))
    case(
        f"desk.expires:{k}",
        lambda f=f: (
            waive(desk(), expires=f())
            if False
            else desk().waive("reviewer", FINDING(), "j", "p", T0, f())
        ),
    )

# ---- apply_waivers ---------------------------------------------------------------------------------------------

LIST_OF = {
    "list": lambda: [Finding("c", "s", "a")],
    "tuple": lambda: (Finding("c", "s", "a"),),
    "generator": lambda: (f for f in [Finding("c", "s", "a")]),
    "iterator": lambda: iter([Finding("c", "s", "a")]),
    "deque": lambda: collections.deque([Finding("c", "s", "a")]),
    "set": lambda: {Finding("c", "s", "a")},
    "dict": lambda: {Finding("c", "s", "a"): 1},
    "empty": list,
    "unwaivable-only": lambda: [Finding("c", "s", "b"), Finding("c", "s", "c")],
    "namespaces": lambda: [types.SimpleNamespace(constraint="c", subject="s", tier="a")],
    "partial": lambda: [types.SimpleNamespace(tier="a")],
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "bytes": lambda: b"ab",
    "list-of-none": lambda: [None],
    "list-of-int": lambda: [5],
    "list-of-str": lambda: ["a"],
    "list-of-mock": lambda: [mock.MagicMock()],
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
    "newline-kind": Newline,
}
for k, f in LIST_OF.items():
    case(
        f"apply_waivers.findings:{k}",
        lambda f=f: apply_waivers(f(), InMemoryLedger([waiver()]), tiers(), at=AT),
    )
    case(
        f"apply_waivers.findings-no-ledger:{k}",
        lambda f=f: apply_waivers(f(), None, tiers(), at=AT),
    )
    case(
        f"apply_waivers.findings-no-tiers:{k}",
        lambda f=f: apply_waivers(f(), InMemoryLedger(), None, at=AT),
    )
for k, f in LEDGERS.items():
    case(
        f"apply_waivers.ledger:{k}",
        lambda f=f: apply_waivers([Finding("c", "s", "a")], f(), tiers(), at=AT),
    )
    case(f"apply_waivers.ledger-empty:{k}", lambda f=f: apply_waivers([], f(), tiers(), at=AT))
    case(
        f"apply_waivers.ledger-unwaivable:{k}",
        lambda f=f: apply_waivers([Finding("c", "s", "b")], f(), tiers(), at=AT),
    )
for k, f in TIER_SETS.items():
    case(
        f"apply_waivers.tiers:{k}",
        lambda f=f: apply_waivers([Finding("c", "s", "a")], InMemoryLedger([waiver()]), f(), at=AT),
    )
    case(
        f"apply_waivers.tiers-empty:{k}",
        lambda f=f: apply_waivers([], InMemoryLedger(), f(), at=AT),
    )
for k, f in {
    "ok": lambda: AT,
    "before": lambda: "2025-12-31T00:00:00+00:00",
    "bad": lambda: "x",
    "naive": lambda: "2026-01-02T00:00:00",
    "none": lambda: None,
    "int": lambda: 5,
    "str-subclass": lambda: Text(AT),
    "newline-kind": Newline,
}.items():
    case(
        f"apply_waivers.at:{k}",
        lambda f=f: apply_waivers(
            [Finding("c", "s", "a")], InMemoryLedger([waiver()]), tiers(), at=f()
        ),
    )
    case(
        f"apply_waivers.at-empty:{k}",
        lambda f=f: apply_waivers([], InMemoryLedger(), tiers(), at=f()),
    )
case(
    "apply_waivers.ledger-returns-none",
    lambda: apply_waivers(
        [Finding("c", "s", "a")], types.SimpleNamespace(query=lambda c, s: None), tiers(), at=AT
    ),
)
case(
    "apply_waivers.ledger-returns-generator",
    lambda: apply_waivers(
        [Finding("c", "s", "a")],
        types.SimpleNamespace(query=lambda c, s: (w for w in [waiver()])),
        tiers(),
        at=AT,
    ),
)
case(
    "apply_waivers.ledger-returns-ducks",
    lambda: apply_waivers(
        [Finding("c", "s", "a")], types.SimpleNamespace(query=lambda c, s: [duck()]), tiers(), at=AT
    ),
)
case(
    "apply_waivers.ledger-returns-in-force-ducks",
    lambda: apply_waivers(
        [Finding("c", "s", "a")],
        types.SimpleNamespace(
            query=lambda c, s: [types.SimpleNamespace(in_force=lambda at: True, at=T0, id="i")]
        ),
        tiers(),
        at=AT,
    ),
)
case(
    "apply_waivers.ledger-returns-in-force-ducks-no-at",
    lambda: apply_waivers(
        [Finding("c", "s", "a")],
        types.SimpleNamespace(
            query=lambda c, s: [types.SimpleNamespace(in_force=lambda at: True, id="i")]
        ),
        tiers(),
        at=AT,
    ),
)

# ---- the route -------------------------------------------------------------------------------------------------

RULES = {
    "list": rules,
    "tuple": lambda: tuple(rules()),
    "generator": lambda: (r for r in rules()),
    "iterator": lambda: iter(rules()),
    "deque": lambda: collections.deque(rules()),
    "set": lambda: set(rules()),
    "empty": list,
    "namespace": lambda: [
        types.SimpleNamespace(
            tier="a",
            action="waive",
            justification="j",
            expiry="x",
            constraint="rule",
            record="record",
        )
    ],
    "tier-and-action-only": lambda: [types.SimpleNamespace(tier="a", action="waive")],
    "tier-only": lambda: [types.SimpleNamespace(tier="a")],
    "action-only": lambda: [types.SimpleNamespace(action="waive")],
    "rule-subclass": lambda: [
        type("MyRule", (WaiverRule,), {})("a", "waive", "j", "x", "rule", "record")
    ],
    "tier-str-enum": lambda: [WaiverRule(Tint.A, "waive", "j", "x", "rule", "record")],
    "tier-int": lambda: [WaiverRule(5, "waive")],
    "tier-none": lambda: [WaiverRule(None, "waive")],
    "action-none": lambda: [WaiverRule("a")],
    "two-rules": lambda: [WaiverRule("a", "waive", "j"), WaiverRule("a", "other", "j")],
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "list-of-none": lambda: [None],
    "list-of-int": lambda: [5],
    "list-of-str": lambda: ["a"],
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "list-of-mock": lambda: [mock.Mock()],
    "object": Plain,
    "newline-kind": Newline,
}
MAPS = {
    "dict": lambda: {"c": "a"},
    "empty": dict,
    "mapping-proxy": lambda: types.MappingProxyType({"c": "a"}),
    "list-of-pairs": lambda: [("c", "a")],
    "generator-of-pairs": lambda: (p for p in [("c", "a")]),
    "ordered": lambda: collections.OrderedDict(c="a"),
    "class-with-keys": lambda: type(
        "M", (), {"keys": lambda s: ["c"], "__getitem__": lambda s, k: "a"}
    )(),
    "non-str-values": lambda: {"c": 5},
    "non-str-keys": lambda: {5: "a"},
    "none": lambda: None,
    "zero": lambda: 0,
    "empty-str": lambda: "",
    "false": lambda: False,
    "empty-list": list,
    "int": lambda: 5,
    "true": lambda: True,
    "str": lambda: "ab",
    "list-of-str": lambda: ["ab"],
    "list-of-short": lambda: ["a"],
    "set": lambda: {"a"},
    "object": Plain,
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "newline-kind": Newline,
}
for k, f in RULES.items():
    case(f"route.rules:{k}", lambda f=f: [norm(r) for r in route(rules=f()).rules])
    case(f"route.rules_for:{k}", lambda f=f: route(rules=f()).rules_for("waive"))
    case(
        f"route.tier_of-rules:{k}",
        lambda f=f: [route(rules=f()).tier_of(r) for r in route(rules=f()).rules],
    )
    case(
        f"route.tier_of:{k}",
        lambda f=f: (
            [route().tier_of(r) for r in f()]
            if isinstance(f(), (list, tuple))
            else route().tier_of(f())
        ),
    )
    case(f"route.match-rules:{k}", lambda f=f: route().match("waive", ["a"], "c", "s", f()))
    case(
        f"route.match-ctor-rules:{k}", lambda f=f: route(rules=f()).match("waive", ["a"], "c", "s")
    )
    case(
        f"route.check-ctor-rules:{k}",
        lambda f=f: route(rules=f()).check(
            "waive", PARAMS["dict"](), ATTACH["dict"](), "p", [step_finding()], AT
        ),
    )
    case(
        f"route.ledger-ctor-rules:{k}",
        lambda f=f: len(route(rules=f()).ledger([entry()], [record()])._records),
    )


def names_of(r):
    return r._names, [t.name for t in r.domain_tiers.tiers]


for k, f in MAPS.items():
    case(
        f"route.tier_map:{k}",
        lambda f=f: names_of(route(tier_map=f())),
    )
    case(f"route.rule_tiers:{k}", lambda f=f: route(rule_tiers=f()).rule_tiers)
    case(f"route.tier_map-tier_of:{k}", lambda f=f: route(tier_map=f()).tier_of(rules()[0]))
for k, f in TIER_SETS.items():
    case(f"route.tiers:{k}", lambda f=f: [t.name for t in route(tiers=f()).domain_tiers.tiers])
for k, f in NAMES.items():
    case(f"route.rules_for-action:{k}", lambda f=f: route().rules_for(f()))
    case(f"route.match-action:{k}", lambda f=f: route().match(f(), ["a"], "c", "s"))
    case(f"route.match-tier:{k}", lambda f=f: route().match("waive", [f()], "c", "s"))
    case(f"route.match-constraint:{k}", lambda f=f: route().match("waive", ["b"], f(), "s"))
    case(f"route.match-subject:{k}", lambda f=f: route().match("waive", ["b"], "c", f()))
    case(
        f"route.check-action:{k}",
        lambda f=f: route().check(
            f(), PARAMS["dict"](), ATTACH["dict"](), "p", [step_finding()], AT
        ),
    )
    case(
        f"route.check-actor:{k}",
        lambda f=f: route().check(
            "waive", PARAMS["dict"](), ATTACH["dict"](), f(), [step_finding()], AT
        ),
    )
    case(
        f"route.check-at:{k}",
        lambda f=f: route().check(
            "waive", PARAMS["dict"](), ATTACH["dict"](), "p", [step_finding()], f()
        ),
    )
TIER_LISTS = {
    "list": lambda: ["a"],
    "tuple": lambda: ("a", "b"),
    "generator": lambda: (t for t in ["a"]),
    "set": lambda: {"a"},
    "dict": lambda: {"a": 1},
    "empty": list,
    "duplicates": lambda: ["a", "a"],
    "str": lambda: "a",
    "str-enum": lambda: [Tint.A],
    "str-subclass": lambda: [Text("a")],
    "unknown": lambda: ["zz"],
    "mixed": lambda: ["a", "zz"],
    "none": lambda: None,
    "int": lambda: 5,
    "list-of-none": lambda: [None],
    "list-of-int": lambda: [5],
    "list-of-list": lambda: [["a"]],
    "list-of-object": lambda: [Plain()],
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
    "newline-kind": Newline,
}
for k, f in TIER_LISTS.items():
    case(f"route.match-tiers:{k}", lambda f=f: route().match("waive", f(), "c", "s"))
    case(f"route.match-tiers-rules:{k}", lambda f=f: route().match("waive", f(), "c", "s", rules()))


def step_finding(**kw):
    return types.SimpleNamespace(**({"id": "c", "record": "s", "tier": "a"} | kw))


PARAMS = {
    "dict": lambda: {"rule": "c", "record": "s"},
    "mapping-proxy": lambda: types.MappingProxyType({"rule": "c", "record": "s"}),
    "ordered": lambda: collections.OrderedDict(rule="c", record="s"),
    "defaultdict": lambda: collections.defaultdict(str, {"rule": "c", "record": "s"}),
    "namespace-with-get": lambda: types.SimpleNamespace(
        get=lambda k, d=None: {"rule": "c", "record": "s"}.get(k, d)
    ),
    "class-with-get": lambda: type(
        "P", (), {"get": lambda s, k, d=None: {"rule": "c", "record": "s"}.get(k, d)}
    )(),
    "empty": dict,
    "names-nothing": lambda: {"rule": "", "record": "s"},
    "non-str": lambda: {"rule": 5, "record": "s"},
    "str-subclass": lambda: {"rule": Text("c"), "record": Text("s")},
    "str-enum": lambda: {"rule": Tint.A, "record": "s"},
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "list": lambda: [("rule", "c")],
    "set": lambda: {"rule"},
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
    "newline-kind": Newline,
}
ATTACH = {
    "dict": lambda: {"j": "because", "x": "2026-02-01T00:00:00+00:00"},
    "mapping-proxy": lambda: types.MappingProxyType({"j": "because"}),
    "namespace-with-get": lambda: types.SimpleNamespace(
        get=lambda k, d=None: {"j": "because"}.get(k, d)
    ),
    "empty": dict,
    "justification-blank": lambda: {"j": "  "},
    "justification-int": lambda: {"j": 5},
    "justification-str-subclass": lambda: {"j": Text("because")},
    "expiry-bad": lambda: {"j": "because", "x": "tomorrow"},
    "expiry-naive": lambda: {"j": "because", "x": "2027-01-01T00:00:00"},
    "expiry-int": lambda: {"j": "because", "x": 5},
    "expiry-past": lambda: {"j": "because", "x": "2025-01-01T00:00:00+00:00"},
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "list": lambda: ["j"],
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
    "newline-kind": Newline,
}
for k, f in PARAMS.items():
    case(
        f"route.check-params:{k}",
        lambda f=f: route().check("waive", f(), ATTACH["dict"](), "p", [step_finding()], AT),
    )
    case(
        f"route.ledger-params:{k}",
        lambda f=f: len(route().ledger([entry(parameters=f())], [record()])._records),
    )
for k, f in ATTACH.items():
    case(
        f"route.check-attachments:{k}",
        lambda f=f: route().check("waive", PARAMS["dict"](), f(), "p", [step_finding()], AT),
    )
CHECK_FINDINGS = {
    "list": lambda: [step_finding()],
    "tuple": lambda: (step_finding(),),
    "generator": lambda: (f for f in [step_finding()]),
    "iterator": lambda: iter([step_finding()]),
    "deque": lambda: collections.deque([step_finding()]),
    "empty": list,
    "other-record": lambda: [step_finding(record="t")],
    "other-id": lambda: [step_finding(id="d")],
    "unwaivable": lambda: [step_finding(tier="b")],
    "unknown-tier": lambda: [step_finding(tier="zz")],
    "tier-int": lambda: [step_finding(tier=5)],
    "tier-none": lambda: [step_finding(tier=None)],
    "tier-str-enum": lambda: [step_finding(tier=Tint.A)],
    "id-str-subclass": lambda: [step_finding(id=Text("c"), record=Text("s"))],
    "id-only": lambda: [types.SimpleNamespace(id="c")],
    "id-record-only": lambda: [types.SimpleNamespace(id="c", record="s")],
    "no-id": lambda: [types.SimpleNamespace(record="s", tier="a")],
    "other-no-tier": lambda: [types.SimpleNamespace(id="d", record="s")],
    "domain-finding": lambda: [Finding("c", "s", "a")],
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "list-of-none": lambda: [None],
    "list-of-int": lambda: [5],
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "list-of-magicmock": lambda: [mock.MagicMock()],
    "object": Plain,
    "newline-kind": Newline,
}
for k, f in CHECK_FINDINGS.items():
    case(
        f"route.check-findings:{k}",
        lambda f=f: route().check("waive", PARAMS["dict"](), ATTACH["dict"](), "p", f(), AT),
    )
    case(
        f"route.check-findings-unknown-rule:{k}",
        lambda f=f: route(rule_tiers={}).check(
            "waive", PARAMS["dict"](), ATTACH["dict"](), "p", f(), AT
        ),
    )
    case(
        f"route.marked-findings:{k}",
        lambda f=f: route().marked(f(), InMemoryLedger([waiver()]), at=AT),
    )


def entry(**kw):
    return types.SimpleNamespace(
        **(
            {
                "action": "waive",
                "parameters": {"rule": "c", "record": "s"},
                "attachments": (1,),
                "actor": "p",
                "at": T0,
            }
            | kw
        )
    )


def record(**kw):
    return types.SimpleNamespace(**({"action": "waive", "name": "j", "content": "because"} | kw))


ENTRIES = {
    "entry": entry,
    "two-attachments": lambda: entry(attachments=(1, 2)),
    "attachments-list": lambda: entry(attachments=[1]),
    "attachments-str": lambda: entry(attachments="a"),
    "attachments-empty": lambda: entry(attachments=()),
    "attachments-dict": lambda: entry(attachments={"j": 1}),
    "attachments-none": lambda: entry(attachments=None),
    "attachments-int": lambda: entry(attachments=1),
    "attachments-generator": lambda: entry(attachments=(a for a in [1])),
    "attachments-mock": lambda: entry(attachments=mock.MagicMock()),
    "attachments-object": lambda: entry(attachments=Plain()),
    "other-action": lambda: entry(action="other"),
    "action-none": lambda: entry(action=None),
    "action-int": lambda: entry(action=5),
    "action-str-subclass": lambda: entry(action=Text("waive")),
    "action-str-enum": lambda: entry(action=Tint.A),
    "actor-none": lambda: entry(actor=None),
    "actor-int": lambda: entry(actor=5),
    "at-bad": lambda: entry(at="x"),
    "at-none": lambda: entry(at=None),
    "parameters-none": lambda: entry(parameters=None),
    "parameters-int": lambda: entry(parameters=5),
    "parameters-list": lambda: entry(parameters=[1]),
    "parameters-magicmock": lambda: entry(parameters=mock.MagicMock()),
    "parameters-object": lambda: entry(parameters=Plain()),
    "no-actor": lambda: types.SimpleNamespace(
        action="waive", parameters={"rule": "c", "record": "s"}, attachments=(1,), at=T0
    ),
    "no-at": lambda: types.SimpleNamespace(
        action="waive", parameters={"rule": "c", "record": "s"}, attachments=(1,), actor="p"
    ),
    "no-attachments": lambda: types.SimpleNamespace(
        action="waive", parameters={"rule": "c", "record": "s"}, actor="p", at=T0
    ),
    "no-parameters": lambda: types.SimpleNamespace(
        action="waive", attachments=(1,), actor="p", at=T0
    ),
    "no-action": lambda: types.SimpleNamespace(
        parameters={"rule": "c", "record": "s"}, attachments=(1,), actor="p", at=T0
    ),
    "none": lambda: None,
    "int": lambda: 5,
    "dict": lambda: {"action": "waive"},
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
    "newline-kind": Newline,
}
RECORDS_OF = {
    "record": record,
    "other-action": lambda: record(action="other"),
    "other-name": lambda: record(name="k"),
    "name-none": lambda: record(name=None),
    "name-int": lambda: record(name=5),
    "name-list": lambda: record(name=["j"]),
    "name-str-subclass": lambda: record(name=Text("j")),
    "content-none": lambda: record(content=None),
    "content-int": lambda: record(content=5),
    "content-blank": lambda: record(content=" "),
    "no-content": lambda: types.SimpleNamespace(action="waive", name="j"),
    "no-name": lambda: types.SimpleNamespace(action="waive", content="x"),
    "no-action": lambda: types.SimpleNamespace(name="j", content="x"),
    "action-only": lambda: types.SimpleNamespace(action="waive"),
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "dict": lambda: {"action": "waive", "name": "j", "content": "x"},
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
    "newline-kind": Newline,
}
for k, f in ENTRIES.items():
    case(f"route.ledger-entry:{k}", lambda f=f: len(route().ledger([f()], [record()])._records))
    case(f"route.ledger-entry-no-records:{k}", lambda f=f: len(route().ledger([f()], [])._records))
    case(
        f"route.ledger-entry-second:{k}",
        lambda f=f: len(route().ledger([entry(), f()], [record(), record()])._records),
    )
for k, f in RECORDS_OF.items():
    case(
        f"route.ledger-record:{k}",
        lambda f=f: [w.justification for w in route().ledger([entry()], [f()])._records],
    )
    case(
        f"route.ledger-record-unconsumed:{k}",
        lambda f=f: len(route().ledger([entry()], [record(), f()])._records),
    )
    case(
        f"route.ledger-record-unconsumed-entry-none:{k}",
        lambda f=f: len(route().ledger([entry(attachments=())], [f()])._records),
    )
    case(
        f"route.ledger-record-other-action:{k}",
        lambda f=f: len(route().ledger([entry(action="other")], [f()])._records),
    )
SEQS = {
    "list": lambda: [entry()],
    "tuple": lambda: (entry(),),
    "generator": lambda: (e for e in [entry()]),
    "iterator": lambda: iter([entry()]),
    "deque": lambda: collections.deque([entry()]),
    "empty": list,
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "ab",
    "dict": lambda: {entry(): 1} if False else {},
    "mock": mock.Mock,
    "magicmock": mock.MagicMock,
    "object": Plain,
}
for k, f in SEQS.items():
    case(f"route.ledger-trajectory:{k}", lambda f=f: len(route().ledger(f(), [record()])._records))
case(
    "route.ledger-records:generator",
    lambda: len(route().ledger([entry()], (r for r in [record()]))._records),
)
case("route.ledger-records:tuple", lambda: len(route().ledger([entry()], (record(),))._records))
case(
    "route.ledger-records:deque",
    lambda: len(route().ledger([entry()], collections.deque([record()]))._records),
)
case("route.ledger-records:none", lambda: len(route().ledger([entry()], None)._records))
case("route.ledger-records:int", lambda: len(route().ledger([entry()], 5)._records))
case("route.ledger-records:str", lambda: len(route().ledger([entry()], "a")._records))
case(
    "route.ledger-records:magicmock",
    lambda: len(route().ledger([entry()], mock.MagicMock())._records),
)
case("route.ledger-records:mock", lambda: len(route().ledger([entry()], mock.Mock())._records))
case("route.ledger-records:object", lambda: len(route().ledger([entry()], Plain())._records))
case(
    "route.ledger-records:empty-no-attachments",
    lambda: len(route().ledger([entry(attachments=())], [])._records),
)

for k, f in LEDGERS.items():
    case(f"route.marked-ledger:{k}", lambda f=f: route().marked([step_finding()], f(), at=AT))
    case(f"route.marked-ledger-empty:{k}", lambda f=f: route().marked([], f(), at=AT))
for k, f in {
    "ok": lambda: AT,
    "bad": lambda: "x",
    "none": lambda: None,
    "int": lambda: 5,
    "newline-kind": Newline,
}.items():
    case(
        f"route.marked-at:{k}",
        lambda f=f: route().marked([step_finding()], InMemoryLedger([waiver()]), at=f()),
    )
    case(f"route.marked-at-empty:{k}", lambda f=f: route().marked([], InMemoryLedger(), at=f()))


if __name__ == "__main__":
    # one case to a line, in name order, so that a change of the record reads as a diff
    got = {k: CASES[k]() for k in sorted(CASES)}
    sys.stdout.write(
        "{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in got.items()) + "\n}\n"
    )
