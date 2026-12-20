"""Plots: each takes a scope and answers one question about it. See `scat_tools.scope` for what a scope is.

Pictures (each returns a matplotlib Figure):

    layered(scope)          who, why, what and how, joined up: four columns and the edges between neighbours
    heatmap(scope, layer)   which pairs across two neighbouring layers are told, in which sense, by how many paths?
    balance(scope, layer)   for each node of a layer: how often is it told in favour, how often against?
    within(scope, layer)    which nodes of one layer reinforce or pull against each other?
    shapes(scope)           what shapes do the statements take?
    tree(scope, layer)      where do the nodes of a layer sit, and how many narratives reach each?

Text (each returns Markdown):

    size(scope)             how much is there?
    narrative(scope)        the narratives as written
    listing(scope)          the statements as sentences, with their notes
    reach(scope)            at which layer do statements start and end?

A plot draws whatever scope it is given; not every scope suits every plot. The scope carries the tier it is read
at. Counts are paths (statements). In favour is grey, against is orange, in every picture.

The older calls still work: `heatmap("concern", tier=1, root=".")` draws the whole vault at that tier.
"""

from __future__ import annotations

import collections
import math
import re
from pathlib import Path

from scat_tools import matrices, tiers
from scat_tools import scope as scope_mod
from scat_tools.graph import load
from scat_tools.scope import Scope
from scat_tools.tbox import TBOX

FOR, AGAINST, BOTH = "#4d4d4d", "#D55E00", "#7a5195"
FILL = {
    "stakeholder": "#cfe3f5",
    "concern": "#fde3b0",
    "affordance": "#c9eee0",
    "technology": "#f6d5e8",
}


class Text(str):
    """Markdown a plot returns: a notebook shows it formatted, and it is still a plain string."""

    def _repr_markdown_(self) -> str:
        return dress(str(self))


