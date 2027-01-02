"""The influence diagram of byoo's resolution and its map onto the resolution DAG, from the spec's section 5 (R-9).

:data:`NODES` and :data:`ARCS` transcribe section 5's node and arc tables: each node with its kind,
plate, block (the node map blk) and ports, each arc with the wire paths its image follows. The closed
loop of section 5.2 is the players' loop across resolutions: the game's own players close it, and modelled
strategies close it in the analysis and in the examples' runs. It is kept apart from
:data:`functional.byoo.RESOLUTION`, which it leaves unchanged, because byoo holds no strategy: two more
blocks (:data:`LOOP_BLOCKS`) and the wires CL-1 to CL-4 (:data:`LOOP`).

Indices are relative. An arc's ``lag`` is how many slices before its target's its source lies, and a
node's ``lead`` how far its block's index is from its slice: N-27's block is the metric evaluation of the
next slice, and N-1's the initial condition, which sits before index 0 and stands, in slice 0, for
N-20 and N-21 of the slice before.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from itertools import pairwise, product
from types import MappingProxyType
from typing import NamedTuple

from functional import byoo


class Kind(StrEnum):
    """The kind of a node of a multi-agent influence diagram."""

    CHANCE = "chance"
    DECISION = "decision"
    DETERMINISTIC = "deterministic"
    UTILITY = "utility"


class Lag(NamedTuple):
    """An index difference: exactly ``resolutions``, or with ``at_least`` any number from ``resolutions`` up."""

    resolutions: int = 0
    at_least: bool = False


SAME = Lag()
"""No index difference: source and target in one slice."""


def total(lags: Iterable[Lag]) -> Lag:
    """The lag along a path.

    Parameters
    ----------
    lags : iterable of Lag
        The lags of the path's wires, in order.

    Returns
    -------
    Lag
        Their sum, open if any of them is.
    """
    lags = list(lags)
    return Lag(sum(x.resolutions for x in lags), any(x.at_least for x in lags))


@dataclass(frozen=True)
class Node:
    """A node of the influence diagram.

    Attributes
    ----------
    variable : str
        The spec's variable cell, verbatim.
    kind : Kind
        Chance, decision, deterministic or utility.
    block : str
        blk, the block the node maps to.
    ports : tuple of str
        The block's output ports that carry the node.
    plate : str or None
        ``"actor"`` or ``"metric"`` for a node repeated over a plate.
    first_slice_only : bool
        True for N-1, which is in slice 0 alone.
    lead : int
        The index of the node's block less the node's slice: 1 for N-27, -1 for N-1.
    """

    variable: str
    kind: Kind
    block: str
    ports: tuple[str, ...]
    plate: str | None = None
    first_slice_only: bool = False
    lead: int = 0


@dataclass(frozen=True)
class Path:
    """A chain of wires and the coupling declarations the spec notes on them.

    Attributes
    ----------
    wires : tuple of str
        The wires' ids, in order.
    notes : tuple of (str, str)
        Each noted wire with its declaration, as :attr:`functional.model.Wire.coupling` names it.
    """

    wires: tuple[str, ...]
    notes: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Arc:
    """An arc template.

    Attributes
    ----------
    source, target : str
        The nodes it joins.
    paths : tuple of Path
        Every path of wires its image follows.
    lag : Lag
        How many slices before the target's the source lies.
    """

    source: str
    target: str
    paths: tuple[Path, ...]
    lag: Lag = SAME


@dataclass(frozen=True)
class Link:
    """One wire of the closed-loop DAG.

    Attributes
    ----------
    source, source_port, target, target_port : str
        Its ends, by block and port name.
    type : str
        The name of the type it carries.
    lag : Lag
        How many indices before its target's its source lies.
    coupling : str or None
        For a wire of the resolution, the coupling declaration it rests on.
    droppable : bool
        True when its target is a block a game or rig may drop.
    """

    source: str
    source_port: str
    target: str
    target_port: str
    type: str
    lag: Lag = SAME
    coupling: str | None = None
    droppable: bool = False


D, C, U = Kind.DETERMINISTIC, Kind.CHANCE, Kind.UTILITY
LE = "metric evaluation"

NODES: Mapping[str, Node] = MappingProxyType({
    "N-1": Node(r"$x_0$, the initial state", C, "initial condition", ("world", "held"),
                first_slice_only=True, lead=-1),
    "N-2": Node(r"$w_n$, outside change", C, "disturbance input", ("disturbance",)),
    "N-3": Node(r"$\omega_n$, the disposition of the systems of record", C, "disturbance input", ("disturbance",)),
    "N-4": Node(r"$\psi_n$, the arrival order", C, "request", ("credential", "draft")),
    "N-5": Node(r"$\Lambda_n^\alpha$, the listing", D, "listing evaluation", ("listing",), "actor"),
    "N-6": Node(r"$u_n^\alpha$, the actor's move", Kind.DECISION, "request", ("draft",),
                "actor"),
    "N-7": Node(r"$u_n$, the move processed, with intake's verdict", D, "intake",
                ("move", "verdict")),
    "N-8": Node(r"$\alpha_n$, the actor, with identify's verdict", D, "identify",
                ("actor", "verdict")),
    "N-9": Node(r"$\rho(\alpha_n)$", D, "role assignment", ("roles",)),
    "N-10": Node(r"$\hat x_n$, with $\mathrm{Aff}_S$; `last` carries $\mathrm{idx}(y)$, and the "
                 "measured values under a C-K4 condition read (12:29); `reports`, the outside "
                 "changes the adapters report; `status`, the cases with an actuation sent and no receipt", D, "observation",
                 ("positions", "observation", "last", "afforded", "reports", "status")),
    "N-11": Node("the role verdict", D, "role check", ("verdict",)),
    "N-12": Node(r"the first stage's verdict, with $\mathrm{Warn}$", D, "state check", ("verdict",)),
    "N-13": Node("the measure questions", D, "measure inputs", ("questions",)),
    "N-14": Node("the raw measure outputs", D, "oracle calls", ("raw",)),
    "N-15": Node(r"the estimate $\hat L$ and $\Delta(\hat x_n, u_n)$", D, LE, ("estimate",)),
    "N-16": Node(r"the metrics $L(\hat x_n)$, for the assessment", D, LE, ("metrics",)),
    "N-17": Node("the rule verdict", D, "rule check", ("verdict",)),
    "N-18": Node(r"$d_n$", D, "decide", ("decision",)),
    "N-19": Node(r"$o_n$", D, "actuate", ("move_result",)),
    "N-20": Node(r"$\xi_{n+1}$", D, "actuate", ("world",)),
    "N-21": Node(r"$(\sigma_{n+1}, y_{n+1})$", D, "advance", ("held",)),
    "N-22": Node(r"$\mathcal E_n$", D, "raise events", ("events",)),
    "N-24": Node("the log payloads", D, "ledger rules", ("payloads",)),
    "N-25": Node(r"the log entries $z_e$", D, "ledger pipeline", ("entries",)),
    "N-26": Node("the result", D, "reply", ("result",)),
    "N-27": Node(r"$L_i(\mathrm{ex}(x_{n+1}))$", U, LE, ("metrics",), "metric", lead=1),
    "N-28": Node(r"$r_n$, the receipts", C, "receipt input", ("receipts",)),
})  # fmt: skip
"""The 27 nodes of section 5.1, by id: N-2 to N-28 but N-23 in every slice, N-1 in slice 0 only."""


def _arc(source: str, target: str, *paths: str, lag: Lag = SAME) -> Arc:
    """An arc; each path is its wires in order, a wire's coupling declaration after a slash."""
    parsed = []
    for text in paths:
        items = [item.partition("/") for item in text.split()]
        parsed.append(Path(tuple(w for w, _, _ in items), tuple((w, c) for w, _, c in items if c)))
    return Arc(source, target, tuple(parsed), lag)


