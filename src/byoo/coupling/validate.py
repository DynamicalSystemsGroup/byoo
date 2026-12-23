"""Well-formedness of coupling declarations (CC-9, CC-8): the reasons RR-56 to RR-68 decidable from the
declarations and the facts alone. Assembly check 3 calls this and adds no rule of its own for them."""

from __future__ import annotations

from collections.abc import Sequence

from byoo.coupling.declaration import (
    DIRECTION,
    KINDS,
    Coupling,
    CouplingError,
    Facts,
    Reason,
    Rung,
)
from byoo.coupling.facts import facts_kinds
from byoo.shown import ENTRIES, shown_list, shown_name, shown_repr

_NAME = "a name that is exactly a str"
_TEXT = "a text that is exactly a str"


def coupling_kinds(couplings: object) -> tuple[Reason, ...]:
    """The names of the declarations that are not exactly a `str` (nor none, where none is the declaration's own
    answer), and the entries of the couplings and of a ladder that are no declaration (a subclass of one is one): a
    reason for each, naming the coupling and the place. No method of a value runs (its kind is read by `type`
    alone), and no reason is built from the declarations' own comparisons."""
    out: list[Reason] = []

    def sequence(value: object, what: str, where: str) -> list:
        if type(value) in (tuple, list):
            return list(value)
        problem = f"{what}: {shown_repr(value)}, which is not a tuple or a list"
        out.append(Reason("RR-56", problem, where, "a collection of declarations"))
        return []

    def name(
        rr: str, where: str, what: str, value: object, none_ok: bool = False, kind: str = _NAME
    ) -> None:
        if type(value) is str or (none_ok and value is None):
            return
        found = f"{what}: {shown_repr(value)}, which is not exactly a str"
        out.append(Reason(rr, found, f"{where}, {what}", kind + (", or none" if none_ok else "")))

    def entries(value: object, what: str, where: str, kind: type, phrase: str, rr: str) -> list:
        """The (place, entry) pairs of a tuple or a list whose entries are `kind`; each other is a reason."""
        got = []
        told = 0
        held = where if where == what else f"{where}, {what}"
        seq = sequence(value, what, held)
        for k, v in enumerate(seq):
            if issubclass(type(v), kind):
                got.append((k, v))
            elif (
                told < ENTRIES
            ):  # past that many, the rest are counted: a million entries are one bounded report
                told += 1
                found = f"entry {k} of {what}: {shown_repr(v)}, which is not {phrase}"
                place = f"entry {k} of {what}" if where == what else f"{where}, entry {k} of {what}"
                out.append(Reason(rr, found, place, phrase))
            else:
                rest = sum(1 for w in seq[k:] if not issubclass(type(w), kind))
                out.append(
                    Reason(
                        rr, f"and {rest} more entries of {what} that are not {phrase}", held, phrase
                    )
                )
                break
        return got

    for _, c in entries(couplings, "couplings", "couplings", Coupling, "a coupling", "RR-56"):
        where = f"coupling {shown_name(c.id)}"
        name("RR-56", where, "id", c.id)
        name("RR-61", where, "kind", c.kind)
        name("RR-57", where, "constraint", c.constraint)
        name("RR-58", where, "status type", c.status_type)
        name("RR-63", where, "reason", c.reason, True, _TEXT)
        name("RR-62", where, "direction", c.direction)
        name("RR-59", where, "threshold", c.threshold, True)
        name("RR-60", where, "tier", c.tier, True)
        for j, rung in entries(c.ladder, "ladder", where, Rung, "a rung", "RR-59"):
            name("RR-59", where, f"rung {j}, status", rung.status)
            name("RR-60", where, f"rung {j}, tier", rung.tier, True)
    return tuple(out)


