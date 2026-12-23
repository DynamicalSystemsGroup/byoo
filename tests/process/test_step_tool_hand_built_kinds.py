"""The step and the concrete tool handed by hand a part that is of the wrong kind: the declarations a step reads
(its ontology, the operations and the record names it is given, the scope declaration and the waiver route), the
request and the trial it is asked about, and the parts of the pairing a tool is built of, give a bounded reason (a
`ValueError` at construction, or a refusal where the entry answers with one), not an `AttributeError` or a
`TypeError`, and no method of the value runs. Collaborators the author supplies (the port, a registry of guards, the
clock, the judge) are not declarations: they are the author's own objects and are not judged here.
"""

from __future__ import annotations

from dataclasses import replace
from functools import partial

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import NOT_ONTOLOGIES, ONTOLOGY, outcome, verdict

from byoo.assembly import ConcreteTool
from byoo.process import Refusal, RefusalKind
from byoo.step import InMemoryTrialPort, Request, Step


@pytest.fixture(autouse=True)
def _clean():
    kit.CALLS.clear()


REQUEST = Request(action="act", actor="p", role="R", attachments={"n": 1}, params={})


def make(**over):
    kw = {"ontology": ONTOLOGY, "port": InMemoryTrialPort(), "operations": {}}
    kw.update(over)
    return Step(**kw)


NOT_DECLARED = {k: v for k, v in NOT_ONTOLOGIES.items() if k not in ("none",)}
# a map is given as a mapping, as an object with `keys` and `__getitem__`, or as pairs: what iterates is read as pairs
MAPS = {k: v for k, v in NOT_DECLARED.items() if k not in ("a dict", "an empty list", "a probe")}
MAPS["a bare probe"] = kit.Bare()


CASES = [(p, k, v) for p in ("scopes", "waivers") for k, v in NOT_DECLARED.items()] + [
    (p, k, v) for p in ("operations", "record_names") for k, v in MAPS.items()
]


@pytest.mark.parametrize(
    ("part", "value"), [c[::2] for c in CASES], ids=[f"{c[0]}-{c[1]}" for c in CASES]
)
def test_a_step_handed_a_declaration_of_the_wrong_kind_gives_a_bounded_reason(part, value):
    got, exc = outcome(lambda: make(**{part: value}).land(REQUEST))
    assert exc is not None or isinstance(got, Refusal), kit.brief(got, exc)
    assert verdict(got, exc) is None, verdict(got, exc)


@pytest.mark.parametrize("value", NOT_DECLARED.values(), ids=NOT_DECLARED)
def test_a_step_asked_about_a_value_that_is_no_request_refuses_it(value):
    for ask in ("trial", "land"):
        got, exc = outcome(partial(getattr(make(), ask), value))
        assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
            got, exc
        )
        assert verdict(got, exc) is None, verdict(got, exc)


@pytest.mark.parametrize(
    "value", [v for k, v in NOT_DECLARED.items() if v is not None], ids=lambda v: type(v).__name__
)
def test_a_landing_on_a_value_that_is_no_trial_refuses_it(value):
    got, exc = outcome(lambda: make().land(REQUEST, value))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
        got, exc
    )
    assert verdict(got, exc) is None, verdict(got, exc)


PAIR_PARTS = ("process", "domain", "tiers", "pair")
TOOL_USES = {
    "pairing_version": lambda t: t.pairing_version,
    "admissibility": lambda t: t.admissibility(),
    "permissions": lambda t: t.permissions(),
    "status_gate": lambda t: t.status_gate(),
    "evaluator": lambda t: t.evaluator(),
    "tier_set": lambda t: t.tier_set(),
    "scope_declaration": lambda t: t.scope_declaration(),
    "waiver_route": lambda t: t.waiver_route(),
    "waiver_desk": lambda t: t.waiver_desk(),
    "step": lambda t: t.step(InMemoryTrialPort(), {}),
}


@pytest.mark.parametrize("value", NOT_ONTOLOGIES.values(), ids=NOT_ONTOLOGIES)
@pytest.mark.parametrize("part", PAIR_PARTS)
def test_a_tool_of_a_pairing_with_a_part_of_the_wrong_kind_is_a_value_error(part, value):
    got, exc = outcome(lambda: ConcreteTool(replace(kit.pairing(), **{part: value})))
    assert type(exc) is ValueError and verdict(got, exc) is None, verdict(got, exc) or kit.brief(
        got, exc
    )


NOT_PAIRINGS = {k: v for k, v in NOT_ONTOLOGIES.items() if k != "a pairing"}


@pytest.mark.parametrize("value", NOT_PAIRINGS.values(), ids=NOT_PAIRINGS)
def test_a_tool_of_a_value_that_is_no_pairing_is_a_value_error(value):
    got, exc = outcome(lambda: ConcreteTool(value))
    assert type(exc) is ValueError and verdict(got, exc) is None, verdict(got, exc) or kit.brief(
        got, exc
    )


@pytest.mark.parametrize("use", TOOL_USES.values(), ids=TOOL_USES)
def test_a_tool_of_an_accepted_pairing_is_used_as_before(use):
    _got, exc = outcome(lambda: use(ConcreteTool(kit.pairing())))
    assert exc is None, f"{type(exc).__name__}: {str(exc)[:120]}"
