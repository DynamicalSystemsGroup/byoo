"""Reports: an outline (a YAML file) becomes a notebook of scopes and plots, each plot with a slot for its reading.

Three things are kept apart. The **outline** says which plots are shown for which scope. The **readings** are the
short texts under the plots, one plain file each in `readings/` beside the outline. Everything else is made by
this code from the vault, the outline and the readings, into `built/` beside the outline, and can be deleted and
made again. Nothing in a reading, the notebook or the pages says who wrote a text or what state it is in: that
is what the repository's history is for.

    title: A year at the tool library
    brief: |                          # a few sentences on the project, given to whoever writes the readings
      Narratives from the people who run and use a tool library ...
    vault: ../..                      # from the outline's folder to the vault
    sections:
      - id: all
        title: Every narrative
        question: What do the narratives say, taken together?
        scope: whole
        at: 1                         # the tier the plots read at, unless a plot gives its own
        plots:
          - size
          - {plot: network, at_least: 8}
          - {plot: grid, layer: concern}
          - {plot: categories, layer: concern, depth: 2, at: coded}
      - id: upkeep
        title: Upkeep
        scope: {branch: upkeep}
        at: {tier: 1, concern: 2}
        plots: [{plot: network, at_least: 2}]

`after:` is text put at the end of every section's page, under the plots; a section can give its own. In it
`{id}` and `{title}` stand for the section's. `built:` names the folder everything made goes in, from the outline's
folder, when `built` is not the place for it; `make` empties it first, and refuses a folder it did not make.

A scope is one of: `whole`; `{narrative: name}`; `{narratives: {names: [...], kind: ..., claim_type: ...,
cites: text}}`; `{through: node}` (add `widen: true` for what the same narratives join to it); `{branch:
category}`; `{evidence: told | imputed | a tag}`; `{sense: for | against | contested}`. Add `label:` to a scope to
say in the captions what it is.

The tool never writes a reading and never calls a model. For each slot it builds a **prompt**: the brief, the
ontology, the scope, how that kind of plot is read, the numbers behind the picture, and the rules for a reading.
Whoever answers the prompt, `fill` stores the answer. It does not write over a reading that is there unless told
to (`--replace`). `check` lists readings that use a number or an
item name their plot does not have.

    python -m scat_tools.report make report.yaml            # everything in built/: notebook, plots, prompts, pages
    python -m scat_tools.report fill report.yaml all.network < reading.md
    python -m scat_tools.report check report.yaml

`build` and `slots` do not read the vault; `prompt` and `check` do, to get the numbers. Nothing writes to it.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

from scat_tools.scope import plural
from scat_tools.tbox import TBOX


@dataclass(frozen=True)
class Plot:
    call: str  # the function in scat_tools.plots
    title: str  # what the report calls it
    purpose: str  # one sentence shown above it
    layer: bool = False  # it needs a layer
    options: tuple[str, ...] = ()


PLOTS = {
    "size": Plot(
        "size",
        "How much is here",
        "Narratives, statements, the items touched in each layer, and the steps of each kind.",
    ),
    "narrative": Plot(
        "narrative",
        "The narrative as written",
        "The narrative and, under it, its statements with their notes.",
        options=("limit",),
    ),
    "statements": Plot(
        "listing",
        "The statements",
        "The statements as sentences, each with the note it rests on.",
        options=("limit",),
    ),
    "kinds": Plot(
        "shapes",
        "Kinds of statement",
        "Which kinds of statement there are, most common first; orange ones have a step against.",
        options=("top",),
    ),
    "start-and-end": Plot(
        "reach",
        "Where statements start and end",
        "The layer statements start at (rows) and end at (columns).",
    ),
    "network": Plot(
        "layered",
        "Network",
        "Who, why, what and how joined up, read left to right. A line's width is the number of statements; its colour is the word above it.",
        options=("at_least",),
    ),
    "grid": Plot(
        "heatmap",
        "Grid of counts",
        "Statements between this layer and the next: + in favour, − against. A purple border marks a pair told both ways.",
        layer=True,
    ),
    "balance": Plot(
        "balance",
        "Balance",
        "For each item, the statements against it (left) and in favour (right).",
        layer=True,
    ),
    "inside-a-layer": Plot(
        "within",
        "Inside one layer",
        "Items of one layer that reinforce (grey) or pull against (orange) each other.",
        layer=True,
    ),
    "categories": Plot(
        "tree",
        "Categories",
        "Where the items sit in their categories, and how many narratives reach each.",
        layer=True,
        options=("depth", "under"),
    ),
}
ABSENT = (
    "network",
    "grid",
    "balance",
    "inside-a-layer",
)  # these get a second slot unless the outline says no
SCOPES = ("whole", "narrative", "narratives", "through", "trace", "branch", "evidence", "sense")


class OutlineError(ValueError):
    """The outline cannot be built; the message says where and why."""


def _py(value) -> str:
    return json.dumps(value, ensure_ascii=False) if isinstance(value, str) else repr(value)


def _at(value, where: str) -> str:
    """`.at(...)` for an outline's `at`: a tier, `coded`, or `{tier: 1, concern: 2}`."""
    if value in ("coded", None):
        return ".at(None)"
    if isinstance(value, int) and not isinstance(value, bool):
        return f".at({value})"
    if isinstance(value, dict):
        tier = value.get("tier", "coded")
        own = {k: v for k, v in value.items() if k != "tier"}
        for k in own:
            if k not in TBOX.layers:
                raise OutlineError(
                    f"{where}: `at` names `{k}`, which is not a layer ({', '.join(TBOX.layers)})"
                )
        parts = ["None" if tier == "coded" else repr(tier)]
        parts += [f"{k}={'None' if v == 'coded' else repr(v)}" for k, v in own.items()]
        return f".at({', '.join(parts)})"
    raise OutlineError(
        f"{where}: `at` is a tier (1 is the widest), `coded`, or a mapping like {{tier: 1, concern: 2}}"
    )


def _scope(spec, where: str) -> str:
    """The Python that makes a section's scope."""
    if spec == "whole" or spec is None:
        return "scope.whole(ROOT)"
    if not isinstance(spec, dict):
        raise OutlineError(
            f"{where}: a scope is `whole` or a mapping with one of: {', '.join(SCOPES[1:])}"
        )
    spec = dict(spec)
    label = spec.pop("label", None)
    widen = spec.pop("widen", False)
    kinds = [k for k in spec if k in SCOPES]
    if len(kinds) != 1 or len(spec) != 1:
        raise OutlineError(
            f"{where}: a scope names exactly one of: {', '.join(SCOPES)} (and may add `label`)"
        )
    kind, arg = kinds[0], spec[kinds[0]]
    if kind == "whole":
        code = "scope.whole(ROOT)"
    elif kind == "narrative":
        code = f"scope.narrative({_py(arg)}, ROOT)"
    elif kind == "narratives":
        if not isinstance(arg, dict) or not set(arg) <= {"names", "kind", "claim_type", "cites"}:
            raise OutlineError(
                f"{where}: `narratives` takes a mapping of names, kind, claim_type, cites"
            )
        parts = [_py(arg["names"])] if "names" in arg else []
        parts += [f"{k}={_py(arg[k])}" for k in ("kind", "claim_type", "cites") if k in arg]
        code = f"scope.narratives({', '.join(parts + ['root=ROOT'])})"
    elif kind == "through":
        code = f"scope.neighbourhood({_py(arg)}{', widen=True' if widen else ''}, root=ROOT)"
    elif kind == "trace":
        code = f"scope.trace({_py(arg)}, ROOT)"
    elif kind == "branch":
        code = f"scope.branch({_py(arg)}, ROOT)"
    elif kind == "evidence":
        code = f"scope.evidence({_py(arg)}, ROOT)"
    else:
        code = f"scope.sense({_py(arg)}, root=ROOT)"
    return code + (f".where(label={_py(label)})" if label else "")


