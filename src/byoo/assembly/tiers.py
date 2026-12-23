"""The tier half of check 1 of assembly: are the tiers and waivers of a pairing well formed?
(AX-7, RR-26 to RR-28 and the amendments RR-72 and RR-85; PC-28, PC-29)

The check reads a `TierDeclaration`, a frozen in-memory value that can hold a malformed tier set (an
unordered one, a tier that leaves a statement unsaid, a waiver rule for any tier), so that each can be
refused with its reason. It judges form and not policy: any tiers, in any order, with any waiver rules, are
accepted if well formed. Every reason found is reported, not the first. Who may append a waiver is a
permission rule (RR-24, check 1 of WP5a), not a waiver rule. A waiver rule for a tier the declaration does
not list is a waiver rule for a tier that is not waivable (RR-27).

A waiver rule (`WaiverRule`) names its tier, its waive action, that action's justification and
optional expiry attachments, and the two parameter names of a landing that name the finding (PC-29). RR-85
refuses a rule whose action or attachments do not resolve against the process ontology, whose justification
is not required or does not land, or that omits a parameter name; a rule given as its tier's name alone
(a desk-only rule) omits them all. A second rule at a tier already ruled is refused too (PC-29 declares one
per waivable tier), from the declaration alone. RR-85 is judged when the process ontology is handed to `check_tiers`.
`waiver_route` builds the step's route (`byoo.tiers.WaiverRoute`) from the declarations.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import dataclass

from byoo.assembly.domain import DomainDeclaration
from byoo.assembly.kinds import tier_kinds
from byoo.assembly.reason import Rejection, reason
from byoo.process import Attribution, ProcessOntology
from byoo.process.assembly import WHERE  # the tier half is part of check 1
from byoo.process.kinds import process_kinds
from byoo.shown import quoted as _q
from byoo.shown import shown_name
from byoo.tiers import Tier, TierSet, WaiverRoute, WaiverRule


@dataclass(frozen=True)
class TierDecl:
    """A tier (PC-28). The three statements are `None` when a declaration leaves one unsaid."""

    name: str
    blocks: bool | None = None
    waivable: bool | None = None
    advisory: bool | None = None


@dataclass(frozen=True)
class TierDeclaration:
    """A pairing's tiers and waiver rules. `tiers` is ordered, strictest first, when it is a tuple or list;
    any other collection has no order. `waiver_rules` holds the waiver rules: a `WaiverRule`, or a tier's
    name alone (a rule that names its tier and nothing else, refused by RR-85)."""

    tiers: Collection[TierDecl] = ()
    waiver_rules: tuple[str | WaiverRule, ...] = ()


def rule_tier(rule: str | WaiverRule) -> str:
    """The tier a waiver rule is declared for."""
    return rule.tier if isinstance(rule, WaiverRule) else rule


def check_tiers(
    decl: TierDeclaration, process: ProcessOntology | None = None
) -> tuple[Rejection, ...]:
    """Every reason `decl` is refused, in the order of the reasons; empty when it is accepted. RR-85 is
    judged against `process`, when it is given."""
    wrong = (
        *tier_kinds(decl),
        *(process_kinds(process, (), WHERE, reason) if process is not None else ()),
    )
    if wrong:
        return wrong
    out: list[Rejection] = []

    def reject(rr: str, found: str, where: str, required: str) -> None:
        out.append(reason(rr, found, WHERE + where, required))

    tiers = tuple(decl.tiers)
    by_name = {t.name: t for t in tiers}
    ruled = {rule_tier(r) for r in decl.waiver_rules}

    # RR-72: tier names unique
    seen: set[str] = set()
    for t in tiers:
        if t.name in seen:
            reject(
                "RR-72",
                f"a second tier named {_q(t.name)}",
                f"tier {shown_name(t.name)}",
                "tier names unique",
            )
        seen.add(t.name)

    # RR-26: every waivable tier has a waiver rule
    for t in tiers:
        if t.waivable is True and t.name not in ruled:
            reject(
                "RR-26",
                f"tier {_q(t.name)} declared waivable and no waiver rule for it",
                f"tier {shown_name(t.name)}",
                "a waiver rule for every waivable tier",
            )

    # RR-27: no waiver rule for a tier that is not waivable
    for name in map(rule_tier, decl.waiver_rules):
        tier = by_name.get(name)
        if tier is None or tier.waivable is False:
            why = "not a declared tier" if tier is None else "declared not waivable"
            reject(
                "RR-27",
                f"a waiver rule for tier {_q(name)}, which is {why}",
                f"waiver rule for tier {shown_name(name)}",
                "waiver rules only for waivable tiers",
            )

    # RR-28: an ordered set, each tier with the three statements
    if not isinstance(decl.tiers, tuple | list):
        reject(
            "RR-28",
            f"a tier set of {len(tiers)} tier(s) with no order",
            "the tier set",
            "an ordered set, each tier saying whether it blocks, is waivable and is advisory",
        )
    for t in tiers:
        unsaid = [
            what
            for what, value in (
                ("whether it blocks", t.blocks),
                ("whether it can be waived", t.waivable),
                ("whether it is advisory", t.advisory),
            )
            if not isinstance(value, bool)
        ]
        if unsaid:
            reject(
                "RR-28",
                f"tier {_q(t.name)} that does not say {' or '.join(unsaid)}",
                f"tier {shown_name(t.name)}",
                "an ordered set, each tier saying whether it blocks, is waivable and is advisory",
            )

    # RR-85: one waiver rule for each waivable tier (PC-29): a second rule at a tier is refused (WP6b-A6b);
    # judged from the declaration alone
    held: set[str] = set()
    for name in map(rule_tier, decl.waiver_rules):
        if name in held:
            reject(
                "RR-85",
                f"a second waiver rule for tier {_q(name)}",
                f"waiver rule for tier {shown_name(name)}",
                "one waiver rule for each waivable tier",
            )
        held.add(name)

    # RR-85: a waiver rule names a declared action, attachments of it and both parameter names
    if process is not None:
        actions = {
            a.name: a for a in process.actions
        }  # read once, with the attachments of each used action
        attachments: dict[str, dict] = {}
        for rule in decl.waiver_rules:
            for found in _unresolved(rule, actions, attachments):
                reject(
                    "RR-85",
                    found,
                    f"waiver rule for tier {shown_name(rule_tier(rule))}",
                    "a declared action, attachments of it (the justification required and landing), "
                    "and both parameter names",
                )
    return tuple(out)


def _named(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _unresolved(
    rule: str | WaiverRule, actions: Mapping, attachments: dict[str, dict]
) -> list[str]:
    """What does not resolve in `rule`, each as RR-85's found part: against the declared actions by name, and
    the attachments each declares by name (`attachments` holds those already read)."""
    if not isinstance(rule, WaiverRule):
        return [
            (
                f"a waiver rule for tier {_q(rule)} that names its tier alone (no waive action, "
                "justification or parameter names)"
            )
        ]
    out: list[str] = []
    act = actions.get(rule.action) if isinstance(rule.action, str) else None
    if act is None:
        out.append(
            f"waive action {_q(rule.action)}, which is not a declared action"
            if _named(rule.action)
            else "no waive action"
        )
    if not _named(rule.justification):
        out.append("no justification attachment")
    if act is not None:
        declared = attachments.get(act.name)
        if declared is None:
            declared = attachments[act.name] = {a.name: a for a in act.attachments}
        for part, name in (("justification", rule.justification), ("expiry", rule.expiry)):
            if _named(name) and name not in declared:
                out.append(f"{part} {_q(name)}, which {_q(act.name)} does not declare")
        just = declared.get(rule.justification) if _named(rule.justification) else None
        if just is not None and just.requirement is not Attribution.REQUIRED:
            out.append(f"justification {_q(just.name)}, which {_q(act.name)} does not require")
        if just is not None and not just.lands:
            out.append(f"justification {_q(just.name)}, which does not land in X_P")
    for part, name in (("the rule", rule.constraint), ("the record", rule.record)):
        if not _named(name):
            out.append(f"no parameter naming {part}")
    return out


def waiver_route(
    decl: TierDeclaration,
    domain: DomainDeclaration,
    tier_map: Mapping[str, str] | None = None,
) -> WaiverRoute:
    """The step's waiver route from a pairing's declarations: its tiers and waiver rules (rules given by
    their tier alone carry no route and are left out), each domain rule's own tier, and the tier part of
    the name map (`tier_map`, a process tier name to the domain's; identity where absent, PC-35)."""
    tiers = TierSet(tuple(Tier(t.name, t.blocks, t.waivable, t.advisory) for t in decl.tiers))
    rules = tuple(r for r in decl.waiver_rules if isinstance(r, WaiverRule))
    rule_tiers = {
        **{c.id: c.tier for c in domain.completeness if c.tier is not None},
        **{c.id: c.tier for c in domain.constraints if c.tier is not None},
    }
    return WaiverRoute(tiers, rules, rule_tiers, tier_map)
