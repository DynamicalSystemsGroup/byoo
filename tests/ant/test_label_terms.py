"""ANT's actant label is one plain text: the shape ANT-ACTANT-IDENTITY (`sh:datatype xsd:string`, copied from
ant-rdf) refuses a label written as a language-tagged literal or as a literal of another datatype, and accepts
one written as an `xsd:string` literal, the same text as a plain literal. Pinned on the entry's own judge over
the worked case `hotel-keys`, with the fob's label written each way.
"""

from __future__ import annotations

import copy

import pytest
from ant_entry import cases

FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
XSD = "http://www.w3.org/2001/XMLSchema#"
RULE = "ANT-ACTANT-IDENTITY"


def _findings_on_the_fob(label):
    records = copy.deepcopy(cases.read_case("hotel-keys"))
    records[FOB]["fields"]["label"] = [label]
    return [
        f
        for f in cases.step_findings(cases.graph_of(records))
        if f.id == RULE and f.record == FOB and f.sense == "hard"
    ]


@pytest.mark.parametrize(
    "label",
    [
        {"@value": "Weighted brass fob", "@language": "en"},
        {"@value": "7", "@type": XSD + "integer"},
    ],
    ids=["language-tagged", "integer"],
)
def test_a_label_that_is_not_an_xsd_string_is_refused_by_the_identity_shape(label):
    assert _findings_on_the_fob(label)


@pytest.mark.parametrize(
    "label",
    ["Weighted brass fob", {"@value": "Weighted brass fob", "@type": XSD + "string"}],
    ids=["plain", "xsd-string"],
)
def test_a_label_written_as_an_xsd_string_is_accepted_by_the_identity_shape(label):
    assert not _findings_on_the_fob(label)
