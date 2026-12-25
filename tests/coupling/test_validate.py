"""R-5 (CC-9, CC-8 contradictions): each decidable reason RR-56 to RR-68, in found, where, required form."""

from dataclasses import replace
from pathlib import Path

import pytest
from support.records import table_ids

from byoo.coupling import Coupling, CouplingError, Evaluator, verify_couplings

from .shelf import FACTS, TYPE, ladder, threshold

CONTRACT = Path(__file__).resolve().parents[2] / "docs" / "contracts" / "assembly-checks.md"


def codes(couplings, facts=FACTS):
    return sorted({r.id for r in verify_couplings(couplings, facts)})


def test_a_valid_declaration_has_no_reasons():
    """Elements: CC-2, CC-9."""
    assert (
        verify_couplings(
            (threshold("c1", "bud"), ladder("c1", [("sprout", "note"), ("bloom", "flag")])), FACTS
        )
        == ()
    )


AGG = Coupling(
    id="ag",
    kind="aggregate",
    constraint="d1",
    status_type=TYPE,
    reason="least advanced",
    tier="flag",
)

CASES = {
    "RR-56": (threshold("c1", "bud", id="k1"), threshold("c3", "bud", id="k1")),
    "RR-57": (threshold("c9", "bud"),),
    "RR-58": (replace(threshold("c1", "bud"), status_type="T2"),),
    "RR-59": (threshold("c1", "s7"),),
    "RR-60": (ladder("c1", [("sprout", "t5")]),),
    "RR-61": (replace(threshold("c1", "bud"), kind="waive"),),
    "RR-62": (replace(threshold("c1", "bud"), direction="domain-to-process"),),
    "RR-63": (replace(threshold("c1", "bud"), reason=""),),
    "RR-64": (ladder("c1", [("bud", "block")]),),
    "RR-65": (ladder("c1", [("sprout", None), ("sprout", "note")]),),
    "RR-66": (threshold("c1", "sprout", id="t"), ladder("c1", [("bud", None)], id="l")),
    "RR-67": (AGG,),
    "RR-68": (ladder("c2", [("seed", "note")]),),
}
FACTS_BY_CASE = {"RR-67": replace(FACTS, written_by={"d1": ("a1",)})}


@pytest.mark.parametrize("code", CASES)
def test_one_case_per_reason_rejected_with_that_code_and_no_other(code):
    """Elements: CC-2, CC-8, CC-9."""
    facts = FACTS_BY_CASE.get(code, FACTS)
    reasons = verify_couplings(CASES[code], facts)
    assert {r.id for r in reasons} == {code}, reasons
    for r in reasons:
        assert r.found and r.where and r.required


def test_every_reason_of_the_range_is_covered():
    """The reasons of the coupling constraints the contract lists (the rows of AX-19), less RR-71: the second law of
    one kind on a constraint is judged with the pair, and is tested with check 3 (`tests/assembly/test_check3.py`)."""
    rows = "\n".join(
        line for line in CONTRACT.read_text(encoding="utf-8").splitlines() if "| AX-19 |" in line
    )
    assert set(CASES) == table_ids(rows, "RR") - {"RR-71"}


def test_aggregate_without_a_writer_is_valid():
    assert verify_couplings((AGG,), FACTS) == ()


def test_invalid_declaration_refuses_evaluation_with_the_reasons():
    with pytest.raises(CouplingError) as info:
        Evaluator(CASES["RR-64"], FACTS)
    assert [r.id for r in info.value.reasons] == ["RR-64"]
    assert "RR-64" in str(info.value)


def test_all_reasons_reported_at_once():
    bad = (replace(threshold("c1", "bud", id="a"), reason=""), threshold("c9", "bud", id="a"))
    assert codes(bad) == ["RR-56", "RR-57", "RR-63"]


def test_rung_below_the_threshold_with_a_tier_is_not_a_contradiction():
    """Elements: CC-8."""
    assert (
        verify_couplings(
            (threshold("c1", "bud", id="t"), ladder("c1", [("seed", "note")], id="l")), FACTS
        )
        == ()
    )
