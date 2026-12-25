"""The shape matrix of the engines (WP6b-A14e): every public entry of the unit handed every shape an honest caller
could hand it, and the hostile ones. `CASES` maps a name to a call that returns a plain outcome (never raises):
`["refusal", kind, cause]`, `["raise", class, [its mro]]`, or the value. It runs unchanged on the parent (dev at
5e403b7e) and on the head (`work-packages/briefs/parent-differential/differential.py --cases`), and the parent's
outcomes are recorded in `engine_matrix_a14e_parent.json` for the replay test (`test_engines_matrix_replay_a14e.py`).
Not a test file.
"""

# ruff: noqa
from __future__ import annotations

import collections
import dataclasses
import itertools
import sys
import types
from unittest.mock import MagicMock, Mock, create_autospec

import engine_kit_a14e as kit
from engine_kit_a14e import ONTOLOGY, LoudText, Named, Shelf, Text

from byoo.assembly import ConcreteTool
from byoo.process import *
from byoo.process import (
    Admissibility,
    InMemoryPort,
    Permissions,
    ProcessOntology,
    Refusal,
    StageEngine,
    StatusGate,
    check_attachments,
    check_trial_supported,
    check_writes,
    pending_attachments,
)
from byoo.step import InMemoryTrialPort, Request, ScopeDeclaration, Step


def L(x):
    if isinstance(x, str):
        return type(x).__name__ + ":" + str.__repr__(x)
    if isinstance(x, (list, tuple, set, frozenset)):
        return type(x).__name__ + "[" + ",".join(L(i) for i in x) + "]"
    if isinstance(x, dict):
        return "dict{" + ",".join(L(k) + ":" + L(v) for k, v in x.items()) + "}"
    if x is None or isinstance(x, (int, float, bytes, bytearray)):
        return type(x).__name__ + ":" + repr(x)[:60]
    return type(x).__name__


class OnlyIter:
    def __init__(s, it):
        s.i = list(it)

    def __iter__(s):
        return iter(s.i)


class OnlyGetitem:
    def __init__(s, it):
        s.i = list(it)

    def __getitem__(s, k):
        return s.i[k]


class OnlyItems:
    def __init__(s, d):
        s.d = d

    def items(s):
        return s.d.items()


class OnlyGet:
    def __init__(s, d):
        s.d = d

    def get(s, k, df=None):
        return s.d.get(k, df)


class Keyed:
    def __init__(s, d):
        s.d = d

    def keys(s):
        return s.d.keys()

    def __getitem__(s, k):
        return s.d[k]


class InstItems:
    def __init__(s, d):
        s.items = d.items


class InstGet:
    def __init__(s, d):
        s.get = d.get


class SlotsItems:
    __slots__ = ("items",)

    def __init__(s, d):
        s.items = d.items


class Ctr:  # iterable that counts reads
    n = 0

    def __init__(s, it):
        s.i = list(it)

    def __iter__(s):
        Ctr.n += 1
        return iter(s.i)


def sig(f):
    try:
        r = f()
    except BaseException as e:  # noqa: BLE001
        return ["raise", type(e).__name__, [c.__name__ for c in type(e).__mro__]]
    if isinstance(r, Refusal):
        return ["refusal", str(r.kind), str(r.cause)]
    if r is None:
        return ["none"]
    if isinstance(r, bool):
        return ["bool", r]
    if isinstance(r, (tuple, list, str, int)):
        return ["val", repr(r)[:300]]
    return ["obj", type(r).__name__]


CASES = {}


def rec(name, f):
    while name in CASES:
        name += "'"
    CASES[name] = lambda f=f: sig(f)


O = ONTOLOGY


# ---- writes
def kinds(xs):
    mk_ = {
        "list": lambda: list(xs),
        "tuple": lambda: tuple(xs),
        "set": lambda: set(xs),
        "frozenset": lambda: frozenset(xs),
        "dict": lambda: dict.fromkeys(xs),
        "deque": lambda: collections.deque(xs),
        "iter": lambda: iter(list(xs)),
        "gen": lambda: (x for x in xs),
        "map": lambda: map(str, xs),
        "filter": lambda: filter(None, xs),
        "chain": lambda: itertools.chain(xs, []),
        "keys": lambda: dict.fromkeys(xs).keys(),
        "onlyiter": lambda: OnlyIter(xs),
        "onlygetitem": lambda: OnlyGetitem(xs),
        "range": lambda: range(len(xs)),
        "zip": lambda: zip(xs),
        "enumerate": lambda: enumerate(xs),
        "reversed": lambda: reversed(list(xs)),
        "Shelf": lambda: Shelf(dict.fromkeys(xs)),
        "ctr": lambda: Ctr(xs),
        "sorted": lambda: sorted(xs),
        "islice": lambda: itertools.islice(xs, 5),
        "textsubs": lambda: [Text(x) for x in xs],
        "loud": lambda: [LoudText(x) for x in xs],
    }
    r = {}
    for k, f in mk_.items():
        try:
            r[k] = f()
        except Exception:
            pass
    return r


