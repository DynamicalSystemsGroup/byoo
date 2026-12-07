"""The TBox as a page a person can review: one diagram and the tables behind it, read from `ontology/scat.ttl`.

    uv run python -m scat_tools.tbox_view views/tbox.md      # writes tbox.md, and tbox.png when Graphviz is installed

Nothing here is written by hand: the page types, fields, value sets, statuses and edge types are what `tbox.TBOX`
parsed, so the page shows the TBox the tool is running on.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from scat_tools.tbox import TBOX

CONFLICT = "#b03a2e"
NODE_COLOUR = {
    "stakeholder": "#d9e6f5",
    "concern": "#f7e3d0",
    "affordance": "#dcefd9",
    "technology": "#eadff2",
}


def _label(slug: str) -> str:
    return TBOX.page_types[slug].label


def dot() -> str:
    """The TBox as Graphviz DOT: node types in layer order, edge types as arrows, the other page types below."""
    out = [
        "digraph tbox {",
        '  rankdir=LR; nodesep=0.5; ranksep=1.1; fontname="Helvetica";',
        '  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=12, margin="0.2,0.12"];',
        '  edge [fontname="Helvetica", fontsize=10];',
    ]
    for t in TBOX.layers:
        out.append(f'  {t} [label="{_label(t)}", fillcolor="{NODE_COLOUR.get(t, "#eeeeee")}"];')
    for e in TBOX.edge_types.values():
        for a, b in e.ends:
            if e.chains:
                out.append(f'  {a} -> {b} [label="{e.verb}", penwidth=1.6];')
            elif e.within_layer and not e.conflict:
                out.append(f'  {a} -> {b} [label="{e.verb}", dir=none];')
            elif e.within_layer:
                out.append(
                    f'  {a} -> {b} [label="{e.verb}", dir=none, style=dashed, color="{CONFLICT}", fontcolor="{CONFLICT}"];'
                )
            else:
                out.append(
                    f'  {a} -> {b} [label="{e.verb}", style=dashed, color="{CONFLICT}", fontcolor="{CONFLICT}", constraint=false];'
                )
    for t in TBOX.layers:
        if TBOX.page_types[t].field("broader"):
            out.append(
                f'  {t} -> {t} [label="broader", style=dotted, color="#777777", fontcolor="#777777", arrowhead=empty];'
            )
    table = TBOX.table_type.slug
    out.append(
        f'  {table} [label="{_label(table)}\\nlinks node pages; each row of its table tells one edge", fillcolor="#f2f2f2"];'
    )
    out.append(f"  {table} -> {TBOX.layers[0]} [style=invis];")
    for slug, p in TBOX.page_types.items():
        for f in p.fields:
            if f.target_type:
                out.append(
                    f'  {f.target_type} [label="{_label(f.target_type)}", fillcolor="#f2f2f2"];'
                )
                out.append(
                    f'  {slug} -> {f.target_type} [label="{f.key}", style=dotted, color="#777777", fontcolor="#777777"];'
                )
    out.append("}")
    return "\n".join(x for x in out if x)


def mermaid() -> str:
    """The same picture as a Mermaid flowchart (Obsidian and GitHub render it in place)."""
    out = ["flowchart LR"]
    for t in TBOX.layers:
        out.append(f'  {t}["{_label(t)}"]')
    for e in TBOX.edge_types.values():
        for a, b in e.ends:
            arrow = (
                "-->"
                if e.chains
                else ("-.-" if e.conflict else "---")
                if e.within_layer
                else "-.->"
            )
            out.append(f'  {a} {arrow}|"{e.verb}"| {b}')
    table = TBOX.table_type.slug
    out.append(f'  {table}(["{_label(table)}: tells the edges"])')
    out.append(f"  {table} -.- {TBOX.layers[0]}")
    for slug, p in TBOX.page_types.items():
        for f in p.fields:
            if f.target_type:
                out.append(f'  {f.target_type}(["{_label(f.target_type)}"])')
                out.append(f'  {slug} -.->|"{f.key}"| {f.target_type}')
    return "\n".join(out)


def _cell(s: str) -> str:
    return " ".join(s.split()).replace("|", "/")


def page(image: str | None = None) -> str:
    """The review page: the diagram, then every edge type, page type, field and value set, with its definition."""
    out = [
        "# The TBox: what the tool treats as a page, a field and an edge",
        "",
        (
            "Generated from `ontology/scat.ttl` as the tool reads it. Four layers and four signed relations: three "
            "between neighbouring layers (one bipartite graph each) and one within a layer. Each relation has a verb "
            "in favour (solid) and a verb against (red, dashed). The relation within a layer has no direction. "
            "Grey dotted lines are links that tell no edge."
        ),
        "",
        "| between | in favour | against |",
        "|---|---|---|",
    ]
    for e in TBOX.edge_types.values():
        if e.sense == "for":
            anti = [x.verb for x in TBOX.edge_types.values() if x.opposes == e.slug]
            where = "two nodes of one layer" if e.within_layer else f"{e.from_type} and {e.to_type}"
            out.append(f"| {where} | {e.verb} | {', '.join(anti)} |")
    out.append("")
    if image:
        out += [f"![[{image}]]", ""]
    out += [
        "```mermaid",
        mermaid(),
        "```",
        "",
        "## Edge types",
        "",
        "A narrative tells an edge as one hop of a statement (see Statements below).",
        "",
        "| reads as | from | to | direction | sense | spelled | definition | feedback |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for e in TBOX.edge_types.values():
        froms = " or ".join(dict.fromkeys(a for a, _ in e.ends))
        tos = (
            "the same type" if e.within_layer else " or ".join(dict.fromkeys(b for _, b in e.ends))
        )
        kind = (
            e.sense
            if not e.opposes
            else f"against (opposite of `{TBOX.edge_types[e.opposes].verb}`)"
        )
        out.append(
            f"| {froms} **{e.verb}** {tos} | {froms} | {tos} | "
            f"{'none' if e.within_layer else 'from → to'} | {kind} | `{e.verb}` or `{e.slug}` | {_cell(e.definition)} |  |"
        )
    out += [
        "",
        "## Statements",
        "",
        "narrative (a subgraph) → statement (a path) → edge → node.",
        "",
        (
            "A statement is a path, written as one sentence under the heading `Statements`. It is how a narrative "
            "tells its edges: each hop tells one edge, and an edge is written once. The narrative's subgraph is "
            "the union of its statements. The full chain reads as a user story: who (stakeholder) holds why "
            "(concern), addressed by what (affordance), provided by how (technology)."
        ),
        "",
        "```",
        "## Statements",
        "",
        "- [[who]] holds [[why]] is addressed by [[what]] is provided by [[how]]",
        "  A note on the statement goes on an indented line under it.",
        "- [[who]] holds [[why]] is raised by [[what]]",
        "- [[who]] holds [[why]] pulls against [[another-why]]",
        "- [[who]] reinforces [[another-who]]",
        "- [[someone-else]] threatens [[why]]",
        "```",
        "",
        "| rule | feedback |",
        "|---|---|",
        "| A statement has two or more nodes; each hop reads from, type, to, with the verb of an edge type. |  |",
        "| Each hop tells one edge of the knowledge graph. An edge on its own is a statement of one hop. |  |",
        (
            "| A statement may start and end at any layer. A concern needs no named holder: a statement may start "
            "at a concern, and such statements are expected in architectures. |  |"
        ),
        "| A narrative's edges are exactly the hops of its statements; nothing else on the page tells an edge. |  |",
        (
            "| A statement has one reading: it tells a pair in one sense. Two statements of one narrative may "
            "conflict (one in favour, one against, on the same pair); both count. |  |"
        ),
        "| Two statements may share a hop (two paths through one edge); it is one edge. |  |",
        "| A line that is no statement tells no edge and is reported by the check (`SCAT-STATEMENT`). |  |",
        "| A node the account links must appear in some statement. |  |",
        (
            "| A statement is connected: one unbroken path. A narrative need not be, but is expected to be: when "
            "its statements make more than one part that no hop joins (hops within a layer count), the check "
            "warns (`SCAT-NARRATIVE-PARTS`). It is never an error. |  |"
        ),
        "| Read at a tier, each node stands for its ancestor there; a hop inside one category drops out. |  |",
        (
            '| With `edges = "statements"` in `scat.toml`, the list of edges is totally '
            "determined by the list of statements: a row of an `Edges told` table tells no edge and is reported. "
            "Without the setting a table row tells an edge too. |  |"
        ),
    ]
    out += [
        "",
        "## The algebraic reading",
        "",
        "With n stakeholders, m concerns, p affordances and q technologies the knowledge graph is seven blocks:",
        "",
        "`(n x n) (n x m) (m x m) (m x p) (p x p) (p x q) (q x q)`",
        "",
        "| rule | feedback |",
        "|---|---|",
        "| Each block is one signed relation: its verb in favour and its verb against. |  |",
        "| It is a multigraph: a pair may be told in favour, against, or both. Disagreement is kept, not refused. |  |",
        "| Each block holds two counts per pair: the paths (statements) that pass through it in favour, and against. |  |",
        "| A square block (within one layer) is symmetric, with nothing on its diagonal. |  |",
        "| At the detail level every count comes from statements, and statements are written on narratives. |  |",
        "| A roll-up to a wider tier adds the counts of the pairs it merges, so mixed entries are expected there. |  |",
        "| `python -m scat_tools.matrices [tier]` lists every entry that is not zero and marks the contested ones. |  |",
    ]
    out += [
        "",
        "## Node types (the layers, in order)",
        "",
        "| type | definition | what a page of it holds | feedback |",
        "|---|---|---|---|",
    ]
    for t in TBOX.layers:
        p = TBOX.page_types[t]
        out.append(f"| {p.label} | {_cell(p.definition)} | {_cell(p.description)} |  |")
    out += [
        "",
        "## Other page types",
        "",
        "| type | definition | what a page of it holds | feedback |",
        "|---|---|---|---|",
    ]
    for slug, p in TBOX.page_types.items():
        if slug not in TBOX.layers:
            out.append(f"| {p.label} | {_cell(p.definition)} | {_cell(p.description)} |  |")
    out += [
        "",
        "## Fields, by page type",
        "",
        "| page type | field | required | values | definition | feedback |",
        "|---|---|---|---|---|---|",
    ]
    for slug, p in TBOX.page_types.items():
        for f, need in [(f, True) for f in p.required] + [(f, False) for f in p.optional]:
            values = (
                ", ".join(f.value_set)
                if f.value_set
                else (f"link to {f.target_type}" if f.target_type else "")
            )
            req = f"from `{f.required_from}`" if need else "optional"
            out.append(f"| {p.label} | `{f.key}` | {req} | {values} | {_cell(f.definition)} |  |")
    out += ["", "## Statuses, in order", "", " → ".join(f"`{s}`" for s in TBOX.statuses), ""]
    return "\n".join(out)


def write(path: str | Path) -> list[Path]:
    """Write the review page at `path`, with a PNG beside it when Graphviz's `dot` is installed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    made, image = [], None
    if shutil.which("dot"):
        png = path.with_suffix(".png")
        subprocess.run(
            ["dot", "-Tpng", "-Gdpi=150", "-o", str(png)], input=dot().encode(), check=True
        )
        made.append(png)
        image = png.name
    path.write_text(page(image) + "\n", encoding="utf-8")
    return [path, *made]


if __name__ == "__main__":
    for made in write(sys.argv[1] if len(sys.argv) > 1 else "views/tbox.md"):
        print(made)
