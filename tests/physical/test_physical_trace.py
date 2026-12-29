"""The trace (WP15-D7, R-5, R-6) accounts for every handed-on item and every physical item.

``notes/mission-2/physical/trace.md`` holds two tables and one yaml block (``trace:``). The yaml is the source of truth;
the tables repeat its ids. This test finds the handed-on items itself, by scanning ``boundaries.md`` (section 7's
table and bullets and its two named paragraphs, section 5's K-5, section 8's flagged list), ``deployment.md``
(section 9's gaps) and the ``serves`` lists of the decision records, and checks that

* each is in the table exactly once, with a valid disposition and a reason;
* ``settled`` cites an existing decision whose ``serves`` includes the id; ``carried`` names a package;
  ``proposed-revision`` names a listed D-8 proposal, which a decision record raises;
* every decision record, and every process of deployment.md, traces to at least one existing id, none orphaned;
* every row of component-map.md is in table B (``map:<id>``) and traces to an id its decision record serves, to a
  logical item that exists, or is a default row with its paragraph;
* a ``carried`` target is a package that exists; a proposed revision's target is in table A2 and the record that
  raises it names its subject.

Items that no scan of ``boundaries.md`` section 7 or 8 finds are found by their own scans: a custodian or command
contract marked physical level, a requirement that says "at the physical level", and the ids WP14d's ruling hands
to the physical level. A handed-on entry quoted from a decision's ``serves`` as free text keeps that text in
``source_text``; its ``id`` is a short alias.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
MISSION = ROOT / "notes" / "mission-2"
PHYSICAL = MISSION / "physical"
TRACE = PHYSICAL / "trace.md"
BOUNDARIES = MISSION / "logical" / "boundaries.md"
DEPLOYMENT = PHYSICAL / "deployment.md"
DISPOSITIONS = {"settled", "settled-logical", "carried", "proposed-revision"}
WORK = ROOT / "work-packages"
ID_LIKE = re.compile(
    r"^(LR-\d+|7\.3-row-\d+|P-\d+|K-\d+|C-B\d+\.\d+|WP13-D\d+|LB\d+|CN-\d+|OB\d+)$"
)
HANDED_ON_FORM = re.compile(r"^(7\.3-row-\d+|P-\d+|WP13-D\d+)$")
# Settled at the logical level with nothing for the physical level to add (the boundaries record says so).
LOGICAL_ONLY_FLAGS = {"flag-3", "flag-6"}
# Mission D-2's open items (WP15 R-5), each resolved to the id that carries it.
OPEN_ITEMS = {
    "predecessor link": "7.3-row-4",
    "wire format and encoding": "7.3-row-9",
    "hash byte form": "7.3-row-5",
    "storage keys, indexes and retention": "log-partition",
    "transport of declarations": "7.3-row-8",
    "batching": "7.3-row-11",
    "job tickets": "P-4",
    "command's views": "flag-5",
    "spec 7.3 row 4": "7.3-row-4",
    "spec 7.3 row 9": "7.3-row-9",
    "the MCP SDK line and the envelope": "WP13-D4",
    "the parameterised listing form": "7.3-row-3",
    "rules versions published and refused": "K-5",
    "the clock sensor's physical source": "flag-7",
    "rules versions: the refusal (WP14d ruling 5, LR-17)": "LR-17",
    "rules versions: published and refused (WP14d ruling 5, K-5)": "K-5",
    "rules versions: a past entry keeps its version (WP14d ruling 5, C-6)": "C-6",
    "the schema version (WP14d ruling 5)": "7.3-row-5",
    "the clock-guard exception (boundaries.md section 8, flag 8)": "P-1",
    "acceptable-range staleness (boundaries.md section 8, flag 9)": "P-2",
    "listing reads of a stateful source (boundaries.md section 8, flag 10)": "P-3",
}
# Section 7's two named paragraphs, by their bold lead-in.
NAMED_PARAGRAPHS = {
    "**The metric version's source.**": "metric-version-source",
    "**The log's partition.**": "log-partition",
}


def _literal(row: dict) -> str:
    """The text a source record uses for a row: its ``source_text`` when it is a quoted reference, else its id."""
    return str(row.get("source_text", row["id"]))


# The scope files `_packages` reads: Mission 2's packages, the ones the trace's "carried" rows and the
# breakdown can name. Pinned, so that a file that goes missing fails the test instead of shrinking the set
# of known packages. (At P the glob `WP*-scope-of-work.md` also read the first mission's 22 scope files;
# the trace cites none of them: it carries items to WP14d, WP17 and phase-4 only. WP18's scope file, and
# those of later missions, are not read.)
SCOPE_PACKAGES = ("WP10", "WP11", "WP12", "WP13", "WP14", "WP14b", "WP14c", "WP14d", "WP15")


def _scope_files() -> list[Path]:
    return [WORK / f"{package}-scope-of-work.md" for package in SCOPE_PACKAGES]


def _packages() -> set[str]:
    """Packages that exist: a pinned scope-of-work file, or a package the breakdown names, and the literal phase-4."""
    found = {
        m.group(1)
        for p in _scope_files()
        if p.is_file() and (m := re.match(r"(WP\d+[a-z]?)-", p.name))
    }
    breakdown = (WORK / "MISSION-2-breakdown.md").read_text(encoding="utf-8")
    found |= set(re.findall(r"\bWP\d+[a-z]?\b", breakdown))
    return found | {"phase-4"}


def _section(text: str, heading: str) -> str:
    start = text.index(heading)
    nxt = re.search(r"^## ", text[start + len(heading) :], re.MULTILINE)
    return text[start : start + len(heading) + nxt.start()] if nxt else text[start:]


def _yaml_block(text: str) -> dict:
    blocks = re.findall(r"```yaml\n(.*?)```", text, re.DOTALL)
    assert blocks, "no yaml block"
    return yaml.safe_load(blocks[-1])["trace"]


def _decisions() -> dict[str, Path]:
    out = {}
    for path in sorted((PHYSICAL / "decisions").glob("PD-*.md")):
        parts = path.name.split("-", 2)
        out[f"{parts[0]}-{parts[1]}"] = path
    return out


def _pd_info(path: Path) -> tuple[list[str], str]:
    """Return a record's ``serves`` list and its trace lines as one text."""
    text = path.read_text(encoding="utf-8")
    block = re.findall(r"```yaml\n(decision:.*?)```", text, re.DOTALL)
    serves = yaml.safe_load(block[-1])["serves"]
    lines = re.findall(r"^\s*(?:- )?((?:logical|handed-on): .*)$", text, re.MULTILINE)
    return [str(s) for s in serves], "\n".join(lines)


