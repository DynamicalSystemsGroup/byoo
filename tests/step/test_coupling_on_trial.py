"""WP5f R-9 (CC-7(c)): a trial copy is judged with the pairing's couplings in force.

A test pairing with a threshold coupling on the shelf rule (a book on a closed shelf is a finding only once
the book's status is `final`) yields a trial whose finding carries the coupling's id, the status read and
the tier. The same pairing with no coupling yields findings with none, and reads no status (CC-1). The
status is read from the trial copy, so a trial that changes it is judged under the new status. Couplings
have no locality: they are judged whole on the trial copy.
"""

import json

from shelf_rdf import ONTOLOGY, OPERATIONS, REGISTRY, SEED, SHAPES, book, graph_of, name_of

from byoo.coupling import Coupling, Evaluator, Facts, OwnConstraint, StatusSet, TierSet
from byoo.step import InMemoryTrialPort, RegionJudge, Request, Step, Trial

COUPLING = Coupling(
    "K-final",
    "threshold",
    "R-SHELF",
    "book",
    "a book is held to an open shelf once it is final",
    threshold="final",
)
FACTS = Facts(
    statuses={"book": StatusSet(("open", "final"))},
    tiers=TierSet(("violation", "warning")),
    constraints={rid: OwnConstraint(r.tier, r.sense) for rid, r in REGISTRY.rules.items()},
)


def status_of(copy, name):
    return copy.records[name]["status"]


def stepper(couplings=(COUPLING,), status=status_of):
    judge = RegionJudge(
        REGISTRY,
        SHAPES,
        graph_of,
        name_of=name_of,
        evaluator=Evaluator(couplings, FACTS),
        status_of=status,
    )
    port = InMemoryTrialPort(stage="", records=json.loads(json.dumps(SEED)))
    return Step(ONTOLOGY, port, operations=OPERATIONS, judge=judge)


FINAL_C = Request("edit", "Kim", "keeper", {}, {"set": {"c": book("s2", "C", status="final")}})


def shelf_findings(trial):
    return [f for f in trial.findings if f.record in {"c", "d"} and f.sense == "soft"]


def test_the_trial_finding_carries_the_coupling_the_status_read_and_the_tier():
    step = stepper()
    got = step.trial(FINAL_C)
    assert isinstance(got, Trial), got
    (c,) = [f for f in got.findings if f.record == "c"]
    assert (c.kind, c.id, c.coupling, c.status, c.tier) == (
        "coupling constraint",
        "K-final",
        "K-final",
        "final",
        "warning",
    )
    # d is still `open`: below the threshold, its shelf finding is not made
    assert [f for f in got.findings if f.record == "d" and f.coupling == "K-final"] == []


def test_the_status_is_read_from_the_trial_copy_not_the_stored_state():
    step = stepper()
    before = step.trial(Request("edit", "Kim", "keeper", {}, {"set": {"e": book("s1", "E")}}))
    assert [f for f in before.findings if f.record == "c"] == []  # c is `open` in the state
    after = step.trial(FINAL_C)
    assert [f.status for f in after.findings if f.record == "c"] == ["final"]


def test_with_no_coupling_the_findings_carry_none_and_no_status_is_read():
    def never(copy, name):
        raise AssertionError("a status was read with no coupling declared")

    step = stepper(couplings=(), status=never)
    got = step.trial(FINAL_C)
    assert isinstance(got, Trial), got
    shelf = [f for f in got.findings if f.id == "R-SHELF"]
    assert {f.record for f in shelf} == {"c", "d"}
    assert all(f.coupling is None and f.status is None for f in got.findings)
    assert all(f.kind != "coupling constraint" for f in got.findings)
