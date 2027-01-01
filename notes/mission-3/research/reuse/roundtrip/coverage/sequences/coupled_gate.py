"""The coupled gate and its sequence (WP35-C4, D-2; default 2): the coupling slot, C-K7.1 to C-K7.8.

The game is drawn from ``tests/contract_examples/test_contract_couplings.py`` by reading it, not by
importing it: the case ``k`` at the stage ``s``; ``open`` under a MUST guard on ``cleared``, which observes
``pressure`` and ``latched``; ``advise`` under a SHOULD guard on it; ``fill``, which writes ``level`` through
an update that gives nothing, under a MUST guard on ``level_ok``, which reads the posterior state; and
``three`` under MUST guards on ``c1`` to ``c3``. Each condition's own function cannot be determined, so a
guard that reads its coupling's answer is told apart from one that does not. ``pressure`` has a declared
shape. Two actions are added so a sequence can play: ``arrive`` puts the case at ``s``, and ``note``,
guarded by nothing, carries an outside change to the facts the next call reads.

What answers each coupling stands in for the test's stubs, and answers from its facts alone (C-K7.7):
``cleared by the plan`` answers by the pressure it is given (``PLAN``: each of the three values, a
reason, an answer outside its schema, a fault, a timeout and an unreachable service) and gives back a
fact it is given as cannot be determined; ``level by the gauge`` gives back the level it is given; the
three on ``c1`` to ``c3`` answer false, raise, and cannot be determined (C-K7.6).
"""

import hashlib
import json

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, Coupling, GameDeclaration, Undetermined, Updates
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE, STAGE = "k", "s"
START = {"pressure": 1.0, "latched": True}
"""The world's records at the start; it holds no ``level``."""
PLAN = {
    1.0: True,
    2.0: False,
    3.0: None,
    4.0: Undetermined("the plan is not filed"),
    5.0: "yes",
    6.0: RuntimeError("broken"),
    7.0: TimeoutError("late"),
    8.0: ConnectionError("gone"),
}
"""What the plan answers for each pressure: a value, or a fault it raises."""


def real(v):
    return isinstance(v, float)


def flag(v):
    return isinstance(v, bool)


def three_valued(v):
    return v is None or isinstance(v, bool | Undetermined)


def said(says):
    def answer(facts):
        if isinstance(says, BaseException):
            raise says
        return says

    return answer


def plan(facts):
    pressure = facts["pressure"]
    return pressure if isinstance(pressure, Undetermined) else said(PLAN[pressure])(facts)


COUPLINGS = (
    Coupling("cleared by the plan", "cleared", {"pressure": real}, three_valued, plan),
    Coupling("level by the gauge", "level_ok", {"level": real}, three_valued, lambda f: f["level"]),
    Coupling("first", "c1", {"latched": flag}, three_valued, said(False)),
    Coupling("second", "c2", {"latched": flag}, three_valued, said(RuntimeError("broken"))),
    Coupling("third", "c3", {"latched": flag}, three_valued, said(Undetermined("late"))),
)


def declaration():
    """The coupled gate, as the test's ``game(*couplings, shape=...)`` builds it, with ``arrive`` and ``note``."""
    own = lambda x: Undetermined("the condition's own function")
    conditions = (
        Condition("cleared", own, frozenset({"pressure", "latched"})),
        Condition("level_ok", own, frozenset({"level"}), posterior=True),
        *(Condition(c, own, frozenset({"latched"})) for c in ("c1", "c2", "c3")),
    )
    fill = {"wr": frozenset({"level"}), "guards": (("MUST", "level_ok"),), "update": "fill"}
    actions = (
        Action("arrive", at=(None,)),
        Action("note", at=(STAGE,)),
        Action("open", at=(STAGE,), guards=(("MUST", "cleared"),)),
        Action("advise", at=(STAGE,), guards=(("SHOULD", "cleared"),)),
        Action("fill", at=(STAGE,), **fill),
        Action("three", at=(STAGE,), guards=tuple(("MUST", c) for c in ("c1", "c2", "c3"))),
    )
    updates = Updates(
        {"fill": lambda state, p, t: {}},
        writes={"fill": frozenset({"level"})},
        reads={"fill": frozenset()},
    )
    return GameDeclaration(
        "coupled gate",
        actions,
        lambda action, at, p: Pos(STAGE),
        {STAGE: {"level"}},
        conditions,
        updates=updates,
        shape={"pressure": float},
        couplings=COUPLINGS,
    )


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    return {"actor": Who("keeper"), "verdict": ex.ALLOWED}


class Run:
    """One run: the emulated world, one sensor over the records, the game bound to it, the evaluator."""

    def __init__(self):
        self.decl = declaration()
        self.world = EmulatedWorld({(CASE, k): v for k, v in START.items()})
        reads = {k: k for k in ("pressure", "latched", "level")}
        sensor = Sensor("records", self.world, reads, procedure="records lookup")
        custodian = components.Custodian(identify, None)
        binding = emulated_bind(self.decl, [sensor], Actuator(self.decl, self.world), custodian)
        self.ev = Evaluator(binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({CASE: None})}

    def grow(self):
        self.world.apply(self.world.disturbance())


SHORT = {
    "not admissible": "NA",
    "not met": "NM",
    "cannot be determined": "CD",
    "malformed answer": "MA",
    "code failure": "CF",
    "not afforded": "NF",
    "not evaluated": "NE",
    "improvement rule broken": "IR",
    "malformed measure output": "MM",
}
"""The kinds in the last column: a refusal's kinds, then each warning's after ``w:``."""


def kinds(v):
    """What WP33's columns do not show: the refusals' and warnings' kinds, short, and after ``~`` the first
    four hex digits of the SHA-256 of the reasons, so two sides' reasons are compared without printing them."""
    decision = v["reply.result"].decision
    found = [SHORT.get(k, k) for _, ks, _ in getattr(decision, "refusals", ()) for k in ks]
    found += [f"w:{SHORT.get(k, k)}" for k, _ in getattr(decision, "warnings", ())]
    why = dict(getattr(decision, "reasons", {}) or {})
    digest = hashlib.sha256(json.dumps(why, sort_keys=True).encode()).hexdigest()[:4]
    return "/".join(found) + (f"~{digest}" if why else "") or None


def note(pressure):
    return ("note", {"outside": {"pressure": pressure}})


GAME = Game("coupled gate", CASE, Run, kinds)
SEQUENCES = {
    "slot": [
        ("arrive", {}),
        ("open", {}),
        note(2.0),
        ("open", {}),
        ("advise", {}),
        note(3.0),
        ("open", {}),
        note(4.0),
        ("open", {}),
        note(5.0),
        ("open", {}),
        ("advise", {}),
        note(6.0),
        ("open", {}),
        ("advise", {}),
        note(7.0),
        ("open", {}),
        note(8.0),
        ("open", {}),
        note("high"),
        ("open", {}),
        ("fill", {}),
        ("three", {}),
    ],
}
