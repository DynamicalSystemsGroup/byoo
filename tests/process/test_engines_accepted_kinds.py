"""What the engines accepted before they judged the kind of what is handed stays accepted (the ACE's ruling: a
legitimate input is never narrowed): a name of a str kind (a subclass of `str`, a member of a str enumeration, one
whose own methods raise) is read as the plain characters it holds and answers as the plain name does; a mapping that
is not a `dict` (a subclass of `Mapping`, a mapping proxy) is a mapping of attachments, a name map, operations; the
record types written are any iterable of names (a list, a tuple, a set, a frozenset, a dict's keys, a generator, a
subclass of a list), read once; an ontology or a pairing that is a subclass of the declaration is one. Each answers as
the plain value does, and no method of the value runs.
"""

from __future__ import annotations

import types
from collections.abc import Iterable
from dataclasses import fields
from functools import partial

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import CALLS, ONTOLOGY, LoudText, Named, Shelf, Text, outcome, port

from byoo.assembly import ConcreteTool, Pairing
from byoo.process import (
    Admissibility,
    Permissions,
    Refusal,
    StageEngine,
    StatusGate,
    check_attachments,
    check_trial_supported,
    check_writes,
    pending_attachments,
)
from byoo.step import InMemoryTrialPort, Landing, Request, Step

T1 = ONTOLOGY.transitions[1]
KINDS = {
    "a subclass of str": Text,
    "a subclass of str whose methods raise": LoudText,
    "a member of a str enumeration": lambda s: Named(s),
}


def shape(got):
    """What an answer is, apart from the words: its type, and a refusal's kind and cause."""
    if isinstance(got, Refusal):
        return (type(got), got.kind, got.cause)
    return (type(got),) if not isinstance(got, tuple) else got


def answers_as_plain(fn, given, plain):
    """`fn(*given)` answers as `fn(*plain)` does (the same kind of answer, the same refusal), nothing of the given ran."""
    got, exc = outcome(lambda: fn(*given))
    assert exc is None, f"{type(exc).__name__}: {str(exc)[:120]}"
    assert not CALLS, CALLS
    assert shape(got) == shape(fn(*plain)), kit.brief(got, exc)


def check(role, action):
    return Permissions(ONTOLOGY).check(role, action)


def decide(role, action):
    return StatusGate(ONTOLOGY).decide(action, "s0", "s1", role=role)


def attachments(role, action):
    return check_attachments(ONTOLOGY, action, {"n": 1}, role)


def decider(role, action):
    return StageEngine(ONTOLOGY, port()).check_decider(T1, role)


def actor(role, action):
    return Permissions(ONTOLOGY).require_actor(action, None)


def trial(role, action):
    return check_trial_supported(ONTOLOGY, action)


def writes(role, action):
    return check_writes(ONTOLOGY, action, ["T", "U"])


@pytest.mark.parametrize("make", KINDS.values(), ids=KINDS)
@pytest.mark.parametrize("stage", ["A", "B", "Z"])
def test_a_stage_of_a_str_kind_answers_as_the_plain_stage_does(make, stage):
    s = make(stage) if stage != "Z" else Text(stage)
    for fn in (
        lambda st: Admissibility(ONTOLOGY).check("act", stage=st),
        lambda st: Permissions(ONTOLOGY).check("R", "act", stage=st),
        lambda st: StatusGate(ONTOLOGY).decide("act", "s0", "s1", role="R", stage=st),
        lambda st: StageEngine(ONTOLOGY, port()).resolve_move(st),
        lambda st: StageEngine(ONTOLOGY, port()).exits(st),
    ):
        answers_as_plain(fn, (s,), (stage,))


@pytest.mark.parametrize("make", KINDS.values(), ids=KINDS)
def test_a_move_to_a_stage_of_a_str_kind_is_made_and_the_stage_as_passed_is_written(make):
    p = port()
    stage = make("B")
    got, exc = outcome(lambda: StageEngine(ONTOLOGY, p).move(stage, role="R"))
    assert exc is None and not CALLS and not isinstance(got, Refusal), kit.brief(got, exc)
    assert p.stage is stage  # as the parent wrote it: the value passed, never converted


@pytest.mark.parametrize("make", KINDS.values(), ids=KINDS)
def test_a_role_and_an_action_of_a_str_kind_answer_as_the_plain_ones_do(make):
    for role, action in (("R", "act"), ("M", "act"), ("R", "sign"), ("R", "peek")):
        for given in (
            (make(role), action),
            (role, make(action)),
            (make(role), make(action)),
        ):
            for fn in (check, decide, attachments, decider, actor, trial, writes):
                answers_as_plain(fn, given, (role, action))


@pytest.mark.parametrize("make", KINDS.values(), ids=KINDS)
def test_a_decider_is_enforced_on_the_plain_characters_of_the_role(make):
    gate = StatusGate(ONTOLOGY, enforce_deciders=True)
    for role in ("R", "M"):
        answers_as_plain(
            lambda r: gate.decide("sign", "s0", "s1", role=r),
            (make(role),),
            (role,),
        )
        answers_as_plain(
            lambda r: StageEngine(ONTOLOGY, port(), enforce_deciders=True).check_decider(T1, r),
            (make(role),),
            (role,),
        )
    got = gate.decide("sign", "s0", "s1", role=make("R"))
    assert not isinstance(got, Refusal) and got.decider_checked is True


@pytest.mark.parametrize("make", KINDS.values(), ids=KINDS)
def test_an_actor_of_a_str_kind_is_an_actor_and_a_blank_one_is_none(make):
    assert Permissions(ONTOLOGY).require_actor("sign", make("p")) is None
    assert Permissions(ONTOLOGY).require_actor("sign", make("")).kind.value == "actor-missing"
    assert not CALLS


