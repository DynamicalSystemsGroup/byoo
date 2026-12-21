"""The ledger contract suite (WP5c R-14): what any waiver ledger must do, whatever it stores into.

Reusable. A store's tests subclass `LedgerContract` and supply the `harness` fixture:

    from ledger_contract import LedgerContract     # tests/tiers on sys.path (see below)

    class TestMyStore(LedgerContract):
        @pytest.fixture
        def harness(self, tmp_path):
            return MyHarness(tmp_path)

`tests/tiers` is on `sys.path` for the tests in that directory (pytest's default import mode). A test
elsewhere adds it first: `sys.path.insert(0, str(Path(__file__).parents[1] / "tiers"))`.

The harness is the store's side of what a ledger cannot do alone (restart, clone, merge):

    new()              -> a fresh empty ledger
    reopen(ledger)     -> a ledger over the same stored content, as after a restart
    clone(ledger)      -> an independent copy; later appends to one are not seen by the other
    merge(a, b)        -> a ledger holding the records of both (what two clones become when joined)

A ledger has `append(waiver) -> id`, `query(constraint=None, subject=None) -> tuple`, `records() -> tuple`
and no other way to change what it holds. The record-id rule (a function of content plus actor and time)
is asserted here: it is the rule of WP5c and WP5d's decisions.

Order is a function of content: `records()`, `query()` and iteration list by `(at, id)`, earliest first,
ties on `at` broken by id. It does not depend on append history (a durable append order cannot exist across
clones: a pull and a long-lived ledger over the same records must list identically).
"""

from __future__ import annotations

import dataclasses
from typing import Any, Protocol

import pytest

from byoo.tiers import Waiver


class LedgerHarness(Protocol):
    def new(self) -> Any: ...
    def reopen(self, ledger: Any) -> Any: ...
    def clone(self, ledger: Any) -> Any: ...
    def merge(self, a: Any, b: Any) -> Any: ...


def at_day(n: int) -> str:
    """A time `n` days into 2026, so a test can give records an order by `at`."""
    return f"2026-01-{n:02d}T00:00:00+00:00"


def waiver(
    constraint: str = "c-1",
    subject: str = "rec-1",
    justification: str = "known gap",
    by: str = "alice",
    at: str = "2026-01-01T00:00:00+00:00",
    expires: str | None = None,
) -> Waiver:
    return Waiver(constraint, subject, justification, by, at, expires)


FORBIDDEN_CALLS = (
    "update",
    "edit",
    "remove",
    "delete",
    "discard",
    "pop",
    "clear",
    "replace",
    "set",
    "amend",
    "revoke",
)


