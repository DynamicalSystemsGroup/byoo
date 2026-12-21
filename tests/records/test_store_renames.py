"""WP5d-F1: the store appends a status change under a name a `carries` renaming gave, through its own API.

`RecordStore.status_change` resolves the subject's head through the chain of `carries` renamings (what
`reconcile.heads_of` reads), so a change under the new name follows the old name's head and the store accepts
it. Appending under a name a renaming carried away is refused with a typed reason. A `retires` renaming keeps
its meaning: the old name keeps its own history and the new name reads its own.
"""

from __future__ import annotations

import itertools

import pytest

from byoo.process import RefusalKind
from byoo.records import (
    CARRIES,
    RETIRES,
    SUBJECT_CARRIED_AWAY,
    RecordsStatePort,
    RecordStatusReader,
    Refused,
    reconcile_records,
)
from byoo.records.reconcile import heads_of

from .vaultkit import make_fork

INITIAL = "stub"


def heads_by_hand(store, name):
    return [r.id for r in heads_of(store.records(), name)]


def files(store) -> set[str]:
    return {p.name for p in store.directory.glob("*.ttl")}


# ---------------------------------------------------------------- (1) a rename, then a new status


def test_a_status_change_under_the_new_name_follows_the_old_head_through_the_store_api(store):
    old = store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    change = store.status_change("new", "done")
    assert tuple(change["after"]) == (old.id,)
    assert change["from"] == "draft", "`from` is the `to` of the old name's head"
    assert heads_by_hand(store, "new") == [change.id]


def test_a_renamed_name_with_no_status_change_starts_a_history(store):
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    change = store.status_change("new", "draft")
    assert "after" not in change.fields or tuple(change["after"]) == ()


def test_the_after_a_caller_names_may_be_a_change_under_an_earlier_name(store):
    old = store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    change = store.append("StatusChange", subject="new", to="done", from_="draft", after=[old.id])
    assert tuple(change["after"]) == (old.id,)


