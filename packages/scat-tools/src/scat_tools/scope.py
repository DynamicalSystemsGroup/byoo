"""Scopes: what an analysis looks at. Three layers, each built on the one before.

1. The query layer: `Scope.where(...)` selects statements in the ontology's own terms (narrative, kind, claim
   type, verb, sense, layer, node, category) and `Scope.at(tier)` sets the granularity it is read at. A statement
   is a path, and a path is selected whole. Verbs and layers are checked against the TBox: a name the ontology
   does not have is an error, never an empty answer.
2. The named scopes: `whole`, `narrative`, `narratives`, `neighbourhood`, `branch`, `evidence`, `sense`. Each is
   one specific query and frames one question.
3. The plots (`scat_tools.plots`): each takes a scope and nothing else.

    from scat_tools import scope, plots
    s = scope.branch("upkeep").at(2)
    plots.layered(s); plots.heatmap(s, "concern")

A scope holds a set of statements, so every node, edge and count a plot shows derives from statements. Each
selector has a SPARQL equivalent over the exported graph (`scat_tools.rdf`); the tests hold the two equal.
Nothing here writes to the vault.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path

from scat_tools import marks, tiers
from scat_tools import statements as st_mod
from scat_tools.graph import Graph, load
from scat_tools.statements import Statement
from scat_tools.tbox import TBOX


def plural(word: str) -> str:
    """A layer's name for more than one: concerns, technologies."""
    return word[:-1] + "ies" if word.endswith("y") else word + "s"


IMPUTED = "Imputed:"  # a note that has this says the coder supplied a node or a link (a convention, not TBox)
SENSES = ("for", "against")


def _edge_type(word: str):
    """The edge type a verb or slug names; an error when the TBox has none."""
    for e in TBOX.edge_types.values():
        if word in e.spellings or word == e.name:
            return e
    known = ", ".join(e.verb for e in TBOX.edge_types.values())
    raise ValueError(f"`{word}` is not an edge type; the edge types are: {known}")


def _layer(word: str) -> str:
    if word not in TBOX.layers:
        raise ValueError(f"`{word}` is not a layer; the layers are: {', '.join(TBOX.layers)}")
    return word


def _list(value) -> tuple:
    return () if value is None else (value,) if isinstance(value, str) else tuple(value)


