"""The stage engine (PC-7 to PC-12, PC-21): read the stage, list exits, move it only by a listed transition.

The base owns reading and moving the stage (C-3). It reaches the stage only through the state port. A
move is made by a listed transition; any other is refused with a typed refusal that names the move. A
detect predicate advises and never moves (PC-9, C-9): `advise` writes nothing, and a failed detect does
not stop a move. The decider is enforced when the engine is built to enforce it, and only recorded as
claimed otherwise (PC-12); a machine role never decides a person predicate (PC-10, PC-21).
"""

from __future__ import annotations

import types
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


def not_of_kind(value: object, what: str, required: str) -> ValueError:
    """The `ValueError` of a value of the wrong kind handed where `required` is: one bounded printable line that shows
    the value as `byoo.shown` shows any value (no method of it runs). A `ValueError`, as an entry that answers with a
    value and no refusal says it; never an `AttributeError` or a `TypeError` from reading the value."""
    return ValueError(bounded_text(f"{what}: {shown_repr(value)}, which is not {required}"))


def read_ontology(value: object) -> ProcessOntology:
    """`value` itself when it is a process ontology (an instance of `ProcessOntology` or of a subclass of it, read by
    `type` alone, so no method of the value runs), else a `ValueError` of one bounded printable line that says what was
    handed. The engines and the checks of a declaration take the ontology by hand and read it when asked; this is the
    one judgment of what they are handed, made where they are built or first read it. What an ontology holds is
    judged by assembly (`check_process`), not here."""
    if issubclass(type(value), ProcessOntology):
        return value  # type: ignore[return-value]
    raise not_of_kind(value, "the process ontology", "a process ontology")


def read_declaration(value: object, kind: type, what: str) -> None:
    """Nothing when `value` is a declaration of `kind` (a subclass of it is one), else a `ValueError` of one bounded
    printable line; read by `type` alone."""
    if not issubclass(type(value), kind):
        raise not_of_kind(value, what, f"a {kind.__name__}")


def _on_type(t: type, name: str) -> bool:
    """Whether the type `t` has a callable `name` among the entries of its own classes (nothing is run)."""
    for k in t.__mro__:
        entry = vars(k).get(name)
        if entry is not None:
            return callable(entry) or isinstance(entry, classmethod)
    return False


def _plain_lookup(t: type) -> bool:
    """Whether attributes of an instance of `t` are looked up plainly: no `__getattribute__` or `__getattr__` of its
    own, and the `__dict__` is the interpreter's (a getset or member descriptor of the class, or none)."""
    if t.__getattribute__ is not object.__getattribute__:
        return False
    if any("__getattr__" in vars(k) for k in t.__mro__):
        return False
    held = next((vars(k)["__dict__"] for k in t.__mro__ if "__dict__" in vars(k)), None)
    return held is None or type(held) in (types.GetSetDescriptorType, types.MemberDescriptorType)


def reads_as(value: object, *methods: str) -> bool:
    """Whether `value` has each of the named methods, as its type does or as an entry of the instance (a
    `SimpleNamespace`, an object that sets them in `__init__`): the shape an object of the author's own kind is
    accepted by, as the declaration's own class is. Nothing of the value runs: the type is read by its classes'
    own entries, the instance only where the type keeps the plain attribute lookup (`_plain_lookup`) by reading its
    `__dict__` with `object.__getattribute__`; a value whose type overrides the lookup is judged by its type alone,
    and a special method (`__iter__`) is only ever the type's."""
    t = type(value)
    held = None
    for m in methods:
        if _on_type(t, m):
            continue
        if m.startswith("__") or not _plain_lookup(t):
            return False
        if held is None:
            try:
                held = object.__getattribute__(value, "__dict__")
            except AttributeError:
                return False  # no instance `__dict__` (slots)
        entry = held.get(m) if type(held) is dict else None
        if entry is None or not callable(entry):
            return False
    return True


def holds_names(value: object) -> bool:
    """Whether `value` is something read as a sequence of its items (its type iterates: `__iter__`, or the sequence
    protocol `__getitem__`) and no text (`str`, `bytes`, `bytearray`, whose characters are never read as names); judged
    by the type alone, so that nothing of the value runs."""
    t = type(value)
    if issubclass(t, (str, bytes, bytearray)):
        return False
    return reads_as(value, "__iter__") or reads_as(value, "__getitem__")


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
        self.ontology = read_ontology(ontology)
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
        return tuple(t for t in self.ontology.transitions if t.from_ == frm)

    def advise(self, transition: Transition, subject: Any) -> Advice | None:
        """The answer of a detect predicate's reader, or None for a person predicate. Writes nothing."""
        read_declaration(transition, Transition, "the transition")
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
        if name is None or name not in self.ontology.stages:
            return Refusal(
                RefusalKind.UNDECLARED_MOVE,
                f"{shown_repr(to)} is not a declared stage",
                f"move {shown_name(frm)} to {shown_name(to)}",
                f"one of {joined(self.ontology.stages, limit=LISTED) or 'no stage'}",
                MoveCause.NOT_A_STAGE,
            )
        to = name
        if to == frm:
            return Refusal(
                RefusalKind.UNDECLARED_MOVE,
                f"already in {shown_name(to)}",
                f"move {shown_name(frm)} to {shown_name(to)}",
                "a different stage",
                MoveCause.ALREADY_THERE,
            )
        for t in self.exits(frm):
            if t.to in (to, ANY):
                return ResolvedMove(t, frm, to)
        return Refusal(
            RefusalKind.UNDECLARED_MOVE,
            f"no transition from {shown_name(frm)} to {shown_name(to)} is listed",
            f"move {shown_name(frm)} to {shown_name(to)}",
            "a listed transition",
            MoveCause.NO_TRANSITION,
        )

    def check_decider(self, t: Transition, role: str | None) -> Refusal | None:
        """PC-12, PC-21: refuse a move by a role that may not make it, else None."""
        if not issubclass(type(t), Transition):
            return kind_refusal(t, "the transition", "a transition")
        acting = self.port.acting_role() if role is None else role
        if acting is not None:
            plain = plain_name(acting)
            if plain is None:
                return kind_refusal(acting, "the role", NAME_KIND)
            acting = plain
        kinds = {r.name: r.kind for r in self.ontology.roles}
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
