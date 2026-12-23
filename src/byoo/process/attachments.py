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

from collections.abc import Collection, Mapping
from typing import Any

from byoo.process.ontology import Action, Attribution, ProcessOntology, RoleKind
from byoo.process.refusal import Refusal, RefusalKind
from byoo.shown import LISTED, shown_name, shown_names, sorted_names


def _present(supplied: Mapping[str, Any]) -> list[str]:
    return [n for n, v in supplied.items() if v is not None]


def pending_attachments(action: Action, supplied: Mapping[str, Any]) -> tuple[str, ...]:
    """The names of the required attachments of `action` not yet in `supplied`, in declaration order."""
    given = set(_present(supplied))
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
    act = ontology.action(action)
    where = f"action `{shown_name(action)}`"
    kinds = {r.name: r.kind for r in ontology.roles}
    kind = kinds.get(role) if role is not None else None
    given = _present(supplied)
    declared = {a.name for a in act.attachments}

    for name in given:
        if name not in declared:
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
        if a.name not in given:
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


def _image(name: object, names: Mapping[str, str] | None) -> object:
    """The mapped image of `name` (PC-35): its entry in `names`, or itself when it has none (or is no name)."""
    if names and isinstance(name, str):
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
    act = ontology.action(action)
    listed_images = [_image(t, names) for t in act.writes]
    unlisted = [k for k in written if not any(_image(k, names) == i for i in listed_images)]
    for kind in sorted(
        unlisted, key=lambda k: (not isinstance(k, str), k if isinstance(k, str) else "")
    ):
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


def check_trial_supported(ontology: ProcessOntology, action: str) -> Refusal | None:
    """PC-30: refuse a trial of an action that does not support plan mode, else None."""
    if ontology.action(action).supports_trial:
        return None
    return Refusal(
        RefusalKind.DECLARATION_UNMET,
        found=f"a trial of `{shown_name(action)}`, which is not declared to support trials",
        where=f"action `{shown_name(action)}`",
        required="an action declared to support trials",
        cause="trial-unsupported",
    )
