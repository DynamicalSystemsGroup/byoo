"""The seam of assembly (WP42, D-1): the refusal, the error carrying every refusal, the declared names, the assembly
check, and the reading of a collection of names.

A refusal is a conformance finding: the check, the part or coupling and the declared names or places, never the
offending value (LR-6, K-S2). The module imports only the standard library and :mod:`byoo.values`, nothing of another
part, so WP43 and WP44 may import it without a cycle (default 8).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from byoo.values import is_name

__all__ = [
    "NAME_SHOWN",
    "TEXT_BOUND",
    "AssemblyCheck",
    "AssemblyRefused",
    "DeclaredNames",
    "Refusal",
    "read_names",
]

TEXT_BOUND = 4000
"""The most characters of an error's message."""
NAME_SHOWN = 200
"""The most characters of a name shown whole; a longer one is cut and its length given."""

_COLLECTIONS = (tuple, list)


def _shown(name: str, bound: int = NAME_SHOWN) -> str:
    """`name` cut to `bound` characters, each character `str.isprintable` rejects written as ``ascii`` writes it."""
    cut = name[:bound]
    text = "".join(c if c.isprintable() else ascii(c)[1:-1] for c in cut)
    return text if cut == name else f"{text}... ({len(name)} characters)"


@dataclass(frozen=True)
class Refusal:
    """One fault assembly finds: the `check` failed, the `part` or coupling, and the declared `names` involved or the
    places of a value that cannot be named (``kinds[1]``), never a value. Every field is exact text, else ``TypeError``:
    the base builds a refusal, and no value of the author's reaches its words."""

    check: str
    part: str
    names: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        texts = (self.check, self.part, *self.names) if type(self.names) is tuple else ()
        if not texts or not all(type(t) is str for t in texts):
            raise TypeError(
                "a refusal holds only exact text: its check, its part and a tuple of names"
            )

    def __str__(self) -> str:
        shown = f" ({', '.join(map(_shown, self.names))})" if self.names else ""
        return f"{self.check}: {self.part}{shown}"


class AssemblyRefused(ValueError):
    """Assembly refused a declaration. :attr:`refusals` holds every refusal, in the order the checks ran; the message
    shows them one to a line, at most `TEXT_BOUND` characters, and counts the rest."""

    def __init__(self, refusals: tuple[Refusal, ...]):
        self.refusals = tuple(refusals)
        super().__init__(_message(self.refusals))


def _message(refusals: tuple[Refusal, ...]) -> str:
    budget = TEXT_BOUND - 40  # room for the last line, whatever the count
    lines: list[str] = []
    used = 0
    for k, refusal in enumerate(refusals):
        line = _shown(str(refusal), 2 * NAME_SHOWN)  # every line escaped, one refusal to a line
        if used + len(line) + 1 > budget:
            return "\n".join([*lines, f"... ({len(refusals) - k} more refusals)"])
        lines.append(line)
        used += len(line) + 1
    return "\n".join(lines)


@dataclass(frozen=True)
class DeclaredNames:
    """The names a game's parts declare, the one form every assembly check reads (fixed at WP42-W1), each a frozenset
    of exact text, empty until its part is built: the world model's kinds of fact and event kinds (C-P1); the rules'
    stages, AICC loops' steps (``aicc``), actions, named conditions, event kinds and deviation places (C-P2); the
    roles (C-P5); the metrics and the vector's rules (C-P3); the couplings' names (C-K1 to C-K7)."""

    kinds: frozenset[str] = frozenset()
    world_event_kinds: frozenset[str] = frozenset()
    stages: frozenset[str] = frozenset()
    aicc: frozenset[str] = frozenset()
    actions: frozenset[str] = frozenset()
    conditions: frozenset[str] = frozenset()
    process_event_kinds: frozenset[str] = frozenset()
    places: frozenset[str] = frozenset()
    roles: frozenset[str] = frozenset()
    metrics: frozenset[str] = frozenset()
    metric_rules: frozenset[str] = frozenset()
    couplings: frozenset[str] = frozenset()


@runtime_checkable
class AssemblyCheck(Protocol):
    """What a part or hookup declared in its own module brings to assembly (WP43's ledger slot; WP44's hookups);
    `part` is its name, as its refusals give it."""

    part: str

    def refusals(self, names: DeclaredNames) -> tuple[Refusal, ...]:
        """Every refusal of this part's declaration, read against the names the other parts declare."""
        ...


def read_names(part: str, place: str, values: object) -> tuple[frozenset[str], tuple[Refusal, ...]]:
    """The names `part` declares at `place`, exactly a tuple or a list, and a refusal per fault in the
    order read: a collection of another kind, an entry not a name (by its place, ``place[k]``), a name declared twice
    (by the name). After the first mission's ``Names``, simplified."""
    if not any(type(values) is kind for kind in _COLLECTIONS):
        return frozenset(), (Refusal("names are a tuple or a list", part, (place,)),)
    seen: set[str] = set()
    refusals: list[Refusal] = []
    for k, value in enumerate(values):  # type: ignore[arg-type]
        if not is_name(value):
            refusals.append(Refusal("a declared name is exact text", part, (f"{place}[{k}]",)))
        elif value in seen:
            refusals.append(Refusal("a declared name is declared once", part, (value,)))
        else:
            seen.add(value)
    return frozenset(seen), tuple(refusals)
