"""R-6 (PC-19, CC-5) with two status types: the as-if status is checked against the set of the type the
finding's own coupling reads, and against every type's set when no finding is judged.

The shelf fixture has one status type, so a status that is in the pairing but of the wrong type for a finding
cannot be told from a valid one there. This fixture has two: plants (seed < sprout < bud < bloom) and stages
(draft < review < final). c1 reads a plant's status, c2 a stage's. The two guards of `evaluate.py` are each
held by a test that the other guard does not catch (WP5c review, ruling of 21 Dec):

- `_admit` refuses a status in no type's set, whether or not a finding of the record is judged;
- the guard in `_grade` refuses a status that is in the pairing but not in the set of the type that finding
  reads. Without it `sset.rank` raises a plain ValueError, which is not HypotheticalRefused.
"""

import pytest

from byoo.coupling import (
    Coupling,
    Evaluator,
    Facts,
    Finding,
    HypotheticalRefused,
    OwnConstraint,
    StatusSet,
    TierSet,
    evaluate_as_if,
)

PLANT = ("seed", "sprout", "bud", "bloom")
STAGE = ("draft", "review", "final")

FACTS = Facts(
    statuses={"plant": StatusSet(PLANT), "stage": StatusSet(STAGE)},
    tiers=TierSet(("block", "flag", "note")),
    constraints={"c1": OwnConstraint("flag", "soft"), "c2": OwnConstraint("block", "hard")},
)


def _threshold(constraint: str, status_type: str, at: str) -> Coupling:
    return Coupling(
        id=f"th-{constraint}",
        kind="threshold",
        constraint=constraint,
        status_type=status_type,
        threshold=at,
        reason=f"{constraint} applies from {at}",
    )


DECLS = (_threshold("c1", "plant", "bud"), _threshold("c2", "stage", "review"))
STATE = {"p1": "seed", "d1": "draft"}
FINDINGS = [Finding("c1", "p1"), Finding("c2", "d1")]


def _as_if(record: str, status: str, findings=FINDINGS):
    ev = Evaluator(DECLS, FACTS)
    return evaluate_as_if(ev, findings, STATE.__getitem__, record, status)


def test_a_status_of_the_other_type_is_refused_for_a_finding_that_reads_a_plant():
    """Elements: PC-19, CC-5. "final" is a status of the pairing (a stage), not of the plant c1 reads."""
    with pytest.raises(HypotheticalRefused) as info:
        _as_if("p1", "final")
    r = info.value.reason
    assert r.id == "PC-19"
    assert "final" in r.found and "p1" in r.where
    assert all(n in r.required for n in PLANT)  # required: the set of the type the finding reads
    assert not any(n in r.required for n in STAGE)
    assert STATE == {"p1": "seed", "d1": "draft"}


def test_a_status_of_the_other_type_is_refused_for_a_finding_that_reads_a_stage():
    """Elements: PC-19, CC-5. The other direction: "bloom" is a plant's status, not a stage's."""
    with pytest.raises(HypotheticalRefused) as info:
        _as_if("d1", "bloom")
    r = info.value.reason
    assert "bloom" in r.found and "d1" in r.where
    assert all(n in r.required for n in STAGE)
    assert not any(n in r.required for n in PLANT)


def test_a_status_of_the_findings_own_type_is_accepted():
    """Elements: PC-19, CC-5. The control: the same fixture, a status of the right type, no refusal."""
    assert [(g.constraint, g.status) for g in _as_if("p1", "bloom")] == [("c1", "bloom")]
    assert [(g.constraint, g.status) for g in _as_if("d1", "final")] == [("c2", "final")]
    assert _as_if("p1", "seed") == ()  # below c1's threshold: judged, silent


def test_a_status_in_no_type_is_refused_naming_every_status_of_the_pairing():
    """Elements: PC-19, CC-5. Refused at the door, with the members of every type as the requirement."""
    for record in ("p1", "d1"):
        with pytest.raises(HypotheticalRefused) as info:
            _as_if(record, "fruit")
        r = info.value.reason
        assert r.id == "PC-19" and "fruit" in r.found
        assert all(n in r.required for n in (*PLANT, *STAGE))


def test_a_record_with_no_finding_is_refused_for_a_status_in_no_type():
    """Elements: PC-19, CC-5. `_admit` alone: no finding of "q9" is graded, so the guard in `_grade` is not
    reached, yet "fruit" is refused."""
    with pytest.raises(HypotheticalRefused) as info:
        _as_if("q9", "fruit")
    assert "fruit" in info.value.reason.found and "q9" in info.value.reason.where
    with pytest.raises(HypotheticalRefused):
        _as_if("q9", "fruit", findings=[])  # no findings at all


def test_a_record_with_no_finding_accepts_a_status_of_any_type():
    """Elements: PC-19, CC-5. Current behaviour, not a contract: CC-5 and PC-19 say nothing about a record
    with no finding. `_admit` checks the union of all types (evaluate.py:70-75) because the evaluator has no
    record-to-type map, so a status of either type is admitted and nothing is graded for it."""
    for status in ("final", "bloom"):
        assert _as_if("q9", status) == ()
        assert _as_if("q9", status, findings=[]) == ()
