"""A four-status fixture for the coupling tests: a shelf of plants, whose names share nothing with SCAT's.

Status set (least advanced first): seed < sprout < bud < bloom. Tiers (strictest first): block, flag, note.
Domain constraints (own tier, sense): c1 (flag, soft), c2 (block, hard), c3 (note, soft).
"""

from byoo.coupling import Coupling, Facts, OwnConstraint, Rung, StatusSet, TierSet

STATUSES = ("seed", "sprout", "bud", "bloom")
TIERS = ("block", "flag", "note")
TYPE = "plant"

FACTS = Facts(
    statuses={TYPE: StatusSet(STATUSES)},
    tiers=TierSet(TIERS),
    constraints={
        "c1": OwnConstraint("flag", "soft"),
        "c2": OwnConstraint("block", "hard"),
        "c3": OwnConstraint("note", "soft"),
    },
    derived=frozenset({"d1"}),
    written_by={"d1": ()},
)


def threshold(constraint: str, at: str, *, id: str | None = None, **kw) -> Coupling:
    return Coupling(
        id=id or f"th-{constraint}",
        kind="threshold",
        constraint=constraint,
        status_type=TYPE,
        threshold=at,
        reason=f"{constraint} applies from {at}",
        **kw,
    )


def ladder(
    constraint: str, rungs: list[tuple[str, str | None]], *, id: str | None = None
) -> Coupling:
    return Coupling(
        id=id or f"ld-{constraint}",
        kind="ladder",
        constraint=constraint,
        status_type=TYPE,
        ladder=tuple(Rung(s, t) for s, t in rungs),
        reason=f"{constraint} is graded by status",
    )
