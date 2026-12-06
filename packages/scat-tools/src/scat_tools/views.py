"""The view generator (M6): the data of each view, built once for every front end.

    scat_tools.fingerprint("dry-july")      # a narrative's nodes and edges; none: every narrative
    scat_tools.fingerprint("dry-july", candidates=True)   # and its rule-4 candidates
    scat_tools.edge_table("holds")          # every edge of one type
    scat_tools.layered(["dry-july"])        # the union of fingerprints, as four layers; none: the whole vault
    scat_tools.trace("farmers", "down")     # what a node reaches, up, down or both
    scat_tools.recurrence()                 # how many narratives and stakeholders reach each node and edge
    scat_tools.attribution()                # narratives by contributor, where the vault's mode allows attribution
    scat_tools.layered(claim_type="actual") # a view limited to narratives with one mark (also `kind`; see marks.py)

A view is data first: `to_dict()` is the document (`kind` `view`), `str(view)` is a short text, one line per node
or edge. The knowledge graph is derived on every call (`load`) and nothing is written. A view refuses, as a
`Result` that carries the problems, on a name that is unknown or ambiguous, an unknown edge type or direction, a
missing vault folder, on any error in the pages it draws, and on a row of a narrative it draws that tells no edge
(one refusal for each, naming the file and the row; the edge table and the trace draw every narrative); warnings do
not refuse. An uncoded narrative (it links no node page) is excluded: left out of every view and listed under
`excluded`, with how to include it, by each view that draws every narrative; naming one is refused. Relationship annotations
appear in no view. Names are plain text, never `[[links]]`.

The attribution view is a view of the knowledge graph, not of the layered graph: it lists the contributor pages and the
narratives that name them, and it refuses (a plain message, not an empty list) where the vault's mode allows no
attribution. Contributor pages are in no other view.

The fingerprint, edge table, layered view, trace, evidence and recurrence take `claim_type` and `kind`: each a value
or a list of values. A view filters by a mark only when asked; asked, it keeps the narratives with one of the values,
and its document says which `filter` it applied and which narratives it `left_out`, by name. Without a filter a view's
document is the same for two vaults that differ only in these marks. A value outside a mark's set is refused.

Order is deterministic: layer order, then name; edges in graph order; narratives in path order.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from scat_tools.checks import Problem, check_vault
from scat_tools.contract import SCHEMA_VERSION
from scat_tools.graph import (
    Candidate,
    Edge,
    Graph,
    Node,
    load,
)
from scat_tools.marks import MarkFilter, parse
from scat_tools.ops.result import Refusal, Result, reports_mode
from scat_tools.tbox import TBOX

DIRECTIONS = ("up", "down", "both")


@dataclass(frozen=True)
class Refused(Result):
    """A refusal that carries the problems that make it: the operation document's `problems` field."""

    problems: tuple[Problem, ...] = ()

    def to_dict(self) -> dict:
        out = super().to_dict()
        out["problems"] = [p.to_dict() for p in self.problems]
        return out

    def lines(self) -> list[str]:
        out = super().lines()
        for p in self.problems:
            out += ["  " + ln for ln in p.render().split("\n")]
        return out


def _refuse(
    op: str, subject: str, why: str, fix: str, problems: tuple[Problem, ...] = ()
) -> Refused:
    return Refused(op, refused=(Refusal(subject, why, fix),), problems=problems)


@dataclass(frozen=True)
class View:
    """What a view returns: the document's content, and the text the CLI prints."""

    operation: str  # "fingerprint", "edges", "layered", "trace", "evidence", "review", "recurrence" or "attribution"
    data: dict = field(default_factory=dict)
    mode: str | None = None  # the vault's attribution mode
    # A trace's starting node (name, type, status), which the document leaves out; a drawing needs it. Not in `to_dict()`.
    traced: dict | None = field(default=None, compare=False)

    @property
    def ok(self) -> bool:
        return True

    def to_dict(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "view",
            "operation": self.operation,
            "ok": True,
            "mode": self.mode,
            **self.data,
        }

    def __str__(self) -> str:
        return "\n".join([*filter_lines(self.data), *_TEXT[self.operation](self.data)])

    __repr__ = __str__