def getk(xs, k):
    return kinds(xs)[k]


for xs in (
    ["T"],
    [],
    ["T", "U"],
    ["U"],
    ["T", 5],
    [5],
    [None],
    [("T",)],
    ["T", "T"],
    [b"T"],
    [Text("T")],
    [Named.T],
    [frozenset()],
):
    for k in kinds(xs):
        rec(f"writes {L(xs)} {k}", lambda xs=xs, k=k: check_writes(O, "act", getk(xs, k)))
        rec(
            f"writes+map {L(xs)} {k}",
            lambda xs=xs, k=k: check_writes(O, "act", getk(xs, k), {"U": "T"}),
        )
        rec(
            f"writes+getmap {L(xs)} {k}",
            lambda xs=xs, k=k: check_writes(O, "act", getk(xs, k), OnlyGet({"U": "T"})),
        )
for k, v in [
    ("none", None),
    ("str", "T"),
    ("bytes", b"T"),
    ("bytearray", bytearray(b"T")),
    ("int", 5),
    ("float", 1.5),
    ("obj", object()),
    ("ns", types.SimpleNamespace()),
    ("ns-iter", types.SimpleNamespace(__iter__=lambda: iter(["T"]))),
    ("type", list),
    ("empty", ()),
    ("Text", Text("T")),
    ("Named", Named.T),
]:
    rec(f"writes-scalar {k}", lambda v=v: check_writes(O, "act", v))
for act in [
    "act",
    "sign",
    "peek",
    "nope",
    Text("act"),
    Named.act,
    LoudText("act"),
    None,
    5,
    b"act",
    ["act"],
    "",
]:
    rec(f"writes-action {L(act)}", lambda a=act: check_writes(O, a, ["T"]))
    rec(f"trial-supported {L(act)}", lambda a=act: check_trial_supported(O, a))
for k, v in [
    ("dict", {"T": "T"}),
    ("emptydict", {}),
    ("get", OnlyGet({"T": "T"})),
    ("instget", InstGet({"T": "T"})),
    ("nsget", types.SimpleNamespace(get={}.get)),
    ("list", [("T", "T")]),
    ("str", "x"),
    ("none", None),
    ("int", 3),
    ("items", OnlyItems({"T": "T"})),
    ("mappingproxy", types.MappingProxyType({"T": "T"})),
    ("Shelf", Shelf({"U": "T"})),
    ("OrderedDict", collections.OrderedDict(U="T")),
    ("defaultdict", collections.defaultdict(str, {"U": "T"})),
    ("ChainMap", collections.ChainMap({"U": "T"})),
    ("slotsget", types.SimpleNamespace(get=lambda k, d=None: d)),
]:
    rec(f"names {k}", lambda v=v: check_writes(O, "act", ["T"], v))
    rec(f"names-U {k}", lambda v=v: check_writes(O, "act", ["U"], v))


# ---- attachments
def sup(d):
    return {
        "dict": dict(d),
        "empty": {},
        "items": OnlyItems(d),
        "institems": InstItems(d),
        "nsitems": types.SimpleNamespace(items=dict(d).items),
        "mappingproxy": types.MappingProxyType(dict(d)),
        "Shelf": Shelf(d),
        "OrderedDict": collections.OrderedDict(d),
        "defaultdict": collections.defaultdict(int, d),
        "ChainMap": collections.ChainMap(dict(d)),
        "list": list(d.items()),
        "keyed": Keyed(d),
        "str": "n",
        "none": None,
        "int": 1,
        "object": object(),
        "slotsitems": SlotsItems(d),
        "set": set(d),
        "Counter": collections.Counter(d),
        "Textkeys": {Text(k): v for k, v in d.items()},
        "Namedkeys": {Named(k) if k in ("n", "z") else k: v for k, v in d.items()},
    }


for d in (
    {},
    {"n": 1},
    {"n": None},
    {"n": 1, "z": 1},
    {"z": 1},
    {"n": 1, 5: 1},
    {5: 1},
    {"n": ""},
    {None: 1},
    {("n",): 1},
):
    for k in sup(d):
        rec(f"attach {L(d)} {k}", lambda d=d, k=k: check_attachments(O, "act", sup(d)[k], "R"))
        rec(f"attach-M {L(d)} {k}", lambda d=d, k=k: check_attachments(O, "act", sup(d)[k], "M"))
        rec(
            f"attach-norole {L(d)} {k}",
            lambda d=d, k=k: check_attachments(O, "act", sup(d)[k], None),
        )
        rec(f"pending {L(d)} {k}", lambda d=d, k=k: pending_attachments(O.action("act"), sup(d)[k]))