@dataclass(frozen=True)
class Scope:
    """A set of statements from one vault, read at one tier. Make one with `whole()` or a named scope; narrow it
    with `where`; set the tier with `at`."""

    g: Graph = field(repr=False)
    statements: tuple[Statement, ...] = field(repr=False)  # as coded
    tier: int | None = None
    label: str = "all narratives"
    layer_tiers: tuple[tuple[str, int | None], ...] = ()  # layers read at a tier of their own
    links: bool = False  # a trace: the statements are single links taken from the whole graph

    # ---- the query layer -------------------------------------------------------------------------------------

    def at(self, tier: int | None, **by_layer: int | None) -> Scope:
        """The same statements read at `tier` (1 is the widest; None is as coded). A layer can be read at a tier
        of its own: `at(1, concern=2)` reads concerns at tier 2 and the other layers at tier 1."""
        for x in (tier, *by_layer.values()):
            if x is not None and (not isinstance(x, int) or isinstance(x, bool) or x < 1):
                raise ValueError(
                    "a tier is a whole number from 1 (the widest), or None for as coded"
                )
        own = tuple((_layer(k), v) for k, v in by_layer.items() if v != tier)
        return replace(self, tier=tier, layer_tiers=own)

    def tier_of(self, layer: str) -> int | None:
        """The tier this scope reads `layer` at."""
        return dict(self.layer_tiers).get(layer, self.tier)

    def where(
        self,
        *,
        narrative=None,
        kind=None,
        claim_type=None,
        cites: str | None = None,
        verb=None,
        sense: str | None = None,
        within: bool | None = None,
        layer=None,
        starts: str | None = None,
        ends: str | None = None,
        through=None,
        under=None,
        imputed: bool | None = None,
        tag: str | None = None,
        label: str | None = None,
    ) -> Scope:
        """The statements of this scope that pass every test given. Each test keeps whole statements.

        `narrative`: written under one of these narratives. `kind`, `claim_type`: the narrative has one of these
        values. `cites`: the narrative's page, above its statements, contains this text (a source file's name,
        say). `verb`: some hop has one of these edge types. `sense`: some hop is `for` or `against`. `within`:
        True keeps statements with a hop inside one layer, False those with none. `layer`: touches a node of one
        of these layers. `starts`, `ends`: the first or last node is of this layer. `through`: passes one of these
        nodes. `under`: passes a node that is one of these categories or sits under one. `imputed`: the note says
        the coder supplied something (True) or does not (False). `tag`: the note contains this text.
        """
        tests = []
        if narrative is not None:
            names = set(_list(narrative))
            known = {n.name for n in self.g.narratives} | {x.narrative for x in self.g.excluded}
            missing = names - known  # an uncoded narrative is known; it has no statement to give
            if missing:
                raise ValueError(f"no narrative named {', '.join(sorted(missing))}")
            tests.append(lambda s: s.narrative in names)
        if kind is not None or claim_type is not None:
            marks_filter, bad = marks.parse(_list(claim_type) or None, _list(kind) or None)
            if bad:
                raise ValueError(f"{bad[1]}; {bad[2]}")
            ok = {n.name for n in self.g.narratives if marks_filter.keeps(n)}
            tests.append(lambda s: s.narrative in ok)
        if cites is not None:
            said = {
                n.name
                for n in self.g.narratives
                if cites
                in (Path(self.g.root) / n.path)
                .read_text(encoding="utf-8")
                .split("## Statements")[0]
            }
            tests.append(lambda s: s.narrative in said)
        if verb is not None:
            slugs = {_edge_type(v).slug for v in _list(verb)}
            tests.append(lambda s: any(t in slugs for t in s.types))
        if sense is not None:
            if sense not in SENSES:
                raise ValueError(f"a sense is one of: {', '.join(SENSES)}")
            tests.append(lambda s: any(TBOX.edge_types[t].sense == sense for t in s.types))
        if within is not None:
            tests.append(lambda s: any(TBOX.edge_types[t].within_layer for t in s.types) == within)
        if layer is not None:
            layers = {_layer(x) for x in _list(layer)}
            tests.append(lambda s: any(self.type_of(n) in layers for n in s.nodes))
        if starts is not None:
            _layer(starts)
            tests.append(lambda s: self.type_of(s.nodes[0]) == starts)
        if ends is not None:
            _layer(ends)
            tests.append(lambda s: self.type_of(s.nodes[-1]) == ends)
        if through is not None:
            nodes = set(self._nodes(through))
            tests.append(lambda s: any(n in nodes for n in s.nodes))
        if under is not None:
            tops = set(self._nodes(under))
            tests.append(lambda s: any(tops & set(self._chains.get(n, (n,))) for n in s.nodes))
        if imputed is not None:
            tests.append(lambda s: (IMPUTED in s.note) == imputed)
        if tag is not None:
            tests.append(lambda s: tag in s.note)
        kept = tuple(s for s in self.statements if all(t(s) for t in tests))
        return replace(self, statements=kept, label=label or self.label)

    def widened(self) -> Scope:
        """This scope plus, in each narrative it touches, the statements joined to it through shared nodes: the
        rest of what those narratives say in the same breath. Statements are taken from the whole vault."""
        mine = {(s.narrative, s.n) for s in self.statements}
        out = list(self.statements)
        by_narrative: dict[str, list[Statement]] = {}
        for n in self.g.narratives:
            by_narrative[n.name] = list(n.statements)
        for name in {s.narrative for s in self.statements}:
            reached = {n for s in self.statements if s.narrative == name for n in s.nodes}
            rest = [s for s in by_narrative[name] if (name, s.n) not in mine]
            grew = True
            while grew:
                grew = False
                for s in list(rest):
                    if reached & set(s.nodes):
                        reached |= set(s.nodes)
                        out.append(s)
                        rest.remove(s)
                        grew = True
        order = {
            (n.name, s.n): i
            for i, (n, s) in enumerate((n, s) for n in self.g.narratives for s in n.statements)
        }
        out.sort(key=lambda s: order[(s.narrative, s.n)])
        return replace(self, statements=tuple(out))

    # ---- what a scope knows ----------------------------------------------------------------------------------

    @cached_property
    def _types(self) -> dict[str, str]:
        return {n.name: n.type for ns in self.g.nodes.values() for n in ns}

    @cached_property
    def _chains(self) -> dict[str, tuple[str, ...]]:
        return tiers.chains(self.g)

    def _nodes(self, value) -> tuple[str, ...]:
        names = _list(value)
        missing = [n for n in names if n not in self._types]
        if missing:
            raise ValueError(f"no node page named {', '.join(missing)}")
        return names

    def type_of(self, name: str) -> str | None:
        """The layer of a node, by name."""
        return self._types.get(name)

    @cached_property
    def to(self) -> dict[str, str]:
        """Each node's stand-in at this scope's tier (itself when as coded)."""
        out = {}
        for n, c in self._chains.items():
            tier = self.tier_of(self.type_of(n))
            if tier is not None:
                out[n] = c[tier - 1] if len(c) > tier else n
        return out

    @cached_property
    def paths(self) -> tuple[Statement, ...]:
        """The statements as read at this scope's tier. A statement that becomes a single node drops out."""
        if not self.to:
            return self.statements
        return tuple(r for s in self.statements if (r := st_mod.rolled(s, self.to)) is not None)

    @cached_property
    def nodes(self) -> dict[str, tuple[str, ...]]:
        """The nodes the paths touch, by layer, most-told first."""
        count: dict[str, int] = {}
        for p in self.paths:
            for n in set(p.nodes):
                count[n] = count.get(n, 0) + 1
        return {
            layer: tuple(
                sorted((n for n in count if self.type_of(n) == layer), key=lambda n: (-count[n], n))
            )
            for layer in TBOX.layers
        }

    @property
    def narratives(self) -> tuple[str, ...]:
        """The names of the narratives the statements come from, in vault order."""
        have = {s.narrative for s in self.statements}
        return tuple(n.name for n in self.g.narratives if n.name in have)

    @property
    def tier_text(self) -> str:
        said = lambda x: (
            "as coded" if not x else "widest categories" if x == 1 else f"tier-{x} categories"
        )
        own = "; ".join(f"{plural(k)}: {said(v)}" for k, v in self.layer_tiers)
        return said(self.tier) + (f" ({own})" if own else "")

    @property
    def title(self) -> str:
        return f"{self.label}, {self.tier_text}"

    @cached_property
    def blocks(self) -> list[dict]:
        """The seven signed count blocks of this scope, in the shape `matrices.blocks` gives: `rows`, `cols`,
        `row_names`, `col_names`, `for_verb`, `against_verb`, and `for` and `against` as lists of rows. An entry
        counts the paths that pass through that signed edge; a path counts once per entry."""
        layers = list(TBOX.layers)
        order = []
        for i, layer in enumerate(layers):
            order.append((layer, layer))
            if i + 1 < len(layers):
                order.append((layer, layers[i + 1]))
        names = {layer: list(self.nodes[layer]) for layer in layers}
        index = {layer: {n: i for i, n in enumerate(ns)} for layer, ns in names.items()}
        out = {}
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
            for et in TBOX.edge_types.values():
                if et.joins(a, b):
                    out[(a, b)][f"{et.sense}_verb"] = et.verb
        for p in self.paths:
            for t, x, y in {st_mod.key(t, a, b) for a, t, b in p.hops}:
                et = TBOX.edge_types[t]
                a, b = self.type_of(x), self.type_of(y)
                block = out[(a, b)]
                i, j = index[a][x], index[b][y]
                block[et.sense][i][j] += 1
                if et.within_layer:
                    block[et.sense][j][i] += 1
        return [out[k] for k in order]

    def block(self, rows: str, cols: str | None = None) -> dict:
        """One block: `rows` and the layer after it, or the block within `rows` when `cols` is the same layer."""
        _layer(rows)
        if cols is None:
            i = TBOX.layers.index(rows)
            if i + 1 == len(TBOX.layers):
                raise ValueError(
                    f"no layer follows `{rows}`; give one of {', '.join(TBOX.layers[:-1])}"
                )
            cols = TBOX.layers[i + 1]
        return next(b for b in self.blocks if b["rows"] == rows and b["cols"] == cols)

    def forest(self, kind: str, *, prune: bool = True) -> list[dict]:
        """One layer as its trees, in the shape `tiers.forest` gives, with each node's `narratives` counted from
        this scope's statements. With `prune`, a node nothing in the scope reaches is left out."""
        _layer(kind)
        up = tiers.parents(self.g)
        kids: dict[str, list[str]] = {}
        for child, parent in up.items():
            kids.setdefault(parent, []).append(child)
        own: dict[str, set[str]] = {}
        for s in self.statements:
            for n in s.nodes:
                own.setdefault(n, set()).add(s.narrative)
        by_name = {n.name: n for n in self.g.nodes[kind]}

        def build(name: str, tier: int, seen: frozenset) -> dict | None:
            n = by_name[name]
            children = [
                c
                for k in kids.get(name, ())
                if k in by_name and k not in seen
                if (c := build(k, tier + 1, seen | {name})) is not None
            ]
            reach = set(own.get(name, ()))
            for c in children:
                reach |= set(c["narratives"])
            if prune and not reach:
                return None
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

        tops = [
            t
            for n in self.g.nodes[kind]
            if n.name not in up
            if (t := build(n.name, 1, frozenset()))
        ]
        tops.sort(key=lambda c: (-len(c["narratives"]), c["name"]))
        return tops


