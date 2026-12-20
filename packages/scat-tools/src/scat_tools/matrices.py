"""The knowledge graph as signed count matrices: the algebraic reading of the TBox.

With n stakeholders, m concerns, p affordances and q technologies there are seven blocks, in this order:

    (n x n) (n x m) (m x m) (m x p) (p x p) (p x q) (q x q)

A block between two neighbouring layers is one of the three bipartite graphs; a square block is the relation within
one layer (symmetric, nothing on the diagonal). Each block is a pair of matrices of counts: `for` and `against`.
An entry counts the paths (statements) that pass through that signed edge. It is a multigraph: one pair may be told
in favour, against, or both, and by any number of paths; an entry with both counts above zero is `contested`.

Read at a tier (`tier=`, or inside `tiers.at`), nodes stand for their ancestors and the counts add up, so mixed
entries are to be expected there. A path that passes twice through what is one entry at that tier counts once.

    uv run python -m scat_tools.matrices            # from the vault folder: every entry that is not zero
    uv run python -m scat_tools.matrices 1          # read at tier 1
"""

from __future__ import annotations

import sys
from pathlib import Path

from scat_tools import tiers
from scat_tools.graph import load
from scat_tools.tbox import TBOX


def blocks(*, root: str | Path = ".", tier: int | None = None) -> list[dict]:
    """The seven blocks. Each: `rows` and `cols` (the layers), `row_names`, `col_names`, `for_verb`, `against_verb`,
    and `for` and `against`: matrices of path counts as lists of rows (`numpy.array(b["for"])` makes an array)."""
    g = load(root)
    if not g.ok:
        raise ValueError("the vault could not be read")
    g = tiers.rolled(g, tier if tier is not None else tiers.current())
    names = {layer: [n.name for n in ns] for layer, ns in g.nodes.items()}
    index = {layer: {name: i for i, name in enumerate(ns)} for layer, ns in names.items()}
    out: dict[tuple[str, str], dict] = {}
    layers = list(TBOX.layers)
    order = []
    for i, layer in enumerate(layers):
        order.append((layer, layer))
        if i + 1 < len(layers):
            order.append((layer, layers[i + 1]))
    for a, b in order:
        out[(a, b)] = {
            "rows": a,
            "cols": b,
            "row_names": names[a],
            "col_names": names[b],
            "for_verb": None,
            "against_verb": None,
            "for": [[0] * len(names[b]) for _ in names[a]],
            "against": [[0] * len(names[b]) for _ in names[a]],
        }
    for e in g.edges:
        et = TBOX.edge_types[e.type]
        a, b = g.node(e.from_node).type, g.node(e.to_node).type
        block = out[(a, b)]
        block[f"{et.sense}_verb"] = et.verb
        count = len({(t.narrative, t.row) for t in e.tellings})
        i, j = index[a][e.from_node], index[b][e.to_node]
        block[et.sense][i][j] += count
        if et.within_layer:
            block[et.sense][j][i] += count
    for (a, b), block in out.items():
        for et in TBOX.edge_types.values():
            if et.joins(a, b):
                block[f"{et.sense}_verb"] = et.verb
    return [out[k] for k in order]


def entries(found: list[dict]) -> list[dict]:
    """Every entry that is not zero, most told first: its two ends, the two counts, and whether it is contested.
    A pair within a layer is listed once."""
    out = []
    for b in found:
        square = b["rows"] == b["cols"]
        for i, r in enumerate(b["row_names"]):
            for j, c in enumerate(b["col_names"]):
                f, a = b["for"][i][j], b["against"][i][j]
                if (f or a) and not (square and j < i):
                    out.append(
                        {
                            "rows": b["rows"],
                            "cols": b["cols"],
                            "from": r,
                            "to": c,
                            "for": f,
                            "against": a,
                            "contested": bool(f and a),
                        }
                    )
    return sorted(out, key=lambda x: (-(x["for"] + x["against"]), x["from"], x["to"]))


def lines(found: list[dict]) -> list[str]:
    out = []
    for b in found:
        n = sum(1 for x in entries([b]))
        mixed = sum(1 for x in entries([b]) if x["contested"])
        out.append(
            f"{b['rows']} x {b['cols']}  ({len(b['row_names'])} x {len(b['col_names'])}): "
            f"+ {b['for_verb']}, - {b['against_verb']}; {n} entries, {mixed} contested"
        )
        for x in entries([b]):
            mark = "  contested" if x["contested"] else ""
            out.append(f"    +{x['for']} -{x['against']}  {x['from']} / {x['to']}{mark}")
    return out


if __name__ == "__main__":
    print("\n".join(lines(blocks(tier=int(sys.argv[1]) if len(sys.argv) > 1 else None))))
