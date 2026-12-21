"""R-6: the kinds are as the table says; each refusal has a stated reason; each kind round-trips."""

from __future__ import annotations

import pytest

from byoo.records import (
    CARRIES,
    KINDS,
    RETIRES,
    Declaration,
    Refused,
    from_turtle,
    to_turtle,
)

KIND_NAMES = {"StatusChange", "SignOff", "Participation", "Waiver", "Renaming"}


def statuses(subject: str):
    return {"a-type-x": ("one", "two", "three")}.get(subject.split("/")[0])


def test_the_registry_holds_the_five_kinds_of_the_table():
    assert {k.name for k in KINDS} == KIND_NAMES
    assert set(KINDS["StatusChange"].required) == {"subject", "to"}
    assert set(KINDS["StatusChange"].optional) >= {"from", "after", "reason"}
    assert set(KINDS.field_types("StatusChange")) >= {"at", "by", "via", "role", "note"}
    assert (
        "role" in KINDS.field_types("SignOff")
        and KINDS.field_types("Participation")["role"].type == "text"
    )
    assert set(KINDS["SignOff"].required) == {"over"}
    assert set(KINDS["Participation"].required) == {"signoff", "who", "role"}
    assert set(KINDS["Waiver"].required) == {"constraint", "subject", "justification"}
    assert "expires" in KINDS["Waiver"].optional
    assert set(KINDS["Renaming"].required) == {"from", "to", "how"}


def test_a_valid_record_of_each_kind_appends_and_round_trips(store):
    so = store.append("SignOff", over="r-1")
    recs = [
        store.append("StatusChange", subject="r-1", to="open"),
        so,
        store.append("Participation", signoff=so.id, who="bob", role="author"),
        store.append(
            "Waiver",
            constraint="c-1",
            subject="r-1",
            justification="known",
            expires="2030-01-01T00:00:00Z",
        ),
        store.append("Renaming", **{"from": "r-1"}, to="r-2", how=CARRIES),
    ]
    assert {r.kind for r in recs} == KIND_NAMES
    held = {r.id: r for r in store.records()}
    for r in recs:
        assert held[r.id] == r
        assert from_turtle(to_turtle(r)) == r
        assert from_turtle(to_turtle(r)).id == r.id


def refusal_cases(store):
    so = store.append("SignOff", over="r-0")
    wv = store.append("Waiver", constraint="c", subject="r", justification="j")
    return [
        ("missing required field", "StatusChange", {"subject": "r-1"}, "to"),
        ("unknown field", "SignOff", {"over": "r-1", "colour": "red"}, "colour"),
        ("unknown kind", "Nonesuch", {"over": "r-1"}, "Nonesuch"),
        (
            "empty justification",
            "Waiver",
            {"constraint": "c", "subject": "r", "justification": " "},
            "justification",
        ),
        ("empty text", "SignOff", {"over": ""}, "over"),
        (
            "participation of no sign-off",
            "Participation",
            {"signoff": "0" * 32, "who": "b", "role": "r"},
            "signoff",
        ),
        (
            "participation of a non sign-off",
            "Participation",
            {"signoff": wv.id, "who": "b", "role": "r"},
            "signoff",
        ),
        (
            "a to outside the status set",
            "StatusChange",
            {"subject": "a-type-x/p", "to": "four"},
            "to",
        ),
        (
            "a bad instant",
            "Waiver",
            {"constraint": "c", "subject": "r", "justification": "j", "expires": "soon"},
            "expires",
        ),
        (
            "a naive instant",
            "Waiver",
            {
                "constraint": "c",
                "subject": "r",
                "justification": "j",
                "expires": "2030-01-01T00:00:00",
            },
            "expires",
        ),
        (
            "a sub-second instant",
            "Waiver",
            {
                "constraint": "c",
                "subject": "r",
                "justification": "j",
                "expires": "2030-01-01T00:00:00.5+00:00",
            },
            "expires",
        ),
        (
            "expiry before the time given",
            "Waiver",
            {
                "constraint": "c",
                "subject": "r",
                "justification": "j",
                "at": "2026-05-01T00:00:00+00:00",
                "expires": "2026-04-01T00:00:00+00:00",
            },
            "expires",
        ),
        ("how outside the choices", "Renaming", {"from": "a", "to": "b", "how": "sideways"}, "how"),
        ("a list given where text goes", "SignOff", {"over": ["a", "b"]}, "over"),
        (
            "after naming no record",
            "StatusChange",
            {"subject": "r-1", "to": "x", "after": ["f" * 32]},
            "after",
        ),
        ("a control character", "SignOff", {"over": "a\x00b"}, "over"),
        (
            "an unknown field on a participation",
            "Participation",
            {"signoff": so.id, "who": "b", "role": "r", "stray": "1"},
            "stray",
        ),
    ]


def test_each_broken_record_is_refused_with_found_where_required(make_store):
    store = make_store(Declaration(statuses=statuses))
    for label, kind, fields, name in refusal_cases(store):
        before = {p.name for p in store.directory.glob("*")}
        with pytest.raises(Refused) as err:
            store.append(kind, **fields)
        e = err.value
        assert e.found and e.where and e.required, label
        text = str(e)
        assert "found:" in text and "where:" in text and "required:" in text, label
        assert name in text, f"{label}: {text}"
        assert {p.name for p in store.directory.glob("*")} == before, label


def test_a_one_element_list_stays_a_list(store):
    first = store.append("StatusChange", subject="r", to="a")
    second = store.append("StatusChange", subject="r", to="b", from_="a", after=[first.id])
    back = from_turtle(to_turtle(second))
    assert back["after"] == (first.id,)
    assert isinstance(back["after"], tuple)
    assert store.get(second.id)["after"] == (first.id,)


def test_author_and_reviewer_in_either_order_are_different_records(store):
    so = store.append("SignOff", over="r")
    a = store.append("Participation", signoff=so.id, who="a", role="author")
    b = store.append("Participation", signoff=so.id, who="b", role="reviewer")
    c = store.append("Participation", signoff=so.id, who="a", role="reviewer")
    d = store.append("Participation", signoff=so.id, who="b", role="author")
    assert len({a.id, b.id, c.id, d.id}) == 4
    pairs = {(r["who"], r["role"]) for r in store.records() if r.kind == "Participation"}
    assert pairs == {("a", "author"), ("b", "reviewer"), ("a", "reviewer"), ("b", "author")}


def test_participation_role_is_its_own_not_the_actors(store):
    so = store.append("SignOff", over="r")
    p = store.append("Participation", signoff=so.id, who="bob", role="reviewer")
    assert p["role"] == "reviewer"
    assert p["who"] == "bob"
    assert p["by"] == "alice"


def test_the_actors_role_is_recorded_on_other_kinds(store):
    r = store.append("SignOff", over="r", role="coordinator")
    assert r["role"] == "coordinator"


def test_the_two_ways_of_renaming_are_named_by_the_base(store):
    assert {CARRIES, RETIRES} == set(KINDS["Renaming"].required["how"].choices)
    store.append("Renaming", **{"from": "a"}, to="b", how=CARRIES)
    store.append("Renaming", **{"from": "c"}, to="d", how=RETIRES)


def test_a_trailing_underscore_names_a_reserved_word(store):
    r = store.append("Renaming", from_="a", to="b", how=CARRIES)
    assert r["from"] == "a"
