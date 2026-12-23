"""The process-ontology structures: what a pairing declares as data.

Holds the declarations of PC-3 to PC-8 (status-bearing types, the ordered status set, the initial
status, status changes, the stage set and transitions), PC-12 (deciders), PC-13 to PC-16 (actions,
the admissibility table, exemptions, the always-admissible set), PC-20 (roles), PC-22 (permissions
with an enforcement mode), PC-23 (attribution), PC-32 (attachments, and with them PC-26's signature, which
is the attachment of kind attestation), PC-33 (the when-and-why attributes, each answered with citations or
declared silent) and PC-34 (the ontology's optional name and version). The structures are frozen, typed, in-memory
values; the base reads no file format. They hold no value of any pairing, and nothing here acts on
them: the engine and the assembly checks read them.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from byoo.shown import shown_repr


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
    """PC-13: what a declared action changes. `PROCESS_RECORD` changes no record, status or stage: it only
    appends process records to X_P (its attachments that land, and its trajectory entry)."""

    READ = "read"
    RECORD = "record"
    STATUS = "status"
    STAGE = "stage"
    PROCESS_RECORD = "process-record"


class Enforcement(StrEnum):
    """PC-22: who enforces a permission rule."""

    BASE = "base"
    OUTSIDE = "outside"


class Attribution(StrEnum):
    """PC-23: whether an action must carry its actor. It is also the requirement of an attachment (PC-32):
    the actor is read as the one attachment the base names, so one closed set serves both."""

    REQUIRED = "required"
    OPTIONAL = "optional"
    NONE = "none"


@dataclass(frozen=True)
class Role:
    """PC-20: a role is a name and a kind."""

    name: str
    kind: RoleKind


STATUS_FIELD = "status"
"""PC-3: the field of a record that holds its status, where its status set names none."""
STATUS_FIELD_LENGTH = 128
"""The most characters a status field name may have (RR-90)."""
RESERVED_RECORD_KEYS = frozenset({"type", "scopes"})
"""The keys of a record the base reads for itself: its type, and its scope values (DC-7). No status field is
named by one of them."""


@dataclass(frozen=True)
class StatusScheme:
    """PC-3, PC-4, PC-5: status-bearing record types, their ordered statuses and the initial one.

    `values` runs from the least element upward, so the order is the tuple's order and the least
    element is its first value. Values are opaque to the base. A pairing may also name the least element
    it means (`declared_least`); assembly refuses one that is not the first member (RR-13).
    `status_field` is the field of those types' records that holds the status (PC-3), `status` unless named;
    assembly refuses a name that is not a text of 1 to 128 printable characters, is a key the base reserves for
    a record (`RESERVED_RECORD_KEYS`), or is not the one name every set of a type gives (RR-90).
    """

    record_types: tuple[str, ...]
    values: tuple[str, ...]
    initial: str
    declared_least: str | None = None
    status_field: str = STATUS_FIELD

    @property
    def least(self) -> str:
        return self.values[0]

    def rank(self, value: str) -> int:
        try:
            return self.values.index(value)
        except ValueError:
            raise ValueError(
                f"status {shown_repr(value)} is not in the set {shown_repr(self.values)}"
            ) from None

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


ACTOR_ATTACHMENT = "actor"
"""PC-32: the one attachment the base names. The actor of an action (PC-23) is read as an attachment of this
name whose requirement is the action's attribution, so no other attachment of the action may bear it."""


@dataclass(frozen=True)
class Attachment:
    """PC-32: what an action must or may carry when it is proposed.

    `name` is unique within the action. `requirement` says whether it is required, optional or none (an
    attachment declared `none` may not be supplied). `lands` says that, when supplied, it is appended to X_P
    as a process record in the same apply as the action. `person_only` says that only a person role may
    supply it. `attests` marks an attestation, a signature (PC-26): it is supplied by a person role whatever
    `person_only` says, and assembly refuses a declaration that says otherwise. The process ontology gives
    each its meaning; the base checks presence, the kind of supplier and landing, never what it says.
    """

    name: str
    requirement: Attribution = Attribution.REQUIRED
    lands: bool = False
    person_only: bool = False
    attests: bool = False


