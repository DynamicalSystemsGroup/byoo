"""The process half of assembly (mission R-3): is a process ontology, taken alone, well formed?

Holds check 1 of `docs/contracts/assembly-checks.md` (AX-1 to AX-6, AX-21) for the reasons RR-1 to RR-10,
RR-12 to RR-23, RR-24, RR-25, RR-76, RR-77 and RR-84 (R2: an action that changes a record or a status
lists the record types it may write), over the declarations of PC-3 to PC-8, PC-10 to PC-16, PC-20,
PC-22, PC-23, PC-30 and PC-32. RR-11 is withdrawn (C-9); RR-26 to RR-28 (tiers, waivers) and the checks that
need a domain ontology are the pair and tier checks. The check judges form and not policy: any set of
stages, statuses, roles and rules is accepted if it is well formed.

Every reason found is reported, not the first. A rejection has the form of a refusal (PC-25): what was
found, where, and what is required, with its code. A status named by a declaration is checked against the
declared status sets only when at least one set is declared: with none, there is nothing to check it
against. A signature (PC-26) is the attachment of kind attestation (PC-32): RR-8 refuses a move that needs
one and has no person among its deciders.
"""

from __future__ import annotations

import itertools
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from enum import Enum

from byoo.bounded import bound_fields
from byoo.process.kinds import process_kinds
from byoo.process.ontology import (
    ACTOR_ATTACHMENT,
    RESERVED_RECORD_KEYS,
    STATUS_FIELD,
    STATUS_FIELD_LENGTH,
    Attribution,
    Direction,
    Effect,
    Enforcement,
    PredicateKind,
    ProcessOntology,
    RoleKind,
)
from byoo.process.stage import ANY
from byoo.shown import (
    LISTED,
    TEXT_BOUND,
    joined,
    shown_list,
    shown_name,
    shown_repr,
    sorted_names,
)

WHERE = "check 1, process ontology, "


@dataclass(frozen=True)
class Rejection:
    """One reason an assembly is refused, the one reason type of every check (the domain, pair and tier checks import it):
    its id (an RR id), what was found, where (the check, the ontology and the declaration, so the heading is
    in `where`), and what is required."""

    id: str
    found: str
    where: str
    required: str

    def __post_init__(self) -> None:
        bound_fields(self, "id", "found", "where", "required")

    def __str__(self) -> str:
        return f"{self.id}: found {self.found}; at {self.where}; required {self.required}."


class AssemblyError(ValueError):
    """Assembly refused an instance; `rejections` holds every reason found, and `notes` the lines a run adds
    after them (the composing entry says there whether check 3 ran)."""

    def __init__(self, rejections: tuple[Rejection, ...], notes: tuple[str, ...] = ()):
        self.rejections = rejections
        self.notes = notes
        super().__init__(_message(rejections, notes))


def _message(rejections: Sequence[Rejection], notes: Sequence[str]) -> str:
    """The lines of an assembly error (the text of each reason, then each note), one to a line, whole when they are
    at most `TEXT_BOUND` characters; else as many lines as fit, each shown as a name is (its first `NAME_SHOWN`
    characters and its length), and the count of the rest. The lines are read one at a time and reading stops
    once the cut is known, so no more than the bound is held whatever the number of reasons; every reason found is
    held by `AssemblyError.rejections`."""
    total = len(rejections) + len(notes)
    whole: list[str] = []  # the lines, while they are within the bound
    size = -1  # the length of the whole text
    kept: list[str] = []  # the lines of the cut text
    room = 0
    full = False
    for line in itertools.chain((str(r) for r in rejections), notes):
        size += len(line) + 1
        if size <= TEXT_BOUND:
            whole.append(line)
        if not full:
            shown = shown_name(line)
            if room + len(shown) + 1 > TEXT_BOUND - 30:
                full = True
            else:
                kept.append(shown)
                room += len(shown) + 1
        if full and size > TEXT_BOUND:
            break
    if size <= TEXT_BOUND:
        return "\n".join(whole)
    kept.append(f"and {total - len(kept)} more")
    return "\n".join(kept)


