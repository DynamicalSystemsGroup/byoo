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
"""

import filecmp

import pytest
from factors_pairs import PAIR_NAMES, build_pair
from factors_scratch import (
    REAL_SRC,
    copy_base,
    domain_reads_a_status,
    plant,
    process_reads_a_record,
    run_probe,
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