class LedgerContract:
    """Subclass as `Test...` and provide the `harness` fixture."""

    # ---- append, query, order

    def test_append_returns_the_record_id(self, harness):
        ledger = harness.new()
        w = waiver()
        assert ledger.append(w) == w.id

    def test_empty_ledger(self, harness):
        ledger = harness.new()
        assert ledger.records() == ()
        assert ledger.query(constraint="c-1") == ()

    def test_records_iterate_in_time_order(self, harness):
        ledger = harness.new()
        # dated so that the order appended (c-3, c-1, c-2) is the order by `at`
        ws = [waiver(constraint=f"c-{i}", at=at_day(n)) for n, i in enumerate((3, 1, 2), start=1)]
        for w in ws:
            ledger.append(w)
        assert ledger.records() == tuple(ws)
        assert tuple(ledger) == tuple(ws)

    def test_records_iterate_by_time_when_appended_in_reverse(self, harness):
        ledger = harness.new()
        ws = [waiver(constraint=f"c-{i}", at=at_day(n)) for n, i in enumerate((3, 1, 2), start=1)]
        for w in reversed(ws):
            ledger.append(w)
        assert ledger.records() == tuple(ws)
        assert tuple(ledger) == tuple(ws)

    def test_two_ledgers_with_the_same_records_list_identically(self, harness):
        # a simulated pull: the same records reached by different append histories
        ws = [
            waiver(constraint=f"c-{i}", at=at_day(d)) for i, d in ((1, 5), (2, 2), (3, 9), (4, 2))
        ]
        want = tuple(sorted(ws, key=lambda w: (w.at, w.id)))
        one, other = harness.new(), harness.new()
        for w in ws:
            one.append(w)
        for w in reversed(ws):
            other.append(w)
        assert one.records() == other.records() == want
        assert tuple(one) == tuple(other) == want
        assert one.query() == other.query() == want
        assert one.query(subject="rec-1") == other.query(subject="rec-1") == want
        assert one.query(constraint="c-2") == other.query(constraint="c-2") == (ws[1],)

    def test_records_with_equal_at_order_by_id(self, harness):
        ws = [waiver(constraint=f"c-{i}", at=at_day(1)) for i in range(6)]
        ids = sorted(w.id for w in ws)
        assert [w.id for w in ws] != ids and [w.id for w in reversed(ws)] != ids
        for appended in (ws, list(reversed(ws))):
            ledger = harness.new()
            for w in appended:
                ledger.append(w)
            assert [w.id for w in ledger.records()] == ids
            assert [w.id for w in ledger.query(subject="rec-1")] == ids
            assert [w.id for w in ledger] == ids

    def test_query_by_constraint(self, harness):
        ledger = harness.new()
        a = waiver("c-1", "r-1", at=at_day(1))
        b = waiver("c-2", "r-1", at=at_day(2))
        c = waiver("c-1", "r-2", at=at_day(3))
        for w in (a, b, c):
            ledger.append(w)
        assert ledger.query(constraint="c-1") == (a, c)
        assert ledger.query(constraint="nope") == ()

    def test_query_by_subject(self, harness):
        ledger = harness.new()
        a = waiver("c-1", "r-1", at=at_day(1))
        b = waiver("c-2", "r-1", at=at_day(2))
        c = waiver("c-1", "r-2", at=at_day(3))
        for w in (a, b, c):
            ledger.append(w)
        assert ledger.query(subject="r-1") == (a, b)

    def test_query_by_both_and_by_neither(self, harness):
        ledger = harness.new()
        a = waiver("c-1", "r-1", at=at_day(1))
        b = waiver("c-2", "r-1", at=at_day(2))
        c = waiver("c-1", "r-2", at=at_day(3))
        for w in (a, b, c):
            ledger.append(w)
        assert ledger.query(constraint="c-1", subject="r-2") == (c,)
        assert ledger.query() == (a, b, c)

    def test_query_lists_in_time_order(self, harness):
        ledger = harness.new()
        first = waiver(at="2026-01-01T00:00:00+00:00")
        second = waiver(at="2026-06-01T00:00:00+00:00")
        ledger.append(first)
        ledger.append(second)
        assert ledger.query(constraint="c-1") == (first, second)

    def test_query_lists_by_time_when_appended_in_reverse(self, harness):
        ledger = harness.new()
        first = waiver(at="2026-01-01T00:00:00+00:00")
        second = waiver(at="2026-06-01T00:00:00+00:00")
        ledger.append(second)
        ledger.append(first)
        assert ledger.query(constraint="c-1") == (first, second)

    # ---- round trip

    def test_round_trip_field_for_field(self, harness):
        ledger = harness.new()
        ws = [
            waiver(),
            waiver(
                "c-2",
                "r-9",
                'with \u00e9 and "quotes"\nand a newline',
                "bob",
                "2026-02-03T04:05:06+00:00",
                "2027-01-01T00:00:00+00:00",
            ),
        ]
        for w in ws:
            ledger.append(w)
        back = harness.reopen(ledger)
        assert back.records() == tuple(ws)
        for got, want in zip(back.records(), ws, strict=True):
            assert dataclasses.asdict(got) == dataclasses.asdict(want)
            assert got.id == want.id
        assert back.records()[0].expires is None

    def test_reopened_ledger_keeps_appending_in_time_order(self, harness):
        ledger = harness.new()
        first = waiver(constraint="c-1", at=at_day(1))
        second = waiver(constraint="c-2", at=at_day(2))
        ledger.append(first)
        back = harness.reopen(ledger)
        back.append(second)
        assert harness.reopen(back).records() == (first, second)

    # ---- no edit, no remove

    def test_no_call_edits_or_removes(self, harness):
        ledger = harness.new()
        names = {n.lower() for n in dir(ledger) if not n.startswith("_")}
        hits = {n for n in names for f in FORBIDDEN_CALLS if f in n}
        assert hits == set(), f"the ledger offers calls that could edit or remove: {sorted(hits)}"
        for dunder in ("__setitem__", "__delitem__"):
            assert not hasattr(ledger, dunder)

    def test_returned_records_cannot_be_edited(self, harness):
        ledger = harness.new()
        ledger.append(waiver())
        got = ledger.records()[0]
        with pytest.raises(dataclasses.FrozenInstanceError):
            got.justification = "changed"  # type: ignore[misc]

    def test_changing_what_was_returned_changes_nothing_stored(self, harness):
        ledger = harness.new()
        w = waiver()
        ledger.append(w)
        out = ledger.records()
        assert isinstance(out, tuple)
        assert harness.reopen(ledger).records() == (w,)

    # ---- the record-id rule: id from content plus actor and time

    @pytest.mark.parametrize(
        "field,value",
        [
            ("constraint", "c-other"),
            ("subject", "r-other"),
            ("justification", "another reason"),
            ("by", "carol"),
            ("at", "2026-01-01T00:00:01+00:00"),
            ("expires", "2030-01-01T00:00:00+00:00"),
        ],
    )
    def test_id_depends_on_every_field(self, harness, field, value):
        base = waiver()
        assert dataclasses.replace(base, **{field: value}).id != base.id

    def test_id_is_a_function_of_the_fields_only(self, harness):
        assert waiver().id == waiver().id
        assert isinstance(waiver().id, str) and waiver().id

    def test_the_same_record_appended_twice_is_one_record(self, harness):
        ledger = harness.new()
        ledger.append(waiver())
        assert ledger.append(waiver()) == waiver().id
        assert ledger.records() == (waiver(),)

    def test_same_content_at_different_times_is_two_records(self, harness):
        ledger = harness.new()
        one = waiver(at="2026-01-01T00:00:00+00:00")
        two = waiver(at="2026-01-02T00:00:00+00:00")
        ledger.append(one)
        ledger.append(two)
        assert one.id != two.id
        assert ledger.records() == (one, two)
        assert len(ledger.query(constraint="c-1", subject="rec-1")) == 2

    def test_same_content_by_different_actors_is_two_records(self, harness):
        ledger = harness.new()
        ledger.append(waiver(by="alice"))
        ledger.append(waiver(by="bob"))
        assert len(ledger.records()) == 2

    def test_byte_identical_record_from_two_clones_merges_to_one(self, harness):
        origin = harness.new()
        origin.append(waiver(constraint="c-0"))
        left, right = harness.clone(origin), harness.clone(origin)
        left.append(waiver())
        right.append(waiver())
        merged = harness.merge(left, right)
        got = merged.records()
        assert [w.id for w in got].count(waiver().id) == 1
        assert len(got) == 2
        assert {w.id for w in got} == {waiver(constraint="c-0").id, waiver().id}

    def test_same_content_at_different_times_from_two_clones_is_two_records(self, harness):
        origin = harness.new()
        left, right = harness.clone(origin), harness.clone(origin)
        left.append(waiver(at="2026-01-01T00:00:00+00:00"))
        right.append(waiver(at="2026-03-01T00:00:00+00:00"))
        merged = harness.merge(left, right)
        assert len(merged.records()) == 2
        assert len(merged.query(constraint="c-1", subject="rec-1")) == 2

    def test_merge_changes_neither_clone_and_loses_nothing(self, harness):
        origin = harness.new()
        left, right = harness.clone(origin), harness.clone(origin)
        a, b = waiver(constraint="c-a"), waiver(constraint="c-b")
        left.append(a)
        right.append(b)
        merged = harness.merge(left, right)
        assert left.records() == (a,)
        assert right.records() == (b,)
        assert set(merged.records()) == {a, b}

    def test_clones_are_independent(self, harness):
        origin = harness.new()
        copy = harness.clone(origin)
        copy.append(waiver())
        assert origin.records() == ()

    def test_merged_ledger_survives_a_restart(self, harness):
        origin = harness.new()
        left, right = harness.clone(origin), harness.clone(origin)
        left.append(waiver(constraint="c-a"))
        right.append(waiver(constraint="c-b"))
        merged = harness.merge(left, right)
        assert harness.reopen(merged).records() == merged.records()
