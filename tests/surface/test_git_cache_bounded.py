"""The git store's two in-memory caches, the blobs it has read or written and the records it has parsed, are
bounded by a count and by the bytes held, and least recently used goes first. An evicted entry is read again
from the repository, so every read gives what it gave before; a blob over the byte cap is returned and not kept.

Each test sets small caps (the module's constants, read when a store is made) and drives a real store over a
real repository, by the store's own write (`surface.start`) and its own reads (`_contents`, `_parse`).
"""

from __future__ import annotations

from pathlib import Path

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.session import Surface
from byoo_surface.stores import git
from byoo_surface.stores.git import SUFFIX, GitStore
from surface_kit import ANA, SEED, bindings_for, crates_installed, surface

from byoo.records import Record, to_turtle
from byoo.step import STEP_KINDS

INF = float("inf")


def _caps(
    monkeypatch, *, blob_count=10**6, blob_bytes=10**9, record_count=10**6, record_bytes=10**9
):
    for name, value in (
        ("BLOB_CACHE_COUNT", blob_count),
        ("BLOB_CACHE_BYTES", blob_bytes),
        ("RECORD_CACHE_COUNT", record_count),
        ("RECORD_CACHE_BYTES", record_bytes),
    ):
        monkeypatch.setattr(git, name, value, raising=False)


def _held(cache) -> float:
    """The bytes a cache says it holds (a cache that does not count them is held to be unbounded)."""
    return getattr(cache, "held", INF)


def _blobs(store: GitStore, tmp: Path, sizes: list[int]) -> tuple[object, list[str], list[bytes]]:
    repo = store.repository("i")
    contents = [bytes([65 + n % 26]) * size + str(n).encode() for n, size in enumerate(sizes)]
    scratch = tmp / "scratch"
    scratch.mkdir(exist_ok=True)
    return repo, repo.write_blobs(contents, scratch), contents


def _record_files(count: int, size: int = 1) -> dict[str, str]:
    """path -> turtle text of `count` records of about `size` bytes of text each."""
    out = {}
    for n in range(count):
        record = Record("SignOff", {"over": f"over-{n}-" + "x" * size})
        out[f"records/{record.id}{SUFFIX}"] = to_turtle(record, STEP_KINDS)
    return out


def _written(store: GitStore, tmp: Path, files: dict[str, str]) -> dict[str, str]:
    """path -> blob id, the files written to the store's repository."""
    repo = store.repository("i")
    scratch = tmp / "scratch"
    scratch.mkdir(exist_ok=True)
    ids = repo.write_blobs([t.encode() for t in files.values()], scratch)
    return dict(zip(files, ids, strict=True))


def test_blob_reads_stop_at_the_count(monkeypatch, tmp_path):
    _caps(monkeypatch, blob_count=3)
    store = GitStore(tmp_path / "repos")
    repo, oids, contents = _blobs(store, tmp_path, [10] * 8)
    for oid, content in zip(oids, contents, strict=True):
        assert store._contents(repo, [oid]) == {oid: content}
        assert len(store._held_blobs) <= 3
    assert len(store._held_blobs) == 3
    # everything read before is read again, as it was, whether it was kept or not
    assert store._contents(repo, oids) == dict(zip(oids, contents, strict=True))
    assert len(store._held_blobs) <= 3


def test_blob_reads_stop_at_the_bytes(monkeypatch, tmp_path):
    _caps(monkeypatch, blob_bytes=250)
    store = GitStore(tmp_path / "repos")
    repo, oids, contents = _blobs(store, tmp_path, [100] * 6)
    for oid, content in zip(oids, contents, strict=True):
        assert store._contents(repo, [oid]) == {oid: content}
        assert _held(store._held_blobs) <= 250
    assert len(store._held_blobs) == 2  # 101 bytes each: two fit, three do not
    assert store._contents(repo, oids) == dict(zip(oids, contents, strict=True))
    assert _held(store._held_blobs) <= 250


def test_one_read_of_more_than_the_cap_returns_all_of_it(monkeypatch, tmp_path):
    _caps(monkeypatch, blob_count=2)
    store = GitStore(tmp_path / "repos")
    repo, oids, contents = _blobs(store, tmp_path, [10] * 6)
    assert store._contents(repo, oids) == dict(zip(oids, contents, strict=True))
    assert len(store._held_blobs) <= 2


def test_a_blob_over_the_byte_cap_is_returned_and_not_kept(monkeypatch, tmp_path):
    _caps(monkeypatch, blob_bytes=200)
    store = GitStore(tmp_path / "repos")
    repo, oids, contents = _blobs(store, tmp_path, [50, 500])
    small, big = oids
    assert store._contents(repo, [small]) == {small: contents[0]}
    assert store._contents(repo, [big]) == {big: contents[1]}
    assert store._contents(repo, [big]) == {big: contents[1]}
    assert _held(store._held_blobs) <= 200
    assert len(store._held_blobs) == 1  # the small one is still held: the big one evicted nothing


def test_the_least_recently_used_blob_goes_first(monkeypatch, tmp_path):
    _caps(monkeypatch, blob_count=3)
    store = GitStore(tmp_path / "repos")
    repo, oids, _kept = _blobs(store, tmp_path, [10] * 5)
    a, b, c, d, _ = oids
    store._contents(repo, [a, b, c])
    store._contents(repo, [a])  # a is used again: b is now the oldest
    store._contents(repo, [d])
    assert len(store._held_blobs) <= 3
    with store._lock:
        kept = [oid for oid in oids if store._held_blobs.get(oid) is not None]
    assert kept == [a, c, d]


