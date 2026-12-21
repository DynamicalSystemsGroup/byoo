"""Mission R-11, no coupling declared (WP5c R-28; unit U12): the two factors are independent.

On a pair that declares no coupling, in both directions, in a fresh interpreter (`factors_probe.py`):

- X_P moves, X_D does not: for every sampled assignment of stage and status to the process state, the
  findings on every domain record equal those under the initial state;
- X_D moves, X_P does not: for every sampled change to the records (delete, blank a field, a value outside
  its set, a dangling reference, a clone), every result the process side gives over X_P alone is unchanged.

Two pairs: WP5b's shelf domain with WP5a's test process pairing (`LAB`), and a minimal second pair of the
tests' own (`garden`) sharing no name with it. Sampling is `random.Random(SEED)`, SEED = 20261220, with 16 or
17 assignments and 17 changes a pair; every sampled assignment and change is printed (`pytest -s`) and is
named in the message of a failure. `test_seeded_cross_read.py` shows that this check catches a planted
violation; without that, a pass here would say nothing.

The listing is also written to a file under pytest's temporary directory (`listing-<pair>.txt`, kept after
the run, its path attached to the test as the property `listing_file` and so present in a junit report), so
that it survives without `pytest -s` (WP5c-U15, follow-up F5).
"""

import json
from pathlib import Path

import pytest
from factors_pairs import GARDEN_RULES, PAIR_NAMES, SHELF_RULES
from factors_probe import OPS, SEED, sample_assignments, sample_changes
from factors_scratch import REAL_SRC, run_probe


def listing(report: dict) -> str:
    lines = [f"pair {report['pair']}, seed {report['seed']}, base {report['base']}"]
    lines += [f"  X_P assignment {i}: {json.dumps(a)}" for i, a in enumerate(report["assignments"])]
    lines += [f"  X_D change {i}: {json.dumps(c)}" for i, c in enumerate(report["changes"])]
    return "\n".join(lines)


@pytest.fixture(scope="module", params=PAIR_NAMES)
def report(request) -> dict:
    return run_probe(REAL_SRC, request.param)


def test_no_coupling_pair_declares_none():
    """The two pairs' rule declarations carry no status behaviour: nothing reads status across the factors."""
    for decl in (SHELF_RULES, GARDEN_RULES):
        for rid, rule in decl["rules"].items():
            assert "status" not in rule, rid


def test_no_coupling_the_factors_are_independent_both_directions(report):
    """Elements: CC-1."""
    print(listing(report))
    assert report["base"] == str(REAL_SRC / "byoo"), "the probe must run on the real base"
    assert report["violations"] == [], listing(report)


def test_no_coupling_the_check_is_not_vacuous(report):
    """Each factor does move under its own inputs, so 'no difference' across the other's is a finding."""
    s = report["sensitivity"]
    assert s["baseline findings"] > 0
    assert s["findings differ across changed records"]
    assert s["process results differ across assignments"]
    assert s["assignments run"] >= 16 and s["changes run"] >= 17


def test_no_coupling_the_listed_samples_are_the_ones_that_ran(report):
    """The report lists what the probe ran, and it equals what the seed gives when asked again."""
    import random

    from factors_pairs import build_pair

    pair = build_pair(report["pair"])
    assert report["seed"] == SEED
    assert report["assignments"] == sample_assignments(pair, random.Random(SEED))
    assert report["changes"] == sample_changes(pair, random.Random(SEED))


@pytest.mark.parametrize("name", PAIR_NAMES)
def test_no_coupling_samples_are_seeded_and_cover_every_status_and_kind_of_change(name):
    import random

    from factors_pairs import build_pair

    pair = build_pair(name)
    scheme = pair.onto.status_schemes[0]
    assignments = sample_assignments(pair, random.Random(SEED))
    uniform = {
        next(iter(set(a["statuses"].values())))
        for a in assignments
        if len(set(a["statuses"].values())) == 1
    }
    assert uniform == set(scheme.values)
    changes = sample_changes(pair, random.Random(SEED))
    assert {step["op"] for ch in changes for step in ch} == set(OPS)


@pytest.fixture(scope="module")
def listing_file(report, tmp_path_factory) -> Path:
    """The sample listing as a file that outlives the run, so that it is kept without `pytest -s`."""
    path = tmp_path_factory.mktemp("listing") / f"listing-{report['pair']}.txt"
    path.write_text(listing(report) + "\n", encoding="utf-8")
    return path


def test_no_coupling_the_samples_are_listed_in_a_file(report, listing_file, record_property):
    """Every sampled assignment and change is in the listing file: it is not lost when output is captured."""
    record_property("listing_file", str(listing_file))
    print(listing(report))
    lines = listing_file.read_text(encoding="utf-8").splitlines()
    assert lines, "the listing is empty"
    assert lines[0].startswith(f"pair {report['pair']}, seed {SEED}")
    assert len(lines) == 1 + len(report["assignments"]) + len(report["changes"])
    assert len(report["assignments"]) >= 16 and len(report["changes"]) >= 17
    for i, a in enumerate(report["assignments"]):
        assert f"  X_P assignment {i}: {json.dumps(a)}" in lines
    for i, c in enumerate(report["changes"]):
        assert f"  X_D change {i}: {json.dumps(c)}" in lines


def test_no_coupling_the_probe_runs_a_pair_that_declares_none_either():
    """The completeness rule the probe adds to each pair carries no status behaviour either."""
    from factors_pairs import GARDEN_PROBE_RULES, SHELF_PROBE_RULES

    for decl in (SHELF_PROBE_RULES, GARDEN_PROBE_RULES):
        for rid, rule in decl["rules"].items():
            assert "status" not in rule, rid
