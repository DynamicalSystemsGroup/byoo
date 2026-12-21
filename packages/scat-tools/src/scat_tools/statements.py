"""Statements: the paths a narrative tells, each written as one sentence. This is how a narrative tells its edges.

Containment: a narrative is a subgraph; that subgraph is the union of the narrative's statements; a statement is a
path; a path is made of edges; an edge joins two nodes. An edge is written once, as a hop of a statement. An edge
that stands alone is a statement of one hop.

A narrative writes its statements as list items under the heading `Statements`, each a chain of page links with an
edge type's verb between each pair. Indented lines under an item are the statement's note:

    ## Statements

    - [[borrowers]] holds [[quick-checkout]] is addressed by [[signing-out-a-tool]] is provided by [[paper-ledger]]
      Said twice at the desk.
    - [[the-committee]] threatens [[quick-checkout]]
    - [[borrowers]] holds [[tools-come-back-in-good-order]] is raised by [[signing-out-a-tool]]

Each hop reads from, type, to, and tells one edge of the knowledge graph (`graph.load` reads them). A line that is
no statement tells no edge and is reported: a verb that is no edge type, a link that is no node, a hop between node
types its verb does not join, a pair told both in favour and against. A statement has one reading; two statements
of one narrative may conflict, and both count. Reading at a tier (`tiers.at`) rolls a statement up as it rolls the graph up: each
node stands for its ancestor at that tier, and a hop whose two ends fall under one node there drops out.

    uv run python -m scat_tools.statements            # from the vault folder: every statement, then the problems
    uv run python -m scat_tools.statements 2          # read at tier 2

This module reads pages and the TBox only; the graph module reads it, so it imports the graph nowhere at the top.
"""

from __future__ import annotations

import itertools
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from scat_tools.tbox import TBOX
from scat_tools.vault import Page, blank_code, fenced_lines, link_target

HEADING = "Statements"
_LINK = re.compile(r"\[\[([^\[\]\n]*)\]\]")
_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$")
_HEAD = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")


@dataclass(frozen=True)
class Statement:
    narrative: str
    n: int  # 1-based, in the order written
    line: int  # 1-based file line
    nodes: tuple[str, ...]  # the nodes of the path, in order
    types: tuple[str, ...]  # the edge type of each hop, by slug: one fewer than the nodes
    note: str = ""

    @property
    def hops(self) -> tuple[tuple[str, str, str], ...]:
        """(from, edge type, to) for each hop, as written."""
        return tuple(zip(self.nodes, self.types, self.nodes[1:]))

    @property
    def edges(self) -> tuple:
        """The edge each hop tells, as the graph keys it (an edge within a layer has its ends in name order)."""
        from scat_tools.graph import EdgeKey

        return tuple(EdgeKey(*key(t, a, b)) for a, t, b in self.hops)

    @property
    def sentence(self) -> str:
        out = [f"[[{self.nodes[0]}]]"]
        for _, t, b in self.hops:
            out.append(f"{TBOX.edge_types[t].verb} [[{b}]]")
        return " ".join(out)

    def shape(self, type_of: Callable[[str], str | None]) -> str:
        """The path by node type: `stakeholder holds concern is raised by affordance`."""
        out = [type_of(self.nodes[0])]
        for _, t, b in self.hops:
            out.append(f"{TBOX.edge_types[t].verb} {type_of(b)}")
        return " ".join(out)


@dataclass(frozen=True)
class StatementProblem:
    narrative: str
    path: str
    line: int
    what: str

    def render(self) -> str:
        return f"{self.path}:{self.line}: {self.what}"


JUMP_HINT = {
    ("affordance",): "Ask what the technology lets someone do: that is the affordance.",
    (
        "concern",
    ): "A stakeholder reaches an affordance only through a concern. Ask what is at stake for them in being able to do it: that is the concern.",
    (
        "concern",
        "affordance",
    ): "Ask what the technology lets someone do, and what is at stake in that for the stakeholder.",
}


def jump(a: str | None, b: str | None) -> tuple[str, ...]:
    """The layers a hop from node type `a` to node type `b` skips, in order; empty when it skips none."""
    layers = list(TBOX.layers)
    if a not in layers or b not in layers:
        return ()
    i, j = sorted((layers.index(a), layers.index(b)))
    return tuple(layers[i + 1 : j])


