"""R-4, R-9, H-6 (WP8, unit W-C1): the user guide, `docs/guide/user.md`.

What the guide says is checked, not assumed:

- (a) every `bs <command>` line in the guide names an operation the surface offers (`describe`, over the generic
  operations and the worked pairing), and every option it gives is one of that operation's parameters;
- (b) every refusal kind the base can issue, `state-changed` and `not-in-state-space` are each explained once in
  the guide, and every `surface:` code the guide names is one the surface can return;
- (c) every relative link resolves (file and heading), none leads into source, tests or work packages, and the
  guide names no private repository or person of the koi case (R-9);
- (d) the tasks run, for real, against a hosted service on a local port (no account, no network beyond the
  machine) through the command line's remote mode: the results and refusals the guide shows are the ones that
  come back, with the exit statuses it states.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "surface"))

from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import encode
from byoo_surface.mcp.identity import TOKEN_VARIABLE
from byoo_surface.stores.git import GitStore
from surface_kit import kind_installed, surface
from test_hosted_git import hosted

from byoo.process import RefusalKind

GUIDE = ROOT / "docs" / "guide" / "user.md"
TEXT = GUIDE.read_text() if GUIDE.exists() else ""

FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
DESK = "https://w3id.org/ant/cases/hotel-keys/actant/desk"
PORTER = "https://w3id.org/ant/cases/hotel-keys/actant/porter"
CARRIED = "ANT-PROGRAM-CARRIED"
TAKE_KEY = "https://w3id.org/ant/cases/hotel-keys/program/take-key"

SCRIBE, ANA, BO = "t-bot", "t-ana", "t-bo"


def test_the_guide_exists():
    assert GUIDE.exists(), "docs/guide/user.md is the user guide (W-C1)"


# ---- (a) the commands named exist ---------------------------------------------------------------------


def _offered() -> dict[str, set[str]]:
    """Operation name -> its parameter names, from the surface's own description of the worked pairing."""
    s = surface(kind_installed("ant"))
    described = encode(ops.describe(s, "ant"))["value"]
    return {o["name"]: {p["name"] for p in o["parameters"]} for o in described["operations"]}


def _commands() -> list[tuple[str, list[str]]]:
    """The `bs ...` lines of the guide's code blocks: (operation name, the option names given)."""
    found = []
    for block in re.findall(r"```\n(.*?)```", TEXT, flags=re.DOTALL):
        joined = re.sub(r"\\\n\s*", " ", block)
        for line in joined.splitlines():
            m = re.match(r"\s*bs\s+(.*)", line)
            if not m:
                continue
            words = m.group(1).split("#")[0].split()
            if words[0] in ("act", "read"):
                name = f"{words[0]}.{words[1]}"
            else:
                name = f"surface.{words[0]}"
            found.append((name, re.findall(r"--([a-z_]+)", m.group(1).split("#")[0])))
    return found


def test_every_command_in_the_guide_is_an_operation_the_surface_offers():
    offered = _offered()
    commands = _commands()
    assert len(commands) >= 20, commands
    for name, options in commands:
        assert name in offered, f"the guide shows `{name}`, which the surface does not offer"
        for option in options:
            assert option == "json" or option in offered[name], (
                name,
                option,
                sorted(offered[name]),
            )


def test_the_guide_covers_each_task_the_brief_names():
    names = {n for n, _ in _commands()}
    for task in (
        "surface.start",  # set
        "surface.state",  # read
        "act.ingest",  # trial and land
        "act.waive",  # waive
        "surface.bulk-trial",  # bulk
        "surface.bulk-land",
        "surface.flags",  # review and promote
        "surface.signoff",
        "surface.promote-trial",
        "surface.promote",
        "surface.snapshot",  # snapshot and return
        "surface.return",
        "surface.migrate-look",  # migrate
        "surface.migrate",
        "surface.deliverable",  # export
    ):
        assert task in names, task