def dress(text: str) -> str:
    """Vault text made readable: a page link becomes the item's name, the link word between two items is set in
    italics, and a statement's note starts its own line. The string itself keeps the vault's form."""
    import re

    verbs = "|".join(sorted((e.verb for e in TBOX.edge_types.values()), key=len, reverse=True))
    text = re.sub(rf"\]\] ({verbs}) (?=\[\[)", r"]] *\1* ", text)
    text = re.sub(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", r"`\1`", text)
    return re.sub(r"(?<=\S)\n(  +)(?=[^\s\-|])", r"  \n\1", text)


def _shown(fig, dpi: int = 100):
    """Make a figure show itself when it is the last line of a notebook cell (no pyplot, no display call)."""
    from io import BytesIO

    from matplotlib.figure import Figure

    class Shown(Figure):
        def _repr_png_(self):
            buf = BytesIO()
            self.savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
            return buf.getvalue()

    fig.__class__ = Shown
    return fig


def _fig(w: float, h: float):
    from matplotlib.figure import Figure

    return _shown(Figure(figsize=(w, h), facecolor="white"))


def _given(a, b, tier, root) -> tuple[Scope, object]:
    """(scope, the other argument), from the new call `plot(scope, x)` or the older `plot(x, tier=, root=)`."""
    if isinstance(a, Scope):
        return a, b
    return scope_mod.whole(root).at(tier), a


# ---- pictures -------------------------------------------------------------------------------------------------


def layered(scope: Scope, *, at_least: int = 1):
    """Who, why, what and how, joined up. One column per layer; a line for each edge between two neighbouring
    layers that at least `at_least` paths tell, its width growing with the paths. Grey is in favour, orange is
    against. Nodes with no line drawn are left out, and so are edges within a layer (see `within`)."""
    found = [b for b in scope.blocks if b["rows"] != b["cols"]]
    lines = []  # (layer a, node a, layer b, node b, count, colour)
    thinner = 0  # pairs that are told, with no line drawn: both counts are under `at_least`
    for e in matrices.entries(found):
        thinner += max(e["for"], e["against"]) < at_least
        for count, colour in ((e["for"], FOR), (e["against"], AGAINST)):
            if count >= at_least:
                lines.append((e["rows"], e["from"], e["cols"], e["to"], count, colour))
    layers = list(TBOX.layers)
    weight: dict[tuple[str, str], int] = collections.Counter()
    near: dict[tuple[str, str], list[tuple[str, str]]] = collections.defaultdict(list)
    for la, a, lb, b, count, _ in lines:
        weight[(la, a)] += count
        weight[(lb, b)] += count
        near[(la, a)].append((lb, b))
        near[(lb, b)].append((la, a))
    cols = {
        L: sorted((n for (l, n) in weight if l == L), key=lambda n: (-weight[(L, n)], n))
        for L in layers
    }
    for _ in range(6):  # pull each node towards the middle of what it joins, to cut crossings
        for order in (layers, layers[::-1]):
            for L in order:
                row = {(l, n): i for l in layers for i, n in enumerate(cols[l])}

                def mid(n, L=L, row=row):
                    ys = [row[x] for x in near[(L, n)]]
                    return sum(ys) / len(ys) if ys else row[(L, n)]

                cols[L] = sorted(cols[L], key=lambda n: (mid(n), n))
    rows = max((len(c) for c in cols.values()), default=0)
    small = rows > 30
    step = 0.3 if small else 0.5
    fig = _fig(15, max(2.2, step * rows + 1.6))
    ax = fig.add_subplot(111)
    ax.axis("off")
    pos = {}
    for i, L in enumerate(layers):
        offset = (rows - len(cols[L])) / 2
        for j, n in enumerate(cols[L]):
            pos[(L, n)] = (i * 3.0, -(j + offset))
    big = max((c for *_, c, _ in lines), default=1)
    most = 45  # lines that can carry their count and stay readable; past that, only the heaviest do
    floor = (
        sorted((c for *_, c, _ in lines), reverse=True)[most - 1] + 1 if len(lines) > most else 0
    )
    for la, a, lb, b, count, colour in sorted(lines, key=lambda x: x[4]):
        (x0, y0), (x1, y1) = pos[(la, a)], pos[(lb, b)]
        shift = 0.07 if colour == FOR else -0.07
        ax.plot(
            [x0, x1],
            [y0 + shift, y1 + shift],
            color=colour,
            linewidth=0.7 + 6.5 * count / big,
            alpha=0.75,
            solid_capstyle="round",
            zorder=1,
        )
    placed: list[
        tuple[float, float]
    ] = []  # the counts, heaviest first, each clear of those already placed
    for la, a, lb, b, count, colour in sorted(lines, key=lambda x: -x[4]):
        if count < floor:
            continue
        (x0, y0), (x1, y1) = pos[(la, a)], pos[(lb, b)]
        shift = 0.07 if colour == FOR else -0.07

        def clear(at, x0=x0, y0=y0, x1=x1, y1=y1, shift=shift):
            x, y = x0 + (x1 - x0) * at, y0 + (y1 - y0) * at + shift
            return min(
                (max(abs(x - px) / 0.16, abs(y - py) / 0.34) for px, py in placed), default=9
            )

        at = max((0.5, 0.42, 0.58, 0.34, 0.66, 0.27, 0.73), key=lambda t: min(clear(t), 1.0))
        placed.append((x0 + (x1 - x0) * at, y0 + (y1 - y0) * at + shift))
        ax.text(
            *placed[-1],
            str(count),
            fontsize=6.5,
            color=colour,
            ha="center",
            va="center",
            zorder=2,
            bbox={"boxstyle": "round,pad=0.1", "facecolor": "white", "edgecolor": "none"},
        )
    for (L, n), (x, y) in pos.items():
        ax.text(
            x,
            y,
            n if len(n) <= 44 else n[:42] + "…",
            ha="center",
            va="center",
            fontsize=6.5 if small else 8.5,
            zorder=3,
            bbox={
                "boxstyle": "round,pad=0.25",
                "facecolor": FILL.get(L, "#eeeeee"),
                "edgecolor": "#888888",
                "linewidth": 0.6,
            },
        )
    for i, L in enumerate(layers):
        ax.text(i * 3.0, 1.0, L, ha="center", va="center", fontsize=11, fontweight="bold")
    for b in found:  # what a grey and an orange line mean between these two columns
        x = layers.index(b["rows"]) * 3.0 + 1.5
        ax.text(x, 1.12, b["for_verb"], ha="center", va="center", fontsize=8.5, color=FOR)
        ax.text(x, 0.82, b["against_verb"], ha="center", va="center", fontsize=8.5, color=AGAINST)
    ax.set_xlim(-1.3, 10.3)
    ax.set_ylim(-max(rows, 1) + 0.3, 1.3)
    inside = sum(1 for b in scope.blocks if b["rows"] == b["cols"] for _ in matrices.entries([b]))
    said = (
        f"links told by {at_least} statements or more"
        if at_least > 1
        else "every link between two layers"
    )
    if not lines:
        ax.text(4.5, -0.3, "no link between two layers to draw", ha="center", fontsize=9)
    fig.suptitle(
        f"{scope.title}: {said} ({len(lines)} lines)\n"
        "read left to right; a line's colour is the word above it; width and number: statements"
        + (f"; only lines of {floor} statements or more carry their number" if floor else "")
        + (
            "\nnot drawn: "
            + " and ".join(
                x
                for x in (
                    f"{thinner} pairs told less often" if thinner else "",
                    f"{inside} links inside one layer" if inside else "",
                )
                if x
            )
            + "."
            if thinner or inside
            else ""
        ),
        fontsize=9,
        x=0.01,
        ha="left",
    )
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.5 / fig.get_figheight()))
    return fig


