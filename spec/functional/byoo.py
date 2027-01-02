"""byoo's abstract resolution, transcribed from the functional specification's section 4 (WP14c, D-5).

The data types and their tiers are section 4.3's, the twenty blocks section 4.2's, the 50 wires inside
the resolution section 4.3's and the six wires across resolutions, in the loops ``world`` and ``held``, section 4.4's.
A wire's spec id is its key in :data:`WIRES` or :data:`CROSS`; W-53 and W-56 to W-59, inside the resolution, are numbered after
the wires across resolutions. Two worked fillings close it:
:func:`full`, every part and coupling present, and :func:`minimal`, section 4.8's minimal game.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from types import MappingProxyType

from functional.model import (
    Binding,
    Block,
    CrossWire,
    DataType,
    Filling,
    NullFill,
    Port,
    Resolution,
    Role,
    Tier,
    Wire,
)

# Section 4.3: the data types.


class Credential(DataType):
    """A credential, kappa: its form is the authority's."""

    tier = Tier.BOUND


class Draft(DataType):
    """An action's name, a case and parameter values, as sent."""


class Move(DataType):
    """A well-formed move u."""


class Verdict(DataType):
    """Allowed, typed refusals, or not evaluated with its reason; with the warnings and the reads."""


class Actor(DataType):
    """The verified actor alpha with its claims."""


class RoleSet(DataType):
    """The actor's roles rho(alpha)."""


class Positions(DataType):
    """Every case's position sigma; on the ``status`` port, each case with an actuation sent and no receipt."""


class Observation(DataType):
    """The observation xi-hat, each value with its token, source and time."""


class Measured(DataType):
    """idx(y), when the last assessment actuated or none; and y's values where a C-K4 condition reads them."""


class Affordance(DataType):
    """The affordance of the systems of record, Aff_S(a, p)."""


class Receipts(DataType):
    """The receipts that arrive with this resolution, each naming the queued move it answers (C-B5.27)."""


class Reports(DataType):
    """The outside changes the adapters report with this observation, each a domain event kind's."""


class MeasureInputs(DataType):
    """Each metric's input values, on the belief and the as-if belief, with their tokens."""


class Measures(DataType):
    """Each measure's raw output, in the domain of cond_i: its form is the game's."""

    tier = Tier.CONCRETE


class Estimate(DataType):
    """The predicted metrics and their change, with the reads; a refusal; or none."""


class MetricVector(DataType):
    """The current metrics L(x-hat), with the reads; a refusal; or none."""


class Decision(DataType):
    """A decision d."""


class Disturbance(DataType):
    """The disturbances (w, omega) of one resolution."""


class World(DataType):
    """The domain state xi, as the systems of record hold it."""


class Held(DataType):
    """The positions, the last assessment and the resolution index (sigma, y, n), as the rig
    holds them."""


class MoveResult(DataType):
    """An adapter's move result o."""


class Result(DataType):
    """The typed result or refusal reply."""


class Events(DataType):
    """The raw events of one resolution."""


class Payloads(DataType):
    """Each triggered event with its payload and its stores: its form is the game's Log."""

    tier = Tier.CONCRETE


class Entries(DataType):
    """The persisted entries, with the append's outcome."""


TYPES = (Credential, Draft, Move, Verdict, Actor, RoleSet, Positions, Observation)
TYPES += (
    Measured,
    Affordance,
    Receipts,
    Reports,
    MeasureInputs,
    Measures,
    Estimate,
    MetricVector,
    Decision,
)
TYPES += (Disturbance, World, Held, MoveResult, Result, Events, Payloads, Entries)
"""The data types, in section 4.3's order."""

# Section 4.2: the blocks. Each port's type is fixed by its name; the last column is "disturbance",
# or "fill" (a null filling) or "drop" (a nullable block), then the owner if it has one. A line that
# starts with "    |" continues the one before.

