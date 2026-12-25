"""Compose an actor's brief for a run, exactly as the protocol makes it, from the frozen sources.

    python scripts/usertest/brief.py SCENARIO [--brief HEADING] --kind person|machine|reader
        [--persona Pn] [--variant WORD] [--addition TEXT] [--routed] [--document NAME VERSION]...

The brief (docs/user-testing/protocol.md section 4.1) is, for each actor, exactly:
  1. for a person (kind `person`), the persona statement of `personas.md` section 2, word for word, then the
     scenario's addition to it where the scenario states one (given as ADDITION, a paragraph of its own);
     nothing for a machine actor (kind `machine`); for a product reader (kind `reader`), the product reader's
     brief of protocol section 4.5, used only where the scenario gives the reader no Brief block of its own;
  2. the scenario's Brief block for the actor (`scenarios.md`): the one block whose heading,
     `**Brief (<HEADING>...).**`, holds HEADING as whole words (R2 is not PR2; a reader with a block of its
     own names it too). A block that offers a choice of kinds (`[heavy / light / agentic]`) takes the
     variant's word in its place;
  3. the standing part of every brief (protocol section 4.2);
  4. the documents the run gives, each with its version (E-2), listed as
     `Documents given, with their versions:` and one line `- <NAME> (<VERSION>)` each.
An assistant agent the scenario lists but gives no Brief block (kind `machine`, `--routed`, HEADING naming it
as the Actors row does) is a fresh agent whose task comes only from its user's relayed messages: its brief is
the standing part and the documents routed through it, nothing else. Asked for so, an actor the Actors row does
not list, or one a Brief block's heading names (that block is its brief), is refused.
The parts are joined by one blank line, and the blockquote markers of the sources are taken off. Nothing else
is added. Whatever the sources do not settle (no block or two blocks match, a choice with no variant, a
variant the block does not offer, a brief given only by reference to another) is refused with a reason: a
ValueError from `compose`, exit status 2 from the command line, before anything is printed.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = Path("docs") / "user-testing"
KINDS = ("person", "machine", "reader")
DOCUMENTS_HEADING = "Documents given, with their versions:"
CHOICE = re.compile(r"\[([a-z]+(?: / [a-z]+)+)\]")
HEADING = re.compile(r"^\*\*Brief (\(.*?)\.\*\*(.*)$")


def _lines_after(text: str, start: str, stop: str) -> list[str]:
    """The lines after the first line starting with `start`, up to the first line matching `stop`."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(start):
            rest = []
            for after in lines[i + 1 :]:
                if re.match(stop, after):
                    break
                rest.append(after)
            return rest
    raise ValueError(f"no line starts with {start!r}")


def _blockquote(lines: Sequence[str]) -> str:
    """The first blockquote among `lines`, its markers taken off."""
    quote: list[str] = []
    for line in lines:
        if line.startswith(">"):
            quote.append(line[2:] if line.startswith("> ") else "")
        elif quote:
            break
    if not quote:
        raise ValueError("no blockquote follows")
    return "\n".join(quote).strip("\n")


def standing_part(root: Path = ROOT) -> str:
    text = (root / SOURCES / "protocol.md").read_text()
    return _blockquote(_lines_after(text, "### 4.2 ", r"^#{2,3} "))


def product_readers_brief(root: Path = ROOT) -> str:
    text = (root / SOURCES / "protocol.md").read_text()
    return _blockquote(_lines_after(text, "### 4.5 ", r"^#{2,3} "))


def persona_statement(persona: str, root: Path = ROOT) -> str:
    """The persona's statement, `personas.md` section 2, its paragraphs as written."""
    if not re.fullmatch(r"P[0-9]+", persona):
        raise ValueError(f"{persona!r} is not a persona id")
    text = (root / SOURCES / "personas.md").read_text()
    try:
        lines = _lines_after(text, f"### {persona} The statement", r"^#{2,3} ")
    except ValueError:
        raise ValueError(f"personas.md states no statement for {persona}") from None
    paragraphs = "\n".join(lines).split("\n\n")
    return "\n\n".join(p.strip() for p in paragraphs if p.strip())


def _scenario(scenario: str, root: Path) -> list[str]:
    text = (root / SOURCES / "scenarios.md").read_text()
    try:
        return _lines_after(text, f"### {scenario} ", r"^#{2,3} ")
    except ValueError:
        raise ValueError(f"scenarios.md has no scenario {scenario}") from None


def readers_own_blocks(scenario: str, root: Path = ROOT) -> list[str]:
    """The headings of the scenario's own Brief blocks for a product reader (one that only points to the
    protocol's reader brief, section 4.5, is not its own)."""
    return [
        m[1]
        for line in _scenario(scenario, root)
        if (m := HEADING.match(line)) and "product reader" in m[1] and "4.5" not in m[2]
    ]