def member_of(kind: type[Enum], value: object) -> Enum | None:
    """The member of the enumeration of texts `kind` that `value` names, or None, read through the enumeration's
    own table of values so that no method of `value` runs and no `ValueError` is built (its text would call the
    `repr` of a value the declaration got wrong). A member is itself; a text (a subclass of `str` included) is
    read as its own characters; any other value names no member."""
    if issubclass(type(value), kind):
        return value  # type: ignore[return-value]
    if not issubclass(type(value), str):
        return None
    return kind._value2member_map_.get(str.__getitem__(value, slice(None)))  # type: ignore[return-value]


def _is(value: object, kind: type[Enum]) -> bool:
    return member_of(kind, value) is not None


def _dupes(values: tuple) -> list:
    seen: set = set()
    return [v for v in values if v in seen or seen.add(v)]


def _reached(o: ProcessOntology, stages: set[str]) -> set[str]:
    """The stages (and the unrecorded stage) that listed transitions enter, from the unrecorded stage: one walk
    over the transitions, grouped by the stage they leave. A transition that leaves any stage is always open,
    and one that enters any stage enters them all."""
    leaving: dict[str, list[str]] = {}
    open_to: list[str] = []
    for t in o.transitions:
        (open_to if t.from_ == ANY else leaving.setdefault(t.from_, [])).append(t.to)
    reached: set[str] = {o.unrecorded} if o.unrecorded else set()
    todo = list(reached)
    everything = False

    def enter(to: str) -> None:
        nonlocal everything
        if to == ANY:
            if everything:
                return
            everything = True
            entered = stages
        else:
            entered = {to} & stages
        for s in entered:
            if s not in reached:
                reached.add(s)
                todo.append(s)

    for to in open_to:
        enter(to)
    while todo:
        for to in leaving.get(todo.pop(), ()):
            enter(to)
    return reached


_FIELD_REQUIRED = (
    f"a status field name that is a text of 1 to {STATUS_FIELD_LENGTH} printable characters, not blank, not a "
    f"key the base reserves for a record ({', '.join(f'`{k}`' for k in sorted(RESERVED_RECORD_KEYS))}), the "
    "same name in every status set of a type, and only the default for a set with no type"
)


def _shown_name(name: object) -> str:
    """A name as a reason shows it: a text as written (at most 60 characters, and its length beyond), any other
    value by the name of its kind; no method of the value is called."""
    if type(name) is str:
        n = str.__len__(name)
        return (
            repr(name)
            if n <= 60
            else f"{str.__getitem__(name, slice(0, 60))!r}... ({n} characters)"
        )
    try:
        kind = str.__str__(type.__dict__["__name__"].__get__(type(name), type))[:80]
    except Exception:  # noqa: BLE001
        kind = "an unnamed kind"
    return f"a value of kind {kind}"


def _shown_names(names: list[str]) -> str:
    """The status field names of one type, each as `_shown_name` shows it: at most `LISTED`, then the count."""
    text = ", ".join(_shown_name(n) for n in names[:LISTED])
    return f"{text} and {len(names) - LISTED} more" if len(names) > LISTED else text


def _field_problem(name: object) -> str | None:
    """What is wrong with a status field name (RR-90), or None."""
    if type(name) is not str:
        return "not a text"
    if str.__len__(name) > STATUS_FIELD_LENGTH:
        return f"longer than {STATUS_FIELD_LENGTH} characters"
    if not str.strip(name):
        return "empty or blank"
    if not str.isprintable(name):
        return "holds a character that is not printable"
    if name in RESERVED_RECORD_KEYS:
        return "a key the base reserves for a record"
    return None