for role in ["R", "M", None, "X", Text("R"), Named.R, LoudText("R"), 5, b"R", ["R"], ""]:
    rec(f"attach-role {L(role)}", lambda r=role: check_attachments(O, "act", {"n": 1}, r))
for act in ["act", "sign", "peek", "nope", Text("act"), Named.act, None, 5, "", b"act"]:
    rec(f"attach-action {L(act)}", lambda a=act: check_attachments(O, a, {"n": 1}, "R"))
for a in ["act", "sign", "peek", None, 5, "act", Text("x"), object(), [], {}]:
    rec(
        f"pending-action {L(a)}",
        lambda a=a: pending_attachments(
            a if not isinstance(a, str) or a == "x" else O.action(a), {}
        ),
    )
# ---- Permissions
P = Permissions(O)
names = [
    "R",
    "M",
    "X",
    "",
    Text("R"),
    Named.R,
    LoudText("R"),
    Named.M,
    None,
    5,
    b"R",
    ["R"],
    object(),
]
stages = [None, "A", "B", "U", "Z", Text("A"), Named.A, LoudText("A"), 5, b"A", ["A"], object()]
statuses = [None, "s0", "s1", "zz", Text("s0"), Named.n, 5, b"s", object(), LoudText("s0"), ""]
actions = [
    "act",
    "sign",
    "peek",
    Text("act"),
    Named.act,
    LoudText("act"),
    None,
    5,
    b"act",
    ["act"],
    "",
    object(),
    "nope",
]
for r in names:
    for a in actions[:3] + actions[3:6] + [None, 5, "nope"]:
        rec(f"perm role={L(r)} act={L(a)}", lambda r=r, a=a: P.check(r, a))
for st in stages:
    rec(f"perm stage={L(st)}", lambda st=st: P.check("R", "act", stage=st))
    rec(f"perm stage={L(st)} sign", lambda st=st: P.check("R", "sign", stage=st))
for s in statuses:
    rec(f"perm status={L(s)}", lambda s=s: P.check("R", "act", status=s))
    rec(f"perm from_status={L(s)}", lambda s=s: P.check("R", "act", from_status=s))
    rec(f"perm from_status={L(s)} sign", lambda s=s: P.check("R", "sign", stage="A", from_status=s))
for actor in [
    None,
    "p",
    "",
    Text("p"),
    Text(""),
    Named.n,
    Named.blank,
    LoudText("p"),
    5,
    b"p",
    ["p"],
    object(),
    0,
    False,
    True,
]:
    for a in ["sign", "act", "peek", Text("sign"), Named.sign, None, 5, "nope"]:
        rec(f"require_actor {L(a)} {L(actor)}", lambda a=a, actor=actor: P.require_actor(a, actor))
# ---- StatusGate
G = StatusGate(O, None)
GE = StatusGate(O, None, enforce_deciders=True)
for g, gn in ((G, "G"), (GE, "GE")):
    for cur in [
        "s0",
        "s1",
        Text("s0"),
        Named.n,
        None,
        5,
        b"s0",
        ["s0"],
        object(),
        "",
        LoudText("s0"),
    ]:
        for to in ["s1", "s0", Text("s1"), None, 5, "zz", ["s1"], b"s1", object()]:
            for role in ["R", "M", Text("R"), Named.R, None, 5, "X"]:
                rec(
                    f"{gn}.decide {L(cur)} {L(to)} {L(role)}",
                    lambda g=g, cur=cur, to=to, role=role: g.decide("c1", cur, to, role=role),
                )
    for act in ["act", "sign", Text("sign"), None, 5, "nope", Named.act]:
        rec(
            f"{gn}.decide act={L(act)}",
            lambda g=g, act=act: g.decide(act, "s0", "s1", role="R", stage="A"),
        )
    for st in [None, "A", Text("A"), 5, object(), "Z"]:
        rec(
            f"{gn}.decide stage={L(st)}",
            lambda g=g, st=st: g.decide("sign", "s0", "s1", role="R", stage=st),
        )


# ---- StageEngine
def eng():
    return StageEngine(O, InMemoryPort("A", {}, "R"))


for to in [
    "A",
    "B",
    "U",
    "Z",
    Text("B"),
    Named.B,
    LoudText("B"),
    None,
    5,
    b"B",
    ["B"],
    object(),
    "*",
    "",
]:
    rec(f"stage.resolve {L(to)}", lambda to=to: eng().resolve_move(to))
    for role in [None, "R", "M", Text("R"), Named.R, 5, "X"]:

        def mv(to=to, role=role):
            e = eng()
            r = e.move(to, role=role)
            return (
                r
                if isinstance(r, Refusal)
                else [
                    "moved",
                    e.port.current() if hasattr(e.port, "current") else None,
                    type(r).__name__,
                ]
            )

        rec(f"stage.move {L(to)} role={L(role)}", mv)