# ---------------------------------------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------------------------------------


def _node(n: Node) -> dict:
    return {"name": n.name, "type": n.type, "status": n.status}


def _edge(e: Edge) -> dict:
    return {
        "type": e.type,
        "from": e.from_node,
        "to": e.to_node,
        "narratives": list(e.narratives),
        "status": e.status,
    }


def _candidate(c: Candidate) -> dict:
    return {"type": c.type, "from": c.from_node, "to": c.to_node}


INCLUDE = "link one node page in the narrative (a row end or its account), then run this again"


def _excluded(g: Graph) -> list[dict]:
    """The uncoded narratives, which every view leaves out: what a view that draws every narrative reports."""
    return [{"name": x.narrative, "file": x.path, "fix": INCLUDE} for x in g.excluded]


def _nodes(g: Graph, names) -> list[Node]:
    """The nodes of these names, in layer order then name."""
    want = set(names)
    return [n for ns in g.nodes.values() for n in ns if n.name in want]


def _check(op: str, g: Graph, narratives, nodes, edges) -> Refused | None:
    """Refuse on an error in a page drawn: the narratives, the nodes, and the narratives that tell the edges."""
    paths = {n.path for n in nodes}
    names = set(narratives) | {x for e in edges for x in e.narratives}
    paths |= {n.path for n in g.narratives if n.name in names}
    errors = tuple(p for p in check_vault(g.vault).errors if p.file in paths)
    if not errors:
        return None
    files = sorted({p.file for p in errors})
    return _refuse(
        op,
        ", ".join(files),
        f"{len(errors)} error(s) in the pages this view draws",
        "fix the problems below, then run this again",
        errors,
    )


def _skipped(op: str, g: Graph, names) -> Refused | None:
    """Refuse when a row of a narrative drawn tells no edge: one refusal for each such row."""
    names = set(names)
    rows = [k for k in g.skipped if k.narrative in names]
    if not rows:
        return None
    return Refused(
        op,
        refused=tuple(
            Refusal(
                f"{k.path} row {k.row}",
                k.reason,
                k.fix or f"fix the row (`scat check {k.path}` says how), then run this again",
            )
            for k in rows
        ),
    )


def _unreadable(op: str, g: Graph) -> Refused | None:
    """Refuse a whole-vault view when a page's frontmatter cannot be read: one refusal for each such page."""
    if not g.unreadable:
        return None
    return Refused(
        op,
        refused=tuple(
            Refusal(
                u.path,
                f"its frontmatter cannot be read ({u.reason}), so this view cannot tell whether it is a narrative",
                f"fix the frontmatter (`scat check {u.path}` says how), then run this again",
            )
            for u in g.unreadable
        ),
    )


def _drawn(
    op: str, g: Graph, narratives, nodes, edges, scope, whole: bool = False
) -> Refused | None:
    """The refusals of a view: an error in a page drawn first, else a skipped row in the narratives of `scope`,
    else (a `whole`-vault view) a page whose frontmatter cannot be read."""
    return (
        _check(op, g, narratives, nodes, edges)
        or _skipped(op, g, scope)
        or (_unreadable(op, g) if whole else None)
    )


def _open(op: str, root: str | Path) -> tuple[Graph | None, Refused | None]:
    g = load(root)
    if g.refusal is not None:
        return None, Refused(op, refused=(g.refusal,))
    from scat_tools import tiers  # not at import: tiers reads the graph module this one also reads

    return tiers.rolled(g, tiers.current()), None


