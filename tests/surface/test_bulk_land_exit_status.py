"""The command line's exit status of a bulk landing that landed nothing (R-5; the first user's path).

A script tells a landed set from a refused one by the exit status. `bulk-land` that refuses the set (a
candidate refused at landing, the instance moved since the trial) writes nothing, so it exits with the
refusal's status (3), like every other refusal of the command line; the printed JSON is the same as before
(outcome `result`, the refusal nested under `refused`: the body is unchanged). A set that landed whole exits 0,
and so does a `bulk-trial` report, whether or not the set would land (a trial is a report, never a write). A
handle with no kept trial is the surface's own error (4), as for `act`, and is left as it was.

The command is the real remote command line (`byoo-surface --service URL ... --json`) against a hosted
service on a local port, as the user guide's tests run it.
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "surface"))

from byoo_surface.cli import main as cli_main
from byoo_surface.mcp.identity import TOKEN_VARIABLE
from byoo_surface.stores.git import GitStore
from test_hosted_git import hosted

SCRIBE, ANA, BO = "t-bot", "t-ana", "t-bo"
CASE = "https://w3id.org/ant/cases/hotel-keys/actant/"
FOB = CASE + "fob"
OK, REFUSED, ERROR = 0, 3, 4


DEV_BODY = {  # what dev printed for this refusal, with status 0: the body is unchanged
    "outcome": "result",
    "value": {
        "place": 0,
        "refused": {
            "refusal": {
                "kind": "plan-without-person",
                "found": "the second act is by role `scribe`, which is not a person role",
                "where": "action `ingest`",
                "required": "a person's act on the trial",
                "cause": "not-a-person",
                "detail": None,
            },
            "since": [],
        },
    },
}


def ingest(name, label):
    return {
        "source": "notes",
        "candidates": {
            name: {
                "type": "Actant",
                "fields": {"label": [label], "description": [f"{label}, from the case."]},
                "scope": {"case": "hotel-keys"},
            }
        },
        "records": [name],
    }


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    with hosted("ant", GitStore(tmp_path_factory.mktemp("service")), "keys-1") as url:
        yield url


@pytest.fixture()
def call(service, monkeypatch):
    def run(token, *argv):
        monkeypatch.setenv(TOKEN_VARIABLE, token)
        out = io.StringIO()
        status = cli_main.main(["--service", service, *argv, "--json"], environ=None, out=out)
        return status, json.loads(out.getvalue())

    return run


def candidates(*names):
    return json.dumps([{"action": "ingest", "params": ingest(CASE + n, n.title())} for n in names])


def trial(call, *names):
    status, got = call(SCRIBE, "bulk-trial", "--candidates", candidates(*names))
    assert status == OK and got["value"]["lands"] is True
    return json.dumps(got["value"]["handles"])


def test_a_refused_bulk_land_exits_3_and_a_landed_one_exits_0(call):
    status, got = call(
        ANA, "start", "--entry", "ant", "--seed", "hotel-keys", "--justification", "x"
    )
    assert status == OK

    # a trial report exits 0, also when the set would not land
    handles = trial(call, "desk", "porter")
    refused = json.loads(candidates("lamp")) + [
        {"action": "remove_record", "params": {"name": FOB}}
    ]
    status, got = call(SCRIBE, "bulk-trial", "--candidates", json.dumps(refused))
    assert status == OK and got["value"]["lands"] is False and got["value"]["handles"] == []

    # refused at landing (no person's confirmation): nothing landed, so status 3, the body as it was
    status, got = call(SCRIBE, "bulk-land", "--handles", handles)
    assert status == REFUSED
    assert got == DEV_BODY

    # landed whole: 0
    both = json.dumps([{"confirmation": "yes"}] * 2)
    status, got = call(ANA, "bulk-land", "--handles", handles, "--attachments", both)
    assert status == OK and len(got["value"]["landings"]) == 2 and "refused" not in got["value"]

    # the instance moved since the trial: refused whole as state-changed, status 3
    stale = trial(call, "bell", "key-rack")
    edit = json.dumps({"name": FOB, "fields": {"label": ["A brass fob"]}})
    status, _ = call(BO, "act", "edit_record", "--mode", "land", "--params", edit)
    assert status == OK
    status, got = call(ANA, "bulk-land", "--handles", stale, "--attachments", both)
    assert status == REFUSED
    assert got["outcome"] == "result"
    assert got["value"]["refused"]["refusal"]["kind"] == "state-changed"
    assert [e["action"] for e in got["value"]["refused"]["since"]] == ["edit_record"]

    # a handle with no kept trial is the surface's error, as it was
    status, got = call(ANA, "bulk-land", "--handles", json.dumps(["no-such-trial"]))
    assert status == ERROR and got["kind"] == "surface:unknown-trial"
