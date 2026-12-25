"""Every text of the tiers package that echoes a name or a value is shown through `byoo.shown`: whatever name a tier,
an action, an attachment, a parameter, a rule or a record holds, the refusal or message is at most the documented
bound (`TEXT_BOUND` characters in each part), is one printable line (no newline, escape, bidirectional control or
lone surrogate is written raw), and holds the name as the formatter shows it (`shown_name`, or `shown_repr` where a
text was shown with `!r`: escaped, its first 1000 characters and its length when longer). A list of names in a text
lists at most `LISTED` of them and counts the rest.

One parametrized case for each echo site, reached through the real entry points (`Tier`, `TierSet`, `Waiver`,
`WaiverDesk.waive`, and a landing of a waive action through `Step.land`): a tier that is advisory and blocks, a tier
declared twice, a tier not declared, the kind of a value that is no time, a tier that is not waivable, a tier the
desk does not read, a tier no waiver rule of the action is for, a landing whose parameters name no finding, name no
rule, whose justification is missing, whose expiry is malformed or past.

The names at each site: one text holding a newline, an escape, a NUL, a right-to-left override, bidirectional
controls, a C1 control, a line separator, a lone surrogate and an astral character, then 10^6 characters; and an
astral character alone, printable and shown unchanged. Each site is also checked to hand the name to the formatter.
"""

from __future__ import annotations

import functools
import re
import sys
import unicodedata
from datetime import UTC, datetime

import pytest
from support.hostile import HOSTILE_TEXTS, combined

from byoo import shown as formatter
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribution,
    Effect,
    Permissions,
    ProcessOntology,
    Refusal,
    Role,
    RoleKind,
)
from byoo.shown import TEXT_BOUND, shown_name, shown_repr
from byoo.step import InMemoryTrialPort, Request, Step
from byoo.tiers import (
    Finding,
    InMemoryLedger,
    Tier,
    TierSet,
    Waiver,
    WaiverDesk,
    WaiverRoute,
    WaiverRule,
)

NAMES = {
    k: HOSTILE_TEXTS[k]
    for k in (
        "long",
        "newline",
        "esc",
        "astral",
        "rtl",
        "c1",
        "nul",
        "surrogate",
        "bidi",
        "line-separator",
    )
}
# Each site runs one text that holds every hostile part (`combined`) and "astral", which is printable and shown
# unchanged; the full set of hostile texts runs once at the formatter (tests/shown/test_shown_echo_differential.py).
KEPT = {"combined": combined(), "astral": HOSTILE_TEXTS["astral"]}
CLASS_NAMES = {k: v for k, v in NAMES.items() if k not in ("nul", "surrogate")}
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
LISTED = 50
AT = "2026-12-21T12:00:00+00:00"

# A stand-in for the shared spy that tags what the formatter returns, until it is in tests/support/hostile.py.
TAG = "\u2983"


def tagging_spy(monkeypatch, text):
    """From now on each text the formatter escapes that holds the first characters of `text` comes back behind
    `TAG`. The result checks a site's texts, each on its own: one holds the name, and every trace of it in each
    (its first characters raw, as the formatter escapes them, or as `ascii` writes them) is the formatter's tagged
    return (a short id the site built from the name may stand between, as in `th-<text>`)."""
    real, head = formatter._escape, text[:8]
    monkeypatch.setattr(formatter, "_escape", lambda t: TAG + real(t) if head in t else real(t))
    bare = real(head)
    shown = re.compile(re.escape(TAG) + r"[\w-]{0,8}" + re.escape(bare))
    traces = {head, ascii(head)[1:-1]} - {bare}

    def echoed(texts) -> bool:
        texts = list(texts)
        return any(shown.search(t) for t in texts) and all(
            t.count(bare) == len(shown.findall(t)) and not any(x in t for x in traces)
            for t in texts
        )

    return echoed


def printable_line(text: str) -> bool:
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def hold(texts, name, *, shown: bool = True) -> None:
    """Each text is at most the bound and one printable line; unless `shown` is off, one of them holds the name
    as the formatter shows it."""
    texts = list(texts)
    assert texts
    for t in texts:
        assert isinstance(t, str)
        assert len(t) <= TEXT_BOUND, len(t)
        assert printable_line(t), repr(t[:80])
    if shown:
        forms = (shown_name(name), shown_repr(name))
        assert any(form in t for t in texts for form in forms), [t[:200] for t in texts]


