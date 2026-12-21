"""A shelf pairing judged by shapes over the checked region, for the step's R-9 and R-12 tests.

Records are plain dicts: a book `{"type": "book", "title": ..., "on": <shelf>, "status": ...}`, a shelf
`{"type": "shelf", "open": "yes" | "no"}`. `graph_of` turns a state into the graph the shapes read: a record
is `ex:<name>`, its type a class, `on` a reference, every other field a literal. Three rules, each with a
locality: a book has a title (record, hard); a book stands on an open shelf (a neighbourhood of 1, soft); a
shelf holds at most two books (global, soft, a completeness rule by kind).
"""

from __future__ import annotations

from rdflib import RDF, Graph, Literal, Namespace

from byoo.domain import Registry, Rule
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Role,
    RoleKind,
)

EX = Namespace("urn:example:shelf:")
CONFORM = "https://w3id.org/byoo/conform#"

SHAPES = Graph().parse(
    data=f"""
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <{EX}> .
@prefix conform: <{CONFORM}> .

ex:Titled a sh:NodeShape ; conform:rule "R-TITLE" ; sh:targetClass ex:book ;
    sh:property [ sh:path ex:title ; sh:minCount 1 ] .

ex:OnOpenShelf a sh:NodeShape ; conform:rule "R-SHELF" ; sh:targetClass ex:book ;
    sh:severity sh:Warning ;
    sh:property [ sh:path ( ex:on ex:open ) ; sh:in ( "yes" ) ; sh:minCount 1 ] .

ex:NotFull a sh:NodeShape ; conform:rule "R-FULL" ; sh:targetClass ex:shelf ;
    sh:severity sh:Warning ;
    sh:property [ sh:path [ sh:inversePath ex:on ] ; sh:maxCount 2 ] .
""",
    format="turtle",
)

REGISTRY = Registry(
    rules={
        "R-TITLE": Rule(
            "R-TITLE",
            "field-presence",
            "violation",
            "hard",
            ("book",),
            ("title",),
            locality="record",
            locality_reason=None,
            locality_declared=True,
        ),
        "R-SHELF": Rule(
            "R-SHELF",
            "reference-resolves",
            "warning",
            "soft",
            ("book",),
            ("on",),
            locality="neighbourhood",
            reach=1,
            locality_reason=None,
            locality_declared=True,
        ),
        "R-FULL": Rule(
            "R-FULL",
            "completeness-coverage",
            "warning",
            "soft",
            ("shelf",),
            locality="global",
            locality_reason="it counts the books of a shelf",
            locality_declared=True,
        ),
    },
    exceptions={},
)


def graph_of(copy) -> Graph:
    g = Graph()
    for name, rec in copy.records.items():
        node = EX[name]
        g.add((node, RDF.type, EX[rec["type"]]))
        for key, value in rec.items():
            if key == "type" or value is None:
                continue
            if key == "on":
                g.add((node, EX.on, EX[value]))
            else:
                g.add((node, EX[key], Literal(value)))
    return g


def name_of(record: str) -> str:
    return record.rsplit(":", 1)[-1]


def shelf(open_):
    return {"type": "shelf", "open": open_}


def book(on, title="A title", status="open"):
    out = {"type": "book", "on": on, "status": status}
    if title is not None:
        out["title"] = title
    return out


SEED = {
    "s1": shelf("yes"),
    "s2": shelf("no"),
    "a": book("s1", "A"),
    "b": book("s1", "B"),
    "c": book("s2", "C"),
    "d": book("s2", None),
}

ONTOLOGY = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON),),
    actions=(Action("edit", Effect.RECORD, writes=("book", "shelf"), supports_trial=True),),
    admissibility=(AdmissibilityEntry("edit"),),
)


def edit(copy, params):
    """`params["set"]`: name -> the record to write, or None to remove it."""
    for name, rec in params["set"].items():
        if rec is None:
            del copy.records[name]
        else:
            copy.records[name] = dict(rec)


OPERATIONS = {"edit": edit}
