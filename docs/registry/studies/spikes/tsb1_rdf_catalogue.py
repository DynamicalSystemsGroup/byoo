"""Spike for TS-B1 (option C, an RDF catalogue): can a DCAT 3 catalogue state entries by name and version, two
versions side by side, their attributes and their code reference, and be read with rdflib without running
any entry's code?

Questions:
  Q1. Does rdflib's DCAT namespace hold DCAT 3's versioning terms (dcat:version, dcat:hasVersion,
      dcat:previousVersion), or must they be written as plain IRIs?
  Q2. Can a catalogue find an entry by name and version, with two versions of one entry side by side?
  Q3. Are the attributes (and their citations) readable without importing the entry's code?
  Q4. Does adding a fourth entry change only data (a new Turtle file merged into the catalogue graph)?
  Q5. How long does reading a catalogue of 6 entries take, and of 600?

Run from the repository root (writes nothing; nothing installed):
    uv run --frozen --all-packages python docs/registry/studies/spikes/tsb1_rdf_catalogue.py
Exit 1 if an expectation recorded in tsb1_rdf_catalogue.out.txt fails.
"""

import sys
import time
import warnings

from rdflib import DCTERMS, Graph, Literal, Namespace
from rdflib.namespace import DCAT

failures = []


def expect(label, ok):
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


# Q1
for term in ("version", "hasVersion", "previousVersion"):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            iri = getattr(DCAT, term)
            note = f"; warns: {caught[0].message}" if caught else "; defined"
            print(f"Q1 rdflib DCAT.{term}: returns {iri}{note}")
        except AttributeError:
            print(f"Q1 rdflib DCAT.{term}: absent")
D3 = Namespace("http://www.w3.org/ns/dcat#")  # the same namespace IRI, opened, for DCAT 3's terms
expect(
    "Q1 DCAT 3 terms usable as plain IRIs", str(D3.version) == "http://www.w3.org/ns/dcat#version"
)

SENTINEL = "tsb1_sentinel_entry"  # never importable here; the catalogue only names it

CATALOGUE = f"""
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix reg:  <urn:spike:registry#> .
@prefix e:    <urn:spike:entry/> .

reg:processes a dcat:Catalog ; dct:title "process ontologies" ;
    dcat:resource e:light-1.0, e:light-1.1, e:heavy-0.2 .

e:light-1.0 a dcat:Resource ; dct:identifier "light" ; dcat:version "1.0" ;
    reg:code "{SENTINEL}:LIGHT_1_0" ;
    reg:attribute [ reg:key "who acts" ; reg:answer "a scribe (machine) and an ethnographer (person)" ;
                    reg:cites "role:ethnographer", "role:scribe" ] .
e:light-1.1 a dcat:Resource ; dct:identifier "light" ; dcat:version "1.1" ;
    dcat:previousVersion e:light-1.0 ; reg:code "{SENTINEL}:LIGHT_1_1" ;
    reg:attribute [ reg:key "who acts" ; reg:answer "as 1.0, and a reviewer" ;
                    reg:cites "role:ethnographer", "role:scribe", "role:reviewer" ] .
e:heavy-0.2 a dcat:Resource ; dct:identifier "heavy" ; dcat:version "0.2" ; reg:code "{SENTINEL}:HEAVY" .
"""

FOURTH = f"""
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix reg:  <urn:spike:registry#> .
<urn:spike:registry#processes> dcat:resource <urn:spike:entry/fourth-0.1> .
<urn:spike:entry/fourth-0.1> a dcat:Resource ; dct:identifier "fourth" ; dcat:version "0.1" ;
    reg:code "{SENTINEL}:FOURTH" .
"""

REG = Namespace("urn:spike:registry#")
FIND = """
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dct:  <http://purl.org/dc/terms/>
PREFIX reg:  <urn:spike:registry#>
SELECT ?e ?code WHERE { reg:processes dcat:resource ?e .
  ?e dct:identifier ?name ; dcat:version ?version ; reg:code ?code . }
"""


def find(g, name, version):
    rows = g.query(FIND, initBindings={"name": Literal(name), "version": Literal(version)})
    return [(str(r.e), str(r.code)) for r in rows]


g = Graph().parse(data=CATALOGUE, format="turtle")

# Q2
light_10, light_11 = find(g, "light", "1.0"), find(g, "light", "1.1")
print("Q2 light 1.0 ->", light_10, "; light 1.1 ->", light_11)
expect(
    "Q2 both versions of one entry found side by side", len(light_10) == 1 and len(light_11) == 1
)
prev = g.value(next(iter(g.subjects(D3.version, Literal("1.1")))), D3.previousVersion)
print("Q2 light 1.1 dcat:previousVersion ->", prev)
expect("Q2 the revision names its predecessor", str(prev).endswith("light-1.0"))
expect("Q2 an unknown version finds nothing", find(g, "light", "9") == [])

# Q3
entry = next(iter(g.subjects(D3.version, Literal("1.1"))))
attr = g.value(entry, REG.attribute)
cites = sorted(str(c) for c in g.objects(attr, REG.cites))
print("Q3 light 1.1 'who acts':", str(g.value(attr, REG.answer)), "; cites", cites)
expect("Q3 attributes and citations read as data", len(cites) == 3)
expect("Q3 no entry code imported", SENTINEL not in sys.modules)

# Q4
g.parse(data=FOURTH, format="turtle")
expect("Q4 a fourth entry found after merging one more file", find(g, "fourth", "0.1") != [])

# Q5
for n in (6, 600):
    body = "\n".join(
        f"<urn:spike:entry/x{i}> a <http://www.w3.org/ns/dcat#Resource> ; "
        f'<{DCTERMS.identifier}> "x{i // 2}" ; <http://www.w3.org/ns/dcat#version> "{i % 2}" .'
        for i in range(n)
    )
    t0 = time.perf_counter()
    gg = Graph().parse(data=body, format="turtle")
    hits = list(gg.subjects(D3.version, Literal("1")))
    ms = (time.perf_counter() - t0) * 1000
    print(f"Q5 {n} entries parsed and searched in {ms:.1f} ms ({len(hits)} with version 1)")
expect("Q5 still no entry code imported", SENTINEL not in sys.modules)

print("RESULT:", "pass" if not failures else f"{len(failures)} failed")
sys.exit(1 if failures else 0)
