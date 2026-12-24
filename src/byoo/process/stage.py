"""The stage engine (PC-7 to PC-12, PC-21): read the stage, list exits, move it only by a listed transition.

The base owns reading and moving the stage (C-3). It reaches the stage only through the state port. A
move is made by a listed transition; any other is refused with a typed refusal that names the move. A
detect predicate advises and never moves (PC-9, C-9): `advise` writes nothing, and a failed detect does
not stop a move. The decider is enforced when the engine is built to enforce it, and only recorded as
claimed otherwise (PC-12); a machine role never decides a person predicate (PC-10, PC-21).
"""

from __future__ import annotations

import functools
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from byoo.process.detect import Advice, DetectRegistry
from byoo.process.ontology import PredicateKind, ProcessOntology, RoleKind, Transition
from byoo.process.port import StatePort
from byoo.process.refusal import Refusal, RefusalKind, read_status
from byoo.shown import LISTED, bounded_text, joined, shown_name, shown_repr

ANY = "*"
"""A transition's target that stands for every declared stage (PC-8: a start from the unrecorded stage)."""

NAME_KIND = "a name of a str kind (a str, a subclass of str or a member of a str enumeration)"


class NotReadable(AttributeError, ValueError, TypeError):
    """What the parent raised as an `AttributeError` or a `TypeError` where a value handed by hand lacks what the engine
    reads of it, as one bounded printable line that names the kind of the value (no method of it runs). It is all three
    classes, so that every `except` of the old code still catches it."""

    def __init__(self, text: str, what: str = "", required: str = "") -> None:
        super().__init__(text)
        self.what, self.required = what, required


def not_of_kind(value: object, what: str, required: str) -> NotReadable:
    """The `NotReadable` of a value of the wrong kind handed where `required` is."""
    return NotReadable(
        bounded_text(f"{what}: {shown_repr(value)}, which is not {required}"), what, required
    )


def read_attr(value: object, name: str, what: str, required: str) -> Any:
    """`value.name` as the parent read it (a duck is simply called); a value that has none is a `NotReadable`."""
    try:
        return getattr(value, name)
    except AttributeError:
        raise not_of_kind(value, what, required) from None


class Reads:
    """A value handed by hand where a declaration is read, read as the parent read it (every attribute is the value's
    own, a duck is simply called); an attribute it lacks is a `NotReadable` that names the kind of the value, not the
    bare `AttributeError`."""

    __slots__ = ("_required", "_value", "_what")

    def __init__(self, value: object, what: str, required: str) -> None:
        self._value, self._what, self._required = value, what, required

    def __getattr__(self, name: str) -> Any:
        return read_attr(self._value, name, self._what, self._required)


def view(value: object, kind: type, what: str) -> Any:
    """`value` itself when it is a `kind` (a subclass is one), else what reads it as the parent did (`Reads`)."""
    return value if issubclass(type(value), kind) else Reads(value, what, f"a {kind.__name__}")


def reads_ontology(value: object) -> Any:
    """The process ontology handed by hand, read as the parent read it (`view`)."""
    return view(value, ProcessOntology, "the process ontology")