def caught(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 (the test reads what was raised)
        return err


def parts(got) -> list[str]:
    """The texts of a refusal, or the message of an exception (a `KeyError`'s is its argument)."""
    if isinstance(got, Refusal):
        return [got.found, got.where, got.required, *([got.cause] if got.cause else [])]
    assert isinstance(got, Exception), repr(got)[:200]
    return [str(got.args[0]) if isinstance(got, KeyError) and got.args else str(got)]


class RaisingRepr:
    """A name that is no text, whose `repr` and `str` raise."""

    def __repr__(self):
        raise RuntimeError("a hostile __repr__ ran")

    __str__ = __repr__


def tier(name, *, waivable=True):
    return Tier(name, blocks=True, waivable=waivable, advisory=False)


# ---- the tier set -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_an_advisory_tier_that_blocks_is_shown_as_one_bounded_printable_line(name):
    err = caught(Tier, name, blocks=True, waivable=False, advisory=True)
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), name)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_tier_declared_twice_is_shown_as_one_bounded_printable_line(name):
    err = caught(TierSet, (tier(name), tier(name)))
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), name)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_tier_that_is_not_declared_is_shown_as_one_bounded_printable_line(name):
    tiers = TierSet((tier("a"), tier("b")))
    err = caught(tiers.tier, name)
    assert isinstance(err, KeyError), repr(err)[:200]
    hold(parts(err), name)
    assert "'a'" in parts(err)[0] and "'b'" in parts(err)[0]


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_declared_tier_with_a_hostile_name_is_listed_as_one_bounded_printable_line(name):
    err = caught(TierSet((tier(name), tier("b"))).tier, "x")
    assert isinstance(err, KeyError), repr(err)[:200]
    hold(parts(err), name)


def test_the_tiers_a_message_lists_are_at_most_as_many_as_a_text_lists_and_counted():
    tiers = TierSet(tuple(tier(f"t{i:03d}") for i in range(200)))
    err = caught(tiers.tier, "x")
    assert isinstance(err, KeyError), repr(err)[:200]
    text = parts(err)[0]
    hold([text], "t000")
    assert "'t049'" in text and "'t050'" not in text, text[:300]
    assert f"and {200 - LISTED} more" in text, text[-120:]


@pytest.mark.parametrize("kind", [RaisingRepr(), 5, None, ("a", "b")])
def test_a_tier_name_that_is_no_text_is_shown_without_running_its_repr(kind):
    for err in (
        caught(Tier, kind, blocks=True, waivable=False, advisory=True),
        caught(TierSet, (tier(kind), tier(kind))),
    ):
        assert isinstance(err, ValueError), repr(err)[:200]
        hold(parts(err), kind, shown=False)


# ---- the kind of a value that is no time -------------------------------------------------------------------


@pytest.mark.parametrize("label", CLASS_NAMES)
def test_the_kind_of_a_value_that_is_no_time_is_one_bounded_printable_escaped_line(label):
    value = type(CLASS_NAMES[label], (), {})()
    shown = CLASS_NAMES[label]
    shown = shown if len(shown) <= 80 else shown[:80]
    err = caught(Waiver, "c", "s", "j", "by", value)
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), shown)


# ---- the desk ---------------------------------------------------------------------------------------------

ONTOLOGY = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON),),
    actions=(
        Action(
            "waive",
            Effect.PROCESS_RECORD,
            attachments=(Attachment("j", Attribution.REQUIRED, lands=True),),
        ),
    ),
    admissibility=(AdmissibilityEntry("waive"),),
)


def desk(tiers, *, route=None, action="waive"):
    return WaiverDesk(
        InMemoryLedger(), TierSet(tuple(tiers)), Permissions(ONTOLOGY), action, route=route
    )


def route_of(tiers, rules=()):
    return WaiverRoute(TierSet(tuple(tiers)), tuple(rules), {})