@pytest.fixture(autouse=True)
def _clean():
    CALLS.clear()


# a key of a mapping is hashed when the mapping is made: a text subclass whose hash raises is no key
KEY_KINDS = {k: v for k, v in KINDS.items() if "raise" not in k}


@pytest.mark.parametrize("make", KEY_KINDS.values(), ids=KEY_KINDS)
def test_an_attachment_named_by_a_str_kind_is_the_attachment_it_names(make):
    assert check_attachments(ONTOLOGY, "act", {make("n"): 1}, "R") is None
    got = check_attachments(ONTOLOGY, "act", {make("n"): 1, make("z"): 1}, "R")
    assert got is not None and got.cause == "attachment-undeclared"
    assert pending_attachments(ONTOLOGY.action("act"), {make("n"): 1}) == ()
    assert not CALLS


@pytest.mark.parametrize("make", KINDS.values(), ids=KINDS)
def test_a_record_type_written_that_is_a_str_kind_is_the_type_it_names(make):
    for names in (None, {"T": "T"}, Shelf({"T": "T"})):
        got, exc = outcome(partial(check_writes, ONTOLOGY, "act", [make("T")], names))
        assert exc is None and got is None and not CALLS, kit.brief(got, exc)
        got, exc = outcome(partial(check_writes, ONTOLOGY, "act", [make("T"), make("U")], names))
        assert exc is None and not CALLS, kit.brief(got, exc)
        assert got is not None and got.cause == "write-undeclared", kit.brief(got, exc)


# ---- the containers ---------------------------------------------------------------------------------------


class NamedList(list):
    pass


class Bag(Iterable):
    """An iterable that is no built-in kind, one that says so (a subclass of the abstract base)."""

    def __init__(self, items):
        self.items = list(items)

    def __iter__(self):
        return iter(self.items)


WRITTEN = {
    "a list": lambda xs: list(xs),
    "a tuple": lambda xs: tuple(xs),
    "a set": lambda xs: set(xs),
    "a frozenset": lambda xs: frozenset(xs),
    "a dict": lambda xs: dict.fromkeys(xs),
    "a view of a dict's keys": lambda xs: dict.fromkeys(xs).keys(),
    "a generator": lambda xs: (x for x in xs),
    "a subclass of list": lambda xs: NamedList(xs),
    "an iterable of its own kind": lambda xs: Bag(xs),
}


@pytest.mark.parametrize("make", WRITTEN.values(), ids=WRITTEN)
def test_the_record_types_written_are_any_iterable_of_names_read_once(make):
    assert check_writes(ONTOLOGY, "act", make(["T"])) is None
    assert check_writes(ONTOLOGY, "act", make([])) is None
    got = check_writes(ONTOLOGY, "act", make(["T", "U"]))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared" and got.detail == "U"
    assert check_writes(ONTOLOGY, "act", make(["T"]), {"T": "T"}) is None


MAPPINGS = {
    "a dict": dict,
    "a mapping that is no dict": Shelf,
    "a mapping proxy": types.MappingProxyType,
}


@pytest.mark.parametrize("make", MAPPINGS.values(), ids=MAPPINGS)
def test_the_attachments_supplied_and_the_name_map_are_any_mapping(make):
    assert check_attachments(ONTOLOGY, "act", make({"n": 1}), "R") is None
    got = check_attachments(ONTOLOGY, "act", make({}), "R")
    assert got is not None and got.cause == "attachment-missing"
    got = check_attachments(ONTOLOGY, "act", make({"n": 1, "z": 1}), "R")
    assert got is not None and got.cause == "attachment-undeclared"
    assert pending_attachments(ONTOLOGY.action("act"), make({})) == ("n",)
    assert pending_attachments(ONTOLOGY.action("act"), make({"n": 1})) == ()
    assert check_writes(ONTOLOGY, "act", ["U"], make({"U": "T"})) is None
    assert check_writes(ONTOLOGY, "act", ["T"], make({})) is None
    assert check_writes(ONTOLOGY, "act", ["T"], None) is None


# ---- a subclass of a declaration, a step and a tool built of what the author hands --------------------------


def test_a_pairing_that_is_a_subclass_of_the_declaration_is_a_pairing():
    class Mine(Pairing):
        pass

    mine = Mine(**{f.name: getattr(kit.pairing(), f.name) for f in fields(Pairing)})
    tool = ConcreteTool(mine)
    assert tool.admissibility().check("peek") is not None
    assert tool.pairing_version.process.name is None


@pytest.mark.parametrize("make", MAPPINGS.values(), ids=MAPPINGS)
def test_a_step_takes_its_operations_and_its_record_names_as_any_mapping(make):
    def act(copy, params):
        copy.records["r1"] = {"type": "T"}

    step = Step(
        ONTOLOGY,
        InMemoryTrialPort("A", {}),
        make({"act": act}),
        record_names=make({"T": "T"}),
    )
    got = step.land(Request(action="act", actor="p", role="R", attachments={"n": 1}, params={}))
    assert isinstance(got, Landing), kit.brief(got, None)


def test_a_step_with_none_for_what_is_optional_is_a_step():
    step = Step(ONTOLOGY, InMemoryTrialPort(), None, None, False, scopes=None, waivers=None)
    assert step.records_in({}) == {}


def test_a_request_that_is_a_subclass_of_the_declaration_is_a_request():
    class Mine(Request):
        pass

    def act(copy, params):
        copy.records["r1"] = {"type": "T"}

    step = Step(ONTOLOGY, InMemoryTrialPort("A", {}), {"act": act})
    got = step.land(Mine(action="act", actor="p", role="R", attachments={"n": 1}, params={}))
    assert isinstance(got, Landing), kit.brief(got, None)
