"""Render the reference in `docs/reference/` from the surface's `describe`, over each installed pairing alone.

Run from the repository root:

    uv run --frozen --all-packages python docs/reference/generate.py           write docs/reference/
    uv run --frozen --all-packages python docs/reference/generate.py --check   exit 1 if it is stale
    ... generate.py --installed MODULE:ATTRIBUTE [...] --out DIR               another set of pairings

What it reads: for each installed pairing, the outcome of `describe` (`byoo_surface.layer.operations.describe`,
the function behind `byoo --installed <pairing> describe --entry <pairing> --json` and the MCP adapter's `tools/list`), as
plain data (`refusals.encode`). It renders that and nothing else: each operation's name, description,
returns, whether it may change state and its source, each parameter's name, kind, required flag and
description, and the pairing's attributes as stated. It opens no instance, binds no identity and never touches
a store: the surface it reads through has a store that refuses every access and a binding with no entries.

Which pairings: by default the real entries, SCAT's (`scat_tools.pairing.PAIRING`) and ANT's
(`ant_entry.pairing.PAIRING`, with `ant_entry.attributes.ATTRIBUTES`). Both entries are installed by name
(`byoo --installed ant`, `--installed scat`; SCAT offers only the actions that run), but each is
installed here for describing only (`describe_only`): its declarations and attributes, with an operation table,
judge and reader functions that refuse to run. `describe` reads only the declarations and the attributes. With
`--installed`, the pairings are the bundles or installed pairings the `module:attribute` references name (as
the command line's `--installed` takes them).

Output: `README.md` (the index), `generic.md` (the operations offered for every pairing, once; the generator
stops if two pairings are offered different ones) and one page per pairing (its own operations and its
attributes). Pairings are sorted by name; operations keep the order `describe` gives (the order every adapter
offers). No timestamp, no absolute path; LF newlines and one trailing newline.

Text from `describe` is escaped: a backslash is written `\\\\`, a control, format or separator character
(including a newline) as `\\u{hex}`, and then each ASCII punctuation character that can open markup inside a
line (`MARKUP`) is backslash-escaped (CommonMark), so no description can open markup, break a table row or
hide a character, and the text shown reads back as the text described.

Standard library and the workspace's own packages only.
"""

from __future__ import annotations

import argparse
import importlib
import re
import sys
import unicodedata
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from byoo_surface.layer import operations as ops
from byoo_surface.layer.catalogue import ATTACHMENT
from byoo_surface.layer.identity import Bindings
from byoo_surface.layer.refusals import BAD_ARGUMENTS, RESULT, encode
from byoo_surface.layer.registry import Installed, Registry
from byoo_surface.layer.session import Surface

HERE = Path(__file__).resolve().parent
COMMAND = "uv run --frozen --all-packages python docs/reference/generate.py"
INDEX = "README.md"
GENERIC = "generic.md"

# THE ATTRIBUTE SOURCE: the one place the generator says where each real entry's attributes come from.
# Today ANT's are the provisional module `ant_entry.attributes` and SCAT states none. When the entries'
# declarations carry their attributes (or the entries export installable bundles), change this place, and
# only this place, to read them from there.
DEFAULTS = (
    (
        "ant",
        "ant_entry.pairing:PAIRING",
        "ant_entry.attributes:ATTRIBUTES",
        "ant_entry.bundle:PARAMS",
    ),
    ("scat", "scat_tools.pairing:PAIRING", None, "scat_tools.bundle:PARAMS"),
)
"""The real entries: the installed pairing's name, its pairing, its attributes (None: it states none) and the
table of the members of `params` its bundle gives for each action."""

ATTACHMENT_REQUIRED = "declared required; checked by the base when the act lands, not before"
ATTACHMENT_OPTIONAL = "declared optional"
LEADING = re.compile(r"[-+=]|\d+[.)]")
"""A line-start marker (list item, setext underline, ordered item) that text must not open."""


class GenerateError(Exception):
    """What keeps the reference from being generated, as one line for the person running it."""


ENCODED = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})
MARKUP = frozenset("\\`*_[]<>&|~!$#")
"""The ASCII punctuation that can open markup inside a line of GitHub's markdown (emphasis, code, links,
images, HTML, entities, table cells, strikethrough, math, a heading's closing sequence)."""


# ---- installing for describing only


def _not_run(*_args: Any, **_kwargs: Any) -> Any:
    raise RuntimeError("installed for describing only: nothing of the pairing is run")


