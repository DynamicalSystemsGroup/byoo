"""The process-ontology structures: what a pairing declares as data.

Holds the declarations of PC-3 to PC-8 (status-bearing types, the ordered status set, the initial
status, status changes, the stage set and transitions), PC-12 (deciders), PC-13 to PC-16 (actions,
the admissibility table, exemptions, the always-admissible set), PC-20 (roles), PC-22 (permissions
with an enforcement mode) and PC-23 (attribution). The structures are frozen, typed, in-memory
values; the base reads no file format. They hold no value of any pairing, and nothing here acts on
them: the engine and the assembly checks read them.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class RoleKind(StrEnum):
    """PC-20: who a role stands for."""

    PERSON = "person"
    MACHINE = "machine"


class PredicateKind(StrEnum):
    """PC-8: how a transition's predicate is met."""

    DETECT = "detect"
    PERSON = "person"


class Direction(StrEnum):
    """PC-8: the direction of a transition."""

    START = "start"
    FORWARD = "forward"
    BACKWARD = "backward"


class Effect(StrEnum):
    """PC-13: what a declared action changes."""

    READ = "read"
    RECORD = "record"
    STATUS = "status"
    STAGE = "stage"


class Enforcement(StrEnum):
    """PC-22: who enforces a permission rule."""

    BASE = "base"
    OUTSIDE = "outside"


class Attribution(StrEnum):
    """PC-23: whether an action must carry its actor."""

    REQUIRED = "required"
    OPTIONAL = "optional"
    NONE = "none"


@dataclass(frozen=True)
class Role:
    """PC-20: a role is a name and a kind."""

    name: str
    kind: RoleKind


@dataclass(frozen=True)
class StatusScheme:
    """PC-3, PC-4, PC-5: status-bearing record types, their ordered statuses and the initial one.

    `values` runs from the least element upward, so the order is the tuple's order and the least
    element is its first value. Values are opaque to the base. A pairing may also name the least element
    it means (`declared_least`); assembly refuses one that is not the first member (RR-13).
    """

    record_types: tuple[str, ...]
    values: tuple[str, ...]
    initial: str
    declared_least: str | None = None

    @property
    def least(self) -> str:
        return self.values[0]

    def rank(self, value: str) -> int:
        try:
            return self.values.index(value)
        except ValueError:
            raise ValueError(f"status {value!r} is not in the set {self.values!r}") from None

    def at_or_above(self, value: str, threshold: str) -> bool:
        """PC-4: `value` is at or above `threshold` in the order."""
        return self.rank(value) >= self.rank(threshold)


@dataclass(frozen=True)
class Transition:
    """PC-8: a stage transition as a tuple. `from_` may be the unrecorded stage.

    `predicate` is the words a person attests (PC-10) or the name of the reader function (PC-11).
    `guard` optionally names a guard function the pairing supplies (PC-17).
    """

    id: str
    from_: str
    to: str
    trigger: PredicateKind
    decider: str
    direction: Direction
    predicate: str = ""
    guard: str | None = None


@dataclass(frozen=True)
class StatusChange:
    """PC-6: a permitted change of a record's status, with the shape of a transition."""

    id: str
    from_: str
    to: str
    decider: str
    guard: str | None = None


@dataclass(frozen=True)
class Action:
    """PC-13: a declared action, what it changes, and whether it must carry its actor (PC-23)."""

    name: str
    effect: Effect
    attribution: Attribution = Attribution.NONE


@dataclass(frozen=True)
class AdmissibilityEntry:
    """PC-14: one row of the admissibility table; `None` for stage or status means any."""

    action: str
    stage: str | None = None
    status: str | None = None
    admit: bool = True
    reason: str = ""


@dataclass(frozen=True)
class Exemption:
    """PC-15: an action that rewrites a record in a refused status and keeps the status."""

    action: str
    status: str
    reason: str = ""


@dataclass(frozen=True)
class PermissionRule:
    """PC-22: role, action, optional status and stage, allow or deny, reason, enforcement.

    For an action that changes a status, `status` is the status it sets and `from_status` the status it
    leaves; for any other action `status` is the status of the record it touches. `remedy` says what to do
    instead, for the pairing's wording. A role of `*` is every role.
    """

    role: str
    action: str
    allow: bool = True
    reason: str = ""
    status: str | None = None
    stage: str | None = None
    enforcement: Enforcement = Enforcement.BASE
    from_status: str | None = None
    remedy: str = ""


@dataclass(frozen=True)
class ProcessOntology:
    """A process ontology: the declarations of a pairing's process, all optional.

    `unrecorded` names the pseudo-stage "no stage recorded" (PC-7); `stages` is empty for a pairing
    with no lifecycle (C-5).
    """

    roles: tuple[Role, ...] = ()
    unrecorded: str | None = None
    stages: tuple[str, ...] = ()
    transitions: tuple[Transition, ...] = ()
    status_schemes: tuple[StatusScheme, ...] = ()
    status_changes: tuple[StatusChange, ...] = ()
    actions: tuple[Action, ...] = ()
    admissibility: tuple[AdmissibilityEntry, ...] = ()
    exemptions: tuple[Exemption, ...] = ()
    always_admissible: frozenset[str] = frozenset()
    permissions: tuple[PermissionRule, ...] = ()

    def action(self, name: str) -> Action:
        for a in self.actions:
            if a.name == name:
                return a
        raise KeyError(f"action {name!r} is not declared")