@pytest.mark.parametrize("field", ["tier", "constraint", "subject"])
@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_tier_that_is_not_waivable_is_shown_as_one_bounded_printable_line(field, name):
    fields = {"constraint": "c", "subject": "s", "tier": "hard"}
    fields[field] = name
    tiers = [tier(fields["tier"], waivable=False)]
    got = desk(tiers).waive("keeper", Finding(**fields), "why", "Kim", AT)
    assert isinstance(got, Refusal), repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("field", ["tier", "constraint", "subject"])
@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_tier_the_desk_does_not_read_is_shown_as_one_bounded_printable_line(field, name):
    fields = {"constraint": "c", "subject": "s", "tier": "unread"}
    fields[field] = name
    got = desk([tier("soft")], route=route_of([tier("soft")])).waive(
        "keeper", Finding(**fields), "why", "Kim", AT
    )
    assert isinstance(got, Refusal) and got.cause == "waiver-unknown-tier", repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_the_waivable_tiers_the_desk_names_are_shown_as_one_bounded_printable_line(name):
    tiers = [tier(name), tier("soft")]
    got = desk(tiers, route=route_of(tiers)).waive(
        "keeper", Finding("c", "s", "unread"), "why", "Kim", AT
    )
    assert isinstance(got, Refusal) and got.cause == "waiver-unknown-tier", repr(got)[:200]
    hold(parts(got), name)


def test_the_waivable_tiers_the_desk_names_are_at_most_as_many_as_a_text_lists_and_counted():
    tiers = [tier(f"t{i:03d}") for i in range(200)]
    got = desk(tiers, route=route_of(tiers)).waive(
        "keeper", Finding("c", "s", "unread"), "why", "Kim", AT
    )
    assert isinstance(got, Refusal) and got.cause == "waiver-unknown-tier", repr(got)[:200]
    hold(parts(got), "t000")
    assert "`t049`" in got.required and "`t050`" not in got.required, got.required[:300]
    assert f"and {200 - LISTED} more" in got.required, got.required[-120:]


def rule_for(action, tier_name="a", **over):
    return WaiverRule(tier_name, action, over.pop("justification", "j"), None, "rule", "record")


@pytest.mark.parametrize("field", ["tier", "action"])
@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_tier_no_waiver_rule_of_the_action_is_for_is_shown_as_one_bounded_printable_line(
    field, name
):
    tier_name = name if field == "tier" else "b"
    tiers = [tier("a"), tier(tier_name)]
    rules = [rule_for("waive", "a"), rule_for(name if field == "action" else "other", tier_name)]
    got = desk(tiers, route=route_of(tiers, rules)).waive(
        "keeper", Finding("c", "s", tier_name), "why", "Kim", AT
    )
    assert isinstance(got, Refusal) and got.cause == "waiver-other-tier", repr(got)[:200]
    hold(parts(got), name)


def test_a_desk_of_another_action_names_the_action_as_one_bounded_printable_line():
    for name in NAMES.values():
        tiers = [tier("a"), tier("b")]
        rules = [rule_for(name, "a"), rule_for("other", "b")]
        got = desk(tiers, route=route_of(tiers, rules), action=name).waive(
            "keeper", Finding("c", "s", "b"), "why", "Kim", AT
        )
        assert isinstance(got, Refusal) and got.cause == "waiver-other-tier", repr(got)[:200]
        hold(parts(got), name)


def test_the_actions_of_a_tier_a_text_names_are_at_most_as_many_as_a_text_lists_and_counted():
    tiers = [tier("a"), tier("b")]
    rules = [rule_for("waive", "a")] + [rule_for(f"w{i:03d}", "b") for i in range(200)]
    got = desk(tiers, route=route_of(tiers, rules)).waive(
        "keeper", Finding("c", "s", "b"), "why", "Kim", AT
    )
    assert isinstance(got, Refusal) and got.cause == "waiver-other-tier", repr(got)[:200]
    hold(parts(got), "w000")
    assert "`w049`" in got.required and "`w050`" not in got.required, got.required[:300]
    assert f"and {200 - LISTED} more" in got.required, got.required[-120:]


# ---- the step's landing of a waive action ---------------------------------------------------------------

T0 = datetime(2026, 12, 21, 12, 0, 0, tzinfo=UTC)


def clock():
    return T0


