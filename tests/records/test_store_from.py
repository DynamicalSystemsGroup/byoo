"""WP5d-F2 (1): a status change's `from` is checked against the subject's current head(s).

`from` is absent only for a subject's first record (the adoption baseline, R-8). A given `from` must be the `to`
of one of the heads of the subject's history, read through the `carries` renamings as `reconcile.heads_of` reads
it; a subject with a head takes no change whose `from` is absent. Both refusals are `Refused` typed
`RefusalKind.NOT_ADMISSIBLE` (cause `from-not-head`, `from-missing`) and write nothing. The rule sits in the append
check, so it holds for every way a status change is appended (`status_change`, `append`, `append_record`); the
command layer passes the error through and is not tested here.
"""

from __future__ import annotations

import shutil

import pytest

from byoo.process import RefusalKind
from byoo.records import CARRIES, RETIRES, Refused
from byoo.records.store import FROM_MISSING, FROM_NOT_HEAD

from .vaultkit import make_fork


def listing(store) -> dict[str, bytes]:
    """Every file of the store, name to bytes (what 'nothing written' means)."""
    return {p.name: p.read_bytes() for p in sorted(store.directory.glob("*"))}


def refused_with(store, cause, call):
    """Run `call`, require the typed refusal with `cause`, and require that the store is byte-for-byte unchanged."""
    before = listing(store)
    with pytest.raises(Refused) as err:
        call()
    assert err.value.kind is RefusalKind.NOT_ADMISSIBLE
    assert err.value.cause == cause
    assert listing(store) == before, "a refused status change writes nothing"
    return err.value


def test_the_causes_are_named_as_the_decision_names_them():
    assert FROM_NOT_HEAD == "from-not-head"
    assert FROM_MISSING == "from-missing"


# ---------------------------------------------------------------- a first record


def test_a_first_record_with_no_from_is_accepted(store):
    first = store.status_change("page", "draft")
    assert "from" not in first.fields
    assert "after" not in first.fields or tuple(first["after"]) == ()


def test_a_first_record_with_no_from_is_accepted_through_append_too(store):
    first = store.append("StatusChange", subject="page", to="draft", reason="adopted")
    assert "from" not in first.fields


def test_a_first_record_with_a_from_is_refused_there_is_no_head(store):
    err = refused_with(
        store, FROM_NOT_HEAD, lambda: store.status_change("page", "draft", from_="stub")
    )
    assert err.detail["heads"] == []
    assert store.records() == ()


def test_a_retires_renaming_changes_nothing_of_the_rule(store):
    """The retired name keeps its own history, so it still has a head; the new name starts its own."""
    kept = store.status_change("kept", "draft")
    absorbed = store.status_change("absorbed", "done")
    store.append("Renaming", from_="absorbed", to="kept", how=RETIRES)
    refused_with(
        store,
        FROM_MISSING,
        lambda: store.append(
            "StatusChange", subject="absorbed", to="archived", after=[absorbed.id]
        ),
    )
    refused_with(store, FROM_NOT_HEAD, lambda: store.status_change("kept", "review", from_="done"))
    assert store.status_change("kept", "review", from_="draft")["after"] == (kept.id,)
    store.append("Renaming", from_="fresh", to="newer", how=RETIRES)
    assert "from" not in store.status_change("newer", "draft").fields


# ---------------------------------------------------------------- a given from


def test_a_from_equal_to_the_head_is_accepted(store):
    store.status_change("page", "draft")
    change = store.status_change("page", "done", from_="draft")
    assert change["from"] == "draft"


def test_a_from_that_is_not_the_head_is_refused_with_kind_cause_and_nothing_written(store):
    store.status_change("page", "draft")
    err = refused_with(
        store, FROM_NOT_HEAD, lambda: store.status_change("page", "done", from_="review")
    )
    assert err.detail == {"subject": "page", "from": "review", "heads": ["draft"]}
    assert err.refusal is not None and err.refusal.kind is RefusalKind.NOT_ADMISSIBLE


def test_a_from_naming_an_old_status_that_is_not_the_head_is_refused(store):
    store.status_change("page", "draft")
    store.status_change("page", "review", from_="draft")
    refused_with(store, FROM_NOT_HEAD, lambda: store.status_change("page", "done", from_="draft"))
    assert store.status_change("page", "done", from_="review")["from"] == "review"


def test_a_from_of_another_subject_is_refused(store):
    store.status_change("page", "draft")
    store.status_change("other", "review")
    refused_with(store, FROM_NOT_HEAD, lambda: store.status_change("page", "done", from_="review"))


def test_a_given_from_is_checked_through_every_way_to_append(store):
    head = store.status_change("page", "draft")
    refused_with(
        store,
        FROM_NOT_HEAD,
        lambda: store.append(
            "StatusChange", subject="page", to="done", from_="review", after=[head.id]
        ),
    )
    ok = store.append("StatusChange", subject="page", to="done", from_="draft", after=[head.id])
    assert ok["from"] == "draft"


