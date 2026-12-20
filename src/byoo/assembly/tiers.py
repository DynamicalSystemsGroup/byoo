"""The tier half of check 1 of assembly: are the tiers and waivers of a pairing well formed?
(AX-7, RR-26 to RR-28; PC-28, PC-29)

STUB: the declaration types are final; `check_tiers` is built in the next commit.
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass

from byoo.assembly.reason import Reason

WHERE = "check 1, process ontology, "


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


def check_tiers(decl: TierDeclaration) -> tuple[Reason, ...]:
    raise NotImplementedError
