"""Checking a proposed action against its declaration (PC-13, PC-30, PC-32, PC-26, PC-21, PC-25).

The step calls these when an action lands: each returns a typed refusal (PC-25), or None when the
declaration is met. The tenth kind, `DECLARATION_UNMET`, covers a required attachment missing, an
attachment the action does not declare (or declares as none), a person-only attachment supplied by a
role that is not a person, a record type written that the declaration does not list, and a trial
requested of an action that does not support plan mode; the detail is in the found, where and required
parts and `cause` says which. An attestation (PC-26) supplied by a machine role keeps the kind of PC-10
and PC-21, `MACHINE_DECIDES_PERSON`. Attachments are checked when an action lands and not when a trial
is made, so a trial lists the required ones not yet supplied (`pending_attachments`) as information.

The base checks presence, the kind of the supplier and landing, never what an attachment says: an
attachment is supplied when its name is given with a value that is not `None`. The actor (PC-23, PC-32's
one named attachment) is carried apart from the others and refused when missing by the permission check
(`ACTOR_MISSING`), so it is not one of the names supplied here.
"""

from __future__ import annotations

from collections.abc import Collection, ItemsView, Iterable, KeysView, Mapping, ValuesView
from types import GeneratorType
from typing import Any

from byoo.process.ontology import Action, Attribution, ProcessOntology, RoleKind
from byoo.process.refusal import Refusal, RefusalKind
from byoo.process.stage import NAME_KIND, kind_refusal, not_of_kind, plain_name
from byoo.shown import LISTED, shown_name, shown_names, sorted_names

MAPPING = "a mapping"
NAMES = "a collection of names (a list, a tuple, a set, a frozenset, a dict, a generator) that is no text"
_HOLDERS = (
    list,
    tuple,
    set,
    frozenset,
    dict,
    range,
    GeneratorType,
    KeysView,
    ValuesView,
    ItemsView,
)


def _mapping(value: object) -> bool:
    """Whether `value` is a mapping, read by its type alone (no method of the value runs)."""
    return issubclass(type(value), Mapping)


def _holds_names(value: object) -> bool:
    """Whether `value` is a collection of names the base reads (a text is not one: it is never read by its
    characters), by its type alone: a built-in collection, or a subclass of `Iterable` (one that says so)."""
    t = type(value)
    return issubclass(t, _HOLDERS) or Iterable in t.__mro__


def _present(supplied: Mapping[str, Any]) -> list[Any]:
    """The names given a value, a name of a str kind as its plain characters; a key of any other kind as it is (it
    names no attachment, and is never hashed or compared)."""
    return [n if (p := plain_name(n)) is None else p for n, v in supplied.items() if v is not None]


def pending_attachments(action: Action, supplied: Mapping[str, Any]) -> tuple[str, ...]:
    """The names of the required attachments of `action` not yet in `supplied`, in declaration order; a value that
    is no action, or supplied that is no mapping, is a `ValueError`."""
    if not issubclass(type(action), Action):
        raise not_of_kind(action, "the action", "an Action")
    if not _mapping(supplied):
        raise not_of_kind(supplied, "the attachments supplied", MAPPING)
    given = {n for n in _present(supplied) if type(n) is str}
    return tuple(
        a.name
        for a in action.attachments
        if a.requirement is Attribution.REQUIRED and a.name not in given
    )


def check_attachments(
    ontology: ProcessOntology, action: str, supplied: Mapping[str, Any], role: str | None
) -> Refusal | None:
    """The first way `supplied` does not meet the attachments `action` declares, else None.

    `role` is the role of whoever proposes the action; its kind (person or machine) is read from the
    ontology, and a role the ontology does not declare is not a person. The order: an attachment that is
    not declared, then each supplied attachment in declaration order (declared as none; an attestation
    from a machine role; a person-only one from a role that is not a person), then each required one
    missing in declaration order.
    """
    refusal = _unreadable(ontology, action, supplied, role)
    if refusal is not None:
        return refusal
    action = plain_name(action)  # type: ignore[assignment]
    role = plain_name(role)
    act = ontology.action(action)
    where = f"action `{shown_name(action)}`"
    kinds = {r.name: r.kind for r in ontology.roles}
    kind = kinds.get(role) if role is not None else None
    given = _present(supplied)
    names = {n for n in given if type(n) is str}
    declared = {a.name for a in act.attachments}

    for name in given:
        if type(name) is not str or name not in declared:
            listed = shown_names(sorted_names(declared), ", ", LISTED) or "none"
            return Refusal(
                RefusalKind.DECLARATION_UNMET,
                found=f"attachment `{shown_name(name)}`, which `{shown_name(action)}` does not declare",
                where=where,
                required=f"only the attachments the action declares ({listed})",
                cause="attachment-undeclared",
                detail=name,
            )
    for a in act.attachments:
        if a.name not in names:
            continue
        who = f"role `{shown_name(role)}`" if role is not None else "no role"
        if a.requirement is Attribution.NONE:
            return Refusal(
                RefusalKind.DECLARATION_UNMET,
                found=f"attachment `{shown_name(a.name)}`, which `{shown_name(action)}` declares as none",
                where=where,
                required=f"no `{shown_name(a.name)}` attachment",
                cause="attachment-not-allowed",
                detail=a.name,
            )
        if a.attests and kind is RoleKind.MACHINE:
            return Refusal(
                RefusalKind.MACHINE_DECIDES_PERSON,
                found=f"attestation `{shown_name(a.name)}` supplied by machine {who}",
                where=where,
                required="a person role to supply the attestation",
                cause="attestation",
                detail=a.name,
            )
        if (a.person_only or a.attests) and kind is not RoleKind.PERSON:
            return Refusal(
                RefusalKind.DECLARATION_UNMET,
                found=f"attachment `{shown_name(a.name)}` supplied by {who}, which is not a person role",
                where=where,
                required=f"a person role to supply `{shown_name(a.name)}`",
                cause="attachment-person-only",
                detail=a.name,
            )
    for name in pending_attachments(act, supplied):
        return Refusal(
            RefusalKind.DECLARATION_UNMET,
            found=f"required attachment `{shown_name(name)}` missing",
            where=where,
            required=f"the `{shown_name(name)}` attachment",
            cause="attachment-missing",
            detail=name,
        )
    return None


