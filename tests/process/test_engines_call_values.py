"""The call values of the engines: a value of the wrong kind handed where a name (a stage, a role, an action), a
mapping of attachments, the record types written or a name map is expected gives a bounded refusal (or `ValueError`),
never an `AttributeError`, a `TypeError` or a `KeyError`, and no method of the value runs.

A stage that is no str kind is an undeclared stage, as `read_status` reads a status left (so `Raising`, a value whose
`__eq__` raises, is neither compared nor hashed); a role or an action that is no str kind is refused by its kind; the
attachments supplied and the name map are mappings, the types written an iterable that is no text. A value of a str
kind (a subclass of `str`, a member of a str enumeration) is read as the plain characters it holds, whatever its own
methods do: it is accepted as it was (`test_engines_accepted_kinds.py` pins that).
"""

from __future__ import annotations

import importlib
from functools import partial

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import (
    CALLS,
    NOT_NAMES,
    ONTOLOGY,
    Probe,
    outcome,
    port,
    routed,
    verdict,
)

from byoo.process import (
    Admissibility,
    AdmissibilityCause,
    Admission,
    MoveCause,
    Permissions,
    Refusal,
    RefusalKind,
    StageEngine,
    StatusGate,
    check_attachments,
    check_trial_supported,
    check_writes,
    pending_attachments,
)


@pytest.fixture(autouse=True)
def _clean():
    kit.CALLS.clear()


T1 = ONTOLOGY.transitions[1]
GONE = "no-such-name"


def named(skip=()):
    return {k: v for k, v in NOT_NAMES.items() if k not in skip}


STAGES = named(skip=("none",))  # none is "no stage asked"
NAMES = named()
NAMES_NO_NONE = named(skip=("none",))
# a probe answers every attribute, so it is read as the duck it looks like (and ticks): the bare probe has none
NOT_MAPPINGS = {
    **{k: v for k, v in NAMES.items() if k not in ("a dict", "a probe")},
    "a bare probe": kit.Bare(),
}
# where names are read as an iterable's items, a value that iterates is of the right shape (a probe that iterates is
# iterated): the wrong kinds are those of no such protocol
NOT_ITERABLE = {
    **{k: v for k, v in NAMES.items() if k in ("none", "an int", "a float", "a type", "an object")},
    "a bare probe": kit.Bare(),
    "a value whose equality raises": kit.Raising(),
    "a text": "T",
    "a long text": "T" * 1_000_000,
    "bytes": b"T",
    "a bytearray": bytearray(b"T"),
}


# Each site keeps one value of its kind: a name of no str kind (a probe, which records every method of it that runs)
# and a name map that is no mapping (a bare probe). The whole catalogue runs once at the shared check of a name
# (`plain_name`, in `test_admissibility_hand_built_kinds.py`), and each site is checked to hand its value to its
# shared check (`routed`).
PROBE = "a probe"
ONE_STAGE = {PROBE: STAGES[PROBE]}
ONE_NAME = {PROBE: NAMES[PROBE]}
ONE_MAP = {"a bare probe": NOT_MAPPINGS["a bare probe"]}


def same(a, b):
    """Both are the same answer: the same refusal (kind and cause) or the same kind of value."""
    if isinstance(a, Refusal) or isinstance(b, Refusal):
        return (
            isinstance(a, Refusal)
            and isinstance(b, Refusal)
            and (a.kind, a.cause) == (b.kind, b.cause)
        )
    return type(a) is type(b)


# ---- a stage that is no str kind is an undeclared stage -------------------------------------------------

