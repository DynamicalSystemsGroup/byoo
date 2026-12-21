"""WP46-R5: each analysis view tool takes `claim_type` and `kind`, and filters only when they are given."""

import asyncio
import json

import pytest
from mcp.shared.memory import create_connected_server_and_client_session as connected
from mcputil import copy_vault

from scat_tools.mcp_server.server import build

TOOLS = {
    "fingerprint": {},
    "edge_table": {"type": "holds"},
    "layered": {},
    "trace": {"node": "self-checkout"},
    "evidence": {"node": "self-checkout"},
    "recurrence": {},
}


@pytest.fixture(scope="module")
def vault(tmp_path_factory):
    root = copy_vault(tmp_path_factory.mktemp("marks") / "vault")
    return root


def call(vault, name, args):
    async def go():
        async with connected(build(vault)._mcp_server) as s:
            return await s.call_tool(name, args)

    res = asyncio.run(go())
    assert not res.isError
    return json.loads(res.content[0].text)


@pytest.mark.parametrize("name", TOOLS)
def test_a_view_tool_filters_only_when_asked(vault, name):
    plain = call(vault, name, TOOLS[name])
    assert "filter" not in plain and "left_out" not in plain
    asked = call(
        vault, name, {**TOOLS[name], "claim_type": ["hypothetical"], "kind": ["architecture"]}
    )
    assert asked["filter"] == {"claim_type": ["hypothetical"], "kind": ["architecture"]}
    assert isinstance(asked["left_out"], list)


def test_the_filter_names_the_narratives_it_left_out(vault):
    asked = call(vault, "layered", {"claim_type": ["actual"]})
    assert asked["narratives"] == ["saturday-at-the-lending-desk"]
    assert asked["left_out"] == ["funders-meeting", "self-service-kiosk-pitch"]


def test_a_value_outside_the_set_is_refused(vault):
    refused = call(vault, "recurrence", {"claim_type": ["past"]})
    assert refused["ok"] is False
    assert "`past` is not a claim type" in refused["refused"][0]["why"]