# ---- (b) the refusals explained -----------------------------------------------------------------------


def _table_kinds(heading: str) -> list[str]:
    """The first-column codes of the table under `heading`."""
    section = TEXT.split(heading, 1)[1].split("\n## ", 1)[0]
    return re.findall(r"^\| `([a-z:-]+)` \|", section, flags=re.MULTILINE)


def test_every_kind_of_refusal_is_explained_once():
    kinds = _table_kinds("## What each refusal means")
    expected = [k.value for k in RefusalKind] + ["not-in-state-space", "state-changed"]
    assert sorted(kinds) == sorted(expected)


def test_every_surface_error_the_guide_names_is_one_the_surface_returns():
    source = "\n".join(
        p.read_text() for p in (ROOT / "packages" / "byoo-surface" / "src").rglob("*.py")
    )
    returned = set(re.findall(r'"(surface:[a-z-]+)"', source))
    named = set(re.findall(r"`(surface:[a-z-]+)`", TEXT))
    assert named, "the guide names no surface error"
    assert named <= returned, sorted(named - returned)
    # every one the guide names is explained in its table, and the ones met in the tasks are named
    explained = set(_table_kinds("## What each error means"))
    assert explained == named
    for met in ("surface:unbound", "surface:instance-exists", "surface:unknown-snapshot"):
        assert met in named, met


# ---- (c) links, confidentiality ----------------------------------------------------------------------


def _anchors(path: Path) -> set[str]:
    anchors = set()
    for h in re.findall(r"^#{1,6}\s+(.*)$", path.read_text(), flags=re.MULTILINE):
        slug = re.sub(r"[^\w\s-]", "", h.strip().lower().replace("`", "")).strip().replace(" ", "-")
        anchors.add(slug)
    return anchors


def test_every_link_resolves_and_none_leads_into_internals():
    links = re.findall(r"\]\(([^)\s]+)\)", TEXT)
    assert links, "the guide links to the reference"
    for link in links:
        if link.startswith(("http://", "https://")):
            continue
        target, _, anchor = link.partition("#")
        path = (GUIDE.parent / target).resolve() if target else GUIDE
        assert path.exists(), link
        inside = path.relative_to(ROOT).parts
        assert inside[:2] in (("docs", "guide"), ("docs", "reference")), link
        if anchor:
            assert anchor in _anchors(path), link


def test_the_guide_holds_nothing_private_and_no_internals():
    lowered = TEXT.lower()
    for marker in ("dsg-ant-private", "koi", "glossary-complex", "/users/", "scat-tools-vault"):
        assert marker not in lowered, marker
    for internal in ("src/", "packages/", "tests/", "work-packages/", ".py", "pytest"):
        assert internal not in TEXT, internal
    assert "co-authored-by" not in lowered and "generated by" not in lowered


def test_what_depends_on_behaviour_that_may_change_is_marked():
    assert "as of version 0.1.0" in TEXT


# ---- (d) the tasks run -------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    with hosted("ant", GitStore(tmp_path_factory.mktemp("service")), "keys-1") as url:
        yield url


def bs(monkeypatch, url, token, *argv):
    """`byoo-surface --service URL <argv> --json` as `token`'s holder: (exit status, printed JSON)."""
    import io

    monkeypatch.setenv(TOKEN_VARIABLE, token)
    out = io.StringIO()
    status = cli_main.main(["--service", url, *argv, "--json"], environ=None, out=out)
    return status, json.loads(out.getvalue())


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