STAGE_CALLS = {
    "Admissibility.check, an action with an entry": lambda s: Admissibility(ONTOLOGY).check(
        "act", stage=s
    ),
    "Admissibility.check, an action with no entry": lambda s: Admissibility(ONTOLOGY).check(
        "sign", stage=s
    ),
    "Admissibility.check, an always admissible one": lambda s: Admissibility(ONTOLOGY).check(
        "peek", stage=s
    ),
    "Permissions.check": lambda s: Permissions(ONTOLOGY).check("R", "act", stage=s),
    "Permissions.check, an allow rule": lambda s: Permissions(ONTOLOGY).check("R", "sign", stage=s),
    "StatusGate.decide": lambda s: StatusGate(ONTOLOGY).decide(
        "act", "s0", "s1", role="R", stage=s
    ),
    "StageEngine.exits": lambda s: StageEngine(ONTOLOGY, port()).exits(s),
    "StageEngine.resolve_move": lambda s: StageEngine(ONTOLOGY, port()).resolve_move(s),
}


@pytest.mark.parametrize("value", ONE_STAGE.values(), ids=ONE_STAGE)
@pytest.mark.parametrize("call", STAGE_CALLS.values(), ids=STAGE_CALLS)
def test_a_stage_of_no_str_kind_is_an_undeclared_stage(call, value):
    got, exc = outcome(lambda: call(value))
    assert exc is None and not CALLS, verdict(got, exc) or kit.brief(got, exc)
    assert same(got, call(GONE)) or (isinstance(call(GONE), tuple) and got == call(GONE)), (
        f"{got!r} is not what an undeclared stage gets: {call(GONE)!r}"
    )


@pytest.mark.parametrize("value", ONE_STAGE.values(), ids=ONE_STAGE)
def test_the_refusal_of_a_stage_of_no_str_kind_names_what_it_is_bounded(value):
    got, exc = outcome(lambda: Admissibility(ONTOLOGY).check("act", stage=value))
    assert exc is None and isinstance(got, Refusal), verdict(got, exc) or kit.brief(got, exc)
    assert got.cause is AdmissibilityCause.NO_ENTRY, got.cause
    assert verdict(got, exc) is None, verdict(got, exc)


@pytest.mark.parametrize("value", STAGES.values(), ids=STAGES)
def test_a_move_to_a_stage_of_no_str_kind_is_not_a_stage_and_nothing_is_written(value):
    p = port()
    got, exc = outcome(lambda: StageEngine(ONTOLOGY, p).move(value, role="R"))
    assert exc is None and not CALLS, verdict(got, exc) or kit.brief(got, exc)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.UNDECLARED_MOVE, kit.brief(got, exc)
    assert got.cause is MoveCause.NOT_A_STAGE and p.stage == "A"
    assert verdict(got, exc) is None


# ---- a role or an action that is no str kind is refused by its kind --------------------------------------

BY_KIND = {
    "Permissions.check, the role": (NAMES, lambda v: Permissions(ONTOLOGY).check(v, "act")),
    "Permissions.check, the action": (NAMES, lambda v: Permissions(ONTOLOGY).check("R", v)),
    "Permissions.require_actor, the action": (
        NAMES,
        lambda v: Permissions(ONTOLOGY).require_actor(v, "p"),
    ),
    "Permissions.require_actor, the actor": (
        NAMES_NO_NONE,
        lambda v: Permissions(ONTOLOGY).require_actor("sign", v),
    ),
    "StatusGate.decide, the role": (
        NAMES,
        lambda v: StatusGate(ONTOLOGY).decide("act", "s0", "s1", role=v),
    ),
    "StatusGate.decide, the action": (
        NAMES,
        lambda v: StatusGate(ONTOLOGY).decide(v, "s0", "s1", role="R"),
    ),
    "StageEngine.check_decider, the role": (
        NAMES_NO_NONE,
        lambda v: StageEngine(ONTOLOGY, port()).check_decider(T1, v),
    ),
    "StageEngine.move, the role": (
        NAMES_NO_NONE,
        lambda v: StageEngine(ONTOLOGY, port()).move("B", role=v),
    ),
    "check_attachments, the action": (
        NAMES,
        lambda v: check_attachments(ONTOLOGY, v, {"n": 1}, "R"),
    ),
    "check_attachments, the role": (
        NAMES_NO_NONE,
        lambda v: check_attachments(ONTOLOGY, "act", {"n": 1}, v),
    ),
    "check_trial_supported, the action": (
        NAMES,
        lambda v: check_trial_supported(ONTOLOGY, v),
    ),
    "check_writes, the action": (NAMES, lambda v: check_writes(ONTOLOGY, v, ["T"])),
}