def _marks(op: str, g: Graph, claim_type, kind) -> tuple[MarkFilter, Graph, dict] | Refused:
    """The filter asked for, the graph of the narratives it keeps, and what the document says of it.

    Named pages are looked up in the whole vault first, so a name the filter leaves out is reported as left out,
    never as unknown."""
    asked, why = parse(claim_type, kind)
    if why:
        return _refuse(op, *why)
    kept, left_out = asked.apply(g)
    return asked, kept, asked.report(left_out)


def _page_named(op: str, g: Graph, name: str, kind: str) -> Refused | None:
    """Refuse when `name` is not exactly one page of this kind (`narrative` or `node`)."""
    pages = g.vault.by_name.get(name, ())
    if len(pages) > 1:
        paths = ", ".join(p.path for p in pages)
        return _refuse(
            op,
            name,
            f"more than one page has this name: {paths}",
            "rename one of the pages, then run this again",
        )
    if kind == "narrative" and any(x.narrative == name for x in g.excluded):
        return _refuse(
            op,
            name,
            "the narrative is excluded: it links no node page, so it is in no view",
            INCLUDE,
        )
    found = g.narrative(name) is not None if kind == "narrative" else g.node(name) is not None
    if not found:
        return _refuse(
            op,
            name,
            f"no {kind} has this name",
            "give the name of a page (the file name without `.md`) that is a "
            + (
                "narrative"
                if kind == "narrative"
                else "stakeholder, concern, affordance or technology"
            ),
        )
    return None


def _text(op: str, value: object, what: str) -> Refused | None:
    """Refuse a value that is not a string: a name, an edge type or a direction is always text."""
    if isinstance(value, str):
        return None
    return _refuse(op, repr(value), f"{what} must be a string", f"pass {what} as a string")


@reports_mode
def fingerprint(
    narrative: str | None = None,
    *,
    candidates: bool = False,
    claim_type: str | list[str] | None = None,
    kind: str | list[str] | None = None,
    root: str | Path = ".",
) -> View | Result:
    """A narrative's fingerprint: its nodes and the edges its rows tell.

    With `candidates=True` it adds the candidates (pairs the account links, with no row). With no name:
    the fingerprint of every narrative, in path order. `claim_type` and `kind` limit it to narratives with one of
    these values (a named narrative the filter leaves out is listed under `left_out`).
    """
    op = "fingerprint"
    if not isinstance(candidates, bool):
        return _refuse(
            op, repr(candidates), "candidates must be True or False", "pass True or False"
        )
    g, bad = _open(op, root)
    if bad:
        return bad
    if isinstance(marked := _marks(op, g, claim_type, kind), Refused):
        return marked
    _, h, said = marked
    if narrative is not None:
        bad = _text(op, narrative, "a narrative name") or _page_named(op, g, narrative, "narrative")
        if bad:
            return bad
        chosen = [n for n in [g.narrative(narrative)] if n.name in {x.name for x in h.narratives}]
    else:
        chosen = list(h.narratives)
    by_key = {e.key: e for e in h.edges}
    items, nodes, edges = [], set(), []
    for nar in chosen:
        es = [by_key[k] for k in nar.edges]
        item = {
            "name": nar.name,
            "status": nar.status,
            "nodes": [_node(n) for n in _nodes(g, nar.nodes)],
            "edges": [_edge(e) for e in es],
        }
        if candidates:
            item["candidates"] = [_candidate(c) for c in h.candidates if c.narrative == nar.name]
        items.append(item)
        nodes |= set(nar.nodes)
        edges += es
    names = [n.name for n in chosen]
    bad = _drawn(op, h, names, _nodes(h, nodes), edges, names, narrative is None)
    return bad or View(
        op,
        {
            "narratives": items,
            "excluded": _excluded(g) if narrative is None else [],
            **said,
        },
    )


