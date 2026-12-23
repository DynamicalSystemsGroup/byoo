"""A user can read, from the installed command, the seeds an entry offers and the members of `params` each
action reads.

`entries` and `attributes` show an entry's seed names (`start --seed NAME` takes one); `describe` shows, for each
action whose entry states it, the members of the request's `params`, each marked required or optional, with one
plain description. Every table is kept honest against the operation it describes: a request holding exactly the
required members succeeds on a valid state, and a request that leaves one out is refused. The rule is split by
how the operation reads the member: one it indexes (`params["x"]`) is refused as `surface:bad-arguments` naming
it (the refusal of an omitted member, `MissingParameter`/`MissingParam`); one it reads with `get` and that the
entry's own code then refuses without (SCAT's `stub` and its `type`: the table marks it required, being what the
user must give) is refused by that code in its own words, naming the member, and is not bad-arguments
(`GOT_BY_GET`).

Each check runs the `byoo-surface` console script as a subprocess in a fresh temporary directory with a folder
store, and only the settings a user gives (the installed entry, the instance, the actor, a binding file). No kit
of the tests is imported; the tables are read from the entries' own bundles to be compared with what the command
shows and with what the operations do.
"""

from __future__ import annotations

import functools
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from ant_entry import bundle as ant_bundle
from ant_entry import process as ant_process
from scat_tools import bundle as scat_bundle

BIN = Path(sys.executable).parent
INSTANCE = "visit"
FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
DESK = "https://w3id.org/ant/cases/hotel-keys/actant/desk"
NOTE = "https://w3id.org/ant/cases/hotel-keys/inscription/desk-note"
FUNDERS = "stakeholder/funders.md"
BAD_ARGUMENTS = "surface:bad-arguments"


def _record(label: str) -> dict:
    return {
        "type": "Actant",
        "fields": {"label": [label], "description": ["Where a guest leaves the key."]},
        "scope": {"case": "hotel-keys"},
    }


