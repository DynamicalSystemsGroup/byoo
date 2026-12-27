"""The component map (WP15-D1) is derived from the logical records and the physical decisions.

``notes/mission-2/physical/component-map.md`` ends with a ``component_map:`` yaml block. This test parses it and checks,
against the real files, WP15's R-1 (every board block, bound fitting, store and FA-1 addition has exactly one row, and
no row names an unknown logical item), R-2 (every dependency is justified by a decision record, the core's runtime set
is inside PD-8's result, and today's core dependencies are accounted for), R-3 (a thin-code row says why no import does
the job, the table's sums equal the decisions' yaml sums, and the arithmetic block is recomputed here) and R-6 (every
row traces to a logical item and a decision record, or to a default with a paragraph that exists).
"""

from __future__ import annotations

import re
import tomllib
from collections import Counter
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
LOGICAL = ROOT / "notes" / "mission-2" / "logical"
PHYSICAL = ROOT / "notes" / "mission-2" / "physical"
DOC = PHYSICAL / "component-map.md"
DECISIONS = {"-".join(p.name.split("-", 2)[:2]): p for p in PHYSICAL.glob("decisions/PD-*.md")}
LOCATIONS = {"core", "surface", "extra:rdf", "extra:mongo", "test", "image"}
KINDS = {"import", "stdlib", "thin", "via"}
SCOPES = {"core", "surface", "extra:rdf", "extra:mongo", "test", "build", "stdlib"}
BASES = {"block", "store", "fitting", "listing", "fa1", "cross"}
LIMIT = 14998
BASELINE = 15029


def _yaml_blocks(path: Path) -> list:
    text = path.read_text()
    return [yaml.safe_load(b) for b in re.findall(r"```yaml\n(.*?)```", text, re.DOTALL)]


@pytest.fixture(scope="module")
def table() -> dict:
    assert DOC.exists(), "notes/mission-2/physical/component-map.md is missing"
    found = [
        b["component_map"]
        for b in _yaml_blocks(DOC)
        if isinstance(b, dict) and "component_map" in b
    ]
    assert len(found) == 1, "exactly one component_map: block is expected"
    return found[0]


@pytest.fixture(scope="module")
def rows(table) -> list[dict]:
    return table["rows"]


@pytest.fixture(scope="module")
def pd_yaml() -> dict[str, dict]:
    out = {}
    for pd, path in DECISIONS.items():
        blocks = [b for b in _yaml_blocks(path) if isinstance(b, dict) and "decision" in b]
        assert len(blocks) == 1, f"{pd}: exactly one decision yaml block expected"
        assert blocks[0]["decision"] == pd
        out[pd] = blocks[0]
    return out


# ---- the real files' ids ----------------------------------------------------------------------------------


def _board_blocks() -> list[str]:
    text = (LOGICAL / "board.md").read_text()
    section = text.split("## 7. The table for the test")[1]
    table = yaml.safe_load(re.search(r"```yaml\n(.*?)```", section, re.DOTALL).group(1))
    return [e["block"] for e in table]


def _boundaries() -> dict:
    text = (LOGICAL / "boundaries.md").read_text()
    return yaml.safe_load(re.search(r"```yaml\n(items:.*?)```", text, re.DOTALL).group(1))


def _fa1_items() -> list[str]:
    text = (LOGICAL / "FA-1.md").read_text()
    section = text.split("## 4. New wires, types and declarations")[1].split("## 5.")[0]
    items = []
    for line in section.splitlines():
        if line.startswith("|") and not line.startswith("| Item") and not line.startswith("|---"):
            items.append(line.split("|")[1].strip().replace("`", ""))
    return items


