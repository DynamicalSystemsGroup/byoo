"""Admissibility (PC-13 to PC-16): whether an action may be applied at a stage and a record's status.

The evaluator reads the table, the exemptions and the always-admissible set of a process ontology and
answers admit or a typed refusal (`RefusalKind.NOT_ADMISSIBLE`). It holds no rule of any pairing and
words no refusal: a pairing turns the `Refusal` into its own text.

The rule, for an action and a query (a stage, a status, or both; a dimension left `None` is not asked):

1. An always-admissible action is admitted without consulting the table (PC-16).
2. An action the ontology does not declare is refused (cause `UNDECLARED`).
3. An entry is *in scope* when each dimension it fixes is asked, and *matches* when, in addition, each
   dimension it fixes equals the query's. An entry's `None` means any.
4. The action is *closed* when it has an in-scope admitting entry, or has no entry at all: then a
   matching admitting entry is needed, else it is refused (cause `NO_ENTRY`, or `UNRECORDED_STAGE`
   when the stage asked is the unrecorded one). An action open in the asked dimensions is not refused
   for want of an entry.
5. A matching refusing entry refuses the action (cause `REFUSED_BY_ENTRY`, its reason in `required`),
   unless the ontology declares an exemption for the action at that status: then the action is
   admitted and the admission says the status was kept (PC-15).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from byoo.bounded import bound_fields
from byoo.process.ontology import AdmissibilityEntry, ProcessOntology
from byoo.process.refusal import Refusal, RefusalKind, read_status
from byoo.process.stage import plain_name, reads_ontology
from byoo.shown import shown_name, shown_repr


class AdmissibilityCause(StrEnum):
    """Why an action is not admissible, for a pairing's wording (the kind is always NOT_ADMISSIBLE)."""

    UNDECLARED = "undeclared"
    UNRECORDED_STAGE = "unrecorded-stage"
    NO_ENTRY = "no-entry"
    REFUSED_BY_ENTRY = "refused-by-entry"


@dataclass(frozen=True)
class Admission:
    """The action is admitted. `status_kept` is true when a declared exemption admitted it (PC-15)."""

    status_kept: bool = False
    reason: str = ""

    def __post_init__(self) -> None:
        bound_fields(self, "reason")


class Admissibility:
    """The admissibility of the actions of one process ontology."""

    def __init__(self, ontology: ProcessOntology):
        # like `Permissions` and the other engines, it holds the ontology and reads it when it is asked: an
        # ontology that assembly accepted is what it reads (a value that lacks what is read of one is a bounded reason where it is read)
        self._onto = reads_ontology(ontology)
        self._names: frozenset[str] | None = None

    @property
    def _declared(self) -> frozenset[str]:
        if self._names is None:
            self._names = frozenset(a.name for a in self._onto.actions)
        return self._names

    def check(
        self, action: str, *, stage: str | None = None, status: str | None = None
    ) -> Admission | Refusal:
        """Admit `action` at `stage` and `status` (each optional), or refuse it with a typed refusal."""
        onto = self._onto
        where = _where(stage, status)  # the status as shown, safely
        asked = action
        # a name of a str kind is read as its plain characters (no method of it runs); a value of no str kind is no
        # declared action, and is neither hashed nor compared
        action = _plain(asked)
        if action is None:
            return self._refuse(
                asked,
                where,
                AdmissibilityCause.UNDECLARED,
                "a declared action",
                f"action {shown_repr(asked)}, which is not a str",
            )
        if action in onto.always_admissible:
            return Admission()
        # the record's status as `read_status` reads it: a str kind as its characters, any other kind by its kind
        status = read_status(status)
        # a stage of no str kind is an undeclared stage, read as a status is: never compared by a method of its own
        stage = read_status(stage)
        if action not in self._declared:
            return self._refuse(action, where, AdmissibilityCause.UNDECLARED, "a declared action")
        entries = [e for e in onto.admissibility if e.action == action]
        scoped = [e for e in entries if _in_scope(e, stage, status)]
        matching = [e for e in scoped if _matches(e, stage, status)]
        asked = stage is not None or status is not None
        closed = asked and (not entries or any(e.admit for e in scoped))
        if closed and not any(e.admit for e in matching):
            cause = (
                AdmissibilityCause.UNRECORDED_STAGE
                if stage is not None and stage == onto.unrecorded
                else AdmissibilityCause.NO_ENTRY
            )
            return self._refuse(
                action, where, cause, f"an entry admitting `{shown_name(action)}` {where}"
            )
        refusing = [e for e in matching if not e.admit]
        if refusing:
            for x in onto.exemptions:
                if x.action == action and x.status == status:
                    return Admission(status_kept=True, reason=x.reason)
            return self._refuse(
                action, where, AdmissibilityCause.REFUSED_BY_ENTRY, refusing[0].reason
            )
        return Admission()

    def always_open(self, action: str) -> bool:
        """PC-16: `action` is in the always-admissible set."""
        plain = _plain(action)
        return plain is not None and plain in self._onto.always_admissible

    def stages_admitting(self, action: str) -> tuple[str, ...]:
        """The stages, in the ontology's order, in which `action` has an admitting entry (PC-14).

        An always-admissible action is admitted in every stage; an entry whose stage is `None` admits
        in every stage.
        """
        stages = self._onto.stages
        action = _plain(action)
        if action is None:
            return ()
        if action in self._onto.always_admissible:
            return stages
        entries = [e for e in self._onto.admissibility if e.action == action and e.admit]
        if any(e.stage is None for e in entries):
            return stages
        named = {e.stage for e in entries}
        return tuple(s for s in stages if s in named)

    @staticmethod
    def _refuse(
        action: str, where: str, cause: AdmissibilityCause, required: str, found: str = ""
    ) -> Refusal:
        return Refusal(
            RefusalKind.NOT_ADMISSIBLE,
            found=found or f"action `{shown_name(action)}` {where}",
            where=where,
            required=required,
            cause=cause,
        )


_plain = plain_name
"""The characters of an action name of a str kind, as `read_status` reads a status, else None."""


def _where(stage: str | None, status: str | None) -> str:
    parts = []
    if stage is not None:
        parts.append(f"at stage `{shown_name(stage)}`")
    if status is not None:
        parts.append(f"on a record with status `{shown_name(status)}`")
    return " ".join(parts) if parts else "anywhere"


def _in_scope(e: AdmissibilityEntry, stage: str | None, status: str | None) -> bool:
    return (e.stage is None or stage is not None) and (e.status is None or status is not None)


def _matches(e: AdmissibilityEntry, stage: str | None, status: str | None) -> bool:
    return e.stage in (None, stage) and e.status in (None, status)