def check_process(
    ontology: ProcessOntology, readers: Collection[str] = ()
) -> tuple[Rejection, ...]:
    """Every reason `ontology` is refused, in the order of the checks; empty when it is accepted.

    `readers` are the names of the reader functions the pairing supplies (PC-11).
    """
    wrong = process_kinds(ontology, readers, WHERE, Rejection)
    if wrong:  # a name, flag or text of the wrong kind is the reason: no other is asked of it
        return wrong
    o = ontology
    out: list[Rejection] = []

    def reject(code: str, found: str, where: str, required: str) -> None:
        out.append(Rejection(code, found, WHERE + where, required))

    roles = {r.name: r.kind for r in o.roles}
    stages = set(o.stages)
    # every reader is a text (`process_kinds`): hashed once, not scanned
    reader_names = frozenset(readers)
    stage_names = stages | ({o.unrecorded} if o.unrecorded else set())
    set_values = {v for s in o.status_schemes for v in s.values}
    actions = {a.name for a in o.actions}

    every_role_machine = bool(roles) and all(k == RoleKind.MACHINE for k in roles.values())

    def machine_only(decider: str) -> bool:
        """Whether the deciders a name stands for are machine roles, and there is one (any stands for every
        role)."""
        if decider == ANY:
            return every_role_machine
        return decider in roles and roles[decider] == RoleKind.MACHINE

    attesting: dict[Effect, list[tuple[str, str]]] = {}

    def check_decider(code_id: str, what: str, decider: str, person_only: bool) -> None:
        where = f"{what} {shown_name(code_id)}"
        if not decider:
            reject(
                "RR-7",
                f"{what} {shown_name(code_id)} with no decider",
                where,
                "one decider role per transition",
            )
        elif decider != ANY and decider not in roles:
            reject("RR-6", f"decider {shown_repr(decider)}", where, "a declared role")
        elif person_only and machine_only(decider):
            reject(
                "RR-8",
                f"a person predicate whose deciders are all machine roles ({shown_repr(decider)})",
                where,
                "at least one person role as decider",
            )

    def move_attestations(effect: Effect) -> list[tuple[str, str]]:
        """(action, attachment) for each attestation attachment declared by an action of `effect`, read once."""
        if effect not in attesting:
            attesting[effect] = [
                (a.name, n.name)
                for a in o.actions
                if a.effect == effect
                for n in a.attachments
                if n.attests
            ]
        return attesting[effect]

    def check_signed_move(what: str, move_id: str, decider: str, effect: Effect) -> None:
        """RR-8, the signature half: a move whose action declares an attestation needs a person decider."""
        if not machine_only(decider):
            return
        for action, attachment in move_attestations(effect):
            reject(
                "RR-8",
                f"a {what} whose action {shown_repr(action)} declares the attestation "
                f"{shown_repr(attachment)}, and whose deciders are all machine roles "
                f"({shown_repr(decider)})",
                f"{what} {shown_name(move_id)}",
                "at least one person role as decider",
            )

    # AX-1 and AX-2: stages, transitions, deciders (PC-7, PC-8, PC-10, PC-12)
    from_stages = stage_names | {ANY}
    to_stages = stages | {ANY}
    moved: set[str] = set()  # the ids of the transitions before this one
    for t in o.transitions:
        where = f"transition {shown_name(t.id)}"
        if stages:
            ends = (("from", t.from_, from_stages), ("to", t.to, to_stages))
            for end, value, ok in ends:
                if value not in ok:
                    reject(
                        "RR-1",
                        f"{end} stage {shown_repr(value)}",
                        where,
                        "from and to each a declared stage",
                    )
        if t.id in moved:
            reject(
                "RR-2", f"transition id {shown_repr(t.id)} again", where, "transition ids unique"
            )
        moved.add(t.id)
        for what, value, kind in (
            ("kind", t.trigger, PredicateKind),
            ("direction", t.direction, Direction),
        ):
            if not _is(value, kind):
                reject(
                    "RR-5",
                    f"predicate {what} {shown_repr(value)}",
                    where,
                    "values from the closed sets",
                )
        check_decider(t.id, "transition", t.decider, t.trigger == PredicateKind.PERSON)
        check_signed_move("stage move", t.id, t.decider, Effect.STAGE)
        if t.trigger == PredicateKind.DETECT and t.predicate not in reader_names:
            reject(
                "RR-10",
                f"reader {shown_repr(t.predicate)}",
                f"{where}, reader {shown_name(t.predicate)}",
                "a supplied reader function of that name",
            )
    if o.transitions and not stages:
        reject(
            "RR-4",
            f"{len(o.transitions)} transition(s) and no stage",
            "the stage set",
            "a non-empty stage set whenever a transition is declared",
        )
    if stages and o.transitions:
        reached = _reached(o, stages)
        for s in o.stages:
            if s not in reached:
                reject(
                    "RR-3",
                    f"stage {shown_repr(s)} that no listed transition enters",
                    f"stage {shown_name(s)}",
                    "every declared stage reachable by listed transitions from the unrecorded stage",
                )
    changed: set[str] = set()  # the ids of the status changes before this one
    for c in o.status_changes:
        where = f"status change {shown_name(c.id)}"
        if c.id in changed:
            reject(
                "RR-2", f"status change id {shown_repr(c.id)} again", where, "transition ids unique"
            )
        changed.add(c.id)
        check_decider(c.id, "status change", c.decider, False)
        check_signed_move("status change", c.id, c.decider, Effect.STATUS)
    for r in o.roles:
        if not _is(r.kind, RoleKind):
            reject(
                "RR-9",
                f"role {shown_repr(r.name)} with kind {shown_repr(r.kind)}",
                f"role {shown_name(r.name)}",
                "a kind in {person, machine}",
            )

    # AX-4: status sets (PC-3 to PC-6)
    for s in o.status_schemes:
        types = joined(s.record_types, limit=LISTED) or "no type"
        where = f"status set of {types}"
        ordered = isinstance(s.values, tuple | list)
        if not s.values and s.record_types:
            reject(
                "RR-16",
                f"status-bearing type(s) {types} with no status set",
                where,
                "status sets exactly for the status-bearing types",
            )
        if s.values and not s.record_types:
            reject(
                "RR-16",
                f"a status set {shown_list(s.values, '()', LISTED)} for no status-bearing type",
                where,
                "status sets exactly for the status-bearing types",
            )
        problem = _field_problem(s.status_field)
        if problem is not None:
            reject(
                "RR-90",
                f"status field name {_shown_name(s.status_field)}: {problem}",
                where,
                _FIELD_REQUIRED,
            )
        elif not s.record_types and s.status_field != STATUS_FIELD:
            reject(
                "RR-90",
                f"status field name {_shown_name(s.status_field)} for no status-bearing type",
                where,
                _FIELD_REQUIRED,
            )
        if not s.values:
            continue
        if not ordered:
            reject(
                "RR-12",
                f"status values {shown_list(sorted_names(s.values), limit=LISTED)} with no order",
                where,
                "a total order over the values",
            )
        else:
            for v in _dupes(tuple(s.values)):
                reject("RR-14", f"value {shown_repr(v)} repeated", where, "each value once")
        least = s.declared_least
        if least is not None and (least not in s.values or (ordered and s.values[0] != least)):
            reject(
                "RR-13",
                f"least element {shown_repr(least)}",
                where,
                "a least element that is a member",
            )
        if s.initial not in s.values:
            reject(
                "RR-15",
                f"initial status {shown_repr(s.initial)}",
                where,
                "an initial status that is a member of the type's set",
            )
    named: dict[str, dict[str, None]] = {}  # the field names of each type, in the order first named
    for s in o.status_schemes:
        if _field_problem(s.status_field) is None:  # a malformed name is its own finding, above
            for t in s.record_types:
                named.setdefault(t, {})[s.status_field] = None
    for t, got in named.items():
        if len(got) > 1:
            reject(
                "RR-90",
                f"status field names {_shown_names(list(got))} for one type",
                f"status sets of {shown_name(t)}",
                _FIELD_REQUIRED,
            )
    for c in o.status_changes:
        for value in (c.from_, c.to):
            if set_values and value != ANY and value not in set_values:
                reject(
                    "RR-17",
                    f"status {shown_repr(value)}",
                    f"status change {shown_name(c.id)}",
                    "both statuses members of the set",
                )

    # AX-5: actions and admissibility (PC-13 to PC-16, PC-30)
    for e in o.admissibility:
        where = f"admissibility entry for {shown_name(e.action)}"
        if e.action not in actions:
            reject("RR-18", f"action {shown_repr(e.action)}", where, "a declared action")
        if set_values and e.status not in (None, ANY) and e.status not in set_values:
            reject("RR-19", f"status {shown_repr(e.status)}", where, "a member of the set (or any)")
        if e.stage not in (None, ANY) and e.stage not in stage_names:
            reject("RR-20", f"stage {shown_repr(e.stage)}", where, "a declared stage (or any)")
    for x in o.exemptions:
        where = f"exemption for {shown_name(x.action)}"
        if x.action not in actions:
            reject(
                "RR-21",
                f"action {shown_repr(x.action)}",
                where,
                "a declared action and a member status",
            )
        if set_values and x.status not in set_values:
            reject(
                "RR-21",
                f"status {shown_repr(x.status)}",
                where,
                "a declared action and a member status",
            )
    for a in o.actions:
        if a.effect in (Effect.RECORD, Effect.STATUS) and not a.writes:
            reject(
                "RR-84",
                f"action {shown_repr(a.name)}, declared to change a {Effect(a.effect).value}, "
                "listing no record type it may write",
                f"action {shown_name(a.name)}",
                "at least one record type listed for every action that changes a record or a status",
            )
    for name in sorted(o.always_admissible - actions):
        reject(
            "RR-22",
            f"{shown_repr(name)} among the always-admissible actions",
            "the always-admissible set",
            "declared actions only",
        )

    # AX-6: permissions, enforcement, attribution (PC-12, PC-22, PC-23)
    for p in o.permissions:
        where = f"permission rule {shown_name(p.role)} {shown_name(p.action)}"
        names = (
            ("role", p.role, p.role == ANY or p.role in roles),
            ("action", p.action, p.action in actions),
            ("stage", p.stage, p.stage in (None, ANY) or p.stage in stage_names),
        )
        for what, value, ok in names:
            if not ok:
                reject("RR-24", f"{what} {shown_repr(value)}", where, "declared names only")
        for what, value in (("status", p.status), ("status left", p.from_status)):
            if set_values and value not in (None, ANY) and value not in set_values:
                reject("RR-24", f"{what} {shown_repr(value)}", where, "declared names only")
        if not _is(p.enforcement, Enforcement):
            reject(
                "RR-25",
                f"enforcement {shown_repr(p.enforcement)}",
                where,
                "enforced by the base or enforced outside it",
            )
    for a in o.actions:
        if not _is(a.attribution, Attribution):
            reject(
                "RR-25",
                f"attribution {shown_repr(a.attribution)}",
                f"action {shown_name(a.name)}",
                "required, optional or none",
            )
    # AX-5 and AX-21: plan mode and attachments (PC-13, PC-21, PC-26, PC-30, PC-32)
    for a in o.actions:
        where = f"action {shown_name(a.name)}"
        if a.trial_default and not a.supports_trial:
            reject(
                "RR-23",
                f"action {shown_repr(a.name)} marked as a trial by default and not declared to "
                "support trials",
                where,
                "trials supported by every action marked as a trial by default",
            )
        earlier = {ACTOR_ATTACHMENT}  # the actor's attachment and the attachments before this one
        for n in a.attachments:
            if n.name in earlier:
                what = "the actor's" if n.name == ACTOR_ATTACHMENT else "an earlier attachment's"
                reject(
                    "RR-76",
                    f"attachment name {shown_repr(n.name)} again, the name of {what} declaration",
                    f"{where}, attachment {shown_name(n.name)}",
                    "each attachment named once per action",
                )
            earlier.add(n.name)
            if not _is(n.requirement, Attribution):
                reject(
                    "RR-25",
                    f"requirement {shown_repr(n.requirement)} of attachment {shown_repr(n.name)}",
                    f"{where}, attachment {shown_name(n.name)}",
                    "required, optional or none",
                )
            if n.attests and not n.person_only:
                reject(
                    "RR-77",
                    f"attestation {shown_repr(n.name)} not declared as supplied by a person role only",
                    f"{where}, attachment {shown_name(n.name)}",
                    "an attestation attachment supplied by a person role only",
                )
    return tuple(out)


def assemble(ontology: ProcessOntology, readers: Collection[str] = ()) -> ProcessOntology:
    """Accept `ontology` and return it, or refuse it with every reason found (`AssemblyError`).

    This is the process half only (check 1); the pair check joins it in part (c).
    """
    found = check_process(ontology, readers)
    if found:
        raise AssemblyError(found)
    return ontology