for st in [None, "A", "B", "U", Text("A"), Named.A, 5, b"A", ["A"], object(), LoudText("A")]:
    rec(f"stage.exits {L(st)}", lambda st=st: tuple(t.id for t in eng().exits(st)))
for t in list(O.transitions) + [None, 5, "t0", object()]:
    for role in [None, "R", "M", Text("R"), 5]:
        rec(
            f"stage.check_decider {L(getattr(t, 'id', t))} {L(role)}",
            lambda t=t, role=role: eng().check_decider(t, role),
        )
    rec(f"stage.advise {L(getattr(t, 'id', t))}", lambda t=t: eng().advise(t, None))
# ---- Admissibility
AD = Admissibility(O)
for a in actions:
    for st in stages[:8] + [5, object()]:
        rec(f"adm {L(a)} stage={L(st)}", lambda a=a, st=st: AD.check(a, stage=st))
    for s in statuses:
        rec(f"adm {L(a)} status={L(s)}", lambda a=a, s=s: AD.check(a, status=s))
    rec(f"adm.always_open {L(a)}", lambda a=a: AD.always_open(a))
    rec(f"adm.stages_admitting {L(a)}", lambda a=a: AD.stages_admitting(a))


# ---- Step
def opx(copy, params):
    copy.records["r1"] = {"type": "T"}


class Fresh:
    """A one-shot iterator is made anew by each case that reads it, so that a case does not depend on the order."""

    def __init__(self, make):
        self.make = make


def fr(v):
    return v.make() if isinstance(v, Fresh) else v


OPS = {
    "dict": {"act": opx},
    "none": None,
    "empty": {},
    "pairs": [("act", opx)],
    "tuple-pairs": (("act", opx),),
    "keyed": Keyed({"act": opx}),
    "iterpairs": Fresh(lambda: iter([("act", opx)])),
    "genpairs": Fresh(lambda: (kv for kv in {"act": opx}.items())),
    "mappingproxy": types.MappingProxyType({"act": opx}),
    "Shelf": Shelf({"act": opx}),
    "OrderedDict": collections.OrderedDict(act=opx),
    "str": "act",
    "int": 3,
    "set": set(),
    "setpairs": {("act", opx)},
    "badpairs": [1, 2],
    "ns": types.SimpleNamespace(),
    "dictkeys": {"act": 1}.keys(),
    "list-of-lists": [["act", opx]],
    "bytes": b"",
    "emptytuple": (),
    "emptylist": [],
    "frozenset-pairs": frozenset([("act", opx)]),
    "Counter": collections.Counter(),
    "textkeys": {Text("act"): opx},
    "namedkeys": {Named.act: opx},
    "onlyiter": OnlyIter([("act", opx)]),
    "onlygetitem": OnlyGetitem([("act", opx)]),
    "ChainMap": collections.ChainMap({"act": opx}),
    "range": range(0),
    "deque-pairs": collections.deque([("act", opx)]),
    "strpairs": ["ab"],
    "pair3": [("a", 1, 2)],
    "dictview-items": {"act": opx}.items(),
    "object": object(),
    "none-in-list": [None],
}


def mk(**kw):
    return Step(O, InMemoryTrialPort("A", {}), **kw)


def land(step, **req):
    base = dict(action="act", actor="p", role="R", attachments={"n": 1}, params={})
    base.update(req)
    return step.land(Request(**base))


def step_ops_state(st):
    return [
        "step",
        sorted(map(repr, st.operations)),
        sorted(map(repr, st.record_names.items())) if hasattr(st.record_names, "items") else None,
    ]


for k, v in OPS.items():
    for part in ("operations", "record_names"):
        rec(
            f"step.{part} {k}",
            lambda v=v, part=part: (
                lambda s: [
                    "built",
                    type(s.operations).__name__,
                    type(s.record_names).__name__,
                    sorted(map(repr, s.operations))
                    if part == "operations"
                    else sorted(map(repr, s.record_names)),
                ]
            )(mk(**{part: fr(v)})),
        )
    rec(f"step.land ops {k}", lambda v=v: land(mk(operations=fr(v))))
    rec(f"step.land names {k}", lambda v=v: land(mk(operations={"act": opx}, record_names=fr(v))))
    rec(
        f"step.trial ops {k}",
        lambda v=v: mk(operations=fr(v)).trial(Request("act", "p", "R", {"n": 1}, {})),
    )


# scopes / waivers duck
class Sc:
    def restriction(s, scope):
        return {}

    def refuse(s, *a, **k):
        return None

    dimensions = ()


class InstSc:
    def __init__(s):
        s.restriction = lambda scope: {}
        s.refuse = lambda *a, **k: None


class WR:
    def rules_for(s, *a):
        return ()

    def check(s, *a, **k):
        return None