def heatmap(scope, layer=None, *, tier: int | None = 1, root: str | Path = "."):
    """Which pairs across `layer` and the next layer are told, in which sense, by how many paths?
    A cell's colour is paths in favour minus paths against; its text gives both counts. A pair told both ways has
    a purple border. Rows and columns with nothing told are left out."""
    scope, layer = _given(scope, layer, tier, root)
    b = scope.block(layer)
    from matplotlib.colors import LinearSegmentedColormap

    rows = [i for i, _ in enumerate(b["row_names"]) if any(b["for"][i]) or any(b["against"][i])]
    cols = [
        j
        for j, _ in enumerate(b["col_names"])
        if any(b["for"][i][j] or b["against"][i][j] for i in rows)
    ]
    rows.sort(key=lambda i: -sum(b["for"][i]) - sum(b["against"][i]))
    cols.sort(key=lambda j: -sum(b["for"][i][j] + b["against"][i][j] for i in rows))
    longest = max(
        (len(b["col_names"][j]) for j in cols), default=0
    )  # the slanted column names need room
    fig = _fig(max(6.4, 3.4 + 0.62 * len(cols)), 1.9 + 0.36 * len(rows) + 0.03 * longest)
    ax = fig.add_subplot(111)
    net = [[b["for"][i][j] - b["against"][i][j] for j in cols] for i in rows] or [[0]]
    top = max(1, max(abs(v) for r in net for v in r))
    ax.imshow(
        net,
        cmap=LinearSegmentedColormap.from_list("sense", [AGAINST, "#ffffff", FOR]),
        vmin=-top,
        vmax=top,
        aspect="auto",
    )
    for y, i in enumerate(rows):
        for x, j in enumerate(cols):
            f, a = b["for"][i][j], b["against"][i][j]
            if f or a:
                dark = abs(f - a) > 0.55 * top
                ax.text(
                    x,
                    y,
                    (f"+{f}" if f else "") + (" " if f and a else "") + (f"−{a}" if a else ""),
                    ha="center",
                    va="center",
                    fontsize=7.5,
                    color="white" if dark else "black",
                )
            if f and a:
                for ec, lw in (
                    ("white", 4.6),
                    (BOTH, 2.6),
                ):  # white under the purple, so it shows on a dark cell
                    ax.add_patch(
                        __import__("matplotlib").patches.Rectangle(
                            (x - 0.44, y - 0.44), 0.88, 0.88, fill=False, ec=ec, lw=lw, zorder=4
                        )
                    )
    ax.set_xticks(
        range(len(cols)), [b["col_names"][j] for j in cols], rotation=40, ha="left", fontsize=7.5
    )
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)), [b["row_names"][i] for i in rows], fontsize=7.5)
    ax.set_xticks([x - 0.5 for x in range(1, len(cols))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(rows))], minor=True)
    ax.grid(which="minor", color="#dddddd", lw=0.5)
    ax.tick_params(which="both", length=0)
    fig.suptitle(
        f"{scope.label}: {b['rows']} (rows) × {b['cols']} (columns), {scope.tier_text}\n"
        f"+ statements where the row {b['for_verb']} the column (grey)\n"
        f"− statements where the row {b['against_verb']} the column (orange)\n"
        "darker: bigger difference between the two   purple border: told both ways   blank: not told",
        fontsize=8.5,
        x=0.01,
        ha="left",
    )
    fig.tight_layout(rect=(0, 0, 0.93, 1 - 0.75 / fig.get_figheight()))
    return fig


