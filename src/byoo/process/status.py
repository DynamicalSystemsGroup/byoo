"""Status changes and their guards (PC-6, PC-12, PC-17): decide whether a record's status may change.

A status change is declared (`StatusChange`) with a decider and optionally a guard; the first declared
change whose ends cover a move from one status to another is the change that move is (so a pairing lists
the specific changes before a general one). The gate decides and writes nothing: the pairing writes the
status through its own storage once the gate has not refused (R-13).

`decide` runs the checks in one order: permission (PC-22), decider (PC-12, when built to enforce it), then
the guard (PC-17). A pairing whose front-ends need another order calls `permissions` and `guard` apart.
The gate holds no rule and no wording of any pairing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from byoo.process.guard import GuardRegistry
from byoo.process.ontology import ProcessOntology, StatusChange
from byoo.process.permission import Permissions, Permitted
from byoo.process.refusal import Refusal, RefusalKind, status_kind_refusal
from byoo.process.stage import ANY
from byoo.shown import shown_name, shown_repr


@dataclass(frozen=True)
class StatusAllowed:
    """A status change the gate did not refuse. `decider_checked` says whether the decider was enforced
    (True) or only claimed (False); `recorded` holds the rules enforced outside the base that matched."""

    change: StatusChange
    decider_checked: bool
    permitted: Permitted


def _status_to_refusal(to: object, detail: object = None) -> Refusal | None:
    """The refusal of a status to that is not exactly a text. The status left is not refused (`_left`)."""
    return status_kind_refusal(to, "the status to", False, detail)


def _left(current: object) -> str | None:
    """The status left as it is read: a text as it is, anything else by its kind alone, as none. It names no status,
    so only a change declared from any status applies to it, and no method of it runs."""
    return current if type(current) is str else None


class StatusGate:
    """The status changes of one process ontology, with the guards a pairing supplies."""

    def __init__(
        self,
        ontology: ProcessOntology,
        guards: GuardRegistry | None = None,
        *,
        enforce_deciders: bool = False,
    ):
        self.ontology = ontology
        self.guards = guards
        self.enforce_deciders = enforce_deciders
        self.permissions = Permissions(ontology)

    def change(self, current: Any, to: str) -> StatusChange | None:
        """The declared change from `current` to `to`, or None when it is no change or none is declared. A status
        left that is not exactly a text is read by its kind alone (`_left`); a status to that is not declares none."""
        if type(to) is not str:
            return None
        left = _left(current)
        if left == to:
            return None
        for c in self.ontology.status_changes:
            if c.from_ in (left, ANY) and c.to in (to, ANY):
                return c
        return None

    def guard(self, current: Any, to: str, subject: Any) -> Refusal | None:
        """Run the guard of the change from `current` to `to` on `subject`; a failing guard is a refusal, and so
        is a status to that is not exactly a text: its detail is a tuple, empty, as the detail of a failing guard is a
        tuple of what it found, for a caller that reads every guard's detail so."""
        refusal = _status_to_refusal(to, ())
        if refusal is not None:
            return refusal
        c = self.change(current, to)
        if c is None or c.guard is None:
            return None
        if self.guards is None:
            raise KeyError(f"no guard registry: cannot run {shown_repr(c.guard)}")
        verdict = self.guards.run(c.guard, subject)
        if verdict.passes:
            return None
        return Refusal(
            RefusalKind.GUARD_FAILED,
            found=verdict.found,
            where=f"status change {shown_name(c.id)}: {shown_name(current)} to {shown_name(to)}",
            required=verdict.required,
            cause=c.guard,
            detail=verdict.account,
        )

    def decide(
        self,
        action: str,
        current: Any,
        to: str,
        *,
        role: str,
        subject: Any = None,
        stage: str | None = None,
    ) -> StatusAllowed | Refusal:
        """May `role` change a record from `current` to `to` by `action`? Refuse, or say what applies."""
        refusal = _status_to_refusal(to)
        if refusal is not None:
            return refusal
        c = self.change(current, to)
        if c is None:
            return Refusal(
                RefusalKind.UNDECLARED_MOVE,
                found=f"no status change from {shown_name(current)} to {shown_name(to)} is declared",
                where=f"change {shown_name(current)} to {shown_name(to)}",
                required="a declared status change",
            )
        got = self.permissions.check(role, action, stage=stage, status=to, from_status=current)
        if isinstance(got, Refusal):
            return got
        if self.enforce_deciders and c.decider not in (role, ANY):
            return Refusal(
                RefusalKind.DECIDER_NOT_ALLOWED,
                found=f"role {shown_repr(role)} tried the change",
                where=f"change {shown_name(current)} to {shown_name(to)} ({shown_name(c.id)})",
                required=f"the decider, role {shown_repr(c.decider)}",
            )
        refusal = self.guard(current, to, subject)
        if refusal is not None:
            return refusal
        return StatusAllowed(c, self.enforce_deciders, got)