def describe_only(name: str, pairing: Any, attributes: Any = None, params: Any = None) -> Installed:
    """An installed pairing that `describe` can read: the declarations, the attributes and the table of the
    members of `params` each action reads, with nothing that runs (no operation, a judge and reader
    functions that refuse)."""
    return Installed(
        name=name,
        pairing=pairing,
        operations={},
        judge=_not_run,
        versions={},
        readers={r: _not_run for r in pairing.readers},
        attributes=attributes,
        params={} if params is None else params,
    )


def _resolve(reference: str) -> Any:
    """The object a `module:attribute` reference names, or `GenerateError` saying why there is none."""
    module, colon, attribute = reference.partition(":")
    if not colon or not module or not attribute:
        raise GenerateError(f"`{reference}`: a reference is `module:attribute`")
    try:
        found = importlib.import_module(module)
    except Exception as exc:  # noqa: BLE001 (a module may raise anything on import)
        raise GenerateError(f"`{reference}`: module {module} does not import ({exc!r})") from None
    if not hasattr(found, attribute):
        raise GenerateError(f"`{reference}`: module {module} has no `{attribute}`")
    return getattr(found, attribute)


def _accepted(reference: str, given: Any) -> Any:
    """`given` when the surface accepts it as an installed pairing; else `GenerateError`."""
    (entry,) = Registry([given]).entries()
    if not entry.accepted:
        why = [str(getattr(p, "found", p)) for p in entry.problems]
        why += [str(getattr(r, "found", r)) for r in entry.outcome.reasons]
        raise GenerateError(
            f"`{reference}` is not an installed pairing the surface accepts: " + "; ".join(why)
        )
    return given


def default_installed() -> list[Installed]:
    """The real entries, installed for describing only."""
    return [
        describe_only(
            name, _resolve(pairing), None if attrs is None else _resolve(attrs), _resolve(params)
        )
        for name, pairing, attrs, params in DEFAULTS
    ]


class ClosedStore:
    """A store that keeps no pairing form and refuses every other access: the reference needs none."""

    use_forms = None

    def __getattr__(self, name: str) -> Any:
        raise RuntimeError(f"the reference opens no store (asked for `{name}`)")


def surface_of(installed: Iterable[Any], store: Any = None, bindings: Any = None) -> Surface:
    """A surface over `installed` (installed pairings or bundles) with no store and no binding."""
    return Surface(
        Registry(installed),
        ClosedStore() if store is None else store,
        Bindings(()) if bindings is None else bindings,
    )


# ---- escaping


def _visible(c: str) -> str:
    return f"\\u{{{ord(c):04x}}}"


def _hidden(c: str, quoted: bool, at_edge: bool) -> bool:
    """Whether `c` is shown as `\\u{hex}`: a control, format or separator character; a quote inside a
    quoted item; a space at either end of an unquoted text (which markdown would drop)."""
    if unicodedata.category(c) in ENCODED:
        return True
    return c == '"' if quoted else c == " " and at_edge


def escape(text: str, quoted: bool = False) -> str:
    """`text` as markdown that shows it, on one line, with no markup of its own: not even at the start of a
    line, and with its leading and trailing spaces shown. `quoted` shows it between double quotes, a quote
    inside shown as `\\u{22}`, so that items shown side by side stay distinct."""
    shown = []
    for i, c in enumerate(text):
        if c == "\\":
            shown.append("\\\\")
        elif _hidden(c, quoted, i in (0, len(text) - 1)):
            shown.append(_visible(c))
        else:
            shown.append(c)
    out = "".join("\\" + c if c in MARKUP else c for c in "".join(shown))
    if quoted:
        return f'"{out}"'
    lead = LEADING.match(out)
    if lead:
        end = lead.end()
        out = out[: end - 1] + "\\" + out[end - 1 :]
    return out


def _cell(value: Any) -> str:
    return escape(value if isinstance(value, str) else repr(value))


def _quoted(value: Any) -> str:
    return escape(value if isinstance(value, str) else repr(value), quoted=True)


def _page_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")


# ---- reading describe


def described(surface: Surface) -> dict[str, dict[str, Any]]:
    """`describe` for every installed pairing, as plain data, by name in sorted order."""
    out = {}
    for name in sorted(e.name for e in surface.registry.entries()):
        got = encode(ops.describe(surface, name))
        if got.get("outcome") != RESULT:
            raise GenerateError(f"describe refused installed pairing {name!r}: {got}")
        out[name] = got["value"]
    return out


# ---- rendering


