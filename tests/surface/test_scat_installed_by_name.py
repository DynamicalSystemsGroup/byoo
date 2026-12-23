"""SCAT is an installable bundle, found by name and operated through the installed command.

A user gives `--installed scat` (the name the distribution declares in the entry-point group
`byoo_surface.entries`) or `--installed scat_tools.bundle:BUNDLE`, and the command lists SCAT accepted, states
its attributes (the heavy kind: people decide, a signature is carried, the top status is guarded), starts an
instance from the seed, and lands a SCAT action through the step. Every check runs the command as a subprocess in
a fresh temporary directory with only the settings a user gives; the one-process cases that need a store
that outlives a command hold it in memory, since the command's own folder store is another unit's. No kit of
the tests is imported.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from importlib import metadata

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.layer.memory import MemoryStore
from scat_tools.bundle import BUNDLE

from byoo.step import TrialCopy

BY_NAME = "scat"
BY_REFERENCE = "scat_tools.bundle:BUNDLE"
INSTANCE = "pages"
FUNDERS = "stakeholder/funders.md"
QUICK = "concern/quick-checkout.md"


@pytest.fixture
def folder(tmp_path):
    """A fresh folder holding the operator's binding file: a coder (a person who may set `done`) and an
    organiser (a person who may not)."""
    rows = [
        {"instance": INSTANCE, "subject": "ana", "actor": "ana", "role": "coder"},
        {"instance": INSTANCE, "subject": "bo", "actor": "bo", "role": "organiser"},
    ]
    (tmp_path / "bindings.json").write_text(json.dumps({"bindings": rows}))
    return tmp_path


def command(folder, installed, *argv, actor="ana"):
    return [
        sys.executable,
        "-m",
        "byoo_surface.cli",
        "--installed",
        installed,
        "--instance",
        INSTANCE,
        "--bindings",
        str(folder / "bindings.json"),
        "--actor",
        actor,
        "--json",
        *argv,
    ]


def run(folder, installed, *argv, actor="ana"):
    """The installed command as a subprocess in `folder`, with a clean environment: (exit status, printed JSON)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("BYOO_", "PYTHON"))}
    done = subprocess.run(
        command(folder, installed, *argv, actor=actor),
        cwd=folder,
        check=False,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return done.returncode, json.loads(done.stdout) if done.stdout.strip() else done.stderr


# ---- found by name, and by reference ------------------------------------------------------------------


def test_the_distribution_declares_scat_in_the_entry_point_group():
    found = {e.name: e.value for e in metadata.entry_points(group="byoo_surface.entries")}
    assert found.get(BY_NAME) == BY_REFERENCE
    module, _, attribute = found[BY_NAME].partition(":")
    from importlib import import_module

    assert getattr(import_module(module), attribute).name == "scat"


@pytest.mark.parametrize("installed", [BY_NAME, BY_REFERENCE])
def test_the_installed_command_lists_scat_accepted(folder, installed):
    status, got = run(folder, installed, "entries")
    assert status == 0, got
    rows = got["value"]
    rows = rows["entries"] if isinstance(rows, dict) else rows
    (scat,) = [r for r in rows if r["name"] == "scat"]
    assert scat["accepted"] is True and scat["problems"] == []
    assert {"process", "domain"} <= set(scat["versions"])


@pytest.mark.parametrize("installed", [BY_NAME, BY_REFERENCE])
def test_the_installed_command_states_the_heavy_attributes(folder, installed):
    status, got = run(folder, installed, "attributes", "--entry", "scat")
    assert status == 0, got
    stated = got["value"]["attributes"]
    assert len(stated) == 4
    who, carried, deep, signed = stated.values()
    assert "coder" in who["answer"] and "organiser" in who["answer"]  # people decide
    assert "never sets a page to done" in who["answer"]  # the assistant does not
    assert (
        "signature" in carried["answer"] and "done check" in carried["answer"]
    )  # carried and guarded
    assert "no finding can be waived" in deep["answer"]  # the review is not waivable
    assert "signature" in signed["answer"]
    assert ["role", "coder"] in [list(c) for c in who["cites"]]


def test_the_command_describes_scat_s_actions(folder):
    status, got = run(folder, BY_REFERENCE, "describe", "--entry", "scat")
    assert status == 0, got
    names = {o["name"] for o in got["value"]["operations"]}
    assert {"act.stub", "act.set_status"} <= names


def test_importing_the_bundle_needs_no_extra_and_no_surface():
    code = (
        "import sys, scat_tools.bundle; "
        "bad = [m for m in ('matplotlib', 'mcp', 'uvicorn', 'byoo_surface') if m in sys.modules]; "
        "assert not bad, bad"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], check=False, capture_output=True, text=True, timeout=60
    )
    assert done.returncode == 0, done.stderr


# ---- start from the seed, and land through the step ---------------------------------------------------


@pytest.fixture
def started(folder):
    """The command, in this process, over a store that keeps the instance between its commands."""
    store = MemoryStore()

    def go(*argv, actor="ana"):
        out = io.StringIO()
        head = ["--installed", BY_REFERENCE, "--instance", INSTANCE, "--actor", actor]
        head += ["--bindings", str(folder / "bindings.json"), "--store", "kept", "--json"]
        head += ["--export", str(folder / "products")]  # not a folder beside the working directory
        status = cli_main.main([*head, *argv], environ={}, open_store=lambda root: store, out=out)
        return status, json.loads(out.getvalue())

    status, got = go(
        "start", "--entry", "scat", "--justification", "the first state", "--seed", "small"
    )
    assert status == 0, got
    return go