def bridges(a: str, b: str, *, root: str | Path = ".") -> dict[str, list[dict]]:
    """For a layer jump from node `a` to node `b`: the nodes of each skipped layer that the vault already joins to
    `a` or to `b`, most told first, each with `name`, `joins` (`both`, or the end it is joined to) and `paths`.
    A node joined to both ends is the likeliest hidden node; none at all means a new node is needed."""
    from scat_tools.graph import load

    g = load(root)
    na, nb = g.node(a), g.node(b)
    if not g.ok or na is None or nb is None:
        return {}
    out: dict[str, list[dict]] = {}
    for layer in jump(na.type, nb.type):
        near: dict[str, dict] = {}
        for e in g.edges:
            for end, other in ((e.from_node, e.to_node), (e.to_node, e.from_node)):
                if end in (a, b) and g.node(other).type == layer:
                    d = near.setdefault(other, {"name": other, "ends": set(), "paths": 0})
                    d["ends"].add(end)
                    d["paths"] += len({(t.narrative, t.row) for t in e.tellings})
        found = [
            {
                "name": d["name"],
                "joins": "both" if len(d["ends"]) == 2 else next(iter(d["ends"])),
                "paths": d["paths"],
            }
            for d in near.values()
        ]
        out[layer] = sorted(found, key=lambda d: (d["joins"] != "both", -d["paths"], d["name"]))
    return out


def key(edge_type: str, a: str, b: str) -> tuple[str, str, str]:
    if TBOX.edge_types[edge_type].within_layer:
        a, b = sorted((a, b))
    return (edge_type, a, b)


def components(found: list[Statement]) -> list[tuple[tuple[int, ...], tuple[str, ...]]]:
    """The connected parts of the subgraph these statements make, every hop counted (hops within a layer too):
    for each part the numbers of its statements and its nodes, in the order the statements are written. One part
    means the statements make one connected subgraph."""
    at: dict[str, str] = {}

    def top(x: str) -> str:
        while at.setdefault(x, x) != x:
            at[x] = at[at[x]]
            x = at[x]
        return x

    for s in found:
        for a, b in zip(s.nodes, s.nodes[1:]):
            at[top(a)] = top(b)
    parts: dict[str, tuple[list[int], list[str]]] = {}
    for s in found:
        ns, nodes = parts.setdefault(top(s.nodes[0]), ([], []))
        ns.append(s.n)
        nodes.extend(x for x in s.nodes if x not in nodes)
    return [(tuple(ns), tuple(nodes)) for ns, nodes in parts.values()]


def section(lines: list[str]) -> tuple[int, int] | None:
    """(start, end) line indices of a body's `Statements` section, heading excluded, end exclusive."""
    fenced = fenced_lines(lines)
    heads = [
        (i, len(m.group(1)), m.group(2))
        for i, ln in enumerate(lines)
        if not fenced[i] and (m := _HEAD.match(ln))
    ]
    for i, level, text in heads:
        if text.casefold() == HEADING.casefold():
            return i + 1, next((j for j, lv, _ in heads if j > i and lv <= level), len(lines))
    return None


def section_links(page: Page) -> set[str]:
    """The names every list item of the page's `Statements` section links, whether or not the item is a statement."""
    lines = blank_code(page.body).split("\n")
    found = section(lines)
    out: set[str] = set()
    for i in range(*found) if found else ():
        if m := _ITEM.match(lines[i]):
            out |= {t for k in _LINK.finditer(m.group(2)) if (t := link_target(k.group(1)))}
    return out


def _a(word: str | None) -> str:
    return f"{'an' if str(word)[:1] in 'aeiou' else 'a'} {word}"


def hop_layers(names: list[str | None], words: list[str]) -> dict[str, set[str]]:
    """The layers a path's hops give each name: only a verb whose two ends have one layer each says one."""
    verbs = {s.casefold(): e for e in TBOX.edge_types.values() for s in e.spellings}
    out: dict[str, set[str]] = {}
    for a, word, b in zip(names, words, names[1:]):
        et = verbs.get(" ".join(word.split()).casefold())
        for name, layer in ((a, et.from_type), (b, et.to_type)) if et else ():
            if name and layer:
                out.setdefault(name, set()).add(layer)
    return out


def section_wants(page: Page) -> list[tuple[str, int, set[str]]]:
    """(name, line, layers) for each name an item of the page's `Statements` section links: the layers its hops
    give the name there (none when no hop says). The line is the file's."""
    lines = blank_code(page.body).split("\n")
    found = section(lines)
    out = []
    for i in range(*found) if found else ():
        m = _ITEM.match(lines[i])
        if not m or m.group(1):
            continue
        item = m.group(2)
        links = list(_LINK.finditer(item))
        names = [link_target(k.group(1)) for k in links]
        layers = hop_layers(
            names, [item[a.end() : b.start()] for a, b in itertools.pairwise(links)]
        )
        out += [(n, page.body_line + i, layers.get(n, set())) for n in dict.fromkeys(names) if n]
    return out


