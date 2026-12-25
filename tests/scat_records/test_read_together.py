"""R-11 on SCAT's real sample vaults (WP5d-U10; work-packages/WP5d-scope-of-work.md, R-11): the engine reads the
vault and the records together.

(a) Through the status port: for each page of a sample vault with a store, `read_status` returns the head's `to`;
    a subject with no status change returns the declared fallback, marked as a fallback; a fork is not answered
    silently, it raises the fork's finding.
(b) As one graph: the structure export of the vault and the store join on the record's name, so "pages at status
    s that have a waiver" returns the expected pages. The expectation is computed from the pages themselves
    (`read_vault`), not from the join.
(c) The answers do not depend on the order in which the two are loaded (export first, store first, the records
    shuffled or in pieces) nor on the interpreter's hash seed (a process per seed).

The samples are the five real vaults under `packages/scat-tools`: the 13-page examples, the 36-page koi and the
three sub-vaults of node-pages (68, 71 and 71 pages), each copied to a scratch folder and adopted with the
injected actor and clock; no sample is written. The base's own tests of the same questions on a synthetic vault
are `tests/records/test_read_together.py` and `tests/records/test_port.py`.
"""

from __future__ import annotations

import random
import shutil
from dataclasses import dataclass
from pathlib import Path

import pytest
from adoptkit import ACTOR, SAMPLES, Ticker
from child import run_child
from scat_tools import rdf, records
from scat_tools.vault import read_vault

from byoo.records import (
    ForkFound,
    JoinedGraph,
    RecordsStatePort,
    RecordStatusReader,
    RecordStore,
    heads_of,
)
from byoo.records.view import ABOUT

VAULTS = [(label, sub) for label, (_source, subs, _n) in sorted(SAMPLES.items()) for sub in subs]
STATUSES = records.status_set()
INITIAL = records.initial_status()


@dataclass
class Real:
    """One adopted copy of a real vault: its root, its store, its export and its pages as `read_vault` has them."""

    root: Path
    store: RecordStore
    export: object
    pages: dict[str, str]
    """Page name to status, for the pages that carry one (what `VaultPages` hands over)."""
    contributors: frozenset[str]


def make_store(root: Path, ticker) -> RecordStore:
    return RecordStore(
        records.store_path(root), records.declaration(), actor=lambda: ACTOR, clock=ticker
    )


def copy_adopted(label: str, sub: str, tmp_path: Path, ticker) -> Real:
    source = SAMPLES[label][0]
    base = tmp_path / label
    shutil.copytree(source, base)
    root = base / sub if sub else base
    records.adopt(root, actor=ACTOR, clock=ticker)
    return describe(root, ticker)


def describe(root: Path, ticker) -> Real:
    vault = read_vault(root)
    return Real(
        root,
        make_store(root, ticker),
        rdf.build(root),
        {k: v for k, v in records.VaultPages(root).pages().items() if v is not None},
        frozenset(p.name for p in vault.pages if p.type == "contributor"),
    )


@pytest.fixture(
    scope="module", params=VAULTS, ids=[f"{label}:{sub or '.'}" for label, sub in VAULTS]
)
def master(request, tmp_path_factory) -> Real:
    """Each real vault adopted once per module (the adoption and the export are the slow part); the tests work on
    a copy of it."""
    label, sub = request.param
    return copy_adopted(label, sub, tmp_path_factory.mktemp(label), Ticker())


@pytest.fixture
def real(master, tmp_path) -> Real:
    """A copy of the adopted master with its own store object and a clock that starts after the adoption."""
    root = tmp_path / master.root.name
    shutil.copytree(master.root, root)
    later = Ticker("2026-12-21T12:00:00+00:00")
    return Real(root, make_store(root, later), master.export, master.pages, master.contributors)


def reader_of(real: Real) -> RecordStatusReader:
    return RecordStatusReader(real.store, fallback=INITIAL)