def _unreadable(ontology: object, action: object, supplied: object, role: object) -> Refusal | None:
    """The refusal of a part handed by hand that is of the wrong kind (the ontology, the action, the attachments
    supplied, the role if one is given), by its kind alone: no method of it runs."""
    if not issubclass(type(ontology), ProcessOntology):
        return kind_refusal(ontology, "the process ontology", "a process ontology")
    if plain_name(action) is None:
        return kind_refusal(action, "the action", NAME_KIND)
    if not _mapping(supplied):
        return kind_refusal(supplied, "the attachments supplied", MAPPING)
    if role is not None and plain_name(role) is None:
        return kind_refusal(role, "the role", NAME_KIND)
    return None


def _image(name: object, names: Mapping[str, str] | None) -> object:
    """The mapped image of `name` (PC-35): its entry in `names`, or itself when it has none (or is no name)."""
    if names and type(name) is str:
        return names.get(name, name)
    return name


def check_writes(
    ontology: ProcessOntology,
    action: str,
    written: Collection[str],
    names: Mapping[str, str] | None = None,
) -> Refusal | None:
    """PC-13: refuse a trial that writes a record type `action` does not list, else None.

    `written` holds the types of the records the trial created, altered or removed. The comparison is on the
    mapped images (PC-35, `names` the pairing's record-type part): a written type and a listed type are the same
    when their images are, and a name with no entry is its own image; with no map each name is its own image.
    """
    refusal = _unwritable(ontology, action, written, names)
    if refusal is not None:
        return refusal
    action = plain_name(action)  # type: ignore[assignment]
    act = ontology.action(action)
    listed_images = [_image(t, names) for t in act.writes]
    # the whole of `written` is judged; a type of no str kind is listed by no action and is never compared
    unlisted = [
        k
        for k in written
        if (p := plain_name(k)) is None or not any(_image(p, names) == i for i in listed_images)
    ]
    for kind in sorted(unlisted, key=lambda k: (plain_name(k) is None, plain_name(k) or "")):
        listed = shown_names(act.writes, ", ", LISTED) or "none"
        return Refusal(
            RefusalKind.DECLARATION_UNMET,
            found=(
                f"a record of type `{shown_name(kind)}` written by `{shown_name(action)}`, "
                "which does not list it"
            ),
            where=f"action `{shown_name(action)}`",
            required=f"only the record types the action declares it may write ({listed})",
            cause="write-undeclared",
            detail=kind,
        )
    return None


def _unwritable(ontology: object, action: object, written: object, names: object) -> Refusal | None:
    """The refusal of a part of `check_writes` handed by hand that is of the wrong kind, by its kind alone."""
    if not issubclass(type(ontology), ProcessOntology):
        return kind_refusal(ontology, "the process ontology", "a process ontology")
    if plain_name(action) is None:
        return kind_refusal(action, "the action", NAME_KIND)
    if not _holds_names(written):
        return kind_refusal(written, "the record types written", NAMES)
    if names is not None and not _mapping(names):
        return kind_refusal(names, "the record-type map", MAPPING)
    return None


def check_trial_supported(ontology: ProcessOntology, action: str) -> Refusal | None:
    """PC-30: refuse a trial of an action that does not support plan mode, else None."""
    if not issubclass(type(ontology), ProcessOntology):
        return kind_refusal(ontology, "the process ontology", "a process ontology")
    name = plain_name(action)
    if name is None:
        return kind_refusal(action, "the action", NAME_KIND)
    action = name
    if ontology.action(action).supports_trial:
        return None
    return Refusal(
        RefusalKind.DECLARATION_UNMET,
        found=f"a trial of `{shown_name(action)}`, which is not declared to support trials",
        where=f"action `{shown_name(action)}`",
        required="an action declared to support trials",
        cause="trial-unsupported",
    )