@pytest.mark.parametrize("case", BY_KIND, ids=BY_KIND)
@pytest.mark.parametrize("which", [list(NAMES).index(PROBE)], ids=[PROBE])
def test_a_name_of_no_str_kind_is_refused_by_its_kind(case, which):
    values, call = BY_KIND[case]
    key = list(NAMES)[which]
    if key not in values:
        pytest.skip("the value is a legitimate one at this place")
    value = values[key]
    got, exc = outcome(lambda: call(value))
    assert isinstance(got, Refusal) or exc is not None, kit.brief(got, exc)
    assert verdict(got, exc) is None, verdict(got, exc)


def test_an_action_of_no_str_kind_that_needs_no_actor_is_not_judged_for_its_actor():
    for value in NAMES_NO_NONE.values():
        assert Permissions(ONTOLOGY).require_actor("act", value) is None
    assert not CALLS


# ---- the attachments supplied, the record types written and the name map ---------------------------------


@pytest.mark.parametrize("value", NOT_MAPPINGS.values(), ids=NOT_MAPPINGS)
def test_attachments_supplied_that_are_no_mapping_are_refused(value):
    got, exc = outcome(lambda: check_attachments(ONTOLOGY, "act", value, "R"))
    assert isinstance(got, Refusal) and verdict(got, exc) is None, verdict(got, exc) or kit.brief(
        got, exc
    )
    assert got.kind is RefusalKind.DECLARATION_UNMET


@pytest.mark.parametrize("value", NOT_MAPPINGS.values(), ids=NOT_MAPPINGS)
def test_pending_attachments_of_supplied_that_are_no_mapping_is_a_value_error(value):
    got, exc = outcome(lambda: pending_attachments(ONTOLOGY.action("act"), value))
    assert isinstance(exc, ValueError) and verdict(got, exc) is None, verdict(
        got, exc
    ) or kit.brief(got, exc)


KEYS = {
    "an int": 5,
    "a float": 1.5,
    "a tuple": (1,),
    "bytes": b"n",
    "none": None,
    "a frozenset": frozenset({"n"}),
    "a probe": Probe(),
}


@pytest.mark.parametrize("key", KEYS.values(), ids=KEYS)
def test_an_attachment_named_by_no_str_is_undeclared_and_no_method_of_it_runs(key):
    supplied = {"n": 1, key: 1}  # a key is hashed when the mapping is made: not by the check
    got, exc = outcome(lambda: check_attachments(ONTOLOGY, "act", supplied, "R"))
    assert exc is None and not CALLS, verdict(got, exc) or kit.brief(got, exc)
    assert isinstance(got, Refusal) and got.cause == "attachment-undeclared", kit.brief(got, exc)
    assert verdict(got, exc) is None
    only = {key: 1}
    left, exc = outcome(lambda: pending_attachments(ONTOLOGY.action("act"), only))
    assert exc is None and left == ("n",) and not CALLS, kit.brief(left, exc)


@pytest.mark.parametrize("value", NOT_ITERABLE.values(), ids=NOT_ITERABLE)
def test_record_types_written_that_are_no_collection_of_names_are_refused(value):
    got, exc = outcome(lambda: check_writes(ONTOLOGY, "act", value))
    assert isinstance(got, Refusal) and verdict(got, exc) is None, verdict(got, exc) or kit.brief(
        got, exc
    )
    assert got.kind is RefusalKind.DECLARATION_UNMET