def joined(**kw) -> JoinedGraph:
    return JoinedGraph(name_of=records.node_name, status_predicate=rdf.SCAT.status, **kw)


def waive(real: Real, per_status: int = 3) -> dict[str, list[str]]:
    """Append one waiver to each of the first `per_status` pages (by name) at each status, contributors left out;
    returns the status to the names waived, as the pages say it (not as the join says it)."""
    chosen: dict[str, list[str]] = {}
    for status in STATUSES:
        names = sorted(
            n for n, s in real.pages.items() if s == status and n not in real.contributors
        )[:per_status]
        chosen[status] = names
        for name in names:
            real.store.append(
                "Waiver", constraint="c1", subject=name, justification="read together", by=ACTOR
            )
    return chosen


# ---------------------------------------------------------------------------------------------- (a) StatePort


def test_read_status_of_each_page_is_the_head_to_and_the_initial_pages_are_marked_fallbacks(real):
    held = real.store.records()
    reader = RecordStatusReader(
        held, fallback=INITIAL
    )  # records already loaded: nothing is read per page
    assert real.pages, "the sample has pages that carry a status"
    fallbacks = 0
    for name, status in real.pages.items():
        marked = reader.read_status_marked(name)
        assert marked.status == status, name
        assert reader.read_status(name) == status
        heads = heads_of(held, name)
        if heads:
            assert (marked.source, str(heads[0]["to"])) == ("record", status), name
        else:
            assert (marked.source, marked.is_fallback) == ("fallback", True), name
            fallbacks += 1
    assert fallbacks == sum(1 for s in real.pages.values() if s == INITIAL)
    assert fallbacks == len(real.pages) - len({r["subject"] for r in held})
    # the same through the store, for the first, the last and a middle page (each read loads the store)
    from_store = reader_of(real)
    names = sorted(real.pages)
    for name in (names[0], names[len(names) // 2], names[-1]):
        assert from_store.read_status(name) == real.pages[name]


def test_the_examples_vault_has_a_page_with_no_status_change_that_reads_as_the_marked_fallback(
    tmp_path, ticker
):
    real = copy_adopted("examples", "", tmp_path, ticker)
    (stub,) = [n for n, s in real.pages.items() if s == INITIAL]
    assert heads_of(real.store.records(), stub) == ()
    marked = reader_of(real).read_status_marked(stub)
    assert (marked.status, marked.source) == (INITIAL, "fallback")


def test_a_name_that_is_no_page_reads_as_the_declared_fallback_marked_and_none_without_one(real):
    marked = reader_of(real).read_status_marked("no-such-page-anywhere")
    assert (marked.status, marked.source) == (INITIAL, "fallback")
    bare = RecordStatusReader(real.store)
    assert bare.read_status_marked("no-such-page-anywhere").status is None
    assert bare.read_status_marked("no-such-page-anywhere").is_fallback


def test_a_fork_is_not_answered_silently_read_status_raises_the_forks_finding(real, tmp_path):
    name = min(n for n, s in real.pages.items() if s != INITIAL)
    (head,) = heads_of(real.store.records(), name)
    side = make_store(tmp_path / "side-clone-root", Ticker("2026-12-22T10:00:00+00:00"))
    shutil.copytree(real.store.directory, side.directory, dirs_exist_ok=True)
    first, second = [s for s in STATUSES if s != real.pages[name]]
    kept = real.store.status_change(name, first, from_=str(head["to"]), by=ACTOR)
    other = side.status_change(name, second, from_=str(head["to"]), by="other")
    shutil.copy(side.directory / f"{other.id}.ttl", real.store.directory / f"{other.id}.ttl")

    reader = reader_of(real)
    with pytest.raises(ForkFound) as caught:
        reader.read_status(name)
    finding = caught.value.finding
    assert (finding.kind, finding.subject) == ("fork", name)
    assert finding.records == tuple(sorted((kept.id, other.id)))
    assert finding.found == f"2 heads, to {sorted((first, second))}"
    with pytest.raises(ForkFound):
        reader.read_status_marked(name)
    # the fork does not touch the other pages' answers
    held = real.store.records()
    from_held = RecordStatusReader(held, fallback=INITIAL)
    for other_name, status in real.pages.items():
        if other_name != name:
            assert from_held.read_status(other_name) == status
    with pytest.raises(ForkFound):
        from_held.read_status(name)
    # and reconciliation names the same fork, once, for the same page (the page file is unchanged)
    assert [(f.kind, f.subject) for f in records.reconcile(real.root)] == [("fork", name)]


def test_an_ordinary_second_status_change_is_read_as_its_to_not_the_from_and_not_a_fallback(real):
    """Every head after adoption is a first record (no `from`); here a page gets a second change, `from` the head's
    `to`, to a different status, and the status reads as the new `to`."""
    name = min(n for n, s in real.pages.items() if s != INITIAL)
    old = real.pages[name]
    new = next(s for s in STATUSES if s not in (old, INITIAL))
    (head,) = heads_of(real.store.records(), name)
    second = real.store.status_change(name, new, from_=str(head["to"]), by=ACTOR)
    assert (second["from"], second["to"]) == (old, new)
    for source in (real.store, tuple(real.store.records())):
        marked = RecordStatusReader(source, fallback=INITIAL).read_status_marked(name)
        assert (marked.status, marked.source, marked.is_fallback) == (new, "record", False)
    # and the move back reads as the earlier status again: the head is the last change, not the first
    real.store.status_change(name, old, from_=new, by=ACTOR)
    assert reader_of(real).read_status(name) == old


class _Inner:
    """The port the records port wraps: it answers a status of its own (never the right one) so that a status
    taken from it and not from the records shows."""

    def read_stage(self) -> str:
        return "inner-stage"

    def write_stage(self, stage: str) -> None:
        pass

    def read_status(self, record: str) -> str | None:
        return "inner-status"

    def records_of(self, record_type: str) -> tuple[str, ...]:
        return ("inner-record",)

    def acting_role(self) -> str:
        return "inner-role"


def port_of(real: Real) -> RecordsStatePort:
    return RecordsStatePort(RecordStatusReader(real.store, fallback=INITIAL), _Inner())


def test_through_the_state_port_each_page_reads_the_head_to_or_the_marked_fallback(real):
    port = port_of(real)
    held = real.store.records()
    names = sorted(real.pages)
    recorded = {str(r["subject"]) for r in held}
    for name in (names[0], names[len(names) // 2], names[-1]):
        assert port.read_status(name) == real.pages[name] != "inner-status"
        marked = port.read_status_marked(name)
        assert (marked.status, marked.source) == (
            real.pages[name],
            "record" if name in recorded else "fallback",
        )
    stubs = sorted(n for n, s in real.pages.items() if s == INITIAL)
    for name in stubs[:2]:
        marked = port.read_status_marked(name)
        assert (marked.status, marked.source, marked.is_fallback) == (INITIAL, "fallback", True)
        assert port.read_status(name) == INITIAL
    unknown = port.read_status_marked("no-such-page-anywhere")
    assert (unknown.status, unknown.source) == (INITIAL, "fallback")
    # the rest of the port is the inner port's (the base holds no state of its own)
    assert (port.read_stage(), port.acting_role(), port.records_of("x")) == (
        "inner-stage",
        "inner-role",
        ("inner-record",),
    )


def test_through_the_state_port_an_ordinary_second_change_reads_as_its_to(real):
    name = min(n for n, s in real.pages.items() if s != INITIAL)
    new = next(s for s in STATUSES if s not in (real.pages[name], INITIAL))
    (head,) = heads_of(real.store.records(), name)
    real.store.status_change(name, new, from_=str(head["to"]), by=ACTOR)
    port = port_of(real)
    assert port.read_status(name) == new
    assert port.read_status_marked(name).source == "record"


def test_through_the_state_port_a_fork_raises_the_finding_and_is_not_answered(real, tmp_path):
    name = min(n for n, s in real.pages.items() if s != INITIAL)
    (head,) = heads_of(real.store.records(), name)
    side = make_store(tmp_path / "side-clone-root", Ticker("2026-12-22T10:00:00+00:00"))
    shutil.copytree(real.store.directory, side.directory, dirs_exist_ok=True)
    first, second = [s for s in STATUSES if s != real.pages[name]]
    kept = real.store.status_change(name, first, from_=str(head["to"]), by=ACTOR)
    other = side.status_change(name, second, from_=str(head["to"]), by="other")
    shutil.copy(side.directory / f"{other.id}.ttl", real.store.directory / f"{other.id}.ttl")
    port = port_of(real)
    for read in (port.read_status, port.read_status_marked):
        with pytest.raises(ForkFound) as caught:
            read(name)
        assert (caught.value.finding.kind, caught.value.finding.subject) == ("fork", name)
        assert caught.value.finding.records == tuple(sorted((kept.id, other.id)))
    other_page = next(n for n in sorted(real.pages) if n != name)
    assert port.read_status(other_page) == real.pages[other_page]


# ------------------------------------------------------------------------------------------- (b) as one graph


def test_pages_at_a_status_that_have_a_waiver_are_exactly_the_pages_waived_at_that_status(real):
    waived = waive(real)
    assert any(waived.values())
    j = joined()
    j.load_export(real.export)
    j.load_records(real.store.records())
    everywhere = sorted(n for names in waived.values() for n in names)
    assert len(everywhere) == len(set(everywhere)), "each page is waived once at most"
    for status in STATUSES:
        answer = j.pages_at_status(status, with_record="Waiver")
        assert sorted(records.node_name(n) for n in answer) == sorted(waived[status]), status
        assert list(answer) == sorted(answer)
        # the nodes are the export's nodes of the pages, not invented ones
        assert all((n, rdf.SCAT.status, None) in real.export for n in answer)
        # without the record question: every page at the status that the export writes a node for
        at = {n for n, s in real.pages.items() if s == status and n not in real.contributors}
        assert {records.node_name(n) for n in j.pages_at_status(status)} == at, status
    assert j.pages_at_status("done", with_record="SignOff") == ()
    assert j.pages_at_status("no-such-status", with_record="Waiver") == ()


def test_a_page_waived_twice_is_one_answer_and_a_waiver_of_another_page_does_not_leak(real):
    name = min(n for n, s in real.pages.items() if n not in real.contributors)
    status = real.pages[name]
    for why in ("first", "second"):
        real.store.append("Waiver", constraint="c1", subject=name, justification=why, by=ACTOR)
    j = joined()
    j.load_export(real.export)
    j.load_records(real.store.records())
    assert [records.node_name(n) for n in j.pages_at_status(status, with_record="Waiver")] == [name]
    for other in STATUSES:
        if other != status:
            assert j.pages_at_status(other, with_record="Waiver") == ()


def test_a_contributor_page_is_in_no_status_answer_and_is_listed_unjoined(real):
    """A contributor page has no node in the export (docs/records-store.md): its records stay names."""
    if not real.contributors:
        assert joined_of(real).unjoined() == ()
        return
    for name in sorted(real.contributors):
        real.store.append(
            "Waiver", constraint="c1", subject=name, justification="contributor", by=ACTOR
        )
    j = joined_of(real)
    assert set(j.unjoined()) == set(real.contributors)
    for status in STATUSES:
        assert j.pages_at_status(status, with_record="Waiver") == ()


def joined_of(real: Real) -> JoinedGraph:
    j = joined()
    j.load_export(real.export)
    j.load_records(real.store.records())
    return j


def test_every_record_of_a_page_joins_to_that_pages_node(real):
    waive(real)
    j = joined_of(real)
    named = [r for r in real.store.records() if r.kind in ("StatusChange", "Waiver")]
    joinable = [r for r in named if str(r["subject"]) not in real.contributors]
    about = {
        (str(s).rsplit("/", 1)[-1], records.node_name(o)) for s, o in j.graph.subject_objects(ABOUT)
    }
    assert about == {(r.id, str(r["subject"])) for r in joinable}


# ---------------------------------------------------------------------------------------- (c) order of loading


def answers(j: JoinedGraph) -> tuple:
    return (
        tuple((s, j.pages_at_status(s, with_record="Waiver")) for s in STATUSES),
        tuple((s, j.pages_at_status(s)) for s in STATUSES),
        j.unjoined(),
        frozenset(j.graph),
    )


def test_the_answers_do_not_depend_on_what_is_loaded_first_or_the_order_of_the_records(real):
    waive(real)
    recs = list(real.store.records())
    expected = answers(joined_of(real))
    assert any(expected[0][i][1] for i in range(len(STATUSES)))
    for seed in range(4):
        shuffled = list(recs)
        random.Random(seed).shuffle(shuffled)
        for export_first in (True, False):
            j = joined()
            if export_first:
                j.load_export(real.export)
                j.load_records(shuffled)
            else:
                j.load_records(shuffled)
                j.load_export(real.export)
            assert answers(j) == expected, (seed, export_first)
    # records in pieces around the export, and the whole twice (a record loaded again changes nothing)
    pieces = joined()
    cut = len(recs) // 3
    pieces.load_records(recs[cut:])
    pieces.load_export(real.export)
    pieces.load_records(recs[:cut])
    assert answers(pieces) == expected
    pieces.load_records(recs)  # the whole again: a record loaded twice changes nothing
    assert answers(pieces) == expected
    # the store's own constructor: the same graph as loading by hand
    assert answers(JoinedGraph.from_store(real.store, real.export, **KW)) == expected


KW = {"name_of": records.node_name, "status_predicate": rdf.SCAT.status}

_HASH_SCRIPT = """
import hashlib, json, sys
from scat_tools import rdf, records
from byoo.records import JoinedGraph, RecordStore
root = sys.argv[1]
store = RecordStore(records.store_path(root), records.declaration())
j = JoinedGraph(name_of=records.node_name, status_predicate=rdf.SCAT.status)
j.load_records(store.records())
j.load_export(rdf.build(root))
nt = sorted(j.graph.serialize(format="nt").splitlines())
print(json.dumps({
    "answers": {s: [str(n) for n in j.pages_at_status(s, with_record="Waiver")] for s in records.status_set()},
    "unjoined": list(j.unjoined()),
    "graph": hashlib.sha256("\\n".join(nt).encode()).hexdigest(),
}))
"""


def test_the_answers_are_the_same_under_different_hash_seeds(tmp_path, ticker):
    """One process per `PYTHONHASHSEED`, on the examples vault (every process imports SCAT and rdflib, so the
    larger vaults are left to the in-process order tests above)."""
    real = copy_adopted("examples", "", tmp_path, ticker)
    waive(real)
    in_process = joined_of(real)
    expected = {
        "answers": {
            s: [str(n) for n in in_process.pages_at_status(s, with_record="Waiver")]
            for s in STATUSES
        },
        "unjoined": list(in_process.unjoined()),
    }
    assert any(expected["answers"].values())
    graphs = set()
    for seed in ("0", "1", "2"):
        done = run_child(
            _HASH_SCRIPT,
            args=[str(real.root)],
            cwd=tmp_path,
            env={"PYTHONHASHSEED": seed, "PATH": ""},
        )
        assert done.outcome == "ok", done.stderr
        # the one JSON line is the whole of the output, as when the output was read whole
        assert "\n" not in done.stdout.strip(), done.stderr
        got = done.data
        assert got["answers"] == expected["answers"], seed
        assert got["unjoined"] == expected["unjoined"], seed
        graphs.add(got["graph"])
    assert len(graphs) == 1, "the serialised graph is the same under every hash seed"
