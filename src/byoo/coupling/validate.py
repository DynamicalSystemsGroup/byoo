"""Well-formedness of coupling declarations (CC-9, CC-8): the reasons RR-56 to RR-68 decidable from the
declarations and the facts alone. Assembly check 3 calls this and adds no rule of its own for them."""

from __future__ import annotations

from collections.abc import Sequence

from byoo.coupling.declaration import DIRECTION, KINDS, Coupling, CouplingError, Facts, Reason


def verify_couplings(couplings: Sequence[Coupling], facts: Facts) -> tuple[Reason, ...]:
    out: list[Reason] = []
    seen: set[str] = set()
    for c in couplings:
        where = f"coupling constraint {c.id}"
        if c.id in seen:
            out.append(
                Reason(
                    "RR-56",
                    f"id {c.id!r} declared twice",
                    f"the second declaration of {c.id}",
                    "ids unique",
                )
            )
        seen.add(c.id)
        if c.kind not in KINDS:
            out.append(
                Reason("RR-61", f"kind {c.kind!r}", where, "one of threshold, ladder, aggregate")
            )
        if c.direction != DIRECTION:
            out.append(Reason("RR-62", f"direction {c.direction!r}", where, "direction X_P to X_D"))
        if not c.reason or not c.reason.strip():
            out.append(Reason("RR-63", "no reason", where, "a reason"))
        own = facts.constraints.get(c.constraint)
        if c.kind in ("threshold", "ladder") and own is None:
            out.append(
                Reason(
                    "RR-57",
                    f"{c.constraint!r} not declared",
                    where,
                    "a declared domain constraint or derived value",
                )
            )
        if c.kind == "aggregate" and c.constraint not in facts.derived:
            out.append(
                Reason(
                    "RR-57",
                    f"{c.constraint!r} not declared",
                    where,
                    "a declared domain constraint or derived value",
                )
            )
        sset = facts.statuses.get(c.status_type)
        if sset is None:
            out.append(
                Reason(
                    "RR-58",
                    f"type {c.status_type!r} is not status-bearing",
                    where,
                    "a status-bearing type",
                )
            )
        if c.kind == "threshold" and sset is not None and c.threshold not in sset:
            out.append(
                Reason("RR-59", f"status {c.threshold!r}", where, f"members of {list(sset.names)}")
            )
        if c.kind == "aggregate":
            if c.tier is not None and c.tier not in facts.tiers:
                out.append(
                    Reason(
                        "RR-60",
                        f"tier {c.tier!r}",
                        where,
                        f"a declared tier of {list(facts.tiers.names)}",
                    )
                )
            for action in facts.written_by.get(c.constraint, ()):
                out.append(
                    Reason(
                        "RR-67",
                        f"{c.constraint} written by {action}",
                        f"{c.constraint} and {action}",
                        "a read-only derived value",
                    )
                )
        if c.kind == "ladder":
            out.extend(_ladder(c, couplings, facts, sset, own))
    return tuple(out)


def _ladder(c, couplings, facts, sset, own) -> list[Reason]:
    out: list[Reason] = []
    thresholds = [
        t.threshold
        for t in couplings
        if t.kind == "threshold" and t.constraint == c.constraint and t.threshold is not None
    ]
    by_status: dict[str, int] = {}
    for rung in c.ladder:
        where = f"rung {rung.status} of ladder {c.id}"
        known_tier = rung.tier is None or rung.tier in facts.tiers
        if sset is not None and rung.status not in sset:
            out.append(
                Reason("RR-59", f"status {rung.status!r}", where, f"members of {list(sset.names)}")
            )
        if not known_tier:
            out.append(
                Reason(
                    "RR-60",
                    f"tier {rung.tier!r}",
                    where,
                    f"a declared tier of {list(facts.tiers.names)}",
                )
            )
        by_status[rung.status] = by_status.get(rung.status, 0) + 1
        if own is None or rung.tier is None or not known_tier or own.tier not in facts.tiers:
            continue
        if facts.tiers.stricter(rung.tier, own.tier):
            out.append(
                Reason(
                    "RR-64",
                    f"tier {rung.tier} stricter than own tier {own.tier}",
                    where,
                    "a tier no stricter than the own tier",
                )
            )
        if own.sense == "hard" and rung.tier != own.tier:
            out.append(
                Reason(
                    "RR-68",
                    f"tier {rung.tier} on hard constraint {c.constraint}",
                    where,
                    "rungs of the own tier or silent only",
                )
            )
    for status, n in by_status.items():
        if n > 1:
            out.append(
                Reason("RR-65", f"{n} rungs at {status}", f"ladder {c.id}", "one rung per status")
            )
    if sset is not None:
        for t in thresholds:
            if t not in sset:
                continue
            for rung in c.ladder:
                if (
                    rung.tier is None
                    and rung.status in sset
                    and sset.rank(rung.status) >= sset.rank(t)
                ):
                    out.append(
                        Reason(
                            "RR-66",
                            f"silent rung at {rung.status}, threshold {t}",
                            f"ladder {c.id}",
                            "no silent rung at or above the threshold",
                        )
                    )
    return out


def check(couplings: Sequence[Coupling], facts: Facts) -> None:
    """Raise `CouplingError` carrying every reason when the declarations are invalid."""
    reasons = verify_couplings(couplings, facts)
    if reasons:
        raise CouplingError(reasons)
