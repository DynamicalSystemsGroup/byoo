"""The deployment record (WP15-D4) agrees with the physical decisions it cites.

``notes/mission-2/physical/deployment.md`` ends with a ``deployment:`` yaml block. This test parses it and checks that
every ``pd`` id names an existing decision record, that the volume paths are PD-9's, that the extras are among rdf and
mongo, that no process lists a dependency which the decision it cites does not name, and that the four boundaries each
appear, hosted by a declared process.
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
BOUNDARIES = {"operators", "world", "command", "custodian"}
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
