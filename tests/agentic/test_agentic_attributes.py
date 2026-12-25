"""WP6b-2 R-4 (B1; mission R-13, PC-33): the agentic process's when-and-why attributes.

Every required key is answered in words with citations, each citation names a declaration the entry makes
(read here independently of the base's check, and by the check), and a copy of the process with any one key
taken away is refused by assembly (RR-80), as is a copy citing a declaration the entry does not make (RR-81).
"""

from __future__ import annotations

import dataclasses

import pytest
from agentic_entry import process as ag

from byoo.assembly import DomainDeclaration, Pairing, check
from byoo.assembly.attributes import check_attributes
from byoo.process import REQUIRED_KEYS, Citation


def _declared(kind: str, names: tuple[str, ...]) -> bool:
    """Whether the entry declares what a citation names (an independent reading of the entry)."""
    o, t = ag.ONTOLOGY, ag.TIERS
    acts = {a.name: a for a in o.actions}
    table = {
        "role": lambda n: n in {r.name for r in o.roles},
        "action": lambda n: n in acts,
        "attachment": lambda a, n: a in acts and n in {x.name for x in acts[a].attachments},
        "status change": lambda n: n in {c.id for c in o.status_changes},
        "permission rule": lambda r, a: (r, a) in {(p.role, p.action) for p in o.permissions},
        "admissibility entry": lambda n: n in {e.action for e in o.admissibility},
        "tier": lambda n: n in {x.name for x in t.tiers},
        "waiver rule": lambda n: n in {w.tier for w in t.waiver_rules},
    }
    assert kind in table, f"a citation of a kind this test does not read: {kind!r}"
    return table[kind](*names)


def test_every_required_key_is_answered_in_words_with_citations():
    by_key = {a.key: a for a in ag.ONTOLOGY.attributes}
    assert tuple(by_key) == REQUIRED_KEYS
    for key, a in by_key.items():
        assert not a.silent and a.answer.strip() and a.cites, key


def test_each_citation_names_a_declared_item():
    assert ag.ONTOLOGY.attributes
    for a in ag.ONTOLOGY.attributes:
        for c in a.cites:
            assert _declared(c.kind, tuple(c.names)), (a.key, c)
    assert check_attributes(ag.ONTOLOGY, ag.TIERS) == ()


def test_the_signature_and_the_person_are_cited_where_the_signing_is_answered():
    signed = next(a for a in ag.ONTOLOGY.attributes if a.key == REQUIRED_KEYS[-1])
    cites = {(c.kind, *c.names) for c in signed.cites}
    assert ("attachment", "accept", ag.ACCEPTANCE) in cites
    assert ("role", ag.CHIEF_ENGINEER) in cites


def _without(key: str):
    kept = tuple(a for a in ag.ONTOLOGY.attributes if a.key != key)
    return dataclasses.replace(ag.ONTOLOGY, attributes=kept)


@pytest.mark.parametrize("key", REQUIRED_KEYS)
def test_a_copy_missing_a_key_is_refused(key):
    copy = _without(key)
    assert len(copy.attributes) == len(ag.ONTOLOGY.attributes) - 1, "the key was there to remove"
    got = check_attributes(copy, ag.TIERS)
    assert [r.id for r in got] == ["RR-80"] and key in str(got[0])
    outcome = check(Pairing(process=copy, domain=DomainDeclaration(), tiers=ag.TIERS))
    assert any(r.id == "RR-80" for r in outcome.check1)


def test_a_copy_citing_an_undeclared_item_is_refused():
    first = ag.ONTOLOGY.attributes[0]
    stray = dataclasses.replace(first, cites=(*first.cites, Citation("role", ("no-such-role",))))
    copy = dataclasses.replace(ag.ONTOLOGY, attributes=(stray, *ag.ONTOLOGY.attributes[1:]))
    assert [r.id for r in check_attributes(copy, ag.TIERS)] == ["RR-81"]