@reports_mode
def edge_table(
    type: str,
    *,
    claim_type: str | list[str] | None = None,
    kind: str | list[str] | None = None,
    root: str | Path = ".",
) -> View | Result:
    """Every edge of one type (`holds`, `addressed-by`, `provided-by`), in graph order. With `claim_type` or `kind`,
    the edges the chosen narratives tell, each with the narratives of the filter that tell it."""
    op = "edges"
    if bad := _text(op, type, "an edge type"):
        return bad
    if type not in TBOX.edge_types:
        return _refuse(
            op,
            type,
            "this is not an edge type",
            f"use one of: {', '.join(TBOX.edge_types)}",
        )
    g, bad = _open(op, root)
    if bad:
        return bad
    if isinstance(marked := _marks(op, g, claim_type, kind), Refused):
        return marked
    _, h, said = marked
    et = TBOX.edge_types[type]
    rows = [e for e in h.edges if e.type == type]
    ends = {x for e in rows for x in (e.from_node, e.to_node)}
    bad = _drawn(op, h, [], _nodes(h, ends), rows, [n.name for n in h.narratives], True)
    return bad or View(
        op,
        {
            "edge_type": type,
            "from_layer": et.from_type,
            "to_layer": et.to_type,
            "rows": [_edge(e) for e in rows],
            "excluded": _excluded(g),
            **said,
        },
    )


@reports_mode
def layered(
    narratives: list[str] | None = None,
    *,
    candidates: bool = False,
    claim_type: str | list[str] | None = None,
    kind: str | list[str] | None = None,
    root: str | Path = ".",
) -> View | Result:
    """The union of the fingerprints of the named narratives (none: every narrative), as four layers.

    `orphans` (only when there are some) lists the node pages that are an end of no edge anywhere in the vault,
    whichever narratives are chosen. With `candidates=True` it adds `candidates`, the rule-4 candidates of the
    chosen narratives (each with its `narrative`). `claim_type` and `kind` limit the chosen narratives to those with
    one of these values; the orphans are the vault's, whatever the filter.
    """
    op = "layered"
    if not isinstance(candidates, bool):
        return _refuse(
            op, repr(candidates), "candidates must be True or False", "pass True or False"
        )
    if narratives is not None and not (
        isinstance(narratives, list | tuple) and all(isinstance(n, str) for n in narratives)
    ):
        return _refuse(
            op,
            repr(narratives),
            "narratives must be a list of narrative names",
            'pass a list of narrative names, for example `["dry-july"]`, or nothing for every narrative',
        )
    g, bad = _open(op, root)
    if bad:
        return bad
    if isinstance(marked := _marks(op, g, claim_type, kind), Refused):
        return marked
    _, h, said = marked
    if narratives is None:
        chosen = list(h.narratives)
    else:
        for name in narratives:
            bad = _page_named(op, g, name, "narrative")
            if bad:
                return bad
        chosen = [n for n in h.narratives if n.name in set(narratives)]
    keys = {k for n in chosen for k in n.edges}
    edges = [e for e in h.edges if e.key in keys]
    nodes = _nodes(h, {x for n in chosen for x in n.nodes})
    names = [n.name for n in chosen]
    bad = _drawn(op, h, names, nodes, edges, names, narratives is None)
    if bad:
        return bad
    data = {
        "narratives": names,
        "nodes": {layer: [_node(n) for n in nodes if n.type == layer] for layer in TBOX.layers},
        "edges": [_edge(e) for e in edges],
        "excluded": _excluded(g) if narratives is None else [],
        **said,
    }
    told = {x for e in g.edges for x in (e.from_node, e.to_node)}
    orphans = [_node(n) for ns in g.nodes.values() for n in ns if n.name not in told]
    if orphans:
        data["orphans"] = orphans
    if candidates:
        data["candidates"] = [
            {**_candidate(c), "narrative": c.narrative}
            for c in h.candidates
            if c.narrative in names
        ]
    return View(op, data)


