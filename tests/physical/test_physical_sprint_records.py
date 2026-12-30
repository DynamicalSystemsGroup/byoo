"""The physical sprint and decision records are well formed and agree with each other.

Sprint records (``notes/mission-2/physical/sprints/S*.md``) carry the required sections in order and one or more
machine-readable yaml blocks, which are recomputed here: weights sum to 100, at most three candidates, integer scores
1 to 5 over exactly the criteria, and the winner is a weighted maximum. Decision records
(``decisions/PD-*.md``) carry their sections and block; every ``serves`` id appears in Traces; every sprint has a
decision; and no decision adds a core runtime dependency.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
PHYSICAL = ROOT / "notes" / "mission-2" / "physical"
SPRINTS = sorted(PHYSICAL.glob("sprints/S*.md"))
DECISIONS = sorted(PHYSICAL.glob("decisions/PD-*.md"))

SPRINT_SECTIONS = [
    "Question and why it is hard to undo",
    "Handed-on items closed",
    "Research reused",
    "Candidates",
    "Criteria",
    "Scores",
    "Robustness",
    "Recommendation",
]
DECISION_SECTIONS = [
    "Call",
    "Why",
    "Losing options",
    "What reopens it",
    "Traces",
    "Dependency effect",
    "Code estimate",
]
# PD-1: the core imports nothing from the SDK; PD-8: no core runtime dependency is added.
ALLOWED_CORE_DEPS: set[str] = set()
YAML_BLOCK = re.compile(r"^```yaml\n(.*?)^```", re.DOTALL | re.MULTILINE)


def sections_in_order(text: str, names: list[str]) -> list[str]:
    """Problems: each name must open a heading or a bold lead, after the previous one."""
    problems = []
    pos = 0
    for name in names:
        pattern = re.compile(
            rf"^(?:#{{2,3}} |\*\*){re.escape(name)}\b", re.MULTILINE | re.IGNORECASE
        )
        m = pattern.search(text, pos)
        if m is None:
            where = "in order " if pattern.search(text) else ""
            problems.append(f"section missing {where}: {name}")
        else:
            pos = m.end()
    return problems


def yaml_blocks(text: str, key: str) -> list[dict]:
    blocks = []
    for raw in YAML_BLOCK.findall(text):
        data = yaml.safe_load(raw)
        if isinstance(data, dict) and key in data:
            blocks.append(data)
    return blocks


def section_text(text: str, name: str) -> str:
    start = re.search(
        rf"^(?:#{{2,3}} |\*\*){re.escape(name)}\b", text, re.MULTILINE | re.IGNORECASE
    )
    if start is None:
        return ""
    rest = text[start.end() :]
    end = re.search(r"^(?:#{2,3} |\*\*[A-Z][^*\n]*\*\*)", rest, re.MULTILINE)
    return rest[: end.start()] if end else rest


def check_block(block: dict) -> list[str]:
    problems = []
    weights = block.get("weights") or {}
    cands = block.get("candidates") or {}
    label = block.get("sprint", "?")
    if sum(weights.values()) != 100:
        problems.append(f"{label}: weights sum to {sum(weights.values())}")
    if not 1 <= len(cands) <= 3:
        problems.append(f"{label}: {len(cands)} candidates")
    totals = {}
    for name, scores in cands.items():
        if set(scores) != set(weights):
            problems.append(f"{label}/{name}: scores do not cover exactly the criteria")
            continue
        bad = [
            k
            for k, v in scores.items()
            if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 5
        ]
        if bad:
            problems.append(f"{label}/{name}: scores not integers 1..5: {bad}")
            continue
        totals[name] = sum(weights[k] * scores[k] for k in weights)
    if totals and len(totals) == len(cands):
        best = max(totals.values())
        maxima = {n for n, t in totals.items() if t == best}
        if block.get("winner") not in maxima:
            problems.append(
                f"{label}: winner {block.get('winner')!r} is not a weighted maximum {sorted(maxima)}"
            )
    elif block.get("winner") not in cands:
        problems.append(f"{label}: winner {block.get('winner')!r} is not a candidate")
    return problems


def check_sprint(text: str) -> list[str]:
    problems = sections_in_order(text, SPRINT_SECTIONS)
    blocks = yaml_blocks(text, "sprint")
    if not blocks:
        problems.append("no yaml block with sprint:")
    for block in blocks:
        problems += check_block(block)
    return problems


def check_decision(text: str) -> list[str]:
    problems = sections_in_order(text, DECISION_SECTIONS)
    blocks = yaml_blocks(text, "decision")
    if len(blocks) != 1:
        return problems + [f"{len(blocks)} yaml blocks with decision:"]
    block = blocks[0]
    deps = block.get("core_runtime_deps_added")
    if not isinstance(deps, list):
        problems.append("core_runtime_deps_added is not a list")
    elif set(deps) - ALLOWED_CORE_DEPS:
        problems.append(f"core runtime deps added: {sorted(set(deps) - ALLOWED_CORE_DEPS)}")
    lines = block.get("thin_code_lines")
    if not isinstance(lines, int) or isinstance(lines, bool):
        problems.append("thin_code_lines is not an int")
    for optional in ("adapter_lines", "extra_lines", "hookup_lines"):
        value = block.get(optional, 0)
        if not isinstance(value, int) or isinstance(value, bool):
            problems.append(f"{optional} is not an int")
    if not block.get("decision"):
        problems.append("no decision id")
    if not block.get("status"):
        problems.append("no status")
    serves = block.get("serves")
    if not isinstance(serves, list) or not serves:
        problems.append("serves is empty or not a list")
    else:
        traces = section_text(text, "Traces")
        problems += [f"serves id not in Traces: {s}" for s in serves if str(s) not in traces]
    return problems


def sprint_number(path: Path) -> str:
    return re.match(r"S(\d+)", path.name).group(1)


def decision_number(path: Path) -> str:
    return re.match(r"PD-(\d+)", path.name).group(1)


@pytest.mark.parametrize("path", SPRINTS, ids=lambda p: p.stem)
def test_sprint_record_is_well_formed(path):
    assert check_sprint(path.read_text()) == []


@pytest.mark.parametrize("path", DECISIONS, ids=lambda p: p.stem)
def test_decision_record_is_well_formed(path):
    assert check_decision(path.read_text()) == []


def test_records_exist():
    assert SPRINTS and DECISIONS


# PD-10 (staleness; P-1, P-2) is a design decision with no sprint by design.
DECISIONS_WITHOUT_SPRINT = {"10"}
RETIRED_NAMES = (
    "byoo.schema",
    "S-rdflib",
    "boundaries-5-custodian-image",
    "WP13-logical-5.1",
    "R-12-count",
    "WP15-default-",
)


def test_every_sprint_has_a_matching_decision():
    decisions = {decision_number(p) for p in DECISIONS}
    assert {sprint_number(p) for p in SPRINTS} <= decisions
    assert decisions - {sprint_number(p) for p in SPRINTS} <= DECISIONS_WITHOUT_SPRINT


def test_sprints_one_to_nine_each_have_a_decision_and_back():
    numbers = {str(n) for n in range(1, 10)}
    assert numbers <= {sprint_number(p) for p in SPRINTS}
    assert numbers <= {decision_number(p) for p in DECISIONS}


@pytest.mark.parametrize("path", [*SPRINTS, *DECISIONS], ids=lambda p: p.stem)
def test_record_uses_no_retired_name(path):
    text = path.read_text()
    assert [n for n in RETIRED_NAMES if n in text] == []


def test_decisions_add_no_core_runtime_dependency():
    added = set()
    for path in DECISIONS:
        for block in yaml_blocks(path.read_text(), "decision"):
            added |= set(block["core_runtime_deps_added"])
    assert added <= ALLOWED_CORE_DEPS


# Mutation tests run on synthetic records kept here, so edits to real records never break them.

WEIGHTS = {"cost": 30, "fit": 70}
CANDIDATES = {
    "alpha": {"cost": 4, "fit": 3},
    "beta": {"cost": 2, "fit": 5},
    "gamma": {"cost": 1, "fit": 1},
}


def make_sprint(weights=None, candidates=None, winner="beta", sections=None, fence="yaml"):
    weights = WEIGHTS if weights is None else weights
    candidates = CANDIDATES if candidates is None else candidates
    names = SPRINT_SECTIONS if sections is None else sections
    body = "# S0: a question?\n\n" + "".join(f"## {n}\n\ntext\n\n" for n in names)
    rows = "\n".join(f"  {n}: {json.dumps(sc)}" for n, sc in candidates.items())
    return (
        f"{body}```{fence}\nsprint: S0\nweights: {json.dumps(weights)}\n"
        f"candidates:\n{rows}\nwinner: {winner}\n```\n"
    )


def make_decision(
    deps="[]", serves="[LR-1, P-2]", lines="10", extra="", sections=None, traces="LR-1 and P-2"
):
    names = DECISION_SECTIONS if sections is None else sections
    body = "# PD-0: a call\n\n" + "".join(
        f"**{n}.** {traces if n == 'Traces' else 'text'}\n\n" for n in names
    )
    return (
        f"{body}```yaml\ndecision: PD-0\nstatus: proposed\ncore_runtime_deps_added: {deps}\n"
        f"{extra}thin_code_lines: {lines}\nserves: {serves}\n```\n"
    )


def test_synthetic_fixtures_pass():
    # alpha 330, beta 410, gamma 100
    assert check_sprint(make_sprint()) == []
    assert check_decision(make_decision()) == []


def test_wrong_winner_is_caught():
    assert any("not a weighted maximum" in p for p in check_sprint(make_sprint(winner="alpha")))


def test_tied_winner_is_allowed_if_among_the_maxima():
    tied = {"a": {"cost": 5, "fit": 1}, "b": {"cost": 1, "fit": 5}}
    weights = {"cost": 50, "fit": 50}
    assert check_sprint(make_sprint(weights, tied, winner="a")) == []
    assert check_sprint(make_sprint(weights, tied, winner="b")) == []


def test_weights_not_summing_to_100_are_caught():
    problems = check_sprint(make_sprint(weights={"cost": 35, "fit": 70}))
    assert any("weights sum to 105" in p for p in problems)


def test_missing_section_is_caught():
    names = [n for n in SPRINT_SECTIONS if n != "Robustness"]
    assert any("Robustness" in p for p in check_sprint(make_sprint(sections=names)))


def test_sections_out_of_order_are_caught():
    names = list(SPRINT_SECTIONS)
    names[4], names[5] = names[5], names[4]
    assert any("in order" in p for p in check_sprint(make_sprint(sections=names)))


def test_four_candidates_are_caught():
    cands = {**CANDIDATES, "delta": {"cost": 1, "fit": 1}}
    assert any("4 candidates" in p for p in check_sprint(make_sprint(candidates=cands)))


def test_score_out_of_range_is_caught():
    cands = {**CANDIDATES, "alpha": {"cost": 6, "fit": 3}}
    assert any("1..5" in p for p in check_sprint(make_sprint(candidates=cands)))


def test_non_integer_score_is_caught():
    cands = {**CANDIDATES, "alpha": {"cost": 4.5, "fit": 3}}
    assert any("1..5" in p for p in check_sprint(make_sprint(candidates=cands)))


def test_missing_criterion_is_caught():
    cands = {**CANDIDATES, "alpha": {"cost": 4}}
    assert any("cover exactly" in p for p in check_sprint(make_sprint(candidates=cands)))


def test_missing_yaml_block_is_caught():
    assert any("no yaml" in p for p in check_sprint(make_sprint(fence="text")))


def test_several_yaml_blocks_are_each_checked():
    good = make_sprint()
    bad = make_sprint(winner="alpha").split("# S0: a question?")[1]
    problems = check_sprint(good + bad[bad.index("```yaml") :])
    assert any("not a weighted maximum" in p for p in problems)


def test_decision_missing_section_is_caught():
    names = [n for n in DECISION_SECTIONS if n != "Code estimate"]
    assert any("Code estimate" in p for p in check_decision(make_decision(sections=names)))


def test_serves_id_absent_from_traces_is_caught():
    assert any("LR-999" in p for p in check_decision(make_decision(serves="[LR-1, P-2, LR-999]")))


def test_forbidden_core_dependency_is_caught():
    assert any("pydantic" in p for p in check_decision(make_decision(deps="[pydantic]")))
    assert any("mcp" in p for p in check_decision(make_decision(deps="[mcp]")))


def test_empty_serves_and_non_int_lines_are_caught():
    assert any("serves" in p for p in check_decision(make_decision(serves="[]")))
    assert any("thin_code_lines" in p for p in check_decision(make_decision(lines="many")))


def test_optional_line_fields_are_ints_when_present():
    assert check_decision(make_decision(extra="extra_lines: 7\nadapter_lines: 3\n")) == []
    problems = check_decision(make_decision(extra="extra_lines: lots\n"))
    assert any("extra_lines" in p for p in problems)


def test_retired_name_is_detected_in_a_record_text():
    assert [n for n in RETIRED_NAMES if n in make_decision() + " R-12-count"] == ["R-12-count"]
