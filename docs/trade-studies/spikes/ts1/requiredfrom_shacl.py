"""Spike for TS-1 (WP2 R-10): can SCAT's `scat:requiredFrom` coupling be stated as SHACL constraints?

Question: can a SHACL validator (pySHACL) reproduce what SCAT's rule SCAT-FIELD and SCAT-FM-REQUIRED do
for a page with a status, using the real `scat:requiredFrom` and `scat:StatusValues` declarations of
scat.ttl, without a rule per field and without code in the shapes?

Oracle (read from scat-tools@ae1ba7d src/scat_tools/checks/completeness.py:15-45 and
src/scat_tools/checks/frontmatter.py:45-95, not run): a field required from `stub` that is missing is an error
at every status; a field required from `done` that is missing is silent at `stub`, a warning at `draft`
and an error at `done`; a page whose status is missing or invalid is not judged by the done rule (its status field is still an error).

Run (reference checkouts beside the repository, or BYOO_REFS):
    uv run --with pyshacl==0.40.2 --with rdflib==7.6.0 python docs/trade-studies/spikes/ts1/requiredfrom_shacl.py
Reads scat.ttl, writes nothing. Exit 1 if any case differs from the oracle.
"""

import os
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, SH, Graph, Literal, Namespace, URIRef

SCAT = Namespace("https://w3id.org/scat#")
EX = Namespace("urn:spike:")
FIELD = "urn:spike:field:"  # a page's field `k` is the predicate FIELD + k


def _refs():
    here = Path(__file__).resolve()
    for c in [os.environ.get("BYOO_REFS"), *(str(a / "byoo-refs") for a in here.parents)]:
        if c and (Path(c) / "scat-tools/ontology/scat.ttl").exists():
            return Path(c)
    raise SystemExit("reference checkouts not found; set BYOO_REFS")


SCAT_TTL = _refs() / "scat-tools/ontology/scat.ttl"

# One generic rule, in two shapes (an error and a warning: a severity belongs to the shape, not to a result),
# no rule per field. The status order is read from the declared list scat:StatusValues (skos:memberList) by
# walking the list: the page's status s is at or after the field's threshold t when the list cell of s is
# reachable from the cell of t. A field with no scat:requiredFrom is required from done (SCAT's coded default,
# tbox.py:217, here a COALESCE in the query).
BODY = """
SELECT $this ?key WHERE {
  $this <urn:spike:field:status> ?s ; a ?type .
  ?type scat:requiredField ?field .
  ?field scat:key ?key .
  OPTIONAL { ?field scat:requiredFrom ?declared }
  BIND(COALESCE(?declared, scat:done) AS ?t)
  scat:StatusValues skos:memberList ?head .
  ?head rdf:rest* ?ct . ?ct rdf:first ?t .
  ?head rdf:rest* ?cs . ?cs rdf:first ?s .
  FILTER NOT EXISTS { $this ?p ?v . FILTER (?p = IRI(CONCAT("urn:spike:field:", ?key))) }
  %s
  BIND(?key AS ?path)
}
"""
# error: status at or after the threshold; warning: before it, but not at the first status (a stub is silent)
ERROR_COND = "FILTER EXISTS { ?ct rdf:rest* ?cs }"
WARN_COND = "FILTER NOT EXISTS { ?ct rdf:rest* ?cs } FILTER NOT EXISTS { ?head rdf:first ?s }"

# a page with no status is not judged by the status rule, but the fields required from the first status are
# still required (SCAT-FM-REQUIRED): a third shape, because the first two need a status to read
NOSTATUS = """
SELECT $this ?key WHERE {
  $this a ?type . FILTER NOT EXISTS { $this <urn:spike:field:status> ?s }
  ?type scat:requiredField ?field . ?field scat:key ?key ; scat:requiredFrom ?t .
  scat:StatusValues skos:memberList ?head . ?head rdf:first ?t .
  FILTER NOT EXISTS { $this ?p ?v . FILTER (?p = IRI(CONCAT("urn:spike:field:", ?key))) }
  BIND(?key AS ?path)
}
"""