def landing(
    *,
    action="waive",
    rule_name="rule",
    record_name="record",
    justification="j",
    expiry=None,
    params=None,
    attachments=None,
    rule_tiers=None,
):
    """A step over a pairing with one waive action and one waiver rule, and the landing of a request to it."""
    attached = [Attachment(justification, Attribution.REQUIRED, lands=True)]
    if expiry is not None:
        attached.append(Attachment(expiry, Attribution.OPTIONAL, lands=True))
    onto = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        actions=(Action(action, Effect.PROCESS_RECORD, attachments=tuple(attached)),),
        admissibility=(AdmissibilityEntry(action),),
    )
    rule = WaiverRule("T", action, justification, expiry, rule_name, record_name)
    route = WaiverRoute(
        TierSet((tier("T"),)), (rule,), {"r1": "T"} if rule_tiers is None else rule_tiers
    )
    step = Step(onto, InMemoryTrialPort(records={}), {}, clock=clock, waivers=route)
    request = Request(
        action,
        "Kim",
        "keeper",
        {justification: "because"} if attachments is None else attachments,
        {rule_name: "r1", record_name: "rec"} if params is None else params,
    )
    return step.land(request)


def test_the_landing_helper_lands_a_well_formed_waiver():
    assert not isinstance(landing(), Refusal)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_the_action_of_a_waiver_that_names_no_finding_is_shown_as_one_bounded_printable_line(name):
    got = landing(action=name, params={})
    assert isinstance(got, Refusal) and got.cause == "waiver-names-no-finding", repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("which", ["rule_name", "record_name"])
@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_the_parameters_of_a_waiver_that_names_no_finding_are_shown_as_one_bounded_line(
    which, name
):
    got = landing(params={}, **{which: name})
    assert isinstance(got, Refusal) and got.cause == "waiver-names-no-finding", repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_the_action_of_a_waiver_that_is_justified_by_nothing_is_one_bounded_printable_line(name):
    got = landing(action=name, attachments={})
    assert isinstance(got, Refusal), repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_justification_that_is_missing_is_shown_as_one_bounded_printable_line(name):
    got = landing(justification=name, attachments={name: " "})
    assert isinstance(got, Refusal) and got.cause == "waiver-unjustified", repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_an_expiry_that_is_malformed_is_shown_as_one_bounded_printable_line(name):
    got = landing(expiry=name, attachments={"j": "because", name: "never"})
    assert isinstance(got, Refusal) and got.cause == "waiver-expiry-malformed", repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_an_expiry_that_is_past_is_shown_as_one_bounded_printable_line(name):
    got = landing(expiry=name, attachments={"j": "because", name: "2000-01-01T00:00:00+00:00"})
    assert isinstance(got, Refusal) and got.cause == "waiver-expired", repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("label", CLASS_NAMES)
def test_the_kind_of_an_expiry_that_is_no_time_is_one_bounded_printable_escaped_line(label):
    value = type(CLASS_NAMES[label], (), {})()
    got = landing(expiry="ex", attachments={"j": "because", "ex": value})
    assert isinstance(got, Refusal), repr(got)[:200]
    shown = CLASS_NAMES[label]
    hold(parts(got), shown if len(shown) <= 80 else shown[:80])


# ---- each site hands the name to the formatter

