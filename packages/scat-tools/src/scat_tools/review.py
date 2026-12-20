"""The review view: where to look next, never what is true.

    scat_tools.review()                       # pairs of pages that share a twin row or a neighbour
    scat_tools.review(node_type="concern")    # only the pairs of one type
    scat_tools.review(node="quick-checkout")  # only the pairs that include one page

One list, a prompt for a coder to read and decide on. The view writes nothing, reads no narrative's `attributed_to`
and lists no contributor page. An uncoded narrative is left out and listed under `excluded`, as in the other views.
Names, descriptions and words are never compared: a pair comes from what the vault says around a page.

Two pages of one type are listed when they share an adjacent node (a node one edge away from both), or a twin row (one
narrative tells the same edge type between each of the two pages and one other end). There is no cut-off: every such
pair is listed, unless the call is narrowed to one node type, to one node, or to both. Each entry gives both pages, the count of shared adjacent nodes, the shared adjacent nodes, the twin
rows (narrative, file and the line of each row), and the link texts coders wrote for each page (`[[node|text]]` in a
narrative; shown, never scored).

Order is deterministic: by the count of shared adjacent nodes, highest first, then by the twin rows, then by name.
"""

import itertools
from collections import defaultdict
from pathlib import Path

from scat_tools.graph import Graph, Node
from scat_tools.ops.result import reports_mode
from scat_tools.tbox import TBOX
from scat_tools.vault import _BODY_LINK, blank_code, link_target
from scat_tools.views import (
    Refused,
    View,
    _drawn,
    _excluded,
    _excluded_lines,
    _open,
    _page_named,
    _refuse,
    _text,
)


class ReviewView(View):
    """The review view: the data of `View`, and a text form that begins with the vault's attribution mode."""

    def __str__(self) -> str:
        head = f"attribution mode: {self.mode or 'not declared'}"
        return "\n".join([head, *_lines(self.data)])

    __repr__ = __str__


def _link_texts(g: Graph) -> dict[str, list[str]]:
    """For each node page, the texts coders gave its links in narratives (`[[node|text]]`), each once, sorted."""
    found: dict[str, set[str]] = defaultdict(set)
    pages = {p.path: p for p in g.vault.pages}
    for nar in g.narratives:
        for m in _BODY_LINK.finditer(blank_code(pages[nar.path].body)):
            target = link_target(m.group(1))
            if target is not None and "|" in m.group(1):
                text = " ".join(m.group(1).split("|", 1)[1].split())
                if text:
                    found[target].add(text)
    return {k: sorted(v) for k, v in found.items()}


def _twin_rows(g: Graph, by_key: dict, a: str, b: str) -> list[dict]:
    """The rows in which one narrative tells the same edge type between each of the two pages and one other end."""
    out = []
    for e in g.edges:
        if a not in (e.from_node, e.to_node):
            continue
        forward = e.from_node == a
        other = e.to_node if forward else e.from_node
        twin = by_key.get((e.type, b, other) if forward else (e.type, other, b))
        if twin is None:
            continue
        lines = {t.narrative: t.line for t in twin.tellings}
        out += [
            {
                "narrative": t.narrative,
                "file": t.path,
                "edge_type": e.type,
                "other_end": other,
                "lines": [t.line, lines[t.narrative]],
            }
            for t in e.tellings
            if t.narrative in lines
        ]
    return sorted(out, key=lambda r: (r["narrative"], r["edge_type"], r["other_end"]))


def _entry(n: Node) -> dict:
    return {"name": n.name, "type": n.type, "status": n.status}


