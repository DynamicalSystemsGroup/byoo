"""WP5f R-12: the step judges a trial copy over the checked region.

Record and neighbourhood rules are run on the touched set widened by their reach (U4's `checked_region` and
`judge_region`, which call `conform` with a focus); global rules are run whole; the findings of records
outside the region are carried from the state before. On each case below, the trial's findings equal those
of judging the whole trial copy, as sets with multiplicity (DC-15's equivalence statement), and the region
is the one the change calls for.
"""

import collections
import json

import pytest
from shelf_rdf import (
    EX,
    ONTOLOGY,
    OPERATIONS,
    REGISTRY,
    SEED,
    SHAPES,
    book,
    graph_of,
    name_of,
    shelf,
)

from byoo.domain import conform
from byoo.step import InMemoryTrialPort, RegionJudge, Request, Step, Trial, TrialCopy

CASES = {
    "a book moved to another shelf": {"c": book("s1", "C")},
    "a shelf closed": {"s1": shelf("no")},
    "a book added": {"e": book("s2", "E")},
    "a book removed": {"d": None},
    "a title edited far from the old findings": {"a": book("s1", "A, again")},
    "a title given": {"d": book("s2", "D")},
}


def stepper():
    judge = RegionJudge(REGISTRY, SHAPES, graph_of, name_of=name_of)
    port = InMemoryTrialPort(stage="", records=json.loads(json.dumps(SEED)))
    return Step(ONTOLOGY, port, operations=OPERATIONS, judge=judge), judge, port


def whole(records):
    found = conform(graph_of(TrialCopy("", records)), SHAPES, registry=REGISTRY)
    return collections.Counter((f.rule, name_of(f.record), f.tier, f.sense) for f in found)


@pytest.mark.parametrize("change", list(CASES), ids=list(CASES))
def test_the_trial_judged_over_the_region_equals_the_whole_judgement(change):
    step, _judge, _port = stepper()
    got = step.trial(Request("edit", "Kim", "keeper", {}, {"set": CASES[change]}))
    assert isinstance(got, Trial), got
    after = json.loads(json.dumps(SEED))
    for name, rec in CASES[change].items():
        if rec is None:
            del after[name]
        else:
            after[name] = rec
    assert collections.Counter((f.id, f.record, f.tier, f.sense) for f in got.findings) == whole(
        after
    )


def test_the_region_is_the_touched_set_widened_by_reach_and_a_finding_outside_it_is_carried():
    step, judge, _ = stepper()
    got = step.trial(Request("edit", "Kim", "keeper", {}, {"set": {"a": book("s1", "A, again")}}))
    region = judge.last_region
    assert region.touched == {EX.a}
    assert region.around[1] == {EX.a, EX.s1}
    # d's missing title is outside the region of its record rule: carried from the state before
    assert ("R-TITLE", "d") in {(f.id, f.record) for f in got.findings}


def test_the_state_before_is_judged_once_per_state():
    step, judge, _ = stepper()
    request = Request("edit", "Kim", "keeper", {}, {"set": {"e": book("s2", "E")}})
    step.trial(request)
    step.trial(request)
    assert judge.whole_runs == 1