def parse(
    page: Page, type_of: Callable[[str], str | None]
) -> tuple[tuple[Statement, ...], tuple[StatementProblem, ...]]:
    """The statements one narrative page writes, and the lines of its section that are no statement.
    `type_of` gives a name's node type, or None when the name is not exactly one node page."""
    lines = blank_code(page.body).split("\n")
    found = section(lines)
    if found is None:
        return (), ()
    verbs = {s.casefold(): e.slug for e in TBOX.edge_types.values() for s in e.spellings}
    out: list[Statement] = []
    problems: list[StatementProblem] = []

    def bad(i: int, what: str) -> None:
        problems.append(StatementProblem(page.name, page.path, page.body_line + i, what))

    for i in range(*found):
        m = _ITEM.match(lines[i])
        if not m or m.group(1):  # no item, or a nested item: a nested item is part of a note
            continue
        item = m.group(2)
        links = list(_LINK.finditer(item))
        if len(links) < 2:
            bad(i, "a statement names at least two nodes, with an edge type's verb between them")
            continue
        if item[: links[0].start()].strip() or item[links[-1].end() :].strip():
            bad(
                i,
                "a statement begins and ends with a page link; put a note on an indented line under it",
            )
            continue
        names = [link_target(k.group(1)) for k in links]
        between = [
            " ".join(item[a.end() : b.start()].split()) for a, b in itertools.pairwise(links)
        ]
        ok, types = True, []
        for name in names:
            if name is None or type_of(name) is None:
                bad(i, f"`{name}` is not a node page")
                ok = False
        if not ok:
            continue
        for a, word, b in zip(names, between, names[1:]):
            slug = verbs.get(word.casefold())
            if slug is None:
                bad(
                    i,
                    f"`{word}` (between `{a}` and `{b}`) is not an edge type; the edge types read "
                    + ", ".join(f"`{e.verb}`" for e in TBOX.edge_types.values()),
                )
                ok = False
                continue
            et = TBOX.edge_types[slug]
            if not et.joins(type_of(a), type_of(b)):
                hidden = jump(type_of(a), type_of(b))
                if hidden:
                    bad(
                        i,
                        f"`{a}` {et.verb} `{b}` joins {_a(type_of(a))} to {_a(type_of(b))}: a layer jump. "
                        f"No hop skips a layer; name the hidden {' and '.join(hidden)} between them. "
                        + JUMP_HINT.get(hidden, ""),
                    )
                else:
                    bad(
                        i,
                        f"`{a}` {et.verb} `{b}` joins {_a(type_of(a))} to {_a(type_of(b))}; "
                        f"`{et.verb}` joins {et.reads}",
                    )
                ok = False
            elif a == b:
                bad(i, f"`{a}` {et.verb} `{b}`: a hop joins two different pages")
                ok = False
            types.append(slug)
        if ok:
            # one reading: a statement tells a pair in one sense. Two statements of a narrative may conflict.
            sense = {}
            for a, t, b in zip(names, types, names[1:]):
                pair = frozenset((a, b))
                if sense.setdefault(pair, TBOX.edge_types[t].sense) != TBOX.edge_types[t].sense:
                    bad(
                        i,
                        f"the statement tells `{a}` and `{b}` both in favour and against; a statement has one "
                        "reading: write the two as two statements",
                    )
                    ok = False
                    break
        if not ok:
            continue
        note = []
        for j in range(i + 1, found[1]):
            if not lines[j].strip() or not lines[j][:1].isspace():
                break
            note.append(lines[j].strip())
        out.append(
            Statement(
                page.name,
                len(out) + 1,
                page.body_line + i,
                tuple(names),
                tuple(types),
                " ".join(note),
            )
        )
    return tuple(out), tuple(problems)


def read(g) -> tuple[tuple[Statement, ...], tuple[StatementProblem, ...]]:
    """Every statement the narratives of a loaded graph write, as coded (no tier), and every line that is none."""
    found = tuple(s for n in g.narratives for s in n.statements)
    return found, tuple(p for n in g.narratives for p in n.statement_problems)


def rolled(s: Statement, to: dict[str, str]) -> Statement | None:
    """The statement with each node replaced by `to[node]`; a hop whose two ends become one node drops out.
    None when nothing but one node is left."""
    nodes, types = [to.get(s.nodes[0], s.nodes[0])], []
    for _, t, b in s.hops:
        b = to.get(b, b)
        if b != nodes[-1]:
            nodes.append(b)
            types.append(t)
    return (
        Statement(s.narrative, s.n, s.line, tuple(nodes), tuple(types), s.note) if types else None
    )


