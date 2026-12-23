"""The step route of a waiver (PC-29, MX-6): a waiver lands as a landing of its rule's action.

`WaiverRoute` holds what the step needs to judge such a landing and what a reader needs to read the waivers
back: the waiver rules, the tiers (the process side's, keyed by the domain's names through the name map's tier
part, PC-35) and each domain rule's own tier (DC-9). Before a landing of a waive action, the step asks
`check`: the parameters must name a finding (a rule and a record), the tier of that finding must be waivable,
the justification must be given and an expiry, where given, must be a time after the landing's. The tier is
that of the finding of the rule on the record in the state the landing is made on, as the judge reports it,
or, where no such finding stands, the rule's own tier. A landed waive action is the waiver: `ledger` reads
the waivers from the trajectory and the process records alone, and `marked` marks the findings the waivers
in force excuse (`apply_waivers`). Nothing here reads a clock or names a pairing.

Which rule a landing is under. The rule is one of the landed action's rules whose own parameters name the
finding, and whose tier equals the tier read for it (every tier read, where the judge reports several); a
finding at a waivable tier that no such rule is for is refused as not waivable, naming that tier's waive
action. Two rules at the same tier are refused at assembly (RR-85: one rule per waivable tier, PC-29), so
no assembled tool holds them; a route built directly from such a declaration would take the first declared
(`match`), a case no assembled pairing reaches.

Limits, stated:

- The read-back does not know the tier read at landing (only the parameters are kept). With two rules on
  one action, a declaration RR-85 accepts makes every rule's justification required, so all of them land on
  every landing; the read-back then takes the rule for the rule's own tier, so a finding graded to another
  rule's tier, landed under that rule, reads back the justification of its own tier's rule, not of the rule
  it landed under. The filter on which justification landed only matters for a declaration RR-85 refuses.

The waiver desk goes through the same match (`match`): a desk given a route (`WaiverDesk(..., route=...)`, as
the assembled tool builds it) appends a waiver through its action only at a tier whose rule names that action,
and refuses any other tier with the step's own refusal, so the desk and the step agree for pairings with any
number of waive actions (WP6b-A6b). A desk given no route knows no rules, as before.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from byoo.process.refusal import Refusal, RefusalKind
from byoo.shown import LISTED, bounded_text, quoted, shown_name, shown_names, shown_repr
from byoo.tiers.ledger import WaiverLedger
from byoo.tiers.memory import InMemoryLedger
from byoo.tiers.tierset import Tier, TierSet
from byoo.tiers.waiver import (
    Finding,
    Reported,
    Waiver,
    WaiverRule,
    _each,
    _moment,
    _part,
    _shown,
    _WrongKind,
    apply_waivers,
    not_waivable,
    waiver_finding,
)


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _dict(value: Any, what: str) -> dict:
    """`dict(value)` as the route read the maps, or the bounded reason where `dict` cannot read it (not a mapping or
    an iterable of pairs, or a key that cannot be held)."""
    try:
        return dict(value)
    except TypeError:
        raise _WrongKind(
            bounded_text(f"{what}: {shown_repr(value)}, which is not a mapping of names")
        ) from None


def _renamed(names: dict, t: Any) -> Tier:
    """The tier `t` under the domain's name for it."""
    what = "a tier"
    name = _part(t, "name", what)
    try:
        return Tier(
            names.get(name, name),
            _part(t, "blocks", what),
            _part(t, "waivable", what),
            _part(t, "advisory", what),
        )
    except TypeError:
        raise _WrongKind(
            bounded_text(f"the name of a tier: {shown_repr(name)}, which cannot be held")
        ) from None


def _asked(held: Any, name: Any, what: str) -> Any:
    """What `held` has under `name` (none for an unsaid name), read with its `get`."""
    return _part(held, "get", what)(name) if name else None