@dataclass(frozen=True)
class Action:
    """PC-13: the declaration of an action.

    Its `effect`; whether it must carry its actor (`attribution`, PC-23, read as the requirement of the
    actor attachment); the record types it `writes`, an upper bound on what a trial of it may create, alter
    or remove (an action that only reads, or only appends process records, lists none; one that changes a record
    or a status lists at least one, RR-84, named as the process side names them and resolved through the
    pairing's name map, PC-35); its `attachments` (PC-32, the actor excepted); whether
    it supports plan mode (`supports_trial`) and whether plan mode is its default (`trial_default`, PC-30).
    """

    name: str
    effect: Effect
    attribution: Attribution = Attribution.NONE
    writes: tuple[str, ...] = ()
    attachments: tuple[Attachment, ...] = ()
    supports_trial: bool = False
    trial_default: bool = False

    def attachment(self, name: str) -> Attachment:
        """The declared attachment called `name` (the actor excepted); `KeyError` when there is none."""
        for a in self.attachments:
            if a.name == name:
                return a
        raise KeyError(f"action {shown_repr(self.name)} declares no attachment {shown_repr(name)}")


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


REQUIRED_KEYS = ("who-acts", "what-is-carried", "how-deep", "what-is-signed")
"""PC-33: the four keys every process ontology answers or declares silent, one per question of mission
amendment 1 and in its order, as `docs/contracts/process-contract.md` (PC-33) states them: who acts; what an
action must carry to be admitted; how deep the checking goes; what is signed and by whom. The keys are short
codes, so that the base holds none of the questions' own words as values."""


class CitationKind(StrEnum):
    """PC-33: the closed set of kinds of declaration an attribute may cite. A citation of a tier or a waiver
    rule resolves against the tiers the process entry carries (PC-28, PC-29); every other kind against the
    process ontology's own declarations."""

    ROLE = "role"
    ACTION = "action"
    ATTACHMENT = "attachment"
    STAGE = "stage"
    TRANSITION = "transition"
    STATUS_CHANGE = "status change"
    PERMISSION_RULE = "permission rule"
    ADMISSIBILITY_ENTRY = "admissibility entry"
    TIER = "tier"
    WAIVER_RULE = "waiver rule"


@dataclass(frozen=True)
class Citation:
    """PC-33: a citation's kind and the names that pick its declaration out: a role, an action, a stage, a
    tier or an admissibility entry by one name; an attachment by its action and its name; a transition or a
    status change by its id; a permission rule by its role and its action; a waiver rule by its tier."""

    kind: str
    names: tuple[str, ...]


@dataclass(frozen=True)
class Attribute:
    """PC-33: one when-and-why attribute. Either an `answer` in words with one or more `cites`, or a declared
    silence (`silent`) with its `reason`. The base checks the form and the citations, never the words."""

    key: str
    answer: str = ""
    cites: tuple[Citation, ...] = ()
    silent: bool = False
    reason: str = ""


@dataclass(frozen=True)
class ProcessOntology:
    """A process ontology: the declarations of a pairing's process, all optional.

    `unrecorded` names the pseudo-stage "no stage recorded" (PC-7); `stages` is empty for a pairing
    with no lifecycle (C-5). `attributes` are its when-and-why attributes (PC-33); `name` and `version` are
    labels it may state (PC-34), never compared by the base.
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
    attributes: tuple[Attribute, ...] = ()
    name: str | None = None
    version: str | None = None

    def status_fields(self) -> dict[str, str]:
        """PC-3: the field that holds the status, for each status-bearing type (the first set to name a type
        gives it its field)."""
        out: dict[str, str] = {}
        for scheme in self.status_schemes:
            for record_type in scheme.record_types:
                out.setdefault(record_type, scheme.status_field)
        return out

    def action(self, name: str) -> Action:
        for a in self.actions:
            if a.name == name:
                return a
        raise KeyError(f"action {shown_repr(name)} is not declared")