def read(path: str | Path) -> dict:
    """An outline file as a checked dict. An `OutlineError` says what is wrong and where."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("sections"), list)
        or not data["sections"]
    ):
        raise OutlineError("an outline needs `sections`, a list with at least one section")
    if not isinstance(data.get("after", ""), str):
        raise OutlineError("`after` is text")
    if not isinstance(data.get("built", BUILT), str) or not str(data.get("built", BUILT)).strip():
        raise OutlineError("`built` is a folder, given from the outline's folder")
    seen = set()
    for i, sec in enumerate(data["sections"], 1):
        where = f"section {i}"
        if not isinstance(sec, dict) or not sec.get("id") or not sec.get("title"):
            raise OutlineError(f"{where}: a section needs `id` and `title`")
        where = f"section `{sec['id']}`"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(sec["id"])) or sec["id"] in seen:
            raise OutlineError(
                f"{where}: an id is lowercase letters, digits and hyphens, and is used once"
            )
        seen.add(sec["id"])
        _scope(sec.get("scope"), where)
        _at(sec.get("at", "coded"), where)
        if not isinstance(sec.get("after", ""), str):
            raise OutlineError(f"{where}: `after` is text")
        if not isinstance(sec.get("plots"), list) or not sec["plots"]:
            raise OutlineError(f"{where}: a section needs `plots`, a list with at least one plot")
        for entry in sec["plots"]:
            _entry(entry, where)
    return data


def _entry(entry, where: str) -> tuple[str, Plot, dict]:
    """(name, plot, its settings) of one line under `plots`."""
    given = (
        {"plot": entry}
        if isinstance(entry, str)
        else dict(entry)
        if isinstance(entry, dict)
        else {}
    )
    name = given.pop("plot", None)
    if name not in PLOTS:
        raise OutlineError(f"{where}: `{name}` is not a plot; the plots are: {', '.join(PLOTS)}")
    plot = PLOTS[name]
    if plot.layer and given.get("layer") not in TBOX.layers:
        raise OutlineError(f"{where}: `{name}` needs `layer`, one of: {', '.join(TBOX.layers)}")
    extra = set(given) - {"at", "absent", "layer" if plot.layer else "", *plot.options}
    if extra:
        allowed = ", ".join(
            x for x in ("layer" if plot.layer else "", "at", "absent", *plot.options) if x
        )
        raise OutlineError(
            f"{where}: `{name}` does not take {', '.join(sorted(extra))}; it takes: {allowed}"
        )
    if "at" in given:
        _at(given["at"], where)
    if not isinstance(given.get("absent", True), bool):
        raise OutlineError(
            f"{where}: `absent` is true or false (a second slot, for what is not there)"
        )
    return name, plot, given


NOT_HERE = (
    "**What is not here** (a judgement: what the plot suggests could have been said and was not)"
)


@dataclass(frozen=True)
class Item:
    """One plot of an outline: its slot, its section, and the code that draws it."""

    slot: str
    section: dict
    name: str  # the plot's name in the outline
    plot: Plot
    given: dict  # its settings
    scope_code: str  # the Python that makes the section's scope
    at_code: str  # "" or ".at(...)"

    @property
    def absent(self) -> bool:
        """It has a second slot, for what is not there."""
        return self.given.get("absent", self.name in ABSENT)

    @property
    def slots(self) -> tuple[str, ...]:
        return (self.slot, f"{self.slot}.absent") if self.absent else (self.slot,)

    @property
    def call(self) -> str:
        args = ["s" + self.at_code]
        if self.plot.layer:
            args.append(_py(self.given["layer"]))
        args += [
            f"{k}={_py(self.given[k])}"
            for k in self.plot.options
            if k in self.given and k != "absent"
        ]
        return f"plots.{self.plot.call}({', '.join(args)})"

    @property
    def heading(self) -> str:
        return self.plot.title + (f": {plural(self.given['layer'])}" if self.plot.layer else "")


def plan(outline: dict) -> list[Item]:
    """Every plot of an outline, in order, each with its slot id."""
    out, used = [], set()
    for sec in outline["sections"]:
        where = f"section `{sec['id']}`"
        code = _scope(sec.get("scope"), where)
        for entry in sec["plots"]:
            name, plot, given = _entry(entry, where)
            slot = ".".join(x for x in (sec["id"], name, given.get("layer")) if x)
            n, base = 2, slot
            while slot in used:
                slot, n = f"{base}.{n}", n + 1
            used.add(slot)
            at = _at(given.get("at", sec.get("at", "coded")), where)
            out.append(Item(slot, sec, name, plot, given, code, "" if at == ".at(None)" else at))
    return out


# ---- readings: one file per slot, beside the outline ---------------------------------------------------------


@dataclass(frozen=True)
class Reading:
    text: str


def _n(count: int, word: str) -> str:
    """A count with its word: 1 narrative, 2 narratives."""
    return f"{count} {word}" if count == 1 else f"{count} {plural(word)}"


def _folder(outline_path: str | Path) -> Path:
    return Path(outline_path).parent / "readings"


BUILT = (
    "built"  # where everything Python makes goes unless the outline's `built:` names another folder
)


def _built(outline_path: str | Path) -> Path:
    """The folder everything made goes in: the outline's `built:`, from the outline's folder; `built` if not given.
    It can be deleted and made again, so it is never the outline's folder, one above it, or the readings."""
    here = Path(outline_path).parent
    try:
        named = yaml.safe_load(Path(outline_path).read_text(encoding="utf-8")).get("built", BUILT)
    except (OSError, AttributeError, yaml.YAMLError):
        named = BUILT
    if not isinstance(named, str) or not named.strip():
        raise OutlineError("`built` is a folder, given from the outline's folder")
    folder = here / named
    at, home = folder.resolve(), here.resolve()
    if at == home or at in home.parents or _folder(outline_path).resolve() in (at, *at.parents):
        raise OutlineError(
            f"`built: {named}` is the outline's folder, a folder above it, or its readings; "
            "name a folder of its own, since it is emptied and made again"
        )
    return folder


def _from_built(path: str, built: str = BUILT) -> str:
    """A path given from the outline's folder, as seen from the built folder, where the notebook runs."""
    if Path(path).is_absolute():
        return path
    try:
        return Path(path).relative_to(Path(built), walk_up=True).as_posix()
    except ValueError:
        raise OutlineError(
            f"`{path}` cannot be found from `built: {built}` by its name alone; give it as a full path"
        ) from None


def _notebook_path(outline_path: str | Path) -> Path:
    return _built(outline_path) / Path(outline_path).with_suffix(".ipynb").name


def readings(outline_path: str | Path) -> dict[str, Reading]:
    """The readings written, by slot. Each is a file `readings/<slot>.md` beside the outline."""
    out = {}
    for f in sorted(_folder(outline_path).glob("*.md")):
        text = f.read_text(encoding="utf-8")
        if text.startswith("---\n") and "\n---\n" in text[4:]:
            text = text[4:].split("\n---\n", 1)[
                1
            ]  # a reading's frontmatter, if it has one, is not read
        out[f.stem] = Reading(text.strip())
    return out


def fill(outline_path: str | Path, slot: str, text: str, replace: bool = False) -> None:
    """Write one reading. A reading already there is written over only with `replace`."""
    known = [x for i in plan(read(outline_path)) for x in i.slots]
    if slot not in known:
        raise OutlineError(f"no slot `{slot}` in this outline; the slots are: {', '.join(known)}")
    old = readings(outline_path).get(slot)
    if old and old.text and old.text != text.strip() and not replace:
        raise OutlineError(f"`{slot}` has a reading already; pass --replace to write over it")
    _write(outline_path, slot, Reading(text.strip()))
    _show_in_notebook(outline_path, slot, text.strip())


def _write(outline_path, slot: str, r: Reading) -> None:
    folder = _folder(outline_path)
    folder.mkdir(exist_ok=True)
    (folder / f"{slot}.md").write_text(r.text + "\n", encoding="utf-8")


def _take_back(outline_path: str | Path) -> list[str]:
    """Carry text typed in the notebook back to the reading files. Returns the slots that changed."""
    nb_path = _notebook_path(outline_path)
    if not nb_path.exists():
        return []
    have, changed = readings(outline_path), []
    for c in _load(nb_path)["cells"]:
        slot = c.get("metadata", {}).get("scat", {}).get("slot")
        if not slot:
            continue
        cell = _text(c["source"]).strip()
        if _mark(cell) == c["metadata"]["scat"].get("of"):
            continue  # as the tool left it: nobody typed here, whatever the reading file says now
        text = cell
        old = have.get(slot, Reading(""))
        if text != old.text:
            if text:
                _write(outline_path, slot, Reading(text))
            else:
                (_folder(outline_path) / f"{slot}.md").unlink(missing_ok=True)
            changed.append(slot)
    return changed


# ---- the notebook ----------------------------------------------------------------------------------------------


def _cell(kind: str, ident: str, source: str, slot: str | None = None) -> dict:
    cell = {
        "cell_type": kind,
        "id": re.sub(r"[^a-zA-Z0-9-]", "-", ident)[:64],
        "metadata": {},
        "source": source,
    }
    if kind == "code":
        cell |= {"execution_count": None, "outputs": []}
    if slot:  # `of` marks the text the tool put here, so a cell nobody touched is told from one a person edited
        cell["metadata"] = {"scat": {"slot": slot, "of": _mark(source)}}
    return cell


def _mark(text: str) -> str:
    return hashlib.sha1(text.strip().encode("utf-8")).hexdigest()[:12]


def _show_in_notebook(outline_path, slot: str, text: str) -> None:
    """Put a reading's text in its notebook cell, keeping the plots already drawn."""
    nb_path = _notebook_path(outline_path)
    if not nb_path.exists():
        return
    nb = _load(nb_path)
    for c in nb["cells"]:
        if c.get("metadata", {}).get("scat", {}).get("slot") == slot:
            c["source"] = text
            c["metadata"]["scat"]["of"] = _mark(text)
    nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def notebook(outline: dict, keep: dict[str, Reading] | None = None) -> dict:
    """The notebook an outline describes. `keep` gives the readings already written, by slot."""
    keep = keep or {}
    title = outline.get("title", "Report")
    cells = [
        _cell(
            "markdown",
            "title",
            f"# {title}" + (f"\n\n{outline['intro'].strip()}" if outline.get("intro") else ""),
        )
    ]
    cells.append(_cell("markdown", "method", str(outline.get("method") or method()).strip()))
    cells.append(
        _cell(
            "code",
            "setup",
            f"from scat_tools import plots, scope\n\nROOT = {_py(_from_built(str(outline.get('vault', '.')), str(outline.get('built', BUILT))))}  # the vault",
        )
    )
    section = None
    for item in plan(outline):
        sec = item.section
        if sec is not section:
            section = sec
            head = f"## {sec['title']}" + (f"\n\n{sec['question']}" if sec.get("question") else "")
            cells.append(_cell("markdown", f"{sec['id']}-head", head))
            cells.append(
                _cell(
                    "code",
                    f"{sec['id']}-scope",
                    f"s = {item.scope_code}\nprint(f'{{s.label}}: {{len(s.statements)}} statements in {{len(s.narratives)}} narratives')",
                )
            )
        cells.append(
            _cell("markdown", f"{item.slot}-about", f"### {item.heading}\n\n{item.plot.purpose}")
        )
        cells.append(_cell("code", f"{item.slot}-plot", item.call))
        cells.append(
            _cell(
                "markdown",
                f"{item.slot}-reading",
                keep.get(item.slot, Reading("")).text,
                slot=item.slot,
            )
        )
        if item.absent:
            cells.append(_cell("markdown", f"{item.slot}-absent-about", NOT_HERE))
            cells.append(
                _cell(
                    "markdown",
                    f"{item.slot}-absent",
                    keep.get(f"{item.slot}.absent", Reading("")).text,
                    slot=f"{item.slot}.absent",
                )
            )
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def _text(source) -> str:
    return "".join(source) if isinstance(source, list) else source