@reports_mode
def trace(
    node: str,
    direction: str = "both",
    *,
    claim_type: str | list[str] | None = None,
    kind: str | list[str] | None = None,
    root: str | Path = ".",
) -> View | Result:
    """Follow edges from a node up (toward stakeholders), down (toward technologies) or both; the node itself is left
    out. With `claim_type` or `kind`, only the edges the chosen narratives tell are followed."""
    op = "trace"
    if bad := _text(op, direction, "a direction") or _text(op, node, "a node name"):
        return bad
    if direction not in DIRECTIONS:
        return _refuse(
            op, direction, "this is not a direction", f"use one of: {', '.join(DIRECTIONS)}"
        )
    g, bad = _open(op, root)
    if bad:
        return bad
    bad = _page_named(op, g, node, "node")
    if bad:
        return bad
    if isinstance(marked := _marks(op, g, claim_type, kind), Refused):
        return marked
    _, g, said = marked
    walked: dict[Any, Edge] = {}

    def walk(up: bool) -> set[str]:
        seen, todo = set(), [node]
        while todo:
            here = todo.pop()
            for e in g.edges:
                near, far = (e.to_node, e.from_node) if up else (e.from_node, e.to_node)
                if near == here:
                    walked[e.key] = e
                    if far not in seen:
                        seen.add(far)
                        todo.append(far)
        return seen

    ups = walk(True) if direction in ("up", "both") else set()
    downs = walk(False) if direction in ("down", "both") else set()
    edges = [e for e in g.edges if e.key in walked]
    shown = _nodes(g, ups | downs | {node})
    bad = _drawn(op, g, [], shown, edges, [n.name for n in g.narratives], True)
    return bad or View(
        op,
        {
            "node": node,
            "direction": direction,
            "up": [_node(n) for n in _nodes(g, ups)],
            "down": [_node(n) for n in _nodes(g, downs)],
            "edges": [_edge(e) for e in edges],
            "excluded": _excluded(g),
            **said,
        },
        traced=next(_node(n) for n in shown if n.name == node),
    )


def _singleton(n: int) -> bool:
    """A count of zero or one is a singleton: nothing else recurs with it."""
    return n <= 1


@reports_mode
def recurrence(
    *,
    claim_type: str | list[str] | None = None,
    kind: str | list[str] | None = None,
    root: str | Path = ".",
) -> View | Result:
    """How often each node and edge recurs: for every node, the narratives whose rows end at it and the stakeholders
    that reach it; for every edge, the narratives that tell it and the stakeholders that reach its first end.

    A stakeholder reaches a node when a path of the layered edges leads from the stakeholder to it; a stakeholder
    reaches itself. A count of zero or one is marked a singleton. An uncoded narrative is left out and listed under
    `excluded`. With `claim_type` or `kind`, only the chosen narratives count. The view writes nothing and draws no
    plot.
    """
    op = "recurrence"
    g, bad = _open(op, root)
    if bad:
        return bad
    if isinstance(marked := _marks(op, g, claim_type, kind), Refused):
        return marked
    _, g, said = marked
    nodes = [n for ns in g.nodes.values() for n in ns]
    names = [n.name for n in g.narratives]
    if bad := _drawn(op, g, names, nodes, g.edges, names, True):
        return bad
    onward: dict[str, set[str]] = {}
    for e in g.edges:
        onward.setdefault(e.from_node, set()).add(e.to_node)
    reached_by: dict[str, set[str]] = {n.name: set() for n in nodes}
    for s in g.nodes[TBOX.layers[0]]:
        todo, seen = [s.name], {s.name}
        while todo:
            here = todo.pop()
            reached_by[here].add(s.name)
            for far in onward.get(here, ()):
                if far not in seen:
                    seen.add(far)
                    todo.append(far)
    ends: dict[str, set[str]] = {n.name: set() for n in nodes}
    for x in g.narratives:  # a row ends at a node: a mention in the account alone does not count
        for k in x.edges:  # the edges it tells, by a statement or a row, at the tier being read
            for end in (k.from_node, k.to_node):
                if end in ends:
                    ends[end].add(x.name)
    told = {name: len(found) for name, found in ends.items()}
    data = {
        "nodes": [
            {
                **_node(n),
                "narrative_count": told[n.name],
                "stakeholder_count": len(reached_by[n.name]),
                "narrative_singleton": _singleton(told[n.name]),
                "stakeholder_singleton": _singleton(len(reached_by[n.name])),
            }
            for n in nodes
        ],
        "edges": [
            {
                "type": e.type,
                "from": e.from_node,
                "to": e.to_node,
                "status": e.status,
                "narrative_count": len(e.narratives),
                "stakeholder_count": len(reached_by[e.from_node]),
                "narrative_singleton": _singleton(len(e.narratives)),
                "stakeholder_singleton": _singleton(len(reached_by[e.from_node])),
            }
            for e in g.edges
        ],
        "excluded": _excluded(g),
        **said,
    }
    return View(op, data)


