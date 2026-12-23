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

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import NOT_ONTOLOGIES, ONTOLOGY, outcome, port, verdict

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
from byoo.step import InMemoryTrialPort, Request, Step


@pytest.fixture(autouse=True)
def _clean():
    kit.CALLS.clear()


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


@pytest.mark.parametrize("value", WRONG.values(), ids=WRONG)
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


@pytest.mark.parametrize("value", NOT_PAIRINGS.values(), ids=NOT_PAIRINGS)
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
PENDING = [(name, key) for name, (_, values) in ACTIONS.items() for key in values]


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