def _required() -> dict[str, str]:
    """Every logical id that D-1 must cover once, with its basis."""
    need: dict[str, str] = {}
    for b in _board_blocks():
        need[b] = "block"
    bd = _boundaries()
    for i in bd["items"]:
        if i["kind"] == "store":
            need[i["item"]] = "store"
        elif i["kind"] == "block":
            assert i["item"] in need, f"bound block {i['item']} is not one of the board's twenty"
    for i in bd["closed_loop"]:
        if i["kind"] == "block":
            need[i["item"]] = "listing"
    for item in _fa1_items():
        need[item] = "fa1"
    return need


FITTINGS = {"clock sensor"}


def _logical_id_exists(lid: str) -> bool:
    boundaries = (LOGICAL / "boundaries.md").read_text()
    if m := re.fullmatch(r"LR-\d+[a-z]?", lid):
        reqs = yaml.safe_load((LOGICAL / "requirements.yaml").read_text())
        ids = {r["id"] for r in (reqs["requirements"] if isinstance(reqs, dict) else reqs)}
        return m.group(0) in ids
    if m := re.fullmatch(r"7\.3-row-(\d+)", lid):
        return re.search(rf"^\| {m.group(1)} \|", boundaries, re.MULTILINE) is not None
    if re.fullmatch(r"P-\d", lid):
        return f"**{lid}." in boundaries
    if m := re.fullmatch(r"WP13-D(\d)", lid):
        scope = (ROOT / "work-packages" / "WP13-scope-of-work.md").read_text()
        return re.search(rf"^\| D-{m.group(1)} \|", scope, re.MULTILINE) is not None
    if re.fullmatch(r"(LB|OB|CN)-?\d+", lid):
        logical = (ROOT / "notes" / "mission-2" / "architecture" / "logical.md").read_text()
        return re.search(rf"\b{re.escape(lid)}\b", logical) is not None
    return False


# ---- R-1 ----------------------------------------------------------------------------------------------------


def test_the_required_set_is_the_real_one():
    need = _required()
    assert len(_board_blocks()) == 20
    assert sum(1 for v in need.values() if v == "store") == 6
    assert "listing evaluation" in need
    assert "W-54" in need and "CL-5" in need


def test_every_logical_item_has_exactly_one_row(rows):
    need = _required()
    counts = Counter(
        r["logical"] for r in rows if r["basis"] in need.values() or r["logical"] in need
    )
    for item in need:
        assert counts[item] == 1, f"{item!r}: {counts[item]} rows, expected exactly one"


def test_no_row_names_an_unknown_logical_item(rows):
    need = _required()
    for r in rows:
        assert r["basis"] in BASES, f"{r['id']}: basis {r['basis']!r}"
        lid = r["logical"]
        if r["basis"] == "cross":
            assert _logical_id_exists(lid), f"{r['id']}: logical id {lid!r} does not exist"
        elif r["basis"] == "fitting":
            assert lid in FITTINGS, f"{r['id']}: unknown fitting {lid!r}"
            assert lid in (LOGICAL / "boundaries.md").read_text()
        else:
            assert need.get(lid) == r["basis"], (
                f"{r['id']}: {lid!r} is not a {r['basis']} of the logical records"
            )


def test_row_ids_are_unique(rows):
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))


# ---- R-6 ----------------------------------------------------------------------------------------------------


def test_every_row_has_a_decision_or_a_default(rows):
    for r in rows:
        pd = r.get("pd")
        if pd == "default":
            ref = r.get("default_ref")
            assert ref, f"{r['id']}: a default needs its paragraph"
            assert (ROOT / ref.split("#")[0]).exists(), (
                f"{r['id']}: default_ref {ref} does not exist"
            )
            assert r.get("lines", 0) == r.get("surface_lines", 0) == r.get("extra_lines", 0) == 0, (
                f"{r['id']}: a default carries no PD estimate"
            )
        else:
            assert pd in DECISIONS, f"{r['id']}: {pd!r} has no decision record"


