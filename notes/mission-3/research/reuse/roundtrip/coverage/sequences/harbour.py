"""The harbour: the fishery on two cases, with two actors and an execute (WP35-C5, D-2; default 2).

It is ``sequences/fishery.py``'s game (read from ``tests/contract_examples/fishery.py``), imported, over
two cases, ``bay`` and ``cove``, each with the fishery's starting facts and gauges. The authority
verifies two synthetic credentials, ``tok-ana`` and ``tok-ben``, as two actors, in the form of
``tests/contract_examples/tender.py``'s ``identify``. The execute ``survey`` is drawn from the job
desk's (``tests/physical/test_phys_example_jobdesk.py``): ``logical.oracles.execute`` with its default
hooks, whose process hook is the rig's oracle. ``spec/`` takes an execute's answer in its resolution,
so the answer is the reply's processed result, and an oracle that times out reads as cannot be
determined (``functional.base.supplied``).

A step is as ``README.md`` says, and: ``("receipt", (case, key, says))``; a request's ``as``
(a credential), ``case`` and ``outside`` (``{case: {fact: value}}``); and ``("wait", {})``, which
ends a group: the driver waits until every call sent is committed, or held past ``c5.HOLD`` blocks.
``COUNT`` gives a sequence's count rule (C-P4.8); a sequence not in it runs under the null.
"""

import dataclasses
import threading
from collections import Counter

from functional import base as ex
from functional.base import Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components, oracles
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

from sequences import fishery as f

CASES = ("bay", "cove")
TOKENS = {"tok-ana": Who("ana"), "tok-ben": Who("ben")}
BOUND = 0.3
"""The custodian's bound on a survey's job, in seconds of the custodian's clock (C-B2.6)."""


class Oracle:
    """The survey's oracle: twice the depth asked. Its first ask of a depth over 9 is slow and gives no
    answer within ``BOUND``, so it raises TimeoutError at the bound; a later ask of it is fast, as a
    warm oracle's is. The wait is the oracle's own latency, on the clock of whoever asks."""

    def __init__(self):
        self.asked = Counter()

    def __call__(self, scoped):
        out = []
        for it in scoped.items:
            depth = it.now["depth"]
            self.asked[depth] += 1
            if depth > 9 and self.asked[depth] == 1:
                threading.Event().wait(BOUND)
                raise TimeoutError(f"no answer within {BOUND} s")
            out.append(2.0 * depth)
        return tuple(out)


def declaration():
    """The fishery's declaration with the execute ``survey`` at the open stage."""
    d = f.declaration()
    survey = oracles.execute("survey", at=("open",), params=frozenset({"depth"}))
    return dataclasses.replace(d, name="harbour", actions=(*d.actions, survey))


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    verdict = ex.ALLOWED if who else ex.refused([("credential not verified", "credential")])
    return {"actor": who, "verdict": verdict}


class Run:
    """One run on both cases; ``process`` is the survey's process hook (a fresh ``Oracle`` if none)."""

    def __init__(self, process=None):
        self.decl = declaration()
        start = {(c, k): v for c in CASES for k, v in f.START.items()}
        self.world = EmulatedWorld(start, dynamics=None)
        sensors = [
            Sensor(n, self.world, r, procedure=h, **({} if m is None else {"clock": f.ticking(m)}))
            for n, r, h, m in f.GAUGES
        ]
        binding = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.world, alias=f.ALIAS),
            components.Custodian(identify, None),
            oracle_calls=components.oracle_calls((f.overcatch,), {"survey": process or Oracle()}),
        )
        self.ev = Evaluator(binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({c: None for c in CASES})}

    def grow(self):
        self.world.apply(self.world.disturbance())


def reading(v):
    """A harvest's sonar reading on its case; a survey's answer, or the kind of its ruling."""
    act, done = v["request.draft"], getattr(v["reply.result"], "processed", None)
    if act.action == "survey" and done is not None:
        (answer,) = done.answers
        return answer.value if answer.ruling is None else answer.ruling.kinds[0]
    seen = (v["observation.observation"] or {}).get((act.case, "stock_sonar"))
    return seen.value if seen is not None and act.action == "harvest" else None


def _h(haul, ident=None, case="bay", who="tok-ana", **more):
    return (
        "harvest",
        {"params": {"haul": haul}, "identity": ident, "case": case, "as": who} | more,
    )


def _s(depth, ident=None, case="cove", who="tok-ana"):
    return ("survey", {"params": {"depth": depth}, "identity": ident, "case": case, "as": who})


OPEN = [
    ("open_season", {"case": "bay", "as": "tok-ana"}),
    ("open_season", {"case": "cove", "as": "tok-ben"}),
]
GAME = Game("harbour", "bay", Run, reading)
COUNT = {"counted": 3, "bound": 3}
SEQUENCES = {
    "cases": [
        *OPEN,
        _h(4.0, "h1", unreachable=True),
        _h(3.0, "h1", case="cove", who="tok-ben"),
        _h(4.0, "h1", who="tok-ben"),
        ("receipt", ("bay", "h1", "done")),
        _h(2.0, "c2", case="cove", who="tok-ben", outside={"bay": {"stock": 20.0}}),
        _h(4.0, "h1"),
        _h(2.0, who="tok-ben"),
        _h(1.0, who="tok-zed", case="cove"),
        _h(6.0, case="cove"),
    ],
    "jobs": [*OPEN, _s(3.0), _s(30.0, "s1"), _s(30.0, "s1"), _s(40.0, case="bay", who="tok-ben")],
    "counted": [
        *OPEN,
        ("open_season", {"case": "bay", "as": "tok-ben"}),
        ("wait", {}),
        _h(4.0),
        _h(4.0, who="tok-ben"),
        _h(3.0),
        ("wait", {}),
        _h(1.0, case="cove", who="tok-ben"),
        _s(5.0),
        _h(1.0, case="cove"),
        _h(2.0, case="cove", who="tok-ben"),
        ("wait", {}),
        _h(0.5, case="cove"),
        _h(1.5, case="cove", who="tok-ben"),
    ],
    "bound": [*OPEN, _h(1.0, case="cove"), ("wait", {}), _h(2.0), _s(50.0), ("wait", {})],
}
