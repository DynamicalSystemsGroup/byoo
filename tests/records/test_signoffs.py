"""R-10, R-6: a sign-off may be opened with no participant; participations read back with their roles."""

from __future__ import annotations

from byoo.records import signoffs


def test_a_signoff_opens_with_no_participant(store):
    so = store.append("SignOff", over="r-1")
    (view,) = signoffs(store)
    assert view.record == so and view.participations == ()


def test_several_participations_read_back_each_with_a_role(store):
    so = store.append("SignOff", over="r-1")
    store.append("Participation", signoff=so.id, who="a", role="author")
    store.append("Participation", signoff=so.id, who="b", role="reviewer")
    (view,) = signoffs(store)
    assert [(p.who, p.role) for p in view.participations] == [("a", "author"), ("b", "reviewer")]
    assert view.who_as("reviewer") == ("b",)
    assert view.who_as("nobody") == ()


def test_swapped_roles_read_back_different(make_store):
    one, two = make_store(), make_store()
    for store, roles in ((one, ("author", "reviewer")), (two, ("reviewer", "author"))):
        so = store.append("SignOff", over="r", at="2026-01-01T00:00:00+00:00", by="x")
        for who, role in zip("ab", roles, strict=True):
            store.append(
                "Participation",
                signoff=so.id,
                who=who,
                role=role,
                at="2026-01-02T00:00:00+00:00",
                by="x",
            )
    got = [{(p.who, p.role) for p in signoffs(s)[0].participations} for s in (one, two)]
    assert got[0] == {("a", "author"), ("b", "reviewer")}
    assert got[1] == {("a", "reviewer"), ("b", "author")}
    assert got[0] != got[1]


def test_participations_are_appended_after_the_signoff_and_never_edit_it(store):
    so = store.append("SignOff", over="r-1")
    path = store.directory / f"{so.id}.ttl"
    before = path.read_bytes()
    store.append("Participation", signoff=so.id, who="a", role="author")
    assert path.read_bytes() == before


def test_signoffs_are_found_by_what_they_are_over(store):
    s1 = store.append("SignOff", over="r-1")
    s2 = store.append("SignOff", over="r-2", constraint="c-1")
    store.append("Participation", signoff=s2.id, who="a", role="author")
    assert [v.record for v in signoffs(store, over="r-1")] == [s1]
    (v,) = signoffs(store, over="r-2")
    assert v.record["constraint"] == "c-1" and len(v.participations) == 1
    assert len(signoffs(store)) == 2


def test_a_participation_of_a_signoff_in_another_clone_that_is_missing_is_not_attached(
    store, make_store
):
    other = make_store()
    so = other.append("SignOff", over="r")
    store.append("SignOff", over="r")
    assert all(v.participations == () for v in signoffs(store))
    assert so.id not in {r.id for r in store.records()}


def test_the_constraint_of_a_signoff_is_part_of_its_id(store):
    at = "2026-01-01T00:00:00+00:00"
    plain = store.append("SignOff", over="r", at=at, by="x")
    with_constraint = store.append("SignOff", over="r", constraint="c-1", at=at, by="x")
    assert plain.id != with_constraint.id
