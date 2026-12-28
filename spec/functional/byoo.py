"""byoo's abstract step, transcribed from the functional specification's section 4 (WP14c, D-5).

The data types and their tiers are section 4.3's, the twenty blocks section 4.2's, the 47 wires inside
the step section 4.3's and the six cross-step wires, in the loops ``world`` and ``held``, section 4.4's.
A wire's spec id is its key in :data:`WIRES` or :data:`CROSS`; W-53, inside the step, is numbered after
the cross-step wires. Two worked fillings close it:
:func:`full`, every part and coupling present, and :func:`minimal`, section 4.8's minimal class.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import replace
from types import MappingProxyType

from functional.model import (
    Binding,
    Block,
    CrossWire,
    DataType,
    Filling,
    NullFill,
    Port,
    Role,
    Step,
    Tier,
    Wire,
)

# Section 4.3: the data types.


class Credential(DataType):
    """A credential, kappa: its form is the authority's."""

    tier = Tier.BOUND


class Draft(DataType):
    """An action's name, a case and parameter values, as sent."""


class Proposal(DataType):
    """A well-formed proposal u."""


class Verdict(DataType):
    """Permit, typed refusals, or not evaluated with its reason; with the warnings and the reads."""


class Actor(DataType):
    """The verified actor alpha with its claims."""


class RoleSet(DataType):
    """The actor's roles rho(alpha)."""


class Positions(DataType):
    """Every case's position sigma."""


class Observation(DataType):
    """The observation xi-hat, each value with its token, source and time."""


class Measured(DataType):
    """idx(y), when the last measurement landed or none; and y's values where a C-K4 condition reads them."""


class Affordance(DataType):
    """The system affordance Aff_S(a, p)."""


class Reports(DataType):
    """The outside changes the adapters report with this observation, each a domain event kind's."""


class OracleInputs(DataType):
    """Each loss's input values, on the belief and the as-if belief, with their tokens."""


class RawLosses(DataType):
    """Each oracle's raw output, in the domain of cond_i: its form is the class's."""

    tier = Tier.CONCRETE


class Estimate(DataType):
    """The predicted losses and their change, with the reads; a refusal; or none."""


class Losses(DataType):
    """The current losses L(x-hat), with the reads; a refusal; or none."""


class Decision(DataType):
    """A decision d."""


class Disturbance(DataType):
    """The disturbances (w, omega) of one step."""


class World(DataType):
    """The domain state xi, as the systems hold it."""


class Held(DataType):
    """The positions, the last measurement and the step index (sigma, y, n), as the instance
    holds them."""


class Answer(DataType):
    """An adapter's answer o."""


class Result(DataType):
    """The typed result or refusal reply."""


class Events(DataType):
    """The raw events of one step."""


class Payloads(DataType):
    """Each triggered event with its payload and its stores: its form is the class's Log."""

    tier = Tier.CONCRETE


class Entries(DataType):
    """The persisted entries, with the append's outcome."""


TYPES = (Credential, Draft, Proposal, Verdict, Actor, RoleSet, Positions, Observation)
TYPES += (Measured, Affordance, Reports, OracleInputs, RawLosses, Estimate, Losses, Decision)
TYPES += (Disturbance, World, Held, Answer, Result, Events, Payloads, Entries)
"""The data types, in section 4.3's order."""

# Section 4.2: the blocks. Each port's type is fixed by its name; the last column is "disturbance",
# or "fill" (a null filling) or "drop" (a nullable block), then the owner if it has one. A line that
# starts with "    |" continues the one before.

