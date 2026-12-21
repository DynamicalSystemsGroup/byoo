"""Mission R-11 (WP5c R-28): the independence check catches a cross read planted on purpose.

A check that cannot fail is worthless. Each test copies the base into `tmp_path`, plants one cross read in
the copy (the real `src/byoo` is never written), runs the same probe that `test_no_coupling.py` runs on the
real base, and asserts that the probe FAILS:

- a domain rule that reads a status (the value-in-set checker drops its finding on a record at the top
  status): the probe must report X_P moved X_D, and only that;
- a process check that reads a record (admissibility refuses every action while a record holds a blank
  value): the probe must report X_D moved X_P, and only that.

A control run on an unplanted scratch copy must report nothing, so what the probe reports is the plant.
Each is run on both pairs. The edits are in `factors_scratch.py` and fail loudly if the base drifts.

Further plants (WP5c-U15, the U12 review's follow-up F1) cover every place on each side where a read could
sit, not only the two above: on the domain side `completeness.check_coverage` (a completeness rule that reads
a status) and `conform` (the adapter running against a status read); on the process side `StatusGate.guard`,
`GuardRegistry.run`, `DetectRegistry.evaluate` and `check_process` (each reading a record's field). Each plant,
the first two included, is also taken out again (the touched files put back as the real base has them) and
the probe must then report nothing: red with the read, green without it.

Mutants: for each of the probe's new detections, a scratch copy of the probe with that one detection blinded
is run on the planted base and must report nothing, so the test that asserts the plant is caught would go
red. A detection the probe could lose without a test noticing would be a gap.
"""

import filecmp

import pytest
from factors_pairs import PAIR_NAMES, build_pair
from factors_scratch import (
    REAL_SRC,
    check_process_reads_a_record,
    completeness_reads_a_status,
    conform_reads_a_status,
    copy_base,
    detect_registry_reads_a_record,
    domain_reads_a_status,
    guard_registry_reads_a_record,
    mutate_probe,
    plant,
    process_reads_a_record,
    run_probe,
    status_gate_guard_reads_a_record,
    unplant,
)


def scratch(tmp_path, edits=()):
    root = copy_base(tmp_path)
    plant(root, list(edits))
    return root


def directions(report) -> set[str]:
    return {v["direction"] for v in report["violations"]}


@pytest.mark.parametrize("name", PAIR_NAMES)
def test_seeded_cross_read_control_unplanted_scratch_copy_is_clean(tmp_path, name):
    root = scratch(tmp_path)
    report = run_probe(root, name)
    assert report["base"] == str(root / "byoo"), "the probe must run on the scratch copy"
    assert report["violations"] == []


@pytest.mark.parametrize("name", PAIR_NAMES)
def test_seeded_cross_read_domain_rule_reading_a_status_is_caught(tmp_path, name):
    top = build_pair(name).top
    root = scratch(tmp_path, domain_reads_a_status(top))
    report = run_probe(root, name)
    assert report["base"] == str(root / "byoo")
    assert directions(report) == {"X_P moved X_D"}, report["violations"]
    first = report["violations"][0]
    assert top in str(first["assignment"]), (
        "caught on an assignment that puts a record at the top status"
    )
    print(f"caught on {name}: {len(report['violations'])} assignments; first: {first['differs']}")


@pytest.mark.parametrize("name", PAIR_NAMES)
def test_seeded_cross_read_process_check_reading_a_record_is_caught(tmp_path, name):
    root = scratch(tmp_path, process_reads_a_record())
    report = run_probe(root, name)
    assert report["base"] == str(root / "byoo")
    assert directions(report) == {"X_D moved X_P"}, report["violations"]
    ops = {step["op"] for v in report["violations"] for step in v["change"]}
    assert "blank_field" in ops, "caught on a change that blanks a field"
    first = report["violations"][0]
    print(f"caught on {name}: {len(report['violations'])} changes; first: {first['differs']}")


def test_seeded_cross_read_the_real_base_is_never_edited(tmp_path):
    """The plants are applied to the copy only: the copy differs from the base, the base is as it was."""
    before = {p: p.read_bytes() for p in (REAL_SRC / "byoo").rglob("*.py")}
    root = scratch(tmp_path, domain_reads_a_status("x") + process_reads_a_record())
    assert not filecmp.cmp(
        root / "byoo/domain/registry.py", REAL_SRC / "byoo/domain/registry.py", False
    )
    assert before == {p: p.read_bytes() for p in (REAL_SRC / "byoo").rglob("*.py")}


def test_seeded_cross_read_a_plant_that_matches_nothing_is_refused(tmp_path):
    root = scratch(tmp_path)
    with pytest.raises(AssertionError, match="expected one match"):
        plant(root, [("byoo/domain/registry.py", "text that is not in the file", "x")])


# ---- every other place a read could sit (WP5c-U15, F1) ----

