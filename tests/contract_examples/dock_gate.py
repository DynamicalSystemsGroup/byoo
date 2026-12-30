"""The dock gate: a gate, badges and an outside system of record that confirms each opening.

A synthetic game, a bare one (a world model and rules only). A badge is a case. It enters while no other badge is
inside (mutual exclusion: one vehicle at the berth) and leaves once the system of record has confirmed its entry.
The system of record is outside the game: the entry's write, ``confirmed``, is a value it supplies, and the
game reads it back through a sensor whose name is the reading's source.

========== =============================================== ==============================================
Variable   Is                                              Comes from
========== =============================================== ==============================================
confirmed  the system of record's confirmation of an entry the entering action's write, supplied by it
========== =============================================== ==============================================

Two actuators belong to this module alone, for the late and the lost receipt: :class:`Lossy` writes and then drops its
receipt, and :class:`Slow` gives each receipt a resolution after the write.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import ALLOWED, HeldState, MoveResult, Pos, Who
from logical import components
from logical.declarations import Action, Condition, GameDeclaration
from support.world import Actuator, EmulatedWorld, Sensor

RECORDS = "dock records"
"""The source the game trusts to confirm an entry: the system of record's name."""
BADGES = ("b1", "b2")
TOKENS = {"tok-guard": Who("guard")}
SCOPE = {"inside": {"confirmed"}, "gone": set()}
"""The write scope of each stage: the entry confirms, the exit writes nothing."""
K_PHI = {"berth_free": frozenset(), "confirmed_by_records": frozenset({"confirmed"})}
"""The variables each condition reads (C-K2)."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: enter puts the badge inside, leave closes it."""
    return Pos("inside") if action == "enter" else Pos("gone", status="closed")


def berth_free(x: ex.Belief) -> bool | None:
    """No other badge is inside."""
    return not any(p and p.stage == "inside" for c, p in x.positions.items() if c != x.case)


def confirmed_by_records(x: ex.Belief) -> bool | None:
    """The badge's entry is confirmed, and the reading names the system of record as its source."""
    r = x.observation.get((x.case, "confirmed"))
    return None if r is None else r.value is True and r.source == RECORDS


GUARDS = {"enter": (("MUST", berth_free),), "leave": (("MUST", confirmed_by_records),)}


def gate() -> GameDeclaration:
    """The game's declarations: two actions, two conditions, no slot beyond the required two."""
    conditions = tuple(
        Condition(f.__name__, f, K_PHI[f.__name__]) for g in GUARDS.values() for _, f in g
    )
    actions = (
        Action("enter", at=(None,), wr=frozenset({"confirmed"}), guards=(("MUST", "berth_free"),)),
        Action("leave", at=("inside",), guards=(("MUST", "confirmed_by_records"),)),
    )
    return GameDeclaration("dock gate", actions, tau, SCOPE, conditions)


def identify(i: Mapping) -> dict:
    """The authority: a credential is verified if the guard holds it."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    return {
        "actor": who,
        "verdict": ALLOWED if who else ex.refused([("not verified", "credential")]),
    }


def custodian() -> components.Custodian:
    """The custodian's components: the authority, no persisting hookup."""
    return components.Custodian(identify, None)


def world(confirmed: bool = False) -> EmulatedWorld:
    """The system of record's world: each badge's confirmation, still and exact."""
    return EmulatedWorld({(b, "confirmed"): confirmed for b in BADGES})


def confirms(world: EmulatedWorld, case: str, action: str, params: Mapping) -> dict:
    """What the system of record supplies for an entry: its confirmation."""
    return {"confirmed": True}


def actuator(world: EmulatedWorld) -> Actuator:
    """The kit's actuator, the system of record supplying the confirmation."""
    return Actuator(gate(), world, supply=confirms)


def records(world: EmulatedWorld, name: str = RECORDS) -> Sensor:
    """A sensor of the confirmations, under ``name`` as its source."""
    return Sensor(name, world, {"confirmed": "confirmed"}, procedure="emulated read")


class Lossy(Actuator):
    """The kit's actuator, but its receipt is dropped: the write lands and the move result is ``says``.

    ``says`` is what the adapter reports in the receipt's place: ``cannot be determined``, or none, nothing at all.
    ``attempts`` holds one entry per write it made: a list, which :func:`logical.binding.bind`'s copy of the actuator shares.
    """

    def __init__(self, *args: object, says: MoveResult | None = None, **kw: object) -> None:
        super().__init__(*args, **kw)
        self.attempts, self.says = [], says

    def actuate(self, i: Mapping[str, object]) -> dict:
        out = super().actuate(i)
        if out["move_result"] is not None and out["move_result"].kind == "actuated":
            self.attempts.append(out["move_result"])
            out["move_result"] = self.says
        return out


class Slow(Actuator):
    """The kit's actuator, but each receipt comes a resolution after the write.

    At the write's resolution it answers ``cannot be determined``; the receipt waits in ``due`` and is ``arrived`` at the
    next resolution, whatever that resolution asks. Where the receipt goes then is the contract's, not the actuator's.
    """

    def __init__(self, *args: object, **kw: object) -> None:
        super().__init__(*args, **kw)
        self.due: list[MoveResult] = []
        self.arrived: list[MoveResult] = []

    def actuate(self, i: Mapping[str, object]) -> dict:
        self.arrived[:] = (
            self.due
        )  # lists, changed in place: bind's copy of the actuator shares them
        self.due.clear()
        out = super().actuate(i)
        if out["move_result"] is not None and out["move_result"].kind == "actuated":
            self.due.append(out["move_result"])
            out["move_result"] = MoveResult("cannot be determined")
        return out


def start() -> dict:
    """The state before any badge has entered: each case held with no position."""
    return {"held": HeldState(dict.fromkeys(BADGES))}
