"""The functional requirements (WP14c, D-4) and the traceability requirement R-8.

`requirements.yaml` states what the functional architecture must do or guarantee; `requirements.md` is
generated from it. Every requirement traces to a conceptual statement and is realised by a block or a
wire; every conceptual statement, block and wire is covered by a requirement, or listed with a reason.
The last tests are structural checks of the resolution that the requirements cite as their verification.
"""

from __future__ import annotations

import copy
import re
import subprocess
import sys

import pytest
from functional import byoo
from functional import requirements as rq
from functional.model import Role

BLOCKS = [b.name for b in byoo.BLOCKS]
WIRES = [*byoo.WIRES, *byoo.CROSS]


@pytest.fixture(scope="module")
def data() -> dict:
    return rq.load()


@pytest.fixture(scope="module")
def frs(data) -> list[dict]:
    return data["requirements"]


def test_the_source_passes_every_check(data):
    assert rq.check(data) == []


def test_each_requirement_has_exactly_the_schema_fields(frs):
    for fr in frs:
        assert tuple(fr) == rq.FIELDS, fr.get("id")
        assert tuple(fr["realised_by"]) == rq.REALISED, fr["id"]


def test_ids_are_stable_in_order_and_every_number_is_used_or_retired(data):
    assert rq.check_ids(data) == []
    active = {fr["id"] for fr in data["requirements"]}
    for r in data["retired"]:
        assert r["id"] not in active and set(r["into"]) <= active and r["why"].strip(), r["id"]


def test_each_statement_is_one_requirement(frs):
    for fr in frs:
        assert re.search(r"\bshall\b", fr["statement"]), fr["id"]


def test_every_requirement_traces_to_a_con_and_is_realised_by_a_block_or_wire(frs):  # R-8
    for fr in frs:
        assert any(t.startswith("CON-") for t in fr["traces_to"]), fr["id"]
        assert fr["realised_by"]["blocks"] or fr["realised_by"]["wires"], fr["id"]


def test_every_traces_to_id_resolves(frs):
    known = set(rq.con_ids()) | rq.mission_ids() | rq.ruling_times()
    for fr in frs:
        assert set(fr["traces_to"]) <= known, (fr["id"], set(fr["traces_to"]) - known)


def test_every_realised_by_id_resolves(frs):
    sections = rq.spec_sections()
    for fr in frs:
        r = fr["realised_by"]
        assert r["sections"] and set(r["sections"]) <= sections, fr["id"]
        assert set(r["blocks"]) <= set(BLOCKS), (fr["id"], set(r["blocks"]) - set(BLOCKS))
        assert set(rq.expand(r["wires"])) <= set(WIRES), fr["id"]


def test_every_con_is_traced_or_listed_untraced_with_a_reason(data):  # R-8
    traced = rq.traced_by(data)
    untraced = {u["id"]: u["reason"] for u in data["untraced"]}
    for con in rq.con_ids():
        assert traced[con] or untraced.get(con, "").strip(), f"{con} is neither traced nor excused"
    assert not set(untraced) & {c for c, f in traced.items() if f}, "traced and also excused"
    assert set(untraced) <= set(rq.con_ids())
    for f in data["findings"]:
        assert f["con"] and set(f["con"]) <= set(rq.con_ids()), f["id"]


def test_every_block_and_wire_is_realised_beyond_the_group_requirements(data):  # R-8
    groups = rq.groups(data)
    assert groups, "the resolution's composition is a group requirement"
    specific = [fr for fr in data["requirements"] if fr["id"] not in groups]
    blocks = {b for fr in specific for b in fr["realised_by"]["blocks"]}
    wires = {w for fr in specific for w in rq.expand(fr["realised_by"]["wires"])}
    assert set(BLOCKS) - blocks == set()
    assert set(WIRES) - wires == set()


def test_every_verified_by_names_an_existing_test_or_what_to_inspect(frs):
    nodes = rq.test_nodes()
    for fr in frs:
        assert fr["verified_by"], fr["id"]
        for v in fr["verified_by"]:
            if v.startswith(rq.INSPECTION):
                assert len(v) > len(rq.INSPECTION) + 10, (fr["id"], v)
            else:
                assert v in nodes, (fr["id"], v)


def test_every_dep_is_a_departure_of_the_spec_and_every_tier_is_known(frs):
    deps = rq.departures()
    for fr in frs:
        assert set(fr["dep"]) <= deps, (fr["id"], fr["dep"])
        assert fr["tier"] in (*rq.TIERS, None), fr["id"]


def test_requirements_md_is_up_to_date(data):
    assert rq.TARGET.read_text(encoding="utf-8") == rq.render(data), (
        "requirements.md is stale: run `uv run --frozen python spec/functional/requirements.py`"
    )


