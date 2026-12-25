"""R-5 and R-18 on the command line's remote path: the command line as a client of a hosted service, for real.

The command line in remote mode (`--service URL`) reaches the hosted service through its default connection
(`cli.remote.connect`, the MCP adapter's blocking client `sdk.client`), signed in with the bearer token from
`BYOO_SURFACE_TOKEN`: here the marked token of a test identity (the agent bound as a test identity on the
instance), so the trajectory records the act as synthetic. It is the same path over the SDK's in-process
streams (`sdk.memory_remote`). Each command's outcome equals the layer's library call on a twin surface under
the same identity; the remote path never opens the store (the store opener is never called and no store
setting is given), and no hosted test here reads the store through the file system.
"""

from __future__ import annotations

import io
import json

from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.mcp import sdk
from byoo_surface.mcp.identity import TOKEN_VARIABLE
from byoo_surface.mcp.server import Service
from byoo_surface.mcp.tools import result
from byoo_surface.stores.git import GitStore
from surface_kit import ANA, BOT_MARKED, started
from test_hosted_git import hosted

FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
EDIT = {"name": FOB, "fields": {"label": ["A brass fob"]}}


def remote_cli(url: str, *argv: str, connect=None) -> tuple[int, dict]:
    out = io.StringIO()

    def never(root):
        raise AssertionError(f"the remote path opened a store at {root}")

    status = cli_main.main(
        ["--service", url, *argv, "--json"],
        environ={},
        open_store=never,
        connect=connect,
        out=out,
    )
    return status, json.loads(out.getvalue())


def test_R5_hosted_the_command_line_s_remote_mode_lands_through_the_mcp_client(
    tmp_path, monkeypatch
):
    monkeypatch.setenv(TOKEN_VARIABLE, "t-bot-marked")
    store = GitStore(tmp_path / "service")
    twin, instance = started("ant", "ant-remote", test=True)
    with hosted("ant", store, "ant-remote", test=True) as url:
        monkeypatch.setenv(TOKEN_VARIABLE, "t-ana")
        status, begun = remote_cli(
            url, "start", "--entry", "ant", "--justification", "the first state",
            "--seed", "hotel-keys",
        )  # fmt: skip
        assert status == cli_main.EXIT_RESULT, begun
        monkeypatch.setenv(TOKEN_VARIABLE, "t-bot-marked")
        status, who = remote_cli(url, "whoami")
        assert status == cli_main.EXIT_RESULT and who["value"]["test"] is True, who
        status, got = remote_cli(
            url, "act", "edit_record", "--mode", "land", "--params", json.dumps(EDIT)
        )
        assert status == cli_main.EXIT_RESULT, got
        status, state = remote_cli(url, "state")
        _status_t, trajectory = remote_cli(url, "trajectory")
    lib = ops.act(twin.session(BOT_MARKED, instance), "edit_record", "land", params=EDIT)
    expected = result(lib).structured
    for doc in (got, expected):
        doc["value"].pop("version")  # the service's store and the twin's give other version ids
    assert got == expected
    assert state["value"]["records"][FOB]["fields"]["label"] == ["A brass fob"]
    assert trajectory["value"]["entries"][-1]["actor"] == "synthetic:Bot"
    assert ops.state(twin.session(ANA, instance)).records == state["value"]["records"]


def test_R5_the_command_line_s_remote_mode_over_the_in_process_remote():
    served, instance = started("ant", "ant-memory", test=True)
    twin, _ = started("ant", "ant-memory", test=True)
    service = Service(served, instance, identity=lambda _bearer: BOT_MARKED)
    status, got = remote_cli(
        "memory://ant-memory",
        "act", "edit_record", "--mode", "land", "--params", json.dumps(EDIT),
        connect=lambda url: sdk.memory_remote(service.server()),
    )  # fmt: skip
    assert status == cli_main.EXIT_RESULT, got
    lib = ops.act(twin.session(BOT_MARKED, instance), "edit_record", "land", params=EDIT)
    assert got == result(lib).structured  # both memory stores: equal state, equal version
    status, refused = remote_cli(
        "memory://ant-memory",
        "act", "remove_record", "--mode", "land", "--params", json.dumps({"name": FOB}),
        connect=lambda url: sdk.memory_remote(service.server()),
    )  # fmt: skip
    expected = result(
        ops.act(twin.session(BOT_MARKED, instance), "remove_record", "land", params={"name": FOB})
    )
    assert status == cli_main.EXIT_REFUSED and refused == expected.structured
