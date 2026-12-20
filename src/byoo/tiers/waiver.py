"""Waivers (PC-29, CC-10): a record naming a finding, and the filter that reports it as waived.

A waiver is a filter on the report and nothing else: it changes no record, no status and no other finding.
The caller gives the time and the person; nothing here reads a clock.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime

from byoo.process.permission import Permissions
from byoo.process.refusal import Refusal, RefusalKind
from byoo.tiers.ledger import WaiverLedger
from byoo.tiers.tierset import TierSet

ACTION = "waive"


def _moment(field: str, value: str) -> datetime:
    try:
        t = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} {value!r} is not an ISO 8601 time") from None
    if t.tzinfo is None:
        raise ValueError(f"{field} {value!r} carries no UTC offset")
    return t


@dataclass(frozen=True)
class Waiver:
    """One waiver. `subject` is the record or scope the finding is on; `by` is the person, `at` the time
    given, `expires` the optional expiry (ISO 8601 with an offset)."""

    constraint: str
    subject: str
    justification: str
    by: str
    at: str
    expires: str | None = None

    def __post_init__(self) -> None:
        for f in ("constraint", "subject", "justification", "by"):
            v = getattr(self, f)
            if not isinstance(v, str) or not v.strip():
                raise ValueError(f"waiver {f} must be a non-empty string")
        at = _moment("at", self.at)
        if self.expires is not None and _moment("expires", self.expires) <= at:
            raise ValueError("waiver expires must be after at")

    @property
    def id(self) -> str:
        """Record id: a hash of the content plus actor and time (all fields), so a byte-identical record
        made twice is one record and the same content at another time is another."""
        body = json.dumps(
            [self.constraint, self.subject, self.justification, self.by, self.at, self.expires],
            ensure_ascii=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(body.encode("ascii")).hexdigest()

    def in_force(self, at: str) -> bool:
        """Given at or before `at`, and not yet expired at `at` (expiry itself is expired)."""
        now = _moment("at", at)
        if _moment("at", self.at) > now:
            return False
        return self.expires is None or now < _moment("expires", self.expires)


@dataclass(frozen=True)
class Finding:
    """What a waiver can name: the constraint, the record or scope, and the tier it carries."""

    constraint: str
    subject: str
    tier: str


@dataclass(frozen=True)
class Reported:
    """A finding as reported: unchanged, with whether a waiver in force excuses it and which."""

    finding: Finding
    waived: bool
    waiver_id: str | None = None


class WaiverDesk:
    """The only way waivers get in: permission (PC-22), then waivability (PC-29), then append.

    Offers no edit and no remove. The ledger is not touched when a refusal is returned.
    """

    def __init__(
        self, ledger: WaiverLedger, tiers: TierSet, permissions: Permissions, action: str = ACTION
    ):
        self._ledger = ledger
        self._tiers = tiers
        self._permissions = permissions
        self._action = action

    def waive(
        self,
        role: str,
        finding: Finding,
        justification: str,
        by: str,
        at: str,
        expires: str | None = None,
    ) -> Waiver | Refusal:
        verdict = self._permissions.check(role, self._action)
        if isinstance(verdict, Refusal):
            return verdict
        tier = self._tiers.tier(finding.tier)
        if not tier.waivable:
            where = f"constraint `{finding.constraint}` on `{finding.subject}`"
            return Refusal(
                RefusalKind.NOT_WAIVABLE,
                found=f"tier `{tier.name}` of the finding is not waivable",
                where=where,
                required="a finding at a waivable tier",
            )
        w = Waiver(finding.constraint, finding.subject, justification, by, at, expires)
        self._ledger.append(w)
        return w


def apply_waivers(
    findings: list[Finding] | tuple[Finding, ...], ledger: WaiverLedger, tiers: TierSet, *, at: str
) -> tuple[Reported, ...]:
    """Report every finding, marked waived where a waiver in force at `at` names it (latest given wins).

    A filter on the report: findings are returned as given, in order, none dropped or edited.
    """
    out = []
    for f in findings:
        waiver_id = None
        if tiers.tier(f.tier).waivable:
            live = [w for w in ledger.query(f.constraint, f.subject) if w.in_force(at)]
            if live:
                waiver_id = max(live, key=lambda w: _moment("at", w.at)).id
        out.append(Reported(f, waiver_id is not None, waiver_id))
    return tuple(out)