def test_check_mode_compares_with_the_file_on_disk(data, tmp_path):
    target = tmp_path / "requirements.md"
    target.write_text(rq.render(data), encoding="utf-8")
    assert rq.main(["--check"], target=target) == 0
    target.write_text("stale\n", encoding="utf-8")
    assert rq.main(["--check"], target=target) == 1
    assert rq.main([], target=target) == 0 and target.read_text(encoding="utf-8") == rq.render(data)


@pytest.mark.parametrize(
    ("field", "value", "problem"),
    [
        ("traces_to", ["CON-999"], "CON-999"),
        ("statement", "The resolution moves.", "no 'shall'"),
        ("verified_by", ["tests/functional/test_x.py::test_none"], "test_none"),
        ("dep", ["DEP-99"], "DEP-99"),
        ("tier", "concrete-ish", "tier"),
    ],
)
def test_check_names_each_planted_fault(data, field, value, problem):
    bad = copy.deepcopy(data)
    bad["requirements"][0][field] = value
    assert any(problem in p for p in rq.check(bad)), rq.check(bad)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("blocks", ["nowhere"]),
        ("wires", ["W-99"]),
        ("wires", ["W-5 to W-2"]),
        ("sections", ["9.9"]),
    ],
)
def test_check_names_an_unresolved_realisation(data, key, value):
    bad = copy.deepcopy(data)
    bad["requirements"][0]["realised_by"][key] = value
    assert any(value[0] in p for p in rq.check(bad)), rq.check(bad)


def test_check_names_a_bad_id_a_reused_retired_id_and_a_bad_finding_or_excuse(data):
    bad = copy.deepcopy(data)
    bad["requirements"][1]["id"] = "FR-x"
    bad["retired"].append({"id": "FR-1a", "into": ["FR-1b"], "why": "reused"})
    bad["findings"] = [{"id": "FND-1", "con": ["CON-999"], "finding": "a finding"}]
    bad["untraced"].append({"id": "CON-5", "reason": "traced already"})
    problems = "\n".join(rq.check(bad))
    for named in ("'FR-x'", "retired FR-1a", "CON-999", "untraced CON-5"):
        assert named in problems, (named, problems)


def test_expand_reads_ranges_and_single_ids_and_refuses_reversed_ranges():
    assert rq.expand(["W-1 to W-3", "W-7"]) == ["W-1", "W-2", "W-3", "W-7"]
    for bad in ("W-3 to W-1", "W-2 to W-2", "W-1 to", "X-1"):
        with pytest.raises(ValueError):
            rq.expand([bad])


def test_the_module_runs_as_a_script_path():
    script = rq.ROOT / "spec" / "functional" / "requirements.py"
    run = subprocess.run(
        [sys.executable, str(script), "--check"],
        check=False,
        capture_output=True,
        text=True,
        env={},
    )
    assert run.returncode == 0, run.stderr


# Structural checks of the resolution that the requirements cite.


def _reach(source: str) -> set[str]:
    """The blocks downstream of ``source`` inside one resolution."""
    after: dict[str, set[str]] = {}
    for w in byoo.WIRES.values():
        after.setdefault(w.source.name, set()).add(w.target.name)
    seen, todo = set(), [source]
    while todo:
        for nxt in after.get(todo.pop(), ()):
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return seen


def test_no_path_joins_the_role_check_and_the_state_check():  # Proposition 2
    assert "state check" not in _reach("role check")
    assert "role check" not in _reach("state check")
    assert "measure inputs" not in _reach("role check")  # the estimate need not wait for it


def test_three_verdict_only_wires_fix_the_order_of_the_checks():  # section 4.1
    for wid, (src, tgt) in {
        "W-3": ("intake", "identify"),
        "W-13": ("identify", "observation"),
        "W-24": ("state check", "measure inputs"),
    }.items():
        w = byoo.WIRES[wid]
        assert (w.source.name, w.target.name, w.source_type) == (src, tgt, byoo.Verdict), wid
    assert {"observation", "state check", "measure inputs", "oracle calls"} <= _reach("identify")
    assert "oracle calls" in _reach("state check")


def test_measured_metric_values_reach_the_state_check_only_by_the_c_k4_condition_read():  # rules 5 and 6; the ruling of 12:29
    every = (*byoo.WIRES.values(), *byoo.CROSS.values())
    held = {w.target.name for w in every if w.source_type is byoo.Held}
    assert held == {"intake", "observation", "actuate", "advance", "raise events"}
    measured = {k: w for k, w in byoo.WIRES.items() if w.source_type is byoo.Measured}
    assert list(measured) == ["W-20"] and measured["W-20"].coupling == "C-K4:condition"
    assert measured["W-20"].target.name == "state check"
    checks = {"role check", "state check", "rule check", "measure inputs", "ledger rules"}
    assert not {w.target.name for w in every if w.source_type is byoo.MetricVector} & checks


