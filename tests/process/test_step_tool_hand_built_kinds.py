"""The step and the concrete tool handed by hand a part that is of the wrong kind: the declarations a step reads
(its ontology, the operations and the record names it is given, the scope declaration and the waiver route), the
request and the trial it is asked about, and the parts of the pairing a tool is built of, give a bounded reason (a
`ValueError` at construction, or a refusal where the entry answers with one), not an `AttributeError` or a
`TypeError`, and no method of the value runs. Collaborators the author supplies (the port, a registry of guards, the
clock, the judge) are not declarations: they are the author's own objects and are not judged here.
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from functools import partial

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import NOT_ONTOLOGIES, ONTOLOGY, outcome, routed, verdict

from byoo.assembly import ConcreteTool
from byoo.process import Refusal, RefusalKind
from byoo.step import InMemoryTrialPort, Request, Step


@pytest.fixture(autouse=True)
def _clean():
    kit.CALLS.clear()


REQUEST = Request(action="act", actor="p", role="R", attachments={"n": 1}, params={})


def at_a():
    return InMemoryTrialPort("A", {})


def make(**over):
    kw = {"ontology": ONTOLOGY, "port": InMemoryTrialPort(), "operations": {}}
    kw.update(over)
    return Step(**kw)


NOT_DECLARED = {k: v for k, v in NOT_ONTOLOGIES.items() if k not in ("none",)}
# a map is given as a mapping, as an object with `keys` and `__getitem__`, or as pairs: what iterates is read as pairs
MAPS = {k: v for k, v in NOT_DECLARED.items() if k not in ("a dict", "an empty list", "a probe")}
MAPS["a bare probe"] = kit.Bare()
# Each site keeps one value of the wrong kind; the whole catalogue runs once at the shared reading (`view`, and
# `kind_refusal`: `test_engines_non_ontology.py`; the step's maps at `_mapped`, below), and each site is checked to
# hand its value to it. A part of a pairing other than the process ontology is read by no shared check (a duck is
# simply read), so it keeps every value.
KEPT = "a text subclass whose methods raise"
ONE = {KEPT: NOT_DECLARED[KEPT]}


CASES = [(p, KEPT, NOT_DECLARED[KEPT]) for p in ("scopes", "waivers", "operations", "record_names")]


@pytest.mark.parametrize(
    ("part", "value"), [c[::2] for c in CASES], ids=[f"{c[0]}-{c[1]}" for c in CASES]
)
def test_a_step_handed_a_declaration_of_the_wrong_kind_gives_a_bounded_reason(part, value):
    def act(copy, params):
        copy.records["r1"] = {"type": "T"}

    # the maps are read where the step is made; the scope declaration and the waiver route where a request lands (at
    # stage A, where it is admissible, so that they are read)
    got, exc = outcome(
        lambda: make(**{"operations": {"act": act}, part: value, "port": at_a()}).land(REQUEST)
    )
    assert exc is not None or isinstance(got, Refusal), kit.brief(got, exc)
    assert verdict(got, exc, quiet=False) is None, verdict(got, exc, quiet=False)


@pytest.mark.parametrize("value", ONE.values(), ids=ONE)
def test_a_step_asked_about_a_value_that_is_no_request_refuses_it(value):
    for ask in ("trial", "land"):
        got, exc = outcome(partial(getattr(make(), ask), value))
        assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
            got, exc
        )
        assert verdict(got, exc) is None, verdict(got, exc)


@pytest.mark.parametrize("value", ONE.values(), ids=lambda v: type(v).__name__)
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


# a tool built by hand reads its pairing where it is used (as the parent did): the use that reads each part
PART_USES = {
    "process": lambda t: t.admissibility().check("act", stage="A"),
    "domain": lambda t: t.pairing_version,
    "tiers": lambda t: t.tier_set(),
    "pair": lambda t: t.step(InMemoryTrialPort(), {}),
}
# a probe answers every attribute and a class carries the defaults of its fields: they are read as the ducks they are
WRONG_PARTS = {
    k: v for k, v in NOT_ONTOLOGIES.items() if k not in ("a probe", "the ontology class itself")
}
WRONG_PARTS["a bare probe"] = kit.Bare()


def is_bounded_reading(exc) -> bool:
    """A `NotReadable`, or (a part of a part) the `AttributeError` or `TypeError` of the parent, whose text names
    the kind and is one bounded line."""
    return isinstance(exc, (ValueError, AttributeError, TypeError)) and kit.one_line(str(exc))


PART_CASES = [(p, k) for p in PAIR_PARTS for k in WRONG_PARTS if p != "process" or k == KEPT]


@pytest.mark.parametrize(("part", "key"), PART_CASES, ids=[f"{p}-{k}" for p, k in PART_CASES])
def test_a_tool_of_a_pairing_with_a_part_of_the_wrong_kind_gives_a_bounded_reason_where_it_is_read(
    part, key
):
    value = WRONG_PARTS[key]
    tool = kit.accepted(  # built as the parent built it
        lambda: ConcreteTool(replace(kit.pairing(), **{part: value}))
    )
    got, exc = outcome(lambda: PART_USES[part](tool))
    assert is_bounded_reading(exc) or got is not None, kit.brief(got, exc)


NOT_PAIRINGS = {k: v for k, v in WRONG_PARTS.items() if k != "a pairing"}


@pytest.mark.parametrize("value", ONE.values(), ids=ONE)
@pytest.mark.parametrize("use", TOOL_USES.values(), ids=TOOL_USES)
def test_a_tool_of_a_value_that_is_no_pairing_gives_a_bounded_reason_where_it_is_read(use, value):
    tool = kit.accepted(lambda: ConcreteTool(value))
    got, exc = outcome(lambda: use(tool))
    assert isinstance(exc, ValueError) and is_bounded_reading(exc), kit.brief(got, exc)


@pytest.mark.parametrize("use", TOOL_USES.values(), ids=TOOL_USES)
def test_a_tool_of_an_accepted_pairing_is_used_as_before(use):
    _got, exc = outcome(lambda: use(ConcreteTool(kit.pairing())))
    assert exc is None, f"{type(exc).__name__}: {str(exc)[:120]}"


def _act(copy, params):
    copy.records["r1"] = {"type": "T"}


# ---- the whole catalogue of maps at the step's shared reading, and each site routed through it

STEP = importlib.import_module("byoo.step.step")


@pytest.mark.parametrize("value", MAPS.values(), ids=MAPS)
def test_every_value_that_is_no_map_is_a_bounded_reason_where_the_step_reads_its_maps(value):
    got, exc = outcome(lambda: STEP._mapped(value, "the operations"))
    assert isinstance(exc, ValueError), kit.brief(got, exc)
    assert verdict(got, exc, quiet=False) is None, verdict(got, exc, quiet=False)


ROUTES = {
    **{
        f"the {p}": (
            STEP,
            "view",
            lambda v, p=p: make(operations={"act": _act}, port=at_a(), **{p: v}).land(REQUEST),
        )
        for p in ("scopes", "waivers")
    },
    **{
        f"the {p}": (STEP, "_mapped", lambda v, p=p: make(**{p: v}))
        for p in ("operations", "record_names")
    },
    **{
        f"the request, {a}": (STEP, "kind_refusal", lambda v, a=a: getattr(make(), a)(v))
        for a in ("trial", "land")
    },
    "the trial": (STEP, "kind_refusal", lambda v: make().land(REQUEST, v)),
    "the process ontology of a pairing": (
        importlib.import_module("byoo.process.admissibility"),
        "reads_ontology",
        lambda v: PART_USES["process"](ConcreteTool(replace(kit.pairing(), process=v))),
    ),
    **{
        f"the pairing, {k}": (
            importlib.import_module("byoo.assembly"),
            "view",
            lambda v, u=u: u(ConcreteTool(v)),
        )
        for k, u in TOOL_USES.items()
    },
}


@pytest.mark.parametrize("site", ROUTES)
def test_each_site_hands_its_value_to_the_shared_reading(site, monkeypatch):
    where, name, call = ROUTES[site]
    assert routed(monkeypatch, where, name, call, ONE[KEPT]), f"{site} does not call {name}"
