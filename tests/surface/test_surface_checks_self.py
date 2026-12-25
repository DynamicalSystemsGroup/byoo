"""The checker of the bounded-text test and the registration of the surface's producers, tried on what they
must refuse: a check that finds nothing in a bad text, or lets a family be left out of the registry, is no check."""

from __future__ import annotations

import types

import pytest
import surface_layer  # noqa: F401 (puts tests/shown on the path)

# isort: split

from shown_hostile import HostileStr
from surface_checks import problems
from surface_producers import covered_by_next

from byoo.shown import TEXT_BOUND
from byoo.shown_registry import BOUND_BYTES


def _refusal(**fields):
    return types.SimpleNamespace(**{"found": "f", "where": "w", "required": "r", **fields})


def _result(text="ok", structured=None, is_error=True):
    return types.SimpleNamespace(text=text, structured=structured or {}, is_error=is_error)


BAD = {
    "a raw NUL in a field": _refusal(found="a\x00"),
    "a line separator": _refusal(where="a\u2028b"),
    "a lone surrogate": _refusal(required="\ud800"),
    "a text over the bound": _refusal(found="x" * (TEXT_BOUND + 1)),
    "a text that is a str subclass": _refusal(found=HostileStr("x")),
    "a detail over 64 KiB": _refusal(detail={"k": "x" * (BOUND_BYTES["refusal"] + 1)}),
    "an exception with a raw escape": ValueError("a\x1b[31m"),
    "an exception over 32000 bytes": ValueError("x" * 32_001),
    "an exception message over the text bound": ValueError("x" * (TEXT_BOUND + 1)),
    "an exception message of wide characters over the text bound": ValueError(
        "\u00e9" * (TEXT_BOUND + 1)
    ),
    "a bare text with a newline": "a\nb",
    "a result that cannot be UTF-8": _result("\ud800"),
    "an error reply over 64 KiB": _result("x" * (BOUND_BYTES["reply"] + 1)),
    "a refusal in a result's data": _result(structured={"a": [{"found": "a\x00", "where": "w"}]}),
}
GOOD = [
    _refusal(),
    ValueError("a plain message"),
    ValueError("x" * TEXT_BOUND),
    ValueError("\u00e9" * TEXT_BOUND),
    "a text",
    _result(),
    _result(is_error=False),
]


@pytest.mark.parametrize("label", BAD)
def test_the_checker_finds_what_is_wrong_with_a_bad_text(label):
    assert problems([BAD[label]]) != []


def test_the_checker_finds_nothing_in_good_texts():
    assert problems(GOOD) == []


def test_the_registration_refuses_to_leave_a_family_other_than_the_cli_and_the_service_to_the_next_unit():
    assert covered_by_next("mcp.sdk exception x: a\ncli.main refusal x: b") != set()
    with pytest.raises(ValueError):
        covered_by_next("layer.admission refusal layer-call-names: admit")
