"""R-11 (b) and (c): the engine reads the vault and the records together, as one graph (WP5d-U5).

The vault's structure export and the store's records join on the record's name, so "pages at status s that
have a waiver" is one query over both. The synthetic vault here is built in the test: pages of two types and a
third type the export does not write as a node (a contributor), with a `status` predicate of the test's own.
The base asks the pairing only for what is its own: how an export node is named (`name_of`) and which predicate
holds the page status.
"""

from __future__ import annotations

import random

from rdflib import RDF, Graph, Literal, Namespace

from byoo.records import CARRIES, RETIRES, JoinedGraph, RecordStore, names_of

T = Namespace("urn:test:vault/")
VOCAB = Namespace("urn:test:vocab#")

PAGES = {  # name: (type, status)
    "alpha": ("note", "done"),
    "beta": ("note", "done"),
    "gamma": ("note", "draft"),
    "delta": ("task", "done"),
    "epsilon": ("task", "draft"),
}


def name_of(node):
    parts = str(node).removeprefix(str(T)).split("/")
    return parts[-1] if str(node).startswith(str(T)) and len(parts) == 2 else None


def node(name):
    return T[f"{PAGES[name][0]}/{name}"]


def export() -> Graph:
    g = Graph()
    for name, (kind, status) in PAGES.items():
        g.add((node(name), RDF.type, VOCAB[kind]))
        g.add((node(name), VOCAB.status, VOCAB[status]))
    g.add((T["category/themes"], RDF.type, VOCAB.category))  # a node that is not a page of a record
    return g


def joined() -> JoinedGraph:
    return JoinedGraph(name_of=name_of, status_predicate=VOCAB.status)


def fill(store: RecordStore) -> None:
    store.status_change("alpha", "done")
    store.status_change("beta", "done")
    store.status_change("gamma", "draft")
    store.status_change("delta", "done")
    store.append("Waiver", constraint="c1", subject="alpha", justification="j")
    store.append("Waiver", constraint="c2", subject="gamma", justification="j")
    store.append("Waiver", constraint="c1", subject="delta", justification="j")
    store.append("Waiver", constraint="c1", subject="delta", justification="again")


def test_pages_at_a_status_that_have_a_waiver_are_the_expected_pages(store):
    fill(store)
    j = joined()
    j.load_export(export())
    j.load_records(store.records())
    assert j.pages_at_status("done") == tuple(sorted([node("alpha"), node("beta"), node("delta")]))
    assert j.pages_at_status("done", with_record="Waiver") == tuple(
        sorted([node("alpha"), node("delta")])
    )
    assert j.pages_at_status("draft", with_record="Waiver") == (node("gamma"),)
    assert j.pages_at_status("done", with_record="SignOff") == ()


def test_the_answer_is_the_same_whichever_is_loaded_first(store):
    fill(store)
    records = list(store.records())
    expected = None
    for order in range(6):
        j = joined()
        recs = list(records)
        random.Random(order).shuffle(recs)
        if order % 2:
            j.load_export(export())
            j.load_records(recs)
        else:
            j.load_records(recs)
            j.load_export(export())
        answer = (
            j.pages_at_status("done", with_record="Waiver"),
            j.pages_at_status("draft", with_record="Waiver"),
            j.unjoined(),
            sorted(j.graph.serialize(format="nt").splitlines()),
        )
        expected = expected or answer
        assert answer == expected


def test_records_load_in_pieces_in_any_order_to_the_same_graph(store):
    fill(store)
    records = list(store.records())
    whole = joined()
    whole.load_export(export())
    whole.load_records(records)
    pieces = joined()
    pieces.load_records(records[5:])
    pieces.load_export(export())
    pieces.load_records(records[:5])
    assert set(pieces.graph) == set(whole.graph)


def test_a_waiver_of_an_old_name_joins_to_the_new_page_after_a_carrying(store):
    fill(store)
    store.append(
        "Renaming", from_="alpha", to="epsilon", how=CARRIES
    )  # epsilon now carries alpha's records
    j = joined()
    j.load_export(export())
    j.load_records(store.records())
    assert node("epsilon") in j.pages_at_status("draft", with_record="Waiver")


