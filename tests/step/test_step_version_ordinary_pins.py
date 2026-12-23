"""The version of an ordinary state is the text it has always been.

An ordinary state holds mappings with text keys, lists, texts, numbers, truth values, none (and the kinds that are written
by their `repr`: bytes, sets, a decimal, a date ...), and no text that looks like what the version writes for a kind.
A18f told the kinds that the text left apart by nothing (a tuple, a key that is not a text, an exact `Counter`,
`OrderedDict` or `defaultdict`, a cycle): only a state that holds one of those, or a text that has the shape of what is
written for a kind, has a version other than the one it had at 07bfeb32. A version is stored and compared (the git
store's trajectory, an export): the versions below are those of the code of 07bfeb32 for 300 seeded states of text keys, and for
the ordinary states of `step_version_corpus.named()`, and they must not change.
"""

from __future__ import annotations

import hashlib
import json
import random

import pytest
from step_version_corpus import named

from byoo.step.state import state_version, version_text

NAMED_AT_07BFEB32 = {
    "empty": "725c7c46395be1b0c3151effeccacc7a615e2d4c45fc18784d6383e337dc71b1",
    "digit sets": "c38aba510e69c69f41464ffb25dacd426b3493c7a13a94fbb78a4e8e842c095b",
    "numbers": "d54ad914aefd9959d7b81d522f4943b8b52403f905dd1cecd72984ff56dd810a",
    "unicode": "c61b29d0caa949c8eaf04236c823c3449a841764e0c6bab33572e42ff1697405",
    "bytes": "5bb599fd47addbec3004fd2c504034adce7414061c5c6bd676fd66c96c8e5b43",
    "dates": "852ca9e448ae3ad400dbed0e8f8aa5e457a126c10b1245a724121c79a5600651",
    "standard kinds": "097e14d8e300d390d7224bd786e5f094dc71fcf8cad1b803b741d4053997a261",
    "ellipsis": "101a22fa9c323ffc005c214369bf7bb5a481980d547885303490ec5df9686844",
}
SEEDED = "1e33352b1b621697c203fbba9caf7bd9b19e6d47289a1e6dcba318fce22fd8fd"


def _gen(rnd, depth=0):
    k = rnd.randrange(7)
    if depth > 3 or k < 3:
        return rnd.choice([1, "x", None, 1.5, True, b"b", "a b", "(x)", "{y}", "<z>", "set", "j"])
    if k == 3:
        return [_gen(rnd, depth + 1) for _ in range(rnd.randrange(4))]
    if k == 4:
        return {
            rnd.choice(["a", "b", "c", "d"]): _gen(rnd, depth + 1) for _ in range(rnd.randrange(4))
        }
    if k == 5:
        return {1, 2}
    return {3, 4, 5}


def seeded(seed=1, n=300):
    rnd = random.Random(seed)
    return [{"x": _gen(rnd)} for _ in range(n)]


def version(note):
    return state_version("st", {"b": {"type": "book", "note": note}})


@pytest.mark.parametrize("name", NAMED_AT_07BFEB32)
def test_the_version_of_an_ordinary_state_is_what_it_was_at_07bfeb32(name):
    assert version(named()[name]) == NAMED_AT_07BFEB32[name]


def test_the_version_of_300_seeded_ordinary_states_is_what_it_was_at_07bfeb32():
    h = hashlib.sha256()
    for note in seeded():
        h.update(version(note).encode())
    assert h.hexdigest() == SEEDED


JSON_LIKE = [
    '{"name": "c9"}',
    '{"a": 1, "b": [1, 2]}',
    '{"a": null}',
    "{'a': 1}",
    "{1: 2}",
    "{1: 'a', 2: 'b'}",
    "{x}",
    "{}",
    '{"a": "b, c"}',
    "(x)",
    "{0} items",
]


@pytest.mark.parametrize("text", JSON_LIKE)
def test_a_text_that_looks_like_a_mapping_but_is_no_set_has_the_version_it_always_had(text):
    for state in (["s", {"b": text}], ["s", {"b": [text, {text: 1}]}]):
        assert version_text(state) == json.dumps(state, sort_keys=True)


def test_a_tuple_that_is_a_key_or_a_member_of_a_set_is_written_as_the_list_it_was():
    """A key and a member of a set hold no list, so a tuple in them, and a tuple in that tuple, need no tag."""
    key = version_text(["s", {(("a", 1), 2): 1}])
    assert key == json.dumps(["s", {"<pairs>": ['[[["a", 1], 2], 1]']}])
    member = version_text(["s", {((1,), 2)}])
    assert member == json.dumps(["s", "{[[1], 2]}"])
