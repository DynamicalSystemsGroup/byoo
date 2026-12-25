"""A version is a concurrency check: no state an author writes can have the version of another state by the way it is written.

The version text writes a part held in many places as `{"<shared>": <hash of its text>}`, a mapping whose keys cannot be
put in order as `{"<pairs>": [...]}`, a list that holds itself as the text `<a cycle n>` (n: the parts between it and the one it holds), a whole number past the limit on
digits as the text `<int 0x...>`, a deque as a text, and a value of an author's kind by its kind and identity. A state
that held a mapping or a text of exactly such a shape had the version of the state that held the real thing, so a landing
pinned at a version could be passed by a state that only looked like the one the version was of (a stale landing passed:
a collision fails open). The shapes an author's data can take are written apart: a key or a text that has the shape of
one of these markers gets one more `<` in front. Ordinary data that only begins with `<` (a tag, a comparison) is
written as it always was (pinned: the expected values are those of 07bfeb32).
"""

from __future__ import annotations

import hashlib
import json
from collections import deque

import pytest
from support import sizes

from byoo.shown import type_name
from byoo.step.state import state_version


def version(note):
    return state_version("s", {"b": {"type": "book", "note": note}})


def is_version(text):
    return isinstance(text, str) and len(text) == 64 and set(text) <= set("0123456789abcdef")


def hashed(text):
    return {"<shared>": hashlib.sha256(text.encode()).hexdigest()}


def test_a_mapping_that_has_the_shape_of_a_shared_part_is_told_from_the_shared_part():
    part = list(
        range(2000)
    )  # its text is long: a part held in two places is written as the hash of it
    real = {"a": part, "b": part}
    forged = {"a": hashed(json.dumps(part)), "b": hashed(json.dumps(part))}
    assert version(real) != version(forged)


def test_a_mapping_that_has_the_shape_of_a_long_shared_part_is_told_from_it_in_the_state_of_a_tuple_key():
    part = list(range(2000))
    real = {"a": part, "b": part, (1,): 0}
    forged = {"a": hashed(json.dumps(part)), "b": hashed(json.dumps(part)), (1,): 0}
    assert version(real) != version(forged)


def test_a_mapping_that_has_the_shape_of_the_pairs_of_a_mapping_is_told_from_the_mapping():
    real = {("x",): "b", (1, 2): "a"}
    pairs = sorted(json.dumps([list(k), v]) for k, v in real.items())
    assert version(real) != version({"<pairs>": pairs})


@pytest.mark.parametrize(
    "state",
    (
        {"<shared>": "0" * 64},
        {"<shared>": 1, "a": 2},
        {"<pairs>": []},
        {"<pairs>": ["[1, 2]"], "x": 1},
    ),
)
def test_a_mapping_with_a_key_of_the_shape_of_a_marker_is_told_from_one_with_another_key(state):
    keys = {k: (f"<{k}" if k.startswith("<") else k) for k in state}
    one, two = version(state), version({keys.get(k, k): v for k, v in state.items()})
    assert is_version(one) and is_version(two)
    assert one != two  # `<<shared>` is another key than `<shared>`


def test_mappings_with_keys_of_the_shape_of_markers_and_more_of_them_are_all_told_apart():
    keys = ["<shared>", "<<shared>", "<<<shared>", "<pairs>", "<<pairs>", "shared>", "<shared"]
    texts = [version({k: 1, "z": 2}) for k in keys] + [version({k: 1}) for k in keys]
    assert len(set(texts)) == len(texts)


def cycle():
    out: list = [1]
    out.append(out)
    return out


def test_a_text_that_is_the_cycle_marker_is_told_from_a_list_that_holds_itself():
    assert version(cycle()) != version([1, "<a cycle>"])
    assert version(cycle()) != version([1, "<<a cycle>"])
    assert version([1, "<a cycle>"]) != version([1, "<<a cycle>"])


def test_a_text_that_is_the_text_of_a_whole_number_past_the_limit_is_told_from_it():
    big = sizes.PAST_INT_DIGITS
    assert version([big]) != version([f"<int {hex(big)}>"])
    assert version([f"<int {hex(big)}>"]) != version([f"<<int {hex(big)}>"])


def test_a_text_that_is_the_text_of_a_deque_is_told_from_it():
    for text in ("deque([1, 2])", "<deque [1, 2]>", "<deque([1, 2])>", "<deque [1, 2] maxlen=3>"):
        assert version(deque([1, 2])) != version(text)
        assert version(deque([1, 2], maxlen=3)) != version(text)


def test_a_text_that_is_the_text_of_an_object_of_an_authors_kind_is_told_from_it():
    class Obj:
        pass

    one = Obj()
    text = f"<{type_name(one)} at {id(one):#x}>"
    assert version([one]) != version([text])
    assert version([one]) != version([f"<{text}"])


PINNED = {
    "angle keys and texts": "39c56e6efb3bcc2ca243f6c0b56c788399000490e576dddd2bc97de326774550",
    "texts that start like a marker": "b50c50cb849def3ab7898b6ad55622202ddfbeae0858caeae0da7f6750c518b0",
    "keys that start like a marker": "3f2ad880f665961cc586cc5d584ff7df060d99da84fdd86081e7290d043c0348",
    "an html note": "5fb6095a5301321e27e45aa165f46c8b866bb7d6aa662fc907973420fc15e87f",
}


def tags():
    return {
        "angle keys and texts": {"<b>": "<p>x</p>", "<": "<", ">": ">", "<a>": ["<i>", {"<j>": 1}]},
        "texts that start like a marker": {
            "n": "<a cycle",
            "m": "a cycle>",
            "k": "<int>",
            "j": "<shared",
            "i": "<pairs>x",
            "h": "<deque>",
        },
        "keys that start like a marker": {"<shared": 1, "shared>": 2, "<pair>": 3, "<a cycle": 4},
        "an html note": {"note": "<h1>Title</h1><!-- c --><br/>", "t": ("<x>", "<y>")},
    }


@pytest.mark.parametrize("name", PINNED)
def test_data_that_only_begins_with_an_angle_bracket_has_the_version_it_always_had(name):
    assert version(tags()[name]) == PINNED[name]