_PORT_TYPES = {
    "credential": Credential, "draft": Draft, "proposal": Proposal, "actor": Actor,
    "roles": RoleSet, "positions": Positions, "observation": Observation, "last": Measured,
    "afforded": Affordance, "reports": Reports, "queries": OracleInputs, "raw": RawLosses, "estimate": Estimate,
    "losses": Losses, "decision": Decision, "disturbance": Disturbance, "world": World,
    "held": Held, "held_after": Held, "answer": Answer, "result": Result, "events": Events,
    "payloads": Payloads, "entries": Entries,
}  # fmt: skip
_PORT_TYPES |= dict.fromkeys(
    ("verdict", "after", "intake", "identity", "role", "state", "rule"), Verdict
)
_BLOCKS = """
request | BoundaryAction | bound | | credential draft | CON-12 CON-24 C-B5.6 |
disturbance input | BoundaryAction | bound | | disturbance | CON-5 CON-7 F-B23 C-B1.7 | disturbance
intake | Policy | concrete | draft held | proposal verdict | CON-4 CON-9 C-B5.6 |
identify | Policy | bound | credential after | actor verdict | CON-12 CON-14 C-B4 C-B5.2 |
role assignment | Policy | concrete | actor | roles | CON-11 CON-14 C-P5.2 | fill role
observe | Policy | bound | proposal after held world
    | positions observation last afforded reports | CON-6 CON-8 C-B1 C-B5.16 |
role check | Policy | concrete | proposal roles positions | verdict
    | CON-11 CON-13 CON-14 C-K1 C-B5.8 | fill C-K1
state check | Policy | concrete | proposal positions observation last afforded | verdict
    | CON-9 CON-10 C-P2 C-K2 C-B5.9 C-B5.12 |
loss inputs | Policy | concrete | proposal after positions observation | queries
    | CON-15 CON-16 C-K3 C-K4 | fill metric
oracle calls | Policy | bound | queries | raw | CON-15 C-B2 | fill metric
loss evaluation | Policy | concrete | raw | estimate losses | CON-15 CON-16 C-P3.3 F-B29 | fill metric
rule check | Policy | concrete | proposal estimate | verdict | CON-16 C-K4.3 C-P3.5 | fill C-K4:rule
decide | Policy | abstract | proposal intake identity role state rule losses | decision
    | CON-25 C-B5.11 |
land | Mechanism | bound | decision disturbance held world | answer world
    | CON-5 CON-10 C-B5.14 C-B1.7 |
advance | Mechanism | concrete | decision answer held | held | CON-9 CON-16 C-B5.16 |
raise events | ControlAction | concrete | decision actor roles estimate answer held_after reports
    | events | CON-18 CON-20 C-B3 |
verbose persistence | ControlAction | bound | events | entries | CON-21 | drop
logging rules | ControlAction | concrete | events positions observation | payloads
    | CON-19 CON-20 C-P4 C-K5 C-K6 | drop logging
logging pipeline | ControlAction | bound | payloads | entries | CON-19 C-B3 | drop logging
reply | ControlAction | abstract | decision answer | result | CON-8 C-B5.11 |
"""


def _block(row: str) -> Block:
    name, role, tier, ins, outs, trace, null = (c.strip() for c in row.split("|"))
    kind, owner = (null.split() + [None, None])[:2]
    return Block(
        name, Role(role), Tier(tier),
        tuple(Port(p, _PORT_TYPES[p]) for p in ins.split()),
        tuple(Port(p, _PORT_TYPES[p]) for p in outs.split()),
        tuple(trace.split()),
        nullable=kind == "drop", null_filling=kind == "fill", disturbance=kind == "disturbance",
        owner=owner,
    )  # fmt: skip


BLOCKS = tuple(_block(r) for r in _BLOCKS.replace("\n    |", " |").strip().splitlines())
"""The twenty blocks, in section 4.2's order, which is also an order of the wires."""

# Sections 4.3 and 4.4: the wires, in the spec's order, from W-1.

_INSIDE = (
    ("request.credential", "identify.credential"),
    ("request.draft", "intake.draft"),
    ("intake.verdict", "identify.after"),
    ("intake.verdict", "decide.intake"),
    ("intake.proposal", "observe.proposal"),
    ("intake.proposal", "role check.proposal"),
    ("intake.proposal", "state check.proposal"),
    ("intake.proposal", "loss inputs.proposal"),
    ("intake.proposal", "rule check.proposal"),
    ("intake.proposal", "decide.proposal"),
    ("identify.actor", "role assignment.actor"),
    ("identify.actor", "raise events.actor"),
    ("identify.verdict", "observe.after"),
    ("identify.verdict", "decide.identity"),
    ("role assignment.roles", "role check.roles"),
    ("role assignment.roles", "raise events.roles"),
    ("observe.positions", "role check.positions", "C-K1"),
    ("observe.positions", "state check.positions"),
    ("observe.observation", "state check.observation", "C-K2"),
    ("observe.last", "state check.last", "C-K4:condition"),
    ("observe.afforded", "state check.afforded"),
    ("role check.verdict", "decide.role"),
    ("state check.verdict", "decide.state"),
    ("state check.verdict", "loss inputs.after"),
    ("observe.positions", "loss inputs.positions", "C-K4:binding"),
    ("observe.observation", "loss inputs.observation", "C-K3"),
    ("loss inputs.queries", "oracle calls.queries"),
    ("oracle calls.raw", "loss evaluation.raw"),
    ("loss evaluation.estimate", "rule check.estimate", "C-K4:rule"),
    ("loss evaluation.losses", "decide.losses"),
    ("loss evaluation.estimate", "raise events.estimate"),
    ("rule check.verdict", "decide.rule"),
    ("decide.decision", "land.decision"),
    ("decide.decision", "advance.decision"),
    ("decide.decision", "raise events.decision"),
    ("decide.decision", "reply.decision"),
    ("disturbance input.disturbance", "land.disturbance"),
    ("land.answer", "advance.answer"),
    ("land.answer", "raise events.answer"),
    ("land.answer", "reply.answer"),
    ("advance.held", "raise events.held_after"),
    ("raise events.events", "verbose persistence.events"),
    ("raise events.events", "logging rules.events"),
    ("observe.positions", "logging rules.positions", "C-K5"),
    ("observe.observation", "logging rules.observation", "C-K6"),
    ("logging rules.payloads", "logging pipeline.payloads"),
)
_LATE = (("observe.reports", "raise events.reports"),)
"""The wires inside the step added after the cross-step wires were numbered, from W-53."""
_CROSS = (
    ("world", "land.world", "observe.world"),
    ("world", "land.world", "land.world"),
    ("held", "advance.held", "intake.held"),
    ("held", "advance.held", "observe.held"),
    ("held", "advance.held", "land.held"),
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
        "C-K5": ("process", "logging"),
        "C-K6": ("domain", "logging"),
    }
)
"""The six couplings, each with the two parts it joins (section 2.2)."""