def _load(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build(outline_path: str | Path) -> Path:
    """Write the notebook for an outline, beside it and with its name. What a person typed in the notebook already
    there is first carried back to the reading files, so nothing written is lost. Its outputs are not kept: run
    it again."""
    outline = read(outline_path)
    _take_back(outline_path)
    out = _notebook_path(outline_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    nb = notebook(outline, readings(outline_path))
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def spare(outline_path: str | Path) -> list[str]:
    """Readings whose plot the outline no longer has. They are kept on disk and shown nowhere."""
    known = {x for i in plan(read(outline_path)) for x in i.slots}
    return sorted(set(readings(outline_path)) - known)


def slots(outline_path: str | Path, images: str | Path | None = None) -> list[dict]:
    """The slots of a report, in order: `slot`, `about`, `code`, `text` (the reading, empty when unwritten),
    `ran` (the notebook has drawn this plot) and `shows` (what the plot showed, written as files
    under `images` when given: a .png for a picture, a .md for text)."""
    have = readings(outline_path)
    nb_path = _notebook_path(outline_path)
    outputs = {}
    if nb_path.exists():
        cells = _load(nb_path)["cells"]
        for i, c in enumerate(cells):
            slot = c.get("metadata", {}).get("scat", {}).get("slot")
            if slot:
                outputs[slot] = cells[i - 1].get("outputs", [])
    out = []
    for item in plan(read(outline_path)):
        shows = []
        for o in outputs.get(item.slot, []):
            data = o.get("data", {})
            if images is None:
                continue
            folder = Path(images)
            folder.mkdir(parents=True, exist_ok=True)
            if "text/markdown" in data:
                file = folder / f"{item.slot}.md"
                file.write_text(_text(data["text/markdown"]), encoding="utf-8")
                shows.append(str(file))
            if "image/png" in data:
                file = folder / f"{item.slot}.png"
                file.write_bytes(base64.b64decode(data["image/png"]))
                shows.append(str(file))
        for slot in item.slots:
            r = have.get(slot, Reading(""))
            about = (
                f"{item.heading}: {item.plot.purpose}"
                if slot == item.slot
                else f"{item.heading}: what is not there"
            )
            out.append(
                {
                    "slot": slot,
                    "about": about,
                    "code": f"s = {item.scope_code}\n{item.call}",
                    "text": r.text,
                    "ran": bool(outputs.get(item.slot)),
                    "shows": shows,
                }
            )
    return out


# ---- prompts: what a writer needs to read one plot -----------------------------------------------------------

GUIDES = {
    "size": "A table of counts. Say how large this set is and anything lopsided in it (for example far more steps "
    "in favour than against, or a layer barely touched). Do not list every row.",
    "narrative": "The narrative as the coder wrote it, with its statements. Say in plain words what the narrative is "
    "about and what its statements claim. Do not quote the narrative at length.",
    "statements": "A list of statements as sentences, each with its note. Say what they have in common and name one "
    "or two that stand for the rest. The list may be cut short; the facts say how many there are. A short list "
    "is the first few in the vault's order, not a sample of the rest: speak only for the ones shown.",
    "kinds": "One bar per kind of statement (the path it takes through the layers), most common first; an orange bar "
    "is a kind with a step against. Say which kinds dominate and how much of the set has a step against.",
    "start-and-end": "A table: rows are the layer a statement starts at, columns the layer it ends at. Say where "
    "most statements start and end, and what that leaves out (for example few reach a technology).",
    "network": "Four columns: stakeholder, concern, affordance, technology. A line joins two items of neighbouring "
    "columns; its colour is one of the two words printed between those columns (grey for the first, orange "
    "for the second) and its width is the number of statements. Read left to right. Say which items are "
    "the hubs, which chain from left to right is heaviest, and where the orange is. Lines thinner than "
    "the threshold in the title are not drawn. Take numbers from the facts, not from line widths.",
    "grid": "Rows are items of one layer, columns items of the next. In a cell, + counts statements told in favour "
    "and − those told against; a purple border marks a pair told both ways; a blank cell was not told. Say "
    "which cell is largest, which is most one-sided against, and which pairs are told both ways.",
    "balance": "One row per item. In each panel the orange bar on the left counts statements against the item and the "
    "grey bar on the right those in favour; the words above each side say what that means for this "
    "layer. Say which items lean against, which are most told, and how the two panels differ.",
    "inside-a-layer": "Items of one layer on a ring. A grey line means two items reinforce each other, an orange line "
    "that they pull against each other; the number on a line counts statements. Say which pair is "
    "strongest in each colour and which item is in the most tensions.",
    "categories": "A tree: wide categories on the left, narrower ones to the right. The number beside an item counts "
    "the narratives that reach it or anything under it; one narrative can reach several, so numbers do "
    "not add up. Say which categories are reached most and which barely.",
}

RULES = """Write the reading of this plot: two to four sentences of plain prose that a reader new to the material can
follow. Reply with the reading only: no heading, no list, no preamble.

- Start with the finding. Do not write "this plot shows".
- Say the largest thing, the most one-sided thing, and anything told both ways, where the plot has them.
- Use only numbers and item names that are in the facts below. Write item names exactly as given.
- Use the words of the links: holds, threatens, is addressed by, is raised by, is provided by, is undermined by,
  reinforces, pulls against. "Against" never means that someone argued against a statement.
- A count is a count of statements (or of narratives, in the categories plot): how often something was told, not
  how true or important it is. Do not write "most people think" or "everyone agreed".
- Do not name a person. Do not explain why people said what they said.
- If a reader could be misled by what the plot leaves out (a threshold, a wide category, whole statements kept),
  say so in a clause.
- Say only what this plot shows. Do not refer to another plot, to the rest of the coding, or to a reason the
  plot does not give. Do not carry over a claim from a different section.
- Write "the only", "never", "every", "most" or "mostly" only after checking every line of the facts; where it does
  not hold for all of them, name the items it holds for instead.
- If the plot is too crowded to read or shows too little to say anything, reply with the single word EMPTY."""


def _first(text: str) -> str:
    return re.split(r"(?<=[.!?])\s", text.strip(), maxsplit=1)[0]


def ontology_says() -> str:
    """The ontology in a few lines, from the TBox: the layers and the links between them."""
    lines = ["The coding has four layers, in this order:"]
    for layer in TBOX.layers:
        lines.append(f"- **{layer}**: {_first(TBOX.page_types[layer].definition)}")
    lines += [
        "",
        "A statement is a path through neighbouring layers. Each step is one of these links:",
    ]
    for e in TBOX.edge_types.values():
        a, b = e.ends[0]
        ends = f"{a} → {b}" if a != b else "two items of one layer"
        lines.append(f"- *{e.verb}* ({ends}; told {'against' if e.conflict else 'in favour'})")
    lines += [
        "",
        (
            "Items are grouped into wider categories, so a plot can show the widest categories, narrower "
            "ones, or the items as coded."
        ),
    ]
    return "\n".join(lines)


def _scope_says(spec, s) -> str:
    """One or two sentences on what a section looks at."""
    spec = (
        {}
        if spec in ("whole", None)
        else {k: v for k, v in spec.items() if k not in ("label", "widen")}
    )
    kind, arg = next(iter(spec.items()), ("whole", None))
    size = f"{_n(len(s.statements), 'statement')} from {_n(len(s.narratives), 'narrative')}"
    more = ""
    if kind == "whole":
        said = "Every statement coded in the project"
    elif kind == "narrative":
        n = s.g.narrative(arg)
        said = f"The statements of one narrative, “{n.title or arg}”"
    elif kind == "narratives":
        parts = [
            f"cite “{arg['cites']}”" if "cites" in arg else "",
            f"are of kind {arg['kind']}" if "kind" in arg else "",
            f"have claim type {arg['claim_type']}" if "claim_type" in arg else "",
            "were named" if "names" in arg else "",
        ]
        said = "The statements of the narratives that " + " and ".join(p for p in parts if p)
    elif kind == "through":
        said = f"Every statement that passes through the {s.type_of(arg)} `{arg}`"
    elif kind == "trace":
        size = f"{_n(len(s.statements), 'link')} told, from {_n(len(s.narratives), 'narrative')}"
        said = (
            f"The knowledge graph around the {s.type_of(arg)} `{arg}`, every link reached by following links from it, "
            "layer by layer, toward the stakeholders and toward the technologies"
        )
        more = (
            " The whole coding is taken apart into links first, so a link counts wherever it was told, also in a "
            f"statement that does not mention `{arg}`."
        )
    elif kind == "branch":
        said = f"Every statement that passes through the {s.type_of(arg)} category `{arg}` or anything under it"
        more = " Statements are kept whole, so items from outside the category appear where a statement links them."
    elif kind == "evidence":
        said = {
            "told": "The statements whose note does not say the coder supplied anything",
            "imputed": "The statements where the coder supplied an item or a link that was not said aloud",
        }.get(arg, f"The statements whose note carries the mark {arg}")
    else:
        said = {
            "against": "The statements with at least one step told against",
            "for": "The statements with at least one step told in favour",
            "contested": "The statements on a pair of items that is told both in favour and against",
        }[arg]
        if arg == "against":
            more = " Statements are kept whole, so their steps in favour appear too."
    return f"{said}: {size}.{more}"


def facts(item: Item, s) -> str:
    """The numbers behind one plot, as text: what the picture draws, so a writer need not measure it."""
    from scat_tools import matrices, plots

    verbs = {(b["rows"], b["cols"]): (b["for_verb"], b["against_verb"]) for b in s.blocks}

    def link(e) -> str:
        good, bad = verbs[(e["rows"], e["cols"])]
        counts = [
            f"{good}: {e['for']}" if e["for"] else "",
            f"{bad}: {e['against']}" if e["against"] else "",
        ]
        return f"- `{e['from']}` / `{e['to']}`: " + ", ".join(c for c in counts if c)

    key, given = item.name, item.given
    if key in ("size", "start-and-end"):
        return str(getattr(plots, item.plot.call)(s))
    if key in ("narrative", "statements"):
        return str(
            getattr(plots, item.plot.call)(
                s, limit=given.get("limit", 3 if key == "narrative" else 30)
            )
        )
    if key == "kinds":
        d = plots._shape_counts(s)
        against = sum(
            n
            for k, n in d.items()
            if any(e.verb in k for e in TBOX.edge_types.values() if e.conflict)
        )
        shown = list(d.items())[: given.get("top", 14)]
        rest = sum(d.values()) - sum(n for _, n in shown)
        return "\n".join(
            [f"{sum(d.values())} statements in {len(d)} kinds; {against} have a step against."]
            + [f"- {k}: {n}" for k, n in shown]
            + (
                [f"- (the {len(d) - len(shown)} rarest kinds, {rest} statements, are not shown)"]
                if rest
                else []
            )
        )
    if key == "network":
        least = given.get("at_least", 1)
        every = matrices.entries([b for b in s.blocks if b["rows"] != b["cols"]])
        drawn = [e for e in every if max(e["for"], e["against"]) >= least]
        inside = len(matrices.entries([b for b in s.blocks if b["rows"] == b["cols"]]))
        lines = sum((e["for"] >= least) + (e["against"] >= least) for e in drawn)
        out = [
            (
                f"Links between two layers told by {least} statements or more ({len(drawn)} pairs, drawn as {lines} lines: "
                f"a pair told both ways has one line per link word; "
                f"{len(every) - len(drawn)} thinner pairs are not drawn, nor are {inside} links inside one layer). "
                "Each line: the two items, then the count per link word. Read it as a sentence: the first item, the "
                "link word, the second item."
            )
        ]
        for a, b in [(x, y) for (x, y) in verbs if x != y]:
            rows = [e for e in drawn if (e["rows"], e["cols"]) == (a, b)]
            out += [f"\n{a} / {b}:"] + [link(e) for e in rows[:40]]
            if len(rows) > 40:
                out.append(
                    f"- ({len(rows) - 40} more pairs, each told less often than those above)"
                )
        return "\n".join(out)
    layer = given["layer"]
    if key == "grid":
        b = s.block(layer)
        rows = matrices.entries([b])
        return "\n".join(
            [
                (
                    f"{b['rows']} (rows) / {b['cols']} (columns): {len(rows)} pairs told, "
                    f"{sum(e['contested'] for e in rows)} of them both ways. Read a line as a sentence: the first "
                    "item, the link word, the second item."
                )
            ]
            + [link(e) for e in rows[:60]]
            + ([f"- ({len(rows) - 60} more pairs, each told less often)"] if len(rows) > 60 else [])
        )
    if key == "inside-a-layer":
        b = s.block(layer, layer)
        rows = matrices.entries([b])
        if not rows:
            return f"No pair of {plural(layer)} reinforces or pulls against another here."
        return "\n".join([f"Pairs of {plural(layer)}: {len(rows)}."] + [link(e) for e in rows[:60]])
    if key == "balance":
        out = []
        for b in s.blocks:
            if b["rows"] == b["cols"] or layer not in (b["rows"], b["cols"]):
                continue
            mine = b["cols"] == layer
            other = b["rows"] if mine else b["cols"]
            out.append(
                f"\nLinks with {plural(other)} ({b['for_verb']} / {b['against_verb']}), per {layer}:"
            )
            names = b["col_names"] if mine else b["row_names"]
            for i, n in enumerate(names):
                f = sum(r[i] for r in b["for"]) if mine else sum(b["for"][i])
                a = sum(r[i] for r in b["against"]) if mine else sum(b["against"][i])
                if f or a:
                    out.append(f"- `{n}`: {b['for_verb']} {f}, {b['against_verb']} {a}")
        return (
            "\n".join(out).strip()
            + "\n\nAn item not listed under a heading has no bar in that panel: no such link was told."
        )
    if key == "categories":
        depth, under, out = given.get("depth"), given.get("under"), []

        def walk(node, level):
            out.append(f"{'  ' * level}- `{node['name']}`: {len(node['narratives'])} narratives")
            if depth is None or node["tier"] < depth:
                for c in node["children"]:
                    walk(c, level + 1)

        def find(nodes):
            for n in nodes:
                if n["name"] == under:
                    return [n]
                if got := find(n["children"]):
                    return got
            return []

        tops = s.forest(layer)
        for t in find(tops) if under else tops:
            walk(t, 0)
        return "\n".join(
            out[:150]
            + (
                [f"- ({len(out) - 150} more items, each reached by few narratives)"]
                if len(out) > 150
                else []
            )
        )
    raise OutlineError(f"no facts for `{key}`")


# ---- the data behind a plot: rows, for a spreadsheet or a program ---------------------------------------------


def data(item: Item, s) -> list[dict]:
    """The data behind one plot as rows, every row (no row is left out for length): what `facts` says in words."""
    import collections

    from scat_tools import matrices, plots
    from scat_tools.scope import IMPUTED

    def pairs(blocks, least: int | None = None) -> list[dict]:
        verbs = {(b["rows"], b["cols"]): (b["for_verb"], b["against_verb"]) for b in s.blocks}
        out = []
        for e in matrices.entries(blocks):
            good, bad = verbs[(e["rows"], e["cols"])]
            row = {
                "from_layer": e["rows"],
                "from": e["from"],
                "to_layer": e["cols"],
                "to": e["to"],
                "in_favour_word": good,
                "in_favour": e["for"],
                "against_word": bad,
                "against": e["against"],
            }
            if least is not None:
                row["drawn"] = max(e["for"], e["against"]) >= least
            out.append(row)
        return out

    key, given = item.name, item.given
    if key == "size":
        found = re.findall(r"^\| (.+?) \| (\d+) \|$", str(plots.size(s)), re.MULTILINE)
        return [{"what": k, "count": int(v)} for k, v in found]
    if key == "start-and-end":
        c = collections.Counter((s.type_of(p.nodes[0]), s.type_of(p.nodes[-1])) for p in s.paths)
        return [
            {"starts_at": a, "ends_at": b, "statements": c[(a, b)]}
            for a in TBOX.layers
            for b in TBOX.layers
            if c[(a, b)]
        ]
    if key == "narrative":
        out = []
        for name in s.narratives:
            n = s.g.narrative(name)
            text = (Path(s.g.root) / n.path).read_text(encoding="utf-8")
            out.append(
                {
                    "narrative": name,
                    "text": text.split("---", 2)[2].strip()
                    if text.startswith("---")
                    else text.strip(),
                }
            )
        return out
    if key == "statements":
        return [
            {
                "narrative": x.narrative,
                "statement": plots.dress(x.sentence),
                "note": x.note,
                "imputed": IMPUTED in x.note,
            }
            for x in s.statements
        ]
    if key == "kinds":
        return [{"kind": k, "statements": n} for k, n in plots._shape_counts(s).items()]
    if key == "network":
        return pairs([b for b in s.blocks if b["rows"] != b["cols"]], given.get("at_least", 1))
    layer = given["layer"]
    if key == "grid":
        return pairs([s.block(layer)])
    if key == "inside-a-layer":
        return pairs([s.block(layer, layer)])
    if key == "balance":
        out = []
        for b in s.blocks:
            if b["rows"] == b["cols"] or layer not in (b["rows"], b["cols"]):
                continue
            mine = b["cols"] == layer
            for i, n in enumerate(b["col_names"] if mine else b["row_names"]):
                f = sum(r[i] for r in b["for"]) if mine else sum(b["for"][i])
                a = sum(r[i] for r in b["against"]) if mine else sum(b["against"][i])
                if f or a:
                    out.append(
                        {
                            "item": n,
                            "linked_layer": b["rows"] if mine else b["cols"],
                            "in_favour_word": b["for_verb"],
                            "in_favour": f,
                            "against_word": b["against_verb"],
                            "against": a,
                        }
                    )
        return out
    if key == "categories":
        depth, under, out = given.get("depth"), given.get("under"), []

        def walk(node, parent):
            out.append(
                {
                    "item": node["name"],
                    "under": parent,
                    "tier": node["tier"],
                    "narratives": len(node["narratives"]),
                }
            )
            if depth is None or node["tier"] < depth:
                for c in node["children"]:
                    walk(c, node["name"])

        def find(nodes):
            for n in nodes:
                if n["name"] == under:
                    return [n]
                if got := find(n["children"]):
                    return got
            return []

        tops = s.forest(layer)
        for top in find(tops) if under else tops:
            walk(top, "")
        return out
    raise OutlineError(f"no data for `{key}`")


def as_csv(rows: list[dict]) -> str:
    """Rows as CSV text, with a header line; an empty list gives an empty text."""
    import csv
    import io

    if not rows:
        return ""
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def as_json(rows: list[dict]) -> str:
    return json.dumps(rows, indent=1, ensure_ascii=False) + "\n"


def export(outline_path: str | Path, folder: str | Path | None = None) -> list[Path]:
    """Write the data behind every plot of the report, a CSV and a JSON file each, into `folder` (default: `data`
    in the built folder). The files are named by the plot's slot."""
    outline = read(outline_path)
    folder = Path(folder) if folder else _built(outline_path) / "data"
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for item in plan(outline):
        _, read_at = _scope_of(outline_path, outline, item)
        rows = data(item, read_at)
        for name, text in (
            (f"{item.slot}.csv", as_csv(rows)),
            (f"{item.slot}.json", as_json(rows)),
        ):
            (folder / name).write_text(text, encoding="utf-8")
            made.append(folder / name)
    return made


# ---- what is not there: the second slot ----------------------------------------------------------------------

ABSENT_RULES = """Write what is not there: three to six sentences of plain prose, for the slot under this plot that is kept
for judgement. The data holds what was said and what the coder supplied as implied by it; this slot is where the
report says what was not said and plausibly could have been. Reply with the text only: no heading, no list.

- Pick one or two absences from "Could have been told here, and was not" below. Use ordinary knowledge of the
  subject and common sense to pick the ones a reader would expect to see.
- For each, say three things: what appears to be missing, why it would make sense for it to be there, and what might
  explain its absence from the data.
- Never present something from "Left out by the plot or the coding" as a thing nobody said. Mention it only where
  a reader would otherwise take it for one.
- Write it straight. The slot is already marked as judgement, so do not hedge every clause; "might" for the reason
  is enough.
- Use only numbers and item names that are in the facts below. Write item names exactly as given. Use the link words
  as they are; "against" never means that someone argued against a statement.
- Do not repeat the reading already under the plot. Do not name a person.
- A count beside an item is how busy the item is in this section, not how likely a link is. Judge a missing link by
  what the items are (see their descriptions), not by the counts alone.
- In a small section (one narrative, one item) most absences only show how little is here. Write about one that a
  reader would still expect, or reply EMPTY.
- An empty pair of wide categories can hide a link told through a neighbouring item or under another name. Where
  that is the likely reason, say so as the reason.
- If nothing here is worth a reader's attention, reply with the single word EMPTY."""


def _a(word: str) -> str:
    return ("an " if word[0] in "aeiou" else "a ") + word


def _totals(s) -> dict[str, dict[str, int]]:
    """For each layer, how many steps each item takes part in, over every block of the scope."""
    out: dict[str, dict[str, int]] = {layer: {} for layer in TBOX.layers}
    for b in s.blocks:
        for i, r in enumerate(b["row_names"]):
            for j, c in enumerate(b["col_names"]):
                n = b["for"][i][j] + b["against"][i][j]
                if n:
                    out[b["rows"]][r] = out[b["rows"]].get(r, 0) + n
                    if (
                        b["rows"] != b["cols"]
                    ):  # inside one layer each pair is in both cells already
                        out[b["cols"]][c] = out[b["cols"]].get(c, 0) + n
    return out


def _names(found: list[tuple[str, int]], most: int = 10) -> str:
    found = sorted(found, key=lambda x: (-x[1], x[0]))
    said = ", ".join(f"`{n}` ({k})" for n, k in found[:most])
    return said + (f", and {len(found) - most} more" if len(found) > most else "")


def _block_gaps(b, totals, most: int = 8, one_way: bool = True) -> list[str]:
    """What one block of two layers does not hold: items with no link across it, items told one way only, and
    pairs of busy items that no statement links."""
    rows, cols, out = b["rows"], b["cols"], []
    good, bad = b["for_verb"], b["against_verb"]
    rf = [sum(x) for x in b["for"]]
    ra = [sum(x) for x in b["against"]]
    cf = [sum(r[j] for r in b["for"]) for j in range(len(b["col_names"]))]
    ca = [sum(r[j] for r in b["against"]) for j in range(len(b["col_names"]))]
    row_busy = {n: totals[rows].get(n, 0) for n in b["row_names"]}
    col_busy = {n: totals[cols].get(n, 0) for n in b["col_names"]}
    lone = [
        (n, row_busy[n]) for i, n in enumerate(b["row_names"]) if not rf[i] + ra[i] and row_busy[n]
    ]
    if lone:
        out.append(
            f"- {plural(rows).capitalize()} with no link to any {cols} ({good} / {bad}), with the steps each takes part in within this section: {_names(lone)}"
        )
    lone = [
        (n, col_busy[n]) for j, n in enumerate(b["col_names"]) if not cf[j] + ca[j] and col_busy[n]
    ]
    if lone:
        out.append(
            f"- {plural(cols).capitalize()} with no link to any {rows} ({good} / {bad}), with the steps each takes part in within this section: {_names(lone)}"
        )
    for side, (verb, other, mine, theirs) in {
        "col": (bad, good, ca, cf),
        "row": (bad, good, ra, rf),
    }.items():
        names = b["col_names"] if side == "col" else b["row_names"]
        layer = cols if side == "col" else rows
        only = [(n, mine[k]) for k, n in enumerate(names) if mine[k] >= 2 and not theirs[k]]
        if only and one_way:
            out.append(
                f"- {plural(layer).capitalize()} where the link is only ever *{verb}*, never *{other}* (count of *{verb}*): {_names(only)}"
            )
    empty = []
    for i, r in enumerate(b["row_names"]):
        for j, c in enumerate(b["col_names"]):
            if not b["for"][i][j] + b["against"][i][j] and (rf[i] + ra[i]) and (cf[j] + ca[j]):
                empty.append(
                    ((rf[i] + ra[i]) * (cf[j] + ca[j]), r, rf[i] + ra[i], c, cf[j] + ca[j])
                )
    empty.sort(key=lambda x: (-x[0], x[1], x[3]))
    grand = sum(rf) + sum(ra)
    likely = [x for x in empty if x[0] / grand >= 2] or empty[:3]
    if likely:
        out.append(
            f"- Pairs no statement links, {len(empty)} in all. These are the ones where a link would be most expected from "
            f"how often each item is linked to this other layer (its count in brackets); the last number is how many "
            f"statements the pair would have if links were spread evenly:"
        )
        out += [
            f"  - `{r}` ({rn}) / `{c}` ({cn}): none told, about {max(1, round(k / grand))} if spread evenly"
            for k, r, rn, c, cn in likely[:most]
        ]
    return out


def absent_facts(item: Item, s, whole) -> str:
    """What a plot does not show, in two groups: what the plot or the coding leaves out by construction, and what
    could have been told within it and was not. `s` is the scope as the plot reads it, `whole` the section's scope."""
    from scat_tools import matrices
    from scat_tools.scope import IMPUTED

    layers = list(TBOX.layers)
    supplied = sum(IMPUTED in x.note for x in whole.statements)
    head = (
        f"The data holds what was said, and what the coder supplied as implied by what was said "
        f"({supplied} of the {len(whole.statements)} statements here, from {len(whole.narratives)} narratives, carry something supplied). "
        "Nothing else is in it."
    )
    left = [
        "- A statement links neighbouring layers only ("
        + ", ".join(f"{a} and {b}" for a, b in itertools.pairwise(layers))
        + "). No line can join "
        + ", ".join(f"{_a(a)} to {_a(b)}" for i, a in enumerate(layers) for b in layers[i + 2 :])
        + " directly."
    ]
    spec = item.section.get("scope")
    chosen = next((k for k in ("evidence", "sense") if isinstance(spec, dict) and k in spec), None)
    if spec not in ("whole", None):
        left.append(
            f"- This section looks at part of the coding ({whole.label}). A link told elsewhere in the project is not shown here."
        )
    if isinstance(spec, dict) and "trace" in spec:
        left.append(
            "- This is a trace: it holds the links met while following the graph away from the starting item, up and "
            "down. A link between two items shown here that lies off those paths is not included, so a pair empty "
            "here is not always empty in the whole coding."
        )
    if chosen:
        left.append(
            "- The section keeps only statements of one kind, so links of the other kind are missing because of how "
            "the section was chosen. An item told one way only here may be told the other way in the rest of the coding."
        )
    if s.tier is not None or s.layer_tiers:
        left.append(
            f"- Items are counted under categories ({s.tier_text}), so a link between two narrower items shows as a link between their categories."
        )
    key, given, could = item.name, item.given, []
    totals = _totals(s)
    cross = [b for b in s.blocks if b["rows"] != b["cols"]]
    if key == "network":
        least = given.get("at_least", 1)
        every = matrices.entries(cross)
        thin = sum(max(e["for"], e["against"]) < least for e in every)
        inside = len(matrices.entries([b for b in s.blocks if b["rows"] == b["cols"]]))
        if thin:
            left.append(
                f"- {thin} pairs told by fewer than {least} statements are in the data and not drawn."
            )
        if inside:
            left.append(
                f"- {inside} links between two items of one layer are in the data and not drawn."
            )
        for b in cross:
            got = _block_gaps(b, totals, most=5, one_way=not chosen)
            could += (
                [f"\nBetween {plural(b['rows'])} and {plural(b['cols'])}:"] + got if got else []
            )
    elif key == "grid":
        b = s.block(given["layer"])
        left.append(
            f"- This grid holds only links between {plural(b['rows'])} and {plural(b['cols'])}."
        )
        could = _block_gaps(b, totals, one_way=not chosen)
    elif key == "balance":
        layer = given["layer"]
        for b in cross:
            if layer not in (b["rows"], b["cols"]):
                continue
            mine = b["cols"] == layer
            other = b["rows"] if mine else b["cols"]
            names = b["col_names"] if mine else b["row_names"]
            f = [
                sum(r[i] for r in b["for"]) if mine else sum(b["for"][i]) for i in range(len(names))
            ]
            a = [
                sum(r[i] for r in b["against"]) if mine else sum(b["against"][i])
                for i in range(len(names))
            ]
            rows = [f"\nLinks with {plural(other)} ({b['for_verb']} / {b['against_verb']}):"]
            none = [
                (n, totals[layer].get(n, 0))
                for i, n in enumerate(names)
                if not f[i] + a[i] and totals[layer].get(n, 0)
            ]
            if none:
                rows.append(
                    f"- No link at all with any {other} (steps each takes part in within this section): {_names(none)}"
                )
            only_a = [
                (n, a[i]) for i, n in enumerate(names) if a[i] >= 2 and not f[i] and not chosen
            ]
            if only_a:
                rows.append(
                    f"- Only ever *{b['against_verb']}*, never *{b['for_verb']}*: {_names(only_a)}"
                )
            only_f = [
                (n, f[i]) for i, n in enumerate(names) if f[i] >= 2 and not a[i] and not chosen
            ]
            if only_f:
                rows.append(
                    f"- Only ever *{b['for_verb']}*, never *{b['against_verb']}*: {_names(only_f)}"
                )
            could += rows if len(rows) > 1 else []
    elif key == "inside-a-layer":
        layer = given["layer"]
        b = s.block(layer, layer)
        left.append(
            f"- This plot holds only links between two {plural(layer)}. Links to other layers are in the data and not drawn here."
        )
        names = b["row_names"]
        linked = {n: 0 for n in names}
        for i, r in enumerate(names):
            for j, c in enumerate(names):
                n = b["for"][i][j] + b["against"][i][j]
                if n:
                    linked[r] += n
                    linked[c] += n
        none = [
            (n, totals[layer].get(n, 0)) for n in names if not linked[n] and totals[layer].get(n, 0)
        ]
        if none:
            could.append(
                f"- {plural(layer).capitalize()} that no statement sets beside another {layer} (steps each takes part in within this section): {_names(none)}"
            )
        busy = sorted(
            (n for n in names if totals[layer].get(n, 0)), key=lambda n: (-totals[layer][n], n)
        )[:8]
        index = {n: i for i, n in enumerate(names)}
        pairs = [
            (x, y)
            for k, x in enumerate(busy)
            for y in busy[k + 1 :]
            if not sum(
                b[side][index[u]][index[v]]
                for side in ("for", "against")
                for u, v in ((x, y), (y, x))
            )
        ]
        if pairs:
            could.append(
                f"- Pairs among the busiest {plural(layer)} that no statement sets beside each other (*{b['for_verb']}* or "
                f"*{b['against_verb']}*); in brackets, the steps each takes part in over the whole section, all layers:"
            )
            could += [
                f"  - `{x}` ({totals[layer][x]}) / `{y}` ({totals[layer][y]})" for x, y in pairs[:8]
            ]
    else:
        for b in cross:
            got = _block_gaps(b, totals, most=5)
            could += (
                [f"\nBetween {plural(b['rows'])} and {plural(b['cols'])}:"] + got if got else []
            )
    named = sorted({n for line in could for n in re.findall(r"`([^`]+)`", line)})
    root = Path(whole.g.root)
    what = []
    for n in (
        named
    ):  # what each item named above is, from its page, so a judgement does not rest on a name alone
        node = whole.g.node(n)
        says = _one_line(_front(root / node.path).get("description")) if node else ""
        if says:
            what.append(f"- `{n}` ({node.type}): {says}")
    return "\n".join(
        [
            head,
            "",
            "### Left out by the plot or the coding (not a gap in what was said)",
            "",
            *left,
            "",
            "### Could have been told here, and was not",
            "",
            *(could or ["Nothing: every item here is linked both ways across the layers shown."]),
            *((["", "### What the items named above are", ""] + what) if what else []),
        ]
    ).replace("\n\n\n", "\n\n")


def _scope_of(outline_path: str | Path, outline: dict, item: Item):
    """The section's scope as the notebook makes it, and as the plot reads it."""
    from scat_tools import scope

    root = str((Path(outline_path).parent / str(outline.get("vault", "."))).resolve())
    # the code is this tool's own, generated from the checked outline: running it gives exactly what the notebook runs
    space = {"scope": scope, "ROOT": root}
    s = eval(item.scope_code, space)
    return s, eval("s" + item.at_code, space | {"s": s})


def prompt(outline_path: str | Path, slot: str, picture: str | Path | None = None) -> str:
    """Everything a writer needs to read one plot: the project brief, the ontology, the scope, how this kind of plot
    is read, the numbers behind it, where its picture is, and the rules for a reading. The same input gives the
    same prompt. Whoever answers it (a person, an assistant) puts the answer in the slot with `fill`."""
    outline = read(outline_path)
    item = next((i for i in plan(outline) if slot in i.slots), None)
    if item is None:
        raise OutlineError(f"no slot `{slot}` in this outline")
    s, read_at = _scope_of(outline_path, outline, item)
    sec = item.section
    absent = slot != item.slot
    parts = [
        "# Say what is not there in one plot of a report"
        if absent
        else "# Read one plot of a report",
        ABSENT_RULES if absent else RULES,
        "## The project\n\n" + (outline.get("brief") or "").strip()
        if outline.get("brief")
        else "## The project\n\n(The outline has no `brief`. Say nothing about the project beyond what the plot shows.)",
        "## How the coding works\n\n" + ontology_says(),
        f"## What this section looks at\n\nSection: {sec['title']}."
        + (f" Its question: {sec['question']}" if sec.get("question") else "")
        + f"\n\n{_scope_says(sec.get('scope'), s)} "
        + (
            "This plot shows the items as coded."
            if item.name in ("narrative", "statements")
            else "This plot shows every tier of categories, widest first."
            if item.name == "categories"
            else f"This plot reads it at: {read_at.tier_text}."
        ),
        f"## The plot: {item.heading}\n\n{item.plot.purpose}\n\nHow to read it: {GUIDES[item.name]}",
        "## The picture\n\n"
        + (
            f"Look at the file `{picture}` before you write."
            if picture
            else "This plot is text, not a drawing: the reader sees the facts below as they are."
            if item.name in ("size", "start-and-end", "narrative", "statements")
            else "No picture file was given; work from the facts."
        ),
        "## The facts behind the plot\n\n" + facts(item, read_at),
    ]
    if absent:
        first = readings(outline_path).get(item.slot)
        parts.append(
            "## The reading already under the plot\n\n"
            + (first.text if first and first.text else "(none yet)")
        )
        parts.append("## What is not there\n\n" + absent_facts(item, read_at, s))
    return "\n\n".join(parts) + "\n"


def check(outline_path: str | Path) -> list[tuple[str, str]]:
    """Readings that say something the plot's facts do not hold: a number or an item name that is not there.
    (slot, what is wrong). A check of the wording against the numbers, not of the interpretation."""
    outline = read(outline_path)
    have = readings(outline_path)
    out = []
    for item in plan(outline):
        if not any(have.get(x) and have[x].text for x in item.slots):
            continue
        s, read_at = _scope_of(outline_path, outline, item)
        base = (
            facts(item, read_at)
            + " "
            + _scope_says(item.section.get("scope"), s)
            + " "
            + read_at.title
        )
        for slot in item.slots:
            r = have.get(slot)
            if not r or not r.text:
                continue
            known = base + (" " + absent_facts(item, read_at, s) if slot != item.slot else "")
            numbers = set(re.findall(r"\d+", known.replace(",", "")))
            for n in sorted(
                set(re.findall(r"(?<![\w-])\d+(?![\w-])", r.text.replace(",", ""))) - numbers,
                key=int,
            ):
                out.append((slot, f"the number {n} is not in the plot's facts"))
            for name in sorted(set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)+", r.text))):
                if s.type_of(name) and f"`{name}`" not in known and name not in known:
                    out.append(
                        (slot, f"`{name}` is an item of the vault but not one this plot shows")
                    )
    return out


# ---- the site: the report as MyST pages, with a definition under the pointer ---------------------------------

WORDS = {
    "narrative": "What was said about one thing, taken from the source material and written out with "
    "the speaker's own words in quotes.",
    "statement": "One thing a narrative says, written as a chain. For example: a stakeholder holds a concern, the "
    "concern is addressed by something people can do, and that is provided by a technology. A statement "
    "can be a whole chain or a part of one.",
    "step": "One link in a statement, between two items. A statement with three items has two steps, so there are "
    "more steps than statements.",
    "told in favour": "A step where one item supports the other. The link words for this are: holds, is addressed "
    "by, is provided by, reinforces.",
    "told against": "A step where one item works against the other. The link words for this are: threatens, is "
    "raised by, is undermined by, pulls against. It does not mean that anyone disagreed with a statement.",
    "told both ways": "Two items that some statements link in favour and other statements link against.",
    "imputed": "The coder added an item or a link that the speaker implied but did not say. The statement's note "
    "says what was added and which words it comes from.",
    "layer": "One of the four kinds of item, in order: stakeholder (who), concern (why), affordance (what) and "
    "technology (how). A statement links items of layers that are next to each other.",
    "category": "A wider item that groups narrower items of the same layer. A plot can show the items one by one, "
    "or count each under its category.",
    "widest categories": "The top groups of a layer. Each item is counted under the top group it belongs to.",
    "tier": "A level of grouping. Tier 1 is the widest categories, tier 2 the groups inside them, and so on down "
    "to the single items.",
    "as coded": "The single items as the coder wrote them, not grouped into categories.",
}
# Plain definitions for the layers and link words of the standard ontology. A layer or link word that is not here
# falls back to what the TBox says.
PLAIN = {
    "stakeholder": "Who: a kind of person, group or organisation with a stake in the matter.",
    "concern": "Why: something a stakeholder cares or worries about.",
    "affordance": "What: something people are able to do, or that can be done to them, because a technology exists.",
    "technology": "How: a tool, system, method or practice that can be built or used.",
    "holds": "A stakeholder holds a concern: it is their worry or interest. This link is told in favour.",
    "threatens": "A stakeholder threatens a concern: what they do puts it at risk. The concern is the thing at "
    "risk. This link is told against.",
    "is addressed by": "A concern is addressed by an affordance: being able to do this helps with the worry. This "
    "link is told in favour.",
    "is raised by": "A concern is raised by an affordance: being able to do this causes the worry or makes it "
    "worse. This link is told against.",
    "is provided by": "An affordance is provided by a technology: the technology lets people do this. This link "
    "is told in favour.",
    "is undermined by": "An affordance is undermined by a technology: the technology gets in the way of doing "
    "this. This link is told against.",
    "reinforces": "Two items of the same layer support each other: more of one helps the other. This link is told in favour.",
    "pulls against": "Two items of the same layer work against each other: more of one means less of the other. "
    "This link is told against.",
}


def method() -> str:
    """How a report is made, in four steps, for the top of the report. The layers and link words come from the TBox."""
    layers = list(TBOX.layers)
    chain = [
        e
        for a, b in itertools.pairwise(layers)
        for e in TBOX.edge_types.values()
        if e.joins(a, b) and not e.conflict
    ]
    example = f"a {layers[0]}" + "".join(
        f"{', which' if i else ''} *{e.verb}* {_a(b)}"
        for i, (e, b) in enumerate(zip(chain, layers[1:]))
    )
    return "\n".join(
        [
            "## How this report was made",
            "",
            "This is how the material was coded. It is the context for reading every plot in the sections that follow.",
            "",
            (
                "1. **Narratives.** What was said was written out as narratives, each with the speaker's own "
                "words in quotes."
            ),
            "2. **Paths.** Each narrative was decoded into statements. A statement is a path: items joined by link words, "
            f"for example {example}. The items are of four kinds, called layers: "
            + ", ".join(layers)
            + ". Each link is told in favour or told against. Where a speaker implied an item without "
            "saying it, the coder supplied it; these are tagged as imputed and can be filtered out, and this report keeps them in.",
            (
                "3. **A graph.** The paths were then put together. An item named in several narratives is one node, and every "
                "link told is an edge between two nodes. The result is one knowledge graph of the whole material."
            ),
            (
                "4. **Analysis.** The report analyses that graph, not the statements one by one. So a plot can join things "
                "that no single speaker joined: one narrative links a concern to an affordance, another links that affordance "
                "to a technology, and the graph connects all three. The number on a link is how many statements tell it."
            ),
            "",
            (
                "The graph holds what was said, and what was imputed from it. It does not hold what nobody "
                "said. Where a plot suggests that something is missing, the report says so under “What is not here”, and "
                "that part is judgement."
            ),
        ]
    )


SITE_MARK = ".scat-site"


def _front(path: Path) -> dict:
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if not text.startswith("---"):
        return {}
    try:
        return yaml.safe_load(text.split("---", 2)[1]) or {}
    except yaml.YAMLError:
        return {}


def _one_line(text) -> str:
    return " ".join(str(text or "").split())


class _Terms:
    """Turns item names, link words and the coding's own words into MyST term references, and keeps what it used,
    so that the glossary holds exactly the terms the pages point at."""

    def __init__(self, g):
        self.g, self.used = g, set()
        self.seen: set[str] = (
            set()
        )  # the terms already underlined in the part of the page being written
        self.verbs = sorted((e.verb for e in TBOX.edge_types.values()), key=len, reverse=True)
        self.layers = {plural(layer): layer for layer in TBOX.layers}

    def known(self, name: str) -> bool:
        return self.g.node(name) is not None or self.g.narrative(name) is not None

    def term(self, key: str, shown: str | None = None) -> str:
        if key in self.seen:
            return shown or key  # underlined once under each heading; after that it is plain text
        self.seen.add(key)
        self.used.add(key)
        return f"{{term}}`{shown} <{key}>`" if shown and shown != key else f"{{term}}`{key}`"

    def item(self, name: str) -> str:
        return self.term(name) if self.known(name) else name

    def heading(self) -> None:
        """A new heading starts: each term is underlined again the first time it comes up."""
        self.seen = set()

    def key(self) -> str:
        """A fold-out key for the top of a page: the layers and the link words, in plain text."""
        rows = ["| word | what it means |", "|---|---|"]
        rows += [
            f"| {layer} | {PLAIN.get(layer) or _first(TBOX.page_types[layer].definition)} |"
            for layer in TBOX.layers
        ]
        rows += [
            f"| {e.verb} | {PLAIN.get(e.verb) or ('told against' if e.conflict else 'told in favour')} |"
            for e in TBOX.edge_types.values()
        ]
        return "\n".join(
            [":::{note} Key: the four layers and the link words", ":class: dropdown", *rows, ":::"]
        )

    def __call__(self, text: str) -> str:
        """Underline what a reader cannot guess: items, and the coding's own terms. Layer names and link words in
        a table are left plain (the key at the top of the page has them)."""
        hold: list[str] = []

        def keep(made: str) -> str:
            hold.append(made)
            return f"\x00{len(hold) - 1}\x00"

        verbs = "|".join(re.escape(v) for v in self.verbs)
        long_verbs = "|".join(re.escape(v) for v in self.verbs if " " in v)
        # inside a statement the link word stays plain italics: the items carry the definitions there
        text = re.sub(
            rf"`({verbs})`", r"\1", text
        )  # a link word written as code reads as a plain word
        text = re.sub(rf"\*({verbs})\*", lambda m: keep(f"*{m[1]}*"), text)
        text = re.sub(rf"\]\] ({verbs}) (?=\[\[)", lambda m: "]] " + keep(f"*{m[1]}*") + " ", text)
        text = re.sub(
            r"\| statements with something the coder supplied \|",
            lambda m: keep(
                f"| statements with something the coder supplied ({self.term('imputed')}) |"
            ),
            text,
        )
        text = re.sub(
            r"(?m)^\|.*$", lambda m: keep(m[0]), text
        )  # the rest of a table row stays plain
        text = re.sub(
            r"\b(told in favour|told against|told both ways|widest categories|as coded)\b",
            lambda m: keep(self.term(m[1])),
            text,
        )
        text = re.sub(rf"\b({long_verbs})\b", lambda m: keep(self.term(m[1])), text)
        text = re.sub(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", lambda m: keep(self.item(m[1])), text)
        text = re.sub(
            r"`([a-z0-9][a-z0-9\-]*)`",
            lambda m: keep(self.item(m[1])) if self.known(m[1]) else m[0],
            text,
        )
        text = re.sub(
            r"(?<![\w`/\-])([a-z0-9]+(?:-[a-z0-9]+)+)(?![\w`\-])",
            lambda m: keep(self.item(m[1])) if self.known(m[1]) else m[0],
            text,
        )
        text = re.sub(r"\bImputed:", lambda m: keep(self.term("imputed", "Imputed") + ":"), text)
        text = re.sub(
            r"(?<=\S)\n(  +)(?=[^\s\-|])", r"  \n\1", text
        )  # a statement's note starts its own line
        return re.sub(r"\x00(\d+)\x00", lambda m: hold[int(m[1])], text)

    def glossary(self) -> str:
        """The glossary page: the words of the coding, then the items and narratives the pages point at."""
        root = Path(self.g.root)

        def block(title: str, rows: list[tuple[str, str]]) -> list[str]:
            if not rows:
                return []
            out = [f"## {title}", "", ":::{glossary}"]
            for key, says in rows:
                out += [key, f": {says}", ""]
            return out + [":::", ""]

        words = [(k, v) for k, v in WORDS.items()]
        words += [
            (layer, PLAIN.get(layer) or _first(TBOX.page_types[layer].definition))
            for layer in TBOX.layers
        ]
        for e in TBOX.edge_types.values():
            a, b = e.ends[0]
            ends = f"from {_a(a)} to {_a(b)}" if a != b else "between two items of one layer"
            words.append(
                (
                    e.verb,
                    PLAIN.get(e.verb)
                    or f"A link word, {ends}; told {'against' if e.conflict else 'in favour'}.",
                )
            )
        out = [
            "# Words and items",
            "",
            "Every underlined word in the report shows its entry here when the pointer rests on it.",
            "",
        ]
        out += block("The words of the coding", words)
        by_layer: dict[str, list[tuple[str, str]]] = {layer: [] for layer in TBOX.layers}
        told: list[tuple[str, str]] = []
        for key in sorted(self.used):
            node, narrative = self.g.node(key), self.g.narrative(key)
            if node is not None:
                front = _front(root / node.path)
                wider = re.sub(r"[\[\]\"]", "", str(front.get("broader") or "")).split("|")[0]
                says = _one_line(
                    front.get("description") or front.get("title") or "No description yet."
                )
                by_layer[node.type].append(
                    (
                        key,
                        f"{_a(node.type).capitalize()}. {says}"
                        + (f" Part of the wider group *{wider}*." if wider else ""),
                    )
                )
            elif narrative is not None:
                front = _front(root / narrative.path)
                told.append(
                    (
                        key,
                        "A narrative. "
                        + _one_line(
                            front.get("description") or front.get("title") or "No description yet."
                        ),
                    )
                )
        for layer in TBOX.layers:
            out += block(plural(layer).capitalize(), by_layer[layer])
        out += block("Narratives", told)
        return "\n".join(out)


def site(outline_path: str | Path, out: str | Path | None = None) -> Path:
    """Write the report as a folder of MyST pages: one page per section, each plot with its reading under it, and a
    glossary, so that an item, a link word or a word of the coding shows its definition when the pointer rests on
    it. The pictures come from the notebook as it was last run. Serve the folder on this machine with `myst start`."""
    from scat_tools.graph import load

    outline = read(outline_path)
    folder = Path(out) if out else _built(outline_path) / "site"
    # `_build` is what serving the pages leaves behind; a folder holding only that is still ours to write in
    other = folder.exists() and any(p.name != "_build" for p in folder.iterdir())
    if other and not (folder / SITE_MARK).exists():
        raise OutlineError(f"`{folder}` holds something else; name an empty folder with --out")
    folder.mkdir(parents=True, exist_ok=True)
    for old in list(folder.glob("*.md")):
        old.unlink()
    (folder / SITE_MARK).write_text("made by scat_tools.report; safe to delete\n", encoding="utf-8")
    root = (Path(outline_path).parent / str(outline.get("vault", "."))).resolve()
    terms = _Terms(load(root))
    shown = {s["slot"]: s for s in slots(outline_path, folder / "img")}
    if not any(s["ran"] for s in shown.values()):
        raise OutlineError(
            "the notebook has not been run, so there is nothing to show; build it and run it first"
        )
    items = plan(outline)
    pages = []
    for n, sec in enumerate(outline["sections"], 1):
        mine = [i for i in items if i.section is sec]
        terms.heading()
        out_lines = [f"# {sec['title']}", ""]
        if sec.get("question"):
            out_lines += [f"*{sec['question']}*", ""]
        out_lines += [terms.key(), ""]
        if mine:
            s, _ = _scope_of(outline_path, outline, mine[0])
            out_lines += [terms(_scope_says(sec.get("scope"), s)), ""]
        for item in mine:
            got = shown[item.slot]
            terms.heading()
            out_lines += [f"## {item.heading}", "", item.plot.purpose, ""]
            for file in got["shows"]:
                if file.endswith(
                    ".network.png"
                ):  # four columns of names: wider than the text column
                    out_lines += [
                        f"```{{image}} img/{Path(file).name}",
                        f":alt: {item.heading}",
                        ":class: col-page-right",
                        "```",
                        "",
                    ]
                elif file.endswith(".png"):
                    out_lines += [f"![{item.heading}](img/{Path(file).name})", ""]
                else:
                    text = Path(file).read_text(encoding="utf-8")
                    out_lines += [terms(re.sub(r"(?m)^#", "###", text)), ""]
                    Path(file).unlink()
            if got["text"]:
                out_lines += [terms(got["text"]), ""]
            if item.absent and shown[f"{item.slot}.absent"]["text"]:
                out_lines += [
                    "**What is not here**",
                    "",
                    terms(shown[f"{item.slot}.absent"]["text"]),
                    "",
                ]
        after = str(sec.get("after", outline.get("after", ""))).strip()
        if after:
            after = after.replace("{id}", str(sec["id"])).replace("{title}", str(sec["title"]))
            out_lines += [after, ""]
        name = f"{n:02d}-{sec['id']}.md"
        (folder / name).write_text("\n".join(out_lines), encoding="utf-8")
        pages.append(name)
    terms.heading()
    said = str(outline.get("method") or method()).strip()
    for word, key in (
        ("narratives", "narrative"),
        ("statements", "statement"),
        ("layers", "layer"),
        ("imputed", "imputed"),
        ("told in favour", "told in favour"),
        ("told against", "told against"),
    ):
        said = re.sub(rf"\b{word}\b", lambda m, key=key: terms.term(key, m[0]), said, count=1)
    front = [
        f"# {outline['title']}",
        "",
        (outline.get("brief") or "").strip(),
        "",
        said,
        "",
        "## How to read it",
        "",
        (
            "Each section looks at one part of the graph. Under each plot is a short reading of what it shows. Rest the "
            "pointer on an underlined word to see what it means."
        ),
        "",
    ]
    (folder / "index.md").write_text("\n".join(front), encoding="utf-8")
    (folder / "glossary.md").write_text(terms.glossary(), encoding="utf-8")
    config = {
        "version": 1,
        "project": {
            "title": outline["title"],
            "toc": [{"file": f} for f in ["index.md", *pages, "glossary.md"]],
        },
        "site": {"template": "book-theme"},
    }
    (folder / "myst.yml").write_text(
        yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    return folder


# ---- one build: the same inputs give the same files -------------------------------------------------------------


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_files(files) -> str:
    """One fingerprint for a set of files: their names (as given) and contents, in name order."""
    h = hashlib.sha256()
    for name, path in sorted(files):
        h.update(name.encode("utf-8") + b"\0" + _sha(Path(path).read_bytes()).encode() + b"\n")
    return h.hexdigest()


def inputs(outline_path: str | Path) -> dict[str, str]:
    """A fingerprint of each thing the build reads. `graph` is the knowledge graph alone (the items, their
    categories and the statements); `pages` is every page of the vault as written; `tool` is this code."""
    from scat_tools import scope as scope_mod

    outline = read(outline_path)
    root = (Path(outline_path).parent / str(outline.get("vault", "."))).resolve()
    s = scope_mod.whole(root)
    lines = [f"node\t{n}\t{s.type_of(n)}\t{'/'.join(c)}" for n, c in sorted(s._chains.items())]
    lines += sorted(
        "statement\t"
        + "\t".join((x.narrative, str(x.n), " ".join(x.nodes), " ".join(x.types), x.note or ""))
        for x in s.statements
    )
    pages = [
        (str(f.relative_to(root)), f)
        for layer in (*TBOX.layers, "narrative")
        for f in (root / layer).rglob("*.md")
    ]
    pages += [(f.name, f) for f in root.glob("*.toml")]
    here = Path(__file__).parent
    return {
        "graph": _sha("\n".join(lines).encode("utf-8")),
        "pages": _sha_files(pages),
        "outline": _sha(Path(outline_path).read_bytes()),
        "readings": _sha_files((f.name, f) for f in _folder(outline_path).glob("*.md")),
        "tool": _sha_files(
            (str(f.relative_to(here)), f)
            for f in here.rglob("*")
            if f.suffix in (".py", ".ttl", ".md")
        ),
    }


def run(outline_path: str | Path) -> Path:
    """Run the notebook where it is, so its plots are drawn. Run times and the like are left out of the file."""
    try:
        import nbformat
        from nbclient import NotebookClient
    except ImportError as e:
        raise OutlineError(
            "running the notebook needs nbclient and ipykernel in this environment"
        ) from e
    path = _notebook_path(outline_path)
    nb = nbformat.read(path, as_version=4)
    NotebookClient(
        nb, timeout=1200, kernel_name="python3", resources={"metadata": {"path": str(path.parent)}}
    ).execute()
    for c in nb.cells:
        c.metadata.pop("execution", None)
    nb.metadata.pop("widgets", None)
    path.write_text(
        json.dumps(json.loads(nbformat.writes(nb)), indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return path


def make(outline_path: str | Path) -> dict:
    """Make everything Python makes for a report, from nothing, into `built/` beside the outline: the notebook
    with its plots drawn, each plot's picture and rows in `data`, a prompt for every slot in `prompts` (a folder git
    ignores), and the MyST pages. Then write `built/MANIFEST.json`:
    a fingerprint of each input and of each file made. The same inputs give the same manifest, so a change in it
    is a change in an input."""
    import shutil

    outline_path = Path(outline_path)
    _take_back(
        outline_path
    )  # text typed in the old notebook is kept as a reading before the notebook goes
    folder = _built(outline_path)
    if folder.exists() and not (folder / SITE_MARK).exists() and any(folder.iterdir()):
        raise OutlineError(f"`{folder}` holds something this tool did not make; move it away first")
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / SITE_MARK).write_text("made by scat_tools.report; safe to delete\n", encoding="utf-8")
    build(outline_path)
    run(outline_path)
    prompts(outline_path, folder / "prompts", every=True, pictures=folder / "data")
    export(outline_path)
    site(outline_path)
    made = {
        str(f.relative_to(folder)): _sha(f.read_bytes())
        for f in sorted(folder.rglob("*"))
        if f.is_file() and f.name != "MANIFEST.json"
    }
    manifest = {"inputs": inputs(outline_path), "made": made}
    (folder / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def prompts(
    outline_path: str | Path,
    folder: str | Path,
    every: bool = False,
    pictures: str | Path | None = None,
) -> int:
    """Write one prompt per empty slot (per slot, with `every`) into `folder`, each plot's picture beside it, or
    in the folder `pictures` when given. The folder ignores itself in git: a prompt is working material, made again
    from the outline at any time."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / ".gitignore").write_text("*\n", encoding="utf-8")
    if pictures is not None:
        pictures = Path(pictures)
        pictures.mkdir(parents=True, exist_ok=True)
    n = 0
    for s in slots(outline_path, folder):
        picture = next((p for p in s["shows"] if p.endswith(".png")), None)
        if picture and pictures is not None:
            kept = pictures / Path(picture).name
            if Path(picture).exists():  # a plot with two slots shows one picture: moved once
                Path(picture).replace(kept)
            picture = str(kept)
        if s["text"] and not every:
            continue
        # as the prompt's reader finds it, from the prompt's folder
        where = (
            Path(picture).resolve().relative_to(folder.resolve(), walk_up=True).as_posix()
            if picture
            else None
        )
        text = prompt(outline_path, s["slot"], where)
        (folder / f"{s['slot']}.prompt.md").write_text(text, encoding="utf-8")
        n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    usage = (
        "usage: report make OUTLINE | build OUTLINE | slots OUTLINE [--images DIR] [--empty] | prompt OUTLINE SLOT [--picture FILE]"
        " | prompts OUTLINE --out DIR [--all] [--pictures DIR] | fill OUTLINE SLOT [--replace] < text | check OUTLINE | site OUTLINE [--out DIR]"
        " | data OUTLINE [--out DIR]"
    )

    def opt(name):
        return argv[argv.index(name) + 1] if name in argv else None

    try:
        if len(argv) == 2 and argv[0] == "build":
            path = build(argv[1])
            found = slots(argv[1])
            done = sum(bool(s["text"]) for s in found)
            print(
                f"wrote {path}: {len(found)} slots, {done} with a reading, {len(found) - done} empty. Run it to draw the plots."
            )
            if spare(argv[1]):
                print(
                    "kept but not shown (the outline no longer has these plots): "
                    + ", ".join(spare(argv[1]))
                )
        elif len(argv) == 2 and argv[0] == "make":
            before = _built(argv[1]) / "MANIFEST.json"
            old = _load(before) if before.exists() else None
            new = make(argv[1])
            print(f"made {len(new['made'])} files in {_built(argv[1])}")
            if old is None:
                print("no earlier build to compare with")
            elif old == new:
                print("the same as the build before: same inputs, same files")
            else:
                moved = [
                    k for k in new["inputs"] if old.get("inputs", {}).get(k) != new["inputs"][k]
                ]
                files = sorted(
                    k
                    for k in set(old.get("made", {})) | set(new["made"])
                    if old.get("made", {}).get(k) != new["made"].get(k)
                )
                print("inputs that changed: " + (", ".join(moved) or "none"))
                print(
                    f"files that changed: {len(files)}"
                    + (
                        ""
                        if moved or not files
                        else "  (with no input changed: the build is not repeatable)"
                    )
                )
                for k in files[:40]:
                    print("  " + k)
        elif len(argv) >= 2 and argv[0] == "slots":
            for s in slots(argv[1], opt("--images")):
                if "--empty" in argv and s["text"]:
                    continue
                state = "has a reading" if s["text"] else "empty"
                print(f"{s['slot']}  [{state}{'' if s['ran'] else '; not run yet'}]")
                print("  " + s["about"])
                print("  " + s["code"].replace("\n", "; "))
                for p in s["shows"]:
                    print(f"  shows: {p}")
        elif len(argv) >= 2 and argv[0] == "data":
            made = export(argv[1], opt("--out"))
            print(
                f"wrote {len(made)} files in {made[0].parent}"
                if made
                else "the outline has no plots"
            )
        elif len(argv) >= 3 and argv[0] == "prompt":
            print(prompt(argv[1], argv[2], opt("--picture")))
        elif len(argv) >= 2 and argv[0] == "prompts" and opt("--out"):
            folder = Path(opt("--out"))
            n = prompts(argv[1], folder, every="--all" in argv, pictures=opt("--pictures"))
            where = f"in {opt('--pictures')}" if opt("--pictures") else "beside it"
            print(
                f"wrote {n} prompts to {folder}, one per {'slot' if '--all' in argv else 'empty slot'}, with each plot's picture {where}"
            )
        elif len(argv) >= 3 and argv[0] == "fill":
            fill(argv[1], argv[2], sys.stdin.read(), replace="--replace" in argv)
            print(f"wrote the reading for {argv[2]}")
        elif len(argv) == 2 and argv[0] == "check":
            found = check(argv[1])
            for slot, what in found:
                print(f"{slot}: {what}")
            print(
                f"{len(found)} things to look at"
                if found
                else "every number and item name in the readings is in its plot's facts"
            )
        elif len(argv) >= 2 and argv[0] == "site":
            folder = site(argv[1], opt("--out"))
            print(
                f"wrote the report's pages to {folder}. To read them on this machine: cd {folder} && myst start"
            )
        else:
            print(usage, file=sys.stderr)
            return 2
    except (OutlineError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
