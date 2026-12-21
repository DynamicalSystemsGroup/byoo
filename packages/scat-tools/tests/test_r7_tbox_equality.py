"""WP5-R7 (R-13): the TBox and the models built from it equal ontology/scat.ttl.

The TTL is parsed here, separately, with rdflib and SPARQL, and not through `scat_tools.tbox`. It is compared
with `TBOX` (slugs, descriptions, definitions, fields, their thresholds (declared in `coupling.ini`), status values, edge types with their
slugs, verbs and ends, value sets) and with the pydantic models built from it. What the file no longer holds is
held equal to the page contracts instead (WP42-R2): the table's heading and columns, the `index` type and which types
carry a status are constants in `scat_tools.tbox`, and the contracts' section 11 and the `index` entry state them.
"""

import re
from pathlib import Path
from typing import Literal, get_args, get_origin

import pytest
from rdflib import RDF, Graph

from scat_tools import tbox
from scat_tools.coupling import FIELD_THRESHOLDS
from scat_tools.models import MODELS
from scat_tools.tbox import TBOX

CONTRACT = (Path(__file__).parents[1] / "contracts" / "page-contracts.md").read_text(
    encoding="utf-8"
)
TTL = Path(__file__).parents[1] / "ontology" / "scat.ttl"
PREFIX = """
PREFIX scat: <https://w3id.org/scat#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""


@pytest.fixture(scope="module")
def g():
    graph = Graph()
    graph.parse(TTL, format="turtle")
    return graph


def q(g, text, **bind):
    return list(g.query(PREFIX + text, initBindings=bind))


def ttl_types(g):
    """slug -> page type node: every subject with a scat:key that is an owl:Class, not a Field."""
    rows = q(g, "SELECT ?c ?k WHERE { ?c scat:key ?k ; a <http://www.w3.org/2002/07/owl#Class> "
                "FILTER NOT EXISTS { ?c a scat:Field } }")  # fmt: skip
    return {str(k): c for c, k in rows}


def ttl_fields(g, cls, prop):
    """key -> (field node) for the fields one page type lists under `prop` (requiredField, ...)."""
    rows = q(g, f"SELECT ?f ?k WHERE {{ ?c scat:{prop} ?f . ?f scat:key ?k }}", c=cls)
    return {str(k): f for f, k in rows}


def one(g, node, prop):
    rows = q(g, f"SELECT ?v WHERE {{ ?n {prop} ?v }}", n=node)
    assert len(rows) <= 1, (node, prop)
    return rows[0].v if rows else None


def rdf_list(g, head):
    items = []
    while head != RDF.nil:
        (first,) = g.objects(head, RDF.first)
        items.append(first)
        (head,) = g.objects(head, RDF.rest)
    return items


def test__r7__page_type_slugs_and_descriptions_equal_the_ttl(g):
    types = ttl_types(g)
    assert set(TBOX.page_types) == set(types) | {tbox.INDEX_TYPE} and len(types) == 7
    for slug, node in types.items():
        t = TBOX.page_types[slug]
        assert t.slug == slug
        assert t.description == str(one(g, node, "scat:pageDescription"))
        assert t.definition == str(one(g, node, "skos:definition"))


@pytest.mark.parametrize("prop,attr", [
    ("requiredField", "required"), ("optionalField", "optional"),
])  # fmt: skip
def test__r7__the_fields_of_each_page_type_equal_the_ttl(g, prop, attr):
    for slug, node in ttl_types(g).items():
        want = ttl_fields(g, node, prop)
        have = getattr(TBOX.page_types[slug], attr)
        assert {f.key for f in have} == set(want), (slug, prop)
        assert [f.key for f in have] == sorted(want)  # a stable order: by key
        for f in have:
            fnode = want[f.key]
            assert f.definition == str(one(g, fnode, "skos:definition")), (slug, f.key)


def test__r7__one_link_field_is_attributed_to(g):
    rows = q(g, "SELECT ?k ?t WHERE { ?f scat:key ?k ; scat:targetType ?t }")
    assert [(str(r.k), str(r.t)) for r in rows] == [("attributed_to", "contributor")]
    (field,) = (f for t in TBOX.page_types.values() for f in t.fields if f.target_type)
    assert (field.key, field.target_type) == ("attributed_to", "contributor")
    assert field.target_type in TBOX.page_types


# The `scat:requiredFrom` of each field as `ontology/scat.ttl` stated it before WP5c-U4 took the annotations out,
# read from byoo commit 9a8b9055 (`git show 9a8b9055:packages/scat-tools/ontology/scat.ttl`, the file is the same at
# 4404c0ac): scat-tools ae1ba7d as imported by WP4 (ae1ba7d itself is not in byoo's history). It is written out here
# so that the declarations of `coupling.ini` are checked against the old values and not against themselves. A field with no annotation was
# required from `done`, the top status, by the default in `tbox.py`; the four optional fields are in that case.
REQUIRED_FROM_AT_AE1BA7D = {
    "type": "stub",
    "status": "stub",
    "title": "stub",
    "narrative": "stub",
    "node": "stub",
    "description": "done",
    "claim_type": "done",
    "kind": "done",
    "attributed_to": "done",
    "broader": "done",
}


def test__r7__each_field_carries_its_required_from_and_value_set(g):
    seen = 0
    for slug, node in ttl_types(g).items():
        for prop in ("requiredField", "optionalField"):
            for key, fnode in ttl_fields(g, node, prop).items():
                f = TBOX.page_types[slug].field(key)
                # the threshold is the pairing's: `coupling.ini` declares it, the ontology does not
                assert one(g, fnode, "scat:requiredFrom") is None, (slug, key)
                assert f.required_from == FIELD_THRESHOLDS[key], (slug, key)
                assert f.required_from == REQUIRED_FROM_AT_AE1BA7D[key], (slug, key)
                assert (f.value_set is not None) == (one(g, fnode, "scat:valueSet") is not None)
                seen += 1
    assert (
        seen == 4 * 5 + 5 + 1 + 1 + 3 + 3
    )  # nodes, narrative, kind, attributed_to, contributor, link
    assert (
        FIELD_THRESHOLDS == REQUIRED_FROM_AT_AE1BA7D
    )  # the declarations, every field and no other


def test__r7__status_values_in_lifecycle_order_equal_the_ttl(g):
    (row,) = q(g, "SELECT ?l WHERE { scat:StatusValues skos:memberList ?l }")
    members = [str(one(g, m, "skos:notation")) for m in rdf_list(g, row.l)]
    assert members == ["stub", "draft", "done"]
    assert TBOX.statuses == tuple(members)
    assert g.query(
        PREFIX + "ASK { ?f scat:key 'status' ; scat:valueSet scat:StatusValues }"
    ).askAnswer
    assert TBOX.page_types["concern"].field("status").value_set == tuple(members)


def test__r7__the_edge_types_equal_the_ttl(g):
    rows = q(g, "SELECT ?e ?l ?s ?v ?o WHERE { ?e a scat:EdgeType ; rdfs:label ?l ; scat:slug ?s ; "
                "scat:verb ?v ; scat:endpointOrder ?o }")  # fmt: skip
    want, ends = {}, {}
    for r in rows:  # one row for each pair of node types an edge type may join
        first, second = (str(one(g, n, "scat:key")) for n in rdf_list(g, r.o))
        want[str(r.s)] = (str(r.l), str(r.v), str(r.e).rsplit("#", 1)[1])
        ends.setdefault(str(r.s), set()).add((first, second))
    assert len(want) == 8
    assert {s: (e.label, e.verb, e.name) for s, e in TBOX.edge_types.items()} == want
    assert {s: set(e.ends) for s, e in TBOX.edge_types.items()} == ends
    assert all(len(e.ends) == len(ends[s]) for s, e in TBOX.edge_types.items())
    against = {
        str(r.s) for r in q(g, "SELECT ?s WHERE { ?e a scat:ConflictEdgeType ; scat:slug ?s }")
    }
    assert {s for s, e in TBOX.edge_types.items() if e.conflict} == against and len(against) == 4
    opposes = {
        str(r.s): str(r.t)
        for r in q(g, "SELECT ?s ?t WHERE { ?e scat:slug ?s ; scat:opposes ?o . ?o scat:slug ?t }")
    }
    assert {s: e.opposes for s, e in TBOX.edge_types.items() if e.opposes} == opposes
    assert set(opposes) == against
    for e in TBOX.edge_types.values():
        assert {t for pair in e.ends for t in pair} <= set(TBOX.page_types)
    assert set(TBOX.layers) == {
        t for e in TBOX.edge_types.values() for pair in e.ends for t in pair
    }


TERMS_THE_TTL_NO_LONGER_HOLDS = (
    "mapsTo", "discouragedField", "Index", "TableColumn", "column-", "tableHeading", "tableColumns",
    "cellHolds", "carriesStatus", "source", "authored", "verification",
)  # fmt: skip


def test__wp42__the_ttl_holds_none_of_what_the_strip_took_out(g):
    """WP42-R1: no such term is a subject, a predicate or an object, and no triple states provenance."""
    scat = "https://w3id.org/scat#"
    names = {str(t).removeprefix(scat) for triple in g for t in triple if str(t).startswith(scat)}
    for gone in TERMS_THE_TTL_NO_LONGER_HOLDS:
        assert not [n for n in names if n.startswith(gone)], gone
    text = TTL.read_text(encoding="utf-8")
    for gone in TERMS_THE_TTL_NO_LONGER_HOLDS:
        assert f"scat:{gone}" not in text, gone


def test__wp42__no_file_in_src_names_a_term_the_ttl_no_longer_holds():
    """WP42-R2: the names appear in `src/` only as the constants the contracts also state (below)."""
    src = Path(__file__).parents[1] / "src" / "scat_tools"
    rx = re.compile(r"scat:(" + "|".join(re.escape(t) for t in TERMS_THE_TTL_NO_LONGER_HOLDS) + ")")
    rx_attr = re.compile(
        r"SCAT\.(" + "|".join(re.escape(t) for t in TERMS_THE_TTL_NO_LONGER_HOLDS) + r")\b"
    )
    hits = [
        f.name
        for f in src.rglob("*.py")
        if rx.search(f.read_text(encoding="utf-8")) or rx_attr.search(f.read_text(encoding="utf-8"))
    ]
    assert hits == []


def _contract_section(heading: str) -> str:
    start = CONTRACT.index(heading)
    nxt = re.search(r"\n#{2,3} ", CONTRACT[start + len(heading) :])
    return CONTRACT[start : start + len(heading) + (nxt.start() if nxt else len(CONTRACT))]


def test__wp42__the_table_heading_and_columns_are_the_contracts():
    """WP42-R2 (R-13): the constants equal what section 11 states; the narrative alone has the table."""
    section = _contract_section("**What the loader holds.**")
    assert f"under the heading `{tbox.TABLE_HEADING}`" in section
    assert f"on the `{tbox.TABLE_TYPE}` type" in section
    rows = re.findall(r"^\| `(\w+)` \| `([\w-]+)` \|$", section, re.MULTILINE)
    assert rows == list(tbox.TABLE_COLUMNS)
    assert TBOX.table_type.slug == tbox.TABLE_TYPE
    assert TBOX.table.heading == tbox.TABLE_HEADING
    assert [(c.name, c.holds) for c in TBOX.table.columns] == list(tbox.TABLE_COLUMNS)
    assert {h for _, h in rows} == {"edge-type", "from", "to", "note"}
    assert [s for s, t in TBOX.page_types.items() if t.table] == [tbox.TABLE_TYPE]
    assert tbox.TABLE_TYPE in {e for e in TBOX.page_types} - {tbox.INDEX_TYPE}


def test__wp42__the_index_type_and_the_types_without_a_status_are_the_contracts(g):
    """WP42-R2 (R-13): the `index` type's label, definition and description are in the contracts' entry for it."""
    entry = _contract_section("### `index`")
    index = TBOX.page_types[tbox.INDEX_TYPE]
    assert f"- Label: `{index.label}`\n" in entry
    assert f"- Definition: {index.definition}\n" in entry
    assert f"- Description: {index.description}\n" in entry
    assert "- Carries a status: no. Every other type does, but the `link` page." in entry
    assert {s for s, t in TBOX.page_types.items() if not t.carries_status} == {
        tbox.INDEX_TYPE,
        tbox.LINK_TYPE,
    }
    assert tbox.NO_STATUS_TYPES == {tbox.INDEX_TYPE, tbox.LINK_TYPE}
    assert (index.fields, index.required, index.optional, index.table) == ((), (), (), None)
    assert tbox.INDEX_TYPE not in ttl_types(g)  # the file has no index type
    assert (
        "- The types that carry no status are `index` and `link`; every other type carries one."
        in CONTRACT
    )


def test__r7__the_claim_type_and_kind_value_sets_and_pages_equal_the_ttl(g):
    for field, want, pages in [
        ("claim_type", ("actual", "hypothetical", "unclassified"), {"narrative"}),
        ("kind", ("scenario", "architecture"), {"narrative"}),
    ]:
        (row,) = q(g, f"SELECT ?l WHERE {{ scat:field-{field} scat:valueSet ?l }}")
        values = tuple(str(v) for v in rdf_list(g, row.l))
        assert values == want
        ttl_pages = {
            str(r.k)
            for r in q(
                g,
                f"SELECT ?k WHERE {{ ?c scat:requiredField|scat:optionalField scat:field-{field} ;"
                " scat:key ?k }",
            )
        }
        assert ttl_pages == pages
        assert {s for s, t in TBOX.page_types.items() if t.field(field)} == pages
        assert TBOX.page_types["narrative"].field(field).value_set == values


def test__r7__the_models_are_the_ttls_fields_and_value_sets(g):
    assert set(MODELS) == set(ttl_types(g)) | {tbox.INDEX_TYPE}
    for slug, node in ttl_types(g).items():
        keys = {"type"}
        for prop in ("requiredField", "optionalField"):
            keys |= set(ttl_fields(g, node, prop))
        model = MODELS[slug]
        assert set(model.model_fields) == keys, slug
        assert get_args(model.model_fields["type"].annotation) == (slug,)
        for key, field in model.model_fields.items():
            literal = [a for a in get_args(field.annotation) if get_origin(a) is Literal]
            if key == "status":
                assert literal and get_args(literal[0]) == ("stub", "draft", "done")
            elif key == "claim_type":
                assert literal and get_args(literal[0]) == (
                    "actual",
                    "hypothetical",
                    "unclassified",
                )
            elif key == "kind":
                assert literal and get_args(literal[0]) == ("scenario", "architecture")
            elif key != "type":
                assert not literal, (slug, key)
