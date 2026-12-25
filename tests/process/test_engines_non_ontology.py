"""An engine (or a check of an action's declaration) handed a value that is no process ontology gives a bounded
reason, not an `AttributeError` or a `TypeError`: the ontology is handed by hand, and what is read of it is judged
where the first read happens or at construction.

The reason is a refusal of one bounded printable line where the entry point answers with a refusal, and a
`ValueError` of one bounded printable line where it answers with a value (a stage, a tuple); at construction or at
the first read: the test takes either. No method of the value runs (not its `__eq__`, `__hash__`, `__repr__`,
`__bool__`, `__len__` or `__iter__`, whatever it is). Every value is of the wrong kind at the top: what an ontology
holds is judged by assembly (an ontology with an entry that is no declaration is constructed as before:
`test_admissibility_hand_built_kinds.py`).
"""

from __future__ import annotations

import importlib

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import (
    NOT_NAMES,
    NOT_ONTOLOGIES,
    ONTOLOGY,
    one_line,
    outcome,
    port,
    routed,
    verdict,
)
from support import hostile

from byoo.assembly import ConcreteTool
from byoo.process import (
    Admissibility,
    Permissions,
    StageEngine,
    StatusGate,
    check_attachments,
    check_trial_supported,
    check_writes,
    pending_attachments,
)
from byoo.process.attachments import MAPPING
from byoo.process.stage import NotReadable, Reads, kind_refusal, not_of_kind, read_attr, view
from byoo.step import InMemoryTrialPort, Request, Step


@pytest.fixture(autouse=True)
def _clean():
    kit.CALLS.clear()
    hostile.quiet()


T1 = ONTOLOGY.transitions[1]
REQUEST = Request(action="act", actor="p", role="R", attachments={"n": 1}, params={})
ENTRIES = {
    "Admissibility.check": lambda o: Admissibility(o).check("act", stage="A"),
    "Admissibility.always_open": lambda o: Admissibility(o).always_open("peek"),
    "Admissibility.stages_admitting": lambda o: Admissibility(o).stages_admitting("act"),
    "Permissions.check": lambda o: Permissions(o).check("R", "act", stage="A"),
    "Permissions.require_actor": lambda o: Permissions(o).require_actor("sign", "p"),
    "StatusGate.change": lambda o: StatusGate(o).change("s0", "s1"),
    "StatusGate.guard": lambda o: StatusGate(o).guard("s0", "s1", None),
    "StatusGate.decide": lambda o: StatusGate(o).decide("act", "s0", "s1", role="R"),
    "StageEngine.exits": lambda o: StageEngine(o, port()).exits(),
    "StageEngine.resolve_move": lambda o: StageEngine(o, port()).resolve_move("B"),
    "StageEngine.move": lambda o: StageEngine(o, port()).move("B", role="R"),
    "StageEngine.check_decider": lambda o: StageEngine(o, port()).check_decider(T1, "R"),
    "Step.trial": lambda o: Step(o, InMemoryTrialPort(), {}).trial(REQUEST),
    "Step.land": lambda o: Step(o, InMemoryTrialPort(), {}).land(REQUEST),
    "Step.records_in": lambda o: Step(o, InMemoryTrialPort(), {}).records_in({}),
    "check_attachments": lambda o: check_attachments(o, "act", {"n": 1}, "R"),
    "check_trial_supported": lambda o: check_trial_supported(o, "act"),
    "check_writes": lambda o: check_writes(o, "act", ["T"]),
    "check_writes with a map": lambda o: check_writes(o, "act", ["T"], {"T": "T"}),
    "a tool whose process ontology is the value": lambda o: (
        ConcreteTool(kit.pairing(o)).admissibility().check("act", stage="A")
    ),
    "a tool whose process ontology is the value, its step": lambda o: ConcreteTool(
        kit.pairing(o)
    ).step(InMemoryTrialPort(), {}),
}


# a value is read as the parent read it: one that has what is read of it is an ontology (a probe answers every
# attribute, and a class carries the defaults of its fields), and no method of it is asked not to run
DUCKS = ("a probe", "the ontology class itself")
WRONG = {k: v for k, v in NOT_ONTOLOGIES.items() if k not in DUCKS}
WRONG["a bare probe"] = kit.Bare()
# Each site keeps one value of the wrong kind; the whole catalogue runs once at the shared reading (`view`, and
# `not_of_kind` and `kind_refusal`, which name what it read), and each site is checked to hand its value to it.
KEPT = "a text subclass whose methods raise"
ONE = {KEPT: WRONG[KEPT]}


@pytest.mark.parametrize("value", ONE.values(), ids=ONE)
@pytest.mark.parametrize("entry", ENTRIES.values(), ids=ENTRIES)
def test_a_value_that_is_no_ontology_is_a_bounded_reason(entry, value):
    got, exc = outcome(lambda: entry(value))
    assert verdict(got, exc, quiet=False) is None, verdict(got, exc, quiet=False)


# a tool is built of a pairing: a value that is no pairing (a pairing is one)
TOOLS = {
    "ConcreteTool": lambda o: ConcreteTool(o).admissibility().check("act", stage="A"),
    "ConcreteTool.permissions": lambda o: (
        ConcreteTool(o).permissions().check("R", "act", stage="A")
    ),
    "ConcreteTool.step": lambda o: ConcreteTool(o).step(InMemoryTrialPort(), {}),
}
NOT_PAIRINGS = {k: v for k, v in WRONG.items() if k != "a pairing"}