def test_realised_by_names_rows_that_exist(rows):
    ids = {r["id"] for r in rows}
    for r in rows:
        by = r.get("realised_by", [])
        assert isinstance(by, list)
        for other in by:
            assert other in ids and other != r["id"], f"{r['id']}: realised_by {other!r}"
        if r["kind"] == "via":
            assert by, f"{r['id']}: a via row names its realiser"
            assert not (r.get("lines") or r.get("surface_lines") or r.get("extra_lines"))


def test_every_row_has_a_valid_location_and_kind(rows):
    for r in rows:
        assert r["location"] in LOCATIONS, f"{r['id']}: location {r['location']!r}"
        assert r["kind"] in KINDS, f"{r['id']}: kind {r['kind']!r}"


def test_every_decision_has_a_row_and_its_serves_trace(rows, pd_yaml):
    for pd, y in pd_yaml.items():
        mine = [r for r in rows if r["pd"] == pd]
        assert mine, f"{pd} has no row"
        traced = set()
        for r in mine:
            traced.add(r["logical"])
            traced.update(r.get("serves", []))
        missing = [s for s in y["serves"] if s not in traced]
        assert not missing, f"{pd}: serves not traced to a row: {missing}"


def test_serves_of_cross_rows_exist(rows):
    for r in rows:
        if r["basis"] == "cross":
            assert _logical_id_exists(r["logical"])


# ---- R-3 ----------------------------------------------------------------------------------------------------


def test_realisation_fields(rows):
    for r in rows:
        if r["kind"] == "thin":
            assert r.get("why_not_import"), (
                f"{r['id']}: a thin-code row says why no import does the job"
            )
        elif r["kind"] in {"import", "stdlib"}:
            for k in ("library", "range", "licence", "reason"):
                assert r.get(k), f"{r['id']}: an import row gives {k}"
        if r.get("lines") or r.get("surface_lines") or r.get("extra_lines"):
            assert r["kind"] != "via"
            assert r.get("why_not_import"), (
                f"{r['id']}: a row with lines says why no import does it"
            )


def test_sums_equal_the_decisions_yaml(rows, pd_yaml):
    for pd, y in pd_yaml.items():
        mine = [r for r in rows if r["pd"] == pd]
        assert sum(r.get("lines", 0) for r in mine) == y["thin_code_lines"], f"{pd}: core lines"
        assert sum(r.get("surface_lines", 0) for r in mine) == y.get("surface_lines", 0), (
            f"{pd}: surface"
        )
        assert sum(r.get("extra_lines", 0) for r in mine) == y.get("extra_lines", 0), f"{pd}: extra"


def test_lines_sit_where_the_row_lives(rows):
    for r in rows:
        if r.get("lines"):
            assert r["location"] == "core", f"{r['id']}: core lines on a {r['location']} row"
        if r.get("surface_lines"):
            assert r["location"] in {"surface", "image"}, f"{r['id']}: surface lines elsewhere"
        if r.get("extra_lines"):
            assert r["location"].startswith("extra:"), f"{r['id']}: extra lines outside an extra"


def test_the_arithmetic_is_recomputed(table, rows, pd_yaml):
    a = table["arithmetic"]
    core = sum(y["thin_code_lines"] for y in pd_yaml.values())
    surface = sum(y.get("surface_lines", 0) for y in pd_yaml.values())
    extra = sum(y.get("extra_lines", 0) for y in pd_yaml.values())
    moved = sum(r.get("extra_lines", 0) for r in rows if r.get("moved"))
    new_extra = extra - moved
    assert a["baseline_lines"] == BASELINE
    assert a["limit_lines"] == LIMIT
    assert a["baseline_over_limit"] == BASELINE - LIMIT == 31
    assert a["core_lines_added"] == core == sum(r.get("lines", 0) for r in rows)
    assert a["surface_lines"] == surface
    assert a["extra_lines_new"] == new_extra
    assert a["extra_lines_moved"] == moved
    counted = BASELINE + core + new_extra
    excluded = BASELINE - moved + core
    assert a["extras_counted_total"] == counted
    assert a["extras_excluded_total"] == excluded
    assert a["extras_counted_over_limit"] == counted - LIMIT
    assert a["extras_excluded_over_limit"] == excluded - LIMIT
    assert counted > LIMIT and excluded > LIMIT, (
        "both readings are over the limit, and the record says so"
    )
    text = DOC.read_text()
    for key in (
        "baseline_lines",
        "extras_counted_total",
        "extras_excluded_total",
        "core_lines_added",
    ):
        assert f"{a[key]:,}" in text, f"the prose does not state {key} ({a[key]:,})"
    assert "already over" in text


