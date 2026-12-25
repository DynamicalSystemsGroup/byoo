"""WP6b-2 R-6 (B2): each rule the complex holds in its tool's code, not in its shapes, is carried with a citation
of the code lines (kcg at 5216ac9) and has a case it refuses (a warning rule: a case it finds).

The rules of the code route are those no published shape states and no published shape is mapped to. Each
cites `src/kcg/<file>.py:<lines>` at the head of its note, and the alignment's row for it repeats the citation.
Each case changes one thing in the valid synthetic complex and the rule finds it, about the record changed.
"""

from __future__ import annotations

import re

import glossary_graphs as gg
import pytest
from glossary_entry import domain as entry
from rdflib import Literal
from test_glossary_alignment import rows

from byoo.domain import Registry, run

VALID = {f.rule for f in entry.findings(gg.valid())}
"""The rules that find anything on the valid complex (none), judged once."""
CITATION = re.compile(r"^src/kcg/\w+\.py:\d+(-\d+)?(, (src/kcg/\w+\.py:)?\d+(-\d+)?)*$")


def _set(element: str, key: str, *values):
    def change(g):
        node = gg.iri(element)
        predicate = gg.KC[key] if key == "boundedBy" else gg.GLOSSARY[key]
        g.remove((node, predicate, None))
        for v in values:
            g.add((node, predicate, v if not isinstance(v, str) else Literal(v)))

    return change


def _second_edge(g):
    gg.add(g, "aud-a__trusts__src-s-again", "trusts", ("aud-a", "src-s"))


def _second_face(g):
    gg.add(g, "face-again", "canonical-definition", (gg.TRUSTS, gg.USES, gg.DEFINES),
           provenance="inferred")  # fmt: skip


def _gap(g):
    gg.add(g, "t-lone", "term", name="lone")
    gg.add(g, "aud-a__uses__t-lone", "uses", ("aud-a", "t-lone"))


CASES = {
    # rule: (the change, the record it finds)
    "GLO-EDGE-ENDS": (
        _set(gg.TRUSTS, "boundedBy", gg.iri("aud-a"), gg.iri("aud-b")),
        gg.TRUSTS,
    ),
    "GLO-FACE-SIDES": (
        _set(
            gg.FACE, "boundedBy", gg.iri(gg.TRUSTS), gg.iri("aud-b__trusts__src-s"), gg.iri(gg.USES)
        ),
        gg.FACE,
    ),
    "GLO-SIGNOFF": (_set(gg.FACE, "provenance", "explicit"), gg.FACE),
    "GLO-EDGE-ONCE": (_second_edge, gg.TRUSTS),
    "GLO-FACE-ONCE": (_second_face, gg.FACE),
    "GLO-SOURCE-LICENSE": (_set("src-s", "license"), "src-s"),
    "GLO-DEFINITION-CITED": (_set(gg.DEFINES, "locator"), gg.DEFINES),
    "GLO-GAP": (_gap, "aud-a__uses__t-lone"),
}


def test_the_code_rules_are_the_rules_no_published_shape_states_or_is_mapped_to():
    assert entry.CODE_HELD
    shaped = set(entry.SHAPE_RULES.values()) | set(entry.MAPPED.values())
    assert set(entry.CODE_HELD) == set(entry.REGISTRY.rules) - shaped
    assert {"GLO-SIGNOFF", "GLO-EDGE-ENDS"} <= set(entry.CODE_HELD)


@pytest.mark.parametrize("rule", sorted(CASES))
def test_each_code_rule_cites_the_lines_of_kcg_and_the_alignment_repeats_them(rule):
    citation = entry.CODE_HELD[rule]
    assert CITATION.match(citation), citation
    assert entry.REGISTRY.rules[rule].note.startswith(citation + ": ")
    assert rows("Rules held in kcg's code")[citation][0].strip("`") == rule


def test_every_code_rule_has_a_case():
    assert set(CASES) == set(entry.CODE_HELD)


@pytest.mark.parametrize("rule", sorted(CASES))
def test_each_code_rule_finds_its_case_and_nothing_on_the_valid_complex(rule):
    change, element = CASES[rule]
    assert rule not in VALID
    g = gg.valid()
    change(g)
    found = [f for f in entry.findings(g) if f.rule == rule]
    assert str(gg.iri(element)) in {f.record for f in found}, found
    assert {f.tier for f in found} == {entry.REGISTRY.rules[rule].tier}


def _found(rule: str, g) -> list:
    """The findings of one code rule alone, through the base's runner with the entry's checks (the shapes, which
    the cases above run through `findings`, are left out)."""
    one = Registry({rule: entry.REGISTRY.rules[rule]}, entry.REGISTRY.exceptions)
    return list(run(one, entry.DOMAIN, entry.records(g), checks=entry.CHECKS))


@pytest.mark.parametrize(
    "provenance, signed, refused",
    [
        ("explicit", ("signedOffBy", "signedOffAt"), False),
        ("explicit", ("signedOffBy",), True),
        ("explicit", ("signedOffAt",), True),
        ("inferred", (), False),
        ("inferred", ("signedOffBy",), True),
    ],
)
def test_a_sign_off_goes_with_explicit_and_only_with_it(provenance, signed, refused):
    g = gg.valid()
    _set(gg.FACE, "provenance", provenance)(g)
    for key in signed:
        _set(gg.FACE, key, "x")(g)
    found = _found("GLO-SIGNOFF", g)
    assert bool(found) is refused, found


@pytest.mark.parametrize(
    "signed, place",
    [((), "provenance"), (("signedOffBy", "signedOffAt"), None)],
    ids=["unsigned", "signed"],
)
def test_a_face_holding_explicit_among_several_provenances_is_read_explicit(signed, place):
    """A value read from the graph is read by its members, as the pairing reads a record's graph: a face whose
    provenance values include `explicit` is explicit, so it needs both sign-off fields and is not refused for
    holding them."""
    g = gg.valid()
    _set(gg.FACE, "provenance", "explicit", "inferred")(g)
    for key in signed:
        _set(gg.FACE, key, "x")(g)
    found = [(f.record, f.place) for f in _found("GLO-SIGNOFF", g)]
    assert found == ([] if place is None else [(str(gg.iri(gg.FACE)), place)]), found


def test_a_sign_off_field_holding_only_blank_values_is_not_held():
    g = gg.valid()
    _set(gg.FACE, "provenance", "explicit")(g)
    _set(gg.FACE, "signedOffBy", "", " ")(g)
    _set(gg.FACE, "signedOffAt", "x")(g)
    found = [(f.record, f.place) for f in _found("GLO-SIGNOFF", g)]
    assert found == [(str(gg.iri(gg.FACE)), "provenance")], found


@pytest.mark.parametrize(
    "edge, ends, refused",
    [
        (gg.TRUSTS, ("aud-a", "src-s"), False),
        (gg.TRUSTS, ("t-word", "src-s"), True),
        (gg.USES, ("aud-a", "src-s"), True),
        (gg.DEFINES, ("aud-a", "src-s"), True),
        (gg.DEFINES, ("t-word",), False),  # a missing vertex is GLO-EDGE's, not a wrong one
    ],
)
def test_an_edge_joins_the_vertex_types_of_its_type_only(edge, ends, refused):
    g = gg.valid()
    _set(edge, "boundedBy", *(gg.iri(v) for v in ends))(g)
    found = [f for f in _found("GLO-EDGE-ENDS", g) if f.record.endswith(edge)]
    assert bool(found) is refused, found
