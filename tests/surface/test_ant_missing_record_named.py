"""ANT's writing operations that index a record by a request's name refuse a name the state does not hold as a
bad argument that names the record in plain text, never as the interpreter's word (`KeyError: ...`) and never
as the operation's code failing (`surface:raised`).

Every check runs the installed `byoo-surface` console script as a subprocess in a fresh temporary directory, with
only the settings a user gives (`--store DIR`, `--installed ant`, the instance, `BYOO_ACTOR`, a binding file), on
the entry's own hotel-keys seed, and reads what the user sees. The refusal is a surface error of kind
`surface:bad-arguments` (exit status 4, the CLI's status for a surface error). No kit of the tests is imported.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from byoo.shown import NAME_SHOWN

BIN = Path(sys.executable).parent
INSTANCE = "visit"
MISSING = "no-such-record"
EXIT_ERROR = 4
BAD = "surface:bad-arguments"


def _environment() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("BYOO_", "PYTHON"))}
    env["BYOO_ACTOR"] = "ana"
    return env


@pytest.fixture
def user(tmp_path):
    """The installed command as a user runs it in a fresh folder: (exit status, printed JSON) of each command."""
    rows = [{"instance": INSTANCE, "subject": "ana", "actor": "ana", "role": "ethnographer"}]
    (tmp_path / "bindings.json").write_text(json.dumps({"bindings": rows}))

    def run(*argv):
        done = subprocess.run(
            [
                str(BIN / "byoo-surface"),
                "--installed",
                "ant",
                "--instance",
                INSTANCE,
                "--bindings",
                str(tmp_path / "bindings.json"),
                "--store",
                str(tmp_path / "store"),
                "--json",
                *argv,
            ],
            cwd=tmp_path,
            env=_environment(),
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        assert "Traceback" not in done.stderr, done.stderr
        return done.returncode, json.loads(done.stdout) if done.stdout.strip() else done.stderr

    status, got = run("start", "--entry", "ant", "--seed", "hotel-keys", "--justification", "visit")
    assert status == 0, got
    return run


def _act(user, operation, params):
    return user("act", operation, "--mode", "land", "--params", json.dumps(params))


def _records(user):
    return user("state")[1]["value"]["records"]


@pytest.mark.parametrize(
    ("operation", "params"),
    [
        ("remove_record", {"name": MISSING}),
        ("edit_record", {"name": MISSING, "fields": {"label": ["x"]}}),
    ],
)
def test_a_missing_record_is_refused_in_plain_text_naming_it(user, operation, params):
    before = _records(user)
    status, got = _act(user, operation, params)
    assert status == EXIT_ERROR, (status, got)
    assert got["outcome"] == "error" and got["kind"] == BAD, got
    assert got["found"] == f"no record `{MISSING}` in this state", got
    assert MISSING not in got["required"] and got["where"] == f"operation `act.{operation}`", got
    assert "KeyError" not in json.dumps(got), got
    assert _records(user) == before  # nothing landed


def test_a_long_name_is_shown_bounded_in_the_refusal(user):
    status, got = _act(user, "remove_record", {"name": "n" * 5000})
    assert status == EXIT_ERROR and got["kind"] == BAD, (status, got)
    found = got["found"]
    assert found.startswith("no record `n") and "KeyError" not in found, found
    cut = "... (5000 characters)"  # a name over NAME_SHOWN is shown as its first characters and its length
    assert found.endswith(f"{cut}` in this state"), found
    assert "n" * (NAME_SHOWN + 1) not in found, "the name is not shown whole"
    assert len(found) <= len("no record `") + NAME_SHOWN + len(cut) + len("` in this state")


def test_a_name_that_is_no_name_is_refused_in_plain_text_too(user):
    status, got = _act(user, "edit_record", {"name": ["a", "list"], "fields": {}})
    assert status == EXIT_ERROR and got["kind"] == BAD, (status, got)
    assert got["found"].startswith("no record `"), got


def _unreferenced(records):
    """A record of the state that no other record's field points at (ANT refuses removing one that is)."""
    pointed = {
        v["@id"]
        for name, rec in records.items()
        for values in rec.get("fields", {}).values()
        for v in values
        if isinstance(v, dict) and "@id" in v and v["@id"] != name
    }
    return sorted(n for n in records if n not in pointed)


def test_a_present_record_is_still_edited_and_removed(user):
    records = _records(user)
    (name, *_) = _unreferenced(records)
    status, got = _act(user, "edit_record", {"name": name, "fields": {"label": ["A new label"]}})
    assert status == 0, (status, got)
    assert _records(user)[name]["fields"]["label"] == ["A new label"]
    status, got = _act(user, "remove_record", {"name": name})
    assert status == 0, (status, got)
    assert name not in _records(user)


def test_a_waiver_naming_what_the_state_does_not_hold_is_already_refused_by_name(user):
    status, got = user(
        "act",
        "waive",
        "--mode",
        "land",
        "--justification",
        "a reason",
        "--params",
        json.dumps({"rule": "no-such-rule", "record": MISSING}),
    )
    assert status == 3, (status, got)
    assert got["outcome"] == "refused" and "`no-such-rule`" in got["found"], got
    assert MISSING in got["found"] and "KeyError" not in json.dumps(got), got
