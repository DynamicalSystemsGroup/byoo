"""Waivers (PC-29, CC-10): a record naming a finding, and the filter that reports it as waived.

A waiver is a filter on the report and nothing else: it changes no record, no status and no other finding.
The caller gives the time and the person; nothing here reads a clock.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from byoo.coupling.kinds import attrs, plain, read, want
from byoo.kinds_of import has
from byoo.process.permission import Permissions
from byoo.process.refusal import Refusal, RefusalKind
from byoo.shown import LISTED, bounded_text, quoted, shown_name, shown_names, shown_repr
from byoo.tiers.ledger import WaiverLedger
from byoo.tiers.tierset import Tier, TierSet

ACTION = "waive"


SHOWN_CHARACTERS = 40
_COUNTED = {list: "list", tuple: "tuple", set: "set", frozenset: "frozenset"}


def _shown(value: Any) -> str:
    """`value` named by its kind in a bounded form, never its repr: `the str "..."` (or, past 40 characters,
    `a str of N characters (first 40 shown: "...")`), `the int N` (or `an int of N bits` past 64 bits),
    `the float x`, `the bool b`, `bytes of N bytes`, `a list of N items`, `a dict of N entries`, else
    `a value of kind <kind>`. No method of the value runs, so its kind is read by `type` alone."""
    t = type(value)
    if value is None:
        return "nothing"
    if t is bool:
        return f"the bool {bool.__repr__(value)}"
    if t is str:
        head = json.dumps(value[:SHOWN_CHARACTERS], ensure_ascii=True)
        if len(value) <= SHOWN_CHARACTERS:
            return f"the str {head}"
        return f"a str of {len(value)} characters (first {SHOWN_CHARACTERS} shown: {head})"
    if t is int:
        if value.bit_length() > 64:
            return f"an int of {value.bit_length()} bits"
        return f"the int {int.__repr__(value)}"
    if t is float:
        return f"the float {float.__repr__(value)}"
    if t is bytes:
        return f"bytes of {len(value)} bytes"
    if t is dict:
        return f"a dict of {dict.__len__(value)} entries"
    if t in _COUNTED:
        return f"a {_COUNTED[t]} of {t.__len__(value)} items"
    name = type.__dict__["__name__"].__get__(t, type)
    name = str.__str__(name) if issubclass(type(name), str) else "an unnamed kind"
    return f"a value of kind {shown_name(name[:80])}"


def _moment(field: str, value: str) -> datetime:
    try:
        # a text is read as its own characters: the interpreter's error for a text that is no time shows the
        # `repr` of the text it was given
        t = datetime.fromisoformat(
            str.__getitem__(value, slice(None)) if issubclass(type(value), str) else value
        )
    except (TypeError, ValueError):
        raise ValueError(f"{field} {_shown(value)} is not an ISO 8601 time") from None
    if t.tzinfo is None:
        raise ValueError(f"{field} {_shown(value)} carries no UTC offset")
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
            if not issubclass(type(v), str) or not str.strip(v):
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


def waiver_finding(finding: Any) -> Finding:
    """The finding a waiver names, for a finding the step's judge reports (SN-14): the rule id is the
    constraint, the record is the record or scope, and the finding's tier is kept as reported."""
    try:
        return Finding(finding.id, finding.record, finding.tier)
    except AttributeError:
        raise ValueError(
            bounded_text(f"the finding: {shown_repr(finding)}, which has no id, record and tier")
        ) from None


@dataclass(frozen=True)
class WaiverRule:
    """A waiver rule as a pairing declares it (PC-29): the waivable `tier` it is for; the declared `action`
    that lands a waiver under it; the attachment of that action that is the waiver's `justification` (required,
    landing in X_P) and, optionally, the one that is its `expiry`; and the names of the two parameters of a
    landing that name the finding excused, `constraint` (the rule id) and `record` (the record or scope).

    A part a declaration leaves unsaid is None, so that assembly can refuse it with its reason (RR-85)."""

    tier: str
    action: str | None = None
    justification: str | None = None
    expiry: str | None = None
    constraint: str | None = None
    record: str | None = None


def _parts(finding: object, what: str = "the finding") -> tuple[Any, Any, Any]:
    """The constraint, the subject and the tier of a finding: any object that has the three (a `Finding`, a
    subclass of it, a namespace of the three), read by what it has."""
    return attrs(finding, what, "constraint", "subject", "tier")


def not_waivable(finding: Finding, tier: Tier) -> Refusal:
    """PC-29's refusal of a waiver against a tier that is not waivable: one form for the desk and the step."""
    constraint, subject, _ = _parts(finding)
    want(tier, Tier, "the tier", "a tier")
    return Refusal(
        RefusalKind.NOT_WAIVABLE,
        found=f"tier {quoted(tier.name)} of the finding is not waivable",
        where=f"constraint {quoted(constraint)} on {quoted(subject)}",
        required="a finding at a waivable tier",
    )


