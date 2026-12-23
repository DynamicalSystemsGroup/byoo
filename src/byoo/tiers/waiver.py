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


class _NoPart(AttributeError, ValueError):
    """A value that has not a part a call reads of it. It is what the call raised before (an `AttributeError`),
    with one bounded printable line for its text, and a `ValueError` as every other reason of this package."""


class _WrongKind(TypeError, ValueError):
    """A value a call cannot read as the kind it needs (not an iterable, not hashable, no length): what the call
    raised before (a `TypeError`), with one bounded printable line for its text, and a `ValueError`."""


def _part(value: Any, name: str, what: str) -> Any:
    """`value.<name>` as the call read it, or, where `value` has none, the bounded reason in place of the
    `AttributeError` the interpreter raised. Only the read is guarded: a method of a collaborator that the call
    then makes raises what it raises."""
    try:
        return getattr(value, name)
    except AttributeError:
        raise _NoPart(bounded_text(f"{what}: {shown_repr(value)}, which has no `{name}`")) from None


def _each(value: Any, what: str) -> Any:
    """`iter(value)`, or the bounded reason where `value` is no iterable. Only the call of `iter` is guarded."""
    try:
        return iter(value)
    except TypeError:
        raise _WrongKind(
            bounded_text(f"{what}: {shown_repr(value)}, which is not an iterable")
        ) from None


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
    what = "the finding"
    return Finding(
        _part(finding, "id", what), _part(finding, "record", what), _part(finding, "tier", what)
    )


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


def not_waivable(finding: Finding, tier: Tier) -> Refusal:
    """PC-29's refusal of a waiver against a tier that is not waivable: one form for the desk and the step."""
    name = _part(tier, "name", "the tier")
    constraint, subject = (
        _part(finding, "constraint", "the finding"),
        _part(finding, "subject", "the finding"),
    )
    return Refusal(
        RefusalKind.NOT_WAIVABLE,
        found=f"tier {quoted(name)} of the finding is not waivable",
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
        self._ledger = ledger
        self._tiers = tiers
        self._permissions = permissions
        self._action = action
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
        what = "the finding"
        if self._admissibility is not None:
            admitted = _part(self._admissibility, "check", "the admissibility")(self._action)
            if isinstance(admitted, Refusal):
                return admitted
        verdict = _part(self._permissions, "check", "the permissions")(role, self._action)
        if isinstance(verdict, Refusal):
            return verdict
        name = _part(finding, "tier", what)
        try:
            tier = _part(self._tiers, "tier", "the tiers")(name)
        except KeyError:
            if self._route is None:
                raise
            tiers = _each(_part(self._tiers, "tiers", "the tiers"), "the tiers")
            waivable = [_part(t, "name", "a tier") for t in tiers if _part(t, "waivable", "a tier")]
            named = shown_names(waivable, ", ", LISTED) or "none"
            constraint, subject = (
                _part(finding, "constraint", what),
                _part(finding, "subject", what),
            )
            return Refusal(
                RefusalKind.NOT_WAIVABLE,
                found=f"tier {quoted(name)} of the finding, which is no tier the desk reads",
                where=f"constraint {quoted(constraint)} on {quoted(subject)}",
                required=f"a finding at a waivable tier ({named})",
                cause="waiver-unknown-tier",
            )
        if not _part(tier, "waivable", "the tier"):
            return not_waivable(finding, tier)
        constraint, subject = _part(finding, "constraint", what), _part(finding, "subject", what)
        if self._route is not None:
            matched = _part(self._route, "match", "the route")(
                self._action, [name], constraint, subject
            )
            if isinstance(matched, Refusal):
                return matched
        w = Waiver(constraint, subject, justification, by, at, expires)
        _part(self._ledger, "append", "the ledger")(w)
        return w


def apply_waivers(
    findings: list[Finding] | tuple[Finding, ...], ledger: WaiverLedger, tiers: TierSet, *, at: str
) -> tuple[Reported, ...]:
    """Report every finding, marked waived where a waiver in force at `at` names it (latest given wins).

    A filter on the report: findings are returned as given, in order, none dropped or edited.
    """
    out = []
    what = "a finding"
    for f in _each(findings, "the findings"):
        waiver_id = None
        try:
            ftier, tier_of = f.tier, tiers.tier
        except AttributeError:  # read again by `_part`, which raises the reason
            ftier, tier_of = _part(f, "tier", what), _part(tiers, "tier", "the tiers")
        tier = tier_of(ftier)
        try:
            waivable = tier.waivable
        except AttributeError:
            waivable = _part(tier, "waivable", "a tier")
        if waivable:
            query = _part(ledger, "query", "the ledger")
            records = _each(
                query(_part(f, "constraint", what), _part(f, "subject", what)), "the waivers"
            )
            live = [w for w in records if _part(w, "in_force", "a waiver")(at)]
            if live:
                best = max(live, key=lambda w: _moment("at", _part(w, "at", "a waiver")))
                waiver_id = _part(best, "id", "a waiver")
        out.append(Reported(f, waiver_id is not None, waiver_id))
    return tuple(out)
