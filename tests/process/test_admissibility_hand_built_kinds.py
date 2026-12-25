"""`Admissibility(ontology)` is exported and is handed an ontology by hand. Like its siblings (`Permissions`,
`StatusGate`, `StageEngine`) it holds the ontology and reads it when it is asked: an ontology that assembly has not
accepted, with an entry that is no action, is no reason to raise at construction (it raised `AttributeError` there
alone). And an action that is not exactly a `str` is no declared action, so it is refused as an undeclared one, as a
name of any other kind is, and not hashed (a list raised `TypeError`).
"""

from __future__ import annotations

import importlib
from dataclasses import replace

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import NOT_NAMES, routed
from support.hostile import CALLS, IMPOSTORS, impostor

from byoo.process import (
    Action,
    Admissibility,
    AdmissibilityCause,
    AdmissibilityEntry,
    Admission,
    Effect,
    InMemoryPort,
    Permissions,
    ProcessOntology,
    Refusal,
    StageEngine,
    StatusGate,
)
from byoo.process.stage import plain_name


class Probe:
    """A value of no kind a name has, that records every method of it that runs (the test says none did)."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    __iter__ = _ran("__iter__")
    del _ran


class LoudText(str):
    """A subclass of `str` whose own methods raise: none of them runs."""

    def __eq__(self, other):
        CALLS.append("__eq__")
        raise RuntimeError("the equality of a name ran")

    def __hash__(self):
        CALLS.append("__hash__")
        raise RuntimeError("the hash of a name ran")

    def __repr__(self):
        CALLS.append("__repr__")
        raise RuntimeError("the repr of a name ran")

    __str__ = __repr__


ONTOLOGY = ProcessOntology(
    unrecorded="U",
    stages=("A", "B"),
    actions=(Action("peek", Effect.READ), Action("write", Effect.RECORD)),
    admissibility=(AdmissibilityEntry("write", stage="A"),),
    always_admissible=frozenset({"peek"}),
)


def outcome(call):
    CALLS.clear()
    try:
        return call(), None
    except Exception as e:  # noqa: BLE001
        return None, e


MALFORMED = {
    "an action that is an int": {"actions": (5,)},
    "an action that is none": {"actions": (None,)},
    "actions that are an int": {"actions": 5},
    "actions that are none": {"actions": None},
    "a text for actions": {"actions": "ab"},
    "an action that is a probe": {"actions": (Probe(),)},
}


@pytest.mark.parametrize("over", MALFORMED.values(), ids=MALFORMED)
def test_an_admissibility_of_an_ontology_with_an_entry_that_is_no_action_is_made_as_its_siblings_are(
    over,
):
    ontology = replace(ONTOLOGY, **over)
    makers = {
        "Admissibility": lambda: Admissibility(ontology),
        "Permissions": lambda: Permissions(ontology),
        "StatusGate": lambda: StatusGate(ontology),
        "StageEngine": lambda: StageEngine(ontology, InMemoryPort("", {}, "R1")),
    }
    raised = {}
    for name, make in makers.items():
        _got, exc = outcome(make)
        if exc is not None:
            raised[name] = f"{type(exc).__name__}: {str(exc)[:80]}"
    assert not raised, raised


def test_an_admissibility_of_an_accepted_ontology_answers_as_before():
    adm = Admissibility(ONTOLOGY)
    assert adm.check("peek") == Admission()
    assert adm.check("write", stage="A") == Admission()
    refused = adm.check("write", stage="B")
    assert isinstance(refused, Refusal) and refused.cause is AdmissibilityCause.NO_ENTRY
    undeclared = adm.check("nothing")
    assert isinstance(undeclared, Refusal) and undeclared.cause is AdmissibilityCause.UNDECLARED
    assert adm.always_open("peek") and not adm.always_open("write")
    assert adm.stages_admitting("write") == ("A",) and adm.stages_admitting("peek") == ("A", "B")


NOT_TEXTS = {
    "none": impostor("none"),
    "an int": impostor("an int"),
    "a float": impostor("a float"),
    "bytes": b"x",
    "a list": [],
    "a list of a name": impostor("a list of a name", "write"),
    "a dict": {"write": 1},
    "a set": {"write"},
    "a tuple": ("write",),
    "a type": impostor("a type"),
    "a probe": Probe(),
    "a long list": impostor("a long list"),
}
# Each site keeps one action of no str kind; the whole catalogue runs once at the shared check (`plain_name`), and
# each site is checked to hand its action to it.
KEPT = {"a probe": NOT_TEXTS["a probe"]}


@pytest.mark.parametrize("value", KEPT.values(), ids=KEPT)
def test_an_action_of_no_str_kind_is_refused_as_undeclared(value):
    adm = Admissibility(ONTOLOGY)
    for kw in ({}, {"stage": "A"}, {"stage": "A", "status": "s"}):
        got, exc = outcome(lambda kw=kw: adm.check(value, **kw))
        assert exc is None, f"{type(exc).__name__}: {str(exc)[:120]}"
        assert isinstance(got, Refusal) and got.cause is AdmissibilityCause.UNDECLARED, got
        assert "which is not a str" in got.found, got.found[:200]
        assert len(got.found) <= 4000 and "\n" not in got.found and "\n" not in got.where
        assert not CALLS, CALLS


@pytest.mark.parametrize("value", KEPT.values(), ids=KEPT)
def test_an_action_of_no_str_kind_is_open_in_no_stage(value):
    adm = Admissibility(ONTOLOGY)
    got, exc = outcome(lambda: adm.always_open(value))
    assert exc is None and got is False, f"{type(exc).__name__ if exc else got}"
    assert not CALLS, CALLS
    got, exc = outcome(lambda: adm.stages_admitting(value))
    assert exc is None and got == (), f"{type(exc).__name__ if exc else got}"
    assert not CALLS, CALLS


KINDS = {
    "a subclass of str": lambda n: impostor("a subclass of str", n),
    "a subclass of str that raises": lambda n: LoudText(n),
    "a member of a str enumeration": lambda n: impostor("a member of a str enumeration", n),
}


@pytest.mark.parametrize("make", KINDS.values(), ids=KINDS)
def test_an_action_of_a_str_kind_is_read_as_its_plain_characters(make):
    adm = Admissibility(ONTOLOGY)
    for name, kw, admitted in (
        ("peek", {}, True),
        ("write", {"stage": "A"}, True),
        ("write", {"stage": "B"}, False),
    ):
        got, exc = outcome(lambda name=name, kw=kw: adm.check(make(name), **kw))
        assert exc is None, f"{type(exc).__name__}: {str(exc)[:120]}"
        assert isinstance(got, Admission) is admitted, got
        assert not CALLS, CALLS
    got, exc = outcome(lambda: adm.check(make("nothing")))
    assert exc is None and isinstance(got, Refusal), f"{type(exc).__name__ if exc else got}"
    assert got.cause is AdmissibilityCause.UNDECLARED and "write" not in got.found
    assert not CALLS, CALLS
    assert outcome(lambda: adm.always_open(make("peek")))[0] is True
    assert outcome(lambda: adm.always_open(make("write")))[0] is False
    assert outcome(lambda: adm.stages_admitting(make("write")))[0] == ("A",)
    assert outcome(lambda: adm.stages_admitting(make("peek")))[0] == ("A", "B")
    assert not CALLS, CALLS


# ---- the whole catalogue at the shared check, and each site routed through it

# every impostor of the catalogue and of this file that is no name (not exactly a str)
EVERY = {
    **{k: (lambda k=k: impostor(k, "write")) for k in IMPOSTORS},
    **{k: (lambda v=v: v) for k, v in NOT_TEXTS.items() if k not in IMPOSTORS},
    **{k: (lambda m=m: m("write")) for k, m in KINDS.items() if k not in IMPOSTORS},
    # the names the engines hand (`test_engines_call_values.py`) where this file holds another value under the id
    "a list (as the engines hand it)": lambda: NOT_NAMES["a list"],
    "a type (as the engines hand it)": lambda: NOT_NAMES["a type"],
}
EVERY = {k: v for k, v in EVERY.items() if type(v()) is not str}


@pytest.mark.parametrize("make", EVERY.values(), ids=EVERY)
def test_every_impostor_is_read_by_the_shared_check_as_its_characters_or_as_no_name(make):
    kit.CALLS.clear()
    value = make()
    got = plain_name(value)
    if issubclass(type(value), str):
        assert type(got) is str and got == str.__str__(value)
    else:
        assert got is None
    assert not CALLS and not kit.CALLS, (CALLS, kit.CALLS)


ADMISSIBILITY = importlib.import_module("byoo.process.admissibility")
SITES = {
    "Admissibility.check": lambda v: Admissibility(ONTOLOGY).check(v, stage="A"),
    "Admissibility.always_open": lambda v: Admissibility(ONTOLOGY).always_open(v),
    "Admissibility.stages_admitting": lambda v: Admissibility(ONTOLOGY).stages_admitting(v),
}


@pytest.mark.parametrize("site", SITES)
def test_each_site_hands_its_action_to_the_shared_check(site, monkeypatch):
    assert routed(monkeypatch, ADMISSIBILITY, "_plain", SITES[site], KEPT["a probe"]), (
        f"{site} does not call it"
    )
