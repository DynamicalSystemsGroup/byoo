"""WP24-R4: the MCP tool `review` returns the Python document, and the CLI, Python and the tool agree."""

import json
import shutil
from pathlib import Path

import pytest
from mcputil import call, put_stage, serve, snapshot

import scat_tools
from scat_tools.cli import main

G6 = Path(__file__).resolve().parents[2] / "research" / "node-pages" / "vault" / "disallowed"


@pytest.fixture(scope="module")
def served(tmp_path_factory):
    vault = tmp_path_factory.mktemp("g6") / "vault"
    shutil.copytree(G6, vault)
    put_stage(vault, "code")
    with serve(vault) as url:
        yield url, vault


def test_the_tool_returns_the_python_document(served):
    url, vault = served
    got = call(url, "review", {})
    assert got == scat_tools.review(root=vault).to_dict()
    assert got["operation"] == "review" and got["schema_version"] == 3
    assert (
        got["mode"] == "disallowed"
        and got["pairs"]
        and "reread" not in got
        and "proposals" not in got
    )


def test_the_cli_the_python_call_and_the_tool_give_one_document(served, capsys):
    url, vault = served
    assert main(["review", "--root", str(vault), "--json"]) == 0
    from_cli = json.loads(capsys.readouterr().out)
    assert from_cli == scat_tools.review(root=vault).to_dict() == call(url, "review", {})


def test_the_tool_writes_nothing(served):
    url, vault = served
    before = snapshot(vault)
    call(url, "review", {})
    assert snapshot(vault) == before


# ---- WP55-G2: the arguments of the tool are the Python and CLI ones ------------------------------------------


def test_the_tool_takes_node_type_and_node_and_gives_the_python_document(served, capsys):
    url, vault = served
    first = scat_tools.review(root=vault).to_dict()["pairs"][0]
    kind, name = first["type"], first["pages"][0]["name"]
    for args, flags in (
        ({"node_type": kind}, ["--node-type", kind]),
        ({"node": name}, ["--node", name]),
        ({"node_type": kind, "node": name}, ["--node-type", kind, "--node", name]),
    ):
        got = call(url, "review", args)
        assert got == scat_tools.review(root=vault, **args).to_dict()
        assert main(["review", "--root", str(vault), "--json", *flags]) == 0
        assert json.loads(capsys.readouterr().out) == got
    assert call(url, "review", {"node_type": kind})["node_type"] == kind
    assert call(url, "review", {}) == scat_tools.review(root=vault).to_dict()


def test_the_tool_refuses_an_unknown_type_or_node_as_the_other_paths_do(served):
    url, vault = served
    before = snapshot(vault)
    for args in ({"node_type": "team"}, {"node": "no-such-page"}):
        got = call(url, "review", args)
        assert got["ok"] is False
        assert got == scat_tools.review(root=vault, **args).to_dict()
    assert snapshot(vault) == before
