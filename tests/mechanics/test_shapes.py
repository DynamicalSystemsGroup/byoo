"""WP5f R-5: three process shapes, and a fourth with a name the base has never seen, conform with no
change to the base.

ONE conformance test, parametrised over the shapes in `tests/mechanics/shapes/` (agentic, heavy, light and a
fourth whose attachment name is generated at random inside the test). The registry entries of WP6 (the real
light process) and WP6b (the real agentic process) reuse it: add the entry's `Shape` to `SHAPES` and its
script, and it must pass with no change to `src/byoo/`.

What runs now and what is red until U2 and U3. The tests below that need the new API (the action
declaration's attachments, `byoo.step` with `trial` and `land`, the attachment refusal kind) skip, with a
reason that names the missing API, ONLY while the import of that API fails: `byoo.process.Attachment`
(WP5f U2) and `byoo.step` (WP5f U3). This is by design and no loosening: the tests were written first and
go live by themselves when the import succeeds, with no edit, so the fast tier stays green until then.
Every call to that API is in `shapes/_api.py`, the one file U2 and U3 adjust. What the base does today runs
now: the shapes are valid plain data and assemble (the declarations the base has), and the heavy shape's
admissibility, permissions, guard and stage engine refuse what they refuse today.

The base-vocabulary rule. The shape files are fixtures and use process words. This test code names none of
SCAT's, ANT's or the agentic process's words as the base's, and imports from `src/byoo` only its public API,
which `test_imports_only_the_public_api` checks by scanning this file and the shape files.
"""

import ast
import importlib
import json
import uuid
from pathlib import Path

import pytest
from shapes import (
    LANDED,
    REFUSED,
    TRIAL,
    TRIALLED,
    Shape,
    _api,
    agentic,
    fourth,
    heavy,
    light,
)

from byoo.process import (
    Admissibility,
    AdmissibilityCause,
    Admission,
    GuardRegistry,
    InMemoryPort,
    MoveCause,
    Moved,
    ProcessOntology,
    Refusal,
    RefusalKind,
    StageEngine,
    StatusAllowed,
    StatusGate,
    assemble,
)

HERE = Path(__file__).resolve().parent


def _fresh_fourth() -> Shape:
    """The fourth shape, its attachment name generated at random here, so the base cannot know it."""
    return fourth.build(f"att-{uuid.uuid4().hex[:12]}")


SHAPES = {
    "agentic": lambda: agentic.SHAPE,
    "heavy": lambda: heavy.SHAPE,
    "light": lambda: light.SHAPE,
    "fourth": _fresh_fourth,
}

needs_declarations = pytest.mark.skipif(not _api.DECLARATIONS, reason=_api.skip_reason(step=False))
needs_step = pytest.mark.skipif(
    not (_api.DECLARATIONS and _api.STEP), reason=_api.skip_reason(step=True)
)

SHAPE_KEYS = pytest.mark.parametrize("key", list(SHAPES))


# ---- what runs now: the shapes are valid plain data and assemble ---------------------------------------


@SHAPE_KEYS
def test_the_shape_is_valid_plain_data(key):
    shape = SHAPES[key]()
    assert isinstance(shape.ontology, ProcessOntology)
    json.dumps(shape.seed)  # the starting state is plain data
    declared = {a.name for a in shape.ontology.actions}
    assert declared, "a shape declares actions"
    needing = declared - {a.name for a in shape.ontology.actions if a.effect.value == "read"}
    assert needing <= set(shape.operations), "an operation for every action that changes something"
    assert set(shape.operations) <= declared
    assert set(shape.intent) <= declared
    labels = []
    for beat in shape.script:
        where = f"{shape.name}: beat {beat.label!r}"
        assert beat.req.action in declared, where
        assert beat.label not in labels, where
        if beat.from_trial is not None:
            earlier = [b for b in shape.script if b.label == beat.from_trial and b.mode == TRIAL]
            assert beat.from_trial in labels and earlier, f"{where}: it follows no earlier trial"
        labels.append(beat.label)
        assert (beat.expect.outcome == REFUSED) == (beat.expect.kind is not None), where
        if beat.expect.outcome == TRIALLED:
            assert beat.mode == TRIAL, where
        if beat.mode == TRIAL:
            assert beat.expect.outcome in (TRIALLED, REFUSED), where  # a trial lands nothing
            assert beat.from_trial is None, where
        if beat.expect.outcome != TRIALLED:
            assert beat.expect.touched == () and beat.expect.pending == (), where
    outcomes = {b.expect.outcome for b in shape.script}
    assert REFUSED in outcomes and (LANDED in outcomes), "a script refuses and lands"


@SHAPE_KEYS
def test_the_shape_assembles(key):
    shape = SHAPES[key]()
    assert assemble(shape.ontology) is shape.ontology