class WaiverRoute:
    """The waiver rules of a pairing, with the tiers and the domain rules' tiers they are read against.

    `tiers` is the process side's tier set; `rules` the waiver rules (each naming its action, attachments and
    parameter names); `rule_tiers` maps each domain rule id to its own tier, in the domain's names; `tier_map`
    is the tier part of the pairing's name map, a process tier name to the domain's (identity where absent).
    """

    def __init__(
        self,
        tiers: TierSet,
        rules: Iterable[WaiverRule],
        rule_tiers: Mapping[str, str],
        tier_map: Mapping[str, str] | None = None,
    ):
        names = _dict(tier_map or {}, "the tier map")
        self._names = names
        self.tiers = tiers
        self.rules = tuple(_each(rules, "the rules"))
        self.rule_tiers = _dict(rule_tiers, "the rule tiers")
        self.domain_tiers = TierSet(
            tuple(
                _renamed(names, t) for t in _each(_part(tiers, "tiers", "the tiers"), "the tiers")
            )
        )

    def rules_for(self, action: str) -> tuple[WaiverRule, ...]:
        """The waiver rules whose waive action is `action`."""
        try:
            return tuple(r for r in self.rules if r.action == action)
        except AttributeError:  # read again by `_part`, which names the rule that has no action
            return tuple(r for r in self.rules if _part(r, "action", "a rule") == action)

    def tier_of(self, rule: WaiverRule) -> str:
        """The tier a rule is for, in the domain's names (through the name map's tier part)."""
        tier = _part(rule, "tier", "the rule")
        try:
            return self._names.get(tier, tier)
        except TypeError:
            raise _WrongKind(
                bounded_text(f"the tier of the rule: {shown_repr(tier)}, which cannot be held")
            ) from None

    def _all_named(
        self, rules: Sequence[WaiverRule], params: Mapping[str, Any]
    ) -> list[tuple[WaiverRule, str, str]]:
        out = []
        for r in rules:
            c = _asked(params, _part(r, "constraint", "a rule"), "the parameters")
            s = _asked(params, _part(r, "record", "a rule"), "the parameters")
            if _text(c) and _text(s):
                out.append((r, c, s))
        return out

    def _named(
        self, rules: Sequence[WaiverRule], params: Mapping[str, Any]
    ) -> tuple[WaiverRule, str, str] | None:
        got = self._all_named(rules, params)
        return got[0] if got else None

    def match(
        self,
        action: str,
        tiers: Iterable[str],
        constraint: str,
        subject: str,
        rules: Sequence[WaiverRule] | None = None,
    ) -> tuple[WaiverRule, ...] | Refusal:
        """The rule of `action` for each tier read for a finding (`tiers`, in the domain's names), or the
        refusal of a tier no rule of `action` is for (PC-29): such a tier is not waivable through `action`. The
        step and the waiver desk both ask it, so the two routes match a rule to a tier alike. `rules` narrows
        the rules of `action` to those whose parameters name the finding (the step's case); by default every
        rule of `action` is a candidate (the desk's). An assembled pairing has one rule per tier (a second
        is refused by RR-85), so the rule found is that one; the first is taken only on a route built from a
        declaration assembly refuses."""
        mine = self.rules_for(action) if rules is None else tuple(_each(rules, "the rules"))
        chosen: list[WaiverRule] = []
        asked = _each(tiers, "the tiers read")
        try:
            read = dict.fromkeys(asked)
        except TypeError:
            raise _WrongKind(bounded_text("the tiers read: a name that cannot be held")) from None
        for name in read:
            found = [r for r in mine if self.tier_of(r) == name]
            if not found:
                others = sorted(
                    {
                        shown_name(_part(r, "action", "a rule"))
                        for r in self.rules
                        if self.tier_of(r) == name
                    }
                )
                return Refusal(
                    RefusalKind.NOT_WAIVABLE,
                    found=f"tier {quoted(name)} of the finding, which no waiver rule of {quoted(action)} is for",
                    where=f"constraint {quoted(constraint)} on {quoted(subject)}",
                    required="a landing of the waive action of tier "
                    + f"{quoted(name)} ({shown_names(others, ', ', LISTED) or 'none declared'})",
                    cause="waiver-other-tier",
                )
            chosen.append(found[0])
        return tuple(chosen)

    def check(
        self,
        action: str,
        params: Mapping[str, Any],
        attachments: Mapping[str, Any],
        actor: str | None,
        findings: Iterable[Any],
        at: str,
    ) -> Refusal | None:
        """The refusal of a landing of `action` as a waiver, or None when it may land (or is no waive action).

        `findings` are the judge's findings of the state the landing is made on; `at` is the landing's time.
        """
        rules = self.rules_for(action)
        if not rules:
            return None
        where = f"action {quoted(action)}"
        named = self._named(rules, params)
        if named is None:
            what = "the parameters"
            rc, rr = _part(rules[0], "constraint", "a rule"), _part(rules[0], "record", "a rule")
            return Refusal(
                RefusalKind.DECLARATION_UNMET,
                found=(
                    f"a waiver whose parameters name no finding ({quoted(rc)}: "
                    f"{_shown(_part(params, 'get', what)(rc))}, {quoted(rr)}: {_shown(_part(params, 'get', what)(rr))})"
                ),
                where=where,
                required=f"the parameters {quoted(rc)} (the rule) and {quoted(rr)} (the record)",
                cause="waiver-names-no-finding",
            )
        _, constraint, subject = named
        where = f"{where}: rule `{shown_name(constraint)}` on `{shown_name(subject)}`"
        held = list(_each(findings, "the findings"))
        try:
            found = [f.tier for f in held if f.id == constraint and f.record == subject]
        except AttributeError:  # read again by `_part`, which names the finding that lacks a part
            found = [
                _part(f, "tier", "a finding")
                for f in held
                if _part(f, "id", "a finding") == constraint
                and _part(f, "record", "a finding") == subject
            ]
        if not found:
            own = self.rule_tiers.get(constraint)
            if own is None:
                return Refusal(
                    RefusalKind.DECLARATION_UNMET,
                    found=(
                        f"rule `{shown_name(constraint)}`, which the domain does not declare and which has no "
                        f"finding on `{shown_name(subject)}`"
                    ),
                    where=where,
                    required="a rule of the domain, or a finding standing on the record",
                    cause="waiver-names-no-rule",
                )
            found = [own]
        try:
            distinct = dict.fromkeys(found)
        except TypeError:
            raise _WrongKind(
                bounded_text("the tier of a finding: a name that cannot be held")
            ) from None
        for name in distinct:
            tier = self.domain_tiers.tier(name)
            if not tier.waivable:
                return not_waivable(Finding(constraint, subject, name), tier)
        # the rule the waiver lands under is the one of this action for the tier read (PC-29): a waivable
        # tier whose rule names another action is not waivable through this one
        mine = [r for r, c, s in self._all_named(rules, params) if (c, s) == (constraint, subject)]
        chosen = self.match(action, found, constraint, subject, mine)
        if isinstance(chosen, Refusal):
            return chosen
        rule = chosen[0]
        if not actor:
            return Refusal(
                RefusalKind.ACTOR_MISSING,
                found="a waiver landed with no acting identity",
                where=where,
                required="the person who gives the waiver, named",
                cause="waiver",
            )
        what = "a rule"
        justification = _part(rule, "justification", what)
        if justification and not _text(_asked(attachments, justification, "the attachments")):
            return Refusal(
                RefusalKind.DECLARATION_UNMET,
                found=f"justification {quoted(justification)} missing or empty",
                where=where,
                required=f"a justification in {quoted(justification)}, stated by a person",
                cause="waiver-unjustified",
                detail=justification,
            )
        key = _part(rule, "expiry", what)
        expiry = _asked(attachments, key, "the attachments")
        if expiry is not None:
            try:
                ends = _moment("expires", expiry)
            except ValueError:
                return Refusal(
                    RefusalKind.DECLARATION_UNMET,
                    found=f"expiry {quoted(key)} {_shown(expiry)}, which is not an ISO 8601 time with a UTC offset",
                    where=where,
                    required="an expiry given as an ISO 8601 time with a UTC offset",
                    cause="waiver-expiry-malformed",
                    detail=key,
                )
            if ends <= _moment("at", at):
                return Refusal(
                    RefusalKind.DECLARATION_UNMET,
                    found=f"expiry {quoted(key)} {_shown(expiry)}, at or before the landing's time {shown_name(at)}",
                    where=where,
                    required="an expiry after the landing's time",
                    cause="waiver-expired",
                    detail=key,
                )
        return None

    def ledger(self, trajectory: Sequence[Any], process_records: Sequence[Any]) -> WaiverLedger:
        """The waivers landed, read from the trajectory and the process records alone (MX-9, SN-15).

        Each trajectory entry owns the next process records, as many as the attachments it lists, in order.
        A landing of a waive action whose parameters name a finding and whose records carry its justification
        is a waiver: its actor is the person and its landing time the time. Where several rules of the action
        fit, the rule is the one whose justification landed, and among those the first for the rule's own tier
        (the tier read at landing is not kept: see the limits above). Records that do not make a well-formed
        waiver are not one."""
        out = InMemoryLedger()
        held = list(_each(process_records, "the process records"))
        i = 0
        here, rec = "an entry of the trajectory", "a process record"
        for entry in _each(trajectory, "the trajectory"):
            attachments = _part(entry, "attachments", here)
            try:
                count = len(attachments)
            except TypeError:
                raise _WrongKind(
                    bounded_text(
                        f"the attachments of {here}: {shown_repr(attachments)}, which has no length"
                    )
                ) from None
            mine = held[i : i + count]
            i += count
            action = _part(entry, "action", here)
            try:
                contents = {
                    _part(r, "name", rec): _part(r, "content", rec)
                    for r in mine
                    if _part(r, "action", rec) == action
                }
            except TypeError:
                raise _WrongKind(
                    bounded_text("the name of a process record: a name that cannot be held")
                ) from None
            named = self._all_named(self.rules_for(action), _part(entry, "parameters", here))
            # the rule whose justification landed; among several, the one for the rule's own tier
            named = [
                n for n in named if _part(n[0], "justification", "a rule") in contents
            ] or named
            if not named:
                continue
            own = [n for n in named if self.tier_of(n[0]) == self.rule_tiers.get(n[1])]
            rule, constraint, subject = (own or named)[0]
            key = _part(rule, "justification", "a rule")
            justification = contents.get(key) if key else None
            key = _part(rule, "expiry", "a rule")
            expiry = contents.get(key) if key else None
            actor, at = _part(entry, "actor", here), _part(entry, "at", here)
            try:
                w = Waiver(constraint, subject, justification, actor, at, expiry)
            except (TypeError, ValueError):
                continue
            out.append(w)
        return out

    def marked(
        self, findings: Iterable[Any], ledger: WaiverLedger, *, at: str
    ) -> tuple[Reported, ...]:
        """The judge's findings as reported at `at`, each marked waived where a waiver in force names it (by
        rule id and record), its tier kept and read through the name map."""
        return apply_waivers(
            [waiver_finding(f) for f in _each(findings, "the findings")],
            ledger,
            self.domain_tiers,
            at=at,
        )
