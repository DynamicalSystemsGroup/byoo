"""The deployment record (WP15-D4) agrees with the physical decisions it cites.

``notes/mission-2/physical/deployment.md`` ends with a ``deployment:`` yaml block. This test parses it and checks that
every ``pd`` id names an existing decision record, that the volume paths are PD-9's, that the extras are among rdf and
mongo, that no process lists a dependency which the decision it cites does not name, and that the four boundaries each
appear, hosted by a declared process.

It also pins the record's claims to the decisions' words: the uid, the replica count, the 401 and 503 pair, the ports and
the health path, the package names (the adapter's name is a carried placeholder, not a settled value), the section
headings, every ``PD-n`` and ``gap n`` cited, and the numbering of section 9, whose open items are each checked against the
decision text they come from.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
PHYSICAL = ROOT / "notes" / "mission-2" / "physical"
DOC = PHYSICAL / "deployment.md"
DECISIONS = {
    p.name.split("-", 2)[0] + "-" + p.name.split("-", 2)[1]: p
    for p in PHYSICAL.glob("decisions/PD-*.md")
}
BOUNDARIES = {"players", "world", "command", "custodian"}
EXTRAS = {"rdf", "mongo"}


def _pds(entry: dict) -> list[str]:
    value = entry.get("pd")
    assert value, f"no pd on {entry}"
    return value if isinstance(value, list) else [value]


@pytest.fixture(scope="module")
def deployment() -> dict:
    assert DOC.exists(), "notes/mission-2/physical/deployment.md is missing"
    blocks = re.findall(r"```yaml\n(.*?)```", DOC.read_text(), re.DOTALL)
    found = [yaml.safe_load(b) for b in blocks]
    found = [b["deployment"] for b in found if isinstance(b, dict) and "deployment" in b]
    assert len(found) == 1, "exactly one deployment: block is expected"
    return found[0]


def _all_entries(dep: dict):
    for kind in ("processes", "volumes", "ports", "extras", "boundaries"):
        for entry in dep.get(kind, []):
            yield kind, entry


def test_every_pd_id_exists(deployment):
    for kind, entry in _all_entries(deployment):
        for pd in _pds(entry):
            assert pd in DECISIONS, f"{kind} {entry.get('id')}: {pd} has no decision record"


def test_volume_paths_are_pd9s(deployment):
    pd9 = DECISIONS["PD-9"].read_text()
    expected = set(re.findall(r"`(/var/lib/byoo/[a-z]+)`", pd9))
    assert expected, "PD-9 names no volume path"
    assert {v["path"] for v in deployment["volumes"]} == expected


def test_extras_are_rdf_and_mongo(deployment):
    names = {e["id"] for e in deployment["extras"]}
    assert names and names <= EXTRAS
    for p in deployment["processes"]:
        assert set(p.get("extras", [])) <= EXTRAS


def test_no_dependency_without_a_pd(deployment):
    for p in deployment["processes"]:
        for dep in p.get("dependencies", []):
            text = "\n".join(DECISIONS[pd].read_text() for pd in _pds(dep))
            assert dep["name"] in text, f"{p['id']}: {dep['name']} is named by none of {_pds(dep)}"


def test_the_four_boundaries_appear(deployment):
    boundaries = {b["id"]: b for b in deployment["boundaries"]}
    assert set(boundaries) == BOUNDARIES
    process_ids = {p["id"] for p in deployment["processes"]}
    volume_ids = {v["id"] for v in deployment["volumes"]}
    for b in boundaries.values():
        assert b["hosted_by"], b
        assert set(b["hosted_by"]) <= process_ids | volume_ids
    text = DOC.read_text().lower()
    for name in BOUNDARIES:
        assert f"### {name}" in text


def test_ids_are_unique(deployment):
    for kind in ("processes", "volumes", "ports", "extras", "boundaries"):
        ids = [e["id"] for e in deployment.get(kind, [])]
        assert len(ids) == len(set(ids)), kind


# --- claims pinned to the decision records ---------------------------------------------------------------------------

TEXT = DOC.read_text()
GAPS_START = TEXT.index("## 9. Gaps")
YAML_START = TEXT.index("## 10. Machine-readable")
GAPS_TEXT = TEXT[GAPS_START:YAML_START]
GAPS = {
    int(m.group(1)): m.group(2) for m in re.finditer(r"^(\d+)\. (.*)$", GAPS_TEXT, re.MULTILINE)
}


def _pd(n: int) -> str:
    return DECISIONS[f"PD-{n}"].read_text()


def _proc(dep: dict, pid: str) -> dict:
    return next(p for p in dep["processes"] if p["id"] == pid)


def _pd9_uid() -> int:
    found = re.findall(r"distroless/python3-debian13:nonroot`[^)]*?uid (\d+)", _pd(9))
    assert len(found) == 1, "PD-9 states the final stage's uid once"
    return int(found[0])


def test_uid_is_pd9s_in_yaml_volumes_and_prose(deployment):
    uid = _pd9_uid()
    assert _proc(deployment, "deployment_process")["user"] == uid
    assert {v["owner_uid"] for v in deployment["volumes"]} == {uid}
    prose = TEXT[:GAPS_START] + TEXT[YAML_START:]
    assert set(re.findall(r"uid (\d+)", prose)) == {str(uid)}


def test_one_replica_as_pd9_and_the_single_writer_records_say(deployment):
    assert _proc(deployment, "deployment_process")["replicas"] == 1
    assert "one process per deployment" in _pd(9)
    assert "single owning process per root" in _pd(4)


def test_http_failure_pair_is_pd7s(deployment):
    pd7, pd1 = _pd(7), _pd(1)
    assert re.search(r"answers 503 for unreachable and 401 for not verified", pd7)
    assert "401; 503 for an unreachable authority" in pd1
    fails = next(b for b in deployment["boundaries"] if b["id"] == "players")["fails"]
    assert fails["http_unverified"] == 401
    assert fails["http_authority_unreachable"] == 503
    assert (
        "401 for a credential not verified" in TEXT and "503 for an unreachable authority" in TEXT
    )


def test_world_and_custodian_failure_move_results_are_the_records(deployment):
    world = next(b for b in deployment["boundaries"] if b["id"] == "world")["fails"]
    assert world == {"refused": "stale", "unreachable": "cannot_be_determined"}
    assert "`Refused(current_token)`" in _pd(6) or "Refused(current_token)" in _pd(6)
    assert "move result `stale`" in _pd(6)
    assert "`Unreachable` giving `cannot_be_determined`" in _pd(6)
    cust = next(b for b in deployment["boundaries"] if b["id"] == "custodian")["fails"]
    assert cust == {"divergence": "cannot_be_determined"}
    assert "divergence" in _pd(5) and "cannot_be_determined" in _pd(5)


def test_adapter_package_name_is_a_carried_placeholder_in_yaml(deployment):
    # MISSION-2.md says "No `byoo-surface`"; PD-1 and PD-9 use it; gap 1 is open, so yaml may not settle it.
    yaml_text = TEXT[YAML_START:]
    assert "byoo-surface" not in yaml_text
    for pid in ("deployment_process", "image_build"):
        proc = _proc(deployment, pid)
        assert proc["packages"][0] == "byoo"
        assert any("carried" in str(x) and "gap 1" in str(x) for x in proc["packages"][1:]), proc[
            "packages"
        ]
    assert "byoo-surface" in _pd(1) and "byoo-surface" in _pd(9)
    assert "No `byoo-surface`" in (ROOT / "MISSION-2.md").read_text()
    assert "byoo-surface" in GAPS[1]


def test_cli_placement_is_carried_and_consistent(deployment):
    cli = _proc(deployment, "cli_adapter")
    assert cli["placement"] == "carried"
    assert cli["transports"] == []
    assert "importing no `mcp`" in TEXT and "imports no `mcp`" in _pd(1)
    assert "separate in-process adapter" in _pd(1)
    # the table, section 4 and gap 3 all call the placement open
    assert "gap 3" in TEXT.split("## 4.")[0].split("| Command line |")[1].split("\n")[0]
    assert "gap 3" in TEXT.split("## 4.")[1].split("## 5.")[0]
    assert "placement" in GAPS[3].lower() or "which" in GAPS[3].lower()
    # PD-4 and PD-5 are what makes the choice a real one
    assert "single owning process per root" in _pd(4) and "one process" in _pd(5)


def test_boundary_hosts_are_the_processes_prose_names(deployment):
    by_id = {b["id"]: b for b in deployment["boundaries"]}
    procs = {p["id"]: p for p in deployment["processes"]}
    vols = {v["id"] for v in deployment["volumes"]}
    assert by_id["world"]["hosted_by"] == ["deployment_process"]
    assert set(by_id["players"]["hosted_by"]) == {"deployment_process", "cli_adapter"}
    # command has no process of its own: it is the game package in the image
    assert by_id["command"]["hosted_by"] == ["image_build"]
    assert "Has no process of its own" in TEXT
    assert set(by_id["custodian"]["hosted_by"]) == {
        "deployment_process",
        "state_volume",
        "log_volume",
        "image_build",
    }
    for b in by_id.values():
        for h in b["hosted_by"]:
            assert h in procs or h in vols, (b["id"], h)
    for pid, p in procs.items():
        if p.get("transports") == [] or p.get("placement") == "carried":
            assert pid not in by_id["command"]["hosted_by"]


def test_ports_are_carried_and_healthz_is_a_path_of_mcp_http(deployment):
    ports = {p["id"]: p for p in deployment["ports"]}
    assert set(ports) == {"mcp_http"}, "/healthz is a path of the HTTP port, not a port of its own"
    assert ports["mcp_http"]["number"] == "carried"
    assert ports["mcp_http"]["healthz_path"] == "/healthz"
    assert "`/healthz`" in _pd(9)
    for n in (1, 7, 9):
        assert not re.search(r"\bport (\d{2,5})\b", _pd(n)), (
            f"PD-{n} names a port number: yaml may not say carried"
        )


def test_volume_files_and_modes_are_the_records(deployment):
    vols = {v["id"]: v for v in deployment["volumes"]}
    assert set(vols) == {"state_volume", "log_volume"}
    assert vols["state_volume"]["files"] == ["held.db", "jobs.db"]
    assert "held.db" in _pd(5) and "jobs.db" in _pd(5) and "`0600`" in _pd(5)
    assert vols["state_volume"]["mode"].startswith("0600")
    assert "entries.jsonl" in _pd(4) and "retention.jsonl" in _pd(4)
    assert "/var/lib/byoo/state" in _pd(9) and "(SQLite `held.db`" in _pd(9)
    assert "/var/lib/byoo/log" in _pd(9) and "JSON Lines, PD-4" in _pd(9)
    assert (
        "/var/lib/byoo/state" in TEXT.split("## 5.")[1]
        and "/var/lib/byoo/log" in TEXT.split("## 5.")[1]
    )


def test_section_headings_are_in_order():
    headings = re.findall(r"^## (\d+)\. ", TEXT, re.MULTILINE)
    assert headings == [str(n) for n in range(1, 11)]
    for sub in ("Players", "World", "Command", "Custodian"):
        assert f"### {sub}\n" in TEXT
    assert "## 9. Gaps and contradictions" in TEXT and "## 10. Machine-readable inventory" in TEXT


def test_every_pd_id_cited_in_prose_exists():
    cited = set(re.findall(r"PD-\d+", TEXT))
    assert cited, "the record cites no decision"
    assert cited <= set(DECISIONS), cited - set(DECISIONS)


def test_gaps_are_numbered_consecutively():
    assert GAPS, "section 9 lists no gap"
    assert sorted(GAPS) == list(range(1, len(GAPS) + 1))


def test_every_gap_cross_reference_in_the_physical_records_resolves():
    refs: list[tuple[str, int]] = []
    for path in PHYSICAL.rglob("*.md"):
        text = path.read_text()
        if path == DOC:
            pattern = r"\bgaps? (\d+)(?: and (\d+))?"
            scope = text[:YAML_START]
        else:
            pattern = r"deployment\.md(?: section 9,)? gaps? (\d+)(?: and (\d+))?"
            scope = text
        for m in re.finditer(pattern, scope):
            refs += [(path.name, int(g)) for g in m.groups() if g]
    assert any(name == "deployment.md" for name, _ in refs)
    for name, n in refs:
        assert n in GAPS, f"{name}: gap {n} does not exist (gaps 1..{len(GAPS)})"


# Each: (decision, a phrase that decision contains, the gap that must list it, a word that gap must contain).
CARRIED_FROM_THE_RECORDS = [
    (1, "installed as `byoo-surface`", 1, "byoo-surface"),
    (1, "`>=2.4.1,<3`", 2, "2.4.1"),
    (4, "single owning process per root", 3, "second writer"),
    (9, "--package byoo-surface", 5, "10001"),
    (9, "the repository is on 3.12", 6, "3.12"),
    (7, "RequireAuthMiddleware", 7, "/healthz"),
    (5, "decided in phase 4 (default an asyncio lock", 8, "PD-1"),
    (7, "stand-in", 9, "stand-in"),
    (5, "until the custodian reconciles it", 10, "reconcil"),
    (6, "writable directory or an existing `-shm`", 13, "-shm"),
    (6, "`byoo[rdf]`", 15, "pyshacl"),
    (9, "an init so an oracle job's children are reaped", 17, "init"),
    (9, "keeps its git store", 20, "git"),
    (8, "`byoo.records`", 20, "byoo.records"),
    (5, "`user_version`", 22, "user_version"),
    (2, "byooschema", 22, "byooschema"),
    (7, "diagnostic log", 23, "diagnostic log"),
    (4, "`fsync` by default", 24, "fsync"),
    (7, "unknown key id during refresh", 25, "jwks"),
]


@pytest.mark.parametrize(("pd", "phrase", "gap", "word"), CARRIED_FROM_THE_RECORDS)
def test_each_carried_item_is_in_the_gap_that_lists_it(pd, phrase, gap, word):
    assert phrase in _pd(pd), f"PD-{pd} no longer says {phrase!r}"
    assert gap in GAPS, f"gap {gap} missing"
    block = re.search(rf"^{gap}\. .*(?:\n(?!\d+\. ).*)*", GAPS_TEXT, re.MULTILINE).group(0).lower()
    assert word.lower() in block, f"gap {gap} does not mention {word!r}"


def test_the_two_deployment_rule_and_clock_source_have_gaps():
    assert (
        "two instances" in (ROOT / "MISSION-2.md").read_text()
        and "R-14" in (ROOT / "MISSION-2.md").read_text()
    )
    assert "never share a volume" in GAPS_TEXT
    assert "K-5" in GAPS[12] and "clock" not in GAPS[12].lower().split("k-5")[0]
    assert "clock" in GAPS[16].lower()


def test_environment_names_are_listed_as_carried():
    section = TEXT.split("### Environment names")[1].split("\n## ")[0]
    rows = [
        line
        for line in section.splitlines()
        if line.startswith("|") and not line.startswith("|---")
    ][1:]
    assert len(rows) >= 4
    for row in rows:
        cells = [c.strip() for c in row.strip("|").split("|")]
        assert len(cells) == 4, row
        assert cells[3].startswith("carried"), row
        assert re.search(r"PD-\d+", cells[2]), row
    roles = " ".join(r.lower() for r in rows)
    for needle in ("stdio", "bind", "state", "log"):
        assert needle in roles