def balance(scope, layer=None, *, tier: int | None = 1, root: str | Path = "."):
    """For each node of `layer`: paths that tell it in favour (right, grey) and against (left, orange), on the side
    of the layer before it and on the side of the layer after it."""
    scope, layer = _given(scope, layer, tier, root)
    sides = []
    for b in scope.blocks:
        if b["rows"] == b["cols"]:
            continue
        art = lambda w: ("an " if w[0] in "aeiou" else "a ") + w
        if b["cols"] == layer:  # the layer before: this layer is the columns
            sides.append(
                (
                    (
                        f"{art(b['rows'])} {b['for_verb']} it",
                        f"{art(b['rows'])} {b['against_verb']} it",
                    ),
                    {
                        n: (sum(r[j] for r in b["for"]), sum(r[j] for r in b["against"]))
                        for j, n in enumerate(b["col_names"])
                    },
                )
            )
        if b["rows"] == layer:
            sides.append(
                (
                    (
                        f"it {b['for_verb']} {art(b['cols'])}",
                        f"it {b['against_verb']} {art(b['cols'])}",
                    ),
                    {
                        n: (sum(b["for"][i]), sum(b["against"][i]))
                        for i, n in enumerate(b["row_names"])
                    },
                )
            )
    names = sorted(
        {n for _, d in sides for n, (f, a) in d.items() if f or a},
        key=lambda n: (-sum(sum(d.get(n, (0, 0))) for _, d in sides), n),
    )
    fig = _fig(3.2 + 4.6 * len(sides), 1.5 + 0.3 * max(1, len(names)))
    reach = max(
        [1] + [v for _, d in sides for n in names for v in d.get(n, (0, 0))]
    )  # one scale for both panels
    for k, ((good, bad), d) in enumerate(sides):
        ax = fig.add_subplot(1, len(sides), k + 1)
        ys = range(len(names))
        ax.barh(ys, [d.get(n, (0, 0))[0] for n in names], color=FOR, height=0.7)
        ax.barh(ys, [-d.get(n, (0, 0))[1] for n in names], color=AGAINST, height=0.7)
        ax.axvline(0, color="black", lw=0.6)
        ax.set_yticks(ys, names if k == 0 else [""] * len(names), fontsize=7.5)
        ax.invert_yaxis()
        for y, n in zip(ys, names):
            f, a = d.get(n, (0, 0))
            if f:
                ax.text(f + 0.02 * reach, y, str(f), va="center", ha="left", fontsize=7, color=FOR)
            if a:
                ax.text(
                    -a - 0.02 * reach, y, str(a), va="center", ha="right", fontsize=7, color=AGAINST
                )
        ax.set_xlim(-1.15 * reach - 0.5, 1.15 * reach + 0.5)
        gap = next(g for g in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000) if reach / g <= 5)
        ticks = [v for k in range(0, reach + 1, gap) for v in ({k, -k})]
        ax.set_xticks(ticks, [abs(v) for v in ticks], fontsize=7)
        ax.set_title(f"← {bad}", fontsize=8, color=AGAINST, loc="left")
        ax.set_title(f"{good} →", fontsize=8, color=FOR, loc="right")
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(length=0)
    fig.suptitle(
        f'{scope.label}: each row is {art(layer)} ("it"), {scope.tier_text}; the bars count statements',
        fontsize=8.5,
        x=0.01,
        ha="left",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return fig


def within(scope, layer=None, *, tier: int | None = 1, root: str | Path = "."):
    """Which nodes of `layer` reinforce (grey) or pull against (orange) each other? Only nodes with such an edge are
    drawn, on a circle; a line's width grows with the paths that tell it."""
    scope, layer = _given(scope, layer, tier, root)
    b = scope.block(layer, layer)
    pairs = [x for x in matrices.entries([b])]
    names = sorted({n for x in pairs for n in (x["from"], x["to"])})
    dropped = 0
    if scope.tier_of(layer):
        dropped = sum(
            any(
                TBOX.edge_types[t].within_layer
                and scope.type_of(a) == layer
                and scope.to.get(a, a) == scope.to.get(c, c)
                for a, t, c in s.hops
            )
            for s in scope.statements
        )
    side = max(5.2, 0.34 * len(names)) if names else 1.6
    fig = _fig(side + 4.4, side)
    ax = fig.add_subplot(111)
    ax.axis("off")
    title = (
        f"{scope.label}: {scope_mod.plural(layer)}, {scope.tier_text}\n{b['for_verb']} (grey), {b['against_verb']} (orange); "
        "line width and number: statements"
    )
    if not names:
        ax.text(0.5, 0.4, "no edge within this layer in this scope", ha="center", fontsize=9)
    pos = {
        n: (
            math.cos(2 * math.pi * i / max(1, len(names)) + math.pi / 2),
            math.sin(2 * math.pi * i / max(1, len(names)) + math.pi / 2),
        )
        for i, n in enumerate(names)
    }
    top = max((max(x["for"], x["against"]) for x in pairs), default=1)
    for x in pairs:
        (x0, y0), (x1, y1) = pos[x["from"]], pos[x["to"]]
        # told both ways: draw the two lines side by side, each a little to one side of the straight line
        wide = {n: 0.8 + min(0.9 * n, 9 * n / top) for n in (x["for"], x["against"])}  # in points
        apart = (wide[x["for"]] + wide[x["against"]]) / 4 / 72 * 2.5 / side + 0.006
        both = apart if x["for"] and x["against"] else 0.0
        length = math.hypot(x1 - x0, y1 - y0) or 1.0
        px, py = -(y1 - y0) / length, (x1 - x0) / length
        for count, colour, shift in ((x["for"], FOR, -both), (x["against"], AGAINST, both)):
            if count:
                ax.plot(
                    [x0 + px * shift, x1 + px * shift],
                    [y0 + py * shift, y1 + py * shift],
                    color=colour,
                    lw=wide[count],
                    solid_capstyle="round",
                    zorder=1,
                )
                if (
                    len(pairs) <= 30
                ):  # the count, at a place along the line that differs from its neighbours'
                    at = (0.3, 0.42, 0.56)[pairs.index(x) % 3]
                    ax.text(
                        x0 + (x1 - x0) * at + px * shift * 2.5,
                        y0 + (y1 - y0) * at + py * shift * 2.5,
                        str(count),
                        fontsize=7,
                        color=colour,
                        ha="center",
                        va="center",
                        zorder=3,
                        bbox={
                            "boxstyle": "round,pad=0.12",
                            "facecolor": "white",
                            "edgecolor": "none",
                        },
                    )
    for n, (x, y) in pos.items():
        ax.plot([x], [y], "o", color="white", mec="#222222", ms=6, zorder=2)
        ax.text(
            x * 1.08,
            y * 1.08,
            n,
            ha="left" if x > 0.05 else "right" if x < -0.05 else "center",
            va="center" if abs(y) < 0.93 else "bottom" if y > 0 else "top",
            fontsize=7.5,
        )
    if names:
        ax.set_aspect("equal")
        ax.set_xlim(-1.25 * (side + 4.4) / side, 1.25 * (side + 4.4) / side)
        ax.set_ylim(-1.25, 1.25)
    alone = len(set(b["row_names"]) - set(names)) if names else 0
    left = []
    if dropped:
        word = "statement" if dropped == 1 else "statements"
        left.append(f"{dropped} {word} joining two {scope_mod.plural(layer)} of the same category")
    if alone:
        left.append(f"{alone} {layer if alone == 1 else scope_mod.plural(layer)} with no such link")
    note = "\nnot drawn: " + " and ".join(left) + "." if left else ""
    fig.suptitle(title + note, fontsize=8.5, x=0.01, ha="left")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1 - (0.5 + 0.17 * bool(note)) / side)
    return fig


