"""R-3: records are append-only. Earlier records stay; the interface has no edit or remove; a since-check."""

from __future__ import annotations

import random
import shutil

import pytest

import byoo.records as records_api
from byoo.records import CARRIES, RecordStore, StoreError
from byoo.records.reconcile import Names, heads_of

FORBIDDEN = (
    "update",
    "edit",
    "remove",
    "delete",
    "discard",
    "pop",
    "clear",
    "replace",
    "amend",
    "revoke",
    "set",
    "write",
    "unlink",
)


def snapshot(store: RecordStore) -> dict[str, bytes]:
    return {p.stem: p.read_bytes() for p in store.directory.glob("*.ttl")}


def random_append(store: RecordStore, rng: random.Random) -> None:
    kind = rng.choice(
        ["StatusChange", "StatusChange", "Waiver", "SignOff", "Participation", "Renaming"]
    )
    subject = f"r-{rng.randrange(4)}"
    if kind == "StatusChange":
        # a name a `carries` renaming left takes no status change (WP5d-F1): write under the name that carries it
        subject = Names(store.records()).resolve(subject)
        heads = heads_of(store.records(), subject)
        # `from` is the `to` of a current head; renamings can join two histories into a fork, and then any one
        # head's `to` will do
        named = str(heads[0]["to"]) if heads else None
        store.status_change(
            subject, rng.choice(["a", "b", "c"]), from_=named, reason=rng.choice([None, "why"])
        )
    elif kind == "Waiver":
        store.append(
            kind,
            constraint=f"c-{rng.randrange(3)}",
            subject=subject,
            justification=rng.choice(["x", "y"]),
        )
    elif kind == "SignOff":
        store.append(kind, over=subject)
    elif kind == "Participation":
        so = [r for r in store.records() if r.kind == "SignOff"]
        if not so:
            store.append("SignOff", over=subject)
            return
        store.append(
            kind,
            signoff=rng.choice(so).id,
            who=rng.choice("abc"),
            role=rng.choice(["author", "reviewer"]),
        )
    else:
        store.append(kind, **{"from": subject}, to=f"r-{rng.randrange(9)}", how=CARRIES)


@pytest.mark.parametrize("seed", range(12))
def test_earlier_records_are_a_subset_of_later_records_and_unchanged(make_store, seed):
    store = make_store()
    rng = random.Random(seed)
    for _ in range(25):
        before_files = snapshot(store)
        before = {r.id: r for r in store.records()}
        random_append(store, rng)
        after_files = snapshot(store)
        after = {r.id: r for r in store.records()}
        assert set(before) <= set(after)
        assert all(after[i] == r for i, r in before.items())
        assert all(after_files[i] == b for i, b in before_files.items())
        assert not store.check_since(before_dir(store, before_files))


def before_dir(store, files):
    """Materialise an earlier copy of the store from a snapshot."""
    earlier = store.directory.parent / f"earlier-{len(files)}"
    if not earlier.exists():
        earlier.mkdir()
        for name, data in files.items():
            (earlier / f"{name}.ttl").write_bytes(data)
    return RecordStore(earlier)


def test_the_public_interface_has_no_edit_or_remove(store):
    names = {n for n in dir(store) if not n.startswith("_")}
    names |= {n for n in dir(records_api) if not n.startswith("_")}
    hits = {n for n in names for f in FORBIDDEN if f in n.lower()}
    assert hits == set(), sorted(hits)
    for dunder in ("__setitem__", "__delitem__"):
        assert not hasattr(store, dunder)


def test_appending_the_same_record_again_changes_nothing(store):
    r = store.append("SignOff", over="r", at="2026-01-01T00:00:00+00:00")
    before = snapshot(store)
    again = store.append("SignOff", over="r", at="2026-01-01T00:00:00+00:00")
    assert again == r
    assert snapshot(store) == before
    assert len(store.records()) == 1


def test_a_seeded_removal_in_a_scratch_copy_fails_the_since_check(store, tmp_path):
    for i in range(5):
        store.append("SignOff", over=f"r-{i}")
    earlier = tmp_path / "earlier"
    shutil.copytree(store.directory, earlier)
    store.append("SignOff", over="r-new")
    assert store.check_since(RecordStore(earlier)) == ()
    victim = sorted(earlier.glob("*.ttl"))[2]
    scratch = tmp_path / "scratch"
    shutil.copytree(store.directory, scratch)
    (scratch / victim.name).unlink()
    problems = RecordStore(scratch).check_since(RecordStore(earlier))
    assert [(p.kind, p.record_id) for p in problems] == [("removed", victim.stem)]


def test_a_changed_record_fails_the_since_check_and_verify(store, tmp_path):
    r = store.append("Waiver", constraint="c", subject="s", justification="original")
    earlier = tmp_path / "earlier"
    shutil.copytree(store.directory, earlier)
    path = store.directory / f"{r.id}.ttl"
    path.write_text(path.read_text().replace("original", "edited"), encoding="utf-8")
    kinds = {p.kind for p in store.check_since(RecordStore(earlier))}
    assert kinds == {"changed"}
    assert {p.kind for p in store.verify()} == {"altered"}
    with pytest.raises(StoreError, match="altered"):
        store.records()


def test_a_colliding_file_is_never_overwritten(store):
    r = store.append("SignOff", over="r", at="2026-01-01T00:00:00+00:00")
    path = store.directory / f"{r.id}.ttl"
    path.write_text(path.read_text() + "\n# stray\n", encoding="utf-8")
    kept = path.read_bytes()
    with pytest.raises(StoreError):
        store.append("SignOff", over="r", at="2026-01-01T00:00:00+00:00")
    assert path.read_bytes() == kept