ROUTED = KEPT["combined"]
_HERE = sys.modules[__name__]
ROUTES = {
    "an advisory tier that blocks": test_an_advisory_tier_that_blocks_is_shown_as_one_bounded_printable_line,
    "a tier declared twice": test_a_tier_declared_twice_is_shown_as_one_bounded_printable_line,
    "a tier not declared": test_a_tier_that_is_not_declared_is_shown_as_one_bounded_printable_line,
    "a declared tier, listed": test_a_declared_tier_with_a_hostile_name_is_listed_as_one_bounded_printable_line,
    **{
        f"not waivable, the {f}": functools.partial(
            test_a_tier_that_is_not_waivable_is_shown_as_one_bounded_printable_line, f
        )
        for f in ("tier", "constraint", "subject")
    },
    **{
        f"a tier the desk does not read, the {f}": functools.partial(
            test_a_tier_the_desk_does_not_read_is_shown_as_one_bounded_printable_line, f
        )
        for f in ("tier", "constraint", "subject")
    },
    "the waivable tiers": test_the_waivable_tiers_the_desk_names_are_shown_as_one_bounded_printable_line,
    **{
        f"no waiver rule, the {f}": functools.partial(
            test_a_tier_no_waiver_rule_of_the_action_is_for_is_shown_as_one_bounded_printable_line,
            f,
        )
        for f in ("tier", "action")
    },
    "names no finding, the action": (
        test_the_action_of_a_waiver_that_names_no_finding_is_shown_as_one_bounded_printable_line
    ),
    **{
        f"names no finding, the {w}": functools.partial(
            test_the_parameters_of_a_waiver_that_names_no_finding_are_shown_as_one_bounded_line, w
        )
        for w in ("rule_name", "record_name")
    },
    "justified by nothing": (
        test_the_action_of_a_waiver_that_is_justified_by_nothing_is_one_bounded_printable_line
    ),
    "a justification missing": test_a_justification_that_is_missing_is_shown_as_one_bounded_printable_line,
    "an expiry malformed": test_an_expiry_that_is_malformed_is_shown_as_one_bounded_printable_line,
    "an expiry past": test_an_expiry_that_is_past_is_shown_as_one_bounded_printable_line,
}


@pytest.mark.parametrize("label", ROUTES)
def test_each_site_hands_the_name_to_the_formatter(label, monkeypatch):
    """The site's own case, its texts kept in place of their check (`hold`, which shows the name itself): one of them
    holds the name as the formatter returned it, so a site that writes it by code of its own fails here."""
    held = []
    monkeypatch.setattr(_HERE, "hold", lambda texts, name, **k: held.append(list(texts)))
    echoed = tagging_spy(monkeypatch, ROUTED)
    ROUTES[label](name=ROUTED)
    assert held and echoed(held[-1]), label


# ---- an exception message that lists names is cut at the bound of a text -----------------------------------


def test_the_tiers_a_message_lists_stay_within_the_bound_of_a_text_whatever_the_names():
    tiers = TierSet(tuple(tier(f"t{i:02d}" + "x" * 2000) for i in range(60)))
    err = caught(tiers.tier, "x")
    assert isinstance(err, KeyError), repr(err)[:200]
    assert len(str(err)) <= TEXT_BOUND, len(str(err))
    assert printable_line(str(err))
    assert "'t00" in str(err)


def test_the_message_of_a_tier_not_declared_is_unchanged_for_short_names():
    err = caught(TierSet((tier("a"), tier("b"))).tier, "x")
    assert err.args == ("tier 'x' is not declared (declared: ['a', 'b'])",)


# ---- the landing's time in a refusal, and the order of the actions it lists ---------------------------------


def expired_check(at):
    rule = WaiverRule("T", "waive", "j", "ex", "rule", "record")
    route = WaiverRoute(TierSet((tier("T"),)), (rule,), {"r1": "T"})
    return route.check(
        "waive",
        {"rule": "r1", "record": "rec"},
        {"j": "because", "ex": "2000-01-01T00:00:00+00:00"},
        "Kim",
        [],
        at,
    )


def test_the_time_of_a_landing_is_shown_as_one_bounded_printable_line():
    at = "2026-12-21T12:00:00." + "0" * 10**5 + "+00:00"
    got = expired_check(at)
    assert isinstance(got, Refusal) and got.cause == "waiver-expired", repr(got)[:200]
    hold(parts(got), at)


def test_the_time_of_a_landing_is_unchanged_for_an_ordinary_time():
    got = expired_check(AT)
    assert isinstance(got, Refusal) and got.cause == "waiver-expired", repr(got)[:200]
    assert got.found.endswith(f"at or before the landing's time {AT}"), got.found


def test_the_actions_of_a_tier_are_listed_in_the_order_of_their_texts_as_before():
    tiers = [tier("a"), tier("b")]
    rules = [
        rule_for("waive", "a"),
        rule_for("zeta", "b"),
        rule_for(None, "b"),
        rule_for("Alpha", "b"),
    ]
    got = route_of(tiers, rules).match("waive", ["b"], "c", "s", rules[:1])
    assert isinstance(got, Refusal) and got.cause == "waiver-other-tier", repr(got)[:200]
    assert got.required.endswith("(`Alpha`, `None`, `zeta`)"), got.required