def _is_handed_on(ident: str, trace_lines: str) -> bool:
    if HANDED_ON_FORM.match(ident):
        return True
    return any(line.startswith("handed-on:") and ident in line for line in trace_lines.splitlines())


@pytest.fixture(scope="module")
def trace() -> dict:
    assert TRACE.exists(), f"{TRACE} is missing"
    return _yaml_block(TRACE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def serving() -> dict[str, dict]:
    out = {}
    for pd, path in _decisions().items():
        serves, lines = _pd_info(path)
        out[pd] = {"serves": serves, "lines": lines, "text": path.read_text(encoding="utf-8")}
    return out


def _scanned_handed_on(serving: dict[str, dict]) -> set[str]:
    text = BOUNDARIES.read_text(encoding="utf-8")
    s7 = _section(text, "## 7. Settled")
    ids = {f"7.3-row-{n}" for n in re.findall(r"^\| (\d+) \|", s7, re.MULTILINE)}
    ids |= set(re.findall(r"^- \*\*(P-\d+)\.", s7, re.MULTILINE))
    for lead, ident in NAMED_PARAGRAPHS.items():
        assert lead in s7, f"boundaries.md section 7 lost {lead}"
        ids.add(ident)
    # A contract the record marks physical level (section 4's C-n, section 5's K-n), found by its own scan.
    contracts = set(re.findall(r"^- ([CK]-\d+)\. .*physical level", text, re.MULTILINE))
    assert {"C-6", "K-5"} <= contracts, f"boundaries.md lost a physical-level contract: {contracts}"
    ids |= contracts
    # A requirement whose statement says the refusal or the choice is "at the physical level".
    requirements = (MISSION / "logical" / "requirements.md").read_text(encoding="utf-8")
    ids |= {
        m.group(1)
        for m in re.finditer(r"^\| (LR-\d+) \| ([^|]*) \|", requirements, re.MULTILINE)
        if "at the physical level" in m.group(2)
    }
    # The ids WP14d's ruling lists for the physical level.
    ruling = re.search(
        r"Policy versions \(([^)]*)\)[^;]*listed for the physical level",
        (WORK / "WP14d-decisions.md").read_text(encoding="utf-8"),
    )
    assert ruling, (
        "WP14d-decisions.md lost the ruling that lists policy versions for the physical level"
    )
    ids |= set(re.findall(r"\b(?:LR|K|C)-\d+\b", ruling.group(1)))
    s8 = _section(text, "## 8. Flagged")
    ids |= {f"flag-{n}" for n in re.findall(r"^(\d+)\. ", s8, re.MULTILINE)}
    s9 = _section(DEPLOYMENT.read_text(encoding="utf-8"), "## 9. Gaps")
    ids |= {f"gap-{n}" for n in re.findall(r"^(\d+)\. ", s9, re.MULTILINE)}
    for info in serving.values():
        for ident in info["serves"]:
            if _is_handed_on(ident, info["lines"]):
                ids.add(ident)
    return ids


def _logical_exists(ident: str) -> bool:
    ident = re.sub(r"\s*\(.*\)$", "", ident)
    corpus = list((MISSION / "logical").glob("*.md")) + list((MISSION / "logical").glob("*.y*ml"))
    corpus += list((MISSION / "architecture").rglob("*.md"))
    pattern = re.compile(r"(?<![\w.-])" + re.escape(ident) + r"(?![\w-])")
    return any(pattern.search(p.read_text(encoding="utf-8")) for p in corpus)


def _by_id(rows: list[dict]) -> dict[str, dict]:
    ids = [str(r["id"]) for r in rows]
    dup = {i for i in ids if ids.count(i) > 1}
    assert not dup, f"ids repeated: {sorted(dup)}"
    return {str(r["id"]): r for r in rows}


def _handed(trace: dict) -> dict[str, dict]:
    """The handed-on table keyed by the text the source records use (the id, or ``source_text``)."""
    _by_id(trace["handed_on"])
    literals = [_literal(r) for r in trace["handed_on"]]
    dup = {i for i in literals if literals.count(i) > 1}
    assert not dup, f"handed-on items repeated: {sorted(dup)}"
    return {_literal(r): r for r in trace["handed_on"]}


def _map_rows() -> list[dict]:
    text = (PHYSICAL / "component-map.md").read_text(encoding="utf-8")
    block = re.findall(r"```yaml\n(component_map:.*?)```", text, re.DOTALL)
    return yaml.safe_load(block[-1])["component_map"]["rows"]


def test_every_handed_on_item_is_in_the_table_exactly_once(trace, serving):
    table = _handed(trace)
    scanned = _scanned_handed_on(serving)
    assert scanned - set(table) == set(), f"not traced: {sorted(scanned - set(table))}"
    assert set(table) - scanned == set(), f"not handed on: {sorted(set(table) - scanned)}"


def test_mission_open_items_resolve_to_settled_or_carried(trace, serving):
    table = _handed(trace)
    scanned = _scanned_handed_on(serving)
    for name, ident in OPEN_ITEMS.items():
        assert ident in scanned, f"{name}: {ident} is no longer handed on by the source records"
        assert ident in table, f"{name}: {ident} missing"
        assert table[ident]["disposition"] in {"settled", "carried"}, name


def test_a_quoted_reference_keeps_its_text_and_has_a_short_alias(trace):
    for row in trace["handed_on"]:
        if "source_text" in row:
            assert row["source_text"] != row["id"]
            assert len(str(row["id"])) <= 40 and " " not in str(row["id"]), row["id"]
        else:
            assert " " not in str(row["id"]), (
                f"{row['id']!r} is free text: give it an alias and source_text"
            )


def test_every_pinned_scope_file_exists_and_names_its_package():
    missing = [p.name for p in _scope_files() if not p.is_file()]
    assert missing == [], f"scope files the trace reads are missing: {missing}"
    assert {p.name for p in _scope_files()} == {f"{n}-scope-of-work.md" for n in SCOPE_PACKAGES}
    assert set(SCOPE_PACKAGES) <= _packages()


def test_each_disposition_is_valid_and_reasoned(trace, serving):
    proposals = _by_id(trace["d8_proposals"])
    packages = _packages()
    boundaries = BOUNDARIES.read_text(encoding="utf-8")
    for ident, row in _handed(trace).items():
        disposition = row["disposition"]
        assert disposition in DISPOSITIONS, f"{ident}: {disposition}"
        assert str(row.get("reason", "")).strip(), f"{ident}: no reason"
        if disposition == "settled":
            pd = row["pd"]
            assert pd in serving, f"{ident}: {pd} is not a decision record"
            if ident in NAMED_PARAGRAPHS.values():
                # A named paragraph has no id of its own; the record's Traces cite its heading.
                lead = next(k for k, v in NAMED_PARAGRAPHS.items() if v == ident)
                heading = lead.strip("*.").replace("The ", "", 1)
                assert heading in serving[pd]["lines"], f"{ident}: {pd} does not cite {heading!r}"
            else:
                # A flagged item or gap may settle through the item it repeats, named in ``via``.
                served = row.get("via", ident)
                assert served in serving[pd]["serves"], f"{ident}: {pd} does not serve {served}"
        elif disposition == "carried":
            assert row["to"] in packages, f"{ident}: carried to {row.get('to')!r}, not a package"
        elif disposition == "proposed-revision":
            assert row["d8"] in proposals, f"{ident}: {row.get('d8')} is not a D-8 proposal"
        else:
            if ident.startswith("7.3-row-"):
                line = re.search(rf"^\| {ident.rsplit('-', 1)[1]} \|.*$", boundaries, re.MULTILINE)
                assert line and "settled here" in line.group(0), ident
            else:
                assert ident in LOGICAL_ONLY_FLAGS | {"metric-version-source"}, ident


def test_d8_proposals_are_raised_by_a_decision_record(trace, serving):
    for ident, row in _by_id(trace["d8_proposals"]).items():
        assert str(row["what"]).strip(), ident
        raw = row.get("subject", "")
        subjects = [raw] if isinstance(raw, str) else list(raw)
        subjects = [s.strip().lower() for s in subjects if str(s).strip()]
        assert subjects, f"{ident}: no subject"
        for pd in row["origin"]:
            assert pd in serving, f"{ident}: {pd}"
            text = serving[pd]["text"]
            assert "D-8" in text, f"{ident}: {pd} does not mention D-8"
            assert any(s in text.lower() for s in subjects), (
                f"{ident}: {pd} never mentions {subjects}"
            )


def test_every_decision_record_traces_to_an_existing_item(trace, serving):
    table = _by_id(trace["physical"])
    handed_on = set(_handed(trace))
    for pd, info in serving.items():
        assert pd in table, f"{pd} is not in the physical table"
        traces = [str(t) for t in table[pd]["traces"]]
        assert traces, f"{pd} is orphaned"
        assert set(info["serves"]) <= set(traces), f"{pd}: serves not all traced"
        for ident in traces:
            assert ident in handed_on or _logical_exists(ident), f"{pd}: {ident} does not exist"
        for ident in info["serves"]:
            assert ident in info["lines"], f"{pd}: serves {ident!r} is not in its Traces"
        # An id the record's Traces cite as handed on is traced even when its yaml ``serves`` omits it.
        for cited in re.findall(r"^handed-on: (\S+)", info["lines"], re.MULTILINE):
            if cited in handed_on:
                assert cited in traces, (
                    f"{pd}: Traces cite handed-on {cited} but the table does not"
                )


def test_serves_and_traces_agree_on_handed_on_ids(trace, serving):
    handed_on = set(_handed(trace))
    for pd, info in serving.items():
        cited = re.findall(r"^handed-on: (\S+)", info["lines"], re.MULTILINE)
        missing = [c for c in cited if c in handed_on and c not in info["serves"]]
        assert not missing, f"{pd}: Traces cite handed-on {missing} but its serves omits them"


def test_every_deployment_process_traces_to_decision_records(trace, serving):
    table = _by_id(trace["physical"])
    block = re.findall(
        r"```yaml\n(deployment:.*?)```", DEPLOYMENT.read_text(encoding="utf-8"), re.DOTALL
    )
    procs = yaml.safe_load(block[-1])["deployment"]["processes"]
    for proc in procs:
        key = f"deployment:{proc['id']}"
        assert key in table, f"{key} is not traced"
        assert sorted(table[key]["traces"]) == sorted(proc["pd"]), key
        assert set(table[key]["traces"]) <= set(serving), key
    expected = {f"deployment:{p['id']}" for p in procs} | set(serving)
    expected |= {f"map:{r['id']}" for r in _map_rows()}
    extra = set(table) - expected
    assert not extra, f"traced but unknown: {sorted(extra)}"


def test_every_component_map_row_traces_to_something_that_exists(trace, serving):
    table = _by_id(trace["physical"])
    handed_on = set(_handed(trace))
    rows = _map_rows()
    assert len(rows) > 50
    for r in rows:
        key = f"map:{r['id']}"
        assert key in table, f"{key} is not in table B"
        entry = table[key]
        assert entry["pd"] == r["pd"] and entry["logical"] == r["logical"], key
        traces = [str(t) for t in entry["traces"]]
        assert traces, f"{key} traces to nothing"
        logical = str(r["logical"])
        if r["pd"] == "default":
            # A default row names its paragraph, and that file exists with its heading.
            ref = str(r.get("default_ref") or entry.get("default_ref", ""))
            path, _, anchor = ref.partition("#")
            assert (ROOT / path).exists(), f"{key}: default_ref {ref!r} names no file"
            assert entry.get("default_ref") == ref, f"{key}: the row lost its paragraph"
            assert anchor, f"{key}: no paragraph"
        else:
            assert r["pd"] in serving, f"{key}: {r['pd']} is not a decision record"
        if ID_LIKE.match(logical):
            if (
                r["pd"] != "default"
                and logical in serving[r["pd"]]["serves"]
                or logical in handed_on
                and r["pd"] == "default"
            ):
                assert traces == [logical], key
            else:
                # The map cites an id its record does not serve: the trace holds the links the record does serve.
                assert entry.get("note"), (
                    f"{key}: {logical} is not served by {r['pd']} and the row is not flagged"
                )
                assert _logical_exists(logical), (
                    f"{key}: {logical} exists nowhere in the logical records"
                )
                assert all(t in serving[r["pd"]]["serves"] for t in traces), key
        else:
            assert _logical_exists(logical) or logical in handed_on, (
                f"{key}: {logical!r} exists nowhere"
            )
            assert traces == [logical], key


def test_the_tables_repeat_the_yaml(trace):
    text = TRACE.read_text(encoding="utf-8")
    first_cells = set(re.findall(r"^\| `([^`]+)` \|", text, re.MULTILINE))
    ids = {str(r["id"]) for r in trace["handed_on"]}
    ids |= {str(r["id"]) for r in trace["d8_proposals"]}
    ids |= {str(r["id"]) for r in trace["physical"]}
    assert first_cells == ids
