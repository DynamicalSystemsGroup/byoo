"""The coupling-constraint form (CC-2, CC-11): what a pairing may say about how a status binds a domain
constraint, and the facts a declaration is read against.

A declaration is data. The base reads a status only through the ordered status set it is handed (`StatusSet`,
least advanced first) and never by comparing a status to a name it knows. Nothing here imports the process or
domain factors: what a declaration refers to (the domain constraints and their own tiers, the status-bearing
types and their sets, the tiers, the derived values and the actions that write them) arrives as `Facts`.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field

from byoo.bounded import bound_fields
from byoo.coupling.kinds import read, want
from byoo.kinds_of import bounded_lines, str_kind_text
from byoo.shown import bounded_text, shown_list, shown_repr

KINDS = ("threshold", "ladder", "aggregate")  # CC-11: the closed set of laws
DIRECTION = "process-to-domain"  # CC-2: the only direction (X_P to X_D)


@dataclass(frozen=True)
class Reason:
    """One reason a declaration is refused, in the message form of the assembly checks."""

    id: str  # RR-n
    found: str
    where: str
    required: str

    def __post_init__(self) -> None:
        # a part is at most one bounded printable line, whoever builds the reason
        bound_fields(self, "id", "found", "where", "required")

    def __str__(self) -> str:
        return f"{self.id}: found {self.found}; where {self.where}; required {self.required}"


class CouplingError(ValueError):
    """A declaration was refused; `reasons` holds every reason. The text of the error is the reasons one to a line,
    at most the bound of a text: the reasons that do not fit are named by their count in a last line
    (`... (N more reasons)`)."""

    def __init__(self, reasons: Iterable[Reason]):
        self.reasons = tuple(
            want(r, Reason, f"entry {k} of reasons", "a reason")
            for k, r in enumerate(read(reasons, "reasons"))
        )
        super().__init__(bounded_lines(self.reasons, "reasons") or "declaration refused")


def _place(names: object, value: object, what: str) -> int | None:
    """The position of `value` among `names`, or None. A value or an entry that is no str matches nothing and no
    method of it runs; a name of a str kind is read as its plain characters. `names` is any collection of names
    (a tuple, a list, a set, any iterable that is no text), read whole."""
    held = list(read(names, f"names of the {what} set"))
    plain = str_kind_text(value)
    if plain is not None:
        for i, n in enumerate(held):
            if str_kind_text(n) == plain:
                return i
    return None


def _position(names: object, value: object, what: str) -> int:
    i = _place(names, value, what)
    if i is None:
        raise ValueError(bounded_text(f"{what} {shown_repr(value)} is not in {shown_list(names)}"))
    return i


@dataclass(frozen=True)
class StatusSet:
    """An ordered status set, least advanced first (PC-4). Position is the only comparison."""

    names: tuple[str, ...]

    def __contains__(self, status: object) -> bool:
        return _place(self.names, status, "status") is not None

    def rank(self, status: str) -> int:
        return _position(self.names, status, "status")


@dataclass(frozen=True)
class TierSet:
    """The tiers the process ontology declares (PC-28), strictest first."""

    names: tuple[str, ...]

    def __contains__(self, tier: object) -> bool:
        return _place(self.names, tier, "tier") is not None

    def stricter(self, a: str, b: str) -> bool:
        """Whether tier `a` is strictly stricter than tier `b`."""
        return _position(self.names, a, "tier") < _position(self.names, b, "tier")


@dataclass(frozen=True)
class OwnConstraint:
    """A domain constraint as the domain description gives it (DC-9): its own tier and sense."""

    tier: str
    sense: str = "soft"  # hard or soft


@dataclass(frozen=True)
class Facts:
    """What a declaration is read against. All of it is handed in; the base reads nothing else."""

    statuses: Mapping[str, StatusSet]  # status-bearing type -> its ordered set
    tiers: TierSet
    constraints: Mapping[str, OwnConstraint]  # declared domain constraints
    derived: Collection[str] = frozenset()  # declared derived domain values
    written_by: Mapping[str, tuple[str, ...]] = field(
        default_factory=dict
    )  # derived value -> actions


@dataclass(frozen=True)
class Rung:
    """One rung of a ladder: from `status` upward the finding has `tier`, or None for silent."""

    status: str
    tier: str | None


@dataclass(frozen=True)
class Coupling:
    """A coupling constraint (CC-2). `constraint` is the domain constraint (or, for an aggregate, the derived
    value) it acts on; `status_type` is the status-bearing type whose status is read."""

    id: str
    kind: str  # one of KINDS
    constraint: str
    status_type: str
    reason: str
    direction: str = DIRECTION
    threshold: str | None = None  # kind threshold (CC-3): the status it takes effect from
    ladder: tuple[Rung, ...] = ()  # kind ladder (CC-4)
    tier: str | None = None  # kind aggregate (CC-6): the tier named