def listing(*, root: str | Path = ".", tier: int | None = None) -> dict:
    """The statements of a vault, read at `tier` (or the tier of the `tiers.at` block; None: as coded).

    `statements`: each with its narrative, line, sentence and shape. `paths`: each distinct path with the narratives
    that state it, most stated first. `shapes`: how many statements take each shape by node type. `outside`: per
    narrative, how many of its edges are told only by a row of an `Edges told` table, in no statement.
    `problems`: the lines that are no statement.
    """
    from scat_tools import tiers
    from scat_tools.graph import load

    g = load(root)
    if not g.ok:
        raise ValueError("the vault could not be read")
    tier = tier if tier is not None else tiers.current()
    found, problems = read(g)
    to: dict[str, str] = {}
    if tier is not None:
        to = {name: (c[tier - 1] if len(c) > tier else name) for name, c in tiers.chains(g).items()}
    shown = [r for s in found if (r := rolled(s, to)) is not None]

    def type_of(name: str) -> str | None:
        node = g.node(name)
        return node.type if node else None

    paths: dict[str, set[str]] = {}
    shapes: dict[str, int] = {}
    for s in shown:
        paths.setdefault(s.sentence, set()).add(s.narrative)
        shapes[s.shape(type_of)] = shapes.get(s.shape(type_of), 0) + 1
    in_statement: dict[str, set] = {}
    for s in found:
        in_statement.setdefault(s.narrative, set()).update(s.edges)
    outside = {
        n.name: len(set(n.edges) - in_statement.get(n.name, set()))
        for n in g.narratives
        if set(n.edges) - in_statement.get(n.name, set())
    }
    return {
        "tier": tier,
        "statements": [
            {
                "narrative": s.narrative,
                "line": s.line,
                "sentence": s.sentence,
                "shape": s.shape(type_of),
            }
            for s in shown
        ],
        "paths": [
            {"sentence": k, "narratives": sorted(v)}
            for k, v in sorted(paths.items(), key=lambda kv: (-len(kv[1]), kv[0]))
        ],
        "shapes": dict(sorted(shapes.items(), key=lambda kv: (-kv[1], kv[0]))),
        "outside": outside,
        "problems": [p.render() for p in problems],
    }


def lines(d: dict) -> list[str]:
    """The listing as text."""
    out = [
        f"{len(d['statements'])} statements" + (f", read at tier {d['tier']}" if d["tier"] else "")
    ]
    out += ["", "By shape:"] + [f"  {n:4d}  {shape}" for shape, n in d["shapes"].items()]
    out += ["", "Paths, most stated first:"]
    out += [f"  {len(p['narratives']):4d}  {p['sentence']}" for p in d["paths"]]
    if d["outside"]:
        out += [
            "",
            (
                f"{len(d['outside'])} narratives tell edges in an `Edges told` table and in no statement "
                f"({sum(d['outside'].values())} edges)."
            ),
        ]
    if d["problems"]:
        out += ["", "Lines that are no statement:"] + ["  " + p for p in d["problems"]]
    return out