# ---- the named scopes -----------------------------------------------------------------------------------------


def whole(root: str | Path = ".") -> Scope:
    """S1. Every statement of the vault: all the accounts together."""
    g = load(root)
    if not g.ok:
        raise ValueError("the vault could not be read")
    return Scope(g, st_mod.read(g)[0])


def narrative(name: str, root: str | Path = ".") -> Scope:
    """S2. One narrative: what this account says."""
    return whole(root).where(narrative=name, label=name)


def narratives(
    names=None,
    *,
    kind=None,
    claim_type=None,
    cites: str | None = None,
    label: str | None = None,
    root: str | Path = ".",
) -> Scope:
    """S3. A set of narratives, named or chosen by `kind`, `claim_type` or the text they cite (`cites`, for
    example a source file's name): what the accounts from one source, or of one kind, say."""
    said = label or ", ".join(
        x
        for x in (
            f"{len(_list(names))} narratives" if names is not None else "",
            f"kind {', '.join(_list(kind))}" if kind is not None else "",
            f"claim type {', '.join(_list(claim_type))}" if claim_type is not None else "",
            f"narratives citing {cites}" if cites is not None else "",
        )
        if x
    )
    return whole(root).where(
        narrative=names,
        kind=kind,
        claim_type=claim_type,
        cites=cites,
        label=said or "all narratives",
    )


