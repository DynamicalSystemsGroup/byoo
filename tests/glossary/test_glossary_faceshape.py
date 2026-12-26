"""WP6b-2 R-7 and default 9 as amended on 24 Dec 2026 at 16:24 (B3c): FaceShape's closed triangle as a code rule.

- **The rule.** `GLO-FACE` states `kcs:FaceShape`: three boundary edges, each a `kc:Edge` (its property shape,
  run as published through `conform`), whose vertices close a triangle (its SPARQL constraint). The entry checks
  the triangle in code, as the complex's tool does (`src/kcg/conformance.py:57-68` at 5216ac9), and runs the
  published shapes less that one constraint, as the tool does (`shapes_without_triangle_query`, lines 46-55).
- **The oracle.** The published shapes, all of them, run as the tool runs them (lines 94-96: the published
  ontology as `ont_graph`, RDFS inference; as `test_glossary_oracle.published`). Compared as multisets of (rule,
  record, tier, place): the entry's `GLO-FACE` findings with the published `GLO-FACE` results, and the code
  rule's own findings with the results of the SPARQL constraint alone. On B2's synthetic graphs, on the worked
  data with a face fault planted on each face (a missing edge, an extra edge, a wrong-type edge, a face on a
  non-triangle), and on the synthetic graph of `worked.MEASURED_RECORDS` with the same faults planted. The oracle
  takes about 100 s on that graph, so that comparison runs under `BYOO_FULL=1`, once (a module fixture).
- **The time.** A whole judgement of the synthetic graph completes under the clause's bound, measured in a
  worker in the same run; the worker is stopped at `LIMIT`, so a slow route fails instead of hanging. Both are
  asked for through the shared budgets (`tests/support/budgets.py`, `tests/README.md` rule 7): each base, set on
  the machine the bounds were set on, times this run's calibration.
"""

from __future__ import annotations

import collections
import os
import time
from pathlib import Path

import pytest
import test_glossary_oracle as oracle
from glossary_entry import domain as entry
from rdflib import Graph, URIRef
from rdflib.namespace import RDF, SH
from support import budgets
from test_glossary_alignment import rows
from test_glossary_guides import part

from byoo.domain import Registry, run

FULL = os.environ.get("BYOO_FULL") == "1"
KC = oracle.gg.KC
FACE = "GLO-FACE"
BOUND = 10
"""Base seconds: default 9's clause, a whole judgement of the 1,000-record graph (WP6b-2-decisions.md, Thu 24 Dec
2026, 16:24)."""
LIMIT = 3 * BOUND
"""Base seconds the worker is given before it is stopped (the route before B3c took about 100 s)."""
FAULTS = ("a missing edge", "an extra edge", "a wrong-type edge", "a face on a non-triangle")
TRIANGLE_FAULTS = ("an extra edge", "a face on a non-triangle")
"""The faults that open the triangle (the others leave a closed pair of edges and break only the count or type)."""


@pytest.fixture(scope="module")
def pool():
    """tests/support/pool_support.py, the tests' one way to fork workers, with sys.path given back."""
    with pytest.MonkeyPatch.context() as mp:
        mp.syspath_prepend(str(Path(__file__).resolve().parents[1] / "support"))
        import pool_support
    return pool_support


def published(graph: Graph) -> tuple[collections.Counter, collections.Counter]:
    """(the published `GLO-FACE` results, those of its SPARQL constraint alone), each a multiset of (rule,
    record, tier, place). A result on a node its `rdf:type` does not make a face is AD-3's, and left out."""
    from pyshacl import validate

    _, report, _ = validate(
        graph,
        shacl_graph=oracle.PUBLISHED,
        ont_graph=oracle.ONTOLOGY,
        inference="rdfs",
        abort_on_first=False,
    )
    every, triangle = collections.Counter(), collections.Counter()
    for res in report.subjects(RDF.type, SH.ValidationResult):
        if oracle._node_shape(report.value(res, SH.sourceShape)) != entry.KCS.FaceShape:
            continue
        node = report.value(res, SH.focusNode)
        if not oracle._instance_of(graph, node, KC.Face):
            continue
        path = report.value(res, SH.resultPath)
        key = (FACE, str(node), "problem", oracle._local(path) if path is not None else None)
        every[key] += 1
        if report.value(res, SH.sourceConstraintComponent) == SH.SPARQLConstraintComponent:
            triangle[key] += 1
    return every, triangle


def entry_side(graph: Graph) -> tuple[collections.Counter, collections.Counter]:
    """(the entry's `GLO-FACE` findings on the whole graph, those of the code rule alone)."""
    every = collections.Counter(
        (f.rule, f.record, f.tier, f.place) for f in entry.findings(graph) if f.rule == FACE
    )
    own = Registry({FACE: entry.REGISTRY.rules[FACE]}, entry.REGISTRY.exceptions)
    code = run(own, entry.DOMAIN, entry.records(graph), checks={FACE: entry.CHECKS[FACE]})
    return every, collections.Counter((f.rule, f.record, f.tier, f.place) for f in code)


