"""Each domain text built of several shown parts is bounded as a whole, with the combined hostile text where a
caller's name stands.

- A declaration error's text is its refusals one to a line, at most `TEXT_BOUND` characters, however many refusals
  there are.
- The identity checker words a group that shares an identity once, bounded there: every finding of the group holds
  that one text, the very object (a finding keeps a message already within the bound as it is).
- A refusal of the loader, of the conformance adapter, and of the guidance store is one text the formatter returned
  whole (`byoo.shown.bounded_text`): the formatter spy marks each text the formatter returns and keeps each text it
  escaped, and the refusal is the mark and the last text escaped, the whole refusal (a text that begins with a shown
  name begins with the mark too, so the mark alone does not tell).
"""

from __future__ import annotations

import pytest
from rdflib import RDF, BNode, Graph, Literal, Namespace
from rdflib.namespace import OWL, SH
from support.hostile import TAG, combined, formatter_spy

from byoo.domain import (
    DeclarationError,
    Domain,
    FieldDecl,
    Record,
    RecordTypeDecl,
    conform,
    load_domain,
    load_registry,
    run,
)
from byoo.domain.guidance import Guidance
from byoo.shown import NAME_SHOWN, TEXT_BOUND

BOOK = RecordTypeDecl("book", "book", None, None, (FieldDecl("title", None, None, None),), ())
DOMAIN = Domain({"book": BOOK}, {})
RULE = {
    "kind": "field-presence",
    "tier": "t",
    "sense": "hard",
    "types": ["book"],
    "fields": ["title"],
}
# each refusal (each id of a group) shows the combined text as a name, at least its first `NAME_SHOWN` characters,
# so this many of them hold more than `TEXT_BOUND` characters together: a text not bounded as a whole is past it
REFUSALS = TEXT_BOUND // NAME_SHOWN + 1
"""Rules refused (records sharing an identity), each naming the combined text: together past the bound of one text."""


def test_a_declaration_error_of_many_refusals_is_at_most_the_bound():
    rules = {f"R{i}": {**RULE, "tier": combined()} for i in range(REFUSALS)}
    with pytest.raises(DeclarationError) as e:
        load_registry({"rules": rules, "exceptions": {}}, DOMAIN, ("t",))
    assert len(e.value.refusals) >= REFUSALS
    assert len(str(e.value)) <= TEXT_BOUND


def test_the_findings_of_a_group_sharing_an_identity_hold_one_bounded_text():
    rule = {**RULE, "kind": "identity-unique"}
    registry = load_registry({"rules": {"R": rule}}, DOMAIN, ("t",))
    records = [Record(combined(), "book", {"title": "same"}) for _ in range(REFUSALS)]
    got = run(registry, DOMAIN, records)
    assert len(got) == REFUSALS
    assert all(f.message is got[0].message for f in got)
    assert len(got[0].message) <= TEXT_BOUND


LIB = Namespace("https://example.org/shelf#")
EX = Namespace("urn:example:shelf:")
CONFORM = Namespace("https://w3id.org/byoo/conform#")


def loader_two_targets() -> None:
    g = Graph()
    place = LIB["f-place"]
    g.add((LIB.Book, RDF.type, OWL.Class))
    g.add((LIB.Book, LIB.key, Literal("book")))
    g.add((LIB.Book, LIB.optionalField, place))
    g.add((place, RDF.type, LIB.Field))
    g.add((place, LIB.key, Literal(combined())))
    for c in "ab":
        g.add((place, LIB.targetType, Literal("x" + c)))
    load_domain(g, LIB)


def conform_undeclared_rule() -> None:
    s, d = Graph(), Graph()
    s.add((EX.S, RDF.type, SH.NodeShape))
    s.add((EX.S, SH.targetClass, EX.Book))
    s.add((EX.S, SH.nodeKind, SH.Literal))
    s.add((EX.S, CONFORM.rule, Literal(combined())))
    d.add((BNode("x"), RDF.type, EX.Book))
    conform(d, s, registry=load_registry({"rules": {"R": RULE}}, DOMAIN, ("t",)))


def guidance_kind_neither() -> None:
    Guidance().put("book", combined(), "content")


def guidance_held_twice() -> None:
    g = Guidance()
    g.put(combined(), "template", "content")
    g.put(combined(), "template", "content")


@pytest.mark.parametrize(
    "refuse",
    [loader_two_targets, conform_undeclared_rule, guidance_kind_neither, guidance_held_twice],
    ids=[
        "the loader, a target stated twice",
        "conform, a rule the registry does not declare",
        "guidance, a kind that is neither",
        "guidance, held twice",
    ],
)
def test_a_refusal_is_one_text_the_formatter_returned_whole(monkeypatch, refuse):
    escaped = formatter_spy(monkeypatch)
    with pytest.raises((ValueError, LookupError)) as e:
        refuse()
    text = str(e.value)
    assert escaped and text == TAG + escaped[-1], text[:200]
    assert len(text) <= TEXT_BOUND