class InstWR:
    def __init__(s):
        s.rules_for = lambda *a: ()
        s.check = lambda *a, **k: None


for k, v in {
    "none": None,
    "ScopeDecl": ScopeDeclaration(),
    "Sc": Sc(),
    "InstSc": InstSc(),
    "ns": types.SimpleNamespace(restriction=lambda s: {}, refuse=lambda *a, **k: None),
    "obj": object(),
    "int": 1,
    "str": "x",
    "partial": types.SimpleNamespace(restriction=lambda s: {}),
    "dict": {},
}.items():
    rec(f"step.scopes {k}", lambda v=v: (mk(scopes=v), "built")[1])
    rec(f"step.scopes-land {k}", lambda v=v: land(mk(operations={"act": opx}, scopes=v)))
    rec(f"step.scopes-records_in {k}", lambda v=v: mk(scopes=v).records_in({}))
for k, v in {
    "none": None,
    "Sc": WR(),
    "InstWR": InstWR(),
    "ns": types.SimpleNamespace(rules_for=lambda *a: (), check=lambda *a, **k: None),
    "obj": object(),
    "int": 1,
    "partial": types.SimpleNamespace(check=lambda *a: None),
}.items():
    rec(f"step.waivers {k}", lambda v=v: (mk(waivers=v), "built")[1])
    rec(f"step.waivers-land {k}", lambda v=v: land(mk(operations={"act": opx}, waivers=v)))
# step with request variants
for k, kw in {
    "ordinary": {},
    "actionText": {"action": Text("act")},
    "actionNamed": {"action": Named.act},
    "actor Text": {"actor": Text("p")},
    "actor Named": {"actor": Named.n},
    "role Text": {"role": Text("R")},
    "role Named": {"role": Named.R},
    "action None": {"action": None},
    "action 5": {"action": 5},
    "role None": {"role": None},
    "role 5": {"role": 5},
    "actor 5": {"actor": 5},
    "actor None": {"actor": None},
    "att none": {"attachments": {}},
    "att items": {"attachments": OnlyItems({"n": 1})},
    "att list": {"attachments": [("n", 1)]},
    "att Shelf": {"attachments": Shelf({"n": 1})},
    "att MP": {"attachments": types.MappingProxyType({"n": 1})},
    "params Shelf": {"params": Shelf({})},
    "params items": {"params": OnlyItems({})},
    "act peek": {"action": "peek", "attachments": {}},
    "act sign": {"action": "sign"},
    "act nope": {"action": "nope"},
    "act ''": {"action": ""},
    "act sign noactor": {"action": "sign", "actor": None},
    "guidance": {"guidance_version": "v1"},
}.items():
    rec(
        f"step.land req {k}",
        lambda kw=kw: land(mk(operations={"act": opx, "peek": opx, "sign": opx}), **kw),
    )
    rec(
        f"step.trial req {k}",
        lambda kw=kw: (
            lambda s: s.trial(
                Request(
                    **dict(
                        dict(action="act", actor="p", role="R", attachments={"n": 1}, params={}),
                        **kw,
                    )
                )
            )
        )(mk(operations={"act": opx, "peek": opx, "sign": opx})),
    )
for k, v in {"obj": object(), "None": None, "dict": {}, "str": "act"}.items():
    rec(f"step.land nonrequest {k}", lambda v=v: mk().land(v))
    rec(f"step.trial nonrequest {k}", lambda v=v: mk().trial(v))


def land_trial(t):
    s = mk(operations={"act": opx})
    r = Request("act", "p", "R", {"n": 1}, {})
    return s.land(r, t)


rec("step.land trial=None", lambda: land_trial(None))
rec("step.land trial=obj", lambda: land_trial(object()))
rec("step.land trial=str", lambda: land_trial("x"))


def land_real_trial():
    s = mk(operations={"act": opx})
    r = Request("act", "p", "R", {"n": 1}, {})
    t = s.trial(r)
    return s.land(r, t)


rec("step.land real trial", land_real_trial)


# ordinary Step ontology variants
class SubOnt(ProcessOntology):
    pass


rec(
    "step.ontology subclass",
    lambda: (
        Step(
            SubOnt(**{f.name: getattr(O, f.name) for f in dataclasses.fields(O)}),
            InMemoryTrialPort("A", {}),
        ),
        "built",
    )[1],
)
duck = types.SimpleNamespace(
    **{f.name: getattr(O, f.name) for f in dataclasses.fields(O)},
    action=O.action,
    status_fields=O.status_fields,
)
for nm, ctor in (
    ("Permissions", Permissions),
    ("StatusGate", lambda o: StatusGate(o, None)),
    ("StageEngine", lambda o: StageEngine(o, InMemoryPort("A", {}, "R"))),
    ("Admissibility", Admissibility),
    ("Step", lambda o: Step(o, InMemoryTrialPort("A", {}))),
):
    rec(f"duck-ontology {nm}", lambda ctor=ctor: (ctor(duck), "built")[1])
    for bad in (None, 5, "x", object(), {}):
        rec(f"nonontology {nm} {L(bad)}", lambda ctor=ctor, bad=bad: (ctor(bad), "built")[1])
