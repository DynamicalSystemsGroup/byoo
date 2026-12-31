"""The component map (WP15-D1) is derived from the logical records and the physical decisions.

``notes/mission-2/physical/component-map.md`` ends with a ``component_map:`` yaml block. This test parses it and checks,
against the real files, WP15's R-1 (every board block, bound adapter, store and FA-1 addition has exactly one row, and
no row names an unknown logical item), R-2 (every dependency is justified by a decision record, the core's runtime set
is inside PD-8's result, and today's core dependencies are accounted for), R-3 (a thin-code row says why no import does
the job, the table's sums equal the decisions' yaml sums, and the arithmetic block is recomputed here) and R-6 (every
row traces to a logical item and a decision record, or to a default with a paragraph that exists).
"""

from __future__ import annotations

import builtins
import functools
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
LOGICAL = ROOT / "notes" / "mission-2" / "logical"
PHYSICAL = ROOT / "notes" / "mission-2" / "physical"
DOC = PHYSICAL / "component-map.md"
REPLACES = ROOT / "spec" / "physical" / "replaces.yaml"
REFERENCE = "b19acf7a"  # the M5 merge: the last state of the first mission's engine (WP18 R-6)
CORE_SRC = "src/byoo"
DECISIONS = {"-".join(p.name.split("-", 2)[:2]): p for p in PHYSICAL.glob("decisions/PD-*.md")}
LOCATIONS = {"core", "hookup", "adapter", "extra:rdf", "extra:mongo", "test", "image"}
# The four rows of the closing plan's concrete hookups: code outside the base that is not a pip extra.
HOOKUP_ROWS = {
    "adapter_sqlite": 100,
    "adapter_sysml": 400,
    "s-held-state": 120,
    "s-oracle-jobs": 35,
}
KINDS = {"import", "stdlib", "thin", "via"}
SCOPES = {"core", "adapter", "extra:rdf", "extra:mongo", "test", "build", "stdlib"}
BASES = {"block", "store", "adapter", "listing", "fa1", "cross"}
LIMIT = 14998
BASELINE = 15029


def _wc_l(data: bytes) -> int:
    """Newlines, as ``wc -l`` counts them."""
    return data.count(b"\n")


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


@functools.cache
def _engine() -> dict[str, bytes]:
    """The first mission's core at the reference commit: each ``.py`` under ``src/byoo``, by its path under it.

    Read from git (``git ls-tree``, ``git show``), so the checks need neither ``src/`` nor ``packages/`` on disk.
    """
    names = (
        _git("ls-tree", "-r", "-z", "--name-only", REFERENCE, "--", CORE_SRC).decode().split("\0")
    )
    return {
        n.removeprefix(CORE_SRC + "/"): _git("show", f"{REFERENCE}:{n}")
        for n in names
        if n.endswith(".py")
    }


def _core_lines() -> int:
    """The core's ``.py`` lines at the reference commit: this file's own sum of the files it reads from git."""
    return sum(_wc_l(data) for data in _engine().values())