def _feeds(block: str, port: str | None = None) -> set[str]:
    """The blocks a block's output (or one output port) feeds, inside the resolution and across it."""
    every = (*byoo.WIRES.values(), *byoo.CROSS.values())
    return {
        w.target.name
        for w in every
        if w.source.name == block and (port is None or w.source_port == port)
    }


def _fed_by(block: str) -> dict[str, str]:
    """Each input port of a block, with the block that feeds it."""
    every = (*byoo.WIRES.values(), *byoo.CROSS.values())
    return {w.target_port: w.source.name for w in every if w.target.name == block}


def test_actuate_reads_the_permissible_decision_the_disturbance_and_the_state_it_actuates_on():  # FR-10a
    assert _fed_by("actuate") == {
        "decision": "decide",
        "disturbance": "disturbance input",
        "world": "actuate",
        "held": "advance",
    }


def test_measure_outputs_reach_the_rule_check_on_the_estimate_and_decide_on_the_metrics():  # FR-27
    assert _feeds("oracle calls") == {"metric evaluation"}
    assert _feeds("metric evaluation", "estimate") == {"rule check", "raise events"}
    assert _feeds("metric evaluation", "metrics") == {"decide"}


def test_reply_runs_beside_the_persisting_blocks():  # FR-39
    assert _fed_by("reply") == {"decision": "decide", "move_result": "actuate"}
    assert _feeds("verbose persistence") == _feeds("ledger pipeline") == set()


def test_raise_events_receives_the_actor_and_roles_and_feeds_both_persisting_chains():  # FR-33
    fed = _fed_by("raise events")
    assert (fed["actor"], fed["roles"]) == ("identify", "role assignment")
    assert fed["reports"] == "observation"  # E_D, from the outside changes the adapters report
    assert _feeds("raise events") == {"verbose persistence", "ledger rules"}


def test_intake_feeds_every_check_and_decide():  # FR-53
    assert _fed_by("intake") == {"draft": "request", "held": "advance"}
    checks = {"observation", "role check", "state check", "measure inputs", "rule check", "decide"}
    assert _feeds("intake", "proposal") == checks
    assert _feeds("intake", "verdict") == {"identify", "decide"}


def test_observation_returns_no_verdict_and_feeds_only_the_checks_and_the_log():  # FR-54
    observation = next(b for b in byoo.BLOCKS if b.name == "observation")
    assert byoo.Verdict not in {p.type for p in observation.outputs}
    assert _feeds("observation") == {
        "role check",
        "state check",
        "measure inputs",
        "ledger rules",
    } | {
        "raise events"  # the outside changes the adapters report, on W-53
    }


def test_decide_reads_every_verdict_and_feeds_the_update_and_the_record():  # FR-52b, FR-55
    fed = _fed_by("decide")
    assert fed == {
        "proposal": "intake",
        "intake": "intake",
        "identity": "identify",
        "role": "role check",
        "state": "state check",
        "rule": "rule check",
        "metrics": "metric evaluation",
    }
    assert _feeds("decide") == {"actuate", "advance", "raise events", "reply"}


def test_request_has_no_input():  # FR-59
    request = next(b for b in byoo.BLOCKS if b.name == "request")
    assert request.inputs == () and _fed_by("request") == {}


def test_one_request_brings_the_only_credential_and_draft():  # FR-65
    every = (*byoo.WIRES.values(), *byoo.CROSS.values())
    sources = {w.source.name for w in every if w.source_type in (byoo.Credential, byoo.Draft)}
    assert sources == {"request"}
    assert sorted(w.target.name for w in every if w.source.name == "request") == [
        "identify",
        "intake",
    ]


def test_no_reader_of_the_record_feeds_a_check_or_the_update():  # FR-68, rule 8
    every = (*byoo.WIRES.values(), *byoo.CROSS.values())
    control = {b.name for b in byoo.BLOCKS if b.role is Role.CONTROL}
    assert all(w.target.name in control for w in every if w.source.name in control)
    outside = {b.name for b in byoo.BLOCKS if b.role is Role.BOUNDARY}
    assert outside == {"request", "disturbance input"}
    record = (byoo.Events, byoo.Payloads, byoo.Entries, byoo.Result)
    boundary = {p.type for b in byoo.BLOCKS if b.name in outside for p in b.outputs}
    assert not boundary & set(record)