# check_* with non-ontology
for bad in (None, duck, "x", object()):
    rec(f"check_writes ont={type(bad).__name__}", lambda b=bad: check_writes(b, "act", ["T"]))
    rec(
        f"check_attachments ont={type(bad).__name__}",
        lambda b=bad: check_attachments(b, "act", {}, "R"),
    )
    rec(f"check_trial ont={type(bad).__name__}", lambda b=bad: check_trial_supported(b, "act"))
# ConcreteTool
pr = kit.pairing()
rec("tool ordinary", lambda: (ConcreteTool(pr), "built")[1])
import dataclasses as dc

for part in ("process", "domain", "tiers", "pair"):
    for nm, v in (("None", None), ("obj", object()), ("duck", types.SimpleNamespace())):
        rec(
            f"tool part {part} {nm}",
            lambda part=part, v=v: (ConcreteTool(dc.replace(pr, **{part: v})), "built")[1],
        )
for nm, v in (
    ("None", None),
    ("obj", object()),
    ("duck", types.SimpleNamespace(process=O, domain=pr.domain, tiers=pr.tiers, pair=pr.pair)),
    ("tuple", (O,)),
):
    rec(f"tool pairing {nm}", lambda v=v: (ConcreteTool(v), "built")[1])


# ---- ducks of the collaborators the engines read by calling them (N1 to N4) --------------------------------------
class Proxy:
    """Delegates every attribute to a dict (a `__getattr__` proxy: the type overrides the lookup)."""

    def __init__(self, d):
        self._d = d

    def __getattr__(self, name):
        return getattr(self._d, name)


class NoIter:
    """`__iter__ = None` and `__getitem__`: `iter()` refuses it."""

    __iter__ = None

    def __getitem__(self, i):
        return ["T"][i]


def _mocks(d):
    m = Mock()
    m.items = d.items
    m.get = d.get
    mm = MagicMock()
    mm.items.return_value = d.items()
    mm.get.side_effect = d.get
    return {"mock": m, "magicmock": mm}


LOOKUP = {
    "proxy": lambda d: Proxy(d),
    "slots": lambda d: SlotsItems(d),
    "instget": lambda d: InstGet(d),
    **{k: (lambda d, k=k: _mocks(d)[k]) for k in ("mock", "magicmock")},
}
for k, mk_ in LOOKUP.items():
    rec(f"N3 attach {k}", lambda mk_=mk_: check_attachments(ONTOLOGY, "act", mk_({"n": 1}), "R"))
    rec(f"N3 attach-missing {k}", lambda mk_=mk_: check_attachments(ONTOLOGY, "act", mk_({}), "R"))
    rec(
        f"N3 pending {k}",
        lambda mk_=mk_: pending_attachments(ONTOLOGY.action("act"), mk_({"n": 1})),
    )
    rec(f"N3 names {k}", lambda mk_=mk_: check_writes(ONTOLOGY, "act", ["U"], mk_({"U": "T"})))
    rec(f"N3 names-undeclared {k}", lambda mk_=mk_: check_writes(ONTOLOGY, "act", ["U"], mk_({})))
rec("N3 written no-iter-with-getitem", lambda: check_writes(ONTOLOGY, "act", NoIter()))
rec("N3 written proxy", lambda: check_writes(ONTOLOGY, "act", Proxy(["T"])))
rec("N3 written mock", lambda: check_writes(ONTOLOGY, "act", Mock()))
rec("N3 written magicmock", lambda: check_writes(ONTOLOGY, "act", MagicMock()))
rec(
    "N3 written magicmock-iter",
    lambda: check_writes(ONTOLOGY, "act", MagicMock(__iter__=lambda s: iter(["T"]))),
)


def _fields(o):
    return {f.name: getattr(o, f.name) for f in dataclasses.fields(o)}


def _duck_ontologies():
    full = types.SimpleNamespace(
        **_fields(ONTOLOGY), action=ONTOLOGY.action, status_fields=ONTOLOGY.status_fields
    )
    spec = Mock(spec=ProcessOntology)
    for k, v in _fields(ONTOLOGY).items():
        setattr(spec, k, v)
    spec.action = ONTOLOGY.action
    spec.status_fields = ONTOLOGY.status_fields
    auto = create_autospec(ProcessOntology, instance=True)
    for k, v in _fields(ONTOLOGY).items():
        setattr(auto, k, v)
    auto.action.side_effect = ONTOLOGY.action
    return {
        "namespace": full,
        "mock-spec": spec,
        "autospec": auto,
        "bare-mock": Mock(),
        "magicmock": MagicMock(),
        "partial": types.SimpleNamespace(roles=ONTOLOGY.roles),
    }


