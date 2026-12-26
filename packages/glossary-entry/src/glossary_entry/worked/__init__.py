"""The glossary's worked data: a synthetic complex in the complex's own written form, and the synthetic graph of
the size the locality measurement uses (WP6b-2 default 9).

- `lanterns.ttl`: an invented subject (lantern making), 26 records of every record type, one canonical
  definition signed off. `graph()` reads it.
- `planted.tsv`: the ledger of the findings planted in it (rule, element, tier, why). Judged by the entry, the
  worked data has exactly these, each at a soft tier. `planted()` reads it.
- `synthetic(size)`: the worked complex repeated, each copy's elements renamed, and padded with terms to exactly
  `size` records (`MEASURED_RECORDS` by default).

Everything is invented: no source, audience or definition is real (WP6b-2 default 4, FW-21).
"""

from __future__ import annotations

from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

from ..domain import CLASS_OF, FIELD_PREDICATES

HERE = Path(__file__).resolve().parent
TTL = HERE / "lanterns.ttl"
PLANTED = HERE / "planted.tsv"

MEASURED_RECORDS = 1_000
"""The size of the synthetic graph the locality measurement uses (WP6b-2 default 9)."""
TIME_BOUND_SECONDS = 10
"""The bound on one command of the finish line, on the worked data (WP6b-2 default 9)."""

GLOSSARY = Namespace("https://example.org/glossary#")
KC = Namespace("https://w3id.org/kc#")
COMPLEX = GLOSSARY["_complex"]


def graph() -> Graph:
    """The worked complex, read from `lanterns.ttl`."""
    return Graph().parse(TTL, format="turtle")


def planted() -> tuple[tuple[str, str, str], ...]:
    """The planted findings as the ledger lists them: (rule, record IRI, tier)."""
    rows = PLANTED.read_text(encoding="utf-8").splitlines()[1:]
    return tuple(
        (rule, str(GLOSSARY[element]), tier)
        for rule, element, tier, *_ in (row.split("\t") for row in rows if row.strip())
    )


def _renamed(node, elements, suffix):
    return URIRef(f"{node}{suffix}") if node in elements else node


def synthetic(size: int = MEASURED_RECORDS) -> Graph:
    """`size` records: copies of the worked complex (each element's IRI and kc:uri given the copy's suffix), then
    terms on their own until the count is reached."""
    base = graph()
    elements = set(base.objects(COMPLEX, KC.hasElement))
    out = Graph()
    out.add((COMPLEX, RDF.type, KC.Complex))
    for n in range(size // len(elements)):
        suffix = f"-c{n}"
        for s, p, o in base:
            if s == COMPLEX and p == RDF.type:
                continue
            if p == FIELD_PREDICATES["uri"]:
                o = Literal(f"{o}{suffix}", datatype=XSD.anyURI)
            out.add((_renamed(s, elements, suffix), p, _renamed(o, elements, suffix)))
    for n in range(size % len(elements)):
        term = GLOSSARY[f"t-pad-{n}"]
        out.add((term, RDF.type, CLASS_OF["term"]))
        out.add(
            (term, FIELD_PREDICATES["uri"], Literal(f"term.yaml#t-pad-{n}", datatype=XSD.anyURI))
        )
        out.add((term, FIELD_PREDICATES["name"], Literal(f"pad {n}")))
        out.add((COMPLEX, KC.hasElement, term))
    return out