def records(go):
    return go("state")[1]["value"]["records"]


def test_start_makes_the_instance_from_the_public_seed(started):
    state = records(started)
    assert sorted(state) == [QUICK, FUNDERS]
    assert state[FUNDERS]["status"] == "stub" and state[QUICK]["status"] == "done"
    _, found = started("findings")
    assert [f["finding"]["tier"] for f in found["value"]["findings"]] == []


def test_a_status_change_lands_with_its_signature_and_changes_the_state(started):
    params = json.dumps({"record": FUNDERS, "to": "draft"})
    status, got = started("act", "set_status", "--mode", "land", "--params", params)
    assert status == 3 and got["cause"] == "attachment-missing" and got["detail"] == "signature"
    assert records(started)[FUNDERS]["status"] == "stub"  # nothing landed
    status, got = started(
        "act", "set_status", "--mode", "land", "--params", params, "--signature", "ana read it"
    )
    assert status == 0, got
    landing = got["value"]["landing"]
    assert landing["touched"] == [FUNDERS] and landing["entry"]["decider"] == "enforced"
    (signed,) = landing["process_records"]
    assert signed["name"] == "signature" and signed["attests"] is True and signed["actor"] == "ana"
    assert records(started)[FUNDERS]["status"] == "draft"
    assert [e["action"] for e in started("trajectory")[1]["value"]["entries"]][-1] == "set_status"


def test_the_heavy_process_gates_who_may_leave_done(started):
    params = json.dumps({"record": QUICK, "to": "draft"})
    status, got = started(
        "act", "set_status", "--mode", "land", "--params", params, "--signature", "bo", actor="bo"
    )
    assert status == 3 and got["kind"] == "decider-not-allowed"  # an organiser may not
    assert records(started)[QUICK]["status"] == "done"
    status, got = started(
        "act", "set_status", "--mode", "land", "--params", params, "--signature", "ana"
    )
    assert status == 0, got
    assert records(started)[QUICK]["status"] == "draft"


def test_the_done_check_guards_the_top_status(started):
    params = json.dumps({"record": FUNDERS, "to": "done"})  # a stub with no description
    status, got = started(
        "act", "set_status", "--mode", "land", "--params", params, "--signature", "ana"
    )
    assert status == 3, got
    assert records(started)[FUNDERS]["status"] == "stub"


def test_a_stub_lands_as_a_page_of_its_type(started):
    params = json.dumps({"name": "careful-record-keeping", "type": "concern"})
    status, got = started("act", "stub", "--mode", "land", "--params", params)
    assert status == 0, got
    made = records(started)["concern/careful-record-keeping.md"]
    assert made == {"type": "concern", "status": "stub", "title": "Careful record keeping"}
    again = started("act", "stub", "--mode", "land", "--params", params)[1]
    assert again["outcome"] == "result"  # SCAT's stub of a page that is there writes nothing
    assert sorted(records(started)) == sorted([QUICK, FUNDERS, "concern/careful-record-keeping.md"])


# ---- what is offered runs ---------------------------------------------------------------------------------


def test_every_action_describe_offers_runs_or_refuses_by_name(started):
    offered = [
        o["name"].removeprefix("act.")
        for o in started("describe", "--entry", "scat")[1]["value"]["operations"]
        if o["name"].startswith("act.")
    ]
    for banned in ("record_edge", "record_statement", "merge", "rename", "link_page", "index"):
        assert banned not in offered  # an action whose effect is on a page body is not offered
    assert {"stub", "set_status"} <= set(offered)
    for action in offered:
        status, got = started("act", action, "--mode", "land", "--params", "{}")
        assert status in (0, 3, 4), (action, got)
        assert "no operation is given" not in json.dumps(got), (action, got)


# ---- names a file system takes for one file ---------------------------------------------------------------

FIRST = {"type": "concern", "status": "stub", "title": "A"}
OTHER = {"type": "stakeholder", "status": "stub", "title": "S"}


@pytest.mark.parametrize(
    ("one", "two"),
    [("concern/a.md", "concern/A.md"), ("concern/\u00e9.md", "concern/e\u0301.md")],
    ids=["case", "NFC-NFD"],
)
def test_two_names_one_file_are_refused_and_the_state_is_unchanged(one, two):
    copy = TrialCopy("code", {one: dict(FIRST), two: dict(FIRST), "stakeholder/s.md": dict(OTHER)})
    kept = {n: dict(r) for n, r in copy.records.items()}
    with pytest.raises(ValueError, match="one file to a file system"):
        BUNDLE.operations["stub"](copy, {"name": "zz", "type": "concern"})
    assert copy.records == kept  # no record vanished
    with pytest.raises(ValueError, match="one file to a file system"):
        list(BUNDLE.judge.findings_of(copy))


@pytest.mark.parametrize("name", ["scat.toml", ".byoo/x.md", "../x.md", "/x.md", "concern/x.txt"])
def test_a_name_that_is_no_page_place_is_refused(name):
    copy = TrialCopy("code", {name: dict(FIRST)})
    with pytest.raises(ValueError, match="not a page place"):
        BUNDLE.operations["stub"](copy, {"name": "zz", "type": "concern"})
    assert list(copy.records) == [name]


def test_two_names_that_do_not_collide_still_land():
    copy = TrialCopy("code", {"concern/a.md": dict(FIRST), "concern/b.md": dict(FIRST)})
    BUNDLE.operations["stub"](copy, {"name": "zz", "type": "concern"})
    assert sorted(copy.records) == ["concern/a.md", "concern/b.md", "concern/zz.md"]
