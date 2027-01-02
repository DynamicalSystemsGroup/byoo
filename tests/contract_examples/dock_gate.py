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
receipt, and :class:`Slow` writes and holds each receipt for the rig to deliver with a later resolution. Two guards
for entry: :func:`berth_free` reads the positions alone, :func:`berth_clear` reads the status of an actuation
sent and not answered as well (``gate(reads_status=True)``). The game declares a ledger rule that records an unmatched
receipt (C-K5): a receipt for no queued move is raised, and the game says it is logged.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from functional import base as ex
from functional.base import ALLOWED, HeldState, MoveResult, Pos, Who
from logical import components
from logical.declarations import Action, Condition, GameDeclaration, LogRule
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


def berth_clear(x: ex.Belief) -> bool | None:
    """No other badge is inside, and none has an entry sent and not answered (its status is unknown)."""
    return berth_free(x) and ex.UNKNOWN not in {s for c, s in x.actuation.items() if c != x.case}


K_PHI["berth_clear"] = frozenset()
GUARDS = {"enter": (("MUST", berth_free),), "leave": (("MUST", confirmed_by_records),)}


def gate(reads_status: bool = False) -> GameDeclaration:
    """The game's declarations: two actions, two conditions and the ledger rule for an unmatched receipt.

    ``reads_status`` makes the entry's guard :func:`berth_clear`, which reads the status as the position is read.
    """
    guards = {**GUARDS, "enter": (("MUST", berth_clear),)} if reads_status else GUARDS
    conditions = tuple(
        Condition(f.__name__, f, K_PHI[f.__name__]) for g in guards.values() for _, f in g
    )
    enter = guards["enter"][0][1].__name__
    actions = (
        Action("enter", at=(None,), wr=frozenset({"confirmed"}), guards=(("MUST", enter),)),
        Action("leave", at=("inside",), guards=(("MUST", "confirmed_by_records"),)),
    )
    ledger = (LogRule(ex.UNMATCHED, "dock log", fields=("receipt",)),)
    return GameDeclaration("dock gate", actions, tau, SCOPE, conditions, ledger=ledger)


def identify(i: Mapping) -> dict:
    """The authority: a credential is verified if the guard holds it."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    return {
        "actor": who,
        "verdict": ALLOWED if who else ex.refused([("credential not verified", "credential")]),
    }


@dataclass
class Log:
    """The dock log in memory: each entry, by store name, each case's entries linked (C-B3.8)."""

    stores: dict[str, list[ex.Entry]] = field(default_factory=dict)
    heads: dict[str | None, str] = field(default_factory=dict)

    def pipeline(self, i: Mapping) -> dict:
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload, predecessor=self.heads.get(e.case)))
            self.heads[e.case] = z.env.hash
            for name in stores:
                self.stores.setdefault(name, []).append(z)
        return {"entries": tuple(out)}


def custodian(log: Log | None = None) -> components.Custodian:
    """The custodian's components: the authority and the dock log's pipeline (a fresh log unless one is given)."""
    return components.Custodian(identify, (log or Log()).pipeline)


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

    ``says`` is what the adapter reports in the receipt's place: a queued move, or none, nothing at all.
    ``attempts`` holds one entry per write it made: a list, which :func:`logical.binding.bind`'s copy of the actuator shares.
    """

    def __init__(self, *args: object, says: MoveResult | None = None, **kw: object) -> None:
        super().__init__(*args, **kw)
        self.attempts, self.says = [], says

    def actuate(self, i: Mapping[str, object]) -> dict:
        out = super().actuate(i)
        if out["move_result"] is not None and out["move_result"].kind == "applied":
            self.attempts.append(out["move_result"])
            out["move_result"] = self.says
        return out


class Slow(Actuator):
    """The kit's actuator, but each receipt is held back after the write.

    At the write's resolution it answers a queued move; the receipt waits in ``due`` until the rig calls
    :meth:`deliver`, which hands it over to give a later resolution, named by the move's key (C-B5.27), and moves it
    to ``arrived``. :class:`Lossy` never delivers one.
    """

    def __init__(self, *args: object, **kw: object) -> None:
        super().__init__(*args, **kw)
        # lists, changed in place: bind's copy of the actuator shares them
        self.due: list[MoveResult] = []
        self.arrived: list[MoveResult] = []
        self.owed: list[ex.Receipt] = []

    def actuate(self, i: Mapping[str, object]) -> dict:
        out = super().actuate(i)
        if out["move_result"] is not None and out["move_result"].kind == "applied":
            move = i["decision"].move
            self.owed.append(ex.Receipt(move.case, ex.key_of(move, i["held"].n), "done"))
            self.due.append(out["move_result"])
            out["move_result"] = MoveResult("queued")
        return out

    def deliver(self) -> tuple[ex.Receipt, ...]:
        """The receipts that have come in since the last call, to give the next resolution."""
        self.arrived[:], got = self.due, tuple(self.owed)
        self.due.clear(), self.owed.clear()
        return got


def start() -> dict:
    """The state before any badge has entered: each case held with no position."""
    return {"held": HeldState(dict.fromkeys(BADGES))}