TO_STATUS = "X_P moved X_D"  # a read of a status on the domain side: moving X_P moved the findings
TO_RECORD = "X_D moved X_P"  # a read of a record on the process side: moving X_D moved a result
PLANTS = {
    # the first two plants above, so that each is also shown green once taken out
    "domain rule reads a status": (domain_reads_a_status, TO_STATUS),
    "admissibility reads a record": (lambda top: process_reads_a_record(), TO_RECORD),
    # label: (what it plants, given the pair's top status; the direction the probe must report)
    "completeness check_coverage reads a status": (completeness_reads_a_status, TO_STATUS),
    "conform reads a status (direction one)": (conform_reads_a_status, TO_STATUS),
    "StatusGate.guard reads a record (direction two)": (
        lambda top: status_gate_guard_reads_a_record(),
        TO_RECORD,
    ),
    "GuardRegistry.run reads a record": (lambda top: guard_registry_reads_a_record(), TO_RECORD),
    "DetectRegistry.evaluate reads a record": (
        lambda top: detect_registry_reads_a_record(),
        TO_RECORD,
    ),
    "check_process reads a record": (lambda top: check_process_reads_a_record(), TO_RECORD),
}


def assert_caught(report: dict, direction: str) -> None:
    """The assertion a plant test makes: the probe reports this direction, and only it."""
    assert directions(report) == {direction}, report["violations"]


@pytest.mark.parametrize("name", PAIR_NAMES)
@pytest.mark.parametrize("label", PLANTS)
def test_seeded_cross_read_each_place_a_read_could_sit_is_caught(tmp_path, name, label):
    make, direction = PLANTS[label]
    edits = make(build_pair(name).top)
    root = scratch(tmp_path, edits)
    report = run_probe(root, name)
    assert report["base"] == str(root / "byoo"), "the probe must run on the scratch copy"
    assert_caught(report, direction)
    print(
        f"{label} on {name}: red, {len(report['violations'])} samples; "
        f"first: {report['violations'][0]['differs']}"
    )
    unplant(root, edits)
    assert run_probe(root, name)["violations"] == [], "green once the read is taken out"


# ---- mutants of the probe: blind one detection, the plant must go unseen ----

BLINDED = {
    # label: (the plant it needs, the pair file and text of the detection, what the mutant puts there)
    "no completeness findings": (
        "completeness check_coverage reads a status",
        ("factors_probe.py", "for f in got]", 'for f in got if "COVER" not in f.rule]'),
    ),
    "no conform run": (
        "conform reads a status (direction one)",
        ("factors_probe.py", "for f in conform(_graph(pair, records), shapes):", "for f in ():"),
    ),
    "no gate.guard call": (
        "StatusGate.guard reads a record (direction two)",
        (
            "factors_probe.py",
            "= _norm(gate.guard(a, b, subject))",
            '= "not run"',
        ),
    ),
    "no detect call": (
        "DetectRegistry.evaluate reads a record",
        (
            "factors_probe.py",
            "= _norm(pair.detect.evaluate(dname, subject))",
            '= "not run"',
        ),
    ),
    "no check_process call": (
        "check_process reads a record",
        (
            "factors_probe.py",
            'out["check-process"] = _norm(check_process(onto, readers=pair.detect.names()))',
            'out["check-process"] = ""',
        ),
    ),
}


@pytest.mark.parametrize("label", BLINDED)
def test_seeded_cross_read_mutant_probe_blinded_to_one_detection_misses_its_plant(tmp_path, label):
    plant_label, edit = BLINDED[label]
    name = "garden"
    make, direction = PLANTS[plant_label]
    root = scratch(tmp_path, make(build_pair(name).top))
    probe = mutate_probe(tmp_path, [edit])
    report = run_probe(root, name, probe)
    assert report["base"] == str(root / "byoo")
    assert report["violations"] == [], f"{label}: the mutant still sees the plant"
    with pytest.raises(AssertionError):  # the plant test's own assertion, on the mutant's report
        assert_caught(report, direction)


def test_seeded_cross_read_mutant_probe_blind_to_the_guard_registry_misses_its_plant(tmp_path):
    """GuardRegistry.run is reached by a direct call and through the gate: both must be blinded to miss it."""
    name = "garden"
    root = scratch(tmp_path, guard_registry_reads_a_record())
    probe = mutate_probe(
        tmp_path,
        [
            (
                "factors_probe.py",
                "= _norm(pair.guards.run(gname, subject))",
                '= "not run"',
            ),
            ("factors_probe.py", "= _norm(gate.guard(a, b, subject))", '= "not run"'),
        ],
    )
    report = run_probe(root, name, probe)
    assert report["violations"] == []
    with pytest.raises(AssertionError):
        assert_caught(report, TO_RECORD)


@pytest.mark.parametrize(
    "edit",
    [
        ("factors_probe.py", "= _norm(pair.guards.run(gname, subject))", '= "not run"'),
        ("factors_probe.py", "= _norm(gate.guard(a, b, subject))", '= "not run"'),
    ],
    ids=["direct call only", "through the gate only"],
)
def test_seeded_cross_read_the_guard_registry_is_seen_by_either_call(tmp_path, edit):
    """Blind one of the two ways the probe reaches `GuardRegistry.run` and the other still sees the plant."""
    root = scratch(tmp_path, guard_registry_reads_a_record())
    report = run_probe(root, "garden", mutate_probe(tmp_path, [edit]))
    assert_caught(report, TO_RECORD)
