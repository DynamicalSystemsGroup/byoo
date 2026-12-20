"""SCAT's stage instance and port (WP5a-U2): the base's engine over `lifecycle.toml`, with SCAT's data.

The tests of the stage layer's behaviour are in `tests/mcp_server/test_stage_*.py` and are unchanged; these
check that the instance is the lifecycle data, that the adapter delegates to the stage file, and that a
detect (C-9) writes nothing.
"""

import shutil
from pathlib import Path

import pytest
import scat_tools
from scat_tools import guides
from scat_tools.mcp_server import detects, stage
from scat_tools.process import instance
from scat_tools.process.port import LifecyclePort
from scat_tools.process.readers import REGISTRY

from byoo.process import ANY, Moved, PredicateKind, Refusal, RefusalKind, RoleKind, StageEngine

EXAMPLES = Path(scat_tools.__file__).parents[2] / "contracts" / "examples"
INST = guides.instance()


def vault(dest: Path) -> Path:
    """A copy of the example vault, in its `code` stage, as SCAT's own stage tests use it."""
    shutil.copytree(EXAMPLES, dest)
    (dest / "lifecycle.toml").write_text('stage = "code"\nset_by = "Ada"\n', encoding="utf-8")
    return dest


def _engine(root, by=None):
    port = LifecyclePort(root, stage.read_state, stage.write_state, by)
    return StageEngine(instance.ontology(), port, REGISTRY), port


def test_pc7_the_instance_is_the_lifecycle_data():
    onto = instance.ontology()
    assert onto.stages == tuple(INST["stages"]) == guides.STAGES
    assert onto.unrecorded == "unknown"
    assert [t.id for t in onto.transitions] == [t["id"] for t in INST["transitions"]]
    persons = {r.name for r in onto.roles if r.kind is RoleKind.PERSON}
    assert persons == {
        t["decides"] for t in INST["transitions"]
    }  # the assistant is a machine role (U5)


def test_pc8_the_start_transition_may_name_any_stage_and_only_it():
    onto = instance.ontology()
    assert [t.id for t in onto.transitions if t.to == ANY] == ["L1"]
    detects_ = [t for t in onto.transitions if t.trigger is PredicateKind.DETECT]
    assert [t.id for t in detects_] == ["L5"]


def test_pc11_every_detect_of_the_instance_has_a_registered_reader():
    onto = instance.ontology()
    names = {t.predicate for t in onto.transitions if t.trigger is PredicateKind.DETECT}
    assert names == set(REGISTRY.names()) == set(detects.READERS)


def test_c3_the_adapter_reads_and_moves_the_stage_in_the_file(tmp_path):
    root = vault(tmp_path / "v")
    (root / "lifecycle.toml").unlink()  # no stage recorded
    engine, _ = _engine(root, "Ada")
    assert engine.current() == "unknown"
    done = engine.move("plan")  # L1 from unknown
    assert isinstance(done, Moved) and done.transition.id == "L1"
    state = stage.read_state(root)
    assert (state.stage, state.set_by) == ("plan", "Ada")
    assert engine.current() == "plan"


def test_pc8_an_unlisted_move_is_refused_and_the_file_is_untouched(tmp_path):
    root = vault(tmp_path / "v")
    (root / "lifecycle.toml").write_text('stage = "plan"\nset_by = "Ada"\n', encoding="utf-8")
    before = (root / "lifecycle.toml").read_bytes()
    engine, _ = _engine(root, "Bo")
    refusal = engine.move("report")
    assert isinstance(refusal, Refusal) and refusal.kind is RefusalKind.UNDECLARED_MOVE
    assert (root / "lifecycle.toml").read_bytes() == before


def test_c9_a_detect_never_moves_state(tmp_path):
    """Evaluating the one detect, holding or not, changes neither the stage file nor the vault."""
    root = vault(tmp_path / "v")
    (root / "lifecycle.toml").write_text('stage = "code"\nset_by = "Ada"\n', encoding="utf-8")
    snap = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    engine, _ = _engine(root)
    (l5,) = [t for t in engine.exits() if t.trigger is PredicateKind.DETECT]
    advice = engine.advise(l5, root)
    assert advice is not None and advice.holds is False  # the example has one draft
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == snap
    assert engine.current() == "code"


def test_pc9_a_failed_detect_does_not_block_the_move_and_is_reported(tmp_path):
    root = vault(tmp_path / "v")
    (root / "lifecycle.toml").write_text('stage = "code"\nset_by = "Ada"\n', encoding="utf-8")
    engine, _ = _engine(root, "Ada")
    done = engine.move("synthesise", subject=root)
    assert isinstance(done, Moved) and done.advice is not None and not done.advice.holds
    assert stage.read_state(root).stage == "synthesise"


def test_pc12_scat_records_the_decider_and_enforces_none(tmp_path):
    root = vault(tmp_path / "v")
    (root / "lifecycle.toml").write_text('stage = "plan"\nset_by = "Ada"\n', encoding="utf-8")
    engine, _ = _engine(root, "Ada")
    done = engine.move("capture")
    assert isinstance(done, Moved) and done.decider == "organiser" and not done.decider_checked


@pytest.mark.parametrize("name", [None, "Ada"])
def test_the_port_acting_role_is_what_the_front_end_binds(tmp_path, name):
    port = LifecyclePort(tmp_path, stage.read_state, stage.write_state, name, role="assistant")
    assert port.acting_role() == "assistant"
