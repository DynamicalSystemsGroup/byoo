"""WP6b-2 R-6 (B3): the glossary's worked data loads with only its planted findings.

`glossary_entry.worked` is a synthetic complex on an invented subject, in the complex's own written form. Judged
by the entry it has exactly the findings its own ledger plants (`worked/planted.tsv`), each soft, so it is in the
domain's shape; it holds every record type and a canonical definition signed off (the data the pairing's
sign-off coupling reads, B4). `synthetic()` repeats it to the size the locality measurement uses (default 9).
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from glossary_entry import domain as entry
from rdflib import Namespace, URIRef
from test_glossary_guides import part

GLOSSARY = Namespace("https://example.org/glossary#")
KC = Namespace("https://w3id.org/kc#")


def ledger() -> Counter:
    """The planted findings as the worked data's own ledger lists them: (rule, record, tier)."""
    path = Path(part("worked").__file__).parent / "planted.tsv"
    assert path.is_file(), "the worked data has no ledger of its planted findings"
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert lines[0].split("\t")[:3] == ["rule", "element", "tier"]
    rows = [line.split("\t") for line in lines[1:]]
    return Counter((rule, str(GLOSSARY[element]), tier) for rule, element, tier, *_ in rows)


def test_the_worked_data_loads_with_only_its_planted_findings_each_soft():
    graph = part("worked").graph()
    assert entry.records(graph), "the worked data holds no record"
    found = entry.findings(graph)
    assert ledger(), "the ledger plants nothing"
    assert Counter((f.rule, f.record, f.tier) for f in found) == ledger()
    assert {f.sense for f in found} == {"soft"}


def test_the_worked_data_holds_every_record_type_and_a_canonical_definition_signed_off():
    records = entry.records(part("worked").graph())
    assert {r.type for r in records} == set(entry.DOMAIN.record_types)
    keys = ("signedOffBy", "signedOffAt")
    signed = [r for r in records if r.values.get("provenance") == "explicit"]
    assert signed and all(r.values.get(k) for r in signed for k in keys)


def test_the_worked_data_is_synthetic():
    graph = part("worked").graph()
    named = {n for t in graph for n in (t[0], t[2]) if isinstance(n, URIRef)}
    assert named and all(str(n).startswith(("https://example.org/", str(KC))) for n in named)
    urls = [str(o) for o in graph.objects(None, entry.FIELD_PREDICATES["url"])]
    assert urls and all(u.startswith("https://example.org/") for u in urls)
    members = {str(n) for n in graph.objects(GLOSSARY["_complex"], KC.hasElement)}
    assert {r.id for r in entry.records(graph)} == members


def test_the_synthetic_graph_has_the_default_size_and_is_the_worked_complex_repeated():
    worked = part("worked")
    kinds = Counter(r.type for r in entry.records(worked.synthetic()))
    once = Counter(r.type for r in entry.records(worked.graph()))
    assert kinds.total() == worked.MEASURED_RECORDS
    copies = kinds["canonical-definition"] // max(once["canonical-definition"], 1)
    assert copies >= 1 and all(kinds[k] >= copies * n for k, n in once.items())
