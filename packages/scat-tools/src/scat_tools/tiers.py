"""Tiers: reading the knowledge graph at a chosen granularity, and each node type as a forest.

A node page may name a wider node of its own type in `broader` (see `checks/broader.py`). Following `broader` gives
each node a depth: 1 for a top-level node, 2 for a node under it, and so on. Two things are built on that.

`at(tier)` makes every view and drawing read the graph at one granularity:

    from scat_tools import tiers, views, draw
    with tiers.at(1):
        views.layered()          # every node stands for its top-level ancestor
        draw.layered()

At tier `k` a node deeper than `k` is replaced by its ancestor at depth `k`; a node at depth `k` or less stays as it
is. Edges that land on the same pair become one edge that keeps every telling, so what is said at a wide level is
inferred from the narrow level and nothing is coded twice.

`forest(kind)` gives one node type as its trees, with the narratives that reach each node or anything under it;
`draw_forest(kind)` draws it.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import replace
from pathlib import Path

from scat_tools.graph import Candidate, Edge, EdgeKey, Graph, derived_status, load
from scat_tools.tbox import TBOX
from scat_tools.vault import entry_target

KEY = "broader"
_TIER: ContextVar[int | None] = ContextVar("scat_tier", default=None)


@contextmanager
def at(tier: int | None):
    """Read the graph at this tier inside the block: 1 is the widest; None is the graph as coded."""
    if tier is not None and (not isinstance(tier, int) or isinstance(tier, bool) or tier < 1):
        raise ValueError(
            "a tier is a whole number from 1 (the widest), or None for the graph as coded"
        )
    token = _TIER.set(tier)
    try:
        yield
    finally:
        _TIER.reset(token)


def current() -> int | None:
    return _TIER.get()


def parents(g: Graph) -> dict[str, str]:
    """Each node's wider node, where its `broader` reaches one node page of its own type."""
    kind = {n.name: n.type for ns in g.nodes.values() for n in ns}
    out: dict[str, str] = {}
    if g.vault is None:
        return out
    for name, layer in kind.items():
        pages = g.vault.by_name.get(name, ())
        v = pages[0].fields.get(KEY) if len(pages) == 1 else None
        target = entry_target(v) if isinstance(v, str) else None
        if target and target != name and kind.get(target) == layer:
            out[name] = target
    return out


def chains(g: Graph) -> dict[str, tuple[str, ...]]:
    """Each node's chain from its top-level ancestor down to itself. A loop is cut where it would repeat."""
    up = parents(g)
    out: dict[str, tuple[str, ...]] = {}
    for ns in g.nodes.values():
        for n in ns:
            chain, seen, at_ = [n.name], {n.name}, n.name
            while at_ in up and up[at_] not in seen:
                at_ = up[at_]
                chain.append(at_)
                seen.add(at_)
            out[n.name] = tuple(reversed(chain))
    return out


def depth(g: Graph) -> int:
    """The deepest tier any node sits at (1 when no page uses `broader`)."""
    return max((len(c) for c in chains(g).values()), default=1)