def _pairs(
    g: Graph, texts: dict[str, list[str]], node_type: str | None = None, node: str | None = None
) -> list[dict]:
    nodes = {n.name: n for ns in g.nodes.values() for n in ns}
    adjacent: dict[str, set] = defaultdict(set)
    for e in g.edges:
        adjacent[e.from_node].add(e.to_node)
        adjacent[e.to_node].add(e.from_node)
    by_key = {(e.type, e.from_node, e.to_node): e for e in g.edges}
    out = []
    for layer, layer_nodes in g.nodes.items():
        if node_type is not None and layer != node_type:
            continue
        for na, nb in itertools.combinations(sorted(layer_nodes, key=lambda n: n.name), 2):
            a, b = na.name, nb.name
            if node is not None and node not in (a, b):
                continue
            shared = adjacent[a] & adjacent[b]
            twins = _twin_rows(g, by_key, a, b)
            if not shared and not twins:
                continue
            out.append(
                {
                    "type": na.type,
                    "pages": [{**_entry(n), "link_texts": texts.get(n.name, [])} for n in (na, nb)],
                    "shared": len(shared),
                    "shared_adjacent": [
                        _entry(nodes[x])
                        for x in sorted(
                            shared, key=lambda x: (list(g.nodes).index(nodes[x].type), x)
                        )
                    ],
                    "twin_rows": twins,
                }
            )
    return sorted(
        out,
        key=lambda p: (
            -p["shared"],
            -len(p["twin_rows"]),
            p["pages"][0]["name"],
            p["pages"][1]["name"],
        ),
    )


@reports_mode
def review(
    *, node_type: str | None = None, node: str | None = None, root: str | Path = "."
) -> View | Refused:
    """Pairs of node pages of one type that share a twin row or an adjacent node, the most shared first. With
    `node_type`, only the pairs of that type; with `node`, only the pairs that include that page."""
    op = "review"
    for value, what in ((node_type, "a node type"), (node, "a node name")):
        if value is not None and (bad := _text(op, value, what)):
            return bad
    g, bad = _open(op, root)
    if bad:
        return bad
    narrowed: dict = {}
    if node is not None:
        if bad := _page_named(op, g, node, "node"):
            return bad
        narrowed = {"node": node, "node_type": g.node(node).type}
    if node_type is not None:
        if node_type not in TBOX.layers:
            return _refuse(
                op,
                node_type,
                "this is not a node type",
                f"use one of: {', '.join(TBOX.layers)}",
            )
        if narrowed and narrowed["node_type"] != node_type:
            return _refuse(
                op,
                node,
                f"this page is a {narrowed['node_type']}, not a {node_type}",
                "name a page of that type, or leave the type out",
            )
        narrowed["node_type"] = node_type
    names = [n.name for n in g.narratives]
    nodes = [n for ns in g.nodes.values() for n in ns]
    if bad := _drawn(op, g, names, nodes, g.edges, names, True):
        return bad
    pairs = _pairs(g, _link_texts(g), node_type, node)
    return ReviewView(op, {**narrowed, "pairs": pairs, "excluded": _excluded(g)})


# ---------------------------------------------------------------------------------------------------------
# Text
# ---------------------------------------------------------------------------------------------------------


def _pair_lines(p: dict) -> list[str]:
    a, b = p["pages"]
    k = len(p["twin_rows"])
    out = [
        (
            f"    {a['name']} ~ {b['name']} ({p['type']}; {a['status']}, {b['status']}): "
            f"{p['shared']} shared adjacent node{'' if p['shared'] == 1 else 's'}, "
            f"{k} twin row{'' if k == 1 else 's'}"
        )
    ]
    for t in p["twin_rows"]:
        out.append(
            f"        twin row: {t['narrative']} ({t['file']} lines {t['lines'][0]} and {t['lines'][1]}) "
            f"tells {t['edge_type']} with {t['other_end']}"
        )
    if p["shared_adjacent"]:
        out.append(
            "        shared adjacent nodes: " + ", ".join(x["name"] for x in p["shared_adjacent"])
        )
    for page in p["pages"]:
        if page["link_texts"]:
            shown = ", ".join(f'"{t}"' for t in page["link_texts"])
            out.append(f"        link texts for {page['name']}: {shown}")
    return out


def _lines(d: dict) -> list[str]:
    n = len(d["pairs"])
    only = (
        f" including {d['node']}"
        if "node" in d
        else f" of type {d['node_type']}"
        if "node_type" in d
        else ""
    )
    out = [
        f"review: {n} page pair{'' if n == 1 else 's'}{only}, each sharing a twin row or an adjacent node"
    ]
    for p in d["pairs"]:
        out += _pair_lines(p)
    if not d["pairs"]:
        out.append("    none")
    return out + _excluded_lines(d)
