"""The attribute half of check 1 of assembly: does a process ontology state its when-and-why attributes?
(AX-22, RR-80 and RR-81; PC-33, with PC-28 and PC-29 for where a tier or waiver rule is found)

For each of the four required keys (`REQUIRED_KEYS`) the process ontology states an answer with at least one
citation, or a declared silence with its reason (RR-80). Every citation of every key, a further key included,
has a kind of the closed set (`CitationKind`) and names a declaration (RR-81): a tier or a waiver rule among
those the process entry carries beside its ontology (the `TierDeclaration` the pairing assembles with it),
every other kind among the process ontology's own declarations. The check reads no answer's words, judges no
answer true or false, and nothing here admits or refuses an action. Every reason found is reported.
"""

from __future__ import annotations

from collections.abc import Callable

from byoo.assembly.kinds import tier_kinds
from byoo.assembly.reason import Rejection, reason
from byoo.assembly.tiers import TierDeclaration
from byoo.process import ACTOR_ATTACHMENT, REQUIRED_KEYS, Attribution, CitationKind, ProcessOntology
from byoo.process.assembly import WHERE, member_of  # the attribute half is part of check 1
from byoo.process.kinds import process_kinds
from byoo.shown import joined, shown_name
from byoo.shown import quoted as _q


def _ruled_tiers(tiers: TierDeclaration) -> set[str]:
    """The tier each waiver rule is declared for: a waiver rule is named by its tier (PC-29), whether the
    declaration holds the bare tier name or a rule that carries it."""
    return {r if isinstance(r, str) else getattr(r, "tier", None) for r in tiers.waiver_rules}


def _resolvers(o: ProcessOntology, tiers: TierDeclaration) -> dict[str, Callable[..., bool]]:
    """What each kind of citation resolves against, each a set of names read once, not once per citation (the
    names are texts: `process_kinds` and `tier_kinds` have read them)."""
    actions = {a.name: a for a in o.actions}
    attachments: dict[str, set[str]] = {}  # the attachment names of each action cited, read once

    def attachment(action: str, name: str) -> bool:
        a = actions.get(action)
        if a is None:
            return False
        if name == ACTOR_ATTACHMENT:
            return a.attribution != Attribution.NONE
        if action not in attachments:
            attachments[action] = {n.name for n in a.attachments}
        return name in attachments[action]

    stages = set(o.stages) | ({o.unrecorded} if o.unrecorded else set())
    roles = {r.name for r in o.roles}
    moves = {t.id for t in o.transitions}
    changes = {c.id for c in o.status_changes}
    permitted = {(p.role, p.action) for p in o.permissions}
    admitted = {e.action for e in o.admissibility}
    tier_names = {t.name for t in tiers.tiers}
    ruled = _ruled_tiers(tiers)
    return {
        CitationKind.ROLE: lambda n: n in roles,
        CitationKind.ACTION: lambda n: n in actions,
        CitationKind.ATTACHMENT: attachment,
        CitationKind.STAGE: lambda n: n in stages,
        CitationKind.TRANSITION: lambda n: n in moves,
        CitationKind.STATUS_CHANGE: lambda n: n in changes,
        CitationKind.PERMISSION_RULE: lambda r, a: (r, a) in permitted,
        CitationKind.ADMISSIBILITY_ENTRY: lambda n: n in admitted,
        CitationKind.TIER: lambda n: n in tier_names,
        CitationKind.WAIVER_RULE: lambda n: n in ruled,
    }


_ARITY = {
    CitationKind.ATTACHMENT: 2,
    CitationKind.PERMISSION_RULE: 2,
}


def check_attributes(
    ontology: ProcessOntology, tiers: TierDeclaration | None = None
) -> tuple[Rejection, ...]:
    """Every reason the attributes of `ontology` are refused, given the tiers its entry carries."""
    tiers = tiers if tiers is not None else TierDeclaration()
    wrong = (*process_kinds(ontology, (), WHERE, reason), *tier_kinds(tiers))
    if wrong:
        return wrong
    out: list[Rejection] = []

    def reject(rr: str, found: str, where: str, required: str) -> None:
        out.append(reason(rr, found, WHERE + where, required))

    by_key: dict[str, list] = {}
    for a in ontology.attributes:
        by_key.setdefault(a.key, []).append(a)

    # RR-80: each required key answered with a citation, or declared silent with its reason
    for key in REQUIRED_KEYS:
        stated = by_key.get(key, [])
        where = f"attributes, key {shown_name(key)}"
        required = "the key answered with at least one citation, or declared silent with its reason"
        if not stated:
            reject("RR-80", f"no statement for the key {_q(key)}", where, required)
            continue
        for a in stated:
            if a.silent and not str(a.reason).strip():
                reject(
                    "RR-80", f"the key {_q(key)} declared silent with no reason", where, required
                )
            elif not a.silent and not a.cites:
                reject(
                    "RR-80",
                    f"the key {_q(key)} answered with no citation",
                    where,
                    required,
                )

    # RR-81: every citation of a kind of the set, naming a declaration
    resolve = _resolvers(ontology, tiers)
    for a in ontology.attributes:
        for c in a.cites:
            names = tuple(c.names)
            where = (
                f"attributes, key {shown_name(a.key)}, citation {shown_name(c.kind)} "
                f"{joined(names, ' ')}"
            )
            required = "a citation of a kind of the set that names a declaration"
            kind = member_of(CitationKind, c.kind)
            if kind is None:
                reject(
                    "RR-81",
                    f"a citation of the kind {_q(c.kind)}, outside the set "
                    f"({', '.join(k.value for k in CitationKind)})",
                    where,
                    required,
                )
                continue
            if len(names) != _ARITY.get(kind, 1) or not resolve[kind](*names):
                place = (
                    "the tiers the process entry carries"
                    if kind in (CitationKind.TIER, CitationKind.WAIVER_RULE)
                    else "the process ontology"
                )
                reject(
                    "RR-81",
                    f"a citation of the {kind.value} `{joined(names, ' ')}`, "
                    f"which names no declaration of {place}",
                    where,
                    required,
                )
    return tuple(out)