def test_an_after_that_omits_the_old_head_is_still_refused(store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    with pytest.raises(Refused, match="does not list the head"):
        store.append("StatusChange", subject="new", to="done")


def test_an_after_naming_a_change_of_another_subject_is_still_refused(store):
    other = store.status_change("other", "draft")
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    with pytest.raises(Refused, match="no status change of new"):
        store.append("StatusChange", subject="new", to="done", after=[other.id])


# ---------------------------------------------------------------- (2) chains


def test_a_chain_of_two_renamings(store):
    a = store.status_change("a", "draft")
    store.append("Renaming", from_="a", to="b", how=CARRIES)
    b = store.status_change("b", "review")
    store.append("Renaming", from_="b", to="c", how=CARRIES)
    c = store.status_change("c", "done")
    assert tuple(b["after"]) == (a.id,)
    assert tuple(c["after"]) == (b.id,) and c["from"] == "review"
    assert heads_by_hand(store, "c") == [c.id]


def test_a_chain_of_three_renamings_follows_the_first_name_head(store):
    a = store.status_change("a", "draft")
    for old, new in (("a", "b"), ("b", "c"), ("c", "d")):
        store.append("Renaming", from_=old, to=new, how=CARRIES)
    d = store.status_change("d", "done")
    assert tuple(d["after"]) == (a.id,) and d["from"] == "draft"


def test_a_chain_where_each_name_took_a_change_ends_in_one_head(store):
    ids = [store.status_change("a", "s0").id]
    for i, (old, new) in enumerate((("a", "b"), ("b", "c"), ("c", "d")), start=1):
        store.append("Renaming", from_=old, to=new, how=CARRIES)
        ids.append(store.status_change(new, f"s{i}").id)
    assert heads_by_hand(store, "d") == [ids[-1]]
    for earlier, later in itertools.pairwise(ids):
        assert earlier in store.get(later)["after"]


def test_a_rename_back_to_an_earlier_name_terminates_and_appends_under_it(store):
    a = store.status_change("a", "draft")
    store.append("Renaming", from_="a", to="b", how=CARRIES)
    store.append("Renaming", from_="b", to="a", how=CARRIES)
    change = store.status_change("a", "done")
    assert tuple(change["after"]) == (a.id,)


# ---------------------------------------------------------------- (3) a name carried away is refused


def test_appending_under_a_name_a_renaming_carried_away_is_refused_with_a_typed_reason(store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    before = files(store)
    with pytest.raises(Refused) as err:
        store.status_change("old", "done")
    assert err.value.cause == SUBJECT_CARRIED_AWAY
    assert err.value.detail == {"subject": "old", "carried_to": "new"}
    assert "old" in err.value.found and "new" in err.value.required
    assert files(store) == before, "a refused append writes nothing"


def test_the_refusal_holds_for_a_direct_append_that_lists_the_head(store):
    head = store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    before = files(store)
    with pytest.raises(Refused) as err:
        store.append("StatusChange", subject="old", to="done", after=[head.id])
    assert err.value.cause == SUBJECT_CARRIED_AWAY
    assert files(store) == before


def test_every_name_of_a_chain_but_the_last_is_refused_and_nothing_is_written(store):
    store.status_change("a", "draft")
    for old, new in (("a", "b"), ("b", "c")):
        store.append("Renaming", from_=old, to=new, how=CARRIES)
    before = files(store)
    for name, carried_to in (("a", "c"), ("b", "c")):
        with pytest.raises(Refused) as err:
            store.status_change(name, "done")
        assert err.value.cause == SUBJECT_CARRIED_AWAY
        assert err.value.detail == {"subject": name, "carried_to": carried_to}
    assert files(store) == before
    store.status_change("c", "done")


def test_a_renaming_that_retires_keeps_its_meaning_for_the_store(store):
    kept = store.status_change("kept", "draft")
    absorbed = store.status_change("absorbed", "done")
    store.append("Renaming", from_="absorbed", to="kept", how=RETIRES)
    on_kept = store.status_change("kept", "review")
    assert tuple(on_kept["after"]) == (kept.id,), "the survivor reads only its own history"
    on_absorbed = store.status_change("absorbed", "archived")
    assert tuple(on_absorbed["after"]) == (absorbed.id,), "the retired name keeps its own history"


# ---------------------------------------------------------------- (4) store, reconcile and reader agree


def test_reconcile_the_reader_and_the_store_agree_on_a_history_built_through_the_store(store):
    store.status_change("a", "draft")
    store.append("Renaming", from_="a", to="b", how=CARRIES)
    store.status_change("b", "review")
    store.append("Renaming", from_="b", to="c", how=CARRIES)
    last = store.status_change("c", "done")

    assert reconcile_records(store.records(), {"c": "done"}, INITIAL) == ()
    reader = RecordStatusReader(store, fallback=INITIAL)
    for name in ("a", "b", "c"):
        assert reader.read_status(name) == "done"
        assert [r.id for r in heads_of(store.records(), name)] == [last.id]
    assert RecordsStatePort(reader, inner=_Inner()).read_status("c") == "done"
    nxt = store.status_change("c", "archived")
    assert tuple(nxt["after"]) == (last.id,)
    assert reconcile_records(store.records(), {"c": "archived"}, INITIAL) == ()
    assert reader.read_status("a") == "archived"


class _Inner:
    def read_status(self, record):
        return None

    def read_stage(self):
        return "x"

    def write_stage(self, stage):
        pass

    def records_of(self, record_type):
        return ()

    def acting_role(self):
        return "r"


def test_a_page_that_disagrees_is_found_against_a_store_built_history(store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    store.status_change("new", "done")
    (finding,) = reconcile_records(store.records(), {"new": "draft"}, INITIAL)
    assert (finding.kind, finding.subject) == ("unrecorded-status", "new")


# ---------------------------------------------------------------- (5) a fork stays a fork


def test_two_changes_after_one_old_head_under_the_new_name_are_a_fork(store, make_store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    make_fork(make_store, store, "new", "done", "stub")
    findings = reconcile_records(store.records(), {"new": "done"}, INITIAL)
    assert [(f.kind, f.subject) for f in findings] == [("fork", "new")]
    assert len(heads_by_hand(store, "new")) == 2


def test_a_status_change_under_a_fork_name_follows_every_head_and_clears_it(store, make_store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    make_fork(make_store, store, "new", "done", "stub")
    heads = heads_by_hand(store, "new")
    change = store.status_change(
        "new", "done", from_="stub"
    )  # no single head to fill: the caller names one
    assert set(change["after"]) == set(heads)
    assert change["from"] == "stub"
    assert reconcile_records(store.records(), {"new": "done"}, INITIAL) == ()


def test_a_fork_made_before_a_renaming_stays_a_fork_under_the_new_name(store, make_store):
    store.status_change("a", "draft")
    make_fork(make_store, store, "a", "done", "stub")
    store.append("Renaming", from_="a", to="b", how=CARRIES)
    assert [(f.kind, f.subject) for f in reconcile_records(store.records(), {"b": "done"})] == [
        ("fork", "b")
    ]
    change = store.status_change(
        "b", "done", from_="stub"
    )  # a fork: the caller names a head's `to` (WP5d-F2)
    assert len(change["after"]) == 2
    assert reconcile_records(store.records(), {"b": "done"}) == ()


def test_a_direct_append_that_lists_only_one_head_of_a_fork_is_refused(store, make_store):
    store.status_change("a", "draft")
    make_fork(make_store, store, "a", "done", "stub")
    first, second = sorted(heads_by_hand(store, "a"))
    before = files(store)
    for listed in (first, second):
        with pytest.raises(Refused, match="does not list the head"):
            store.append("StatusChange", subject="a", to="review", after=[listed])
    assert files(store) == before
    store.append("StatusChange", subject="a", to="review", from_="done", after=[first, second])


def test_the_carried_away_refusal_is_typed_not_admissible_with_its_cause_and_detail(store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    with pytest.raises(Refused) as err:
        store.status_change("old", "done")
    assert err.value.kind is RefusalKind.NOT_ADMISSIBLE
    assert err.value.cause == SUBJECT_CARRIED_AWAY == "subject-carried-away"
    assert err.value.detail == {"subject": "old", "carried_to": "new"}
    refusal = err.value.refusal
    assert refusal is not None and refusal.kind is RefusalKind.NOT_ADMISSIBLE
