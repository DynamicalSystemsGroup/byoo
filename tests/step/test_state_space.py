"""DC-16: the refusal of a result outside the state space counts only the hard findings an action introduces.

A finding is named by its kind (constraint, completeness rule or coupling constraint), id and record. A hard
finding of the trial copy is introduced when that triple has no hard finding in the state before. If any is
introduced, the landing is refused (`not-in-state-space`), carrying the introduced findings; findings that
were already there are reported and do not refuse; a soft finding never refuses.
"""

from step_kit import book, fingerprint, make, put

from byoo.step import (
    DomainRefusalKind,
    Finding,
    Landing,
    StateSpaceRefusal,
    Step,
    Trial,
    WholeJudge,
    introduced,
)
from byoo.step import Judgement

OUTSIDE = {"b1": book(title=None), "b2": book("Two")}  # a state already outside X: b1 has no title


def test_the_kind_is_the_domain_side_one_and_not_a_process_kind():
    from byoo.process import RefusalKind

    assert DomainRefusalKind.NOT_IN_STATE_SPACE == "not-in-state-space"
    assert "not-in-state-space" not in {k.value for k in RefusalKind}
    assert len(RefusalKind) == 10


def test_an_action_that_repairs_a_state_outside_x_lands():
    step, port = make(OUTSIDE)
    got = step.land(put({"b1": book("One, repaired")}))
    assert isinstance(got, Landing), got
    assert port.records["b1"]["title"] == "One, repaired"
    assert not any(f.sense == "hard" for f in got.findings)


def test_an_action_that_leaves_an_old_finding_alone_lands_and_reports_it():
    step, port = make(OUTSIDE)
    got = step.land(put({"b3": book("Three")}))
    assert isinstance(got, Landing), got
    assert [(f.id, f.record) for f in got.findings if f.sense == "hard"] == [("hard_title", "b1")]
    assert "b3" in port.records


def test_an_action_that_adds_a_new_hard_finding_is_refused_with_only_the_new_one():
    step, port = make(OUTSIDE)
    before = fingerprint(step, port)
    got = step.land(put({"b3": book(title=None)}))
    assert isinstance(got, StateSpaceRefusal)
    assert got.kind is DomainRefusalKind.NOT_IN_STATE_SPACE
    assert [(f.kind, f.id, f.record) for f in got.findings] == [("constraint", "hard_title", "b3")]
    assert [(f.id, f.record) for f in got.present] == [("hard_title", "b1")]
    assert fingerprint(step, port) == before


def test_a_trial_that_would_add_one_is_refused_the_same_way():
    step, port = make(OUTSIDE)
    got = step.trial(put({"b3": book(title=None)}))
    assert isinstance(got, StateSpaceRefusal) and got.findings[0].record == "b3"
    assert isinstance(step.trial(put({"b3": book("Three")})), Trial)


def test_a_soft_finding_never_refuses():
    step, port = make()
    got = step.land(put({"b3": book("Three", colour=None)}))
    assert isinstance(got, Landing)
    assert [(f.id, f.sense) for f in got.findings] == [("soft_colour", "soft")]


def hard(kind, rid, record):
    return Finding(kind, rid, record, "violation", "hard", "")


def test_the_key_is_kind_id_and_record():
    before = (hard("constraint", "r1", "a"),)
    same = hard("constraint", "r1", "a")
    assert introduced(Judgement(before, (same,))) == ()
    for other in (
        hard("completeness rule", "r1", "a"),  # another kind, same id and record
        hard("constraint", "r2", "a"),  # another id
        hard("constraint", "r1", "b"),  # another record
        hard("coupling constraint", "r1", "a"),
    ):
        assert introduced(Judgement(before, (other,))) == (other,), other


def test_a_finding_soft_before_and_hard_after_is_introduced():
    before = (Finding("constraint", "r1", "a", "warning", "soft", ""),)
    after = (hard("constraint", "r1", "a"),)
    assert introduced(Judgement(before, after)) == after


def test_the_message_of_a_finding_does_not_take_part_in_the_key():
    before = (Finding("constraint", "r1", "a", "violation", "hard", "one wording"),)
    after = (Finding("constraint", "r1", "a", "violation", "hard", "another wording"),)
    assert introduced(Judgement(before, after)) == ()


def test_a_judge_is_handed_the_state_before_and_the_trial_copy():
    seen = []

    def findings_of(copy):
        seen.append(sorted(copy.records))
        return ()

    step, _ = make()
    step2 = Step(step.ontology, step.port, operations=step.operations, judge=WholeJudge(findings_of))
    step2.trial(put({"b3": book("Three")}))
    assert seen == [["b1", "b2"], ["b1", "b2", "b3"]]