def refuses_unreadable(fn: Any) -> Any:
    """The entry `fn` answers with a refusal where it would raise a `NotReadable` (the parent raised there)."""

    @functools.wraps(fn)
    def run(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except NotReadable as err:
            return Refusal(RefusalKind.DECLARATION_UNMET, str(err), err.what, err.required)

    return run


def plain_name(value: object) -> str | None:
    """The characters of a name of a str kind, as `read_status` reads a status left (no method of the value runs),
    else None."""
    plain = read_status(value)
    return plain if type(plain) is str else None


def kind_refusal(value: object, what: str, required: str) -> Refusal:
    """`DECLARATION_UNMET` for a value of the wrong kind handed where `required` is: it is shown as `byoo.shown` shows
    any value (no method of it runs) and never compared."""
    return Refusal(
        RefusalKind.DECLARATION_UNMET,
        found=f"{what}: {shown_repr(value)}, which is not {required}",
        where=what,
        required=required,
    )


class MoveCause(StrEnum):
    """Why an undeclared move is undeclared, for a pairing's wording."""

    NOT_A_STAGE = "not-a-stage"
    ALREADY_THERE = "already-there"
    NO_TRANSITION = "no-transition"


@dataclass(frozen=True)
class ResolvedMove:
    """A move that can be made: the listed transition, the stage it leaves and the one it enters."""

    transition: Transition
    from_: str
    to: str


@dataclass(frozen=True)
class Moved:
    """A move made. `decider` is the transition's decider; `decider_checked` says whether it was enforced
    (True) or only claimed (False). `advice` is the detect's answer when the predicate is a detect."""

    transition: Transition
    from_: str
    to: str
    decider: str
    decider_checked: bool
    advice: Advice | None


class StageEngine:
    """Reads and moves the stage of one process state, under one process ontology."""

    def __init__(
        self,
        ontology: ProcessOntology,
        port: StatePort,
        registry: DetectRegistry | None = None,
        *,
        enforce_deciders: bool = False,
    ):
        self.ontology = ontology
        self._onto = reads_ontology(ontology)
        self.port = port
        self.registry = registry
        self.enforce_deciders = enforce_deciders

    def current(self) -> str:
        """The stage now, read through the port; the unrecorded stage when none is recorded."""
        return self.port.read_stage()

    def exits(self, stage: str | None = None) -> tuple[Transition, ...]:
        """The listed transitions out of `stage` (default: the current stage), in declared order."""
        # a stage of no str kind is no declared stage (as a status left is read): no transition leaves it
        frm = self.current() if stage is None else read_status(stage)
        return tuple(t for t in self._onto.transitions if t.from_ == frm)

    def advise(self, transition: Transition, subject: Any) -> Advice | None:
        """The answer of a detect predicate's reader, or None for a person predicate. Writes nothing."""
        transition = view(transition, Transition, "the transition")
        if transition.trigger is not PredicateKind.DETECT:
            return None
        if self.registry is None:
            raise KeyError(
                f"no reader registry: cannot evaluate {shown_repr(transition.predicate)}"
            )
        return self.registry.evaluate(transition.predicate, subject)

    def resolve_move(self, to: str) -> ResolvedMove | Refusal:
        """The move to `to` from the current stage, or the refusal that names it. Writes nothing."""
        frm = self.current()
        name = plain_name(to)  # a stage of no str kind is no declared stage, and is never compared
        if name is None or name not in self._onto.stages:
            return Refusal(
                RefusalKind.UNDECLARED_MOVE,
                f"{shown_repr(to)} is not a declared stage",
                f"move {shown_name(frm)} to {shown_name(to)}",
                f"one of {joined(self._onto.stages, limit=LISTED) or 'no stage'}",
                MoveCause.NOT_A_STAGE,
            )
        if name == frm:
            return Refusal(
                RefusalKind.UNDECLARED_MOVE,
                f"already in {shown_name(to)}",
                f"move {shown_name(frm)} to {shown_name(to)}",
                "a different stage",
                MoveCause.ALREADY_THERE,
            )
        for t in self.exits(frm):
            if t.to in (name, ANY):
                return ResolvedMove(t, frm, to)  # the stage as it was passed
        return Refusal(
            RefusalKind.UNDECLARED_MOVE,
            f"no transition from {shown_name(frm)} to {shown_name(to)} is listed",
            f"move {shown_name(frm)} to {shown_name(to)}",
            "a listed transition",
            MoveCause.NO_TRANSITION,
        )

    @refuses_unreadable
    def check_decider(self, t: Transition, role: str | None) -> Refusal | None:
        """PC-12, PC-21: refuse a move by a role that may not make it, else None."""
        t = view(t, Transition, "the transition")
        acting = self.port.acting_role() if role is None else role
        if acting is not None:
            plain = plain_name(acting)
            if plain is None:
                return kind_refusal(acting, "the role", NAME_KIND)
            acting = plain
        kinds = {r.name: r.kind for r in self._onto.roles}
        where = f"move {shown_name(t.from_)} to {shown_name(t.to)} ({shown_name(t.id)})"
        if t.trigger is PredicateKind.PERSON and kinds.get(acting) is RoleKind.MACHINE:
            return Refusal(
                RefusalKind.MACHINE_DECIDES_PERSON,
                f"role {shown_repr(acting)} is a machine role",
                where,
                f"a person to say: {shown_name(t.predicate)}",
            )
        if self.enforce_deciders and acting != t.decider:
            return Refusal(
                RefusalKind.DECIDER_NOT_ALLOWED,
                f"role {shown_repr(acting)} tried the move",
                where,
                f"the decider, role {shown_repr(t.decider)}",
            )
        return None

    def move(self, to: str, *, role: str | None = None, subject: Any = None) -> Moved | Refusal:
        """Move to `to` by a listed transition and write the stage through the port; else a refusal."""
        planned = self.resolve_move(to)
        if isinstance(planned, Refusal):
            return planned
        t = planned.transition
        refusal = self.check_decider(t, role)
        if refusal is not None:
            return refusal
        advice = self.advise(t, subject)  # advice never blocks (PC-9)
        self.port.write_stage(planned.to)
        return Moved(t, planned.from_, planned.to, t.decider, self.enforce_deciders, advice)
