"""The trace (WP15-D7, R-5, R-6) accounts for every handed-on item and every physical item.

``notes/mission-2/physical/trace.md`` holds two tables and one yaml block (``trace:``). The yaml is the source of truth;
the tables repeat its ids. This test finds the handed-on items itself, by scanning ``boundaries.md`` (section 7's
table and bullets and its two named paragraphs, section 5's K-5, section 8's flagged list), ``deployment.md``
(section 9's gaps) and the ``serves`` lists of the decision records, and checks that

* each is in the table exactly once, with a valid disposition and a reason;
* ``settled`` cites an existing decision whose ``serves`` includes the id; ``carried`` names a package;
  ``proposed-revision`` names a listed D-8 proposal, which a decision record raises;
* every decision record, and every process of deployment.md, traces to at least one existing id, none orphaned.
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
PACKAGE = re.compile(r"^(WP\d+[a-z]?|phase-4)$")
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
    "policy versions published and refused": "K-5",
    "the clock sensor's physical source": "flag-7",
}
# Section 7's two named paragraphs, by their bold lead-in.
NAMED_PARAGRAPHS = {
    "**The metric version's source.**": "metric-version-source",
    "**The log's partition.**": "log-partition",
}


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
    assert re.search(r"^- K-5\. ", text, re.MULTILINE), "boundaries.md lost K-5"
    ids.add("K-5")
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


def test_every_handed_on_item_is_in_the_table_exactly_once(trace, serving):
    table = _by_id(trace["handed_on"])
    scanned = _scanned_handed_on(serving)
    assert scanned - set(table) == set(), f"not traced: {sorted(scanned - set(table))}"
    assert set(table) - scanned == set(), f"not handed on: {sorted(set(table) - scanned)}"


def test_mission_open_items_resolve_to_settled_or_carried(trace):
    table = _by_id(trace["handed_on"])
    for name, ident in OPEN_ITEMS.items():
        assert ident in table, f"{name}: {ident} missing"
        assert table[ident]["disposition"] in {"settled", "carried"}, name


def test_each_disposition_is_valid_and_reasoned(trace, serving):
    proposals = _by_id(trace["d8_proposals"])
    boundaries = BOUNDARIES.read_text(encoding="utf-8")
    for ident, row in _by_id(trace["handed_on"]).items():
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
            assert PACKAGE.match(str(row["to"])), f"{ident}: carried to {row.get('to')!r}"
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
        for pd in row["origin"]:
            assert pd in serving, f"{ident}: {pd}"
            assert "D-8" in serving[pd]["text"], f"{ident}: {pd} does not mention D-8"


def test_every_decision_record_traces_to_an_existing_item(trace, serving):
    table = _by_id(trace["physical"])
    handed_on = {str(r["id"]) for r in trace["handed_on"]}
    for pd, info in serving.items():
        assert pd in table, f"{pd} is not in the physical table"
        traces = [str(t) for t in table[pd]["traces"]]
        assert traces, f"{pd} is orphaned"
        assert set(info["serves"]) <= set(traces), f"{pd}: serves not all traced"
        for ident in traces:
            assert ident in handed_on or _logical_exists(ident), f"{pd}: {ident} does not exist"
        for ident in info["serves"]:
            assert ident in info["lines"], f"{pd}: serves {ident!r} is not in its Traces"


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
    extra = set(table) - expected
    assert not extra, f"traced but unknown: {sorted(extra)}"


def test_the_tables_repeat_the_yaml(trace):
    text = TRACE.read_text(encoding="utf-8")
    first_cells = set(re.findall(r"^\| `([^`]+)` \|", text, re.MULTILINE))
    ids = {str(r["id"]) for r in trace["handed_on"]}
    ids |= {str(r["id"]) for r in trace["d8_proposals"]}
    ids |= {str(r["id"]) for r in trace["physical"]}
    assert first_cells == ids