BEFORE = Lag(1)
ARCS = (
    _arc("N-21", "N-5", "CL-1", lag=BEFORE), _arc("N-20", "N-5", "CL-2", lag=BEFORE),
    _arc("N-5", "N-6", "CL-3", lag=Lag(0, True)), _arc("N-26", "N-6", "CL-4", lag=Lag(1, True)),
    _arc("N-4", "N-7", "W-2"), _arc("N-6", "N-7", "W-2"), _arc("N-21", "N-7", "W-49", lag=BEFORE),
    _arc("N-4", "N-8", "W-1"), _arc("N-7", "N-8", "W-3"),
    _arc("N-8", "N-9", "W-11"),
    _arc("N-7", "N-10", "W-5"), _arc("N-8", "N-10", "W-13"),
    _arc("N-20", "N-10", "W-47", lag=BEFORE), _arc("N-21", "N-10", "W-50", lag=BEFORE),
    _arc("N-28", "N-10", "W-56"),
    _arc("N-7", "N-11", "W-6"), _arc("N-9", "N-11", "W-15"), _arc("N-10", "N-11", "W-17/C-K1"),
    _arc("N-7", "N-12", "W-7"),
    _arc("N-10", "N-12", "W-18", "W-19/C-K2", "W-20/C-K4:condition", "W-21", "W-59"),
    _arc("N-7", "N-13", "W-8"), _arc("N-12", "N-13", "W-24"),
    _arc("N-10", "N-13", "W-25/C-K4:binding", "W-26/C-K3"),
    _arc("N-13", "N-14", "W-27"),
    _arc("N-14", "N-15", "W-28"), _arc("N-14", "N-16", "W-28"),
    _arc("N-7", "N-17", "W-9"), _arc("N-15", "N-17", "W-29/C-K4:rule"),
    _arc("N-7", "N-18", "W-4", "W-10"), _arc("N-8", "N-18", "W-14"), _arc("N-11", "N-18", "W-22"),
    _arc("N-12", "N-18", "W-23"), _arc("N-16", "N-18", "W-30"), _arc("N-17", "N-18", "W-32"),
    *(
        arc
        for target in ("N-19", "N-20")
        for arc in (
            _arc("N-18", target, "W-33"), _arc("N-2", target, "W-37"), _arc("N-3", target, "W-37"),
            _arc("N-28", target, "W-57"),
            _arc("N-20", target, "W-48", lag=BEFORE), _arc("N-21", target, "W-51", lag=BEFORE),
        )
    ),
    _arc("N-18", "N-21", "W-34"), _arc("N-19", "N-21", "W-38"), _arc("N-28", "N-21", "W-58"),
    _arc("N-21", "N-21", "W-52", lag=BEFORE),
    _arc("N-8", "N-22", "W-12"), _arc("N-9", "N-22", "W-16"), _arc("N-10", "N-22", "W-53"),
    _arc("N-15", "N-22", "W-31"),
    _arc("N-18", "N-22", "W-35"), _arc("N-19", "N-22", "W-39"), _arc("N-21", "N-22", "W-41"),
    _arc("N-22", "N-24", "W-43"), _arc("N-10", "N-24", "W-44/C-K5", "W-45/C-K6"),
    _arc("N-24", "N-25", "W-46"),
    _arc("N-18", "N-26", "W-36"), _arc("N-19", "N-26", "W-40"),
    _arc("N-20", "N-27", "W-47 W-26/C-K3 W-27 W-28"),
    _arc("N-21", "N-27", "W-50 W-25/C-K4:binding W-27 W-28"),
)  # fmt: skip
"""The 65 arc templates of section 5.3, in its order: by target, then parent."""