# ---------------------------------------------------------------- no from on a subject with a head


def test_no_from_on_a_subject_with_a_head_is_refused(store):
    head = store.status_change("page", "draft")
    err = refused_with(
        store,
        FROM_MISSING,
        lambda: store.append("StatusChange", subject="page", to="done", after=[head.id]),
    )
    assert err.detail == {"subject": "page", "heads": ["draft"]}


def test_status_change_with_no_from_on_one_head_is_refused_there_is_no_fill(store):
    """A caller with a stale view that omits `from` must not silently record the move from the current head."""
    store.status_change("page", "draft")
    err = refused_with(store, FROM_MISSING, lambda: store.status_change("page", "done"))
    assert err.detail == {"subject": "page", "heads": ["draft"]}
    assert store.status_change("page", "done", from_="draft")["from"] == "draft"


def test_status_change_with_no_from_under_a_renamed_name_with_a_head_is_refused(store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    refused_with(store, FROM_MISSING, lambda: store.status_change("new", "done"))


def test_the_stale_view_two_clones(store, make_store):
    """A moves s1 to s2; B, which last saw s1, calls with `from` s1 after merging: refused, whatever B passes."""
    store.status_change("page", "s1")
    b = make_store(name="clone-b")
    shutil.copytree(store.directory, b.directory, dirs_exist_ok=True)
    moved = store.status_change("page", "s2", from_="s1")
    shutil.copy(store.directory / f"{moved.id}.ttl", b.directory / f"{moved.id}.ttl")  # the merge
    err = refused_with(b, FROM_NOT_HEAD, lambda: b.status_change("page", "s3", from_="s1"))
    assert err.detail == {"subject": "page", "from": "s1", "heads": ["s2"]}
    refused_with(b, FROM_MISSING, lambda: b.status_change("page", "s3"))
    assert b.status_change("page", "s3", from_="s2")["from"] == "s2"


# ---------------------------------------------------------------- the carries chain


def test_a_from_under_a_renamed_name_is_checked_against_the_old_names_head(store):
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    refused_with(store, FROM_NOT_HEAD, lambda: store.status_change("new", "done", from_="review"))
    change = store.status_change("new", "done", from_="draft")
    assert change["from"] == "draft"


def test_a_from_along_a_chain_of_renamings_is_the_head_of_the_first_name(store):
    store.status_change("a", "draft")
    store.append("Renaming", from_="a", to="b", how=CARRIES)
    store.status_change("b", "review", from_="draft")
    store.append("Renaming", from_="b", to="c", how=CARRIES)
    refused_with(store, FROM_NOT_HEAD, lambda: store.status_change("c", "done", from_="draft"))
    assert store.status_change("c", "done", from_="review")["from"] == "review"


def test_no_from_under_a_renamed_name_whose_old_name_has_a_head_is_refused(store):
    old = store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    refused_with(
        store,
        FROM_MISSING,
        lambda: store.append("StatusChange", subject="new", to="done", after=[old.id]),
    )


def test_a_renamed_name_with_no_history_takes_a_first_record_with_no_from(store):
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    assert "from" not in store.status_change("new", "draft").fields


# ---------------------------------------------------------------- a fork


def fork(store, make_store):
    store.status_change("page", "draft")
    make_fork(make_store, store, "page", "done", "review")
    heads = [r for r in store.records() if r["subject"] == "page" and r["to"] != "draft"]
    assert len(heads) == 2
    return heads


@pytest.mark.parametrize("taken", ["done", "review"])
def test_a_fork_takes_a_from_equal_to_any_one_heads_to(store, make_store, taken):
    heads = fork(store, make_store)
    change = store.status_change("page", "archived", from_=taken)
    assert change["from"] == taken
    assert set(change["after"]) == {h.id for h in heads}


def test_a_fork_change_follows_every_head_and_clears_the_fork(store, make_store):
    heads = fork(store, make_store)
    change = store.status_change("page", "archived", from_="done")
    assert set(change["after"]) == {h.id for h in heads}, "the change follows every head, as before"
    from byoo.records.reconcile import heads_of

    assert [r.id for r in heads_of(store.records(), "page")] == [change.id]


def test_a_fork_refuses_a_from_that_is_no_heads_to(store, make_store):
    fork(store, make_store)
    err = refused_with(
        store, FROM_NOT_HEAD, lambda: store.status_change("page", "archived", from_="draft")
    )
    assert err.detail["heads"] == ["done", "review"]


def test_a_fork_with_no_from_is_refused(store, make_store):
    fork(store, make_store)
    refused_with(store, FROM_MISSING, lambda: store.status_change("page", "archived"))
