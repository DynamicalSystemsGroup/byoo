"""The evaluator (CC-1, CC-3, CC-4, CC-7, CC-8): grades domain findings by the coupling declared on their
constraint, reading status only where a law is declared, through the ordered set it is handed."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass

from byoo.coupling.declaration import Coupling, Facts, Reason
from byoo.coupling.hypothetical import HypotheticalRefused
from byoo.coupling.kinds import refused
from byoo.coupling.validate import check
from byoo.kinds_of import kept_as, raised_by
from byoo.shown import bounded_text, shown_list, shown_name, shown_repr


@dataclass(frozen=True)
class Finding:
    """A finding of a domain constraint on a record, at the constraint's own tier."""

    constraint: str
    record: str


@dataclass(frozen=True)
class Graded:
    """A finding after the laws acted (CC-7d). `law`, `status` and `reason` are None when no law governs it."""

    constraint: str
    record: str
    tier: str
    law: str | None = None
    status: str | None = None
    reason: str | None = None


class Evaluator:
    def __init__(self, couplings: Sequence[Coupling], facts: Facts):
        check(couplings, facts)  # refuses an invalid declaration with its reasons
        self.facts = facts
        self._threshold: dict[str, Coupling] = {}
        self._ladder: dict[str, Coupling] = {}
        for c in couplings:
            slot = {"threshold": self._threshold, "ladder": self._ladder}.get(c.kind)
            if slot is None:
                continue  # aggregates are evaluated by the aggregate module
            if c.constraint in slot:
                raise ValueError(
                    bounded_text(f"more than one {c.kind} declared on {shown_name(c.constraint)}")
                )
            slot[c.constraint] = c
        for k in self._threshold.keys() & self._ladder.keys():
            if self._threshold[k].status_type != self._ladder[k].status_type:
                raise ValueError(
                    bounded_text(
                        f"threshold and ladder on {shown_name(k)} read different status types"
                    )
                )

    def evaluate(
        self,
        findings: Iterable[Finding],
        status_of: Callable[[str], str] | None = None,
        *,
        as_if: tuple[str, str] | None = None,
    ) -> tuple[Graded, ...]:
        """Grade `findings`. `status_of` reads a record's recorded status and is called only for a finding
        whose constraint has a declared law. `as_if` is (record, status): that record is judged as if it
        had that status, for this call only."""
        if as_if is not None:
            self._admit(as_if)
        out = []
        try:
            held = iter(findings)
        except TypeError as error:
            raise refused(error, "findings", findings, "which is not an iterable") from None
        for f in held:
            g = self._grade(f, status_of, as_if)
            if g is not None:
                out.append(g)
        return tuple(out)

    def _admit(self, as_if: tuple[str, str]) -> None:
        try:
            record, status = as_if
        except (TypeError, ValueError) as error:
            raise refused(
                error, "as_if", as_if, "which is not a pair of a record and a status"
            ) from None
        laws = [*self._threshold, *(k for k in self._ladder if k not in self._threshold)]
        # the status sets of the laws, each once: the threshold laws' first, then those of the ladders on
        # constraints with no threshold law
        sets = list(dict.fromkeys(self._type_sets(k) for k in laws))
        names = {n for s in sets for n in s}
        try:
            refused_status = sets and status not in names
        except TypeError as error:  # a status that cannot be held in a set is not in it
            if not raised_by(error):
                raise
            reason = self._refusal(record, status, sets)
            refusal = kept_as(error, str(reason), HypotheticalRefused)
            refusal.reason = reason  # type: ignore[attr-defined]
            raise refusal from None
        if refused_status:
            raise HypotheticalRefused(self._refusal(record, status, sets))

    def _type_sets(self, constraint: str) -> tuple[str, ...]:
        c = self._threshold.get(constraint) or self._ladder[constraint]
        return self.facts.statuses[c.status_type].names

    @staticmethod
    def _refusal(record: str, status: str, sets) -> Reason:
        # a name's first rank in any set; equal ranks keep the order of `sets`
        rank: dict[str, int] = {}
        for s in sets:
            for i, n in enumerate(s):
                rank.setdefault(n, i)
        return Reason(
            "PC-19",
            f"status {shown_repr(status)}",
            f"hypothetical status of {shown_name(record)}",
            f"a member of {shown_list(sorted(rank, key=rank.__getitem__))}",
        )

    def _grade(self, f: Finding, status_of, as_if) -> Graded | None:
        try:
            own = self.facts.constraints[f.constraint].tier
        except KeyError as error:
            raise refused(
                error, "constraint", error.args[0] if error.args else f, "which is not declared"
            ) from None
        except TypeError as error:
            raise refused(error, "constraint", f.constraint, "which cannot be a name") from None
        except AttributeError as error:
            raise refused(error, "finding", f, f"which has no {shown_name(error.name)}") from None
        try:
            th = self._threshold.get(f.constraint)
            ld = self._ladder.get(f.constraint)
            if th is None and ld is None:
                return Graded(f.constraint, f.record, own)  # CC-8(d), CC-1: no status read
            c = ld or th
            sset = self.facts.statuses[c.status_type]
            try:
                asked = as_if is not None and as_if[0] == f.record
                if asked:
                    status = as_if[1]
            except (TypeError, KeyError, IndexError) as error:
                raise refused(
                    error, "as_if", as_if, "which cannot be read as a record and a status"
                ) from None
            if asked:
                if status not in sset:
                    raise HypotheticalRefused(self._refusal(f.record, status, [sset.names]))
            else:
                if status_of is None:
                    raise ValueError(
                        bounded_text(
                            f"a status source is needed to grade {shown_name(f.constraint)} "
                            f"on {shown_name(f.record)}"
                        )
                    )
                try:
                    status = status_of(f.record)
                except TypeError as error:
                    if callable(status_of):  # a collaborator that raised: its own error passes by
                        raise
                    raise refused(
                        error, "the status source", status_of, "which is not callable"
                    ) from None
                if status not in sset:
                    raise ValueError(
                        bounded_text(
                            f"recorded status {shown_repr(status)} of {shown_name(f.record)} "
                            f"is not in {shown_list(sset.names)}"
                        )
                    )
            rank = sset.rank(status)
            if ld is not None:
                covering = [r for r in ld.ladder if sset.rank(r.status) <= rank]
                if not covering:  # CC-8(b)
                    return None
                rung = max(covering, key=lambda r: sset.rank(r.status))  # CC-8(a)
                if rung.tier is None:
                    return None
                return Graded(f.constraint, f.record, rung.tier, ld.id, status, ld.reason)
            if rank < sset.rank(th.threshold):  # CC-8(c)
                return None
            return Graded(f.constraint, f.record, own, th.id, status, th.reason)
        except AttributeError as error:
            # what a finding has, read later (its record); the attribute of anything else is a collaborator's own
            if error.obj is not f:
                raise
            raise refused(error, "finding", f, f"which has no {shown_name(error.name)}") from None
