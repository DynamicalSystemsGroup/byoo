"""WP45-R5: a new vault made from the template starts in the `plan` stage, so its first server call and its first
command-line command are not refused for want of a stage, and the stage commands read and move it."""

import json
import sys
import tomllib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcp_server"))

from test_stage_common import call_one, is_stage_refusal

from scat_tools import cli
from scat_tools.mcp_server import stage

pytestmark = pytest.mark.stage_gate


@pytest.fixture
def vault(template, tmp_path):
    import shutil

    dest = tmp_path / "vault"
    shutil.copytree(template, dest, ignore=shutil.ignore_patterns(".git"))
    return dest


def test_the_template_ships_lifecycle_toml_at_plan(template):
    data = tomllib.loads((template / "lifecycle.toml").read_text(encoding="utf-8"))
    assert data["stage"] == "plan"
    assert stage.read_state(template).stage == "plan"


def test_the_first_server_call_is_not_refused_as_unknown(vault):
    doc = call_one(vault, "check")
    assert not is_stage_refusal(doc, "check") and doc["kind"] == "check"
    assert call_one(vault, "which_stage")["stage"] == "plan"


def test_the_first_cli_command_is_not_refused_as_unknown(vault, capsys):
    for argv in (["check"], ["status"], ["which-stage"]):
        assert cli.main([*argv, "--root", str(vault)]) == 0
    capsys.readouterr()
    assert cli.main(["which-stage", "--root", str(vault), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["stage"] == "plan"


def test_the_cli_holds_the_template_to_its_stage_and_moves_it(vault, capsys):
    assert cli.main(["check", "--root", str(vault)]) == 0
    assert cli.main(["merge", "a", "b", "--root", str(vault)]) == 1
    assert "not offered in the plan stage" in capsys.readouterr().out
    assert cli.main(["set-stage", "--to", "code", "--by", "Ada", "--root", str(vault)]) == 0
    assert stage.read_state(vault).stage == "code"