def rolled(g: Graph, tier: int | None) -> Graph:
    """The graph read at `tier`: deeper nodes stand for their ancestor at that depth; merged edges keep every telling."""
    if tier is None or not g.ok:
        return g
    ch = chains(g)
    to = {name: (c[tier - 1] if len(c) > tier else name) for name, c in ch.items()}
    if all(k == v for k, v in to.items()):
        return g
    order = {n.name: (i, n.name) for i, ns in enumerate(g.nodes.values()) for n in ns}
    type_index = {s: i for i, s in enumerate(TBOX.edge_types)}
    kept = set(to.values())
    nodes = {layer: tuple(n for n in ns if n.name in kept) for layer, ns in g.nodes.items()}

    def key_at_tier(k) -> EdgeKey | None:
        a, b = to[k.from_node], to[k.to_node]
        if TBOX.edge_types[k.type].within_layer:
            if a == b:
                return None  # both ends fall under one node at this tier: see `within`
            a, b = sorted((a, b))
        return EdgeKey(k.type, a, b)

    told: dict[EdgeKey, list] = {}
    for e in g.edges:
        if (k := key_at_tier(e.key)) is not None:
            told.setdefault(k, []).extend(e.tellings)

    def edge_order(k: EdgeKey):
        return (type_index.get(k.type, len(type_index)), k.from_node, k.to_node)

    edges = []
    for k in sorted(told, key=edge_order):
        ts = tuple(sorted(told[k], key=lambda t: (t.path, t.row)))
        edges.append(Edge(k.type, k.from_node, k.to_node, ts, derived_status(t.status for t in ts)))

    narratives = []
    for n in g.narratives:
        ns = sorted({to.get(x, x) for x in n.nodes}, key=lambda x: order.get(x, (99, x)))
        es = sorted({m for k in n.edges if (m := key_at_tier(k)) is not None}, key=edge_order)
        narratives.append(replace(n, nodes=tuple(ns), edges=tuple(es)))
    has = {(n.name, k) for n in narratives for k in n.edges}
    candidates = []
    for c in g.candidates:
        m = Candidate(c.narrative, c.type, to[c.from_node], to[c.to_node])
        told = (c.narrative, EdgeKey(m.type, m.from_node, m.to_node)) in has
        if m.from_node != m.to_node and m not in candidates and not told:
            candidates.append(m)
    return replace(
        g,
        nodes=nodes,
        edges=tuple(edges),
        narratives=tuple(narratives),
        candidates=tuple(candidates),
    )


def within(g: Graph, tier: int) -> dict[tuple[str, str], tuple[str, ...]]:
    """Edges within a layer whose two ends fall under one node at `tier`: (edge type, that node) to the narratives
    that tell them. Reading at that tier drops these edges; this is where they are counted."""
    ch = chains(g)
    to = {name: (c[tier - 1] if len(c) > tier else name) for name, c in ch.items()}
    out: dict[tuple[str, str], set[str]] = {}
    for e in g.edges:
        if TBOX.edge_types[e.type].within_layer and to[e.from_node] == to[e.to_node]:
            out.setdefault((e.type, to[e.from_node]), set()).update(e.narratives)
    return {k: tuple(sorted(v)) for k, v in sorted(out.items())}


def forest(kind: str, *, root: str | Path = ".") -> list[dict]:
    """One node type as its trees.

    Each node: `name`, `title`, `status`, `tier` (1 = top level), `narratives` (the names of the narratives that
    link it or anything under it), `own` (those that link the node itself), `leaves` (how many nodes under it have
    nothing under them; 1 for such a node itself) and `children`, widest reach first.
    """
    g = load(root)
    if not g.ok:
        raise ValueError(
            g.refusal.why if hasattr(g.refusal, "why") else "the vault could not be read"
        )
    if kind not in g.nodes:
        raise ValueError(f"`{kind}` is not a node type; the node types are {', '.join(g.nodes)}")
    up = parents(g)
    kids: dict[str, list[str]] = {}
    for child, parent in up.items():
        kids.setdefault(parent, []).append(child)
    own: dict[str, set[str]] = {}
    for n in g.narratives:
        for x in n.nodes:
            own.setdefault(x, set()).add(n.name)
    by_name = {n.name: n for n in g.nodes[kind]}

    def build(name: str, tier: int, seen: frozenset) -> dict:
        n = by_name[name]
        children = [
            build(c, tier + 1, seen | {name})
            for c in kids.get(name, ())
            if c in by_name and c not in seen
        ]
        reach = set(own.get(name, ()))
        for c in children:
            reach |= set(c["narratives"])
        children.sort(key=lambda c: (-len(c["narratives"]), c["name"]))
        return {
            "name": name,
            "title": n.title,
            "status": n.status,
            "tier": tier,
            "narratives": sorted(reach),
            "own": sorted(own.get(name, ())),
            "leaves": sum(c["leaves"] for c in children) or 1,
            "children": children,
        }

    tops = [build(n.name, 1, frozenset()) for n in g.nodes[kind] if n.name not in up]
    tops.sort(key=lambda c: (-len(c["narratives"]), c["name"]))
    return tops