def _operation(op: Mapping[str, Any]) -> list[str]:
    source = op["source"]
    lines = [
        f"### {escape(op['name'])}",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Description | {_cell(op['description'])} |",
        f"| Returns | {_cell(op['returns'])} |",
        f"| Changes state | {'yes' if op['changes_state'] else 'no'} |",
        f"| Source | {_cell(source[0])}: {_cell(source[1])} |",
        "",
    ]
    if not op["parameters"]:
        return [*lines, "No parameters.", ""]
    lines += ["| Name | Kind | Required | Description |", "|---|---|---|---|"]
    for p in op["parameters"]:
        if p["kind"] == ATTACHMENT:
            flag = ATTACHMENT_REQUIRED if p["required"] else ATTACHMENT_OPTIONAL
        else:
            flag = "required" if p["required"] else "optional"
        lines.append(
            f"| {_cell(p['name'])} | {_cell(p['kind'])} | {flag} | {_cell(p['description'])} |"
        )
    return [*lines, ""]


def _value(value: Any, depth: int) -> list[str]:
    pad = "  " * depth
    if isinstance(value, Mapping):
        out = []
        for k, v in value.items():
            if isinstance(v, Mapping | list):
                out += [f"{pad}- {_cell(k)}:", *_value(v, depth + 1)]
            else:
                out.append(f"{pad}- {_cell(k)}: {_cell(v)}")
        return out
    if isinstance(value, list):
        out = []
        for v in value:
            if isinstance(v, list) and not any(isinstance(x, Mapping | list) for x in v):
                out.append(f"{pad}- " + ", ".join(_quoted(x) for x in v))
            elif isinstance(v, Mapping | list):
                out += [f"{pad}-", *_value(v, depth + 1)]
            else:
                out.append(f"{pad}- {_cell(v)}")
        return out
    return [f"{pad}- {_cell(value)}"]


def _attributes(attributes: Any) -> list[str]:
    lines = ["## Attributes", ""]
    if attributes is None:
        return [*lines, "This pairing states no attributes.", ""]
    lines += [
        "The pairing's when-and-why attributes, as it states them, key by key.",
        "",
    ]
    if not isinstance(attributes, Mapping):
        return [*lines, *_value(attributes, 0), ""]
    for key, value in attributes.items():
        lines += [f"### {_cell(key)}", "", *_value(value, 0), ""]
    return lines


def _text(lines: list[str]) -> str:
    return "\n".join(lines).rstrip("\n") + "\n"


def render(surface: Surface) -> dict[str, str]:
    """The reference's files, by path relative to its directory, rendered from `describe`."""
    found = described(surface)
    generic: list[dict[str, Any]] | None = None
    pages: dict[str, str] = {}
    files: dict[str, str] = {}
    for name, value in found.items():
        ops_here = value["operations"]
        common = [op for op in ops_here if op["source"][0] == "generic"]
        own = [op for op in ops_here if op["source"][0] != "generic"]
        if generic is None:
            generic = common
        elif common != generic:
            raise GenerateError(f"installed pairing {name!r} is offered other generic operations")
        page = _page_name(name) + ".md"
        if page in (INDEX, GENERIC, ".md") or page in pages.values():
            raise GenerateError(f"installed pairing {name!r} forms no page name of its own")
        pages[name] = page
        lines = [
            f"# {escape(name)}",
            "",
            (
                f"The installed pairing {escape(name)}: the operations offered for it beside the "
                f"[generic operations]({GENERIC}), and its attributes. Back to the [index]({INDEX})."
            ),
            "",
            "## Operations of this pairing",
            "",
        ]
        if not own:
            lines += ["This pairing declares no action and no reader.", ""]
        for op in own:
            lines += _operation(op)
        lines += _attributes(value["attributes"])
        files[page] = _text(lines)
    generic = generic or []
    lines = [
        "# Generic operations",
        "",
        (
            "The operations offered for every installed pairing, the same for each. Back to the "
            f"[index]({INDEX})."
        ),
        "",
        "## Generic operations",
        "",
    ]
    for op in generic:
        lines += _operation(op)
    files[GENERIC] = _text(lines)
    lines = [
        "# Reference",
        "",
        (
            "> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). "
            "Here *operator* means the person who runs the service, whom Mission 2 calls the custodian."
        ),
        "",
        (
            "The operations the surface offers for each installed pairing, with their parameters and "
            "returns, and each pairing's attributes. Every page is rendered from the surface's `describe` "
            "(the list `byoo --installed <pairing> describe --entry <pairing> --json` prints and the MCP adapter's "
            "`tools/list` gives), over the installed pairing alone: no instance, no binding. Do not edit "
            "these pages by hand; regenerate them from the repository root with"
        ),
        "",
        f"    {COMMAND}",
        "",
        "## Installed pairings",
        "",
        "| Pairing | Operations of its own | Attributes |",
        "|---|---|---|",
    ]
    for name, value in found.items():
        own = sum(1 for op in value["operations"] if op["source"][0] != "generic")
        attrs = value["attributes"]
        stated = (
            "none stated"
            if attrs is None
            else f"{len(attrs)} keys"
            if isinstance(attrs, Mapping)
            else "stated"
        )
        lines.append(f"| [{escape(name)}]({pages[name]}) | {own} | {stated} |")
    lines += [
        "",
        f"The [generic operations]({GENERIC}) ({len(generic)}) are offered for every pairing.",
        "",
        *_commands(found),
        "## Reading these pages",
        "",
        (
            "- An operation named `act.<action>` runs a declared action; `read.<reader>` runs a declared "
            "reader; `surface.<name>` is a generic operation. On the command line `act.code` is "
            "`act code` and `surface.state` is `state`; over MCP the name is the tool's name."
        ),
        (
            "- Required marks a parameter the layer itself needs to run the call: a call without it, or "
            f"with an argument the operation does not name, is answered with the surface's error "
            f"`{BAD_ARGUMENTS}` before the base is asked. These are the parameters the MCP input schema "
            'lists as required and the command line marks "(required)". An optional parameter may be '
            "left out."
        ),
        (
            "- A call whose arguments hold more than 100000 values in all (each scalar and each container "
            f"counted once, keys not counted) is answered with `{BAD_ARGUMENTS}` before any value is read; "
            "the store setting `call_values` (variable `BYOO_SURFACE_CALL_VALUES`, 1 to 10^9) raises or "
            "lowers the limit."
        ),
        (
            "- A declared attachment (kind `attachment`) is the pairing's, supplied with the act. Its "
            f'cell gives the pairing\'s declaration: "{ATTACHMENT_REQUIRED}" or '
            f'"{ATTACHMENT_OPTIONAL}". The layer never refuses a call for a missing attachment; the '
            "base refuses a landing that lacks a required one, and lists the missing ones at a trial."
        ),
        (
            "- Text is shown as `describe` states it: markup characters are escaped so that they show literally, "
            "and a control character, a leading or trailing space, or a quote inside a quoted item is shown as "
            "`\\u{hex}`; the items of a citation are each quoted."
        ),
        "- The refusals an operation can answer are not listed: `describe` does not state them.",
        "",
    ]
    files[INDEX] = _text(lines)
    return dict(sorted(files.items()))


