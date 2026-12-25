"""Two states that are not the same state do not have the same version.

The version is the hash of a text, and the text once left some kinds apart by nothing: a whole number key and a text
key (JSON writes both as a text), a tuple and a list (JSON has no tuple), a text that is the `repr` of a kind the version
writes by its `repr` (a set, a byte string, a decimal, a date ...), an exact `Counter`, `OrderedDict` or `defaultdict`
and a mapping with the same content, and two cycles that differ only in which ancestor they hold. The judge keeps the
verdict of a state under its version (`judge._digest`), so a collision is a verdict of one state given to another: a
failure that opens. This file is the matrix of such pairs, and an oracle that names the kind of every part (`sig`),
over states drawn at random from the kinds that once collided.
"""

from __future__ import annotations

import random

import pytest
from step_version_pairs import PAIRS, random_value, sig

from byoo.step.state import state_version, version_text


def of(note):
    return state_version("s", {"b": {"type": "book", "note": note}})


@pytest.mark.parametrize(("label", "make_a", "make_b"), PAIRS, ids=[p[0] for p in PAIRS])
def test_two_states_that_differ_in_a_kind_have_two_versions(label, make_a, make_b):
    assert of(make_a()) != of(make_b())


@pytest.mark.parametrize(("label", "make_a", "make_b"), PAIRS, ids=[p[0] for p in PAIRS])
def test_the_pair_has_two_versions_whatever_part_of_the_state_holds_it(label, make_a, make_b):
    a = state_version("s", {"b": [{"x": make_a()}, 1]})
    b = state_version("s", {"b": [{"x": make_b()}, 1]})
    assert a != b


@pytest.mark.parametrize(("label", "make_a", "make_b"), PAIRS, ids=[p[0] for p in PAIRS])
def test_the_text_of_a_state_is_one_for_a_state_made_twice(label, make_a, make_b):
    assert version_text(make_a()) == version_text(make_a())
    assert version_text(make_b()) == version_text(make_b())


def test_the_version_is_that_of_the_content_over_random_states():
    rnd = random.Random(2312)
    by_sig: dict = {}
    by_version: dict = {}
    for _ in range(1500):
        value = random_value(rnd)
        s = sig(value)
        v = of(value)
        assert by_sig.setdefault(s, v) == v, (s, v, by_sig[s])
        assert by_version.setdefault(v, s) == s, (v, s, by_version[v])
    assert len(by_sig) > 600  # the vocabulary is small, and the draws still differ a good deal
