"""The text of a set is that of 07bfeb32, and a part held in many places is written as the whole hash of its text.

A set is written by the `repr` of its members when they are of exactly the kinds whose `repr` is their value (a text as
`{'a'}`, a truth value as `{True}`, a number, a byte string, none), not as the JSON text of the member (`{"a"}`,
`{true}`): the versions below are those 07bfeb32 gave these states, and a landing pinned at one of them must still
be told from one of another state. A part held in more than one place whose text is long is written as
`{"<shared>": <the sha256 of its text, 64 hexadecimal digits>}`: a digest cut short would make a collision of
two different parts cheap, and a collision fails open.
"""

from __future__ import annotations

import hashlib
import json
import re

import pytest

from byoo.step.state import state_version, version_text

PINNED = [
    pytest.param(
        {"a"}, "1847d73e577805fc0a5dddf42d762dd89e9084843d1b44b02ec193fcb5276b62", id="str"
    ),
    pytest.param(
        {True}, "caa5ea65e0044f5dca9819dbb5f6feee831bed1cd715d0881e664c1831b25f5e", id="bool"
    ),
    pytest.param(
        {False}, "1a61c7cedeec8da659be0cae43928b0be12e3193f40bde2dae09d908319a2d4d", id="bool0"
    ),
    pytest.param(
        {None}, "257b0463b09b926ec4f0fccd5988ec5179ea5ed3906f71118741e939a200b77a", id="none"
    ),
    pytest.param({5}, "4725e2d92561ae96d6fa325ebf97abc0b2996d832661a6443560b7072993431e", id="int"),
    pytest.param(
        {1.5}, "5b4ba33fba8be1d8498222d4242ee654465ff7ebd925523a227aa1867c1726c4", id="float"
    ),
    pytest.param(
        {b"x"}, "5a8d37e1e58687036abbcea9220befabc328b4a775dd9d579a0197e241ce0dce", id="bytes"
    ),
    pytest.param(
        {-3}, "defe11a31fcb3e3e5a3fc5d129441766874f04c104e10ea29c5bbd6132f76280", id="neg"
    ),
    pytest.param(
        {1e300}, "99d78d1db29e9a7ff57770120d7ef1640a61f2b095710d232bf0a6d31da439e7", id="bigfloat"
    ),
    pytest.param(
        frozenset({"a"}),
        "b0f633673b1a4ae565f6271e220bf0938c8fa36beb2ef81ff71f1af79b9ca704",
        id="frozen str",
    ),
    pytest.param(
        {"a", "b"}, "3a517f224a51986daa5090bd85f58f5cbe57d54cdd301c105ef0b0d97f1c3774", id="two str"
    ),
    pytest.param(
        set(), "633b3cf1b71dd02b56af0eede6b359f313e66d360b8768060ceb5309367f56d2", id="empty"
    ),
    pytest.param(
        frozenset(),
        "8ee78b1f5b21f39394380dd6202aeaeca24a888d94a928a4aea102c2ece016b7",
        id="empty frozen",
    ),
]


@pytest.mark.parametrize(("members", "expected"), PINNED)
def test_a_set_has_the_version_it_had_at_07bfeb32(members, expected):
    state = {"b": {"type": "book", "note": members}}
    assert state_version("s", state) == expected


@pytest.mark.parametrize("keyed", [False, True])
def test_a_long_part_held_in_two_places_is_written_as_the_whole_sha256_of_its_text(keyed):
    part = list(range(2000))
    state = {"a": part, "b": part}
    if keyed:
        state[(1,)] = (
            0  # a state with a key of no text is written by its pairs: the part is inside their texts
        )
    digest = hashlib.sha256(json.dumps(part).encode()).hexdigest()
    text = version_text(["s", state])
    assert [m for m in re.findall(r"<shared>\W+([0-9a-f]+)", text)] == [digest, digest]
    assert len(digest) == 64
