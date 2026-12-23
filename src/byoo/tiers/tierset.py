"""Tiers (PC-28): an ordered set, each tier stating whether a finding at it blocks, can be waived, or is
advisory only. Tier names are data of a pairing; the base reads the three statements and the order."""

from __future__ import annotations

from dataclasses import dataclass

from byoo.records.kinds import LISTED
from byoo.shown import bounded_text, shown_list, shown_repr


@dataclass(frozen=True)
class Tier:
    """One tier. All three statements are required (no defaults), so none is left unsaid."""

    name: str
    blocks: bool
    waivable: bool
    advisory: bool

    def __post_init__(self) -> None:
        if self.advisory and (self.blocks or self.waivable):
            raise ValueError(
                f"tier {shown_repr(self.name)} is advisory and so neither blocks nor needs a waiver"
                " (advisory excludes blocks and waivable)"
            )


@dataclass(frozen=True)
class TierSet:
    """The tiers in order, most severe first. The tier a finding carries is looked up by name."""

    tiers: tuple[Tier, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "tiers", tuple(self.tiers))
        if not self.tiers:
            raise ValueError("a tier set needs at least one tier")
        seen: set[str] = set()
        for t in self.tiers:
            if t.name in seen:
                raise ValueError(f"tier {shown_repr(t.name)} is declared twice")
            seen.add(t.name)

    def tier(self, name: str) -> Tier:
        for t in self.tiers:
            if t.name == name:
                return t
        declared = shown_list([t.name for t in self.tiers], limit=LISTED)
        raise KeyError(
            bounded_text(f"tier {shown_repr(name)} is not declared (declared: {declared})")
        )

    def rank(self, name: str) -> int:
        """Position in the order; a lower rank is more severe."""
        self.tier(name)
        return [t.name for t in self.tiers].index(name)

    def more_severe(self, a: str, b: str) -> bool:
        return self.rank(a) < self.rank(b)
