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
from byoo.coupling.kinds import missed, refused
from byoo.kinds_of import bounded_lines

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
        bound_fields(self, "found", "where", "required")

    def __str__(self) -> str:
        return f"{self.id}: found {self.found}; where {self.where}; required {self.required}"


class CouplingError(ValueError):
    """A declaration was refused; `reasons` holds every reason. The text of the error is the reasons one to a line,
    at most the bound of a text: those that do not fit are named by their count in a last line
    (`... (N more reasons)`)."""

    def __init__(self, reasons: Iterable[Reason]):
        try:
            held = tuple(reasons)
        except TypeError as error:
            raise refused(
                error, "reasons", reasons, "which is not an iterable of reasons"
            ) from None
        self.reasons = held
        super().__init__(bounded_lines([str(r) for r in held], "reasons") or "declaration refused")


@dataclass(frozen=True)
class StatusSet:
    """An ordered status set, least advanced first (PC-4). Position is the only comparison."""

    names: tuple[str, ...]

    def __contains__(self, status: object) -> bool:
        try:
            return status in self.names
        except TypeError as error:
            raise missed(error, "status", (status,), self.names) from None

    def rank(self, status: str) -> int:
        try:
            return self.names.index(status)
        except (AttributeError, TypeError, ValueError) as error:
            raise missed(error, "status", (status,), self.names) from None


@dataclass(frozen=True)
class TierSet:
    """The tiers the process ontology declares (PC-28), strictest first."""

    names: tuple[str, ...]

    def __contains__(self, tier: object) -> bool:
        try:
            return tier in self.names
        except TypeError as error:
            raise missed(error, "tier", (tier,), self.names) from None

    def stricter(self, a: str, b: str) -> bool:
        """Whether tier `a` is strictly stricter than tier `b`."""
        try:
            return self.names.index(a) < self.names.index(b)
        except (AttributeError, TypeError, ValueError) as error:
            raise missed(error, "tier", (a, b), self.names) from None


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