for k in _duck_ontologies():

    def _d(k=k):
        return _duck_ontologies()[k]

    rec(f"N1 ctor Permissions {k}", lambda _d=_d: (Permissions(_d()), "built")[1])
    rec(f"N1 ctor StatusGate {k}", lambda _d=_d: (StatusGate(_d(), None), "built")[1])
    rec(
        f"N1 ctor StageEngine {k}",
        lambda _d=_d: (StageEngine(_d(), InMemoryPort("A", {}, "R")), "built")[1],
    )
    rec(f"N1 ctor Admissibility {k}", lambda _d=_d: (Admissibility(_d()), "built")[1])
    rec(f"N1 ctor Step {k}", lambda _d=_d: (Step(_d(), InMemoryTrialPort("A", {})), "built")[1])
    rec(f"N1 Permissions.check {k}", lambda _d=_d: Permissions(_d()).check("R", "act", stage="A"))
    rec(
        f"N1 Permissions.require_actor {k}",
        lambda _d=_d: Permissions(_d()).require_actor("sign", "p"),
    )
    rec(
        f"N1 StatusGate.decide {k}",
        lambda _d=_d: StatusGate(_d(), None).decide("act", "s0", "s1", role="R"),
    )
    rec(f"N1 StatusGate.change {k}", lambda _d=_d: StatusGate(_d(), None).change("s0", "s1"))
    rec(
        f"N1 StageEngine.exits {k}",
        lambda _d=_d: tuple(t.id for t in StageEngine(_d(), InMemoryPort("A", {}, "R")).exits()),
    )
    rec(
        f"N1 StageEngine.resolve_move {k}",
        lambda _d=_d: StageEngine(_d(), InMemoryPort("A", {}, "R")).resolve_move("B"),
    )
    rec(f"N1 Admissibility.check {k}", lambda _d=_d: Admissibility(_d()).check("act", stage="A"))
    rec(f"N1 Admissibility.always_open {k}", lambda _d=_d: Admissibility(_d()).always_open("peek"))
    rec(f"N1 check_writes {k}", lambda _d=_d: check_writes(_d(), "act", ["T"]))
    rec(f"N1 check_writes-undeclared {k}", lambda _d=_d: check_writes(_d(), "act", ["U"]))
    rec(f"N1 check_attachments {k}", lambda _d=_d: check_attachments(_d(), "act", {"n": 1}, "R"))
    rec(f"N1 check_trial_supported {k}", lambda _d=_d: check_trial_supported(_d(), "act"))
    rec(
        f"N1 Step.land {k}",
        lambda _d=_d: land(
            Step(_d(), InMemoryTrialPort("A", {}), operations={"act": opx}, record_names={"T": "T"})
        ),
    )
    rec(
        f"N1 Step.trial {k}",
        lambda _d=_d: Step(_d(), InMemoryTrialPort("A", {}), operations={"act": opx}).trial(
            Request("act", "p", "R", {"n": 1}, {})
        ),
    )


def _pairings():
    pr = kit.pairing()
    ns = types.SimpleNamespace(process=ONTOLOGY, domain=pr.domain, tiers=pr.tiers, pair=pr.pair)
    spec = create_autospec(type(pr), instance=True)
    for part in ("process", "domain", "tiers", "pair"):
        setattr(spec, part, getattr(pr, part))
    mock = Mock()
    mock.process, mock.domain, mock.tiers, mock.pair = ONTOLOGY, pr.domain, pr.tiers, pr.pair
    return {
        "namespace": ns,
        "autospec": spec,
        "mock": mock,
        "none": None,
        "int": 5,
        "object": object(),
    }


for k in _pairings():

    def _p(k=k):
        return _pairings()[k]

    rec(f"N2 tool ctor {k}", lambda _p=_p: (ConcreteTool(_p()), "built")[1])
    rec(
        f"N2 tool admissibility {k}", lambda _p=_p: (ConcreteTool(_p()).admissibility(), "built")[1]
    )
    rec(f"N2 tool permissions {k}", lambda _p=_p: (ConcreteTool(_p()).permissions(), "built")[1])
    rec(f"N2 tool status_gate {k}", lambda _p=_p: (ConcreteTool(_p()).status_gate(), "built")[1])
    rec(
        f"N2 tool pairing_version {k}",
        lambda _p=_p: (ConcreteTool(_p()).pairing_version, "built")[1],
    )
    rec(f"N2 tool tier_set {k}", lambda _p=_p: (ConcreteTool(_p()).tier_set(), "built")[1])
    rec(
        f"N2 tool step {k}",
        lambda _p=_p: (ConcreteTool(_p()).step(InMemoryTrialPort("A", {}), {}), "built")[1],
    )
    rec(f"N2 tool evaluator {k}", lambda _p=_p: (ConcreteTool(_p()).evaluator(), "built")[1])
    rec(f"N2 tool waiver_route {k}", lambda _p=_p: (ConcreteTool(_p()).waiver_route(), "built")[1])
