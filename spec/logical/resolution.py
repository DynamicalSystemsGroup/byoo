"""The FA-1 resolution: the functional resolution with read, write and execute (WP14d, FA-1, R-4).

It is built from :mod:`functional.byoo` without editing it. The twenty blocks keep their names and tiers.
FA-1 adds no block. It adds the types :class:`Processed` and :class:`Listing`, widens three types by subtype
(:class:`OracleInputs`, :class:`OracleOutput`, :class:`ReplyResult`, swapped on the ports that carried the
functional types), and adds the wires W-54 and W-55. W-25 and W-26 lose their coupling: with an execute they
exist even where C-K3 and C-K4's binding are null. CL-5 joins ``listing evaluation``, a block of the closed loop
and not of the resolution, to ``reply``: it is a :class:`~functional.influence.Link` (:data:`LINKS`), as CL-3 and CL-4
are, and ``reply.listing`` is the resolution's one input fed from outside it (:data:`LOOP_FED`, FR-48's third case).

FA-1's "listing's rows widened" has no separate type: the rows are covered by :class:`Listing`. Section 5.3's
tables gain N-15's port ``processed`` (:data:`NODES`) and three arc templates (:data:`ARCS`, 61 to 63).
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import replace
from types import MappingProxyType

from functional import byoo, influence
from functional.model import (
    Binding,
    Block,
    CrossWire,
    DataType,
    Filling,
    NullFill,
    Port,
    Resolution,
    UnfedInputError,
    Wire,
)

# The new types.


class Processed(DataType):
    """An interpreted result, a ruling, or none (FA-1): the oracle pattern's output."""


class Listing(DataType):
    """One actor's listing, its rows carrying the values of the relevant information (FA-1)."""


class OracleInputs(byoo.MeasureInputs):
    """The pattern's generic input to the process hook, with the scoped context (widens MeasureInputs)."""


class OracleOutput(byoo.Measures):
    """The process hook's raw output with the scoped context, concrete (widens Measures)."""


class ReplyResult(byoo.Result):
    """The decision with the move result and, on a permissible decision, the listing or `processed`, filtered (widens Result)."""


NEW_TYPES = (Processed, Listing, OracleInputs, OracleOutput, ReplyResult)
"""The types FA-1 adds, the widened ones last."""

WIDENED = {
    byoo.MeasureInputs: OracleInputs,
    byoo.Measures: OracleOutput,
    byoo.Result: ReplyResult,
}
"""Each widened functional type and the subtype that replaces it on the ports."""

TYPES = tuple(WIDENED.get(t, t) for t in byoo.TYPES) + (Processed, Listing)
"""The types of the resolution's ports: the functional ones with the widened swapped in, then the two new."""

# The blocks: the same twenty, by name, with FA-1's ports.

_ADDED = {
    "metric evaluation": ((), (Port("processed", Processed),)),
    "raise events": ((Port("processed", Processed),), ()),
    "reply": ((Port("processed", Processed), Port("listing", Listing)), ()),
}


def _widen(ports: tuple[Port, ...]) -> tuple[Port, ...]:
    return tuple(Port(p.name, WIDENED.get(p.type, p.type)) for p in ports)


def _rebuilt(b: Block) -> Block:
    more_in, more_out = _ADDED.get(b.name, ((), ()))
    return replace(b, inputs=_widen(b.inputs) + more_in, outputs=_widen(b.outputs) + more_out)


BLOCKS = tuple(_rebuilt(b) for b in byoo.BLOCKS)
"""The twenty blocks, those of :data:`functional.byoo.BLOCKS` by name, in order, with FA-1's ports."""

_BY_NAME = {b.name: b for b in BLOCKS}


def _end(text: str) -> tuple[Block, str]:
    block, port = text.rsplit(".", 1)
    return _BY_NAME[block], port


def _carry(w: Wire, coupling: str | None) -> Wire:
    src, tgt = _BY_NAME[w.source.name], _BY_NAME[w.target.name]
    return Wire(src, w.source_port, tgt, w.target_port, coupling=coupling)


EXECUTE_WIRES = ("W-25", "W-26")
"""The wires present with an execute even where C-K4's binding and C-K3 are null (FA-1, F-4)."""

WIRES = MappingProxyType(
    {k: _carry(w, None if k in EXECUTE_WIRES else w.coupling) for k, w in byoo.WIRES.items()}
    | {
        "W-54": Wire(*_end("metric evaluation.processed"), *_end("reply.processed")),
        "W-55": Wire(*_end("metric evaluation.processed"), *_end("raise events.processed")),
    }
)
"""The wires inside the resolution by spec id: the functional ones, W-25 and W-26 uncoupled, and W-54 and W-55."""

CROSS = MappingProxyType(
    {
        k: CrossWire(
            _BY_NAME[w.source.name],
            w.source_port,
            _BY_NAME[w.target.name],
            w.target_port,
            name=w.name,
        )
        for k, w in byoo.CROSS.items()
    }
)
"""The six wires across resolutions, rebuilt on the new blocks."""

RESOLUTION = Resolution(
    "byoo with execute",
    BLOCKS,
    tuple(WIRES.values()),
    tuple(CROSS.values()),
    byoo.RESOLUTION.declared,
    byoo.COUPLINGS,
)
"""The FA-1 resolution: byoo's resolution with an execute declared, which is the whole of FA-1's amendment."""

# CL-5 and the loop.

