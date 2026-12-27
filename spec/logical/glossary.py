"""The logical glossary: the terms the logical level adds to the functional glossary (WP14d, D-7, R-13).

`notes/mission-2/logical/glossary.yaml` is the source of truth; `glossary.md` beside it is generated and never
edited by hand::

    PYTHONPATH=spec uv run --frozen python -m logical.glossary          # write it
    PYTHONPATH=spec uv run --frozen python -m logical.glossary --check  # compare it

The functional glossary is loaded and checked against: a term, an "also known as" name or a symbol that it already
binds is a clash; a term that contains a functional term (or is contained in one) is an *overlap*, and the entry
must say whether it specialises that term or is distinct from it. :func:`merged` joins the two for the check of a
text's mathematics (:func:`functional.glossary.unbound_in_text`).
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from pathlib import Path

if __package__ in (None, ""):  # run as a script path: put spec/ on the path for `functional`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from functional import glossary as fg

ROOT = fg.ROOT
LOGICAL = ROOT / "notes" / "mission-2" / "logical"
SOURCE = LOGICAL / "glossary.yaml"
TARGET = SOURCE.with_suffix(".md")

FIELDS = ("id", "term", "symbol", "meaning", "aka", "sources", "overlaps", "section")
HOW = ("specialises", "distinct")


def load(path: Path = SOURCE) -> dict:
    """Read the logical glossary.

    Parameters
    ----------
    path : Path
        The YAML source.

    Returns
    -------
    dict
        ``sections`` (key to title) and ``terms`` (the entries, in order).
    """
    return fg.load(path)


def merged(logical: dict | None = None, functional: dict | None = None) -> dict:
    """The functional glossary's terms and script symbols joined with the logical terms.

    Parameters
    ----------
    logical, functional : dict, optional
        What :func:`load` and :func:`functional.glossary.load` return; read from disk when omitted.

    Returns
    -------
    dict
        ``terms`` (functional then logical) and ``scripts`` (the functional ones), for
        :func:`functional.glossary.unbound_in_text`.
    """
    logical = load() if logical is None else logical
    functional = fg.load() if functional is None else functional
    return {
        "terms": [*functional["terms"], *logical["terms"]],
        "scripts": functional.get("scripts", []),
    }


# --- Names and overlaps ------------------------------------------------------------------------------


def norm(name: str) -> str:
    """A name in one spelling: lower case, hyphens and runs of spaces as one space."""
    return re.sub(r"[-\s]+", " ", name.lower()).strip()


def functional_names(functional: dict) -> dict[str, str]:
    """Each name the functional glossary binds, normalised, with the entry id it names.

    A name is a term, an id, or a name in an "also known as" (each of a semicolon-separated list).
    """
    out: dict[str, str] = {}
    for t in functional["terms"]:
        out.setdefault(norm(t["term"]), t["id"])
        out.setdefault(norm(t["id"]), t["id"])
        for aka in t["aka"]:
            for part in aka["name"].split(";"):
                if part.strip():
                    out.setdefault(norm(part), t["id"])
    return out


def _contains(whole: list[str], part: list[str]) -> bool:
    return any(whole[i : i + len(part)] == part for i in range(len(whole) - len(part) + 1))


def overlaps_of(term: str, names: dict[str, str]) -> list[str]:
    """The functional names a term contains or is contained in, whole words in order, other than itself."""
    words = norm(term).split()
    found = []
    for name in names:
        other = name.split()
        if other != words and (_contains(words, other) or _contains(other, words)):
            found.append(name)
    return sorted(found)


def functional_text(functional: dict, path: Path = fg.SOURCE) -> str:
    """The functional glossary's text, lower case, for naming a phrase it uses without making it a term."""
    return norm(path.read_text(encoding="utf-8"))


# --- Checks ------------------------------------------------------------------------------------------