# ---- writing and checking


def write(files: Mapping[str, str], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for path, text in files.items():
        (out / path).write_bytes(text.encode())


def stale(files: Mapping[str, str], out: Path) -> list[str]:
    """The paths under `out` that differ from `files` (missing, changed, or a page not generated)."""
    here = {p.relative_to(out).as_posix() for p in out.rglob("*.md") if p.is_file()}
    differ = sorted(here - set(files))
    for path, text in files.items():
        target = out / path
        if not target.is_file() or target.read_bytes() != text.encode():
            differ.append(path)
    return sorted(differ)


SHELL_SAFE = re.compile(r"[A-Za-z0-9_.-]+")
"""The names the command-line examples are written for (anything else could not be typed as it stands)."""


def _commands(found: Mapping[str, Any]) -> list[str]:
    """The index's command-line examples: the installed command run by name, with no instance, no binding file
    and no store (`entries`, `attributes` and `describe` read the installed pairings alone). Each runs as shown."""
    names = [n for n in found if SHELL_SAFE.fullmatch(n)]
    if not names:
        return []
    flags = " ".join(f"--installed {n}" for n in names)
    lines = [
        "## On the command line",
        "",
        "Each of these runs as shown, with no instance and no identity:",
        "",
        "```bash",
        f"byoo {flags} entries",
    ]
    for n in names:
        lines += [
            f"byoo --installed {n} attributes --entry {n}",
            f"byoo --installed {n} describe --entry {n} --json",
        ]
    return [*lines, "```", ""]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Render the reference from describe.")
    p.add_argument("--out", type=Path, help="the directory to write (default: docs/reference)")
    p.add_argument("--check", action="store_true", help="exit 1 if the directory is stale")
    p.add_argument(
        "--installed",
        action="append",
        metavar="MODULE:ATTRIBUTE",
        help="an installed pairing or bundle to describe, repeatable (default: the real entries)",
    )
    args = p.parse_args(argv)
    if args.installed and args.out is None:
        p.error("--installed needs --out")
    try:
        if args.installed:
            installed = [_accepted(r, _resolve(r)) for r in args.installed]
        else:
            installed = default_installed()
        files = render(surface_of(installed))
    except GenerateError as exc:
        print("generate.py: " + " ".join(str(exc).split()), file=sys.stderr)
        return 2
    out = args.out if args.out is not None else HERE
    if args.check:
        differ = stale(files, out)
        if differ:
            print(f"stale: {', '.join(differ)}; regenerate with `{COMMAND}`")
            return 1
        return 0
    write(files, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
