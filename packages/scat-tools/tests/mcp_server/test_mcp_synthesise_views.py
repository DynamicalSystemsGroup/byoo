"""WP55-G1, R1: at the synthesise stage the four views and their drawings run on the command line and through the
server, and no other stage's offering changed."""

import shutil
from pathlib import Path

import pytest
from mcputil import call, put_stage, serve, with_session

import scat_tools
from scat_tools import guides
from scat_tools.cli import main

EXAMPLES = Path(__file__).resolve().parents[2] / "contracts" / "examples"
NARRATIVE, NODE = "saturday-at-the-lending-desk", "self-checkout"
VIEWS = ("fingerprint", "edge_table", "layered", "trace")
# the command line's name for each view, and its arguments
CLI = {
    "fingerprint": ["fingerprint", NARRATIVE],
    "edge_table": ["edges", "holds"],
    "layered": ["layered"],
    "trace": ["trace", NODE],
}
MCP = {
    "fingerprint": {"narrative": NARRATIVE},
    "edge_table": {"type": "holds"},
    "layered": {},
    "trace": {"node": NODE},
}
STAGES = guides.instance()["stages"]
pytestmark = pytest.mark.stage_gate  # the command line holds the stage, as the server does


@pytest.fixture(scope="module")
def vault(tmp_path_factory):
    root = tmp_path_factory.mktemp("synthesise") / "vault"
    shutil.copytree(EXAMPLES, root)
    put_stage(root, "synthesise")
    return root


@pytest.fixture(scope="module")
def url(vault):
    with serve(vault) as u:
        yield u


def test_the_contract_offers_the_four_views_in_synthesise():
    assert set(VIEWS) <= set(STAGES["synthesise"]["tools"])
    outputs = {o["output"]: o for o in STAGES["synthesise"]["allowed_outputs"]}
    views = outputs["drawings and tables of the views"]
    assert views["produced_by"] == ", ".join(VIEWS) and views["review"]


def test_no_other_stage_gained_a_view():
    for stage in ("plan", "capture"):
        assert not set(VIEWS) & set(STAGES[stage]["tools"])
    for stage in ("code", "analyse", "report"):
        assert set(VIEWS) <= set(STAGES[stage]["tools"])


@pytest.mark.parametrize("view", VIEWS)
def test_the_command_line_runs_the_view_in_synthesise(view, vault, capsys):
    assert main([*CLI[view], "--root", str(vault)]) == 0
    out = capsys.readouterr().out
    assert out and "refused" not in out


@pytest.mark.parametrize("view", ("fingerprint", "layered", "trace"))
def test_the_command_line_draws_the_view_in_synthesise(view, vault, tmp_path, capsys):
    pytest.importorskip("matplotlib")
    target = tmp_path / f"{view}.png"
    argv = ["draw", *CLI[view], "--out", str(target), "--root", str(vault)]
    assert main(argv) == 0
    assert target.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    capsys.readouterr()


@pytest.mark.parametrize("view", VIEWS)
def test_the_server_runs_the_view_in_synthesise(view, vault, url):
    got = call(url, view, MCP[view])
    assert got["kind"] == "view" and got["ok"] is True
    assert got == getattr(scat_tools, view)(*[], root=vault, **MCP[view]).to_dict()


@pytest.mark.parametrize("view", ("fingerprint", "layered", "trace"))
def test_the_server_plots_the_view_in_synthesise(view, url):
    pytest.importorskip("matplotlib")

    async def go(s):
        res = await s.call_tool(view, {**MCP[view], "output": "plot"})
        assert not res.isError
        return res.content[0].type

    assert with_session(url, go) == "image"


def test_the_server_lists_synthesise_among_each_views_stages(url):
    async def go(s):
        return {t.name: t.description for t in (await s.list_tools()).tools}

    tools = with_session(url, go)
    for view in VIEWS:
        assert "synthesise" in tools[view].rsplit("Stages: ", 1)[1]


def test_a_plan_stage_vault_still_refuses_a_view(tmp_path, capsys):
    root = tmp_path / "plan"
    shutil.copytree(EXAMPLES, root)
    put_stage(root, "plan")
    assert main(["layered", "--root", str(root)]) == 1
    assert "stage" in capsys.readouterr().out