LOOP_BLOCKS = ("listing evaluation", "initial condition")
"""The closed loop's blocks (section 5.2). Request is refilled there as a Policy, not added."""

LOOP: Mapping[str, Link] = MappingProxyType({
    "CL-1": Link("advance", "held", "listing evaluation", "held", "Held", BEFORE),
    "CL-2": Link("actuate", "world", "listing evaluation", "world", "World", BEFORE),
    "CL-3": Link("listing evaluation", "listing", "request", "listing_α", "Listing", Lag(0, True)),
    "CL-4": Link("reply", "result", "request", "result_α", "Result", Lag(1, True)),
})  # fmt: skip
"""The closed-loop wires CL-1 to CL-4 (section 5.2), each with its lag."""

INITIAL = ("CL-1", "CL-2", *byoo.CROSS)
"""The wires the initial condition feeds at index 0."""

STANDS_FOR = ("N-20", "N-21")
"""The nodes N-1 stands for in slice 0, as their copies of the slice before."""


def _link(w, lag: Lag) -> Link:
    return Link(w.source.name, w.source_port, w.target.name, w.target_port,
                w.source_type.__name__, lag, w.coupling, w.target.nullable)  # fmt: skip


WIRING: Mapping[str, Link] = MappingProxyType(
    {k: _link(w, SAME) for k, w in byoo.WIRES.items()}
    | {k: _link(w, BEFORE) for k, w in byoo.CROSS.items()}
    | dict(LOOP)
)
"""Every wire of the closed-loop DAG: W-1 to W-53, W-56 to W-59 and CL-1 to CL-4."""


READS: Mapping[str, str] = MappingProxyType({"world": "observation", "held": "positions"})
"""The metrics' reads (section 5.3): ξ, carried on ``world``, through observation's port ``observation``,
and σ, carried on ``held``, through its port ``positions``."""


def _routes(
    start: str, end: str, links: Mapping[str, Link], seen: frozenset[str] = frozenset()
) -> list[tuple[str, ...]]:
    """Every chain of wires within one index from block ``start`` to block ``end``."""
    if start == end:
        return [()]
    return [(w, *rest) for w, x in links.items()
            if x.source == start and x.lag == SAME and x.target not in seen
            for rest in _routes(x.target, end, links, seen | {start})]  # fmt: skip


