"""MX-3: admissibility reads the status of every record a request names.

A request names the records it acts on in `params["record"]` (one) and `params["records"]` (several). Each
named record that exists is asked about at its status, and the first that refuses refuses the request,
before anything is tried. Records the trial touches without naming them are judged by the trial's findings
(DC-16), not by admissibility.
"""

from byoo.process import (
    Action,
    AdmissibilityCause,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    StatusScheme,
)
from byoo.step import InMemoryTrialPort, Landing, Request, Step, Trial

ONTOLOGY = ProcessOntology(
    roles=(Role("p", RoleKind.PERSON),),
    status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
    actions=(Action("pair", Effect.RECORD, writes=("doc",), supports_trial=True),),
    admissibility=(
        AdmissibilityEntry("pair"),
        AdmissibilityEntry(
            "pair", status="locked", admit=False, reason="a locked doc is not paired"
        ),
    ),
)


def _pair(copy, params):
    names = [params["record"]] if "record" in params else list(params["records"])
    for name in names:
        copy.records[name]["mate"] = "-".join(names)


def make():
    port = InMemoryTrialPort(
        stage="",
        records={
            "a": {"type": "doc", "status": "open"},
            "b": {"type": "doc", "status": "locked"},
            "c": {"type": "doc", "status": "open"},
        },
    )
    return Step(ONTOLOGY, port, operations={"pair": _pair}), port


def test_the_second_named_record_s_status_refuses_a_two_record_action():
    step, port = make()
    for act in (step.trial, step.land):
        got = act(Request("pair", "Ann", "p", {}, {"records": ("a", "b")}))
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE, got
        assert got.cause is AdmissibilityCause.REFUSED_BY_ENTRY
        assert "locked" in got.where
    assert "mate" not in port.records["a"]


def test_one_record_named_whose_status_admits_it_still_passes():
    step, port = make()
    assert isinstance(step.trial(Request("pair", "Ann", "p", {}, {"record": "a"})), Trial)
    assert isinstance(step.land(Request("pair", "Ann", "p", {}, {"record": "a"})), Landing)
    assert port.records["a"]["mate"] == "a"


def test_two_records_both_admitted_pass():
    step, _ = make()
    got = step.land(Request("pair", "Ann", "p", {}, {"records": ("a", "c")}))
    assert isinstance(got, Landing) and got.touched == {"a", "c"}


def test_the_single_and_the_several_are_both_read():
    step, _ = make()
    got = step.trial(Request("pair", "Ann", "p", {}, {"record": "a", "records": ("c", "b")}))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE
