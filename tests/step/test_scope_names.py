"""DC-7 through the name map (PC-35): a record of the process side's type name is asked the scope values of the
domain type that name maps to.

The step compares the mapped image of a written record's type with the mapped images of the types an action
lists (PC-13, `check_writes`); the scope check reads the type of a record the same way, so a state that holds
the process side's names and one that holds the domain's names are asked alike, and a name with no entry is its
own image. With no map nothing changes.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime

import pytest

from byoo.assembly.domain import DomainDeclaration, TypeDecl
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Refusal,
    Role,
    RoleKind,
)
from byoo.step import InMemoryTrialPort, Request, ScopeDeclaration, Step

AT = datetime(2026, 12, 22, 12, tzinfo=UTC)
MAP = {"Doc": "doc", "Tag": "tag", "Plain": "plain"}
"""The process side's names to the domain's (PC-35)."""
DOM = DomainDeclaration(
    types=(
        TypeDecl("doc", identity="name", scopes=("region", "phase")),
        TypeDecl("tag", identity="name", scopes=("region",)),
        TypeDecl("plain", identity="name"),
    ),
    dimensions={"region": ("r1", "r2"), "phase": ()},
)
ALL = ("Doc", "Tag", "Plain", "doc", "tag", "plain")
ONT = ProcessOntology(
    roles=(Role("op", RoleKind.PERSON),),
    actions=(Action("put", Effect.RECORD, writes=ALL, supports_trial=True),),
    admissibility=(AdmissibilityEntry("put"),),
    always_admissible=frozenset(),
)


def _put(copy_, params):
    for name, record in params["records"].items():
        copy_.records[name] = json.loads(json.dumps(record))


def clock():
    return AT


def step(names):
    kw = {} if names is None else {"record_names": names}
    return Step(
        ONT,
        InMemoryTrialPort("", {}),
        {"put": _put},
        clock=clock,
        scopes=ScopeDeclaration.of(DOM),
        **kw,
    )


def put(**records):
    return Request("put", "Kim", "op", {}, {"records": records})


def cause(got):
    return got.cause if isinstance(got, Refusal) else "none"


DOC = {"region": "r1", "phase": "p1"}


@pytest.mark.parametrize(
    ("record", "expected"),
    [
        ({"type": "Doc", "scopes": DOC}, "none"),
        ({"type": "Doc"}, "scope-value"),
        ({"type": "Doc", "scopes": {"region": "r1"}}, "scope-value"),
        ({"type": "Doc", "scopes": {**DOC, "epoch": "e"}}, "scope-value"),
        ({"type": "Doc", "scopes": {"region": "r9", "phase": "p1"}}, "scope-value"),
        ({"type": "Tag", "scopes": {"region": "r2"}}, "none"),
        ({"type": "Tag", "scopes": DOC}, "scope-value"),
        ({"type": "Plain"}, "none"),
        ({"type": "Plain", "scopes": {"region": "r1"}}, "scope-value"),
    ],
    ids=[
        "the values the mapped type uses",
        "none where the mapped type uses two",
        "one of two",
        "a dimension the mapped type does not use",
        "a value that is no member",
        "a second mapped type",
        "a dimension of another type",
        "a mapped type that uses none",
        "values on a mapped type that uses none",
    ],
)
def test_a_record_of_a_process_side_name_is_asked_the_values_of_the_type_it_maps_to(
    record, expected
):
    assert cause(step(MAP).trial(put(x=record))) == expected


@pytest.mark.parametrize(
    ("record", "expected"),
    [
        ({"type": "doc", "scopes": DOC}, "none"),
        ({"type": "doc"}, "scope-value"),
        ({"type": "plain"}, "none"),
    ],
    ids=[
        "the domain's own name, values held",
        "the domain's own name, none held",
        "no values asked",
    ],
)
def test_a_record_of_a_domain_name_is_asked_the_same_with_the_map_given(record, expected):
    assert cause(step(MAP).trial(put(x=record))) == expected


def test_the_landing_asks_the_mapped_type_too():
    assert cause(step(MAP).land(put(x={"type": "Doc"}))) == "scope-value"
    assert cause(step(MAP).land(put(x={"type": "Doc", "scopes": DOC}))) == "none"


def test_with_no_map_a_process_side_name_is_a_type_that_uses_no_dimension():
    assert cause(step(None).trial(put(x={"type": "Doc", "scopes": DOC}))) == "scope-value"
    assert cause(step(None).trial(put(x={"type": "Doc"}))) == "none"


def test_the_refusal_names_the_record_and_the_type_as_the_state_holds_it():
    got = step(MAP).trial(put(x={"type": "Doc"}))
    assert isinstance(got, Refusal) and "`Doc`" in got.found and "`x`" in got.found
    assert "`region`" in got.found and "`phase`" in got.found


def test_refuse_reads_the_map_it_is_given():
    ours = ScopeDeclaration.of(DOM)
    record = {"type": "Doc", "scopes": DOC}
    assert ours.refuse(["x"], {"x": record}, MAP) is None
    assert ours.refuse(["x"], {"x": record}) is not None
    assert ours.refuse(["x"], {"x": {"type": "Doc"}}, MAP) is not None
    assert ours.refuse(["x"], {"x": {"type": "Doc"}}, {}) is None


def test_a_type_that_is_not_an_exact_text_is_no_type_through_the_map_either():
    class Kind(str):
        def __hash__(self):
            raise RuntimeError("the hash of a type was asked")

    ours = ScopeDeclaration.of(DOM)
    record = {"type": Kind("Doc"), "scopes": DOC}
    got = ours.refuse(["x"], {"x": record}, MAP)
    assert got is not None and got.cause == "scope-value"