def chains(source: Node, target: Node, links: Mapping[str, Link] = WIRING) -> set[tuple[str, ...]]:
    """The chains section 5.3 admits for an arc whose target's block lies in another slice.

    A chain carries the source's variable into observation, leaves observation by the port through which
    the metrics read that variable (:data:`READS`), runs straight into measure inputs and goes on from
    there to the target's block. Only N-27's arcs from N-20 and N-21 have one.

    Parameters
    ----------
    source, target : Node
        The arc's ends.
    links : mapping of str to Link
        The wires of the closed-loop DAG, by id.

    Returns
    -------
    set of tuple of str
        Each admitted chain, its wires' ids in order.
    """
    tails = _routes("measure inputs", target.block, links)
    return {
        (w, v, *tail)
        for w, x in links.items()
        if x.source == source.block and x.source_port in source.ports and x.target == "observation"
        and x.source_port in READS
        for v, y in links.items()
        if (y.source, y.source_port, y.target) == ("observation", READS[x.source_port], "measure inputs")
        for tail in tails
    }  # fmt: skip


def _expected(nodes: Mapping[str, Node], links: Mapping[str, Link]) -> set[tuple[str, str, Lag]]:
    """Every arc the wiring implies, as ``(source, target, lag)``."""
    found = {
        (sid, tid, x.lag)
        for x in links.values()
        for sid, s in nodes.items() if s.block == x.source and x.source_port in s.ports
        for tid, t in nodes.items()
        if t.block == x.target and t.kind is not Kind.CHANCE and t.lead == s.lead
    }  # fmt: skip
    for (sid, s), (tid, t) in product(nodes.items(), repeat=2):
        for c in chains(s, t, links) if s.lead != t.lead else ():
            lag = total(links[w].lag for w in c)
            found.add((sid, tid, Lag(lag.resolutions - t.lead + s.lead, lag.at_least)))
    return found


def problems(
    nodes: Mapping[str, Node] = NODES,
    arcs: Iterable[Arc] = ARCS,
    links: Mapping[str, Link] = WIRING,
) -> list[str]:
    """Check Proposition 4 (a) and the first clause of (b) on the tables.

    Each path must be a non-empty chain of known wires that leaves the source's block from one of
    its ports, enters the target's block and spans the arc's lag. Its notes must name exactly its
    coupled wires, each with its own declaration, and any other wire into a droppable block must
    enter the target's. The tables must be complete (section 5.3). An arc's single-wire paths must
    be every wire from the source's ports into the target's block at the arc's lag. A path of more
    than one wire is a chain, allowed only where the target's block lies in another slice than the
    source's; there the chains must be exactly those :func:`chains` admits. The arcs must be
    exactly those the wiring implies: each wire from a node's port into a block gives an arc to
    each node of that block with the source's lead that is not a chance node (so none to N-27 from
    a node of its own slice), and each admitted chain an arc.

    Parameters
    ----------
    nodes : mapping of str to Node
        The nodes, by id.
    arcs : iterable of Arc
        The arc templates.
    links : mapping of str to Link
        The wires of the closed-loop DAG, by id.

    Returns
    -------
    list of str
        One line per problem, each naming the arc; empty when the tables agree.
    """
    found, arcs = [], tuple(arcs)
    for a in arcs:
        name = f"{a.source} -> {a.target}"
        if a.source not in nodes or a.target not in nodes or not a.paths:
            found.append(f"{name}: unknown node or no path")
            continue
        s, t = nodes[a.source], nodes[a.target]
        want = Lag(a.lag.resolutions + t.lead - s.lead, a.lag.at_least)
        direct = {w for w, x in links.items() if x.source_port in s.ports
                  and (x.source, x.target, x.lag) == (s.block, t.block, want)}  # fmt: skip
        if (single := {p.wires[0] for p in a.paths if len(p.wires) == 1}) != direct:
            found.append(f"{name}: single-wire paths {sorted(single)}, wires {sorted(direct)}")
        if s.lead != t.lead and (listed := {p.wires for p in a.paths if len(p.wires) > 1}) != (
            admitted := chains(s, t, links)
        ):
            found.append(f"{name}: chains {sorted(listed)}, admitted {sorted(admitted)}")
        for p in a.paths:
            if not p.wires or (unknown := [w for w in p.wires if w not in links]):
                found.append(f"{name}: an empty path or no wire {unknown if p.wires else ''}")
                continue
            if len(p.wires) > 1 and s.lead == t.lead:
                found.append(f"{name}: {p.wires} is a chain on a direct arc")
            chain = [links[w] for w in p.wires]
            if (chain[0].source, chain[-1].target) != (s.block, t.block):
                found.append(f"{name}: {p.wires} does not run from {s.block} to {t.block}")
            if chain[0].source_port not in s.ports:
                found.append(f"{name}: {p.wires[0]} leaves port {chain[0].source_port}")
            for (x, y), (u, v) in zip(pairwise(p.wires), pairwise(chain), strict=True):
                if u.target != v.source:
                    found.append(f"{name}: the path breaks between {x} and {y}")
            if (lag := total(x.lag for x in chain)) != want:
                found.append(f"{name}: {p.wires} spans {lag}, the arc {want}")
            coupled = {w: x.coupling for w, x in zip(p.wires, chain, strict=True) if x.coupling}
            if dict(p.notes) != coupled or len(p.notes) != len(coupled):
                found.append(f"{name}: {p.wires} rests on {coupled}, noted {dict(p.notes)}")
            for w, x in zip(p.wires, chain, strict=True):
                if x.droppable and not x.coupling and x.target != t.block:
                    found.append(f"{name}: {w} leaves with {x.target}, not with the target")
    have, implied = {(a.source, a.target, a.lag) for a in arcs}, _expected(nodes, links)
    for source, target, lag in sorted(implied - have):
        found.append(f"{source} -> {target}: no arc, though the wiring implies one at {lag}")
    for source, target, lag in sorted(have - implied):
        found.append(f"{source} -> {target}: an arc at {lag} the wiring does not imply")
    return found


