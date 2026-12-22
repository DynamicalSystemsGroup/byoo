"""The registry of the text producers of the base (WP6b-1 A6c): what a package registers so that the property
test of `test_bounded_everywhere.py` drives it with every hostile value and judges what it makes.

A text producer is any place in `src/byoo` that builds a refusal, a finding, a rejection, a reason or an
exception message from values it did not write. `PRODUCING` names the constructions the property test looks
for in the source (by the parse tree, not by text: a comment or a docstring is no construction); a file that
holds one and is not registered fails `test_every_text_producer_is_registered`, so a producer added without its
case cannot go unbounded unseen.

Registering (the byoo-surface's unit, later, registers its own producers the same way)::

    from shown_registry import register

    def drive(value):                      # one hostile value in, what the producer made out
        yield some_producer(value)

    register("byoo/surface/forms.py", "form refusals", drive)

`drive` is called with each hostile value of `shown_hostile.HOSTILE` (a package adds its own with
`register_hostile`), or with the labels given to `register(..., labels=...)`: a producer that reads a
declaration written by a pairing's author, not data a caller sends, is driven with the texts and scalars a
declaration could hold wrongly (`shown_hostile.DECLARATION`), not with objects whose hash or equality raises. It yields every object the producer made: a dataclass of texts, an exception, a text. It
must not catch what the producer raises past its contract: a raise out of `drive` fails the test. A producer
that only holds the choke point (a class whose `__post_init__` bounds its texts) is registered with
`how="choke-point"`, and one that no input of a user can reach with `how="exempt"` and a reason in `why`.
"""

from __future__ import annotations

import ast
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src"

# the classes whose construction is a text producer, and the suffixes of an exception built from an f-string
PRODUCING = frozenset(
    {
        "Refusal",
        "Finding",
        "Rejection",
        "Refused",
        "Reason",
        "HypotheticalRefused",
        "DeclarationError",
        "CouplingError",
        "AssemblyError",
        "StoreError",
    }
)
INTERPOLATING = ("Error", "Exception", "Refused", "Warning")
HOWS = ("end-to-end", "choke-point", "exempt")


@dataclass(frozen=True)
class Producer:
    source: str  # the file, under `src/`, whose constructions the case covers
    name: str
    drive: Callable[[object], Iterable[object]]
    how: str
    why: str
    labels: frozenset[str] | None  # the hostile values it is driven with (None: every one)


_PRODUCERS: list[Producer] = []


def register(
    source: str,
    name: str,
    drive: Callable[[object], Iterable[object]],
    how: str = "end-to-end",
    why: str = "",
    labels: Iterable[str] | None = None,
) -> None:
    """Register `drive` as the case of the producers in `source` (a path under `src/`, e.g. ``byoo/step/judge.py``)."""
    if how not in HOWS:
        raise ValueError(f"how is one of {HOWS}, not {how!r}")
    if not (SRC / source).is_file():
        raise ValueError(f"{source} is no file under src/")
    if how == "exempt" and not why:
        raise ValueError("an exempt producer says why")
    if any(p.source == source and p.name == name for p in _PRODUCERS):
        raise ValueError(f"{source}: {name!r} is registered already")
    _PRODUCERS.append(
        Producer(source, name, drive, how, why, None if labels is None else frozenset(labels))
    )


def producers() -> tuple[Producer, ...]:
    return tuple(_PRODUCERS)


def registered_sources() -> set[str]:
    return {p.source for p in _PRODUCERS}


def _call_name(node: ast.Call) -> str | None:
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None


def producing_sources(root: Path = SRC) -> dict[str, set[str]]:
    """The files under `root/byoo` that build a text producer, each with the names it builds."""
    found: dict[str, set[str]] = {}
    for path in sorted((root / "byoo").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            name = _call_name(node)
            if name is None:
                continue
            args = [*node.args, *(k.value for k in node.keywords)]
            interpolated = any(isinstance(a, ast.JoinedStr) for a in args)
            if name in PRODUCING or (interpolated and name.endswith(INTERPOLATING)):
                found.setdefault(path.relative_to(root).as_posix(), set()).add(name)
    return found


def unregistered(root: Path = SRC, registered: set[str] | None = None) -> dict[str, set[str]]:
    """The files under `root/byoo` that build a text producer and are not registered, with what they build."""
    held = registered_sources() if registered is None else registered
    return {f: names for f, names in producing_sources(root).items() if f not in held}