WIRES: Mapping[str, Wire] = MappingProxyType(
    {
        f"W-{i}": Wire(*_end(src), *_end(tgt), coupling=(*rest, None)[0])
        for start, wires in ((1, _INSIDE), (53, _LATE))
        for i, (src, tgt, *rest) in enumerate(wires, start=start)
    }
)
"""The 47 wires inside the step, by spec id: W-1 to W-46 and W-53."""

CROSS: Mapping[str, CrossWire] = MappingProxyType(
    {
        f"W-{i}": CrossWire(*_end(src), *_end(tgt), name=name)
        for i, (name, src, tgt) in enumerate(_CROSS, start=47)
    }
)
"""The six cross-step wires, by spec id, each named by its loop."""

STEP = Step(
    "byoo", BLOCKS, tuple(WIRES.values()), tuple(CROSS.values()), {"world", "held"}, COUPLINGS
)
"""byoo's abstract step: one state update."""

EXPECTED_WARNINGS = ("SC-007",)
"""The gds-core warnings the step and its reductions raise: SC-007, no state variables declared."""

# The worked fillings.

_CLASS = {
    "intake": "A, P_a",
    "role assignment": "mu",
    "role check": "Gamma",
    "state check": "Aff_P, C, guard, Pl, cov; K_phi, Sc, Wr",
    "loss inputs": "beta_i",
    "loss evaluation": "cond_i, epsilon",
    "rule check": "rule, nu",
    "advance": "tau_a",
    "raise events": "E_P, E_D",
    "logging rules": "N_B, Log; N_P; N_D",
}
_INSTANCE = {
    "request": "the agent",
    "disturbance input": "the world and the systems",
    "identify": "the authority",
    "observe": "the adapters",
    "oracle calls": "the oracles",
    "land": "the systems",
    "verbose persistence": "S_chi",
    "logging pipeline": "the stores",
}


def full() -> Binding:
    """A class with every part and coupling present, and an instance that binds the persisting hookup.

    Returns
    -------
    Binding
        Its binding, whose reduced step is the whole step.
    """
    return Binding(Filling(STEP, "full", _CLASS), "full instance", _INSTANCE)


def with_persisting_hookup[B: Binding](binding: B, hookup: Callable | None) -> B:
    """The binding with its persisting hookup bound to ``hookup``, or unbound when ``hookup`` is None.

    ``verbose persistence`` is a droppable block whose binding is optional: while no persisting hookup is
    bound, the block and its wire W-42 leave the reduced step. Nothing else of the binding changes.

    Parameters
    ----------
    binding
        A binding of a class's filling (a logical board's too).
    hookup
        The persisting hookup, or None for none bound.

    Returns
    -------
    Binding
        A copy of the same kind, with the one entry of ``verbose persistence`` set.
    """
    return replace(binding, binds={**binding.binds, "verbose persistence": hookup})


def minimal(null_couplings: Collection[str] = ()) -> Binding:
    """Section 4.8's minimal class: the domain, the process and C-K2, every other part null.

    Its instance binds the persisting hookup; :func:`with_persisting_hookup` leaves it unbound.

    Parameters
    ----------
    null_couplings
        Couplings null beyond those that touch the null parts, which leave only C-K2: ``("C-K2",)``
        gives the positions-only variant.

    Returns
    -------
    Binding
        Its binding, with the role, metric and logging parts null-filled or dropped.
    """
    fills = {**_CLASS, "role assignment": NullFill("{none}"), "role check": NullFill("permit")}
    fills |= {"loss inputs": NullFill("no query"), "loss evaluation": NullFill("none")}
    fills |= {"rule check": NullFill("permit"), "logging rules": None}
    binds = {**_INSTANCE, "oracle calls": NullFill("the empty family"), "logging pipeline": None}
    filling = Filling(STEP, "minimal", fills, ("role", "metric", "logging"), null_couplings)
    return Binding(filling, "minimal instance", binds)