def _run(folder: Path, installed: str, *argv: str, actor: str = "ana"):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("BYOO_", "PYTHON"))}
    done = subprocess.run(
        [
            str(BIN / "byoo-surface"),
            "--installed",
            installed,
            "--instance",
            INSTANCE,
            "--bindings",
            str(folder / "bindings.json"),
            "--store",
            str(folder / "store"),
            "--actor",
            actor,
            "--json",
            *argv,
        ],
        cwd=folder,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return done.returncode, json.loads(done.stdout) if done.stdout.strip() else done.stderr


def _folder(root: Path, role: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    row = {"instance": INSTANCE, "subject": "ana", "actor": "ana", "role": role}
    (root / "bindings.json").write_text(json.dumps({"bindings": [row]}))
    return root


def _started(root: Path, installed: str, role: str, seed: str) -> Path:
    folder = _folder(root, role)
    status, got = _run(
        folder,
        installed,
        "start",
        "--entry",
        installed,
        "--seed",
        seed,
        "--justification",
        "first state",
    )
    assert status == 0, got
    return folder


@pytest.fixture(scope="module")
def ant(tmp_path_factory):
    return _started(tmp_path_factory.mktemp("ant"), "ant", "ethnographer", "hotel-keys")


@pytest.fixture(scope="module")
def scat(tmp_path_factory):
    return _started(tmp_path_factory.mktemp("scat"), "scat", "coder", "small")


@functools.cache
def _operations(folder: Path, installed: str) -> dict:
    status, got = _run(folder, installed, "describe", "--entry", installed)
    assert status == 0, got
    return {o["name"]: o for o in got["value"]["operations"]}


def _described(folder: Path, installed: str, action: str) -> str:
    (params,) = [
        p
        for p in _operations(folder, installed)[f"act.{action}"]["parameters"]
        if p["name"] == "params"
    ]
    return params["description"]


# ---- the seeds


@pytest.mark.parametrize(("installed", "seed"), [("ant", "hotel-keys"), ("scat", "small")])
def test_entries_shows_the_seed_names_start_takes(tmp_path, installed, seed):
    folder = _folder(tmp_path, "ethnographer")
    status, got = _run(folder, installed, "entries")
    assert status == 0, got
    (listed,) = [e for e in got["value"] if e["name"] == installed]
    assert listed["seeds"] == [seed]


@pytest.mark.parametrize(("installed", "seed"), [("ant", "hotel-keys"), ("scat", "small")])
def test_attributes_shows_the_same_seed_names(tmp_path, installed, seed):
    folder = _folder(tmp_path, "ethnographer")
    status, got = _run(folder, installed, "attributes", "--entry", installed)
    assert status == 0, got
    assert got["value"]["seeds"] == [seed]
    assert got["value"]["attributes"], "the attributes are shown as before"


def test_a_name_shown_is_a_seed_start_accepts(tmp_path):
    folder = _folder(tmp_path, "ethnographer")
    status, got = _run(
        folder, "ant", "start", "--entry", "ant", "--seed", "hotel-keys", "--justification", "x"
    )
    assert status == 0, got


# ---- the members of params, shown


@pytest.mark.parametrize(
    ("installed", "table"), [("ant", ant_bundle.PARAMS), ("scat", scat_bundle.PARAMS)]
)
def test_describe_shows_every_member_of_each_action_s_table(tmp_path, installed, table):
    folder = _folder(tmp_path, "ethnographer")
    for action, members in table.items():
        text = _described(folder, installed, action)
        for name, row in members.items():
            assert f"`{name}` ({'required' if row['required'] else 'optional'}): " in text, (
                action,
                name,
            )
            assert row["description"] in text


def test_describe_names_the_members_a_user_needs_for_ant(tmp_path):
    folder = _folder(tmp_path, "ethnographer")
    assert "`candidates` (required)" in _described(folder, "ant", "ingest")
    for action in ("create_record", "upload"):
        text = _described(folder, "ant", action)
        assert "`name` (required)" in text and "`record` (required)" in text
    text = _described(folder, "ant", "edit_record")
    assert "`name` (required)" in text and "`fields` (required)" in text
    assert "`name` (required)" in _described(folder, "ant", "remove_record")


def test_describe_names_the_members_a_user_needs_for_scat(tmp_path):
    folder = _folder(tmp_path, "coder")
    text = _described(folder, "scat", "stub")
    assert "`name` (required)" in text and "`type` (required)" in text
    text = _described(folder, "scat", "set_status")
    assert "`record` (required)" in text and "`to` (required)" in text


def test_an_action_the_entry_states_no_table_for_is_described_as_before(tmp_path):
    folder = _folder(tmp_path, "ethnographer")
    operations = _operations(folder, "ant")
    assert (
        _described(folder, "ant", "verify")
        == "the parameters handed to the action's operation, as given"
    )
    assert set(operations["act.verify"]) == set(operations["act.ingest"])


def test_the_table_names_the_members_of_the_waiver_rule(tmp_path):
    (rule,) = ant_process.TIERS.waiver_rules
    assert set(ant_bundle.PARAMS[rule.action]) == {rule.constraint, rule.record}
    assert all(row["required"] for row in ant_bundle.PARAMS[rule.action].values())


def test_every_table_names_an_action_the_entry_offers(tmp_path):
    for installed, table in (("ant", ant_bundle.PARAMS), ("scat", scat_bundle.PARAMS)):
        offered = _operations(_folder(tmp_path / installed, "ethnographer"), installed)
        assert {f"act.{a}" for a in table} <= set(offered)


# ---- each table kept honest against its operation

# (action, mode, attachments, a request with exactly the required members, the members it must name when left out)
ANT_ACTIONS = [
    ("ingest", "trial", ["--confirmation", "yes"], {"candidates": {DESK: _record("Front desk")}}),
    ("upload", "land", [], {"name": NOTE, "record": {**_record("A note"), "type": "Inscription"}}),
    ("create_record", "land", [], {"name": DESK, "record": _record("Front desk")}),
    ("edit_record", "land", [], {"name": FOB, "fields": {"label": ["A brass fob"]}}),
    ("remove_record", "land", [], {"name": DESK}),
]
GOT_BY_GET = {("stub", "type")}
"""The required members the operation reads with `get`: the entry's own code refuses the request without them."""
SCAT_ACTIONS = [
    ("stub", "land", [], {"name": "careful-record-keeping", "type": "concern"}),
    ("set_status", "land", ["--signature", "ana read it"], {"record": FUNDERS, "to": "draft"}),
]


def _act(folder, installed, action, mode, extra, params):
    return _run(
        folder, installed, "act", action, "--mode", mode, *extra, "--params", json.dumps(params)
    )


def _required(table, action):
    return [name for name, row in table[action].items() if row["required"]]


@pytest.mark.parametrize(
    ("action", "mode", "extra", "good"), ANT_ACTIONS, ids=[a[0] for a in ANT_ACTIONS]
)
def test_ant_a_request_leaving_out_a_required_member_is_refused_naming_it(
    ant, action, mode, extra, good
):
    assert sorted(good) == sorted(_required(ant_bundle.PARAMS, action))
    for key in good:
        status, got = _act(
            ant, "ant", action, mode, extra, {k: v for k, v in good.items() if k != key}
        )
        assert status != 0 and got["kind"] == BAD_ARGUMENTS, (action, key, got)
        assert f"`{key}`" in got["found"], (action, key, got)


@pytest.mark.parametrize(
    ("action", "mode", "extra", "good"), SCAT_ACTIONS, ids=[a[0] for a in SCAT_ACTIONS]
)
def test_scat_a_request_leaving_out_a_required_member_is_refused_naming_it(
    scat, action, mode, extra, good
):
    assert sorted(good) == sorted(_required(scat_bundle.PARAMS, action))
    for key in good:
        status, got = _act(
            scat, "scat", action, mode, extra, {k: v for k, v in good.items() if k != key}
        )
        assert status != 0, (action, key, got)
        if (action, key) in GOT_BY_GET:  # refused by SCAT's own code, naming the member
            assert got.get("kind") != BAD_ARGUMENTS, (action, key, got)
            assert key in json.dumps(got), (action, key, got)
        else:
            assert got["kind"] == BAD_ARGUMENTS, (action, key, got)
            assert f"`{key}`" in got["found"], (action, key, got)


def test_ant_requests_with_exactly_the_required_members_succeed(ant):
    for action, mode, extra, good in ANT_ACTIONS:
        status, got = _act(ant, "ant", action, mode, extra, good)
        assert status == 0 and got["outcome"] == "result", (action, got)


def test_scat_requests_with_exactly_the_required_members_succeed(scat):
    for action, mode, extra, good in SCAT_ACTIONS:
        status, got = _act(scat, "scat", action, mode, extra, good)
        assert status == 0 and got["outcome"] == "result", (action, got)


def test_scat_the_description_says_a_stub_without_a_type_is_refused(scat):
    assert "refuses a stub with none" in _described(scat, "scat", "stub")
