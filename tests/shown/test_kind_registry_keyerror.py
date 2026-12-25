"""The KeyError of a kind registry carries the name as a bounded, escaped line; a plain name is carried as it is."""

import pytest

from byoo.bounded import NODES
from byoo.records import KINDS


def args0(call, *args):
    with pytest.raises(KeyError) as caught:
        call(*args)
    return caught.value.args[0]


@pytest.mark.parametrize(
    "name", ["Nope", "a b", "Ünïcode", "x" * 999, "x" * 1000, "kind-1", "Nope."]
)
def test_a_plain_name_is_carried_exactly_as_it_is(name):
    assert args0(KINDS.__getitem__, name) == name
    assert args0(KINDS.field_types, name) == name


@pytest.mark.parametrize(
    ("name", "shown"),
    [
        ("line\nbreak", "line\\nbreak"),
        ("a\x00b", "a\\x00b"),
        ("tab\there", "tab\\there"),
        ("r\u202el", "r\\u202el"),
    ],
)
def test_a_name_with_a_control_character_is_carried_escaped(name, shown):
    assert args0(KINDS.__getitem__, name) == shown
    assert args0(KINDS.field_types, name) == shown


def test_a_long_name_is_carried_as_its_first_characters_and_its_length():
    shown = args0(KINDS.__getitem__, "n" * 5000)
    assert shown.endswith("... (5000 characters)") and len(shown) < 1100
    assert len(args0(KINDS.field_types, "\x01" * NODES)) <= 4000
