"""The checks that read a process ontology find the same reasons as before they were made to scale: the same
texts, in the same order, in the same number.

`golden/process_checks_before.json` holds, for each case, the digest of each reason a check found, in the order
found. It was written by running `process_scaling_cases.py` on the checks as they were before the change (the
sources of that commit, in a scratch copy), never by hand. The cases are the two shipped pairings as they are and
each with a repeated transition, a repeated status change, a stage no move enters, a second field name for a type,
a repeated action, no readers and a citation of a role nobody declares; 80 seeded small pairings with the faults of
form the checks look for; and 120 seeded small lifecycles (the walk that finds the stages no move enters). Each
pairing is run through every check that reads the process declarations and through `check`, and every case that
has a record is judged as the record says.
"""

import json
from pathlib import Path

import pytest
from process_scaling_cases import digests, equivalence_cases

GOLDEN = Path(__file__).resolve().parent / "golden" / "process_checks_before.json"


@pytest.fixture(scope="module")
def before() -> dict:
    return json.loads(GOLDEN.read_text())


@pytest.fixture(scope="module")
def now() -> dict:
    return equivalence_cases()


def test_the_cases_are_the_ones_the_record_holds(before, now):
    assert sorted(now) == sorted(before)
    assert len(before) >= 200


@pytest.mark.parametrize("case", sorted(json.loads(GOLDEN.read_text())))
def test_a_check_finds_the_reasons_it_found_before_in_the_order_it_found_them(case, before, now):
    assert sorted(now[case]) == sorted(before[case])
    for family, lines in now[case].items():
        found = digests(lines)
        recorded = before[case][family]
        assert len(found) == len(recorded), (
            f"{case}, {family}: {len(found)} reasons, was {len(recorded)}"
        )
        for k, (got, was) in enumerate(zip(found, recorded, strict=True)):
            assert got == was, f"{case}, {family}, reason {k}: {lines[k]}"


def test_the_record_holds_reasons_of_every_family_of_check():
    held = json.loads(GOLDEN.read_text())
    families = {
        f: sum(len(c[f]) for c in held.values() if f in c) for c in held.values() for f in c
    }
    assert all(
        families[f] > 0 for f in ("process", "names", "tiers", "attributes", "pair", "check")
    ), families