_PORT_TYPES = {
    "credential": Credential, "draft": Draft, "move": Move, "actor": Actor,
    "roles": RoleSet, "positions": Positions, "observation": Observation, "last": Measured,
    "afforded": Affordance, "receipts": Receipts, "status": Positions, "reports": Reports, "questions": MeasureInputs, "raw": Measures, "estimate": Estimate,
    "metrics": MetricVector, "decision": Decision, "disturbance": Disturbance, "world": World,
    "held": Held, "held_after": Held, "move_result": MoveResult, "result": Result, "events": Events,
    "payloads": Payloads, "entries": Entries,
}  # fmt: skip
_PORT_TYPES |= dict.fromkeys(
    ("verdict", "after", "intake", "identity", "role", "state", "rule"), Verdict
)
_BLOCKS = """
request | BoundaryAction | bound | | credential draft | CON-12 CON-24 C-B5.6 |
disturbance input | BoundaryAction | bound | | disturbance | CON-5 CON-7 F-B23 C-B1.7 | disturbance
receipt input | BoundaryAction | bound | | receipts | C-B5.27 C-B1.14 |
intake | Policy | concrete | draft held | move verdict | CON-4 CON-9 C-B5.6 |
identify | Policy | bound | credential after | actor verdict | CON-12 CON-14 C-B4 C-B5.2 |
role assignment | Policy | concrete | actor | roles | CON-11 CON-14 C-P5.2 | fill role
observation | Policy | bound | move after held world receipts
    | positions observation last afforded reports status | CON-6 CON-8 C-B1 C-B5.16 |
role check | Policy | concrete | move roles positions | verdict
    | CON-11 CON-13 CON-14 C-K1 C-B5.8 | fill C-K1
state check | Policy | concrete | move positions observation last afforded status | verdict
    | CON-9 CON-10 C-P2 C-K2 C-B5.9 C-B5.12 |
measure inputs | Policy | concrete | move after positions observation | questions
    | CON-15 CON-16 C-K3 C-K4 | fill metric
oracle calls | Policy | bound | questions | raw | CON-15 C-B2 | fill metric
metric evaluation | Policy | concrete | raw | estimate metrics | CON-15 CON-16 C-P3.3 F-B29 | fill metric
rule check | Policy | concrete | move estimate | verdict | CON-16 C-K4.3 C-P3.5 | fill C-K4:rule
decide | Policy | abstract | move intake identity role state rule metrics | decision
    | CON-25 C-B5.11 |
actuate | Mechanism | bound | decision disturbance held world receipts | move_result world
    | CON-5 CON-10 C-B5.14 C-B1.7 |
advance | Mechanism | concrete | decision move_result held receipts | held | CON-9 CON-16 C-B5.16 |
raise events | ControlAction | concrete | decision actor roles estimate move_result held_after reports
    | events | CON-18 CON-20 C-B3 |
ledger rules | ControlAction | concrete | events positions observation | payloads
    | CON-19 CON-20 C-P4 C-K5 C-K6 | drop ledger
ledger pipeline | ControlAction | bound | payloads | entries | CON-19 C-B3 | drop ledger
reply | ControlAction | abstract | decision move_result | result | CON-8 C-B5.11 |
"""


def _never_replayed(fill: Callable) -> Callable:
    """The guard on actuate (C-B5.26); declared in ``base``, imported late because ``base`` imports this module."""
    from functional.base import never_replayed

    return never_replayed(fill)


def _block(row: str) -> Block:
    name, role, tier, ins, outs, trace, null = (c.strip() for c in row.split("|"))
    kind, owner = (null.split() + [None, None])[:2]
    return Block(
        name, Role(role), Tier(tier),
        tuple(Port(p, _PORT_TYPES[p]) for p in ins.split()),
        tuple(Port(p, _PORT_TYPES[p]) for p in outs.split()),
        tuple(trace.split()),
        nullable=kind == "drop", null_filling=kind == "fill", disturbance=kind == "disturbance",
        owner=owner, around=_never_replayed if name == "actuate" else None,
    )  # fmt: skip


BLOCKS = tuple(_block(r) for r in _BLOCKS.replace("\n    |", " |").strip().splitlines())
"""The twenty blocks, in section 4.2's order, which is also an order of the wires."""

# Sections 4.3 and 4.4: the wires, in the spec's order, from W-1.

_INSIDE = (
    ("request.credential", "identify.credential"),
    ("request.draft", "intake.draft"),
    ("intake.verdict", "identify.after"),
    ("intake.verdict", "decide.intake"),
    ("intake.move", "observation.move"),
    ("intake.move", "role check.move"),
    ("intake.move", "state check.move"),
    ("intake.move", "measure inputs.move"),
    ("intake.move", "rule check.move"),
    ("intake.move", "decide.move"),
    ("identify.actor", "role assignment.actor"),
    ("identify.actor", "raise events.actor"),
    ("identify.verdict", "observation.after"),
    ("identify.verdict", "decide.identity"),
    ("role assignment.roles", "role check.roles"),
    ("role assignment.roles", "raise events.roles"),
    ("observation.positions", "role check.positions", "C-K1"),
    ("observation.positions", "state check.positions"),
    ("observation.observation", "state check.observation", "C-K2"),
    ("observation.last", "state check.last", "C-K4:condition"),
    ("observation.afforded", "state check.afforded"),
    ("role check.verdict", "decide.role"),
    ("state check.verdict", "decide.state"),
    ("state check.verdict", "measure inputs.after"),
    ("observation.positions", "measure inputs.positions", "C-K4:binding"),
    ("observation.observation", "measure inputs.observation", "C-K3"),
    ("measure inputs.questions", "oracle calls.questions"),
    ("oracle calls.raw", "metric evaluation.raw"),
    ("metric evaluation.estimate", "rule check.estimate", "C-K4:rule"),
    ("metric evaluation.metrics", "decide.metrics"),
    ("metric evaluation.estimate", "raise events.estimate"),
    ("rule check.verdict", "decide.rule"),
    ("decide.decision", "actuate.decision"),
    ("decide.decision", "advance.decision"),
    ("decide.decision", "raise events.decision"),
    ("decide.decision", "reply.decision"),
    ("disturbance input.disturbance", "actuate.disturbance"),
    ("actuate.move_result", "advance.move_result"),
    ("actuate.move_result", "raise events.move_result"),
    ("actuate.move_result", "reply.move_result"),
    ("advance.held", "raise events.held_after"),
)
_RECORD = (
    ("raise events.events", "ledger rules.events"),
    ("observation.positions", "ledger rules.positions", "C-K5"),
    ("observation.observation", "ledger rules.observation", "C-K6"),
    ("ledger rules.payloads", "ledger pipeline.payloads"),
)
_LATE = (("observation.reports", "raise events.reports"),)
"""The wires inside the resolution added after the wires across resolutions were numbered, from W-53."""
_RECEIPT = (
    ("receipt input.receipts", "observation.receipts"),
    ("receipt input.receipts", "actuate.receipts"),
    ("receipt input.receipts", "advance.receipts"),
    ("observation.status", "state check.status"),
)
"""The wires inside the resolution added for the late receipt (C-B5.27), from W-56."""
_CROSS = (
    ("world", "actuate.world", "observation.world"),
    ("world", "actuate.world", "actuate.world"),
    ("held", "advance.held", "intake.held"),
    ("held", "advance.held", "observation.held"),
    ("held", "advance.held", "actuate.held"),
    ("held", "advance.held", "advance.held"),
)
_BY_NAME = {b.name: b for b in BLOCKS}


