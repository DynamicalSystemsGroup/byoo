"""The tier half of check 1 of assembly: are the tiers and waivers of a pairing well formed?
(AX-7, RR-26 to RR-28 and the amendment RR-72; PC-28, PC-29)

The check reads a `TierDeclaration`, a frozen in-memory value that can hold a malformed tier set (an
unordered one, a tier that leaves a statement unsaid, a waiver rule for any tier), so that each can be
refused with its reason. It judges form and not policy: any tiers, in any order, with any waiver rules, are
accepted if well formed. Every reason found is reported, not the first. Who may append a waiver is a
permission rule (RR-24, check 1 of WP5a), not a waiver rule. A waiver rule for a tier the declaration does
not list is a waiver rule for a tier that is not waivable (RR-27).
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass

from byoo.assembly.reason import Rejection
from byoo.process.assembly import WHERE  # the tier half is part of check 1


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
    any other collection has no order. `waiver_rules` names the tier each waiver rule is declared for."""

    tiers: Collection[TierDecl] = ()
    waiver_rules: tuple[str, ...] = ()


def _q(v: object) -> str:
    return f"`{v}`"


def check_tiers(decl: TierDeclaration) -> tuple[Rejection, ...]:
    """Every reason `decl` is refused, in the order of the reasons; empty when it is accepted."""
    out: list[Rejection] = []

    def reject(rr: str, found: str, where: str, required: str) -> None:
        out.append(Rejection(rr, found, WHERE + where, required))

    tiers = tuple(decl.tiers)
    by_name = {t.name: t for t in tiers}
    ruled = set(decl.waiver_rules)

    # RR-72: tier names unique
    seen: set[str] = set()
    for t in tiers:
        if t.name in seen:
            reject(
                "RR-72",
                f"a second tier named {_q(t.name)}",
                f"tier {t.name}",
                "tier names unique",
            )
        seen.add(t.name)

    # RR-26: every waivable tier has a waiver rule
    for t in tiers:
        if t.waivable is True and t.name not in ruled:
            reject(
                "RR-26",
                f"tier {_q(t.name)} declared waivable and no waiver rule for it",
                f"tier {t.name}",
                "a waiver rule for every waivable tier",
            )

    # RR-27: no waiver rule for a tier that is not waivable
    for name in decl.waiver_rules:
        tier = by_name.get(name)
        if tier is None or tier.waivable is False:
            why = "not a declared tier" if tier is None else "declared not waivable"
            reject(
                "RR-27",
                f"a waiver rule for tier {_q(name)}, which is {why}",
                f"waiver rule for tier {name}",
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
                f"tier {t.name}",
                "an ordered set, each tier saying whether it blocks, is waivable and is advisory",
            )
    return tuple(out)