def scenario_brief(scenario: str, heading: str, root: Path = ROOT) -> str:
    """The one Brief block of the scenario whose heading holds `heading`."""
    section = _scenario(scenario, root)
    words = re.compile(rf"(?<![\w-]){re.escape(heading)}(?![\w-])")
    found = [
        (i, m)
        for i, line in enumerate(section)
        if (m := HEADING.match(line)) and words.search(m[1])
    ]
    if len(found) != 1:
        names = [m[1] for _, m in found]
        raise ValueError(f"{len(found)} Brief blocks of {scenario} hold {heading!r}: {names}")
    ((i, match),) = found
    if match[2].strip():
        raise ValueError(f"the Brief block {match[1]} of {scenario} is given by reference")
    return _blockquote(section[i + 1 :])


def _with_variant(block: str, variant: str | None) -> str:
    choices = CHOICE.findall(block)
    if not choices:
        if variant is not None:
            raise ValueError(
                f"the block offers no choice of kinds, and the variant {variant!r} is given"
            )
        return block
    if variant is None:
        raise ValueError(
            f"the block offers a choice ({'; '.join(choices)}) and no variant is given"
        )
    for choice in choices:
        if variant not in choice.split(" / "):
            raise ValueError(f"the block's choice [{choice}] does not offer {variant!r}")
    return CHOICE.sub(variant, block)


def _documents(documents: Sequence[tuple[str, str]]) -> list[str]:
    if not documents:
        return []
    listed = "\n".join(f"- {name} ({version})" for name, version in documents)
    return [f"{DOCUMENTS_HEADING}\n{listed}"]


def _routed(scenario, actor, kind, persona, variant, addition, documents, root) -> str:
    """An assistant agent the scenario gives no Brief block: the standing part and the documents routed
    through it; its task comes only from its user's relayed messages."""
    if kind != "machine" or persona or variant or addition:
        raise ValueError(
            "a routed brief is a machine actor's, with no persona, variant or addition"
        )
    if not actor:
        raise ValueError("a routed brief names its actor, as the scenario's Actors row does")
    section = _scenario(scenario, root)
    actors = next((line for line in section if line.startswith("| **Actors** |")), "")
    named = re.compile(rf"(?<![\w-]){re.escape(actor)}(?![\w-])")
    if not named.search(actors):
        raise ValueError(f"{scenario}'s Actors row lists no {actor}")
    blocks = [m[1] for line in section if (m := HEADING.match(line)) and named.search(m[1])]
    if blocks:
        raise ValueError(f"{scenario} gives {actor} a Brief block of its own, to be used: {blocks}")
    return "\n\n".join([standing_part(root), *_documents(documents)]) + "\n"


def compose(
    scenario: str,
    brief: str | None,
    *,
    kind: str,
    persona: str | None = None,
    variant: str | None = None,
    addition: str | None = None,
    documents: Sequence[tuple[str, str]] = (),
    routed: bool = False,
    root: Path = ROOT,
) -> str:
    """The brief of one actor of a run (protocol 4.1), as text ending in a newline."""
    if kind not in KINDS:
        raise ValueError(f"the kind {kind!r} is none of {KINDS}")
    if routed:
        return _routed(scenario, brief, kind, persona, variant, addition, documents, root)
    if (kind == "person") != (persona is not None):
        raise ValueError(
            f"a persona statement is given to a person only (kind {kind!r}, persona {persona!r})"
        )
    if addition is not None and kind != "person":
        raise ValueError("an addition is made to a persona statement only")
    parts: list[str] = []
    if kind == "person":
        parts.append(persona_statement(persona, root))
        if addition is not None:
            parts.append(addition.strip())
    if brief is None:
        if kind != "reader":
            raise ValueError(f"a {kind}'s brief names its Brief block")
        own = readers_own_blocks(scenario, root)
        if own:
            raise ValueError(
                f"{scenario} gives its product reader a brief of its own, so the protocol's (4.5) is not"
                f" used: name the block {own}"
            )
        parts.append(product_readers_brief(root))
        if variant is not None:
            raise ValueError("the product reader's brief offers no choice of kinds")
    else:
        parts.append(_with_variant(scenario_brief(scenario, brief, root), variant))
    parts.append(standing_part(root))
    parts.extend(_documents(documents))
    return "\n\n".join(parts) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("scenario", help="the scenario's id, as SC-3.1")
    ap.add_argument("--brief", help="a text the heading of the actor's Brief block holds")
    ap.add_argument("--kind", required=True, choices=KINDS)
    ap.add_argument("--persona", help="the persona the actor plays, as P3 (a person only)")
    ap.add_argument("--variant", help="the variant's word where the block offers a choice of kinds")
    ap.add_argument("--addition", help="the scenario's addition to the persona statement")
    ap.add_argument(
        "--routed",
        action="store_true",
        help="an assistant with no Brief block: the standing part and its documents (kind machine)",
    )
    ap.add_argument("--document", nargs=2, action="append", default=[], metavar=("NAME", "VERSION"))
    args = ap.parse_args(argv)
    try:
        text = compose(
            args.scenario,
            args.brief,
            kind=args.kind,
            persona=args.persona,
            variant=args.variant,
            addition=args.addition,
            documents=[tuple(d) for d in args.document],
            routed=args.routed,
        )
    except ValueError as refused:
        print(f"brief.py: {refused}", file=sys.stderr)
        return 2
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