def record(
    narrative: str, nodes: list[str], verbs: list[str], note: str = "", *, root: str | Path = "."
) -> dict:
    """Write one statement on a narrative: `nodes` in order, `verbs` between them (an edge type's verb or slug).

    The line goes under the narrative's `Statements` heading (made at the end of the page when there is none).
    Nothing is written when the line would be no statement, when a node page is missing (stub it first), or when
    the narrative is `done` (changing a `done` narrative is the coder's step). A statement the narrative already
    has is left as it is. Returns `result` (`created`, `unchanged` or `refused`), the `sentence`, and `why` on a
    refusal.
    """
    from dataclasses import replace

    # imported here: the process instance reads the operations, which read this module
    from scat_tools import coupling
    from scat_tools.process import instance as process_instance
    from scat_tools.vault import read_vault

    vault = read_vault(Path(root))

    def type_of(name: str) -> str | None:
        found = vault.by_name.get(name, ())
        kind = found[0].type_key if len(found) == 1 and found[0].frontmatter_error is None else None
        return kind if kind in TBOX.layers else None

    def refused(why: str) -> dict:
        return {"result": "refused", "narrative": narrative, "sentence": sentence, "why": why}

    sentence = ""
    if len(nodes) < 2 or len(verbs) != len(nodes) - 1:
        return refused("a statement has two or more nodes and one verb between each pair")
    by_slug = {x.casefold(): e.verb for e in TBOX.edge_types.values() for x in e.spellings}
    words = [by_slug.get(v.casefold(), v) for v in verbs]
    sentence = f"[[{nodes[0]}]]" + "".join(f" {w} [[{n}]]" for w, n in zip(words, nodes[1:]))
    pages = [p for p in vault.by_name.get(narrative, ()) if p.type_key == TBOX.table_type.slug]
    if len(pages) != 1:
        return refused(f"`{narrative}` is not one narrative page")
    page = pages[0]
    top, reopen = process_instance.TOP, coupling.reopened()  # as the edge operations read them
    if page.fields.get("status") == top:
        return refused(
            f"the narrative is `{top}`; set it to `{reopen}` first, then to `{top}` again: "
            "that is the coder's step"
        )
    missing = [n for n in nodes if type_of(n) is None]
    if missing:
        return refused(
            "no node page for "
            + ", ".join(f"`{n}`" for n in missing)
            + "; stub each with `scat stub`"
        )
    had, _ = parse(page, type_of)
    wanted = (
        tuple(nodes),
        tuple(
            next(e.slug for e in TBOX.edge_types.values() if e.verb == w)
            if w in by_slug.values()
            else w
            for w in words
        ),
    )
    if any((s.nodes, s.types) == wanted for s in had):
        return {"result": "unchanged", "narrative": narrative, "sentence": sentence}
    item = [f"- {sentence}"] + ([f"  {' '.join(note.split())}"] if note.strip() else [])
    path = Path(root) / page.path
    text = path.read_bytes().decode("utf-8")
    lines_ = text.split("\n")
    head = len(lines_) - len(
        page.body.split("\n")
    )  # the body's first line, as an index into the file's lines
    found = section(blank_code(page.body).split("\n"))
    if found is None:
        while lines_ and not lines_[-1].strip():
            lines_.pop()
        lines_ += ["", f"## {HEADING}", "", *item, ""]
    else:
        end = head + found[1]
        while end > head + found[0] and not lines_[end - 1].strip():
            end -= 1
        lines_[end:end] = item if end > head + found[0] else ["", *item]
        if end + len(item) < len(lines_) and lines_[end + len(item)].strip():
            lines_.insert(end + len(item), "")
    body = "\n".join(lines_[head:])
    after, problems = parse(replace(page, body=body), type_of)
    if not any((s.nodes, s.types) == wanted for s in after):
        mine = [p.what for p in problems if p.what not in {q.what for q in parse(page, type_of)[1]}]
        out = refused("; ".join(mine) or "the line would be no statement")
        jumps = [(a, b) for a, b in itertools.pairwise(nodes) if jump(type_of(a), type_of(b))]
        if jumps:
            out["bridges"] = {f"{a} / {b}": bridges(a, b, root=root) for a, b in jumps}
        return out
    path.write_bytes("\n".join(lines_).encode("utf-8"))
    return {"result": "created", "narrative": narrative, "sentence": sentence}


def remove(narrative: str, n: int, *, root: str | Path = ".") -> dict:
    """Take the narrative's n-th statement (1-based, as `read` numbers them) off the page, with its note.
    Refused on a `done` narrative. Returns `result` (`removed` or `refused`) and the `sentence` removed."""
    from scat_tools.process import instance as process_instance
    from scat_tools.vault import read_vault

    vault = read_vault(Path(root))

    def type_of(name: str) -> str | None:
        found = vault.by_name.get(name, ())
        kind = found[0].type_key if len(found) == 1 and found[0].frontmatter_error is None else None
        return kind if kind in TBOX.layers else None

    pages = [p for p in vault.by_name.get(narrative, ()) if p.type_key == TBOX.table_type.slug]
    if len(pages) != 1:
        return {"result": "refused", "why": f"`{narrative}` is not one narrative page"}
    page = pages[0]
    top = process_instance.TOP
    if page.fields.get("status") == top:
        return {
            "result": "refused",
            "why": f"the narrative is `{top}`; changing it is the coder's step",
        }
    found = [s for s in parse(page, type_of)[0] if s.n == n]
    if not found:
        return {"result": "refused", "why": f"the narrative has no statement {n}"}
    path = Path(root) / page.path
    lines_ = path.read_bytes().decode("utf-8").split("\n")
    first = found[0].line - 1
    last = first + 1
    while last < len(lines_) and lines_[last].strip() and lines_[last][:1].isspace():
        last += 1
    del lines_[first:last]
    path.write_bytes("\n".join(lines_).encode("utf-8"))
    return {"result": "removed", "narrative": narrative, "sentence": found[0].sentence}


if __name__ == "__main__":
    print("\n".join(lines(listing(tier=int(sys.argv[1]) if len(sys.argv) > 1 else None))))
