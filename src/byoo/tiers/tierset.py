"""Tiers (PC-28): an ordered set, each tier stating whether a finding at it blocks, can be waived, or is
advisory only. Tier names are data of a pairing; the base reads the three statements and the order."""

from __future__ import annotations

from dataclasses import dataclass

from byoo.shown import LISTED, bounded_text, shown_list, shown_repr


@dataclass(frozen=True)
class Tier:
    """One tier. All three statements are required (no defaults), so none is left unsaid."""

    name: str
    blocks: bool
    waivable: bool
    advisory: bool

    def __post_init__(self) -> None:
        # a flag is exactly a bool: the text `false` is truthy, and no method of a value of another kind runs
        for flag in ("blocks", "waivable", "advisory"):
            value = getattr(self, flag)
            if type(value) is not bool:
                raise ValueError(
                    bounded_text(
                        f"tier {shown_repr(self.name)}, {flag}: {shown_repr(value)}, "
                        "which is not exactly a bool"
                    )
                )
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
        # any iterable of tiers, read once (a text or bytes is one value, not its characters)
        try:
            if issubclass(type(self.tiers), (str, bytes, bytearray)):
                raise TypeError
            read = iter(self.tiers)
        except TypeError:
            raise ValueError(
                bounded_text(f"tiers: {shown_repr(self.tiers)}, which is not an iterable of tiers")
            ) from None
        held = tuple(read)
        for k, t in enumerate(held):
            what = f"entry {k} of tiers"
            if not issubclass(type(t), Tier):
                raise ValueError(bounded_text(f"{what}: {shown_repr(t)}, which is not a tier"))  # noqa: TRY004
            if type(t.name) is not str:
                raise ValueError(
                    bounded_text(f"{what}, name: {shown_repr(t.name)}, which is not exactly a str")
                )
        object.__setattr__(self, "tiers", held)
        if not self.tiers:
            raise ValueError("a tier set needs at least one tier")
        seen: set[str] = set()
        for t in self.tiers:
            if t.name in seen:
                raise ValueError(f"tier {shown_repr(t.name)} is declared twice")
            seen.add(t.name)

    def tier(self, name: str) -> Tier:
        # a name of a str kind is read as its plain characters; a value of any other kind names no tier
        text = str.__str__(name) if issubclass(type(name), str) else None  # type: ignore[arg-type]
        for t in self.tiers:
            if text is not None and t.name == text:
                return t
        declared = shown_list([t.name for t in self.tiers], limit=LISTED)
        raise KeyError(
            bounded_text(f"tier {shown_repr(name)} is not declared (declared: {declared})")
        )

    def rank(self, name: str) -> int:
        """Position in the order; a lower rank is more severe."""
        found = self.tier(name)
        return next(i for i, t in enumerate(self.tiers) if t is found)

    def more_severe(self, a: str, b: str) -> bool:
        return self.rank(a) < self.rank(b)
