"""The `Refused` of the records package holds what a `Refusal` holds, bounded the same way: its found, where,
required and cause are plain texts of at most `TEXT_BOUND` characters on one printable line, its detail is bounded
as a refusal's is, and the whole is within `REFUSAL_BYTES`, so that a refusal survives the round trip through the
record's `Refused` unchanged (`Refused.of(r).refusal == r`), hostile texts and texts already at the bound included.

SN-22 (the record-name half): an unknown record name that holds a newline, an escape, a NUL, bidirectional controls
and a lone surrogate appears in the refusal of a write of an unknown record type as one printable escaped line.
The listing of the kinds the store accepts is capped, so a registry of 10^5 kinds, a set of 10^5 statuses or a
history of 10^5 heads does not make a text grow.
"""

from __future__ import annotations

import pytest
from support import sizes
from support.hostile import bypassed, combined, formatter_spy, shown_through_formatter

from byoo.process import Refusal, RefusalKind
from byoo.records import (
    Declaration,
    ForkError,
    KindRegistry,
    KindSpec,
    Record,
    Refused,
    StoreError,
    to_turtle,
)
from byoo.records.history import Fork
from byoo.records.kinds import TEXT, build
from byoo.records.reconcile import fork_finding
from byoo.records.store import RecordStore
from byoo.shown import ENTRIES, LISTED, TEXT_BOUND, shown_repr

from .test_bounded_texts import (
    AT,
    SITE,
    caught,
    change,
    hold,
    parts,
    printable_line,
)

KIND = RefusalKind.NOT_ADMISSIBLE
HOSTILE = "a\nb\x1bc\x00d\u202ee\u2066f\ud800g\x85h\u2028i"
AT_BOUND = "x" * TEXT_BOUND
ASTRAL_BOUND = (
    "\U0001f600" * TEXT_BOUND
)  # four UTF-8 bytes each: four of these use the whole budget


def same(refused: Refused, refusal: Refusal) -> None:
    assert (refused.kind, refused.found, refused.where, refused.required) == (
        refusal.kind,
        refusal.found,
        refusal.where,
        refusal.required,
    )
    assert (refused.cause, refused.detail) == (refusal.cause, refusal.detail)


ROUND_TRIP = {
    "plain": Refusal(KIND, "f", "w", "r", "c", {"subject": "s"}),
    "hostile": Refusal(KIND, HOSTILE, HOSTILE, HOSTILE, HOSTILE, {HOSTILE: [HOSTILE, 1]}),
    "long": Refusal(
        KIND,
        "n" * sizes.FAR_OVER_TEXT,
        "n" * sizes.FAR_OVER_TEXT,
        "n" * sizes.FAR_OVER_TEXT,
        "n" * sizes.FAR_OVER_TEXT,
        {"k": "n" * sizes.FAR_OVER_TEXT},
    ),
    "at the bound": Refusal(KIND, AT_BOUND, AT_BOUND, AT_BOUND, AT_BOUND, None),
    "one over": Refusal(KIND, AT_BOUND + "y", "w", "r", None, None),
    "the budget": Refusal(
        KIND, ASTRAL_BOUND, ASTRAL_BOUND, ASTRAL_BOUND, ASTRAL_BOUND, [HOSTILE] * 5000
    ),
    "a big detail": Refusal(KIND, "f", "w", "r", None, {str(i): [i] * 5 for i in range(5000)}),
}


@pytest.mark.parametrize("refusal", ROUND_TRIP.values(), ids=ROUND_TRIP)
def test_a_refusal_survives_the_round_trip_through_the_records_refused_unchanged(refusal):
    refused = Refused.of(refusal)
    assert refused.refusal == refusal
    same(refused, refusal)


@pytest.mark.parametrize("refusal", ROUND_TRIP.values(), ids=ROUND_TRIP)
def test_a_refused_built_from_the_parts_of_a_refusal_holds_what_the_refusal_holds(refusal):
    """The parts as a caller gives them (not yet bounded) come out as the `Refusal`'s own: the Refused's
    attributes and the refusal it makes are the same."""
    refused = Refused(
        refusal.found, refusal.where, refusal.required, KIND, refusal.cause, refusal.detail
    )
    assert refused.refusal == refusal
    same(refused, refusal)


@pytest.mark.parametrize("key", ["plain", "hostile", "long", "the budget"])
def test_a_refused_given_unbounded_texts_holds_them_bounded_and_on_one_line(key):
    text = {
        "plain": "f",
        "hostile": HOSTILE,
        "long": "n" * sizes.FAR_OVER_TEXT,
        "the budget": ASTRAL_BOUND * 2,
    }[key]
    refused = Refused(text, text, text, KIND, text, {"d": text})
    refusal = Refusal(KIND, text, text, text, text, {"d": text})
    same(refused, refusal)
    hold(
        [refused.found, refused.where, refused.required, refused.cause, str(refused)],
        "",
        shown=False,
    )
    assert refused.refusal == refusal


def test_a_refused_without_a_kind_is_bounded_the_same_and_has_no_refusal():
    refused = Refused(HOSTILE, "n" * sizes.FAR_OVER_TEXT, "r")
    hold([refused.found, refused.where, refused.required, str(refused)], "", shown=False)
    assert refused.refusal is None
    assert refused.cause is None and refused.detail is None


