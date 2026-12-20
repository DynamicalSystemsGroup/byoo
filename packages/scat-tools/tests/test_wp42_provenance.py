"""WP42-R4: the provenance of every term's wording is in the docs, as it was in the ontology file.

`tests/golden/ttl_provenance_at_wp42.json` is the `scat:source`, `scat:authored` and `scat:verification` of every
term in `ontology/scat.ttl` at the revert tag `divergence/WP42` (extracted with rdflib). The docs table has a row
for each of those terms with the three values as they were. A user page names no decision, rule or work package, so
where an `authored` value cited one the page keeps what the value said besides the citation (nothing new is added, and none is left).
Later packages add rows: a row for a term the file did not have then is allowed.
"""

import json
import re
from pathlib import Path

REPO = Path(__file__).parents[1]
THEN = json.loads(
    (Path(__file__).parent / "golden" / "ttl_provenance_at_wp42.json").read_text("utf-8")
)
PAGE = (REPO / "docs" / "reference" / "ontology-sources.md").read_text(encoding="utf-8")
CITES = re.compile(
    r"\bD-\d{3}\b|\bWP\d+|\bMISSION\b|\bMission Amendment\b|\bR-\d+\b|chief engineer|\bPM\b|\bACE\b",
    re.IGNORECASE,
)
SCAT = "https://w3id.org/scat#"


def rows() -> dict[str, list[str]]:
    out = {}
    for line in PAGE.splitlines():
        if line.startswith("| `scat:"):
            cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
            out[cells[0].strip("`")] = cells[1:]
    return out


def test__wp42__the_table_has_a_row_for_each_term_that_had_provenance():
    have = rows()
    assert set(THEN) <= set(have)
    assert len(THEN) == 48  # the terms at the revert tag


def test__wp42__each_row_has_the_three_values_as_they_were():
    have = rows()
    for term, then in THEN.items():
        _, source, authored, verification = (c.strip() for c in have[term])
        assert source == then["source"], term
        assert verification == then["verification"], term
        if CITES.search(then["authored"]):
            assert not CITES.search(authored), term
        else:
            assert authored == then["authored"], term


def test__wp42__the_held_in_column_says_where_each_term_is_now():
    have = rows()
    from rdflib import Graph

    g = Graph().parse(REPO / "ontology" / "scat.ttl", format="turtle")
    in_ttl = {
        "scat:" + str(s).removeprefix(SCAT) for s in set(g.subjects()) if str(s).startswith(SCAT)
    }
    for term, cells in have.items():
        held = cells[0]
        assert held in {"ontology", "contracts and code", "docs", "dropped"}, term
        assert (held == "ontology") == (term in in_ttl), term


def test__wp42__the_ttl_states_no_provenance():
    from rdflib import Graph

    g = Graph().parse(REPO / "ontology" / "scat.ttl", format="turtle")
    for p in ("source", "authored", "verification"):
        assert (None, __import__("rdflib").URIRef(SCAT + p), None) not in g