def neighbourhood(node: str, *, widen: bool = False, root: str | Path = ".") -> Scope:
    """S4. Every statement that passes through one node: what is said about this one thing. With `widen`, the
    statements joined to those through shared nodes in the same narrative come too; in a short narrative that is
    most of the narrative, so it is off unless asked for."""
    s = whole(root).where(through=node, label=f"through {node}")
    if not widen:
        return s
    return replace(s.widened(), label=f"through {node}, and what the same narratives join to it")


def trace(node: str, root: str | Path = ".") -> Scope:
    """S4b. The knowledge graph around one node: every link reached by following links from it, layer by layer,
    up toward the stakeholders and down toward the technologies. From a stakeholder there is only down, and from
    a technology only up. The graph is the whole coding taken apart
    into links, so a link counts wherever it was told: the statement that tells it need not mention the node.
    Each link is counted from every statement that tells it. Links inside one layer are not followed, but those
    that touch the starting item, or join two items the trace reached, are kept.

    The scope holds one-link statements (a statement taken apart keeps its narrative, its number and its note),
    so `size`, `listing` and `shapes` count links here, not whole statements. A category is traced from itself
    and everything under it."""
    s = whole(root)
    s._nodes(node)
    layers = list(TBOX.layers)
    start = {n for n, chain in s._chains.items() if node in chain}
    links: dict[
        tuple[str, str], list[Statement]
    ] = {}  # (upper node, lower node) -> the one-link statements telling it
    level: list[Statement] = []  # the links inside one layer
    for x in s.statements:
        for a, t, b in x.hops:
            la, lb = layers.index(s.type_of(a)), layers.index(s.type_of(b))
            if la == lb:
                level.append(Statement(x.narrative, x.n, x.line, (a, b), (t,), x.note))
                continue
            upper, lower = (a, b) if la < lb else (b, a)
            links.setdefault((upper, lower), []).append(
                Statement(x.narrative, x.n, x.line, (a, b), (t,), x.note)
            )
    kept: set[tuple[str, str]] = set()
    for way in ("down", "up"):
        frontier, seen = set(start), set(start)
        while frontier:
            found = {k for k in links if (k[0] if way == "down" else k[1]) in frontier}
            kept |= found
            frontier = {(k[1] if way == "down" else k[0]) for k in found} - seen
            seen |= frontier
    reached = start | {n for k in kept for n in k}
    found = [x for k in kept for x in links[k]] + [
        x for x in level if set(x.nodes) <= reached or set(x.nodes) & start
    ]
    atoms = {(x.narrative, x.n, x.nodes, x.types): x for x in found}
    order = {
        (n.name, x.n): i
        for i, (n, x) in enumerate((n, x) for n in s.g.narratives for x in n.statements)
    }
    out = sorted(atoms.values(), key=lambda x: (order.get((x.narrative, x.n), 0), x.nodes))
    return replace(s, statements=tuple(out), label=f"traced from {node}", links=True)


