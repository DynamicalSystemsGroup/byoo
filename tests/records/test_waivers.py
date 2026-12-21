"""R-10: waivers for part (c): append, read applying at a time (expired marked, not dropped), append hook."""

from __future__ import annotations

import pytest

from byoo.process import Refusal, RefusalKind
from byoo.records import Declaration, Refused, waivers_applying

T0 = "2026-01-01T00:00:00+00:00"


def waive(store, constraint="c-1", subject="r-1", at=T0, **kw):
    kw.setdefault("justification", "a person's reason")
    return store.append("Waiver", constraint=constraint, subject=subject, at=at, **kw)


def test_a_waiver_is_appended_by_a_named_person_with_constraint_subject_justification_expiry(store):
    w = waive(store, expires="2027-01-01T00:00:00+00:00", by="dana")
    assert (w["constraint"], w["subject"], w["by"], w["expires"]) == (
        "c-1",
        "r-1",
        "dana",
        "2027-01-01T00:00:00+00:00",
    )
    assert w["justification"] == "a person's reason"


def test_those_that_apply_to_a_constraint_and_subject_at_a_time(store):
    a = waive(store, at="2026-01-01T00:00:00+00:00")
    b = waive(store, at="2026-02-01T00:00:00+00:00", justification="again")
    waive(store, constraint="c-2")
    waive(store, subject="r-2")
    got = waivers_applying(store, "c-1", "r-1", "2026-03-01T00:00:00+00:00")
    assert [v.record for v in got] == [a, b]
    assert [v.expired for v in got] == [False, False]


def test_an_expired_waiver_is_marked_expired_and_not_dropped(store):
    w = waive(store, expires="2026-06-01T00:00:00+00:00")
    before, at_expiry, after = (
        waivers_applying(store, "c-1", "r-1", t)
        for t in (
            "2026-05-31T23:59:59+00:00",
            "2026-06-01T00:00:00+00:00",
            "2026-07-01T00:00:00+00:00",
        )
    )
    assert [(v.record, v.expired) for v in before] == [(w, False)]
    assert [(v.record, v.expired) for v in at_expiry] == [(w, True)]
    assert [(v.record, v.expired) for v in after] == [(w, True)]


def test_a_waiver_not_yet_given_at_that_time_does_not_apply(store):
    waive(store, at="2026-06-01T00:00:00+00:00")
    assert waivers_applying(store, "c-1", "r-1", "2026-01-01T00:00:00+00:00") == ()


def test_the_time_may_be_given_in_any_offset(store):
    w = waive(store, expires="2026-06-01T00:00:00+00:00")
    got = waivers_applying(store, "c-1", "r-1", "2026-06-01T05:00:00+05:00")
    assert [(v.record, v.expired) for v in got] == [(w, True)]


def test_the_view_names_the_fields_part_c_needs(store):
    w = waive(store, expires="2027-01-01T00:00:00+00:00", by="dana")
    (v,) = waivers_applying(store, "c-1", "r-1", "2026-02-01T00:00:00+00:00")
    assert (v.id, v.constraint, v.subject, v.by, v.given, v.expires, v.justification) == (
        w.id,
        "c-1",
        "r-1",
        "dana",
        T0,
        "2027-01-01T00:00:00+00:00",
        "a person's reason",
    )


def test_two_waivers_at_different_times_are_two_records_and_both_are_read(store):
    one, two = (
        waive(store, at="2026-01-01T00:00:00+00:00"),
        waive(store, at="2026-01-02T00:00:00+00:00"),
    )
    assert one.id != two.id
    assert len(waivers_applying(store, "c-1", "r-1", "2026-02-01T00:00:00+00:00")) == 2


def test_an_empty_justification_is_refused(store):
    with pytest.raises(Refused):
        waive(store, justification="")


def refusing(kind_name, why):
    def hook(record, store):
        if record.kind == kind_name:
            return Refusal(
                RefusalKind.NOT_WAIVABLE,
                found=why,
                where=f"{record['constraint']} on {record['subject']}",
                required="a waivable tier",
            )
        return None

    return hook


def test_a_hook_that_refuses_stops_the_append_and_is_not_interpreted(make_store):
    store = make_store(hooks=[refusing("Waiver", "tier is not waivable")])
    with pytest.raises(Refused) as err:
        waive(store)
    assert err.value.kind is RefusalKind.NOT_WAIVABLE
    assert err.value.found == "tier is not waivable"
    assert err.value.refusal.required == "a waivable tier"
    assert list(store.directory.glob("*")) == []
    store.append("SignOff", over="r")
    assert len(store.records()) == 1


def test_a_hook_that_admits_lets_the_record_in_and_sees_the_record_and_the_store(make_store):
    seen = []

    def hook(record, store):
        seen.append((record.kind, record["constraint"], len(store.records())))

    store = make_store(hooks=[hook])
    waive(store)
    waive(store, constraint="c-2")
    assert seen == [("Waiver", "c-1", 0), ("Waiver", "c-2", 1)]
    assert len(store.records()) == 2


def test_hooks_run_in_order_and_the_first_refusal_wins(make_store):
    calls = []

    def hook(name, refuse):
        def run(record, store):
            calls.append(name)
            return (
                Refusal(RefusalKind.NOT_PERMITTED, found=name, where="w", required="r")
                if refuse
                else None
            )

        return run

    store = make_store(hooks=[hook("one", False), hook("two", True), hook("three", True)])
    with pytest.raises(Refused) as err:
        waive(store)
    assert calls == ["one", "two"] and err.value.found == "two"


def test_a_hook_is_not_called_for_a_record_that_failed_validation(make_store):
    called = []
    store = make_store(hooks=[lambda r, s: called.append(r) or None])
    with pytest.raises(Refused):
        waive(store, justification="")
    assert called == []


def test_a_test_pairings_waiver_of_a_made_up_constraint(make_store):
    store = make_store(Declaration())
    store.append(
        "Waiver", constraint="made-up-law", subject="widget/7", justification="tolerated for now"
    )
    assert [
        v.record["constraint"]
        for v in waivers_applying(store, "made-up-law", "widget/7", "2099-01-01T00:00:00+00:00")
    ] == ["made-up-law"]
