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
    "nested": "aea160e3dc6f9ecb623b1beb124ffabdba8760aa52b09a003cc678511c4d3824",
    "digit sets": "c38aba510e69c69f41464ffb25dacd426b3493c7a13a94fbb78a4e8e842c095b",
    "numbers": "d54ad914aefd9959d7b81d522f4943b8b52403f905dd1cecd72984ff56dd810a",
    "unicode": "c61b29d0caa949c8eaf04236c823c3449a841764e0c6bab33572e42ff1697405",
    "bytes": "5bb599fd47addbec3004fd2c504034adce7414061c5c6bd676fd66c96c8e5b43",
    "dates": "852ca9e448ae3ad400dbed0e8f8aa5e457a126c10b1245a724121c79a5600651",
    "standard kinds": "097e14d8e300d390d7224bd786e5f094dc71fcf8cad1b803b741d4053997a261",
    "int keys": "096310798caeb624ef9c214977d9bafa3eab51220dd0484ec1cbc0af49004190",
    "float keys": "a5e8db15919b99cd374cd80e7a746fce573128da856efde65f49a1c4b457d82e",
    "truth keys": "22efc39e972953d922d2c69c2b9c9d6705bfbaf8ea0417c6b1c93fdde0a6336e",
    "none key": "71dacc8ba608952b7f2743a35be660bd512d9f25babb2aa33b51deafc27c059e",
    "ordered": "dab3ad6bf61ab239d78abd790126996d16127616d37d03b7d4d188d0332d04a6",
    "default": "e03504da6ac5acd8993130b68f752eced0f03528e8b355457cee58bbc13b3e90",
    "ellipsis": "101a22fa9c323ffc005c214369bf7bb5a481980d547885303490ec5df9686844",
}
AT_2819AF2D = {
    "cycle": "9629bfa35a856219c40e40be6f2aeb11ae4d4c00a0e8c1a7782085c276b42b69",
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
SEEDED_AT_07BFEB32 = "b2991034c61dffaf2e1670453feadeda3d184fd8cc9d68377ae09682bd29dc1b"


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
