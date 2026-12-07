"""WP45-R6: the command line holds the stage as the MCP server does, and can read and set it.

With a `lifecycle.toml` the CLI refuses a command the stage does not offer, with the server's refusal and no write;
with none it refuses all but the stage commands. `check`, `status`, `guide`, `which-stage` and `set-stage` are not
refused for the stage. `set-stage` follows the listed moves and refuses the rest. The Python API is not gated.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent / "mcp_server"))

from mcputil import copy_vault, snapshot

import scat_tools
from scat_tools import cli, guides
from scat_tools.mcp_server import stage

INST = guides.instance()
STAGES = list(INST["stages"])
# One valid command line for each lifecycle tool that the CLI runs, keyed by the tool's name.
COMMANDS: dict[str, list[str]] = {
    "check": ["check"],
    "status": ["status"],
    "set_status": ["set-status", "funders", "draft"],
    "index": ["index"],
    "stub": ["stub", "fresh-stakeholder", "--type", "stakeholder"],
    "stub_links": ["stub-links"],
    "record_edge": [
        "record-edge",
        "holds",
        "funders",
        "quick-checkout",
        "--told-by",
        "funders-meeting",
    ],
    "record_statement": [
        "record-statement",
        "funders-meeting",
        "funders",
        "holds",
        "quick-checkout",
    ],
    "remove_statement": ["remove-statement", "funders-meeting", "1"],
    "set_broader": ["set-broader", "funders", "--under", "borrowers"],
    "remove_edge": ["remove-edge", "funders", "quick-checkout"],
    "merge": ["merge", "funders", "borrowers", "--plan"],
    "rename": ["rename", "funders", "backers", "--plan"],
    "link_page": ["link-page", "funders-meeting", "funders"],
    "where_used": ["where-used", "funders"],
    "fingerprint": ["fingerprint"],
    "edge_table": ["edges", "holds"],
    "layered": ["layered"],
    "trace": ["trace", "borrowers"],
    "evidence": ["evidence", "borrowers"],
    "review": ["review"],
    "recurrence": ["recurrence"],
    "attribution": ["attribution"],
    "export_edges": ["export-edges", "--out", "tables"],
}
SAMPLE_TOOLS = sorted(COMMANDS)
# The reading tools are the chat's: the command line has no command for them.
CHAT_ONLY = {
    "overview",
    "find",
    "item",
    "narrative",
    "statements",
    "plot",
    "follow",
    "report_section",
}


def refusal_for(argv: list[str], root: Path):
    """The stage refusal the CLI gives `argv` (None: not refused for the stage)."""
    args = cli._parser().parse_args([*argv, "--root", str(root)])
    return cli.stage_refusal(args)


def run(capsys, argv: list[str], root: Path, *flags: str):
    code = cli.main([*argv, "--root", str(root), *flags])
    return code, capsys.readouterr().out


def test_the_samples_cover_every_tool_the_cli_runs():
    offered = {t for s in INST["stages"].values() for t in s["tools"]}
    assert offered - CHAT_ONLY == set(COMMANDS)
    assert not CHAT_ONLY & set(cli._parser()._subparsers._group_actions[0].choices)


@pytest.mark.parametrize("stage_name", STAGES)
def test_a_command_is_refused_exactly_where_the_server_refuses_its_tool(tmp_path, stage_name):
    root = copy_vault(tmp_path / "v", stage=stage_name)
    for tool, argv in COMMANDS.items():
        refusal = refusal_for(argv, root)
        offered = tool in INST["stages"][stage_name]["tools"]
        assert (refusal is None) == offered, (stage_name, tool)
        if refusal is not None:
            assert refusal.to_dict() == stage.check_call(root, tool), (stage_name, tool)


@pytest.mark.parametrize("stage_name", STAGES)
def test_a_refused_command_writes_nothing_and_names_the_stages_that_offer_it(
    tmp_path, capsys, stage_name
):
    root = copy_vault(tmp_path / "v", stage=stage_name)
    for tool, argv in COMMANDS.items():
        if tool in INST["stages"][stage_name]["tools"]:
            continue
        before = snapshot(root)
        code, out = run(capsys, argv, root, "--json")
        doc = json.loads(out)
        assert code == 1 and doc["ok"] is False, (stage_name, tool)
        assert doc == stage.check_call(root, tool), (stage_name, tool)
        why, fix = doc["refused"][0]["why"], json.dumps(doc["refused"][0]["fix"])
        assert f"not offered in the {stage_name} stage" in why
        offered = [n for n, s in INST["stages"].items() if tool in s["tools"]]
        assert f"offered in: {', '.join(offered)}" in fix
        assert "scat set-stage" in fix
        assert snapshot(root) == before, (stage_name, tool)


def test_the_refusal_is_the_same_text_on_the_cli_and_the_server(tmp_path, capsys):
    root = copy_vault(tmp_path / "v", stage="analyse")
    code, out = run(capsys, ["merge", "funders", "borrowers"], root)
    assert code == 1
    assert str(refusal_for(["merge", "a", "b"], root)) == out.rstrip("\n")
    assert "`merge` is not offered in the analyse stage" in out


def test_a_command_in_synthesise_that_code_offers_is_refused_and_the_reverse(tmp_path):
    root = copy_vault(tmp_path / "v", stage="synthesise")
    assert refusal_for(COMMANDS["record_edge"], root) is not None
    assert refusal_for(COMMANDS["merge"], root) is None
    root = copy_vault(tmp_path / "w", stage="code")
    assert refusal_for(COMMANDS["merge"], root) is not None
    assert refusal_for(COMMANDS["record_edge"], root) is None


@pytest.mark.parametrize(
    "argv",
    [
        ["check"],
        ["status"],
        ["merge", "a", "b"],
        ["set-status", "funders", "draft"],
        ["fingerprint"],
        ["draw", "trace", "borrowers", "--out", "x.png"],
    ],
)
def test_with_no_lifecycle_file_every_command_but_the_stage_commands_is_refused(
    tmp_path, capsys, argv
):
    root = copy_vault(tmp_path / "v", stage=None)
    before = snapshot(root)
    code, out = run(capsys, argv, root, "--json")
    doc = json.loads(out)
    assert code == 1 and doc["ok"] is False
    assert "the project's stage is not recorded" in doc["refused"][0]["why"]
    fix = json.dumps(doc["refused"][0]["fix"])
    assert "scat set-stage --to <stage> --by <name>" in fix
    for name in STAGES:
        assert f"  {name}: " in fix
    assert snapshot(root) == before


@pytest.mark.parametrize(
    "argv",
    [["guide"], ["guide", "synthesise"], ["which-stage"], ["set-stage", "--to", "code"]],
)
def test_the_stage_commands_and_guide_run_with_no_lifecycle_file(tmp_path, capsys, argv):
    root = copy_vault(tmp_path / "v", stage=None)
    code, out = run(capsys, argv, root, "--json")
    doc = json.loads(out)
    assert doc["kind"] != "operation" or "the project's stage is not recorded" not in json.dumps(
        doc
    )
    if argv[0] == "which-stage":
        assert code == 0 and doc["stage"] == "unknown" and len(doc["stages"]) == 7


def test_a_malformed_lifecycle_file_is_unknown_and_says_why(tmp_path, capsys):
    root = copy_vault(tmp_path / "v", stage=None)
    (root / "lifecycle.toml").write_text('stage = "launch"\n', encoding="utf-8")
    code, out = run(capsys, ["check"], root, "--json")
    assert code == 1
    assert "names the stage 'launch'" in json.loads(out)["refused"][0]["why"]


@pytest.mark.parametrize("name", ["check", "status", "guide", "which-stage", "set-stage"])
def test_these_commands_are_not_refused_for_the_stage_in_any_stage(tmp_path, name):
    argv = {
        "check": ["check"],
        "status": ["status"],
        "guide": ["guide"],
        "which-stage": ["which-stage"],
        "set-stage": ["set-stage", "--to", "code"],
    }[name]
    for stage_name in STAGES:
        root = copy_vault(tmp_path / f"v-{stage_name}", stage=stage_name)
        assert refusal_for(argv, root) is None, (name, stage_name)


def test_migrate_stakeholder_is_not_gated_so_an_old_vault_can_move_before_it_has_a_stage(
    tmp_path,
):
    root = copy_vault(tmp_path / "v", stage=None)
    assert refusal_for(["migrate-stakeholder"], root) is None


def test_which_stage_says_the_stage_who_set_it_and_the_exits(tmp_path, capsys):
    root = copy_vault(tmp_path / "v", stage="synthesise")
    code, out = run(capsys, ["which-stage"], root)
    assert code == 0
    assert out.startswith("Stage: synthesise. ")
    assert "Set by the test." in out
    for t in (x for x in INST["transitions"] if x["from"] == "synthesise"):
        assert f"Exit {t['id']} to {t['to']} ({t['decides']} decides)" in out
    code, out = run(capsys, ["which-stage"], root, "--json")
    doc = json.loads(out)
    assert doc["stage"] == "synthesise" and doc["tools"] == INST["stages"]["synthesise"]["tools"]
    assert doc == stage.which_stage_doc(root)


MOVES = [t for t in INST["transitions"] if t["dir"] != "start"]


@pytest.mark.parametrize("t", MOVES, ids=[f"{t['id']} {t['from']}-{t['to']}" for t in MOVES])
def test_every_listed_move_is_made_and_signed(tmp_path, capsys, t):
    root = copy_vault(tmp_path / "v", stage=t["from"])
    code, out = run(capsys, ["set-stage", "--to", t["to"], "--by", "Ada Lovelace"], root)
    assert code == 0, out
    assert f"Moved from {t['from']} to {t['to']} ({t['id']}, {t['decides']} decides)" in out
    state = stage.read_state(root)
    assert (state.stage, state.set_by) == (t["to"], "Ada Lovelace")
    assert scat_tools.which_stage(root=root).to_dict()["stage"] == t["to"]


def test_a_move_from_no_stage_names_any_stage(tmp_path, capsys):
    for name in STAGES:
        root = copy_vault(tmp_path / f"v-{name}", stage=None)
        code, _ = run(capsys, ["set-stage", "--to", name, "--by", "Ada"], root)
        assert code == 0 and stage.read_state(root).stage == name


def listed(frm: str) -> set[str]:
    return {t["to"] for t in INST["transitions"] if t["from"] == frm}


@pytest.mark.parametrize("frm", STAGES)
def test_an_unlisted_move_is_refused_with_the_exits_and_writes_nothing(tmp_path, capsys, frm):
    unlisted = [s for s in STAGES if s != frm and s not in listed(frm)]
    assert unlisted or frm == "report"
    for to in unlisted:
        root = copy_vault(tmp_path / f"v-{to}", stage=frm)
        before = snapshot(root)
        code, out = run(capsys, ["set-stage", "--to", to, "--by", "Ada"], root, "--json")
        doc = json.loads(out)
        assert code == 1 and doc["ok"] is False, (frm, to)
        assert f"no transition from {frm} to {to} is listed" in doc["refused"][0]["why"]
        assert snapshot(root) == before


def test_code_to_analyse_is_dropped(tmp_path, capsys):
    root = copy_vault(tmp_path / "v", stage="code")
    code, out = run(capsys, ["set-stage", "--to", "analyse", "--by", "Ada"], root)
    assert code == 1 and "no transition from code to analyse" in out
    assert stage.read_state(root).stage == "code"


@pytest.mark.parametrize("by", [[], ["--by", ""], ["--by", "   "]])
def test_a_move_without_a_name_is_refused_and_writes_nothing(tmp_path, capsys, by):
    root = copy_vault(tmp_path / "v", stage="code")
    before = snapshot(root)
    code, out = run(capsys, ["set-stage", "--to", "synthesise", *by], root, "--json")
    assert code == 1 and "`by` is needed" in json.loads(out)["refused"][0]["why"]
    assert snapshot(root) == before


def test_a_name_that_is_not_a_stage_and_the_stage_the_project_is_in_are_refused(tmp_path, capsys):
    root = copy_vault(tmp_path / "v", stage="code")
    code, out = run(capsys, ["set-stage", "--to", "launch", "--by", "Ada"], root)
    assert code == 1 and "'launch' is not a stage" in out
    code, out = run(capsys, ["set-stage", "--to", "code", "--by", "Ada"], root)
    assert code == 1 and "already in the code stage" in out


def test_a_detect_that_does_not_hold_is_reported_and_the_move_is_made(tmp_path, capsys):
    root = copy_vault(tmp_path / "v", stage="code")  # the example has a narrative that is not done
    code, out = run(capsys, ["set-stage", "--to", "synthesise", "--by", "Ada"], root)
    assert code == 0 and "does not hold now" in out
    assert stage.read_state(root).stage == "synthesise"


def test_the_python_api_is_not_gated(tmp_path):
    root = copy_vault(tmp_path / "v", stage="plan")
    assert scat_tools.merge("funders", "borrowers", plan=True, root=root).ok
    assert scat_tools.recurrence(root=root).ok
    assert refusal_for(COMMANDS["merge"], root) is not None
    result = scat_tools.set_stage("capture", "Ada", root=root)
    assert result.ok and scat_tools.which_stage(root=root).to_dict()["stage"] == "capture"
    assert not scat_tools.set_stage("report", "Ada", root=root).ok


def test_importing_the_cli_and_the_gate_needs_no_mcp_package(tmp_path):
    import subprocess

    code = (
        "import sys\n"
        "sys.modules['mcp'] = None\n"
        "from scat_tools import cli\n"
        "from scat_tools.mcp_server import stage\n"
        "print(stage.read_state(sys.argv[1]).stage)\n"
    )
    root = copy_vault(tmp_path / "v", stage="code")
    done = subprocess.run(
        [sys.executable, "-c", code, str(root)], capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "code"
