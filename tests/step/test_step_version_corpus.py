"""The version of an ordinary state is the text it has always been.

The version text was rewritten to write every plain kind by content, to put keys and set members in order without a
method of theirs, and to write a part held in many places once. A state with none of that (no subclass, no sharing, no tuple
key, nothing written by identity) must keep its version byte for byte, since a version is stored and compared: this file
pins the versions of 23 hand-made states and of 300 seeded ones (the reviewer's probe `corpus.py` of the A18b review, with the
states of `step_version_corpus.py`), the expected values produced by the code of 07bfeb32 (the states it could write)
and of 2819af2d (the states it raised for), each run in a scratch copy of that commit.
"""

from __future__ import annotations

import hashlib

import pytest
from step_version_corpus import later, named, seeded, tuple_keys

from byoo.step.state import state_version

AT_07BFEB32 = {
    "empty": "725c7c46395be1b0c3151effeccacc7a615e2d4c45fc18784d6383e337dc71b1",
    "nested": "2962549111846316fc0da5a184520b7df211c96ec8b48eea9ddb457281f18e67",
    "digit sets": "c38aba510e69c69f41464ffb25dacd426b3493c7a13a94fbb78a4e8e842c095b",
    "numbers": "d54ad914aefd9959d7b81d522f4943b8b52403f905dd1cecd72984ff56dd810a",
    "unicode": "c61b29d0caa949c8eaf04236c823c3449a841764e0c6bab33572e42ff1697405",
    "bytes": "5bb599fd47addbec3004fd2c504034adce7414061c5c6bd676fd66c96c8e5b43",
    "dates": "852ca9e448ae3ad400dbed0e8f8aa5e457a126c10b1245a724121c79a5600651",
    "standard kinds": "097e14d8e300d390d7224bd786e5f094dc71fcf8cad1b803b741d4053997a261",
    "int keys": "661baeaecedc51e201a5a5444064c9d526488ae59c5ed50307b49d5e20fe7163",
    "float keys": "0b04324f2393572d21c94df8e92ba6c4d0aaf9f60e40ff7d8a82b3e8187f28fd",
    "truth keys": "9800d793f28b3b6bd374b648d86aa88776153c4c4be9555c03bb3670bf36aea8",
    "none key": "f5a336c522299696c2b61f92adf245626ac7378566a9f3109a8605f29882b376",
    "ordered": "aa791376de393d881e3b752bce5a3bdbcd0fed4492fadfb040a26c23676ee160",
    "default": "334c40a41c3c91bb87f6c6978d9896b7e478e8673c0f0090f9a5b50f62aa8ebd",
    "ellipsis": "101a22fa9c323ffc005c214369bf7bb5a481980d547885303490ec5df9686844",
}
AT_2819AF2D = {
    "cycle": "2ef858d455addc59fcae8bfec9c78d34e493177f65b48a00d01eac786227b4bc",
    "mixed keys": "16207e393d8ba8e97050f6afcf98eacca814d27154e65c7f93d7a3a87e134e6b",
    "int keys beside a text key of the record": "0928245a2a74ad95c9a1e8ac3a5c1af3c7cad06994fa380bea22929ca7210388",
    "huge whole number key": "dba440844bc377209b781fda2f13da70d79f4e8b12c265fd1982a521c6032e5e",
    "huge whole number": "0c30ea5de10abf8d9df2c0056401c97bce4b053ce486e325962d2e0623cbe15c",
}
TUPLE_KEYS_AT_2819AF2D = {
    "tuple keys": "06ddc8f8e5a2e0ae091442c3a408b2d3a09d3ba3f4e9c94aa870114c48ccc414",
    "tuple key beside plain keys": "ce12e0f5c5cbb7ceba6fdb1a0aca8b53b34d08bfafa26da734212b82ca38fde3",
    "tuple keys of texts": "0a38e9698bea52c3b8f524e21ee0c2d5e2ea1799dabdc9a874772f9ec4d30c20",
}
SEEDED_AT_07BFEB32 = "15de1b8a251b03be47087fa0f79ed6255b17fc23faefa9d03e655f86b7c79d80"


def version(note):
    return state_version("st", {"b": {"type": "book", "note": note}})


@pytest.mark.parametrize("name", AT_07BFEB32)
def test_the_version_of_an_ordinary_state_is_what_it_was_at_07bfeb32(name):
    assert version(named()[name]) == AT_07BFEB32[name]


@pytest.mark.parametrize("name", AT_2819AF2D)
def test_the_version_of_a_state_that_was_given_a_text_after_07bfeb32_is_what_it_was(name):
    assert version(later()[name]) == AT_2819AF2D[name]


@pytest.mark.parametrize("name", TUPLE_KEYS_AT_2819AF2D)
def test_the_version_of_a_state_with_a_tuple_key_is_what_it_was(name):
    assert version(tuple_keys()[name]) == TUPLE_KEYS_AT_2819AF2D[name]


def test_the_version_of_300_seeded_states_is_what_it_was_at_07bfeb32():
    h = hashlib.sha256()
    for note in seeded():
        h.update(version(note).encode())
    assert h.hexdigest() == SEEDED_AT_07BFEB32


def test_every_pinned_name_is_a_state_of_the_corpus():
    assert set(AT_07BFEB32) == set(named())
    assert set(AT_2819AF2D) == set(later())
    assert set(TUPLE_KEYS_AT_2819AF2D) == set(tuple_keys())