def check(data: dict, functional: dict | None = None) -> list[str]:
    """Name every problem in the glossary: schema, uniqueness, clashes with the functional glossary, overlaps.

    Parameters
    ----------
    data : dict
        What :func:`load` returns.
    functional : dict, optional
        The functional glossary; read from disk when omitted.

    Returns
    -------
    list of str
        The problems, each naming its term; empty when there are none.
    """
    functional = fg.load() if functional is None else functional
    names = functional_names(functional)
    f_symbols = {fg.canonical(t["symbol"]) for t in functional["terms"] if t["symbol"]}
    f_text = functional_text(functional)
    problems: list[str] = []
    ids: set[str] = set()
    own: dict[str, str] = {}
    symbols: dict[str, str] = {}
    for t in data["terms"]:
        tid = t.get("id", "?")
        if tuple(t) != FIELDS:
            problems.append(f"{tid}: fields are not {FIELDS}")
            continue
        problems += _schema(t, data["sections"])
        if tid in ids or norm(tid) in names:
            problems.append(f"{tid}: the id repeats, or is an id of the functional glossary")
        ids.add(tid)
        for name in (t["term"], *t["aka"]):
            n = norm(name)
            if n in names:
                problems.append(
                    f"{tid}: {name!r} clashes with the functional glossary's {names[n]!r}"
                )
            elif n in own and own[n] != tid:
                problems.append(f"{tid}: {name!r} is already the name of {own[n]!r}")
            own.setdefault(n, tid)
        if t["symbol"]:
            s = fg.canonical(t["symbol"])
            if s in f_symbols or s in symbols:
                problems.append(f"{tid}: the symbol {t['symbol']} is already bound")
            symbols[s] = tid
            if any(c in t["symbol"] for c in "=()") or ", " in t["symbol"]:
                problems.append(f"{tid}: the symbol is a compound notation")
        problems += _overlaps(t, names, own, f_text)
    return problems


def _schema(t: dict, sections: dict) -> list[str]:
    tid, problems = t["id"], []
    for field in ("id", "term", "meaning", "section"):
        if not isinstance(t[field], str) or not t[field].strip():
            problems.append(f"{tid}: no {field}")
    if not isinstance(t["symbol"], str):
        problems.append(f"{tid}: the symbol is not a string")
    for field in ("aka", "sources"):
        if not isinstance(t[field], list):
            problems.append(f"{tid}: {field} is not a list")
    if not t["sources"]:
        problems.append(f"{tid}: rests on no source")
    if t["section"] not in sections:
        problems.append(f"{tid}: section {t['section']!r} is not declared")
    return problems


def _overlaps(t: dict, names: dict[str, str], own: dict[str, str], f_text: str) -> list[str]:
    tid, problems = t["id"], []
    declared = {}
    for o in t["overlaps"]:
        if set(o) != {"with", "how"} or o["how"] not in HOW:
            problems.append(f"{tid}: an overlap is not {{with, how}} with how one of {HOW}")
            continue
        declared[norm(o["with"])] = o["how"]
        if (
            norm(o["with"]) not in names
            and norm(o["with"]) not in own
            and norm(o["with"]) not in f_text
        ):
            problems.append(
                f"{tid}: overlaps {o['with']!r}, which is no term, name or phrase of either glossary"
            )
    for name in overlaps_of(t["term"], names):
        if name not in declared:
            problems.append(
                f"{tid}: {t['term']!r} overlaps the functional {name!r}: say specialises or distinct"
            )
    return problems


# --- Rendering ---------------------------------------------------------------------------------------


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def render(data: dict) -> str:
    """Render the glossary as Markdown, one table per section, in the YAML's order.

    Parameters
    ----------
    data : dict
        What :func:`load` returns.

    Returns
    -------
    str
        The text of ``glossary.md``.
    """
    lines = [
        "# The logical glossary",
        "",
        "Generated from `glossary.yaml` by `spec/logical/glossary.py`; do not edit by hand (WP14d, D-7, R-13).",
        "The terms the logical level adds to the functional glossary, whose terms and symbols they use in its senses and",
        "clash with none. A term that contains, or is contained in, a functional term says in *Overlaps* whether it",
        "specialises that term or is distinct from it.",
        "",
        f"{len(data['terms'])} terms.",
    ]
    for key, title in data["sections"].items():
        rows = [t for t in data["terms"] if t["section"] == key]
        if not rows:
            continue
        lines += [
            "",
            f"## {title}",
            "",
            "| Term | Symbol | Meaning | Also known as | Overlaps | Sources |",
            "|---|---|---|---|---|---|",
        ]
        for t in rows:
            symbol = f"${t['symbol']}$" if t["symbol"] else ""
            over = "; ".join(f"{o['how']} {o['with']}" for o in t["overlaps"])
            cells = (
                t["term"],
                symbol,
                t["meaning"],
                "; ".join(t["aka"]),
                over,
                ", ".join(t["sources"]),
            )
            lines.append("| " + " | ".join(_cell(c) for c in cells) + " |")
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None, target: Path = TARGET) -> int:
    """Check the glossary, then write ``glossary.md``, or with ``--check`` compare it.

    Parameters
    ----------
    argv : sequence of str, optional
        The command line's arguments; ``sys.argv[1:]`` when omitted.
    target : Path
        The Markdown file.

    Returns
    -------
    int
        0 on success; 1 when the glossary has problems or, with ``--check``, the file differs.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the file on disk")
    args = parser.parse_args(argv)
    data = load()
    problems = check(data)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    text = render(data)
    if args.check:
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current != text:
            print(f"{target.name} is stale: run without --check", file=sys.stderr)
            return 1
        return 0
    target.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