def _core_lines_by_script() -> int:
    """The same figure as ``scripts/count_core.py`` reports it for ``--ref`` the reference commit."""
    spec = importlib.util.spec_from_file_location("count_core", ROOT / "scripts" / "count_core.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.count(mod.Tree(REFERENCE))["core_lines"]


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
            assert i["item"] in need, f"bound block {i['item']} is not one of the board's nineteen"
    for i in bd["closed_loop"]:
        if i["kind"] == "block":
            need[i["item"]] = "listing"
    for item in _fa1_items():
        need[item] = "fa1"
    return need


ADAPTERS = {"clock sensor"}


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
    assert len(_board_blocks()) == 19
    assert sum(1 for v in need.values() if v == "store") == 5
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
        elif r["basis"] == "adapter":
            assert lid in ADAPTERS, f"{r['id']}: unknown adapter {lid!r}"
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
            assert r.get("lines", 0) == r.get("adapter_lines", 0) == r.get("extra_lines", 0) == 0, (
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
            assert not (r.get("lines") or r.get("adapter_lines") or r.get("extra_lines"))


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
        if (
            r.get("lines")
            or r.get("adapter_lines")
            or r.get("extra_lines")
            or r.get("hookup_lines")
        ):
            assert r["kind"] != "via"
            assert r.get("why_not_import"), (
                f"{r['id']}: a row with lines says why no import does it"
            )


def test_sums_equal_the_decisions_yaml(rows, pd_yaml):
    for pd, y in pd_yaml.items():
        mine = [r for r in rows if r["pd"] == pd]
        assert sum(r.get("lines", 0) for r in mine) == y["thin_code_lines"], f"{pd}: core lines"
        assert sum(r.get("adapter_lines", 0) for r in mine) == y.get("adapter_lines", 0), (
            f"{pd}: adapter"
        )
        assert sum(r.get("extra_lines", 0) for r in mine) == y.get("extra_lines", 0), f"{pd}: extra"
        assert sum(r.get("hookup_lines", 0) for r in mine) == y.get("hookup_lines", 0), (
            f"{pd}: hookup"
        )


def test_lines_sit_where_the_row_lives(rows):
    for r in rows:
        if r.get("lines"):
            assert r["location"] == "core", f"{r['id']}: core lines on a {r['location']} row"
        if r.get("adapter_lines"):
            assert r["location"] in {"adapter", "image"}, f"{r['id']}: adapter lines elsewhere"
        if r.get("extra_lines"):
            assert r["location"].startswith("extra:"), f"{r['id']}: extra lines outside an extra"
        if r.get("hookup_lines"):
            assert r["location"] == "hookup", f"{r['id']}: hookup lines on a {r['location']} row"
            assert not r.get("lines"), f"{r['id']}: a hookup row carries no core lines"


def test_the_four_hookups_are_apart_from_the_core(rows, pd_yaml, table):
    """The ACE's call (28 Dec): a `hookup` location holds exactly the four rows; the pip extras stay as they were."""
    hooked = {r["id"]: r for r in rows if r["location"] == "hookup"}
    assert set(hooked) == set(HOOKUP_ROWS)
    for rid, n in HOOKUP_ROWS.items():
        assert hooked[rid].get("hookup_lines") == n and not hooked[rid].get("lines"), rid
    assert table["counts_by_location"]["hookup"] == 4
    # PD-6: 830 less adapter_sqlite 100 and adapter_sysml 400; PD-5: 155 = 120 + 35 (50+25+30+15, and 35)
    assert pd_yaml["PD-6"]["thin_code_lines"] == 830 - 100 - 400 == 330
    assert pd_yaml["PD-6"]["hookup_lines"] == 100 + 400
    assert pd_yaml["PD-5"]["thin_code_lines"] == 155 - 120 - 35 == 0
    assert pd_yaml["PD-5"]["hookup_lines"] == 50 + 25 + 30 + 15 + 35 == 120 + 35
    # the extras are the pip extras: `extra:` keeps meaning a pip extra, and no row is `extra:hookups`
    assert {r["location"] for r in rows if r["location"].startswith("extra:")} == {
        "extra:rdf",
        "extra:mongo",
    }
    assert {r["id"]: r["extra_lines"] for r in rows if r.get("extra_lines")} == {
        "adapter_rdf": 170,
        "adapter_mongo": 120,
        "rdf_representation": 1045,
    }


def test_the_adapter_contract_row_has_no_retired_name_in_its_id(rows):
    ids = {r["id"] for r in rows}
    assert "adapter_contract" in ids and "adapter_flight" not in ids
    r = next(r for r in rows if r["id"] == "adapter_contract")
    assert r["lines"] == 330 and r["location"] == "core" and r["pd"] == "PD-6"
    assert "estimate not revisited by the carve" in r["reason"] + r["why_not_import"]
    for other in rows:
        assert "adapter_flight" not in other.get("realised_by", [])
    assert "adapter_flight" not in REPLACES.read_text() and "adapter_flight" not in DOC.read_text()


def test_the_arithmetic_is_recomputed(table, rows, pd_yaml):
    a = table["arithmetic"]
    core = sum(y["thin_code_lines"] for y in pd_yaml.values())
    adapter = sum(y.get("adapter_lines", 0) for y in pd_yaml.values())
    extra = sum(y.get("extra_lines", 0) for y in pd_yaml.values())
    hookups = sum(y.get("hookup_lines", 0) for y in pd_yaml.values())
    moved = sum(r.get("extra_lines", 0) for r in rows if r.get("moved"))
    new_extra = extra - moved
    assert hookups == sum(r.get("hookup_lines", 0) for r in rows) == 500 + 155
    assert core == 1665 - hookups == 1010
    assert a["hookup_lines"] == hookups
    assert a["baseline_lines"] == BASELINE
    assert a["limit_lines"] == LIMIT
    assert a["baseline_over_limit"] == BASELINE - LIMIT == 31
    assert a["core_lines_added"] == core == sum(r.get("lines", 0) for r in rows)
    assert a["adapter_lines"] == adapter
    assert a["extra_lines_new"] == new_extra
    assert a["extra_lines_moved"] == moved
    counted = BASELINE + core + hookups + new_extra
    excluded = BASELINE - moved + core + hookups
    assert a["extras_counted_total"] == counted == 16_984
    assert a["extras_excluded_total"] == excluded == 15_649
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
        "hookup_lines",
    ):
        assert f"{a[key]:,}" in text, f"the prose does not state {key} ({a[key]:,})"
    assert "already over" in text


def test_the_reckoning_shows_core_hookups_and_extras_apart_and_rules_on_nothing():
    """Section 3 (scope D-5): each part against the limit; beside the estimates that stand, what the plan folds."""
    text = DOC.read_text()
    section = text.split("## 3. Summary")[1].split("\n## ")[0]
    assert "b19acf7a" in section and "15,029" in section and "scripts/count_core.py" in section
    assert (
        "MISSION-3.md R-12" in section
        and "imports no library of a representation, an adapter" in section
    )
    for part in ("core", "hookups", "extras"):
        assert re.search(rf"^\| {part}\b[^\n]*14,998", section, re.IGNORECASE | re.MULTILINE), part
    # the four estimates stand as stated, each with what the closing plan folds or removes, never subtracted
    for figure, what in (
        ("330", "folds into the one `bind`"),
        ("65", "goes once RDF leaves the core"),
        ("500", "hookups outside the base"),
        ("155", "behind an in-memory default"),
    ):
        assert figure in section and what in section, (figure, what)
    assert "estimate not revisited by the carve" in section
    assert "the chief engineer's open item" in section
    assert not re.search(r"flight|simulator", text, re.IGNORECASE)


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


def test_each_licence_and_range_occurs_in_the_named_record(table):
    """A licence or range is checked against the decision's text, not against this generator's own output."""
    for d in table["dependencies"]:
        text = DECISIONS[d["pd"]].read_text()
        for pd in d.get("also_pd", []):
            text += DECISIONS[pd].read_text()
        if "not re-verified" in d["licence"]:
            continue
        licence = d["licence"].split(" (")[0]
        assert licence in text, f"{d['name']}: licence {licence!r} is not in {d['pd']}"
        if not d["range"].startswith("transitive"):
            assert d["range"] in text, f"{d['name']}: range {d['range']!r} is not in {d['pd']}"


def test_the_core_runtime_set_is_inside_pd8s_result(table, pd_yaml):
    core = {d["name"] for d in table["dependencies"] if d["scope"] == "core"}
    pd8 = DECISIONS["PD-8"].read_text()
    assert "none remain" in pd8 and pd_yaml["PD-8"]["core_runtime_deps_added"] == []
    pd8_result: set[str] = set()
    assert core <= pd8_result, f"core runtime dependencies beyond PD-8's result: {core}"
    for pd, y in pd_yaml.items():
        assert y["core_runtime_deps_added"] == [], f"{pd} adds a core runtime dependency"


def test_the_mcp_sdk_is_in_the_adapter_not_the_core(table):
    mcp = next(d for d in table["dependencies"] if d["name"] == "mcp")
    assert mcp["scope"] == "adapter" and mcp["pd"] == "PD-1"


def test_todays_core_dependencies_are_accounted_for(table):
    # the first mission's core dependencies: the root pyproject.toml at the reference commit (WP18: the working
    # tree's no longer lists them)
    pyproject = tomllib.loads(_git("show", f"{REFERENCE}:pyproject.toml").decode())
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


# ---- R-12 net size (WP15-Ua) --------------------------------------------------------------------------------

COUNTED_CERTAINTIES = {
    "firm": {"firm"},
    "firm_plus_likely": {"firm", "likely"},
    "all": {"firm", "likely", "possible"},
}
READINGS = ("extras_counted", "extras_excluded")


@pytest.fixture(scope="module")
def replaces() -> dict:
    return yaml.safe_load(REPLACES.read_text())


def _modules(replaces: dict):
    for entry in replaces["replaces"]:
        for m in entry["modules"]:
            yield entry, m


def test_replaces_data_names_real_files_with_real_line_counts(replaces):
    for entry, m in _modules(replaces):
        assert m["path"] in _engine(), f"{m['path']}: not under src/byoo at {REFERENCE}"
        assert m["lines"] == _wc_l(_engine()[m["path"]]), f"{m['path']}: stale line count"
        assert m["certainty"] in COUNTED_CERTAINTIES["all"], (
            f"{m['path']}: certainty {m['certainty']!r}"
        )
    for k in replaces["kept_unreplaced"]:
        assert k["lines"] == _wc_l(_engine()[k["path"]]), f"{k['path']}: stale line count"


def test_no_module_is_claimed_twice(replaces):
    paths = [m["path"] for _, m in _modules(replaces)] + [
        k["path"] for k in replaces["kept_unreplaced"]
    ]
    dupes = [p for p, n in Counter(paths).items() if n > 1]
    assert not dupes, f"claimed or kept more than once: {dupes}"


def test_replaced_plus_kept_is_the_core_as_the_script_counts_it(replaces):
    replaced = sum(m["lines"] for _, m in _modules(replaces))
    kept = sum(k["lines"] for k in replaces["kept_unreplaced"])
    assert replaced + kept == _core_lines() == _core_lines_by_script() == BASELINE
    assert kept == replaces["verification"]["sum_kept"]
    assert replaced == replaces["verification"]["sum_claimed"]
    in_engine = set(_engine())
    listed = {m["path"] for _, m in _modules(replaces)} | {
        k["path"] for k in replaces["kept_unreplaced"]
    }
    assert listed == in_engine, (
        f"every .py under src/byoo at {REFERENCE} is claimed or kept exactly once"
    )


def test_every_replaces_component_is_a_row_of_the_map(replaces, rows):
    ids = {r["id"] for r in rows}
    comps = [e["component"] for e in replaces["replaces"]]
    assert len(comps) == len(set(comps))
    for e in replaces["replaces"]:
        assert e["component"] in ids, f"{e['component']!r} is not a row id of the map"
        row = next(r for r in rows if r["id"] == e["component"])
        assert e["pd"] == row["pd"], f"{e['component']}: pd {e['pd']} against {row['pd']}"
        # `adds_core`: the lines the component adds to `src/byoo`, whether the base's own or a hookup's
        added = row.get("lines", 0) + row.get("hookup_lines", 0)
        assert e["adds_core"] == added, f"{e['component']}: adds_core"


def _removed(replaces: dict, certainty_counted: str) -> int:
    """Lines the counted certainties remove; a moved module's lines are moved, not removed, so they are left out."""
    return sum(
        m["lines"]
        for e, m in _modules(replaces)
        if "moved" not in e and m["certainty"] in COUNTED_CERTAINTIES[certainty_counted]
    )


def _net(replaces: dict, pd_yaml: dict, rows: list[dict]) -> dict:
    core = sum(y["thin_code_lines"] for y in pd_yaml.values())
    extra = sum(y.get("extra_lines", 0) for y in pd_yaml.values())
    hookups = sum(y.get("hookup_lines", 0) for y in pd_yaml.values())
    moved = sum(r.get("extra_lines", 0) for r in rows if r.get("moved"))
    out = {}
    for certainty_counted in COUNTED_CERTAINTIES:
        rem = _removed(replaces, certainty_counted)
        out[("extras_counted", certainty_counted)] = (
            BASELINE + core + hookups + (extra - moved) - rem,
            rem,
        )
        out[("extras_excluded", certainty_counted)] = (BASELINE - moved + core + hookups - rem, rem)
    return out


def test_the_moved_modules_sum_to_the_maps_moved_figure(replaces, rows):
    moved = sum(r.get("extra_lines", 0) for r in rows if r.get("moved"))
    entry = next(e for e in replaces["replaces"] if "moved" in e)
    assert entry["moved"] == moved == sum(m["moves_lines"] for m in entry["modules"])


def test_the_net_table_is_recomputed(table, replaces, rows, pd_yaml):
    net = table["net_size"]
    want = _net(replaces, pd_yaml, rows)
    got = {(n["reading"], n["certainty_counted"]): n for n in net["figures"]}
    assert set(got) == set(want) and len(net["figures"]) == 6
    for key, (total, removed) in want.items():
        assert got[key]["removed"] == removed, key
        assert got[key]["total"] == total, key
        assert got[key]["gap_to_limit"] == total - LIMIT, key
    # the analyst's own summary agrees with the recomputation
    s = replaces["summary"]
    assert s["net_firm_only"]["extras_counted"] == want[("extras_counted", "firm")][0]
    assert s["net_all"]["extras_excluded"] == want[("extras_excluded", "all")][0]
    assert (
        s["net_firm_plus_likely"]["extras_counted"]
        == want[("extras_counted", "firm_plus_likely")][0]
    )


def test_the_net_table_is_in_the_prose_and_does_not_hide_an_overrun(table, replaces, rows, pd_yaml):
    text = DOC.read_text()
    assert "## 4. R-12 net core size" in text
    section = text.split("## 4. R-12 net core size")[1].split("\n## ")[0]
    for (reading, certainty_counted), (total, removed) in _net(replaces, pd_yaml, rows).items():
        assert f"{total:,}" in section, (
            f"the table does not state {reading}/{certainty_counted} total {total:,}"
        )
        gap = total - LIMIT
        assert (f"+{gap:,}" if gap > 0 else f"{gap:,}".replace("-", "\u2212")) in section
        met = gap <= 0
        line = next(ln for ln in section.splitlines() if f"| {total:,} |" in ln)
        assert ("meets" if met else "over") in line
    assert section.count("far below") == 1 and 'Nothing is claimed "far below"' in section
    assert all(
        n["certainty_counted"] != "firm"
        for n in table["net_size"]["figures"]
        if n["gap_to_limit"] <= 0
    )
    assert "no record estimates them" in section
    assert f"{sum(k['lines'] for k in replaces['kept_unreplaced']):,}" in section
    assert "chief engineer" in section
    assert "do not meet" in section or "does not meet" in section


def test_the_map_table_carries_a_replaces_column(replaces):
    section = DOC.read_text().split("## 2. The map")[1].split("## 3.")[0]
    assert "| Replaces |" in section
    for e, m in _modules(replaces):
        row_line = next(
            ln for ln in section.splitlines() if ln.startswith(f"| `{e['component']}` |")
        )
        assert f"`{m['path']}` {m['lines']} ({m['certainty']})" in row_line


def test_the_replaces_data_is_in_the_machine_table(table, replaces):
    assert table["replaces"] == replaces["replaces"]
    assert table["kept_unreplaced"] == replaces["kept_unreplaced"]


def test_the_generator_check_passes():
    from physical import component_map

    assert component_map.main(["--check"]) == 0


# ---- WP15-Uf: the review's findings --------------------------------------------------------------------------

UNQUANTIFIED = {"step/state.py"}
OVERCLAIMED = {
    "tiers/ledger.py",
    "tiers/memory.py",
    "records/ledger.py",
    "step/records_port.py",
    "process/permission.py",
    "records/batch.py",
}


def test_a_likely_removal_has_a_decision_record_basis(replaces):
    """Likely needs a PD-level basis; the audit alone (or a PD silent on the module) is only possible."""
    for entry, m in _modules(replaces):
        if m["certainty"] == "likely":
            assert re.search(r"PD-\d+[^.]*\b(names|states|says|line \d+)", m["why"]), m["path"]
        assert not (m["path"] in OVERCLAIMED and m["certainty"] != "possible"), m["path"]


def test_audit_kept_and_hardening_modules_are_not_subtracted(replaces):
    claimed = {m["path"] for _, m in _modules(replaces)}
    assert "records/reconcile.py" not in claimed
    kept = {k["path"]: k for k in replaces["kept_unreplaced"]}
    assert kept["records/reconcile.py"]["audit_verdict"] == "block"
    assert "step/state.py" not in claimed
    assert kept["step/state.py"].get("unquantified") is True
    assert UNQUANTIFIED <= {p for p, k in kept.items() if k.get("unquantified")}


def test_the_prose_states_which_readings_meet_and_the_firm_gap(table, replaces, rows, pd_yaml):
    section = DOC.read_text().split("## 4. R-12 net core size")[1].split("\n## ")[0]
    net = _net(replaces, pd_yaml, rows)
    met = sum(1 for total, _ in net.values() if total <= LIMIT)
    assert f"met in {met} of the six" in section
    for reading in READINGS:
        gap = net[(reading, "firm")][0] - LIMIT
        assert f"+{gap:,}" in section.split("On the firm basis")[1]
    assert "over the limit in both readings" in section
    assert "unquantified" in section and "`step/state.py`" in section


def test_canonical_hash_names_one_new_core_dependency(rows):
    r = next(r for r in rows if r["id"] == "canonical_hash")
    assert "third" not in r["why_not_import"]
    assert (
        "one new core runtime dependency" in r["why_not_import"] and "PD-3" in r["why_not_import"]
    )


def test_the_adapter_pydantic_import_is_said_to_be_transitive(rows):
    r = next(r for r in rows if r["id"] == "wire_schema_builder")
    assert "transitive" in r["note"] and "pyproject" in r["note"]


def test_the_sysml_licence_cell_separates_the_specification_from_the_code_licence(rows):
    r = next(r for r in rows if r["id"] == "adapter_sysml")
    assert "OMG Systems Modeling API 1.0, PSF" not in r["licence"]
    assert "spec: OMG Systems Modeling API 1.0" in r["licence"] and "PSF" in r["licence"]


# ---- WP18-U1: the engine is read at the reference commit, not from the working tree ------------------------------


class _WorkingTreeRead(AssertionError):
    """Raised when a check reads ``src/`` or ``packages/`` from disk."""


@pytest.fixture
def no_engine_on_disk(monkeypatch):
    """Make ``src/`` and ``packages/`` of the working tree unreadable for the test (nothing is moved or deleted)."""
    blocked = tuple(str(ROOT / d) for d in ("src", "packages"))

    def guard(real):
        def wrapper(path, *args, **kw):
            if isinstance(path, (str, bytes, os.PathLike)):
                p = os.path.abspath(os.fsdecode(path))
                if any(p == b or p.startswith(b + os.sep) for b in blocked):
                    raise _WorkingTreeRead(f"read from the working tree: {p}")
            return real(path, *args, **kw)

        return wrapper

    for owner, name in (
        (os, "stat"),
        (os, "lstat"),
        (os, "scandir"),
        (os, "listdir"),
        (builtins, "open"),
        (io, "open"),
    ):
        monkeypatch.setattr(owner, name, guard(getattr(owner, name)))


def test_the_engine_checks_hold_with_the_working_tree_engine_unreadable(
    replaces, no_engine_on_disk
):
    _engine.cache_clear()  # an earlier test may have filled the cache; the guard must see the read itself
    test_replaces_data_names_real_files_with_real_line_counts(replaces)
    test_no_module_is_claimed_twice(replaces)
    test_replaced_plus_kept_is_the_core_as_the_script_counts_it(replaces)
    _engine()  # put the engine back in the cache for the tests that follow


def test_the_generator_needs_neither_src_nor_packages(tmp_path):
    """Generated in a root that holds only the specification and the records, the map is the committed one."""
    shutil.copytree(
        ROOT / "spec" / "physical",
        tmp_path / "spec" / "physical",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    shutil.copytree(
        PHYSICAL,
        tmp_path / "notes" / "mission-2" / "physical",
        ignore=shutil.ignore_patterns("component-map.md"),
    )
    assert not (tmp_path / "src").exists() and not (tmp_path / "packages").exists()
    done = subprocess.run(
        [sys.executable, "-m", "physical.component_map"],
        check=False,
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": str(tmp_path / "spec")},
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stderr
    generated = tmp_path / "notes" / "mission-2" / "physical" / "component-map.md"
    assert generated.read_bytes() == DOC.read_bytes()