def test_a_refused_within_the_bound_is_left_as_it_is():
    refused = Refused("f", "w", "r", KIND, "c", {"k": ["v"]})
    assert (refused.found, refused.where, refused.required, refused.cause) == ("f", "w", "r", "c")
    assert refused.detail == {"k": ["v"]}
    assert str(refused) == "found: f; where: w; required: r"
    atb = Refused(AT_BOUND, "w", "r")
    assert atb.found == AT_BOUND


# ---- SN-22, the record-name half, through the real entry point: a write of an unknown record type


def test_sn_22_an_unknown_record_name_with_controls_is_one_printable_escaped_line(make_store):
    """SN-22: an unknown record name holding a newline, ESC, NUL, bidi controls and a lone surrogate appears in
    the refusal (and in its exception text) as one printable escaped line."""
    name = "rec\nord\x1b[31m\x00\u202e\u2066\ud800"
    store = make_store()
    err = caught(store.append, name, note="x")
    assert isinstance(err, Refused)
    texts = [err.found, err.where, err.required, str(err)]
    for t in texts:
        assert printable_line(t) and len(t) <= TEXT_BOUND, repr(t[:80])
    assert "rec\\nord\\x1b[31m\\x00\\u202e\\u2066\\ud800" in err.found
    assert not store.directory.exists() or not list(store.directory.glob("*"))
    written = caught(
        to_turtle, Record(name, {"at": AT})
    )  # the writer's own message, when a record gets so far
    assert isinstance(written, StoreError)
    assert printable_line(str(written)) and len(str(written)) <= TEXT_BOUND
    assert "rec\\nord\\x1b[31m\\x00\\u202e\\u2066\\ud800" in str(written)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_sn_22_an_unknown_record_name_through_the_stores_append_is_bounded_and_printable(
    make_store, name
):
    """SN-22, through the store's own write: the combined hostile name (every hostile name runs once at the
    formatter itself) and the astral one."""
    err = caught(make_store().append, name, note="x")
    assert isinstance(err, Refused)
    hold(parts(err), name)


def test_the_refusal_of_an_unknown_record_name_echoes_the_formatters_own_writing_of_it(
    make_store, monkeypatch
):
    """The routing check: the refusal's found shows the combined name as the formatter returned it (marked by the
    spy), and no part (the cause and the whole text included) holds the name in any other form."""
    name, store = combined(), make_store()
    formatter_spy(monkeypatch)
    err = caught(store.append, name, note="x")
    assert isinstance(err, Refused) and shown_through_formatter(err.found, name), ascii(
        err.found[:200]
    )
    for part in (err.found, err.where, err.required, err.cause or "", str(err)):
        assert not bypassed(part, name), ascii(part[:200])


# ---- the cost: a listing does not grow with what it lists


def kinds_of(n: int) -> KindRegistry:
    return KindRegistry([KindSpec(f"K{i}", required={"x": TEXT}) for i in range(n)])


def test_the_kinds_a_store_accepts_are_listed_up_to_a_cap_and_the_rest_counted():
    err = caught(build, kinds_of(100_000), "Nope", {"at": AT})
    assert isinstance(err, Refused)
    assert (
        err.required.startswith("one of K0, K1, K2, ")
        and f"K49 and {100_000 - LISTED} more" in err.required
    )
    assert "K50," not in err.required and len(err.required) < 500
    assert caught(build, kinds_of(3), "Nope", {"at": AT}).required == "one of K0, K1, K2"


def test_a_set_of_a_hundred_thousand_statuses_does_not_make_the_refusal_grow(make_store):
    allowed = {f"s{i}" for i in range(100_000)}
    store = make_store(Declaration(statuses=lambda subject: allowed))
    err = caught(store.status_change, "x", "nope")
    assert isinstance(err, Refused)
    assert len(err.required) < 500 and f"and {100_000 - LISTED} more" in err.required
    assert len(str(err)) < 1000


def test_a_history_of_a_hundred_thousand_heads_does_not_make_the_texts_grow():
    heads = tuple(change("s", f"to{i}", after=()) for i in range(100_000))
    finding = fork_finding("s", heads)
    assert len(finding.found) < 1000, len(finding.found)
    assert "100000 heads" in finding.found and f"and {100_000 - LISTED} more" in finding.found
    assert len(finding.message) < 2000
    assert len(str(ForkError(Fork("s", heads)))) < 2500
    err = caught(RecordStore._check_from, change("s", "x", **{"from": "y"}), "s", heads)
    assert isinstance(err, Refused)
    assert len(err.required) < 1000 and f"and {100_000 - LISTED} more" in err.required
    assert len(err.found) < 1000
    assert len(err.detail["heads"]) <= ENTRIES + 1


def test_a_fork_error_lists_a_few_heads_and_says_how_many_more():
    heads = tuple(change("s", f"to{i}", after=()) for i in range(120))
    text = str(ForkError(Fork("s", heads)))
    assert text.count("'to") <= 50 and "and 70 more" in text
    two = str(ForkError(Fork("s", heads[:2])))
    assert "more" not in two and shown_repr("to0") in two