CL5 = influence.Link("listing evaluation", "listing", "reply", "listing", "Listing", influence.SAME)
"""CL-5: the listing, at the same index, from listing evaluation to reply (FA-1, I-4, I-5)."""

LINKS = MappingProxyType(
    {
        **influence.WIRING,
        "W-54": influence.Link("metric evaluation", "processed", "reply", "processed", "Processed"),
        "W-55": influence.Link(
            "metric evaluation", "processed", "raise events", "processed", "Processed"
        ),
        "CL-5": CL5,
    }
)
"""The closed-loop DAG's wires (:data:`functional.influence.WIRING`) with W-54, W-55 and CL-5."""

NODES = MappingProxyType(
    {
        **influence.NODES,
        "N-15": replace(
            influence.NODES["N-15"], ports=(*influence.NODES["N-15"].ports, "processed")
        ),
    }
)
"""Section 5.1's nodes with N-15 widened by the port ``processed`` (FA-1, 5.3, flagged F-5)."""

_A = influence.Path
ARCS = (
    *(
        replace(a, paths=(*a.paths, _A(("W-55",))))
        if (a.source, a.target) == ("N-15", "N-22")
        else a
        for a in influence.ARCS
    ),
    influence.Arc("N-15", "N-26", (_A(("W-54",)),)),
    influence.Arc("N-5", "N-26", (_A(("CL-5",)),)),
)
"""The 63 arc templates: section 5.3's 61, W-55 a path of N-15 to N-22, and N-15 to N-26 (W-54), N-5 to N-26 (CL-5)."""

LOOP_FED: Collection[tuple[str, str]] = frozenset({("reply", "listing")})
"""The input ports the resolution alone leaves unfed because the closed loop feeds them (CL-5): FR-48's third case."""

# The worked fillings.


# LoopBinding overrides reduce for FR-48's third case: an input fed only from the closed loop (CL-5) is not an error.
# The body duplicates functional's Binding.reduce, differing only in the LOOP_FED test, and deliberately: functional
# is not edited at this level. A test reduces both and holds them to agree but for the loop-fed ports.
class LoopBinding(Binding):
    """A binding whose reduction accepts the ports of :data:`LOOP_FED` unfed: the resolution alone null-fills them."""

    def reduce(self) -> Resolution:
        """Reduce as :meth:`functional.model.Binding.reduce`, with the loop-fed ports allowed unfed.

        Returns
        -------
        Resolution
            The reduced resolution.

        Raises
        ------
        UnfedInputError
            If a remaining block's input, a loop-fed one apart, is fed by nothing.
        """
        base, gone, off = self.filling.base, self.nulls | self.folded, self.filling.off
        every = (*base.wires, *base.cross)
        kept = [
            w
            for w in every
            if not w.leaves_with & off and not {w.source.name, w.target.name} & gone
        ]
        blocks = tuple(b for b in base.blocks if b.name not in gone)
        for b in blocks:
            for p in b.inputs:
                into = [w for w in every if w.target is b and w.target_port == p.name]
                fed = any(
                    w in kept or w.leaves_with & off or w.source.name in self.folded for w in into
                )
                if not fed and (b.name, p.name) not in LOOP_FED:
                    raise UnfedInputError(f"{self.by!r}: {b.name}.{p.name} is fed by nothing")
        inside = tuple(w for w in kept if not isinstance(w, CrossWire))
        cross = tuple(w for w in kept if isinstance(w, CrossWire))
        return Resolution(
            f"{base.name} reduced", blocks, inside, cross, base.declared, base.couplings
        )


def full() -> LoopBinding:
    """A game with every part and coupling present, an execute declared, the persisting hookup bound.

    Returns
    -------
    LoopBinding
        Its binding, whose reduced resolution is :data:`RESOLUTION`.
    """
    return LoopBinding(Filling(RESOLUTION, "full", byoo._GAME), "full deployment", byoo._DEPLOYMENT)


def minimal(execute: bool = False, null_couplings: tuple[str, ...] = ()) -> LoopBinding:
    """Section 4.8's minimal game, with or without an execute declared.

    Without one it is the functional game's: the metric part is null, so the measure and metric blocks and their wires,
    W-25 and W-26, W-54 and W-55 among them, leave. With one, the measure and metric blocks are filled by the hooks, not
    null-filled (FR-12), and W-25, W-26, W-54 and W-55 stay. Its deployment binds the persisting hookup by default; a caller
    leaves it unbound by setting the binding's ``verbose persistence`` entry to None.

    Parameters
    ----------
    execute
        Whether an execute is declared.
    null_couplings
        Couplings null beyond those that touch the null parts.

    Returns
    -------
    LoopBinding
        Its binding.
    """
    fills = {**byoo._GAME, "role assignment": NullFill("{none}"), "role check": NullFill("allowed")}
    fills |= {"rule check": NullFill("allowed"), "ledger rules": None}
    binds = {**byoo._DEPLOYMENT, "ledger pipeline": None}
    if execute:
        parts, cut = ("role", "ledger"), ("C-K3", "C-K4", *null_couplings)
    else:
        fills |= {"measure inputs": NullFill("no question"), "metric evaluation": NullFill("none")}
        binds["oracle calls"] = NullFill("the empty family")
        parts, cut = ("role", "metric", "ledger"), null_couplings
    return LoopBinding(
        Filling(RESOLUTION, "minimal", fills, parts, cut), "minimal deployment", binds
    )
