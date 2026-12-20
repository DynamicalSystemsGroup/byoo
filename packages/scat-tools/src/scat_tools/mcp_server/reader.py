"""The reader's server: a coded vault served for exploring, and nothing else.

Every tool reads. None writes, none consults the project stage, and none is a coding act. The tools take the same
scope and plot names as `scat_tools.scope`, `scat_tools.plots` and a report outline, so a question asked in a chat
can be repeated in a notebook. Each tool returns text a chat can show as it is; a plot adds its picture only when
asked, because not every chat shows pictures.
"""

from __future__ import annotations

import collections
import re
from dataclasses import replace
from pathlib import Path

from mcp.server.fastmcp import FastMCP, Image
from mcp.types import CallToolResult, TextContent

from scat_tools import plots, report, scope, tiers
from scat_tools.tbox import TBOX
from scat_tools.vault import read_mode

DATA_LIMIT = 30000  # characters of data rows in one answer; the built report holds every row
LIMIT = 14000  # characters of one answer; a chat with a small context still has room to think
TOOLS = ("overview", "find", "item", "narrative", "statements", "plot", "follow", "report_section")
SCOPES = ("whole", "narrative", "trace", "evidence", "sense", "cites")

RULES = """This server lets a reader explore a coded vault. It cannot change anything.

How the vault is built: what people said was written up from source material as narratives, and each narrative was
coded into statements. A statement is a short path through four layers: stakeholder (who), concern (why),
affordance (what someone can do), technology (how). Items sit under wider categories.

Rules for the assistant:
- Report only what a tool returned in this conversation. Do not answer from memory of the subject.
- Keep item names exactly as returned, and keep the link words (holds, threatens, is addressed by, ...) as they
  are. "Told against" describes a link; it never means someone argued against a statement.
- A note that says "Imputed:" marks something the coder supplied and the narrative did not say in words. Say so
  when you report it.
- A count is a count of statements or narratives in this vault. It is not a measure of how common something is in
  the world.
- Readings in the report are the author's interpretation of a plot. Quote or summarise them as such.
- Where the vault forbids naming contributors, name no person.
- For a picture, call `plot` or `report_section` with `picture` true, one picture a call. The picture comes back
  attached and the chat shows it: write no link or file name for it, and say what it shows from the numbers
  returned with it. When the reader asks to draw, show or plot something, make the picture call first; rows as
  CSV or JSON are a further call with `data`, and they come without a picture.
- A part of the data is a scope of `plot`. One item, or one category and all under it, is `trace`: the graph
  around it, every link reached from it, in whichever statement the link was told. The data is the graph, so
  this is the answer to "show me X" and to "X and everything under it". `statements_only` cuts a trace down to
  the statements that name the item: pass it only when the reader asks, in those words, for only the statements
  that name something. One narrative is the scope `narrative`. Find the item or category with `find` and pass its name. Do not pick narratives by hand and do
  not put rows together yourself: the rows come from `plot` with `data`.
- Start with `overview`. Use `find` to turn the reader's words into item names before calling other tools.
"""