def verify_couplings(couplings: Sequence[Coupling], facts: Facts) -> tuple[Reason, ...]:
    wrong = (*coupling_kinds(couplings), *facts_kinds(facts))
    if wrong:
        return wrong
    out: list[Reason] = []
    seen: set[str] = set()
    for c in couplings:
        where = f"coupling constraint {shown_name(c.id)}"
        if c.id in seen:
            out.append(
                Reason(
                    "RR-56",
                    f"id {shown_repr(c.id)} declared twice",
                    f"the second declaration of {shown_name(c.id)}",
                    "ids unique",
                )
            )
        seen.add(c.id)
        if c.kind not in KINDS:
            out.append(
                Reason(
                    "RR-61",
                    f"kind {shown_repr(c.kind)}",
                    where,
                    "one of threshold, ladder, aggregate",
                )
            )
        if c.direction != DIRECTION:
            out.append(
                Reason(
                    "RR-62", f"direction {shown_repr(c.direction)}", where, "direction X_P to X_D"
                )
            )
        if not c.reason or not c.reason.strip():
            out.append(Reason("RR-63", "no reason", where, "a reason"))
        own = facts.constraints.get(c.constraint)
        if c.kind in ("threshold", "ladder") and own is None:
            out.append(
                Reason(
                    "RR-57",
                    f"{shown_repr(c.constraint)} not declared",
                    where,
                    "a declared domain constraint or derived value",
                )
            )
        if c.kind == "aggregate" and c.constraint not in facts.derived:
            out.append(
                Reason(
                    "RR-57",
                    f"{shown_repr(c.constraint)} not declared",
                    where,
                    "a declared domain constraint or derived value",
                )
            )
        sset = facts.statuses.get(c.status_type)
        if sset is None:
            out.append(
                Reason(
                    "RR-58",
                    f"type {shown_repr(c.status_type)} is not status-bearing",
                    where,
                    "a status-bearing type",
                )
            )
        if c.kind == "threshold" and sset is not None and c.threshold not in sset:
            out.append(
                Reason(
                    "RR-59",
                    f"status {shown_repr(c.threshold)}",
                    where,
                    f"members of {shown_list(sset.names)}",
                )
            )
        if c.kind == "aggregate":
            if c.tier is not None and c.tier not in facts.tiers:
                out.append(
                    Reason(
                        "RR-60",
                        f"tier {shown_repr(c.tier)}",
                        where,
                        f"a declared tier of {shown_list(facts.tiers.names)}",
                    )
                )
            for action in facts.written_by.get(c.constraint, ()):
                out.append(
                    Reason(
                        "RR-67",
                        f"{shown_name(c.constraint)} written by {shown_name(action)}",
                        f"{shown_name(c.constraint)} and {shown_name(action)}",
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
        where = f"rung {shown_name(rung.status)} of ladder {shown_name(c.id)}"
        known_tier = rung.tier is None or rung.tier in facts.tiers
        if sset is not None and rung.status not in sset:
            out.append(
                Reason(
                    "RR-59",
                    f"status {shown_repr(rung.status)}",
                    where,
                    f"members of {shown_list(sset.names)}",
                )
            )
        if not known_tier:
            out.append(
                Reason(
                    "RR-60",
                    f"tier {shown_repr(rung.tier)}",
                    where,
                    f"a declared tier of {shown_list(facts.tiers.names)}",
                )
            )
        by_status[rung.status] = by_status.get(rung.status, 0) + 1
        if own is None or rung.tier is None or not known_tier or own.tier not in facts.tiers:
            continue
        if facts.tiers.stricter(rung.tier, own.tier):
            out.append(
                Reason(
                    "RR-64",
                    f"tier {shown_name(rung.tier)} stricter than own tier {shown_name(own.tier)}",
                    where,
                    "a tier no stricter than the own tier",
                )
            )
        if own.sense == "hard" and rung.tier != own.tier:
            out.append(
                Reason(
                    "RR-68",
                    f"tier {shown_name(rung.tier)} on hard constraint {shown_name(c.constraint)}",
                    where,
                    "rungs of the own tier or silent only",
                )
            )
    for status, n in by_status.items():
        if n > 1:
            out.append(
                Reason(
                    "RR-65",
                    f"{n} rungs at {shown_name(status)}",
                    f"ladder {shown_name(c.id)}",
                    "one rung per status",
                )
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
                            f"silent rung at {shown_name(rung.status)}, threshold {shown_name(t)}",
                            f"ladder {shown_name(c.id)}",
                            "no silent rung at or above the threshold",
                        )
                    )
    return out


def check(couplings: Sequence[Coupling], facts: Facts) -> None:
    """Raise `CouplingError` carrying every reason when the declarations are invalid."""
    reasons = verify_couplings(couplings, facts)
    if reasons:
        raise CouplingError(reasons)
