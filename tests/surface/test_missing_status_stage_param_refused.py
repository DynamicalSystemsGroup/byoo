"""A `record` or `to` left out of a status change, or a `to` left out of a stage move, is a named
`surface:bad-arguments` refusal, not `surface:raised`: the base's step raises for the omission, and the call
answers it as it answers an operation's omitted member (`test_missing_argument_refused`).

Each case runs through the service as the MCP adapter serves it, over the tests' in-memory entries, in both
modes.
"""

from __future__ import annotations

import pytest
from byoo_surface.layer.refusals import BAD_ARGUMENTS, RAISED
from byoo_surface.mcp.server import Service
from surface_kit import ANA, started
from test_mcp_paths import as_claim, mcp

# (kind, action, attachments, a complete `params`)
ACTIONS = [
    ("crates", "seal", {}, {"record": "c1", "to": "shipped"}),
    ("crates", "move", {}, {"to": "nowhere-declared"}),
    ("scat", "set_status", {"signature": "Ana signs"}, {"record": "concerns/c1.md", "to": "draft"}),
]
OMISSIONS = [
    (kind, action, attach, mode, good, key)
    for kind, action, attach, good in ACTIONS
    for mode in ("trial", "land")
    for key in good
]
NONE_AT_ALL = [
    (kind, action, attach, mode, good)
    for kind, action, attach, good in ACTIONS
    for mode in ("trial", "land")
]


def _answer(kind, action, attach, mode, params):
    surface, instance = started(kind)
    arguments = {"mode": mode, **attach}
    if params is not None:
        arguments["params"] = params
    (got,) = mcp(Service(surface, instance, identity=as_claim(ANA)), [(f"act.{action}", arguments)])
    return got


def _four(got):
    return {k: got.structured[k] for k in ("kind", "found", "where", "required")}


@pytest.mark.parametrize(
    ("kind", "action", "attach", "mode", "good", "key"),
    OMISSIONS,
    ids=[f"{k}-{a}-{m}-omit-{key}" for k, a, _t, m, _g, key in OMISSIONS],
)
def test_a_record_or_to_left_out_is_named_in_a_bad_arguments_refusal(
    kind, action, attach, mode, good, key
):
    got = _answer(kind, action, attach, mode, {k: v for k, v in good.items() if k != key})
    four = _four(got)
    assert four["kind"] != RAISED, four
    assert got.is_error and four["kind"] == BAD_ARGUMENTS, four
    assert f"`{key}`" in four["found"], four
    assert f"`act.{action}`" in four["where"], four
    assert "params" in four["required"] and f"`{key}`" in four["required"], four


@pytest.mark.parametrize(
    ("kind", "action", "attach", "mode", "good"),
    NONE_AT_ALL,
    ids=[f"{k}-{a}-{m}-no-params" for k, a, _t, m, _g in NONE_AT_ALL],
)
@pytest.mark.parametrize("empty", [None, {}], ids=["absent", "empty"])
def test_no_params_at_all_names_the_first_parameter_missing(
    kind, action, attach, mode, good, empty
):
    four = _four(_answer(kind, action, attach, mode, empty))
    assert four["kind"] == BAD_ARGUMENTS, four
    assert any(f"`{key}`" in four["found"] for key in good), four
    assert f"`act.{action}`" in four["where"], four
