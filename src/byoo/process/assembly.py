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

from collections.abc import Collection
from dataclasses import dataclass
from enum import Enum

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

    def __str__(self) -> str:
        return f"{self.id}: found {self.found}; at {self.where}; required {self.required}."


class AssemblyError(ValueError):
    """Assembly refused an instance; `rejections` holds every reason found, and `notes` the lines a run adds
    after them (the composing entry says there whether check 3 ran)."""

    def __init__(self, rejections: tuple[Rejection, ...], notes: tuple[str, ...] = ()):
        self.rejections = rejections
        self.notes = notes
        super().__init__("\n".join([*(str(r) for r in rejections), *notes]))


def member_of(kind: type[Enum], value: object) -> Enum | None:
    """The member of `kind` that `value` names, or None."""
    try:
        return kind(value)
    except ValueError:
        return None


def _is(value: object, kind: type[Enum]) -> bool:
    return member_of(kind, value) is not None


def _dupes(values: tuple) -> list:
    seen: set = set()
    return [v for v in values if v in seen or seen.add(v)]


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
    o = ontology
    out: list[Rejection] = []

    def reject(code: str, found: str, where: str, required: str) -> None:
        out.append(Rejection(code, found, WHERE + where, required))

    roles = {r.name: r.kind for r in o.roles}
    stages = set(o.stages)
    stage_names = stages | ({o.unrecorded} if o.unrecorded else set())
    set_values = {v for s in o.status_schemes for v in s.values}
    actions = {a.name for a in o.actions}

    def decider_roles(decider: str) -> list[str]:
        return list(roles) if decider == ANY else [decider]

    def check_decider(code_id: str, what: str, decider: str, person_only: bool) -> None:
        where = f"{what} {code_id}"
        if not decider:
            reject(
                "RR-7",
                f"{what} {code_id} with no decider",
                where,
                "one decider role per transition",
            )
        elif decider != ANY and decider not in roles:
            reject("RR-6", f"decider {decider!r}", where, "a declared role")
        elif person_only:
            kinds = [roles[r] for r in decider_roles(decider)]
            if kinds and all(k == RoleKind.MACHINE for k in kinds):
                reject(
                    "RR-8",
                    f"a person predicate whose deciders are all machine roles ({decider!r})",
                    where,
                    "at least one person role as decider",
                )

    def move_attestations(effect: Effect) -> list[tuple[str, str]]:
        """(action, attachment) for each attestation attachment declared by an action of `effect`."""
        return [
            (a.name, n.name)
            for a in o.actions
            if a.effect == effect
            for n in a.attachments
            if n.attests
        ]

    def check_signed_move(what: str, move_id: str, decider: str, effect: Effect) -> None:
        """RR-8, the signature half: a move whose action declares an attestation needs a person decider."""
        kinds = [roles[r] for r in decider_roles(decider) if r in roles]
        if not (kinds and all(k == RoleKind.MACHINE for k in kinds)):
            return
        for action, attachment in move_attestations(effect):
            reject(
                "RR-8",
                f"a {what} whose action {action!r} declares the attestation {attachment!r}, "
                f"and whose deciders are all machine roles ({decider!r})",
                f"{what} {move_id}",
                "at least one person role as decider",
            )

    # AX-1 and AX-2: stages, transitions, deciders (PC-7, PC-8, PC-10, PC-12)
    for i, t in enumerate(o.transitions):
        where = f"transition {t.id}"
        if stages:
            ends = (("from", t.from_, stage_names | {ANY}), ("to", t.to, stages | {ANY}))
            for end, value, ok in ends:
                if value not in ok:
                    reject(
                        "RR-1", f"{end} stage {value!r}", where, "from and to each a declared stage"
                    )
        if t.id in [u.id for u in o.transitions[:i]]:
            reject("RR-2", f"transition id {t.id!r} again", where, "transition ids unique")
        for what, value, kind in (
            ("kind", t.trigger, PredicateKind),
            ("direction", t.direction, Direction),
        ):
            if not _is(value, kind):
                reject("RR-5", f"predicate {what} {value!r}", where, "values from the closed sets")
        check_decider(t.id, "transition", t.decider, t.trigger == PredicateKind.PERSON)
        check_signed_move("stage move", t.id, t.decider, Effect.STAGE)
        if t.trigger == PredicateKind.DETECT and t.predicate not in readers:
            reject(
                "RR-10",
                f"reader {t.predicate!r}",
                f"{where}, reader {t.predicate}",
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
        reached: set[str] = {o.unrecorded} if o.unrecorded else set()
        grew = True
        while grew:
            grew = False
            for t in o.transitions:
                if t.from_ in reached or t.from_ == ANY:
                    new = stages if t.to == ANY else {t.to} & stages
                    if not new <= reached:
                        reached |= new
                        grew = True
        for s in o.stages:
            if s not in reached:
                reject(
                    "RR-3",
                    f"stage {s!r} that no listed transition enters",
                    f"stage {s}",
                    "every declared stage reachable by listed transitions from the unrecorded stage",
                )
    for i, c in enumerate(o.status_changes):
        where = f"status change {c.id}"
        if c.id in [u.id for u in o.status_changes[:i]]:
            reject("RR-2", f"status change id {c.id!r} again", where, "transition ids unique")
        check_decider(c.id, "status change", c.decider, False)
        check_signed_move("status change", c.id, c.decider, Effect.STATUS)
    for r in o.roles:
        if not _is(r.kind, RoleKind):
            reject(
                "RR-9",
                f"role {r.name!r} with kind {r.kind!r}",
                f"role {r.name}",
                "a kind in {person, machine}",
            )

    # AX-4: status sets (PC-3 to PC-6)
    for s in o.status_schemes:
        types = ", ".join(s.record_types) or "no type"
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
                f"a status set {tuple(s.values)!r} for no status-bearing type",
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
                f"status values {sorted(s.values)!r} with no order",
                where,
                "a total order over the values",
            )
        else:
            for v in _dupes(tuple(s.values)):
                reject("RR-14", f"value {v!r} repeated", where, "each value once")
        least = s.declared_least
        if least is not None and (least not in s.values or (ordered and s.values[0] != least)):
            reject("RR-13", f"least element {least!r}", where, "a least element that is a member")
        if s.initial not in s.values:
            reject(
                "RR-15",
                f"initial status {s.initial!r}",
                where,
                "an initial status that is a member of the type's set",
            )
    named: dict[str, list[str]] = {}
    for s in o.status_schemes:
        if _field_problem(s.status_field) is None:  # a malformed name is its own finding, above
            for t in s.record_types:
                got = named.setdefault(t, [])
                if s.status_field not in got:
                    got.append(s.status_field)
    for t, got in named.items():
        if len(got) > 1:
            reject(
                "RR-90",
                f"status field names {', '.join(_shown_name(n) for n in got)} for one type",
                f"status sets of {t}",
                _FIELD_REQUIRED,
            )
    for c in o.status_changes:
        for value in (c.from_, c.to):
            if set_values and value != ANY and value not in set_values:
                reject(
                    "RR-17",
                    f"status {value!r}",
                    f"status change {c.id}",
                    "both statuses members of the set",
                )

    # AX-5: actions and admissibility (PC-13 to PC-16, PC-30)
    for e in o.admissibility:
        where = f"admissibility entry for {e.action}"
        if e.action not in actions:
            reject("RR-18", f"action {e.action!r}", where, "a declared action")
        if set_values and e.status not in (None, ANY) and e.status not in set_values:
            reject("RR-19", f"status {e.status!r}", where, "a member of the set (or any)")
        if e.stage not in (None, ANY) and e.stage not in stage_names:
            reject("RR-20", f"stage {e.stage!r}", where, "a declared stage (or any)")
    for x in o.exemptions:
        where = f"exemption for {x.action}"
        if x.action not in actions:
            reject("RR-21", f"action {x.action!r}", where, "a declared action and a member status")
        if set_values and x.status not in set_values:
            reject("RR-21", f"status {x.status!r}", where, "a declared action and a member status")
    for a in o.actions:
        if a.effect in (Effect.RECORD, Effect.STATUS) and not a.writes:
            reject(
                "RR-84",
                f"action {a.name!r}, declared to change a {Effect(a.effect).value}, listing no record type it may write",
                f"action {a.name}",
                "at least one record type listed for every action that changes a record or a status",
            )
    for name in sorted(o.always_admissible - actions):
        reject(
            "RR-22",
            f"{name!r} among the always-admissible actions",
            "the always-admissible set",
            "declared actions only",
        )

    # AX-6: permissions, enforcement, attribution (PC-12, PC-22, PC-23)
    for p in o.permissions:
        where = f"permission rule {p.role} {p.action}"
        names = (
            ("role", p.role, p.role == ANY or p.role in roles),
            ("action", p.action, p.action in actions),
            ("stage", p.stage, p.stage in (None, ANY) or p.stage in stage_names),
        )
        for what, value, ok in names:
            if not ok:
                reject("RR-24", f"{what} {value!r}", where, "declared names only")
        for what, value in (("status", p.status), ("status left", p.from_status)):
            if set_values and value not in (None, ANY) and value not in set_values:
                reject("RR-24", f"{what} {value!r}", where, "declared names only")
        if not _is(p.enforcement, Enforcement):
            reject(
                "RR-25",
                f"enforcement {p.enforcement!r}",
                where,
                "enforced by the base or enforced outside it",
            )
    for a in o.actions:
        if not _is(a.attribution, Attribution):
            reject(
                "RR-25",
                f"attribution {a.attribution!r}",
                f"action {a.name}",
                "required, optional or none",
            )
    # AX-5 and AX-21: plan mode and attachments (PC-13, PC-21, PC-26, PC-30, PC-32)
    for a in o.actions:
        where = f"action {a.name}"
        if a.trial_default and not a.supports_trial:
            reject(
                "RR-23",
                f"action {a.name!r} marked as a trial by default and not declared to support trials",
                where,
                "trials supported by every action marked as a trial by default",
            )
        names = [ACTOR_ATTACHMENT, *(n.name for n in a.attachments)]
        for i, n in enumerate(a.attachments):
            if n.name in names[: i + 1]:
                what = "the actor's" if n.name == ACTOR_ATTACHMENT else "an earlier attachment's"
                reject(
                    "RR-76",
                    f"attachment name {n.name!r} again, the name of {what} declaration",
                    f"{where}, attachment {n.name}",
                    "each attachment named once per action",
                )
            if not _is(n.requirement, Attribution):
                reject(
                    "RR-25",
                    f"requirement {n.requirement!r} of attachment {n.name!r}",
                    f"{where}, attachment {n.name}",
                    "required, optional or none",
                )
            if n.attests and not n.person_only:
                reject(
                    "RR-77",
                    f"attestation {n.name!r} not declared as supplied by a person role only",
                    f"{where}, attachment {n.name}",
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
