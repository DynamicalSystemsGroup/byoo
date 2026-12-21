"""R-14: a second pairing, with other names and attribution optional, uses the same store unchanged."""

from __future__ import annotations

import pytest

from byoo.process import Attribution
from byoo.records import (
    KINDS,
    Declaration,
    Field,
    FieldType,
    KindRegistry,
    KindSpec,
    Refused,
    current_status,
    forks,
)

STATUSES = {"widget": ("fresh", "worn", "scrapped")}


def widget_statuses(subject: str):
    return STATUSES.get(subject.split("/")[0])


@pytest.fixture
def second() -> Declaration:
    return Declaration(
        attribution={"StatusChange": Attribution.NONE},
        default_attribution=Attribution.OPTIONAL,
        statuses=widget_statuses,
        kinds=KindRegistry(
            [
                *KINDS,
                KindSpec(
                    "Sighting",
                    required={"subject": Field(FieldType.TEXT)},
                    optional={"where": Field(FieldType.TEXT)},
                ),
            ]
        ),
    )


def test_the_other_pairings_status_set_governs_and_attribution_optional_means_it_may_be_absent(
    make_store, second
):
    store = make_store(second, actor=None)
    r = store.status_change("widget/1", "worn")
    assert r["to"] == "worn" and "by" not in r.fields
    with pytest.raises(Refused) as err:
        store.status_change("widget/1", "done")
    assert "worn" in err.value.required and "scrapped" in err.value.required
    assert current_status(store, "widget/1") == "worn"


def test_a_subject_with_no_declared_status_set_takes_any_status(make_store, second):
    store = make_store(second, actor=None)
    assert store.status_change("gadget/1", "whatever")["to"] == "whatever"


def test_the_pairing_adds_a_kind_and_the_store_holds_it_like_the_others(make_store, second):
    store = make_store(second)
    s = store.append("Sighting", subject="widget/1", where="the shed")
    assert store.get(s.id) == s and s["where"] == "the shed"
    assert len(store.records()) == 1
    with pytest.raises(Refused):
        store.append("Sighting", where="nowhere")


def test_the_same_names_in_two_pairings_do_not_leak(make_store, second):
    first = make_store(Declaration(statuses=lambda s: ("a", "b")))
    second = make_store(second)
    first.status_change("widget/1", "a")
    with pytest.raises(Refused):
        second.status_change("widget/1", "a")
    assert forks(first) == () and forks(second) == ()


def test_waivers_and_signoffs_of_made_up_names_work_unchanged(make_store, second):
    store = make_store(second, actor=lambda: "pat")
    store.append("Waiver", constraint="no-rust", subject="widget/1", justification="paint it later")
    so = store.append("SignOff", over="widget/1")
    store.append("Participation", signoff=so.id, who="sam", role="inspector")
    assert len(store.records()) == 3