def test_a_retiring_leaves_the_old_names_records_with_the_old_name(store):
    fill(store)
    store.append("Renaming", from_="alpha", to="epsilon", how=RETIRES)
    j = joined()
    j.load_export(export())
    j.load_records(store.records())
    assert node("epsilon") not in j.pages_at_status("draft", with_record="Waiver")
    assert node("alpha") in j.pages_at_status("done", with_record="Waiver")


def test_a_subject_with_no_node_stays_a_name_and_is_listed(store):
    store.status_change("someone", "x")  # a page of a type the export does not write
    store.status_change("alpha", "done")
    j = joined()
    j.load_export(export())
    j.load_records(store.records())
    assert j.unjoined() == ("someone",)
    assert j.pages_at_status("done", with_record="StatusChange") == (node("alpha"),)


def test_the_join_is_by_name_only_and_one_node_to_one_name(store):
    g = export()
    g.add((T["other/alpha"], RDF.type, VOCAB.note))  # a second node of the same name
    found = names_of(g, name_of)
    assert found.duplicates == ("alpha",)
    assert found.nodes["beta"] == node("beta")


def test_the_status_may_be_a_plain_literal(store):
    g = Graph()
    g.add((T["note/a"], VOCAB.status, Literal("done")))
    store.status_change("a", "done")
    j = joined()
    j.load_export(g)
    j.load_records(store.records())
    assert j.pages_at_status("done", with_record="StatusChange") == (T["note/a"],)


def test_one_query_over_both_is_sparql_over_the_joined_graph(store):
    fill(store)
    j = joined()
    j.load_export(export())
    j.load_records(store.records())
    rows = j.query(
        "PREFIX b: <urn:byoo:> PREFIX v: <urn:test:vocab#> "
        "SELECT DISTINCT ?p WHERE { ?p v:status v:done . ?w a b:Waiver ; b:about ?p }"
    )
    assert sorted(str(r[0]) for r in rows) == sorted(str(n) for n in (node("alpha"), node("delta")))


def test_from_a_store_loads_all_records_once(tmp_path, make_store):
    base = make_store(name="counted")
    fill(base)

    class Counting(RecordStore):
        loads = 0

        def records(self):
            type(self).loads += 1
            return super().records()

    counted = Counting(base.directory)
    j = JoinedGraph.from_store(counted, export(), name_of=name_of, status_predicate=VOCAB.status)
    assert Counting.loads == 1
    assert j.pages_at_status("done", with_record="Waiver")


def test_the_graph_holds_no_edit_of_the_export(store):
    fill(store)
    before = set(export())
    j = joined()
    e = export()
    j.load_export(e)
    j.load_records(store.records())
    assert set(e) == before, "the export graph handed in is read, not changed"
    assert before <= set(j.graph)


def test_the_export_loaded_in_pieces_is_accumulated_not_replaced(store):
    fill(store)
    whole = export()
    triples = sorted(whole)
    first, second = Graph(), Graph()
    for i, t in enumerate(triples):
        (first if i % 2 else second).add(t)
    for order in ((first, second), (second, first)):
        j = joined()
        j.load_records(store.records())
        for piece in order:
            j.load_export(piece)
        assert set(j.graph) >= set(whole)
        assert j.pages_at_status("done", with_record="Waiver") == tuple(
            sorted([node("alpha"), node("delta")])
        )
    twice = joined()
    twice.load_export(whole)
    twice.load_export(Graph())  # loading nothing more takes nothing away
    twice.load_records(store.records())
    assert twice.pages_at_status("done") == tuple(
        sorted([node("alpha"), node("beta"), node("delta")])
    )


def test_pages_at_status_come_back_sorted_whatever_the_graph_holds(store):
    g = Graph()
    names = [f"page-{i:03d}" for i in range(40)]
    for name in names:
        g.add((T[f"note/{name}"], VOCAB.status, VOCAB.done))
        store.status_change(name, "done")
    for order in (names, list(reversed(names)), random.Random(1).sample(names, len(names))):
        j = joined()
        j.load_records(store.records())
        for name in order:
            piece = Graph()
            piece.add((T[f"note/{name}"], VOCAB.status, VOCAB.done))
            j.load_export(piece)
        answer = j.pages_at_status("done", with_record="StatusChange")
        assert len(answer) == 40
        assert list(answer) == sorted(answer) == [T[f"note/{n}"] for n in names]