@pytest.mark.parametrize("value", ONE.values(), ids=ONE)
@pytest.mark.parametrize("entry", TOOLS.values(), ids=TOOLS)
def test_a_value_that_is_no_pairing_is_a_bounded_reason(entry, value):
    got, exc = outcome(lambda: entry(value))
    assert verdict(got, exc, quiet=False) is None, verdict(got, exc, quiet=False)


ACTIONS = {
    "a value that is no action": (
        lambda v: pending_attachments(v, {}),
        {k: v for k, v in WRONG.items() if k != "a declaration of another kind"},
    ),
    "supplied that is no mapping": (
        lambda v: pending_attachments(ONTOLOGY.action("act"), v),
        {k: v for k, v in WRONG.items() if k != "a dict"},
    ),
}
PENDING = [(name, KEPT) for name in ACTIONS]


@pytest.mark.parametrize(("name", "key"), PENDING, ids=[f"{n}, {k}" for n, k in PENDING])
def test_pending_attachments_of_a_value_that_is_no_declaration_is_a_value_error(name, key):
    entry, values = ACTIONS[name]
    value = values[key]
    got, exc = outcome(lambda: entry(value))
    assert exc is not None and verdict(got, exc, quiet=False) is None, verdict(
        got, exc, quiet=False
    ) or kit.brief(got, exc)


def test_an_ontology_of_a_subclass_of_the_declaration_is_an_ontology():
    class Mine(type(ONTOLOGY)):
        pass

    onto = Mine(**{k: getattr(ONTOLOGY, k) for k in ONTOLOGY.__dataclass_fields__})
    assert Admissibility(onto).check("act", stage="A") is not None
    assert Permissions(onto).check("R", "act", stage="A") is not None
    assert StatusGate(onto).change("s0", "s1") is not None
    assert StageEngine(onto, port()).exits() == (ONTOLOGY.transitions[1],)
    assert check_trial_supported(onto, "act") is None


# ---- the whole catalogue at the shared reading, and each site routed through it

# built from the ontology where the sites built them so (a list holding it, its class), else from a text
FROM_ONTOLOGY = ("a list holding an ontology", "the ontology class itself")
EVERY = {
    **{
        k: (lambda k=k: hostile.impostor(k, ONTOLOGY if k in FROM_ONTOLOGY else "x"))
        for k in hostile.IMPOSTORS
    },
    **{k: (lambda v=v: v) for k, v in NOT_ONTOLOGIES.items() if k not in hostile.IMPOSTORS},
    "a bare probe": kit.Bare,
}


@pytest.mark.parametrize("make", EVERY.values(), ids=EVERY)
def test_every_impostor_is_read_by_the_shared_reading_and_named_in_one_bounded_line(make):
    value = make()
    assert type(view(value, type(ONTOLOGY), "the process ontology")) is Reads
    assert one_line(str(not_of_kind(value, "the process ontology", "a ProcessOntology")))
    got = kind_refusal(value, "the request", "a request")
    assert verdict(got, None) is None, verdict(got, None)
    assert not hostile.CALLS, hostile.CALLS


# what the attachments supplied (read for `items`) and a name map (read for `get`) carried at their sites, read once
# at the shared reading (`read_attr`): the name map skips none and an empty list (no map is read where it is falsy)
SUPPLIED = {k: v for k, v in WRONG.items() if k != "a dict"}
NAME_MAPS = {
    **{
        k: v
        for k, v in NOT_NAMES.items()
        if k not in ("none", "an empty list", "a dict", "a probe")
    },
    "a bare probe": kit.Bare(),
}
READ_ATTR = [("items", k, v) for k, v in SUPPLIED.items()] + [
    ("get", k, v) for k, v in NAME_MAPS.items()
]


@pytest.mark.parametrize(
    ("attr", "value"), [(a, v) for a, _, v in READ_ATTR], ids=[f"{a}-{k}" for a, k, _ in READ_ATTR]
)
def test_every_value_that_is_no_mapping_is_named_in_one_bounded_line_by_the_shared_reading(
    attr, value
):
    with pytest.raises(NotReadable) as raised:
        read_attr(value, attr, "the attachments supplied", MAPPING)
    assert one_line(str(raised.value)), str(raised.value)[:100]
    assert not kit.CALLS and not hostile.CALLS, (kit.CALLS, hostile.CALLS)


def module(name):
    return importlib.import_module(f"byoo.{name}")


READERS = {
    "Admissibility": "process.admissibility",
    "Permissions": "process.permission",
    "StatusGate": "process.status",
    "StageEngine": "process.stage",
    "Step": "step.step",
    "check_": "process.attachments",
    "a tool whose process ontology is the value": "process.admissibility",
}
ROUTES = {
    **{
        f"the ontology, {k}": (
            module(
                "step.step"
                if k.endswith("its step")
                else next(v for p, v in READERS.items() if k.startswith(p))
            ),
            "reads_ontology",
            entry,
        )
        for k, entry in ENTRIES.items()
    },
    **{f"the pairing, {k}": (module("assembly"), "view", entry) for k, entry in TOOLS.items()},
    "the action, pending_attachments": (
        module("process.attachments"),
        "view",
        ACTIONS["a value that is no action"][0],
    ),
    "the supplied, pending_attachments": (
        module("process.attachments"),
        "read_attr",
        ACTIONS["supplied that is no mapping"][0],
    ),
}


@pytest.mark.parametrize("site", ROUTES)
def test_each_site_hands_its_value_to_the_shared_reading(site, monkeypatch):
    where, name, call = ROUTES[site]
    assert routed(monkeypatch, where, name, call, ONE[KEPT]), f"{site} does not call {name}"