def _end(text: str) -> tuple[Block, str]:
    block, port = text.rsplit(".", 1)
    return _BY_NAME[block], port


COUPLINGS = MappingProxyType(
    {
        "C-K1": ("role", "process"),
        "C-K2": ("process", "domain"),
        "C-K3": ("domain", "metric"),
        "C-K4": ("process", "metric"),
        "C-K5": ("process", "ledger"),
        "C-K6": ("domain", "ledger"),
    }
)
"""The six couplings, each with the two parts it joins (section 2.2)."""

WIRES: Mapping[str, Wire] = MappingProxyType(
    {
        f"W-{i}": Wire(*_end(src), *_end(tgt), coupling=(*rest, None)[0])
        for start, wires in ((1, _INSIDE), (43, _RECORD), (53, _LATE), (56, _RECEIPT))
        for i, (src, tgt, *rest) in enumerate(wires, start=start)
    }
)
"""The 50 wires inside the resolution, by spec id: W-1 to W-41, W-43 to W-46, W-53 and W-56 to W-59."""

CROSS: Mapping[str, CrossWire] = MappingProxyType(
    {
        f"W-{i}": CrossWire(*_end(src), *_end(tgt), name=name)
        for i, (name, src, tgt) in enumerate(_CROSS, start=47)
    }
)
"""The six wires across resolutions, by spec id, each named by its loop."""

RESOLUTION = Resolution(
    "byoo", BLOCKS, tuple(WIRES.values()), tuple(CROSS.values()), {"world", "held"}, COUPLINGS
)
"""byoo's abstract resolution: one state update."""

EXPECTED_WARNINGS = ("SC-007",)
"""The gds-core warnings the resolution and its reductions raise: SC-007, no state variables declared."""

# The worked fillings.

_GAME = {
    "intake": "A, P_a",
    "role assignment": "mu",
    "role check": "Gamma",
    "state check": "Aff_P, C, guard, Pl, cov; K_phi, Sc, Wr",
    "measure inputs": "beta_i",
    "metric evaluation": "cond_i, epsilon",
    "rule check": "rule, nu",
    "advance": "tau_a",
    "raise events": "E_P, E_D",
    "ledger rules": "N_B, Log; N_P; N_D",
}
_DEPLOYMENT = {
    "request": "the agent",
    "disturbance input": "the world and the systems of record",
    "receipt input": "the actuators",
    "identify": "the authority",
    "observation": "the adapters",
    "oracle calls": "the measures",
    "actuate": "the systems of record",
    "ledger pipeline": "the stores",
}


def full() -> Binding:
    """A game with every part and coupling present.

    Returns
    -------
    Binding
        Its binding, whose reduced resolution is the whole resolution.
    """
    return Binding(Filling(RESOLUTION, "full", _GAME), "full rig", _DEPLOYMENT)


def minimal(null_couplings: Collection[str] = ()) -> Binding:
    """Section 4.8's minimal game: the domain, the process and C-K2, every other part null.

    Parameters
    ----------
    null_couplings
        Couplings null beyond those that touch the null parts, which leave only C-K2: ``("C-K2",)``
        gives the positions-only variant.

    Returns
    -------
    Binding
        Its binding, with the role, metric and ledger parts null-filled or dropped.
    """
    fills = {**_GAME, "role assignment": NullFill("{none}"), "role check": NullFill("allowed")}
    fills |= {"measure inputs": NullFill("no question"), "metric evaluation": NullFill("none")}
    fills |= {"rule check": NullFill("allowed"), "ledger rules": None}
    binds = {**_DEPLOYMENT, "oracle calls": NullFill("the empty family"), "ledger pipeline": None}
    filling = Filling(RESOLUTION, "minimal", fills, ("role", "metric", "ledger"), null_couplings)
    return Binding(filling, "minimal rig", binds)