def plant(graph: Graph) -> tuple[Graph, dict[str, str]]:
    """A copy of `graph` with one fault of `FAULTS` on each of its first faces (by IRI): fault -> the face. The
    edge a fault brings in is one that meets none of the face's vertices."""
    out = Graph()
    for t in graph:
        out.add(t)
    by_id = {r.id: r for r in entry.records(graph)}

    def ends(element):
        return set(entry._listed(by_id[element].values.get("boundedBy")))

    faces = sorted(i for i, r in by_id.items() if r.type == "canonical-definition")
    edges = sorted(i for i, r in by_id.items() if r.type in entry.BOUNDARY and i not in faces)
    planted = {}
    for fault, face in zip(FAULTS, faces, strict=False):
        sides = sorted(ends(face))
        corners = set().union(*(ends(e) for e in sides))
        apart = URIRef(next(e for e in edges if not ends(e) & corners))
        node, first = URIRef(face), URIRef(sides[0])
        if fault != "an extra edge":
            out.remove((node, KC.boundedBy, first))
        if fault == "a wrong-type edge":
            out.add((node, KC.boundedBy, URIRef(min(ends(sides[0])))))
        elif fault in TRIANGLE_FAULTS:
            out.add((node, KC.boundedBy, apart))
        planted[fault] = face
    return out, planted


# ---- the rule


def test_the_closed_triangle_is_a_code_rule_of_glo_face_citing_the_shape_and_the_tool():
    note = entry.REGISTRY.rules[FACE].note
    assert "kcs:FaceShape" in note and "src/kcg/conformance.py:57-68" in note, note
    assert entry.CHECKS[FACE] is entry.closed_triangle


def test_the_shapes_run_are_the_conformed_shapes_less_only_faceshapes_sparql_constraint():
    (constraint,) = entry.SHAPES.objects(entry.KCS.FaceShape, SH.sparql)
    reached, todo = set(), [constraint]
    while todo:
        n = todo.pop()
        reached.add(n)
        todo += [o for o in entry.SHAPES.objects(n, None) if o not in reached and o != n]
    gone = set(entry.SHAPES) - set(entry.RUN_SHAPES)
    assert set(entry.RUN_SHAPES) <= set(entry.SHAPES)
    assert gone and all(s == entry.KCS.FaceShape or s in reached for s, _, _ in gone), gone
    assert (entry.KCS.FaceShape, SH.sparql, None) not in entry.RUN_SHAPES
    assert (entry.KCS.EdgeShape, SH.sparql, None) in entry.RUN_SHAPES


def test_the_alignment_says_faceshapes_triangle_is_carried_as_a_code_rule_with_the_shape_as_oracle():
    status, became, reason = rows("The published schema")["kcs:FaceShape sparql"]
    assert (status, became.strip("`")) == ("carried", FACE)
    assert "code rule" in reason and "oracle" in reason, reason


# ---- equality with the oracle


@pytest.mark.parametrize("seed", sorted(oracle.SEEDS))
def test_on_b2s_graphs_the_rule_finds_what_the_published_faceshape_finds(seed):
    graph = oracle._with(oracle._change(seed))
    (theirs, their_triangle), (mine, my_triangle) = published(graph), entry_side(graph)
    assert mine == theirs
    assert my_triangle == their_triangle


@pytest.fixture(scope="module")
def worked_planted():
    graph, planted = plant(part("worked").graph())
    return planted, published(graph), entry_side(graph)


@pytest.mark.parametrize("fault", FAULTS)
def test_a_planted_face_fault_is_found_by_the_rule_and_by_the_published_shape(
    fault, worked_planted
):
    planted, (theirs, their_triangle), (mine, my_triangle) = worked_planted
    on_face = {k: n for k, n in theirs.items() if k[1] == planted[fault]}
    assert on_face, f"{fault}: the published shape finds nothing on {planted[fault]}"
    assert {k: n for k, n in mine.items() if k[1] == planted[fault]} == on_face
    opened = {k: n for k, n in my_triangle.items() if k[1] == planted[fault]}
    assert bool(opened) == (fault in TRIANGLE_FAULTS), (fault, opened)
    assert mine == theirs and my_triangle == their_triangle


@pytest.fixture(scope="module")
def synthetic_planted():
    graph, planted = plant(part("worked").synthetic())
    return planted, published(graph), entry_side(graph)


@pytest.mark.skipif(not FULL, reason="the oracle takes about 100 s on this graph: BYOO_FULL=1")
def test_on_the_synthetic_graph_the_rule_finds_what_the_published_faceshape_finds(
    synthetic_planted,
):
    planted, (theirs, their_triangle), (mine, my_triangle) = synthetic_planted
    assert {k[1] for k in theirs} == set(planted.values())
    assert mine == theirs and my_triangle == their_triangle
    assert {k[1] for k in my_triangle} == {planted[f] for f in TRIANGLE_FAULTS}


# ---- the time


def judged_whole(graph: Graph) -> float:
    t = time.perf_counter()
    entry.findings(graph)
    return time.perf_counter() - t


def test_a_whole_judgement_of_the_synthetic_graph_completes_under_the_bound(pool):
    w = part("worked")
    graph = w.synthetic()
    assert len(entry.records(graph)) == w.MEASURED_RECORDS
    limit = budgets.seconds(LIMIT)
    (seconds,) = pool.map_in_workers(judged_whole, [graph], workers=1, limit=limit)
    assert seconds < budgets.seconds(BOUND), f"a whole judgement took {seconds:.2f} s"
