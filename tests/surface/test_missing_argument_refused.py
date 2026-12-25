"""A parameter an action's operation needs, left out of the request, is a named refusal, not `surface:raised`.

The operations of an entry read what they need from the request's `params` (`params["candidates"]`). The
catalogue declares `params` as one optional object, so the call cannot know beforehand which members an action
needs; an operation that reads a member the request left out raised a `KeyError`, and the call answered a
client's omission as `surface:raised` (the pairing's code raised). The omission is the client's: the answer is
`surface:bad-arguments`, naming the operation and the missing member of `params`, in the four parts of the
other bad-arguments refusals.

Each case runs through the service as the MCP adapter serves it (the SDK's client over the service's server).
One case per action and member found to raise on its omission, over the three installed entries (`crates` is the
tests' own synthetic pairing), in each mode that reaches the operation.
"""

from __future__ import annotations

import pytest
from byoo_surface.layer.refusals import BAD_ARGUMENTS, RAISED
from byoo_surface.mcp.server import Service
from entries_kit import crate
from surface_kit import ANA, started
from test_mcp_paths import DESK, FOB, INGEST, as_claim, mcp

RECORD = INGEST["candidates"][DESK]

# (kind, action, the modes whose run reaches the operation, a complete `params`)
ACTIONS = [
    ("crates", "pack", ("trial", "land"), {"name": "c3", "crate": crate()}),
    ("crates", "unpack", ("land",), {"record": "c1"}),
    ("crates", "load_all", ("trial",), {"crates": {}}),
    ("scat", "stub", ("land",), {"name": "concerns/c2.md", "type": "concern"}),
    ("scat", "record_edge", ("land",), {"record": "narratives/n1.md", "node": "c1"}),
    ("ant", "ingest", ("trial",), INGEST),
    ("ant", "upload", ("land",), {"name": DESK, "record": RECORD}),
    ("ant", "create_record", ("land",), {"name": DESK, "record": RECORD}),
    ("ant", "edit_record", ("land",), {"name": FOB, "fields": {"label": ["A brass fob"]}}),
    ("ant", "remove_record", ("land",), {"name": FOB}),
]
OMISSIONS = [
    (kind, action, mode, good, key)
    for kind, action, modes, good in ACTIONS
    for mode in modes
    for key in good
    if not (action in ("ingest",) and key != "candidates")  # the others of an ingest are not read
]
NONE_AT_ALL = [
    (kind, action, mode, good) for kind, action, modes, good in ACTIONS for mode in modes
]

ATTACHMENTS = {"ant": {"ingest": {"confirmation": "yes"}}}


def _answer(kind, action, mode, params):
    surface, instance = started(kind)
    arguments = {"mode": mode, **ATTACHMENTS.get(kind, {}).get(action, {})}
    if params is not None:
        arguments["params"] = params
    (got,) = mcp(Service(surface, instance, identity=as_claim(ANA)), [(f"act.{action}", arguments)])
    return got


def _named(got, action, key):
    four = {k: got.structured[k] for k in ("kind", "found", "where", "required")}
    assert got.is_error and four["kind"] == BAD_ARGUMENTS, four
    assert f"`{key}`" in four["found"], four
    assert f"`act.{action}`" in four["where"], four
    assert "params" in four["required"] and f"`{key}`" in four["required"], four


@pytest.mark.parametrize(
    ("kind", "action", "mode", "good", "key"),
    OMISSIONS,
    ids=[f"{k}-{a}-{m}-omit-{key}" for k, a, m, _g, key in OMISSIONS],
)
def test_a_parameter_left_out_is_named_in_a_bad_arguments_refusal(kind, action, mode, good, key):
    got = _answer(kind, action, mode, {k: v for k, v in good.items() if k != key})
    assert got.structured["kind"] != RAISED, got.structured
    _named(got, action, key)


@pytest.mark.parametrize(
    ("kind", "action", "mode", "good"),
    NONE_AT_ALL,
    ids=[f"{k}-{a}-{m}-no-params" for k, a, m, _g in NONE_AT_ALL],
)
@pytest.mark.parametrize("empty", [None, {}], ids=["absent", "empty"])
def test_no_params_at_all_names_the_first_parameter_the_action_reads(
    kind, action, mode, good, empty
):
    got = _answer(kind, action, mode, empty)
    assert got.structured["kind"] != RAISED, got.structured
    four = {k: got.structured[k] for k in ("kind", "found", "where", "required")}
    assert got.is_error and four["kind"] == BAD_ARGUMENTS, four
    assert any(f"`{key}`" in four["found"] for key in good), four
    assert f"`act.{action}`" in four["where"], four


def test_a_member_given_whose_value_is_not_found_is_not_a_missing_argument():
    """Not this refusal: `edit_record` of a name the state does not hold is the entry's own code on a present
    value (it still answers as the pairing's code raising, as before)."""
    got = _answer("ant", "edit_record", "land", {"name": DESK, "fields": {"label": ["x"]}})
    assert "required parameter missing" not in got.structured["found"], got.structured


def test_a_complete_request_is_not_refused_for_a_missing_parameter():
    for kind, action, modes, good in ACTIONS:
        for mode in modes:
            got = _answer(kind, action, mode, good)
            assert "required parameter missing" not in str(got.structured.get("found", "")), (
                kind,
                action,
                mode,
            )
