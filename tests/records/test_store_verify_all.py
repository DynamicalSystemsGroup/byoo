"""WP5d-F2 (2): every append verifies the store's integrity first, whatever the kind.

A kind that reads no other record (a sign-off, a waiver, a renaming) used to append to an altered store; only
kinds that read the held records noticed. Now `append_record` loads and verifies the store before it checks,
hooks or writes anything, for every kind and every entry point; the one load serves the checks too. The tests
run over the kind registry, so a kind added to it is covered without a line here: a kind whose required fields
this builder cannot fill makes the test fail, which is the prompt to teach the builder.
"""

from __future__ import annotations

import pytest

from byoo.records import KINDS, FieldType, Record, RecordStore, StoreError
from byoo.records.kinds import AlteredRecord

KIND_NAMES = KINDS.names()
STAMP = {"at": "2026-03-01T00:00:00+00:00", "by": "alice"}


def fields_for(store, kind: str, tag: str = "t") -> dict:
    """Valid fields for one record of `kind`; a field that refers to a kind gets a record of it appended first."""
    out: dict = {}
    for name, spec in KINDS[kind].required.items():
        if spec.type is FieldType.TEXT:
            out[name] = min(spec.choices) if spec.choices else f"{name}-{tag}"
        elif spec.type is FieldType.ID:
            out[name] = store.append(spec.refers, **fields_for(store, spec.refers, tag + "r")).id
        elif spec.type is FieldType.IDS:
            out[name] = [store.append(spec.refers, **fields_for(store, spec.refers, tag + "r")).id]
        else:
            raise AssertionError(f"teach fields_for the field type of {kind}.{name}")
    return {k.removesuffix("_"): v for k, v in out.items()}


def snapshot(store) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(store.directory.glob("*"))}


def alter_bytes(store, victim: Record) -> None:
    path = store.directory / f"{victim.id}.ttl"
    path.write_bytes(path.read_bytes().replace(b'"alice"', b'"mallory"'))


def add_garbage(store, victim: Record) -> None:
    (store.directory / f"{victim.id}.ttl").write_text("this is not turtle", encoding="utf-8")


def add_foreign_file(store, victim: Record) -> None:
    (store.directory / "not-a-record-id.ttl").write_text("", encoding="utf-8")


DAMAGE = {"altered": alter_bytes, "unreadable": add_garbage, "foreign": add_foreign_file}


def via_append(store, kind, fields):
    return store.append(kind, **fields, **STAMP)


def via_append_record(store, kind, fields):
    return store.append_record(Record(kind, {**fields, **STAMP}))


ENTRY = {"append": via_append, "append_record": via_append_record}


@pytest.fixture
def victim(store):
    return store.append("SignOff", over="victim", **STAMP)


@pytest.mark.parametrize("kind", KIND_NAMES)
@pytest.mark.parametrize("entry", ENTRY)
def test_an_unaltered_store_appends_each_kind(store, victim, kind, entry):
    fields = fields_for(store, kind)
    record = ENTRY[entry](store, kind, fields)
    assert record.kind == kind
    assert record in store.records()


@pytest.mark.parametrize("kind", KIND_NAMES)
@pytest.mark.parametrize("entry", ENTRY)
@pytest.mark.parametrize("damage", DAMAGE)
def test_a_damaged_store_refuses_each_kind_and_writes_nothing(store, victim, kind, entry, damage):
    fields = fields_for(store, kind)  # the prerequisites go in while the store is sound
    DAMAGE[damage](store, victim)
    before = snapshot(store)
    with pytest.raises(StoreError) as err:
        ENTRY[entry](store, kind, fields)
    if damage == "altered":
        assert victim.id in str(err.value)
    assert snapshot(store) == before, "nothing is written to a store that does not verify"


def test_the_error_of_an_altered_store_is_the_one_the_reading_kinds_always_raised(store, victim):
    alter_bytes(store, victim)
    with pytest.raises(StoreError, match=victim.id):
        store.records()
    assert [p.kind for p in store.verify()] == ["altered"]
    with pytest.raises(StoreError, match=victim.id):
        store.append("Waiver", constraint="c", subject="s", justification="j", **STAMP)
    assert issubclass(AlteredRecord, StoreError)


def test_status_change_on_a_damaged_store_raises_the_same_error(store, victim):
    alter_bytes(store, victim)
    before = snapshot(store)
    with pytest.raises(StoreError):
        store.status_change("page", "draft")
    assert snapshot(store) == before


def test_the_check_comes_before_the_hooks_and_before_an_idempotent_return(make_store):
    calls = []
    store = make_store(hooks=[lambda record, st: calls.append(record.id)])
    store.append("SignOff", over="r", **STAMP)
    alter_bytes(store, store.append("SignOff", over="victim", **STAMP))
    calls.clear()
    with pytest.raises(StoreError):
        store.append("Waiver", constraint="c", subject="s", justification="j", **STAMP)
    with pytest.raises(StoreError):
        store.append(
            "SignOff", over="r", **STAMP
        )  # already held, bytes equal: still no quiet return
    assert calls == [], "no hook runs on a store that does not verify"


# ---------------------------------------------------------------- one load per append


class CountingStore(RecordStore):
    """Counts the loads: every read of the whole store goes through `records()`."""

    loads = 0

    def records(self):
        type(self).loads += 1
        return super().records()


@pytest.fixture
def counting(tmp_path, ticker):
    CountingStore.loads = 0
    return CountingStore(tmp_path / "counted", clock=ticker, actor=lambda: "alice")


@pytest.mark.parametrize("kind", KIND_NAMES)
@pytest.mark.parametrize("entry", ENTRY)
def test_an_append_loads_the_store_exactly_once(counting, kind, entry):
    """The verify is the one load: the reference checks reuse it, so a second `records()` in the path is a defect."""
    fields = fields_for(counting, kind)  # prerequisites first, not counted
    CountingStore.loads = 0
    ENTRY[entry](counting, kind, fields)
    assert CountingStore.loads == 1


def test_status_change_loads_twice_by_design_the_second_costs_only_file_stats(counting):
    """`status_change` reads the heads to fill `after` (load one), then appends, which verifies (load two). The
    second finds every record in the reader's cache, so it stats files and parses none."""
    counting.status_change("page", "draft")
    CountingStore.loads = 0
    counting.status_change("page", "done", from_="draft")
    assert CountingStore.loads == 2