@needs_declarations
@SHAPE_KEYS
def test_the_declarations_carry_what_the_shape_means(key):
    shape = SHAPES[key]()
    for name, intent in shape.intent.items():
        read = _api.declaration(shape.ontology, name)
        for field, want in intent.items():
            assert read[field] == want, f"{shape.name}: action {name}, {field}"


def test_the_fourth_shape_name_is_new_each_time():
    one, two = _fresh_fourth(), _fresh_fourth()
    assert one.name != two.name
    for shape in (one, two):
        assert {a.name for a in shape.ontology.actions} == {"act", "stray"}
        assert shape.name == f"fourth({shape.script[0].expect.mentions[0]})"


@pytest.mark.parametrize("key", ["agentic", "light", "fourth"])
def test_a_stageless_shape_admits_its_actions_unconditionally(key):
    """A stageless ontology: the step passes no stage, and admissibility entries are unconditional. The
    entries also admit a recorded stage of "" (an empty port stage counts as asked)."""
    shape = SHAPES[key]()
    assert shape.ontology.stages == () and shape.seed["stage"] == ""
    adm = Admissibility(shape.ontology)
    for a in shape.ontology.actions:
        assert isinstance(adm.check(a.name), Admission), a.name
        assert isinstance(adm.check(a.name, stage=""), Admission), a.name


def test_the_step_does_not_exist_without_the_declarations():
    """A standing test: `byoo.step` importing while `byoo.process.Attachment` does not means the adapter
    (or U2's name) has drifted, and U3's landing must show red here, not skip the eight tests silently.
    The gates skip only while neither import works; a renamed class is caught by this test, not by them."""
    assert not (_api.STEP and not _api.DECLARATIONS), (
        "byoo.step imports but `from byoo.process import Attachment` fails: "
        "the declaration class is named differently (adjust shapes/_api.py) or U2 is missing"
    )


# ---- what runs now: the heavy shape is refused where the base refuses today ----------------------------


def _subject(record, to):
    return {"record": record, "to": to, "records": heavy.SEED["records"]}


def test_heavy_admissibility_refuses_what_it_refuses_today():
    adm = Admissibility(heavy.ONTOLOGY)
    no_entry = adm.check("set_status", stage="plan")
    assert isinstance(no_entry, Refusal) and no_entry.kind is RefusalKind.NOT_ADMISSIBLE
    assert no_entry.cause is AdmissibilityCause.NO_ENTRY
    assert isinstance(adm.check("set_status", stage="code"), Admission)
    lock = adm.check("record_edge", stage="code", status=heavy.TOP)
    assert isinstance(lock, Refusal) and lock.cause is AdmissibilityCause.REFUSED_BY_ENTRY
    kept = adm.check("merge", stage="code", status=heavy.TOP)
    assert isinstance(kept, Admission) and kept.status_kept
    assert isinstance(adm.check("overview", stage="plan", status=heavy.TOP), Admission)


def test_heavy_guard_and_permissions_refuse_what_they_refuse_today():
    gate = StatusGate(heavy.ONTOLOGY, GuardRegistry(heavy.SHAPE.guards), enforce_deciders=True)
    empty = gate.decide("set_status", "draft", "done", role="coder", subject=_subject("p1", "done"))
    assert isinstance(empty, Refusal) and empty.kind is RefusalKind.GUARD_FAILED
    assert "p1" in empty.found
    ok = gate.decide("set_status", "draft", "done", role="coder", subject=_subject("p2", "done"))
    assert isinstance(ok, StatusAllowed) and ok.decider_checked
    for current, to in (("draft", "done"), ("done", "draft")):
        got = gate.decide("set_status", current, to, role="assistant", subject=_subject("p2", to))
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED
    undeclared = gate.decide("set_status", "draft", "draft", role="coder")
    assert isinstance(undeclared, Refusal) and undeclared.kind is RefusalKind.UNDECLARED_MOVE


def test_heavy_stage_engine_refuses_what_it_refuses_today():
    def engine():
        port = InMemoryPort(stage=heavy.UNKNOWN, role="coder")
        return StageEngine(heavy.ONTOLOGY, port, enforce_deciders=True), port

    eng, port = engine()
    machine = eng.move("plan", role="assistant")
    assert isinstance(machine, Refusal) and machine.kind is RefusalKind.MACHINE_DECIDES_PERSON
    assert port.stage == heavy.UNKNOWN
    moved = eng.move("plan", role="coder")
    assert isinstance(moved, Moved) and moved.transition.id == "L1" and port.stage == "plan"
    skip = eng.move("report", role="coder")
    assert isinstance(skip, Refusal) and skip.kind is RefusalKind.UNDECLARED_MOVE
    assert skip.cause is MoveCause.NO_TRANSITION and port.stage == "plan"
    assert isinstance(eng.move("code", role="coder"), Moved) and port.stage == "code"