def _front(path: Path) -> dict[str, str]:
    """The simple `key: value` lines of a page's frontmatter."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    out = {}
    for line in text.split("---", 2)[1].splitlines():
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if m:
            v = m.group(2).strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1].replace('\\"', '"')
            out[m.group(1)] = v
    return out


def _body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return (text.split("---", 2)[2] if text.startswith("---") else text).strip()


SHOWN = (
    "The picture is attached to this result and the chat shows it as it is. It has no link and no file name: "
    "write none, and do not draw it again yourself.\n\n"
)
NO_PICTURE = ("size", "start-and-end", "narrative", "statements")  # these plots are text


def _nothing(rows, at_least) -> str:
    """Why a network has no line to draw, and what to change."""
    most = max((int(r["in_favour"]) + int(r["against"]) for r in rows), default=0)
    if not most:
        return "There is nothing to draw here, so no picture was made.\n\n"
    return (
        f"No link here is told by {at_least} statements or more (the most is {most}), so no picture was made. "
        "Call again with a lower `at_least`, or read wider categories (`tier` 1), where links add up.\n\n"
    )


def _cap(text: str, limit: int = LIMIT) -> str:
    if len(text) <= limit:
        return text
    cut = text.rfind("\n", 0, limit)
    return (
        text[: cut if cut > 0 else limit]
        + "\n\n_The answer was cut here to keep it short. Narrow the question, or ask for the next part with `offset`._"
    )


def find_outline(root: Path, given: str | None = None) -> Path | None:
    """The report outline of a vault: the one named, else `report/report.yaml`, else the only `views/*/report.yaml`."""
    if given:
        p = Path(given)
        p = p if p.is_absolute() else root / p
        return p if p.is_file() else None
    if (root / "report" / "report.yaml").is_file():
        return root / "report" / "report.yaml"
    found = sorted(root.glob("views/*/report.yaml"))
    return found[0] if len(found) == 1 else None


def _scope(root: Path, kind: str, value: str | None):
    """(an outline's scope spec, the scope) from a kind and a value."""
    if kind in ("through", "branch"):
        raise ValueError(
            f"`{kind}` is not a scope of `plot`; an item or a category is `trace`, with `statements_only` true "
            "only when the reader asked for only the statements that name it"
        )
    if kind not in (*SCOPES, "named"):
        raise ValueError(f"`{kind}` is not a scope; the scopes are: {', '.join(SCOPES)}")
    if kind == "whole":
        return "whole", scope.whole(root)
    if not value:
        raise ValueError(f"the scope `{kind}` needs `value`")
    if kind == "cites":
        return {"narratives": {"cites": value}}, scope.narratives(cites=value, root=root)
    made = {
        "narrative": lambda: scope.narrative(value, root),
        "trace": lambda: scope.trace(value, root),
        "named": lambda: scope.branch(value, root),
        "evidence": lambda: scope.evidence(value, root),
        "sense": lambda: scope.sense(value, root=root),
    }
    return {"branch" if kind == "named" else kind: value}, made[kind]()


def build(vault: str | Path, outline: str | None = None, **settings) -> FastMCP:
    """The reader's server for the vault folder `vault`, read afresh on each call: the reading tools and nothing
    else, whatever stage the project is in."""
    mcp = FastMCP("scat-reader", instructions=RULES, **settings)
    register(mcp, vault, outline)
    return mcp


def _numbered(text: str) -> str:
    """The text with the items of its `Statements` section numbered from 1, as `remove_statement` counts them."""
    out, n, inside = [], 0, False
    for line in text.split("\n"):
        if line.startswith("#"):
            inside = line.lstrip("#").strip().casefold() == "statements"
        elif inside and line.startswith("- "):
            n += 1
            line = f"{n}. {line[2:]}"
        out.append(line)
    return "\n".join(out)


def register(mcp: FastMCP, vault: str | Path, outline: str | None = None) -> None:
    """Add the reading tools to a server. The coder's server adds them too, and offers them by stage."""
    root = Path(vault).resolve()

    def _say(run) -> str:
        """An answer, or the reason there is none, as text: a reader's tool never raises at the chat."""
        try:
            return _cap(str(run()))
        except (ValueError, report.OutlineError, KeyError, FileNotFoundError) as e:
            return f"No answer: {e}. Use `find` to look up an item or narrative name, or `overview` to see what there is."

    def _whole():
        return scope.whole(root)

    def _node(s, name: str):
        n = s.g.node(name)
        if n is None:
            raise ValueError(f"no item is named `{name}`")
        return n

    def _narrative(s, name: str):
        n = s.g.narrative(name)
        if n is None:
            raise ValueError(f"no narrative is named `{name}`")
        return n

    @mcp.tool(
        structured_output=False,
        description="Start here. What this vault holds: how many narratives and statements, the four layers and "
        "the widest categories of each with how many narratives reach them, the link words, the sections of the "
        "report, and the rules for reading. Reads only.",
    )
    def overview() -> str:
        def run():
            s = _whole()
            out = [
                RULES,
                f"Naming contributors in this vault: {read_mode(root) or 'not declared'}.",
                "",
                str(plots.size(s)),
                "",
            ]
            out += [
                "## How the coding works",
                "",
                report.ontology_says(),
                "",
                "## The widest categories",
                "",
            ]
            for layer in TBOX.layers:
                out.append(f"**{layer}**")
                for t in tiers.forest(layer, root=root):
                    if t["narratives"]:
                        out.append(
                            f"- `{t['name']}` ({len(t['narratives'])} narratives): {t.get('title') or ''}"
                        )
                out.append("")
            o = find_outline(root, outline)
            if o:
                out += ["## The report", ""]
                for sec in report.read(o)["sections"]:
                    out.append(
                        f"- `{sec['id']}`: {sec['title']}"
                        + (f" {sec['question']}" if sec.get("question") else "")
                    )
                out += ["", "Read a section with `report_section`."]
            return "\n".join(out)

        return _say(run)

    @mcp.tool(
        structured_output=False,
        description="Look up names. Finds items (stakeholders, concerns, affordances, technologies) and narratives "
        "whose name, title or one-line description contains every word of `text`. `layer` limits it to one "
        "layer, or to `narrative` for narratives. Returns names to pass to the other tools. Reads only.",
    )
    def find(text: str, layer: str | None = None, limit: int = 25) -> str:
        def run():
            s = _whole()
            words = [w for w in re.split(r"[\s\-]+", text.lower()) if w]
            if not words:
                raise ValueError("give some text to look for")
            hits = []
            pages = (
                [(n.name, n.type, n.title, n.path) for ns in s.g.nodes.values() for n in ns]
                if layer != "narrative"
                else []
            )
            if layer in (None, "narrative"):
                pages += [(n.name, "narrative", n.title, n.path) for n in s.g.narratives]
            for name, kind, title, path in pages:
                if layer and kind != layer:
                    continue
                desc = _front(root / path).get("description", "")
                hay_name, hay = (
                    name.replace("-", " "),
                    f"{name.replace('-', ' ')} {title or ''} {desc}".lower(),
                )
                if all(w in hay for w in words):
                    hits.append((0 if all(w in hay_name for w in words) else 1, kind, name, desc))
            hits.sort()
            out = [f"{len(hits)} found for `{text}`" + (f" in {layer}" if layer else "") + "."]
            out += [f"- `{name}` ({kind}): {desc}" for _, kind, name, desc in hits[:limit]]
            if len(hits) > limit:
                out.append(f"_{len(hits) - limit} more are not shown; add a word or a layer._")
            return "\n".join(out)

        return _say(run)

    @mcp.tool(
        structured_output=False,
        description="One item (a stakeholder, concern, affordance or technology, or a category of them): its "
        "definition, the categories above it, what sits under it, what each narrative says about it, and the "
        "items it is linked to with counts. Reads only.",
    )
    def item(name: str) -> str:
        def run():
            s = _whole()
            n = _node(s, name)
            front = _front(root / n.path)
            chain = s._chains.get(name, (name,))
            kids = sorted(k for k, c in s._chains.items() if len(c) > 1 and c[-2] == name)
            near = scope.neighbourhood(name, root=root)
            out = [
                f"# {n.title or name} (`{name}`, {n.type})",
                "",
                front.get("description", ""),
                "",
            ]
            out.append(
                "Sits under: "
                + (" > ".join(f"`{c}`" for c in chain[:-1]) or "nothing; it is a widest category")
            )
            if kids:
                out.append(
                    f"Under it ({len(kids)}): "
                    + ", ".join(f"`{k}`" for k in kids[:40])
                    + (" ..." if len(kids) > 40 else "")
                )
            under = scope.branch(name, root=root) if kids else near
            out.append(
                f"Named itself in {len(near.statements)} statements of {len(near.narratives)} narratives"
                + (
                    f"; with everything under it, {len(under.statements)} statements of {len(under.narratives)} narratives."
                    if kids
                    else "."
                )
            )
            links = collections.Counter()
            for x in near.statements:
                for a, t, b in x.hops:
                    verb = TBOX.edge_types[t].verb
                    if a == name:
                        links[f"{verb} `{b}`"] += 1
                    elif b == name:
                        links[f"`{a}` {verb} it"] += 1
            if links:
                out += ["", "## Linked to", ""] + [f"- {k}: {v}" for k, v in links.most_common(30)]
                if len(links) > 30:
                    out.append(
                        f"_{len(links) - 30} more links; see them with `statements` and `through`._"
                    )
            body = _body(root / n.path)
            if body:
                out += ["", "## On its page", "", plots.dress(body)]
            return "\n".join(out)

        return _say(run)

    @mcp.tool(
        structured_output=False,
        description="One narrative as written: where it comes from, its text, and the statements it was coded "
        "into, each with the note it rests on. Reads only.",
    )
    def narrative(name: str) -> str:
        def run():
            s = _whole()
            n = _narrative(s, name)
            front = _front(root / n.path)
            head = [f"# {front.get('title') or name} (`{name}`)", "", front.get("description", "")]
            head += [
                ", ".join(f"{k}: {front[k]}" for k in ("kind", "claim_type") if front.get(k)),
                "",
            ]
            return "\n".join(head) + _numbered(plots.dress(_body(root / n.path)))

        return _say(run)

    @mcp.tool(
        structured_output=False,
        description="List statements as sentences, each with its note and its narrative. Narrow with any of: "
        "`through` (an item the statement names), `under` (a category: anything under it), `narrative` (one "
        "narrative), `link` (a link word such as `threatens` or `is addressed by`), `sense` (`for` or `against`), "
        "`imputed` (true: the coder supplied something; false: told in the words), `text` (words the sentence "
        "or its note contains). `offset` and `limit` page through a long list. Reads only.",
    )
    def statements(
        through: str | None = None,
        under: str | None = None,
        narrative: str | None = None,
        link: str | None = None,
        sense: str | None = None,
        imputed: bool | None = None,
        text: str | None = None,
        offset: int = 0,
        limit: int = 30,
    ) -> str:
        def run():
            s = _whole()
            if narrative:
                _narrative(s, narrative)
            said = [
                f"{k} {v}"
                for k, v in (
                    ("through", through),
                    ("under", under),
                    ("in", narrative),
                    ("link", link),
                    ("sense", sense),
                    ("imputed", imputed),
                    ("text", text),
                )
                if v is not None
            ]
            s = s.where(
                through=through,
                under=under,
                narrative=narrative,
                verb=link,
                sense=sense,
                imputed=imputed,
                label=", ".join(said) or "all statements",
            )
            found = s.statements
            if text:
                words = text.lower().split()
                found = tuple(
                    x for x in found if all(w in f"{x.sentence} {x.note}".lower() for w in words)
                )
            total, start = len(found), max(0, offset)
            page = replace(s, statements=found[start : start + max(1, limit)])
            out = str(plots.listing(page, limit=max(1, limit))).split("\n", 1)[1]
            return (
                f"**{s.label}**: {total} statements; showing {start + 1} to {min(total, start + max(1, limit))}.\n"
                + plots.dress(out)
            )

        return _say(run)

    def _data(rows: list[dict], form: str, about: str) -> str:
        """Rows as CSV or JSON text under one line saying what they are; cut at whole rows when too long for a chat."""
        if form not in ("csv", "json"):
            raise ValueError("`data` is `csv` or `json`")
        keep = rows
        while (
            keep
            and len(report.as_csv(keep) if form == "csv" else report.as_json(keep)) > DATA_LIMIT
        ):
            keep = keep[: max(1, len(keep) * 3 // 4)]
        body = report.as_csv(keep) if form == "csv" else report.as_json(keep)
        note = (
            f"{len(rows)} rows."
            if len(keep) == len(rows)
            else (
                f"The first {len(keep)} of {len(rows)} rows: the rest are too long for a chat. The built "
                "report holds every row, in its `data` folder."
            )
        )
        return f"{about} {note}\n\n```{form}\n{body}```"

    def _plot(
        name: str,
        kind: str,
        value: str | None,
        tier: int | None,
        layer: str | None,
        picture: bool,
        data: str | None = None,
        **opts,
    ):
        spec, s = _scope(root, kind, value)
        entry = {"plot": name, "at": tier if tier else "coded"}
        if layer:
            entry["layer"] = layer
        entry |= {k: v for k, v in opts.items() if v is not None}
        if (
            name == "categories"
        ):  # a tree of every item is too tall to read: draw down to one level under `tier`
            entry["depth"] = (tier or 1) + 1
            entry["at"] = "coded"
        it = report.plan(
            {"sections": [{"id": "q", "title": "q", "scope": spec, "plots": [entry]}]}
        )[0]
        at = s.at(tier if tier and name != "categories" else None)
        named = (
            " This is the statement view: only the statements that name it. For the graph around it, with links "
            "told in any statement, call again without `statements_only`."
            if kind == "named"
            else ""
        )
        text = "\n\n".join(
            [
                f"## {it.heading}",
                report._scope_says(spec, s) + f" Read at: {at.tier_text}." + named,
                f"{it.plot.purpose} How to read it: {report.GUIDES[it.name]}",
                report.facts(it, at),
            ]
        )
        if opts_data := (data or "").strip().lower():
            return _data(
                report.data(it, at),
                opts_data,
                f"{it.heading}. {report._scope_says(spec, s)} Read at: {at.tier_text}.",
            ), None
        if not picture:
            return _cap(plots.dress(text)), None
        if it.name in NO_PICTURE:
            return _cap(plots.dress("This plot is text, so it has no picture.\n\n" + text)), None
        rows = report.data(it, at) if it.name == "network" else []
        if it.name == "network" and not any(r["drawn"] for r in rows):
            return _cap(plots.dress(_nothing(rows, opts.get("at_least")) + text)), None
        args = [at] + ([layer] if it.plot.layer else [])
        more = (
            {"at_least": opts["at_least"]} if it.name == "network" and opts.get("at_least") else {}
        )
        if it.name == "categories":
            more = {"depth": entry["depth"]}
        fig = getattr(plots, it.plot.call)(*args, **more)
        png = fig._repr_png_() if hasattr(fig, "_repr_png_") else None
        return _cap(plots.dress(SHOWN + text)), png

    @mcp.tool(
        structured_output=False,
        description="One plot of one scope, as the numbers behind it (and its picture with `picture` true). "
        f"`plot`: one of {', '.join(report.PLOTS)}. The scope is `scope` with `value`: `whole`; `narrative` "
        "(a narrative's name); `trace` (an item, or a category and all under it: every link reached from it "
        "up to the stakeholders and down to the technologies, in whichever statement it was told); `evidence` (`told`, `imputed`, or a mark in the notes); `sense` (`for`, `against` or "
        "`contested`); `cites` (text a narrative's source line contains, such as a file name). `tier`: 1 reads "
        "items as their widest categories, 2 one step narrower; leave it out for items as coded. "
        "grid, balance, inside-a-layer and categories need `layer` (stakeholder, concern, affordance or "
        "technology). categories shows the widest categories and one level under them (with `tier` 2, two levels). For network, `at_least` leaves out lines told by fewer statements, to thin a crowded picture; as coded few "
        "links are told more than once or twice, so use it with `tier` 1 or 2. `data`: `csv` or `json` gives the "
        "plot's rows as data, in place of the description. For a picture pass `picture` true, one picture a call; "
        "it comes back attached, with the numbers as text. `statements_only` (with `trace`): leave it false; true "
        "keeps only the statements that name the item or something under it and drops links told elsewhere, for "
        "a reader who asks for exactly that. To draw a plot of the report as the report drew it, "
        "use `report_section` with `picture`. Reads only.",
    )
    def plot(
        plot: str,
        scope: str = "whole",
        value: str | None = None,
        tier: int | None = None,
        layer: str | None = None,
        picture: bool = False,
        data: str | None = None,
        at_least: int | None = None,
        statements_only: bool = False,
    ) -> CallToolResult:
        try:
            if statements_only and scope != "trace":
                raise ValueError("`statements_only` goes with the scope `trace`")
            text, png = _plot(
                plot,
                "named" if statements_only else scope,
                value,
                tier,
                layer,
                picture,
                data,
                at_least=at_least if plot == "network" else None,
            )
        except (ValueError, report.OutlineError, KeyError) as e:
            text, png = f"No answer: {e}. Call `overview` for the scopes, plots and layers.", None
        content = [TextContent(type="text", text=text)]
        if png:
            content.insert(0, Image(data=png, format="png").to_image_content())
        return CallToolResult(content=content)

    @mcp.tool(
        structured_output=False,
        description="Follow one item through the layers: every link reached from it, up toward the stakeholders "
        "and down toward the technologies, as counts between items read at `tier` (1 is the widest categories; "
        "leave it out for items as coded, which can be long). For the statements themselves use `statements` "
        "with `through`. Reads only.",
    )
    def follow(name: str, tier: int | None = 1) -> str:
        def run():
            _node(_whole(), name)
            return _plot("network", "trace", name, tier, None, False)[0]

        return _say(run)

    @mcp.tool(
        structured_output=False,
        description="One section of the vault's report. Without `plot`: the section's question and, for each "
        "numbered plot, the author's reading under it and what the author judged was not said. With `plot` (a "
        "number from that list): the numbers that plot was built from, exactly as the report drew it, to hold a "
        "reading against; with `data` (`csv` or `json`) too, those numbers as rows of data; with `picture` true, "
        "the plot's picture as the report drew it, attached, with its numbers (for a network, `at_least` draws "
        "it again with only the links told that many times or more). `section` is an id from `overview`. "
        "Reads only.",
    )
    def report_section(
        section: str,
        plot: int | None = None,
        data: str | None = None,
        picture: bool = False,
        at_least: int | None = None,
    ) -> CallToolResult:
        shot: list[bytes] = []

        def run():
            o = find_outline(root, outline)
            if o is None:
                raise ValueError("this vault has no report outline")
            doc = report.read(o)
            sec = next((x for x in doc["sections"] if x["id"] == section), None)
            if sec is None:
                raise ValueError(
                    f"no section `{section}`; the sections are: {', '.join(x['id'] for x in doc['sections'])}"
                )
            items = [i for i in report.plan(doc) if i.section["id"] == section]
            if plot is not None:
                if not 1 <= plot <= len(items):
                    raise ValueError(f"section `{section}` has plots 1 to {len(items)}")
                it = items[plot - 1]
                if at_least and it.name == "network":
                    it = replace(it, given=it.given | {"at_least": at_least})
                s, read_at = report._scope_of(o, doc, it)
                if data:
                    about = f"{sec['title']}: plot {plot}, {it.heading}. {report._scope_says(it.section.get('scope'), s)} Read at: {read_at.title}."
                    return plots.dress(_data(report.data(it, read_at), data.strip().lower(), about))
                numbers = report.facts(it, read_at)
                out = [
                    f"# {sec['title']}: plot {plot}, {it.heading}",
                    "",
                    report._scope_says(it.section.get("scope"), s),
                    "",
                ]
                if read_at.title not in numbers:
                    out += [f"Read at: {read_at.title}.", ""]
                if picture and it.name in NO_PICTURE:
                    out[:0] = ["This plot is text, so it has no picture.", ""]
                elif (
                    picture
                    and it.name == "network"
                    and not any(r["drawn"] for r in report.data(it, read_at))
                ):
                    rows = report.data(it, read_at)
                    out[:0] = [_nothing(rows, it.given.get("at_least")).strip(), ""]
                elif picture:
                    more = {
                        k: it.given[k] for k in it.plot.options if k in it.given and k != "absent"
                    }
                    layer = [it.given["layer"]] if it.plot.layer else []
                    fig = getattr(plots, it.plot.call)(read_at, *layer, **more)
                    png = fig._repr_png_() if hasattr(fig, "_repr_png_") else None
                    if png:
                        shot.append(png)
                        out[:0] = [SHOWN.strip(), ""]
                out.append(numbers)
                if len(it.slots) > 1:
                    out += [
                        "",
                        "What the plot leaves out, as the report counted it:",
                        "",
                        report.absent_facts(it, read_at, s),
                    ]
                return plots.dress("\n".join(out))
            got = report.readings(o)
            out = [f"# {sec['title']}", "", sec.get("question", ""), ""]
            out += [f"Its {len(items)} plots, by number:", ""]
            out += [f"{n}. {it.heading}" for n, it in enumerate(items, 1)]
            out += [
                "",
                (
                    "For the numbers behind one of these plots, exactly as the report drew it, call "
                    "`report_section` again with `plot` set to its number; add `picture` true for its picture."
                ),
                "",
            ]
            for n, it in enumerate(items, 1):
                out += [f"## Plot {n}: {it.heading}", "", it.plot.purpose, ""]
                for slot in it.slots:
                    r = got.get(slot)
                    if r and r.text.strip():
                        out += [
                            "What the author judged was not said:"
                            if slot != it.slot
                            else "The author's reading:",
                            "",
                            r.text.strip(),
                            "",
                        ]
            return plots.dress("\n".join(out))

        content = [TextContent(type="text", text=_say(run))]
        if shot:
            content.insert(0, Image(data=shot[0], format="png").to_image_content())
        return CallToolResult(content=content)
