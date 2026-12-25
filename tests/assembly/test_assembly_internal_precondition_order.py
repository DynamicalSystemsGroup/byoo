"""`check_pair` and `facts_of` are internal (not exported): they read a process ontology, a domain declaration and a
tier declaration that are what they say, and their callers guarantee it. This pins the guarantee, so that it cannot
be broken silently: `check()` and `assemble` reach `check_pair`, and through it `facts_of`, only after check 1 (the
process ontology and the tiers) and check 2 (the domain ontology) have accepted their own declaration.

A spy stands in each of the two names where it is called. A pairing that check 1 or check 2 refuses (an entry that
is no declaration, a part that is none, a name that is no text) never reaches either; an accepted pairing reaches
each. The pin fails when the order is changed (checked in a scratch copy of the tree, not here).
"""

from __future__ import annotations

from dataclasses import replace

import declared_kinds_support as dks
import pytest

import byoo.assembly.pair as pair_module
from byoo import assembly
from byoo.assembly import AssemblyError, Pairing, assemble, check
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import Role

P = dks.full()

# a pairing that check 1 refuses (the process ontology or the tiers), and one that check 2 refuses (the domain)
CHECK1 = {
    "a role that is an int": replace(P, process=replace(P.process, roles=(5,))),
    "a process ontology that is none": replace(P, process=None),
    "a role whose name is an int": replace(P, process=replace(P.process, roles=(Role(5, None),))),
    "a stage that is not a text": replace(P, process=replace(P.process, stages=(5,))),
    "a tier that is none": replace(P, tiers=TierDeclaration(tiers=(None,))),
    "a tier whose name is an int": replace(
        P, tiers=TierDeclaration(tiers=(TierDecl(5, True, False, False),))
    ),
    "tiers that are none": replace(P, tiers=None),
}
CHECK2 = {
    "a type that is an int": replace(P, domain=replace(P.domain, types=(5,))),
    "a domain ontology that is none": replace(P, domain=None),
    "constraints that are an int": replace(P, domain=replace(P.domain, constraints=5)),
}
REFUSED = {**CHECK1, **CHECK2}


@pytest.fixture
def spied(monkeypatch):
    calls: dict[str, int] = {"check_pair": 0, "facts_of": 0}

    def spy(name, original):
        def wrapper(*args, **kw):
            calls[name] += 1
            return original(*args, **kw)

        return wrapper

    monkeypatch.setattr(assembly, "check_pair", spy("check_pair", assembly.check_pair))
    monkeypatch.setattr(pair_module, "facts_of", spy("facts_of", pair_module.facts_of))
    monkeypatch.setattr(assembly, "facts_of", spy("facts_of", assembly.facts_of))
    return calls


@pytest.mark.parametrize("pairing", REFUSED.values(), ids=REFUSED)
def test_check_reaches_neither_when_check_1_or_check_2_refuses(spied, pairing):
    outcome = check(pairing)
    assert outcome.reasons, "the pairing was meant to be refused by check 1 or check 2"
    assert outcome.check3 is None
    assert spied == {"check_pair": 0, "facts_of": 0}, spied


@pytest.mark.parametrize("pairing", REFUSED.values(), ids=REFUSED)
def test_assemble_reaches_neither_when_check_1_or_check_2_refuses(spied, pairing):
    with pytest.raises(AssemblyError):
        assemble(pairing)
    assert spied == {"check_pair": 0, "facts_of": 0}, spied


def test_check_reaches_both_when_check_1_and_check_2_accept(spied):
    outcome = check(P)
    assert outcome.accepted and outcome.check3 == ()
    assert spied["check_pair"] == 1 and spied["facts_of"] >= 1, spied


def test_assemble_reaches_both_when_check_1_and_check_2_accept(spied):
    assert assemble(P).pairing is P
    assert spied["check_pair"] == 1 and spied["facts_of"] >= 1, spied


def test_check_reaches_check_pair_when_the_pair_alone_is_refused(spied):
    # the pair's own kinds are judged inside `check_pair`, before `facts_of`
    outcome = check(replace(P, pair=replace(P.pair, derived=5)))
    assert outcome.check3, "the pair was meant to be refused by check 3"
    assert spied["check_pair"] == 1 and spied["facts_of"] == 0, spied


def test_the_pairings_that_check_1_and_check_2_refuse_are_refused_by_them():
    for name, pairing in CHECK1.items():
        assert check(pairing).check1, name
    for name, pairing in CHECK2.items():
        assert check(pairing).check2, name


def test_every_case_is_a_pairing_of_the_declared_kind():
    assert all(isinstance(p, Pairing) for p in REFUSED.values())