@dataclass(frozen=True)
class Reported:
    """A finding as reported: unchanged, with whether a waiver in force excuses it and which."""

    finding: Finding
    waived: bool
    waiver_id: str | None = None


class WaiverDesk:
    """The only way waivers get in: permission (PC-22), then waivability (PC-29), then append.

    Offers no edit and no remove. The ledger is not touched when a refusal is returned. Given the pairing's
    waiver route (`route`, a `byoo.tiers.WaiverRoute`), it matches the rule to the tier as the step does
    (PC-29): its action appends a waiver only at a tier whose rule names that action, and any other tier is
    refused as not waivable with the step's own refusal. Given none, it knows its one action and no rules.
    An assembled pairing holds one rule per waivable tier (a second is refused by RR-85), so the rule a
    tier matches is that one; no "first declared" choice is reachable through the assembled tool.

    Given the process's `admissibility` (the assembled tool gives it with the route), an action the process
    does not declare is refused as the step refuses a landing of it: not admissible (PC-14), before the
    permission. With a route, a finding whose tier is no tier the desk reads (for instance a process-side
    name where the name map gives the domain's) is refused as not waivable, like a tier that is not
    waivable: no waivable tier is named, so nothing can be appended. A desk with no route (a pairing that
    declares no waiver rule) answers as before: not waivable at every tier it knows, and an unknown tier
    raises.
    """

    def __init__(
        self,
        ledger: WaiverLedger,
        tiers: TierSet,
        permissions: Permissions,
        action: str = ACTION,
        *,
        route: Any = None,
        admissibility: Any = None,
    ):
        for value, method, what, none_ok in (
            (ledger, "append", "the ledger", False),
            (permissions, "check", "the permissions", False),
            (route, "match", "the route", True),
            (admissibility, "check", "the admissibility", True),
        ):
            if not (has(value, method) or (none_ok and value is None)):
                raise ValueError(
                    bounded_text(f"{what}: {shown_repr(value)}, which has no `{method}`")
                )
        self._ledger = ledger
        self._tiers = want(tiers, TierSet, "the tiers", "a tier set")
        self._permissions = permissions
        self._action = plain(action, "the action")
        self._route = route
        self._admissibility = admissibility

    def waive(
        self,
        role: str,
        finding: Finding,
        justification: str,
        by: str,
        at: str,
        expires: str | None = None,
    ) -> Waiver | Refusal:
        constraint, subject, finding_tier = _parts(finding)
        role = plain(role, "the role")
        if self._admissibility is not None:
            admitted = self._admissibility.check(self._action)
            if isinstance(admitted, Refusal):
                return admitted
        verdict = self._permissions.check(role, self._action)
        if isinstance(verdict, Refusal):
            return verdict
        try:
            tier = self._tiers.tier(finding_tier)
        except KeyError:
            if self._route is None:
                raise
            waivable = [t.name for t in self._tiers.tiers if t.waivable]
            named = shown_names(waivable, ", ", LISTED) or "none"
            return Refusal(
                RefusalKind.NOT_WAIVABLE,
                found=f"tier {quoted(finding_tier)} of the finding, which is no tier the desk reads",
                where=f"constraint {quoted(constraint)} on {quoted(subject)}",
                required=f"a finding at a waivable tier ({named})",
                cause="waiver-unknown-tier",
            )
        if not tier.waivable:
            return not_waivable(finding, tier)
        if self._route is not None:
            matched = self._route.match(self._action, [finding_tier], constraint, subject)
            if isinstance(matched, Refusal):
                return matched
        w = Waiver(constraint, subject, justification, by, at, expires)
        self._ledger.append(w)
        return w


def apply_waivers(
    findings: list[Finding] | tuple[Finding, ...], ledger: WaiverLedger, tiers: TierSet, *, at: str
) -> tuple[Reported, ...]:
    """Report every finding, marked waived where a waiver in force at `at` names it (latest given wins).

    A filter on the report: findings are returned as given, in order, none dropped or edited.
    """
    out = []
    if not has(ledger, "query"):
        raise ValueError(bounded_text(f"the ledger: {shown_repr(ledger)}, which has no `query`"))
    want(tiers, TierSet, "the tiers", "a tier set")
    for k, f in enumerate(read(findings, "findings")):
        constraint, subject, tier = _parts(f, f"entry {k} of findings")
        waiver_id = None
        if tiers.tier(tier).waivable:
            live = [w for w in ledger.query(constraint, subject) if w.in_force(at)]
            if live:
                waiver_id = max(live, key=lambda w: _moment("at", w.at)).id
        out.append(Reported(f, waiver_id is not None, waiver_id))
    return tuple(out)
