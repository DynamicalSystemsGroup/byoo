"""R-3 (PC-23, PC-25): attribution is declared per kind by the pairing; the actor and the clock are injectable."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

import pytest

from byoo.process import Attribution, Refusal, RefusalKind
from byoo.records import Actor, Declaration, Record, Refused, resolve_actor, system_clock

REQUIRED = Declaration(attribution={"Waiver": Attribution.REQUIRED})


def test_an_append_with_no_resolvable_actor_is_refused_when_required(make_store):
    store = make_store(REQUIRED, actor=lambda: None)
    with pytest.raises(Refused) as err:
        store.append("Waiver", constraint="c", subject="s", justification="j")
    assert err.value.kind is RefusalKind.ACTOR_MISSING
    refusal = err.value.refusal
    assert isinstance(refusal, Refusal) and refusal.kind is RefusalKind.ACTOR_MISSING
    assert refusal.found and refusal.where and refusal.required
    assert list(store.directory.glob("*")) == []


def test_no_actor_source_at_all_is_the_same_refusal(make_store):
    store = make_store(REQUIRED, actor=None)
    with pytest.raises(Refused) as err:
        store.append("Waiver", constraint="c", subject="s", justification="j")
    assert err.value.kind is RefusalKind.ACTOR_MISSING


def test_an_empty_actor_is_no_actor(make_store):
    store = make_store(REQUIRED, actor=lambda: "  ")
    with pytest.raises(Refused):
        store.append("Waiver", constraint="c", subject="s", justification="j")


def test_the_requirement_is_per_kind(make_store):
    store = make_store(REQUIRED, actor=lambda: None)
    r = store.append("SignOff", over="r")
    assert "by" not in r.fields


def test_a_resolved_actor_is_recorded_and_an_explicit_one_wins(make_store):
    store = make_store(REQUIRED, actor=lambda: Actor("alice", "env"))
    r = store.append("Waiver", constraint="c", subject="s", justification="j")
    assert (r["by"], r["via"]) == ("alice", "env")
    r2 = store.append("Waiver", constraint="c", subject="s", justification="j", by="carol")
    assert r2["by"] == "carol" and "via" not in r2.fields


def test_the_actor_source_is_inside_the_id(make_store):
    store = make_store(actor=None)
    at = "2026-01-01T00:00:00+00:00"
    ids = {
        store.append("SignOff", over="r", by="alice", at=at).id,
        store.append("SignOff", over="r", by="alice", at=at, via="env").id,
        store.append("SignOff", over="r", by="alice", at=at, via="flag").id,
    }
    assert len(ids) == 3


def test_optional_records_the_actor_when_there_is_one_and_none_when_not(make_store):
    d = Declaration(attribution={"SignOff": Attribution.OPTIONAL})
    assert make_store(d, actor=lambda: "alice").append("SignOff", over="r")["by"] == "alice"
    assert "by" not in make_store(d, actor=None).append("SignOff", over="r").fields


def test_none_records_no_actor_even_when_one_is_given(make_store):
    d = Declaration(attribution={"SignOff": Attribution.NONE})
    r = make_store(d, actor=lambda: Actor("alice", "env")).append("SignOff", over="r", by="bob")
    assert "by" not in r.fields and "via" not in r.fields


def test_the_default_for_unlisted_kinds_is_the_declared_default(make_store):
    d = Declaration(default_attribution=Attribution.REQUIRED)
    store = make_store(d, actor=None)
    with pytest.raises(Refused):
        store.append("SignOff", over="r")


def test_the_clock_is_injectable_utc_to_the_second(make_store):
    local = timezone(timedelta(hours=5))
    store = make_store(clock=lambda: datetime(2026, 5, 6, 7, 8, 9, 999999, tzinfo=local))
    assert store.append("SignOff", over="r")["at"] == "2026-05-06T02:08:09+00:00"


def test_an_explicit_time_is_normalised_to_utc_and_a_naive_one_refused(make_store):
    store = make_store()
    assert (
        store.append("SignOff", over="r", at="2026-05-06T07:08:09+05:00")["at"]
        == "2026-05-06T02:08:09+00:00"
    )
    with pytest.raises(Refused):
        store.append("SignOff", over="r2", at="2026-05-06T07:08:09")


def test_the_system_clock_is_utc_and_whole_seconds():
    now = system_clock()
    assert now.tzinfo is not None and now.utcoffset() == timedelta(0) and now.microsecond == 0
    assert abs((datetime.now(UTC) - now).total_seconds()) < 5


def test_resolve_actor_takes_the_first_source_that_answers_and_names_it():
    order = []

    def src(name, value):
        def get():
            order.append(name)
            return value

        return (name, get)

    got = resolve_actor(
        [src("flag", None), src("env", " "), src("git", "Ann <a@x>"), src("os", "ann")]
    )
    assert got == Actor("Ann <a@x>", "git")
    assert order == ["flag", "env", "git"]
    assert resolve_actor([src("flag", None)]) is None
    assert resolve_actor([]) is None


def test_append_record_without_an_actor_on_a_required_kind_is_refused_and_writes_nothing(
    make_store,
):
    store = make_store(
        REQUIRED, actor=lambda: "alice"
    )  # an actor source does not matter here: no resolving
    bare = Record(
        "Waiver",
        {
            "constraint": "c",
            "subject": "s",
            "justification": "j",
            "at": "2026-01-01T00:00:00+00:00",
        },
    )
    with pytest.raises(Refused) as err:
        store.append_record(bare)
    assert err.value.kind is RefusalKind.ACTOR_MISSING
    assert list(store.directory.glob("*")) == []
    named = Record("Waiver", {**bare.fields, "by": "alice"})
    assert store.append_record(named) == named