def branch(category: str, root: str | Path = ".") -> Scope:
    """S5. Every statement that passes a category or anything under it: what is said inside this topic."""
    return whole(root).where(under=category, label=f"under {category}")


def evidence(which: str, root: str | Path = ".") -> Scope:
    """S6. Statements by what they rest on: `told` (the note does not say the coder supplied anything),
    `imputed` (it does), or any other text, read as a tag the note must contain."""
    s = whole(root)
    if which == "told":
        return s.where(imputed=False, label="told in the words")
    if which == "imputed":
        return s.where(imputed=True, label="with something the coder supplied")
    return s.where(tag=which, label=f"tagged {which}")


def sense(which: str, *, tier: int | None = None, root: str | Path = ".") -> Scope:
    """S7. Statements by sense: `against` (some hop is told against), `for` (some hop in favour), or `contested`
    (some hop lies on a pair that the vault, read at `tier`, tells both ways; as coded unless a tier is given,
    because at a wide tier most pairs are told both ways). A statement is kept whole, so a scope chosen by one
    sense still shows that statement's hops of the other sense."""
    s = whole(root)
    if which in SENSES:
        return s.where(
            sense=which,
            label=f"statements with a step {'against' if which == 'against' else 'in favour'}",
        )
    if which != "contested":
        raise ValueError("give one of: for, against, contested")
    at = s.at(tier)
    both = set()
    for b in at.blocks:
        for i, r in enumerate(b["row_names"]):
            for j, c in enumerate(b["col_names"]):
                if b["for"][i][j] and b["against"][i][j]:
                    both.add(frozenset((r, c)))
    to = at.to
    keep = tuple(
        x
        for x in s.statements
        if any(frozenset((to.get(a, a), to.get(b, b))) in both for a, _, b in x.hops)
    )
    return replace(s, statements=keep, label=f"on pairs told both ways at {at.tier_text}")