def _start(root: Path) -> tuple[GitStore, Surface]:
    store = GitStore(root / "repos")
    s = surface(crates_installed(), bindings=bindings_for("crates", "i1"), store=store)
    got = ops.start(s.session(ANA, "i1"), "crates", "first", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    return store, s


def test_the_store_s_own_write_stops_at_the_count_and_the_bytes(monkeypatch, tmp_path):
    _caps(monkeypatch)
    free, _ = _start(tmp_path / "free")
    total = sum(len(b) for b in _all(free))
    assert len(free._held_blobs) >= 2, "the first state writes a stage and at least one form file"

    _caps(monkeypatch, blob_count=1)
    counted, _ = _start(tmp_path / "counted")
    assert len(counted._held_blobs) <= 1

    _caps(monkeypatch, blob_bytes=total // 2)
    sized, _ = _start(tmp_path / "sized")
    assert _held(sized._held_blobs) <= total // 2


def _all(store: GitStore) -> list[bytes]:
    """Every blob the store holds (whatever the cache is made of)."""
    cache = store._held_blobs
    items = getattr(cache, "_items", None)
    return [v for v, _ in items.values()] if items is not None else list(cache.values())


def test_the_state_reads_back_the_same_after_its_blobs_were_evicted(monkeypatch, tmp_path):
    _caps(monkeypatch, blob_count=1)
    store, s = _start(tmp_path)
    assert len(store._held_blobs) <= 1
    read = ops.state(s.session(ANA, "i1"))
    assert len(store._held_blobs) <= 1
    # a second store over the same repositories holds nothing yet: it reads every file from them
    fresh = surface(
        crates_installed(),
        bindings=bindings_for("crates", "i1"),
        store=GitStore(tmp_path / "repos"),
    )
    assert ops.state(fresh.session(ANA, "i1")) == read
    assert ops.state(s.session(ANA, "i1")) == read


def test_parsed_records_stop_at_the_count(monkeypatch, tmp_path):
    _caps(monkeypatch, record_count=3)
    store = GitStore(tmp_path / "repos")
    files = _record_files(8)
    ids = _written(store, tmp_path, files)
    repo = store.repository("i")
    whole, problems = store._parse(repo, ids)
    assert problems == () and len(whole) == 8
    assert len(store._parsed) <= 3
    for path, oid in ids.items():
        one, problems = store._parse(repo, {path: oid})
        assert problems == () and len(one) == 1
        assert len(store._parsed) <= 3
    again, problems = store._parse(repo, ids)
    assert problems == () and again == whole
    assert len(store._parsed) <= 3


def test_parsed_records_stop_at_the_bytes_of_their_text(monkeypatch, tmp_path):
    files = _record_files(6, size=300)
    each = max(len(t.encode()) for t in files.values())
    _caps(monkeypatch, record_bytes=2 * each + each // 2)
    store = GitStore(tmp_path / "repos")
    ids = _written(store, tmp_path, files)
    repo = store.repository("i")
    whole, problems = store._parse(repo, ids)
    assert problems == () and len(whole) == 6
    for path, oid in ids.items():
        store._parse(repo, {path: oid})
        assert _held(store._parsed) <= 2 * each + each // 2
    assert len(store._parsed) == 2
    again, _ = store._parse(repo, ids)
    assert again == whole


def test_a_record_file_over_the_byte_cap_is_parsed_and_not_kept(monkeypatch, tmp_path):
    files = _record_files(1, size=2000)
    _caps(monkeypatch, record_bytes=500)
    store = GitStore(tmp_path / "repos")
    ids = _written(store, tmp_path, files)
    repo = store.repository("i")
    found, problems = store._parse(repo, ids)
    assert problems == () and len(found) == 1
    assert len(store._parsed) == 0 and _held(store._parsed) == 0


def test_the_least_recently_used_record_goes_first(monkeypatch, tmp_path):
    _caps(monkeypatch, record_count=3)
    store = GitStore(tmp_path / "repos")
    files = _record_files(5)
    ids = _written(store, tmp_path, files)
    repo = store.repository("i")
    (pa, a), (pb, b), (pc, c), (pd, d), _ = ids.items()
    store._parse(repo, {pa: a, pb: b, pc: c})
    store._parse(repo, {pa: a})
    store._parse(repo, {pd: d})
    assert len(store._parsed) <= 3
    missing = object()
    with store._lock:
        kept = [oid for oid in ids.values() if store._parsed.get(oid, missing) is not missing]
    assert kept == [a, c, d]


def test_an_unreadable_record_file_is_a_problem_every_time(monkeypatch, tmp_path):
    _caps(monkeypatch, record_count=1)
    store = GitStore(tmp_path / "repos")
    repo = store.repository("i")
    ids = _written(store, tmp_path, {f"records/x{SUFFIX}": "not a record"})
    for _ in range(3):
        found, problems = store._parse(repo, ids)
        assert found == () and problems == (("altered", f"records/x{SUFFIX}"),)


@pytest.mark.parametrize(
    "name", ["BLOB_CACHE_COUNT", "BLOB_CACHE_BYTES", "RECORD_CACHE_COUNT", "RECORD_CACHE_BYTES"]
)
def test_the_caps_are_named_constants(name):
    assert getattr(git, name, 0) > 0