def _no_attribution(op: str, g: Graph) -> Refused | None:
    """Refuse where the vault's mode does not enable attribution: a plain message, never an empty list."""
    mode = g.vault.config.attribution
    if mode in ("required", "optional"):
        return None
    if mode == "disallowed":
        return _refuse(
            op,
            "scat.toml field `attribution`",
            "this vault's attribution mode is `disallowed`, so it allows no attribution: "
            "no narrative names a contributor and there is no contributor page to list",
            "the coder who wants contributors named changes `attribution` in scat.toml for the whole vault",
        )
    return _refuse(
        op,
        "scat.toml field `attribution`",
        "the vault declares no usable attribution mode, so it is not known whether it allows attribution",
        'write `attribution = "required"`, `"optional"` or `"disallowed"` in scat.toml '
        "(`scat check` says which problem it has)",
    )


@reports_mode
def attribution(*, root: str | Path = ".") -> View | Result:
    """The narratives by contributor: each contributor page with the narratives that name it, and the
    narratives that name none. A view of the knowledge graph: contributor pages are in no layered view."""
    op = "attribution"
    g, bad = _open(op, root)
    if bad:
        return bad
    if bad := _no_attribution(op, g):
        return bad
    names = [n.name for n in g.narratives]
    bad = _check(op, g, names, g.contributors, []) or _unreadable(op, g)
    if bad:
        return bad
    named = {n.name for n in g.narratives if n.attributed_to}
    return View(
        op,
        {
            "contributors": [
                {
                    "name": c.name,
                    "title": c.title,
                    "status": c.status,
                    "narratives": [n.name for n in g.narratives if c.name in n.attributed_to],
                }
                for c in g.contributors
            ],
            "unattributed": [n for n in names if n not in named],
            "excluded": _excluded(g),
        },
    )


# ---------------------------------------------------------------------------------------------------------
# Text: one line per node or edge, grouped by layer
# ---------------------------------------------------------------------------------------------------------


def _node_line(n: dict) -> str:
    return f"    {n['name']} [{n['status']}]"


def _edge_line(e: dict) -> str:
    told = ", ".join(e["narratives"])
    return f"    {e['type']}: {e['from']} -> {e['to']} [{e['status']}; told by {told}]"


def _layer_lines(nodes: list[dict]) -> list[str]:
    out = []
    for layer in TBOX.layers:
        mine = [n for n in nodes if n["type"] == layer]
        if mine:
            out += [f"  {layer}", *map(_node_line, mine)]
    return out


def _excluded_lines(d: dict) -> list[str]:
    if not d.get("excluded"):
        return []
    out = ["excluded (no node page linked; link one node page to include it)"]
    return out + [f"    {x['name']} ({x['file']})" for x in d["excluded"]]


def filter_lines(d: dict) -> list[str]:
    """What a filtered view says first: the filter, and the narratives it left out, by name."""
    if "filter" not in d:
        return []
    asked = "; ".join(f"{k.replace('_', ' ')} {' or '.join(v)}" for k, v in d["filter"].items())
    gone = d["left_out"]
    left = f"left out by the filter ({len(gone)}): " + (", ".join(gone) if gone else "none")
    return [f"filter: {asked}", left]