def forest_lines(trees: list[dict], *, tier: int | None = None) -> list[str]:
    """The forest as indented text, cut below `tier` when given: name, narratives reached, nodes under it."""
    out: list[str] = []

    def walk(node: dict) -> None:
        under = f", {node['leaves']} under it" if node["children"] else ""
        out.append(
            f"{'  ' * (node['tier'] - 1)}{node['name']} ({len(node['narratives'])} narratives{under})"
        )
        if tier is None or node["tier"] < tier:
            for c in node["children"]:
                walk(c)

    for t in trees:
        walk(t)
    return out


def draw_forest(
    kind: str,
    *,
    tier: int | None = None,
    under: str | None = None,
    root: str | Path = ".",
):
    """Draw one node type as a forest, read left (wide) to right (narrow); returns a matplotlib Figure.

    Each node is a dot whose area grows with the narratives it reaches, joined to the node it sits under. `tier`
    cuts the drawing below that tier; `under` draws the one tree (or branch) that starts at the named node.
    """
    return draw_trees(forest(kind, root=root), tier=tier, under=under)


def draw_trees(trees: list[dict], *, tier: int | None = None, under: str | None = None):
    """Draw trees of the shape `forest` returns (so a forest that is not yet in a vault can be drawn too)."""
    from matplotlib.figure import Figure

    if under is not None:
        found = None
        stack = list(trees)
        while stack and found is None:
            node = stack.pop()
            found = node if node["name"] == under else None
            stack.extend(node["children"])
        if found is None:
            raise ValueError(f"`{under}` is not in this forest")
        trees = [found]
    base = min((t["tier"] for t in trees), default=1)
    rows: list[tuple[dict, float]] = []
    lines: list[tuple[float, float, float, float]] = []
    next_y = [0.0]

    def place(node: dict) -> float:
        shown = node["children"] if tier is None or node["tier"] < tier else []
        if shown:
            ys = [place(c) for c in shown]
            y = sum(ys) / len(ys)
            for c, cy in zip(shown, ys):
                lines.append((node["tier"], y, c["tier"], cy))
        else:
            y = next_y[0]
            next_y[0] += 1.0
        rows.append((node, y))
        return y

    for t in trees:
        place(t)
        next_y[0] += 0.6
    deepest = max((n["tier"] for n, _ in rows), default=base)
    height = max(2.0, 0.24 * next_y[0] + 0.8)
    fig = Figure(figsize=(4.2 * (deepest - base + 1) + 1.5, height))
    ax = fig.add_subplot(111)
    for x0, y0, x1, y1 in lines:
        mid = (x0 + x1) / 2
        ax.plot([x0, mid, mid, x1], [y0, y0, y1, y1], color="#b8b8b8", linewidth=0.7, zorder=1)
    for node, y in rows:
        n = len(node["narratives"])
        ax.scatter(
            [node["tier"]], [y], s=14 + 9 * n, color="#3b6ea5", alpha=0.85, zorder=2, linewidths=0
        )
        ax.annotate(
            f"{node.get('label') or node['name']}  {n}",
            (node["tier"], y),
            xytext=(5 + (14 + 9 * n) ** 0.5 / 2, 0),
            textcoords="offset points",
            va="center",
            fontsize=7.5,
            zorder=3,
            bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"},
        )
    ax.set_xlim(base - 0.15, deepest + 0.95)
    ax.set_ylim(next_y[0], -1.0)
    ax.set_xticks(range(base, deepest + 1), [f"tier {i}" for i in range(base, deepest + 1)])
    ax.xaxis.tick_top()
    ax.set_yticks([])
    for side in ("left", "right", "bottom", "top"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    return fig