# ---- red until U2 and U3: a scripted trajectory runs through the step ----------------------------------


def _subset(want, got, where):
    if isinstance(want, dict):
        assert isinstance(got, dict), where
        for k, v in want.items():
            assert k in got, f"{where}: no {k!r}"
            _subset(v, got[k], f"{where}/{k}")
    else:
        assert got == want, where


@needs_step
@SHAPE_KEYS
def test_the_scripted_trajectory_runs_through_the_step(key):
    shape = SHAPES[key]()
    world = _api.open_world(shape)
    for beat in shape.script:
        where = f"{shape.name}: beat {beat.label!r}"
        want = beat.expect
        before = world.fingerprint()
        trajectory = world.trajectory()
        process_records = world.process_records()
        out = world.run(beat)
        if want.outcome == REFUSED:
            assert out.refused, f"{where}: the base did not refuse"
            assert out.refusal.kind == _api.refusal_kind(want.kind), f"{where}: {out.refusal}"
            for word in want.mentions:
                assert word.lower() in out.text(), f"{where}: the refusal does not say {word!r}"
            if want.mentions_any:
                assert any(w.lower() in out.text() for w in want.mentions_any), where
            assert world.fingerprint() == before, f"{where}: a refusal changed something"
        elif want.outcome == TRIALLED:
            assert not out.refused, f"{where}: {out.refusal}"
            assert out.touched == set(want.touched), f"{where}: the touched set"
            assert out.pending == set(want.pending), f"{where}: the attachments still to supply"
            assert world.fingerprint() == before, f"{where}: a trial changed something"
        else:
            assert not out.refused, f"{where}: {out.refusal}"
            now = world.trajectory()
            assert now[:-1] == trajectory and len(now) == len(trajectory) + 1, where
            assert now[-1] == (beat.req.action, beat.req.actor), f"{where}: the trajectory record"
            appended = world.process_records()[len(process_records) :]
            assert world.process_records()[: len(process_records)] == process_records, where
            assert tuple(a for a, _, _ in appended) == want.lands, f"{where}: what landed in X_P"
            for name, content, action in appended:
                assert content == beat.req.attachments[name], where
                assert action == beat.req.action, where
            _subset(want.after, world.state(), where)


# ---- the import rule: nothing from src/byoo but its public API -----------------------------------------


def _byoo_imports(path: Path) -> list[tuple[str, tuple[str, ...]]]:
    """Every (module, names) the file imports from `byoo`, statically or by a literal `import_module`."""
    found = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            if (node.module or "").split(".")[0] == "byoo":
                found.append((node.module, tuple(a.name for a in node.names)))
        elif isinstance(node, ast.Import):
            found += [(a.name, ()) for a in node.names if a.name.split(".")[0] == "byoo"]
        elif isinstance(node, ast.Call):
            callee = getattr(node.func, "attr", getattr(node.func, "id", ""))
            literals = [a.value for a in node.args if isinstance(a, ast.Constant)]
            if callee == "import_module":
                found += [(v, ()) for v in literals if str(v).split(".")[0] == "byoo"]
    return found


def _own_files() -> list[Path]:
    return [Path(__file__).resolve(), *sorted((HERE / "shapes").glob("*.py"))]


def test_imports_only_the_public_api():
    seen = 0
    for path in _own_files():
        for module, names in _byoo_imports(path):
            seen += 1
            where = f"{path.name}: import of {module}"
            parts = module.split(".")
            assert len(parts) <= 2, f"{where}: a submodule of the base is not its public API"
            assert not any(p.startswith("_") for p in parts), where
            try:
                public = getattr(importlib.import_module(module), "__all__", None)
            except ModuleNotFoundError as missing:
                assert missing.name == module and module in _api.ASSUMED_PUBLIC, where
                continue  # U3's package: its names are checked once it exists
            for name in names:
                assert not name.startswith("_"), f"{where}: {name} is private"
                if public is not None and name not in public:
                    assumed = _api.ASSUMED_PUBLIC.get(module, ())
                    assert name in assumed, f"{where}: {name} is not in {module}.__all__"
    assert seen, "the scan found no import of the base"


def test_the_assumed_api_is_public_once_it_exists():
    gate = {"byoo.process": _api.DECLARATIONS, "byoo.step": _api.STEP}
    for module, names in _api.ASSUMED_PUBLIC.items():
        if not gate[module]:
            continue
        public = importlib.import_module(module).__all__
        for name in names:
            assert name in public, f"{module}.{name} is assumed public and is not in __all__"