def _text_fingerprint(d: dict) -> list[str]:
    out = []
    for n in d["narratives"]:
        out.append(f"fingerprint {n['name']} ({n['status'] or ''})")
        out += _layer_lines(n["nodes"])
        if n["edges"]:
            out += ["  edges", *map(_edge_line, n["edges"])]
        if n.get("candidates"):
            out.append("  candidates (linked, no row)")
            out += [f"    {c['type']}: {c['from']} -> {c['to']}" for c in n["candidates"]]
    return (out or ["fingerprint: no narratives"]) + _excluded_lines(d)


def _text_edges(d: dict) -> list[str]:
    out = [f"edges {d['edge_type']} ({d['from_layer']} -> {d['to_layer']}): {len(d['rows'])}"]
    return out + [_edge_line(e) for e in d["rows"]] + _excluded_lines(d)


def _text_layered(d: dict) -> list[str]:
    out = ["layered view of " + (", ".join(d["narratives"]) or "no narratives")]
    for layer in TBOX.layers:
        if d["nodes"][layer]:
            out += [f"  {layer}", *map(_node_line, d["nodes"][layer])]
    if d["edges"]:
        out += ["  edges", *map(_edge_line, d["edges"])]
    if d.get("candidates"):
        out.append("  candidates (linked, no row)")
        out += [
            f"    {c['type']}: {c['from']} -> {c['to']} [told by {c['narrative']}]"
            for c in d["candidates"]
        ]
    if d.get("orphans"):
        out.append("  orphans (node pages no row tells)")
        out += [f"    {n['name']} ({n['type']}) [{n['status']}]" for n in d["orphans"]]
    return out + _excluded_lines(d)


def _text_trace(d: dict) -> list[str]:
    out = [f"trace {d['node']} ({d['direction']})"]
    for side in ("up", "down"):
        if d[side]:
            out += [f" {side}", *_layer_lines(d[side])]
    if d["edges"]:
        out += ["  edges", *map(_edge_line, d["edges"])]
    return out + _excluded_lines(d)


def _count(label: str, n: int, single: bool) -> str:
    return f"{label} {n}" + (" (singleton)" if single else "")


def _recurrence_counts(x: dict) -> str:
    return (
        _count("narratives", x["narrative_count"], x["narrative_singleton"])
        + ", "
        + _count("stakeholders", x["stakeholder_count"], x["stakeholder_singleton"])
    )


def _text_recurrence(d: dict) -> list[str]:
    out = ["recurrence: narratives and stakeholders that reach each node and edge"]
    for layer in TBOX.layers:
        mine = [n for n in d["nodes"] if n["type"] == layer]
        if mine:
            out.append(f"  {layer}")
            out += [f"    {n['name']} [{n['status']}]: {_recurrence_counts(n)}" for n in mine]
    if d["edges"]:
        out.append("  edges")
        out += [
            f"    {e['type']}: {e['from']} -> {e['to']} [{e['status']}]: {_recurrence_counts(e)}"
            for e in d["edges"]
        ]
    return out + _excluded_lines(d)


def _text_attribution(d: dict) -> list[str]:
    out = ["attribution: narratives by contributor"]
    for c in d["contributors"]:
        out.append(f"  {c['name']} [{c['status']}]")
        out += [f"    {n}" for n in c["narratives"]] or ["    no narrative names this contributor"]
    out.append("  narratives that name no contributor")
    out += [f"    {n}" for n in d["unattributed"]] or ["    none"]
    return out + _excluded_lines(d)


_TEXT = {
    "fingerprint": _text_fingerprint,
    "edges": _text_edges,
    "layered": _text_layered,
    "trace": _text_trace,
    "recurrence": _text_recurrence,
    "attribution": _text_attribution,
}