def test_the_tasks_of_the_guide_run_and_answer_as_it_says(service, monkeypatch):
    def call(token, *argv):
        return bs(monkeypatch, service, token, *argv)

    # 1. set
    status, got = call(ANA, "entries")
    assert status == 0 and got["value"][0]["name"] == "ant" and got["value"][0]["accepted"] is True
    status, got = call(ANA, "attributes", "--entry", "ant")
    assert status == 0 and "who acts, agents or people" in got["value"]["attributes"]
    status, got = call(
        ANA, "start", "--entry", "ant", "--seed", "hotel-keys", "--justification", "first state"
    )
    assert status == 0 and got["value"]["act"] == "start"
    status, got = call(ANA, "start", "--entry", "ant", "--justification", "again")
    assert status == 4 and got["kind"] == "surface:instance-exists"

    # 2. read
    status, got = call(ANA, "whoami")
    assert (got["value"]["actor"], got["value"]["role"]) == ("Ana", "ethnographer")
    status, state = call(ANA, "state")
    assert status == 0 and {"stage", "records", "version", "digest"} <= set(state["value"])
    status, got = call(ANA, "findings")
    ids = {(f["finding"]["id"], f["finding"]["record"]): f for f in got["value"]["findings"]}
    assert (CARRIED, TAKE_KEY) in ids and ids[(CARRIED, TAKE_KEY)]["waived"] is False
    assert ids[(CARRIED, TAKE_KEY)]["finding"]["tier"] == "tier-2"
    status, got = call(ANA, "outstanding")
    assert got["value"]["trials"] == [] and got["value"]["findings"]
    status, got = call(ANA, "pairing-version")
    assert got["value"]["entry"] == "ant" and got["value"]["made_under"] == got["value"]["current"]
    status, got = call(ANA, "trajectory")
    assert status == 0 and got["value"]["entries"][0]["action"] == "@start"

    # 3. trial, then land
    params = json.dumps(ingest(DESK, "Front desk"))
    status, got = call(SCRIBE, "act", "ingest", "--mode", "trial", "--params", params)
    assert status == 0 and got["value"]["trial"]["pending_attachments"] == ["confirmation"]
    handle = got["value"]["handle"]
    status, got = call(
        SCRIBE, "act", "ingest", f"--trial={handle}", "--mode", "land", "--confirmation", "yes"
    )
    assert status == 3 and got["kind"] == "plan-without-person"
    status, got = call(
        ANA, "act", "ingest", "--mode", "land", "--params", params, "--confirmation", "yes"
    )
    assert status == 3 and got["kind"] == "plan-without-person" and got["cause"] == "no-trial"
    status, got = call(ANA, "act", "ingest", f"--trial={handle}", "--mode", "land")
    assert status == 3 and got["kind"] == "declaration-unmet" and got["detail"] == "confirmation"
    status, got = call(
        ANA, "act", "ingest", f"--trial={handle}", "--mode", "land", "--confirmation", "yes"
    )
    assert status == 0 and got["value"]["landing"]["entry"]["actor"] == "Ana"

    # 4. waive
    waiver = json.dumps({"rule": CARRIED, "record": TAKE_KEY})
    status, got = call(ANA, "act", "waive", "--mode", "land", "--params", waiver)
    assert status == 3 and got["kind"] == "declaration-unmet" and got["detail"] == "justification"
    status, got = call(
        ANA, "act", "waive", "--mode", "land", "--params", waiver, "--justification", "named later"
    )
    assert status == 0
    status, got = call(ANA, "findings")
    waived = {
        (f["finding"]["id"], f["finding"]["record"]): f["waived"] for f in got["value"]["findings"]
    }
    assert waived[(CARRIED, TAKE_KEY)] is True
    status, got = call(
        SCRIBE, "act", "remove_record", "--mode", "land", "--params", json.dumps({"name": FOB})
    )
    assert status == 3 and got["kind"] == "not-permitted"
    assert got["found"] and got["where"] and got["required"]

    # state-changed: a trial made, then the state moves, then it is landed
    status, got = call(SCRIBE, "act", "ingest", "--mode", "trial", "--params", params)
    stale = got["value"]["handle"]
    edit = json.dumps({"name": FOB, "fields": {"label": ["A brass fob"]}})
    status, got = call(BO, "act", "edit_record", "--mode", "land", "--params", edit)
    assert status == 0
    status, got = call(ANA, "outstanding")
    assert [t["stale"] for t in got["value"]["trials"]] == [True]
    status, got = call(
        ANA, "act", "ingest", f"--trial={stale}", "--mode", "land", "--confirmation", "yes"
    )
    assert status == 3 and got["kind"] == "state-changed"
    assert [(e["action"], e["actor"]) for e in got["since"]] == [("edit_record", "Bo")]

    # 5. bulk
    candidates = [
        {"action": "ingest", "params": ingest(DESK, "Front desk")},
        {"action": "ingest", "params": ingest(PORTER, "Porter")},
    ]
    status, got = call(SCRIBE, "bulk-trial", "--candidates", json.dumps(candidates))
    assert status == 0 and got["value"]["lands"] is True
    assert [c["outcome"] for c in got["value"]["candidates"]] == ["would land"] * 2
    handles = got["value"]["handles"]
    both = json.dumps([{"confirmation": "yes"}] * 2)
    status, got = call(SCRIBE, "bulk-land", "--handles", json.dumps(handles))
    assert status == 3 and got["value"]["refused"]["refusal"]["kind"] == "plan-without-person"
    status, got = call(ANA, "bulk-land", "--handles", json.dumps(handles), "--attachments", both)
    assert status == 0 and len(got["value"]["landings"]) == 2
    status, got = call(ANA, "trajectory")
    assert [e["action"] for e in got["value"]["entries"]][-2:] == ["ingest", "ingest"]
    refused = [*candidates, {"action": "remove_record", "params": {"name": FOB}}]
    status, got = call(SCRIBE, "bulk-trial", "--candidates", json.dumps(refused))
    assert status == 0 and got["value"]["lands"] is False and got["value"]["handles"] == []
    assert [c["outcome"] for c in got["value"]["candidates"]][-1] == "refused"

    # 6. review and promote, where the entry marks nothing
    status, got = call(ANA, "flags")
    assert status == 0 and got["value"]["flags"] == []
    status, got = call(ANA, "stale")
    assert status == 0 and got["value"]["orphaned"] == [] and got["value"]["drifted"] == []
    status, got = call(ANA, "deliverable")
    assert status == 0 and got["value"]["records"]

    # 7. snapshot and return
    status, before = call(ANA, "state")
    status, got = call(ANA, "snapshot", "--name", "before-relabel", "--justification", "before")
    assert status == 0
    relabel = json.dumps({"name": FOB, "fields": {"label": ["Brass"]}})
    call(BO, "act", "edit_record", "--mode", "land", "--params", relabel)
    status, got = call(ANA, "snapshots")
    assert [s["name"] for s in got["value"]] == ["before-relabel"]
    status, got = call(ANA, "snapshot", "--name", "before-relabel", "--justification", "again")
    assert status == 4 and got["kind"] == "surface:snapshot-exists"
    status, got = call(ANA, "return", "--name", "nowhere", "--justification", "x")
    assert status == 4 and got["kind"] == "surface:unknown-snapshot"
    status, got = call(ANA, "return", "--name", "before-relabel", "--justification", "undo")
    assert status == 0 and got["value"]["act"] == "return"
    status, after = call(ANA, "state")
    assert after["value"]["digest"] == before["value"]["digest"]
    assert after["value"]["version"] != before["value"]["version"]
    status, got = call(ANA, "trajectory")
    actions = [e["action"] for e in got["value"]["entries"]]
    assert actions[-1] == "@return" and "edit_record" in actions and "waive" in actions

    # 8. migrate
    status, got = call(ANA, "migrate-look", "--revision", "ant-2")
    assert status == 4 and got["kind"] == "surface:not-installed"

    # a version that moved under an admission
    status, got = call(
        ANA, "return", "--name", "before-relabel", "--justification", "u", "--looked_at", "0"
    )
    assert status == 4 and got["kind"] == "surface:version-moved"