DECLARE = "".join(
    f'[ sh:prefix "{p}" ; sh:namespace "{n}"^^xsd:anyURI ] ,'
    for p, n in (
        ("scat", "https://w3id.org/scat#"),
        ("skos", "http://www.w3.org/2004/02/skos/core#"),
        ("rdf", "http://www.w3.org/1999/02/22-rdf-syntax-ns#"),
    )
).rstrip(",")

SHAPES = f"""
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix scat: <https://w3id.org/scat#> .
@prefix ex: <{EX}> .
ex:Prefixes sh:declare {DECLARE} .
ex:Error a sh:NodeShape ; sh:targetClass scat:Stakeholder ; sh:severity sh:Violation ;
  sh:sparql [ sh:message "required field {{?key}} missing" ; sh:prefixes ex:Prefixes ;
              sh:select \"\"\"{BODY % ERROR_COND}\"\"\" ] .
ex:Warn a sh:NodeShape ; sh:targetClass scat:Stakeholder ; sh:severity sh:Warning ;
  sh:sparql [ sh:message "field {{?key}} missing (required later)" ; sh:prefixes ex:Prefixes ;
              sh:select \"\"\"{BODY % WARN_COND}\"\"\" ] .
ex:NoStatus a sh:NodeShape ; sh:targetClass scat:Stakeholder ; sh:severity sh:Violation ;
  sh:sparql [ sh:message "required field {{?key}} missing" ; sh:prefixes ex:Prefixes ;
              sh:select \"\"\"{NOSTATUS}\"\"\" ] .
"""


def page(tbox, status, missing, as_done=False):
    """A page of a SCAT page type merged with the TBox (the constraint reads the declarations from the data)."""
    g = Graph()
    g += tbox
    p = URIRef(f"urn:spike:page/{status}-{'-'.join(missing) or 'none'}")
    g.add((p, RDF.type, SCAT.Stakeholder))
    if status is not None and "status" not in missing:
        # the hypothetical evaluation (SCAT's as_done) is a rewrite of the status before validating
        g.add((p, URIRef(FIELD + "status"), SCAT.done if as_done else SCAT[status]))
    for key in ("type", "title", "description"):
        if key not in missing:
            g.add((p, URIRef(FIELD + key), Literal("x")))
    return g


def run(tbox, shapes, status, missing, as_done=False):
    g = page(tbox, status, missing, as_done)
    _, rg, _ = validate(g, shacl_graph=shapes, inference="none", advanced=True, meta_shacl=False)
    found = set()
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        sev = "error" if rg.value(r, SH.resultSeverity) == SH.Violation else "warning"
        found.add((sev, str(rg.value(r, SH.resultMessage)).split()[2 if sev == "error" else 1]))
    return sorted(found)


CASES = [
    # (status, missing fields, as_done, oracle: sorted (severity, field))
    ("stub", ["description"], False, []),
    ("draft", ["description"], False, [("warning", "description")]),
    ("done", ["description"], False, [("error", "description")]),
    ("draft", ["description"], True, [("error", "description")]),
    ("stub", ["title"], False, [("error", "title")]),
    ("stub", ["status"], False, [("error", "status")]),
    ("draft", ["title"], False, [("error", "title")]),
    ("done", ["title", "description"], False, [("error", "description"), ("error", "title")]),
    ("done", [], False, []),
    (None, ["description"], False, [("error", "status")]),
]


def main():
    tbox = Graph().parse(SCAT_TTL)
    shapes = Graph().parse(data=SHAPES, format="turtle")
    bad = 0
    for status, missing, as_done, want in CASES:
        got = run(tbox, shapes, status, missing, as_done)
        ok = got == want
        bad += not ok
        label = f"status={status} missing={','.join(missing) or '-'} as_done={as_done}"
        print(f"{'ok  ' if ok else 'DIFF'} {label}: got {got} want {want}")
    print(f"{len(CASES) - bad} of {len(CASES)} cases equal the oracle")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