def test_the_baseline_is_the_decisions_baseline():
    assert "15,029" in DECISIONS["PD-4"].read_text()
    assert "14,998" in DECISIONS["PD-4"].read_text()


def test_counts_by_location_are_recomputed(table, rows):
    got = Counter(r["location"] for r in rows)
    assert table["counts_by_location"] == dict(got)
    assert sum(got.values()) == len(rows)


# ---- R-2 ----------------------------------------------------------------------------------------------------


def test_every_dependency_is_justified_by_a_decision(table, rows):
    deps = table["dependencies"]
    names = [d["name"] for d in deps]
    assert len(names) == len(set(names))
    for d in deps:
        assert d["scope"] in SCOPES, f"{d['name']}: scope {d['scope']!r}"
        for k in ("range", "licence", "status"):
            assert d.get(k), f"{d['name']}: {k}"
        assert d["pd"] in DECISIONS, f"{d['name']}: {d['pd']!r}"
        assert d["name"] in DECISIONS[d["pd"]].read_text(), f"{d['name']} is not named in {d['pd']}"
    used = {n for r in rows for n in r.get("dependency", [])}
    assert used == set(names), f"unused or undeclared dependencies: {used ^ set(names)}"
    for r in rows:
        for n in r.get("dependency", []):
            dep = next(d for d in deps if d["name"] == n)
            assert dep["pd"] == r["pd"] or r["pd"] in dep.get("also_pd", []), f"{r['id']}: {n}"


def test_the_core_runtime_set_is_inside_pd8s_result(table, pd_yaml):
    core = {d["name"] for d in table["dependencies"] if d["scope"] == "core"}
    pd8 = DECISIONS["PD-8"].read_text()
    assert "none remain" in pd8 and pd_yaml["PD-8"]["core_runtime_deps_added"] == []
    pd8_result: set[str] = set()
    assert core <= pd8_result, f"core runtime dependencies beyond PD-8's result: {core}"
    for pd, y in pd_yaml.items():
        assert y["core_runtime_deps_added"] == [], f"{pd} adds a core runtime dependency"


def test_the_mcp_sdk_is_in_the_surface_not_the_core(table):
    mcp = next(d for d in table["dependencies"] if d["name"] == "mcp")
    assert mcp["scope"] == "surface" and mcp["pd"] == "PD-1"


def test_todays_core_dependencies_are_accounted_for(table):
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    today = {re.split(r"[<>=!~ ]", d, maxsplit=1)[0] for d in pyproject["project"]["dependencies"]}
    assert today == {"rdflib", "pyshacl"}
    by_name = {d["name"]: d for d in table["dependencies"]}
    for name in today:
        d = by_name[name]
        assert d["status"] in {"moved", "kept"} and d["pd"] == "PD-8"
        if d["status"] == "moved":
            assert d["scope"] == "extra:rdf"
        spec = next(x for x in pyproject["project"]["dependencies"] if x.startswith(name))
        assert d["range"] == spec[len(name) :], f"{name}: range {d['range']!r} against {spec!r}"


def test_the_extras_are_rdf_and_mongo(table):
    extras = {
        d["scope"].split(":")[1] for d in table["dependencies"] if d["scope"].startswith("extra:")
    }
    assert extras == {"rdf", "mongo"}
