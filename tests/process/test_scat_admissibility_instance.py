"""SCAT's admissibility as data (WP5a-U4): the stage-by-action table, the four `done` locks, the
exemption of merge and rename and the always-open reading tools are entries of SCAT's process instance,
and every refusal text SCAT gives is the text it gave before they moved (the golden file was captured
from `dev` before the change, by `capture_scat_admissibility.py`).
"""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from capture_scat_admissibility import DONE, INST, NODE_PAGES, READING, capture
from scat_tools import guides
from scat_tools.mcp_server import stage
from scat_tools.ops.edges import record_edge
from scat_tools.process import instance

from byoo.process import Admissibility, Admission, Effect, Refusal, RefusalKind

GOLDEN = json.loads(
    (Path(__file__).parent / "golden" / "scat_admissibility_refusals.json").read_text("utf-8")
)
LOCKS = ("record_edge", "remove_edge", "record_statement", "remove_statement")
REWRITES = ("merge", "rename")


@pytest.fixture(scope="module")
def observed():
    return capture()


def test_every_stage_refusal_text_is_the_text_it_was_before(observed):
    assert observed["stage"] == GOLDEN["stage"]


def test_every_lock_and_exemption_result_is_what_it_was_before(observed):
    assert observed["locks"] == GOLDEN["locks"]


def test_pc14_the_table_is_the_stage_tools_of_the_lifecycle_data():
    onto = instance.ontology()
    got = {(e.action, e.stage) for e in onto.admissibility if e.admit and e.status is None}
    want = {(t, s) for s, spec in INST["stages"].items() for t in spec["tools"]}
    assert got == want


def test_pc14_the_four_locks_refuse_the_top_status_and_nothing_else_by_status():
    onto = instance.ontology()
    by_status = [e for e in onto.admissibility if e.status is not None]
    assert {(e.action, e.status, e.admit) for e in by_status} == {
        (a, "done", False) for a in (*LOCKS, *REWRITES)
    }
    assert all(e.stage is None and e.reason for e in by_status)


def test_pc15_merge_and_rename_are_the_exemptions_at_done():
    onto = instance.ontology()
    assert {(x.action, x.status) for x in onto.exemptions} == {(a, "done") for a in REWRITES}
    assert all(x.reason for x in onto.exemptions)


def test_pc16_the_reading_tools_are_the_always_open_set_and_the_server_holds_none():
    onto = instance.ontology()
    assert onto.always_admissible == frozenset(READING) == frozenset(instance.READING)
    assert not hasattr(stage, "READING") and not hasattr(stage, "STAGE_TOOLS")


def test_pc13_every_tool_of_every_stage_and_every_reading_tool_is_a_declared_action():
    onto = instance.ontology()
    names = {a.name for a in onto.actions}
    assert names == {t for s in INST["stages"].values() for t in s["tools"]} | set(READING)
    assert {a.name for a in onto.actions if a.effect is Effect.READ} >= set(READING)


@pytest.mark.parametrize("stage_name", list(INST["stages"]))
def test_the_instance_admits_exactly_the_tools_the_lifecycle_offers(stage_name):
    adm = instance.admissibility()
    offered = set(INST["stages"][stage_name]["tools"]) | set(READING)
    for a in instance.ontology().actions:
        got = adm.check(a.name, stage=stage_name)
        assert isinstance(got, Admission) == (a.name in offered), (stage_name, a.name)
    assert adm.check("nonexistent", stage=stage_name).kind is RefusalKind.NOT_ADMISSIBLE


def test_the_unrecorded_stage_offers_the_reading_tools_only():
    adm = instance.admissibility()
    for a in instance.ontology().actions:
        got = adm.check(a.name, stage=instance.UNKNOWN)
        assert isinstance(got, Admission) == (a.name in READING), a.name


def test_the_status_gate_of_the_ops_is_asked_of_the_base(monkeypatch):
    """With the locks removed from the instance an operation on a `done` narrative is no longer refused."""
    import shutil
    import tempfile

    onto = instance.ontology()
    open_ = Admissibility(
        replace(onto, admissibility=tuple(e for e in onto.admissibility if e.status is None))
    )
    with tempfile.TemporaryDirectory() as t:
        root = Path(t) / "v"
        shutil.copytree(NODE_PAGES, root)
        args = ("addressed-by", "legitimate-consent-at-forum-scale", "ask-metagov", [DONE])
        assert any(
            "is `done`" in r.why for r in record_edge(*args, root=root).refused
        )  # the lock, as it stands
        monkeypatch.setattr(instance, "admissibility", lambda: open_)
        got = record_edge(*args, root=root)
        assert not any("is `done`" in r.why for r in got.refused)


def test_a_refusal_for_a_tool_out_of_stage_is_typed_by_the_base():
    adm = instance.admissibility()
    r = adm.check("merge", stage="code")
    assert isinstance(r, Refusal) and r.kind is RefusalKind.NOT_ADMISSIBLE
    assert adm.stages_admitting("merge") == ("synthesise",)
    assert guides.STAGES == instance.ontology().stages