Instance = tuple[str, int, int | None]


def _back(k: int, lag: Lag) -> list[int]:
    """The indices, from 0, that lie ``lag`` before index ``k``."""
    low = k - lag.resolutions
    return list(range(low + 1)) if lag.at_least else [low] if low >= 0 else []


def unroll(
    arcs: Iterable[Arc], slices: int, actors: int, metrics: int, nodes: Mapping[str, Node] = NODES
) -> dict[Instance, set[Instance]]:
    """Unroll the diagram over slices and plates.

    A node on a plate has one copy per member; an arc joins the same member when both ends share the
    plate, and every member otherwise. In slice 0, N-1 stands for N-20 and N-21 of the slice before.

    Parameters
    ----------
    arcs : iterable of Arc
        The arc templates.
    slices, actors, metrics : int
        The number of slices, and the sizes of the actor and metric plates.
    nodes : mapping of str to Node
        The nodes, by id.

    Returns
    -------
    dict
        Each unrolled node ``(node, slice, member)`` with the set of its parents.
    """
    size = {"actor": actors, "metric": metrics, None: 1}

    def members(n: str) -> list[int | None]:
        plate = nodes[n].plate
        return list(range(size[plate])) if plate else [None]

    graph: dict[Instance, set[Instance]] = {}
    for k in range(slices):
        for n, node in nodes.items():
            if k == 0 or not node.first_slice_only:
                graph |= {(n, k, i): set() for i in members(n)}
    for a in arcs:
        same = nodes[a.source].plate == nodes[a.target].plate
        for k in range(slices):
            sources = [(a.source, j, i) for j in _back(k, a.lag) for i in members(a.source)]
            if k - a.lag.resolutions == -1 and not a.lag.at_least and a.source in STANDS_FOR:
                sources = [("N-1", 0, None)]
            for i in members(a.target):
                graph[(a.target, k, i)] |= {u for u in sources if not same or u[2] == i}
    return graph


def unroll_h(slices: int) -> dict[tuple[str, int], set[tuple[str, int]]]:
    """Unroll the closed-loop DAG over indices.

    Parameters
    ----------
    slices : int
        The number of indices, from 0; the initial condition sits at index -1.

    Returns
    -------
    dict
        Each ``(block, index)`` with the set of its predecessors.
    """
    blocks = [b.name for b in byoo.RESOLUTION.blocks] + ["listing evaluation"]
    graph = {(b, k): set() for k in range(slices) for b in blocks}
    graph[("initial condition", -1)] = set()
    for wid, x in WIRING.items():
        for k in range(slices):
            graph[(x.target, k)] |= {(x.source, j) for j in _back(k, x.lag)}
            if k - x.lag.resolutions == -1 and wid in INITIAL:
                graph[(x.target, k)].add(("initial condition", -1))
    return graph


def blk(instance: Instance) -> tuple[str, int]:
    """Apply the node map to an unrolled node.

    Parameters
    ----------
    instance : tuple
        ``(node, slice, member)``, as :func:`unroll` gives it.

    Returns
    -------
    tuple of (str, int)
        The node's block and that block's index.
    """
    n, k, _ = instance
    return NODES[n].block, k + NODES[n].lead