for part in ("process", "domain", "tiers", "pair"):
    for nm, v in {
        "namespace": types.SimpleNamespace(),
        "mock": Mock(),
        "magicmock": MagicMock(),
    }.items():
        rec(
            f"N2 tool part {part} {nm} step",
            lambda part=part, v=v: (
                ConcreteTool(dataclasses.replace(kit.pairing(), **{part: v})).step(
                    InMemoryTrialPort("A", {}), {}
                ),
                "built",
            )[1],
        )
        rec(
            f"N2 tool part {part} {nm} pairing_version",
            lambda part=part, v=v: (
                ConcreteTool(dataclasses.replace(kit.pairing(), **{part: v})).pairing_version,
                "built",
            )[1],
        )

# N4: a scopes duck with only `restriction`, a waivers duck with only `check`
for k, v in {
    "restriction-only": types.SimpleNamespace(restriction=lambda s: {}),
    "refuse-only": types.SimpleNamespace(refuse=lambda *a, **k: None),
    "mock": Mock(),
    "magicmock": MagicMock(),
    "autospec": create_autospec(ScopeDeclaration, instance=True),
}.items():
    rec(f"N4 scopes {k} build", lambda v=v: (mk(scopes=v), "built")[1])
    rec(f"N4 scopes {k} land", lambda v=v: land(mk(operations={"act": opx}, scopes=v)))
    rec(f"N4 scopes {k} records_in", lambda v=v: mk(scopes=v).records_in({}))
for k, v in {
    "check-only": types.SimpleNamespace(check=lambda *a, **k: None),
    "rules_for-only": types.SimpleNamespace(rules_for=lambda *a: ()),
    "mock": Mock(),
    "magicmock": MagicMock(),
}.items():
    rec(f"N4 waivers {k} build", lambda v=v: (mk(waivers=v), "built")[1])
    rec(f"N4 waivers {k} land", lambda v=v: land(mk(operations={"act": opx}, waivers=v)))


# B2: what `dict` cannot read, handed as a step's operations or record names
class KeysOnly:
    def keys(self):
        return ["a"]


class KeysBad:
    def keys(self):
        return 5


class KeysGetitemRaises:
    def keys(self):
        return ["a"]

    def __getitem__(self, key):
        raise KeyError(key)


class KeysRaises:
    def keys(self):
        raise RuntimeError("the author's own")


class KeysRaisesTypeError:
    def keys(self):
        raise TypeError("the author's own TypeError")


class OwnIterRaises:
    def __iter__(self):
        raise RuntimeError("the author's own")


class OwnIterTypeError:
    def __iter__(self):
        raise TypeError("the author's own TypeError")


for k, v in {
    "iter-ints": lambda: iter([1, 2]),
    "gen-ints": lambda: (x for x in [1, 2]),
    "deque-ints": lambda: collections.deque([1, 2]),
    "iter-list-key": lambda: iter([([], 1)]),
    "iter-triple": lambda: iter([("a", 1, 2)]),
    "dict_keys": lambda: {"a": 1}.keys(),
    "own-iter-class": lambda: OnlyIter([1, 2]),
    "own-iter-raises": lambda: OwnIterRaises(),
    "own-iter-typeerror": lambda: OwnIterTypeError(),
    "list-ints": lambda: [1, 2],
    "set-ints": lambda: {1},
    "str2": lambda: "ab",
    "bytes": lambda: b"ab",
    "gen-raises": lambda: (1 / 0 for _ in [1]),
    "keys-only": lambda: KeysOnly(),
    "keys-non-iterable": lambda: KeysBad(),
    "keys-getitem-raises": lambda: KeysGetitemRaises(),
    "keys-raises": lambda: KeysRaises(),
    "keys-raises-typeerror": lambda: KeysRaisesTypeError(),
}.items():
    rec(f"B2 operations {k}", lambda v=v: (mk(operations=v()), "built")[1])
    rec(f"B2 record_names {k}", lambda v=v: (mk(record_names=v()), "built")[1])

# B1: require_actor judges the actor only where the action requires one
for actor in (5, b"p", ["p"], object(), None, "", "p"):
    for a in ("sign", "act", "peek"):
        rec(
            f"B1 require_actor {a} {L(actor)}",
            lambda a=a, actor=actor: Permissions(ONTOLOGY).require_actor(a, actor),
        )

CASES = types.MappingProxyType(CASES)  # filled once, by the registrations above: a later one raises
