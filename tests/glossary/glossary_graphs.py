"""Synthetic glossary complexes, written as the complex's own tool writes them (kc's element IRIs under the
`glossary:` namespace, a `kc:Complex` holding every element), with the attributes as RDF statements.

`valid()` is a small complex with no finding: two audiences, two terms, a source, the edges that close two
canonical definitions (one inferred, one explicit with its sign-off). The other functions change one thing.
"""

from __future__ import annotations

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

GLOSSARY = Namespace("https://example.org/glossary#")
KC = Namespace("https://w3id.org/kc#")
COMPLEX = GLOSSARY["_complex"]
CLASS = {
    "audience": GLOSSARY.audience,
    "term": GLOSSARY["term"],
    "source": GLOSSARY.source,
    "trusts": GLOSSARY.trusts,
    "uses": GLOSSARY.uses,
    "definition": GLOSSARY.definition,
    "canonical-definition": GLOSSARY.canonical_definition,
}


def iri(element: str) -> URIRef:
    return GLOSSARY[element]


def add(g: Graph, element: str, kind: str, boundary=(), **attributes) -> URIRef:
    """Add an element of `kind` with its boundary and attributes, and make it a member of the complex."""
    node = iri(element)
    g.add((node, RDF.type, CLASS[kind]))
    g.add((COMPLEX, KC.hasElement, node))
    g.add((node, KC.uri, Literal(f"{kind}.yaml#{element}", datatype=XSD.anyURI)))
    for b in boundary:
        g.add((node, KC.boundedBy, iri(b)))
    for key, value in attributes.items():
        g.add((node, GLOSSARY[key], value if isinstance(value, Literal) else Literal(value)))
    return node


def remove(g: Graph, element: str) -> None:
    """Take an element out: every statement about it and every statement naming it."""
    node = iri(element)
    g.remove((node, None, None))
    g.remove((None, None, node))


TRUSTS, USES, DEFINES = "aud-a__trusts__src-s", "aud-a__uses__t-word", "t-word__defined_by__src-s"
FACE = "aud-a__t-word__src-s"
EXPLICIT = "aud-b__t-word__src-s"


def valid() -> Graph:
    g = Graph()
    g.add((COMPLEX, RDF.type, KC.Complex))
    add(g, "aud-a", "audience", name="Readers A")
    add(g, "aud-b", "audience", name="Readers B")
    add(g, "t-word", "term", name="word")
    add(g, "src-s", "source", name="S", url="https://example.org/s", license="none stated")
    add(g, TRUSTS, "trusts", ("aud-a", "src-s"))
    add(g, USES, "uses", ("aud-a", "t-word"))
    add(g, DEFINES, "definition", ("t-word", "src-s"), definition_text="a word", locator="p. 1")
    add(g, FACE, "canonical-definition", (TRUSTS, USES, DEFINES), provenance="inferred")
    add(g, "aud-b__trusts__src-s", "trusts", ("aud-b", "src-s"))
    add(g, "aud-b__uses__t-word", "uses", ("aud-b", "t-word"))
    add(
        g,
        EXPLICIT,
        "canonical-definition",
        ("aud-b__trusts__src-s", "aud-b__uses__t-word", DEFINES),
        provenance="explicit",
        signedOffBy="a person",
        signedOffAt="2026-12-24",
    )
    return g