def _shape_counts(scope: Scope) -> dict[str, int]:
    d: dict[str, int] = {}
    for p in scope.paths:
        k = p.shape(scope.type_of)
        d[k] = d.get(k, 0) + 1
    return dict(sorted(d.items(), key=lambda kv: (-kv[1], kv[0])))


def shapes(scope=None, *, top: int = 14, root: str | Path = "."):
    """What shapes do the statements take? One bar per shape (the path by node type), most common first; orange
    when the shape has a hop against."""
    scope = scope if isinstance(scope, Scope) else scope_mod.whole(root)
    d = _shape_counts(scope)
    items = list(d.items())[:top]
    rest = sum(d.values()) - sum(n for _, n in items)
    against = {e.verb for e in TBOX.edge_types.values() if e.sense == "against"}
    fig = _fig(9.5, 1.0 + 0.3 * max(1, len(items)))
    ax = fig.add_subplot(111)
    ys = range(len(items))
    ax.barh(
        ys,
        [n for _, n in items],
        color=[AGAINST if any(v in s for v in against) else FOR for s, _ in items],
        height=0.7,
    )
    ax.set_yticks(ys, [s for s, _ in items], fontsize=7.5)
    ax.invert_yaxis()
    for y, (_, n) in zip(ys, items):
        ax.text(n + 0.15, y, str(n), va="center", fontsize=7.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, labelsize=7)
    fig.suptitle(
        f"{scope.title}: {sum(d.values())} statements, each counted once, in {len(d)} kinds"
        + (
            f"\n(the {len(d) - len(items)} rarest kinds, {rest} statements, are not shown)"
            if rest
            else ""
        )
        + "; orange: at least one of its links is told against",
        fontsize=8.5,
        x=0.01,
        ha="left",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return fig


def tree(
    scope: Scope,
    layer: str,
    *,
    depth: int | None = None,
    under: str | None = None,
    prune: bool = True,
):
    """Where do the nodes of `layer` sit, and how many of the scope's narratives reach each? Wide categories on
    the left, narrower ones to the right; a dot's area and the number beside it are the narratives that reach the
    node or anything under it. `depth` cuts the drawing below that tier; `under` draws one branch. With `prune`,
    nodes the scope does not reach are left out."""
    fig = tiers.draw_trees(scope.forest(layer, prune=prune), tier=depth, under=under)
    h = fig.get_figheight() + 0.5  # room above the tier headings for the title
    fig.set_figheight(h)
    fig.subplots_adjust(top=1 - 0.5 / h)
    fig.suptitle(
        f"{scope.label}: {layer}"
        + (f" under {under}" if under else "")
        + "; the number is the narratives that reach the node (one narrative can reach several, so the "
        "numbers do not add up)",
        fontsize=8.5,
        x=0.01,
        y=1 - 0.08 / h,
        ha="left",
        va="top",
    )
    return _shown(fig, dpi=80)


# ---- text -----------------------------------------------------------------------------------------------------


def size(scope: Scope) -> str:
    """How much is there? Narratives, statements, the items of each layer and the steps of each verb."""
    hops = collections.Counter(t for p in scope.paths for t in p.types)
    unit = "links told" if scope.links else "statements"
    rows = [
        ("narratives", len(scope.narratives)),
        (unit, len(scope.statements)),
        (
            f"{unit} with something the coder supplied",
            sum(scope_mod.IMPUTED in s.note for s in scope.statements),
        ),
    ]
    rows += [(f"{scope_mod.plural(layer)}", len(scope.nodes[layer])) for layer in TBOX.layers]
    rows += [
        (f"steps {'against' if e.conflict else 'in favour'}: {e.verb}", hops[e.slug])
        for e in TBOX.edge_types.values()
    ]
    return Text(
        "\n".join(
            [f"**{scope.title}**", "", "| what | count |", "|---|---|"]
            + [f"| {k} | {v} |" for k, v in rows]
            + [
                "",
                (
                    "_A step is one link of a statement. A statement with three items has two steps, so there are "
                    "more steps than statements._"
                ),
            ]
        )
    )


def narrative(scope: Scope, *, limit: int = 3) -> str:
    """The narratives as written: each narrative and, under it, its statements with their notes."""
    out = []
    names = scope.narratives
    for name in names[:limit]:
        n = scope.g.narrative(name)
        text = (Path(scope.g.root) / n.path).read_text(encoding="utf-8")
        body = text.split("---", 2)[2].strip() if text.startswith("---") else text.strip()
        body = re.sub(
            r"(?m)^(#+ )", r"##\1", body
        )  # the narrative's own headings sit under its name
        out += [f"### {name}", "", body, ""]
    if len(names) > limit:
        out.append(f"_{len(names) - limit} more narratives are not shown._")
    return Text("\n".join(out))


def listing(scope: Scope, *, limit: int = 30) -> str:
    """The statements as sentences, as coded, each with its note and its narrative."""
    out = [
        f"**{scope.label}**: {len(scope.statements)} {'links told' if scope.links else 'statements'}"
        + ("; under each link is the note of the statement it comes from" if scope.links else ""),
        "",
    ]
    for s in scope.statements[:limit]:
        out.append(f"- {s.sentence}")
        if s.note:
            out.append(f"  {s.note}")
        out.append(f"  in [[{s.narrative}]]")
    if len(scope.statements) > limit:
        what = "links" if scope.links else "statements"
        out += ["", f"_{len(scope.statements) - limit} more {what} are not shown._"]
    return Text("\n".join(out))


def reach(scope: Scope) -> str:
    """At which layer do statements start (rows) and end (columns)?"""
    c = collections.Counter(
        (scope.type_of(p.nodes[0]), scope.type_of(p.nodes[-1])) for p in scope.paths
    )
    layers = list(TBOX.layers)
    out = [
        f"**{scope.title}**",
        "",
        "| starts at \\ ends at | " + " | ".join(layers) + " | all |",
        "|---|" + "---|" * (len(layers) + 1),
    ]
    for a in layers:
        row = [c[(a, b)] for b in layers]
        out.append(
            f"| **{a}** | " + " | ".join(str(x) if x else "" for x in row) + f" | {sum(row)} |"
        )
    return Text("\n".join(out))


# ---- kept from before the scopes: one row per narrative, so only for a small vault ---------------------------


def coverage(*, root: str | Path = "."):
    """Where do each narrative's statements start? Per narrative, with its kind: statements that start at a
    stakeholder (dark) and that start at a concern or lower (light). Neither is a fault: a concern needs no named
    holder, and architectures are expected to start at the concern. The number after the bar is how many nodes of the narrative's statements are stubs with `imputed`
    notes (statements whose note starts `Imputed`)."""
    g = load(root)
    rows = []
    kinds = {nar.name: nar.kind for nar in g.narratives}  # shown as a label, not branched on
    for n in g.narratives:
        with_s = sum(g.node(s.nodes[0]).type == TBOX.layers[0] for s in n.statements)
        rows.append(
            (
                n.name,
                with_s,
                len(n.statements) - with_s,
                sum(s.note.startswith("Imputed") for s in n.statements),
            )
        )
    rows.sort(key=lambda r: -(r[1] + r[2]))
    fig = _fig(9.5, 1.0 + 0.3 * max(1, len(rows)))
    ax = fig.add_subplot(111)
    ys = range(len(rows))
    ax.barh(ys, [r[1] for r in rows], color="#222222", height=0.7, label="starts at a stakeholder")
    ax.barh(
        ys,
        [r[2] for r in rows],
        left=[r[1] for r in rows],
        color="#bdbdbd",
        height=0.7,
        label="starts at a concern or lower",
    )
    for y, r in zip(ys, rows):
        ax.text(r[1] + r[2] + 0.2, y, f"{r[3]} imputed", va="center", fontsize=7.5, color=BOTH)
    ax.set_yticks(ys, [f"{r[0][:50]} ({kinds.get(r[0]) or 'no kind'})" for r in rows], fontsize=7.5)
    ax.invert_yaxis()
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, labelsize=7)
    fig.suptitle(
        "where each narrative's statements start (its kind in brackets); purple text: statements marked as imputed",
        fontsize=8.5,
        x=0.01,
        ha="left",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return fig