@pytest.mark.parametrize("value", ONE_NAME.values(), ids=ONE_NAME)
def test_a_record_type_written_that_is_no_str_is_not_listed_and_no_method_of_it_runs(value):
    for names in (None, {"T": "T"}):
        got, exc = outcome(partial(check_writes, ONTOLOGY, "act", ["T", value], names))
        assert exc is None and not CALLS, verdict(got, exc) or kit.brief(got, exc)
        assert isinstance(got, Refusal) and got.cause == "write-undeclared", kit.brief(got, exc)
        assert verdict(got, exc) is None


@pytest.mark.parametrize("value", ONE_MAP.values(), ids=ONE_MAP)
def test_a_name_map_that_is_no_mapping_is_refused(value):
    if value is None or (isinstance(value, list) and not value):
        pytest.skip(
            "none and a falsy value are no map to read: a map is read only when it is truthy"
        )
    got, exc = outcome(lambda: check_writes(ONTOLOGY, "act", ["T"], value))
    # a truth value is asked of the map (as the parent asked it), so the method of it that ran is not asked not to
    assert isinstance(got, Refusal) and verdict(got, exc, quiet=False) is None, kit.brief(got, exc)
    assert got.kind is RefusalKind.DECLARATION_UNMET


def test_the_whole_of_a_large_collection_written_is_judged():
    """A type past any display cap is still judged: the one unlisted type is the last of 100000 and is refused."""
    written = ["T"] * 100_000 + ["last"]
    got = check_writes(ONTOLOGY, "act", written)
    assert isinstance(got, Refusal) and got.detail == "last"
    got = check_writes(ONTOLOGY, "act", set(map(str, range(2000))) | {"T"})
    assert isinstance(got, Refusal) and got.cause == "write-undeclared"
    assert check_writes(ONTOLOGY, "act", ["T"] * 100_000) is None
    admitted = Admissibility(ONTOLOGY).check("act", stage="A")
    assert isinstance(admitted, Admission)


# ---- each site hands its value to the shared check of its kind

ADMISSIBILITY, PERMISSION, STAGE, ATTACHMENTS = (
    importlib.import_module(f"byoo.process.{m}")
    for m in ("admissibility", "permission", "stage", "attachments")
)
# an always admissible action is admitted before its stage is read: that site reads no stage
STAGE_CHECKS = {
    "Admissibility.check, an action with an entry": (ADMISSIBILITY, "read_status"),
    "Admissibility.check, an action with no entry": (ADMISSIBILITY, "read_status"),
    "Permissions.check": (PERMISSION, "read_status"),
    "Permissions.check, an allow rule": (PERMISSION, "read_status"),
    "StatusGate.decide": (PERMISSION, "read_status"),
    "StageEngine.exits": (STAGE, "read_status"),
    "StageEngine.resolve_move": (STAGE, "plain_name"),
}
NAME_CHECKS = {
    case: (
        ATTACHMENTS
        if case.startswith("check_")
        else STAGE
        if case.startswith("StageEngine")
        else PERMISSION,
        "plain_name",
    )
    for case in BY_KIND
}
ROUTES = {
    **{f"the stage, {k}": (*v, STAGE_CALLS[k]) for k, v in STAGE_CHECKS.items()},
    **{f"the name, {k}": (*v, BY_KIND[k][1]) for k, v in NAME_CHECKS.items()},
    "a record type written, check_writes": (
        ATTACHMENTS,
        "plain_name",
        lambda v: check_writes(ONTOLOGY, "act", ["T", v]),
    ),
}


@pytest.mark.parametrize("site", ROUTES)
def test_each_site_hands_its_value_to_the_shared_check(site, monkeypatch):
    module, name, call = ROUTES[site]
    assert routed(monkeypatch, module, name, call, NAMES[PROBE]), f"{site} does not call {name}"


def test_a_name_map_is_read_by_the_shared_reading(monkeypatch):
    def call(v):
        return check_writes(ONTOLOGY, "act", ["T"], v)

    assert routed(monkeypatch, ATTACHMENTS, "read_attr", call, NOT_MAPPINGS["a bare probe"])
