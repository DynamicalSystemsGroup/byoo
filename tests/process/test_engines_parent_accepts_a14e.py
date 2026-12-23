"""The parent is the oracle (the ACE's method of 23 Dec): what the engines accepted before the kinds were judged is
accepted again, and what they raised on is a bounded one-line reason of a subclass of what they raised. Each test
names one row of the review (N1 to N4, B1, B2 and the two listed items); the whole matrix is replayed in
`test_engines_matrix_replay_a14e.py`.

A collaborator is simply called as the parent called it: a duck, a `Mock`, a `MagicMock`, an autospec and a
`SimpleNamespace` all keep working, and a collaborator's own raise propagates.
"""

from __future__ import annotations

import collections
import dataclasses
import types
from functools import partial
from unittest.mock import MagicMock, Mock, create_autospec

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import CALLS, ONTOLOGY, accepted, outcome, port

from byoo.assembly import ConcreteTool
from byoo.process import (
    Admissibility,
    Permissions,
    ProcessOntology,
    Refusal,
    RefusalKind,
    StageEngine,
    StatusGate,
    check_attachments,
    check_trial_supported,
    check_writes,
    pending_attachments,
)
from byoo.step import InMemoryTrialPort, Landing, Request, Step
from byoo.step.scopes import ScopeDeclaration


@pytest.fixture(autouse=True)
def _clean():
    CALLS.clear()


def _fields(onto):
    return {f.name: getattr(onto, f.name) for f in dataclasses.fields(onto)}


def duck_ontologies():
    full = types.SimpleNamespace(
        **_fields(ONTOLOGY), action=ONTOLOGY.action, status_fields=ONTOLOGY.status_fields
    )
    spec = Mock(spec=ProcessOntology)
    for k, v in _fields(ONTOLOGY).items():
        setattr(spec, k, v)
    spec.action = ONTOLOGY.action
    spec.status_fields = ONTOLOGY.status_fields
    return {"a namespace": full, "a Mock of the class": spec}


DUCKS = duck_ontologies()


@pytest.mark.parametrize("name", DUCKS)
def test_n1_a_duck_ontology_is_accepted_by_the_five_engines(name):
    duck = DUCKS[name]
    assert accepted(lambda: Permissions(duck).check("R", "act", stage="A")) is not None
    assert accepted(lambda: StatusGate(duck, None).change("s0", "s1")) is not None
    assert accepted(lambda: StageEngine(duck, port()).exits()) == (ONTOLOGY.transitions[1],)
    assert accepted(lambda: Admissibility(duck).check("act", stage="A")) is not None
    assert isinstance(accepted(lambda: Step(duck, InMemoryTrialPort("A", {}))), Step)


@pytest.mark.parametrize("name", DUCKS)
def test_n1_a_duck_ontology_is_read_by_the_checks(name):
    duck = DUCKS[name]
    assert accepted(lambda: check_writes(duck, "act", ["T"])) is None
    assert accepted(lambda: check_attachments(duck, "act", {"n": 1}, "R")) is None
    assert accepted(lambda: check_trial_supported(duck, "act")) is None
    got = accepted(lambda: check_writes(duck, "act", ["U"]))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared"


def test_n1_what_the_parent_never_accepted_is_a_bounded_reason():
    # an object with none of the fields read: the parent raised an `AttributeError`; the head a subclass of it
    for value in (object(), types.SimpleNamespace(), 5, "ontology"):
        got, exc = outcome(lambda v=value: Permissions(v).check("R", "act", stage="A"))
        assert isinstance(exc, AttributeError | ValueError) or isinstance(got, Refusal), kit.brief(
            got, exc
        )
        assert kit.verdict(got, exc, quiet=False) is None, kit.verdict(got, exc, quiet=False)
        got, exc = outcome(lambda v=value: check_writes(v, "act", ["T"]))
        assert isinstance(got, Refusal) and kit.verdict(got, exc, quiet=False) is None, kit.brief(
            got, exc
        )


def test_n2_a_tool_takes_a_duck_pairing_and_a_duck_part():
    pairing = kit.pairing()
    duck = types.SimpleNamespace(
        process=ONTOLOGY, domain=pairing.domain, tiers=pairing.tiers, pair=pairing.pair
    )
    tool = accepted(lambda: ConcreteTool(duck))
    assert accepted(lambda: tool.admissibility().check("act", stage="A")) is not None
    assert accepted(lambda: tool.permissions().check("R", "act", stage="A")) is not None
    mock = Mock()
    mock.process = ONTOLOGY
    assert accepted(lambda: ConcreteTool(mock).admissibility().check("act", stage="A")) is not None
    part = accepted(lambda: ConcreteTool(dataclasses.replace(pairing, tiers=MagicMock())))
    accepted(lambda: part.admissibility())


class Proxy:
    """Delegates every attribute to a dict: the type overrides the lookup (`__getattr__`)."""

    def __init__(self, d):
        self._d = d

    def __getattr__(self, name):
        return getattr(self._d, name)


class SlotsItems:
    """A `__slots__` class with an `items` slot (the instance carries it, the type does not)."""

    __slots__ = ("get", "items")

    def __init__(self, d):
        self.items = d.items
        self.get = d.get


def _mock(d):
    m = Mock()
    m.items = d.items
    m.get = d.get
    return m


def _magic(d):
    m = MagicMock()
    m.items.return_value = d.items()
    m.get.side_effect = d.get
    return m


LOOKUP = {"a proxy": Proxy, "a slots class": SlotsItems, "a Mock": _mock, "a MagicMock": _magic}


@pytest.mark.parametrize("make", LOOKUP.values(), ids=LOOKUP)
def test_n3_a_type_that_overrides_the_lookup_is_accepted_as_supplied_and_as_a_name_map(make):
    action = ONTOLOGY.action("act")
    assert accepted(lambda: check_attachments(ONTOLOGY, "act", make({"n": 1}), "R")) is None
    got = accepted(lambda: check_attachments(ONTOLOGY, "act", make({}), "R"))
    assert got is not None and got.cause == "attachment-missing"
    assert accepted(lambda: pending_attachments(action, make({"n": 1}))) == ()
    assert accepted(lambda: pending_attachments(action, make({}))) == ("n",)
    assert accepted(lambda: check_writes(ONTOLOGY, "act", ["U"], make({"U": "T"}))) is None
    got = accepted(lambda: check_writes(ONTOLOGY, "act", ["U"], make({})))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared"


def test_n3_what_is_written_may_be_a_mock_that_iterates():
    assert (
        accepted(lambda: check_writes(ONTOLOGY, "act", MagicMock(__iter__=lambda s: iter(["T"]))))
        is None
    )
    # a Mock does not iterate: refused, as a reason
    assert isinstance(accepted(lambda: check_writes(ONTOLOGY, "act", Mock())), Refusal)


def _landed(**part):
    """Make a step of the part and land a request on it: what it raised, when it was made, and when it landed."""
    step = accepted(
        lambda: Step(
            ONTOLOGY,
            InMemoryTrialPort("A", {}),
            operations={"act": lambda copy, params: None},
            **part,
        )
    )
    return outcome(lambda: step.land(Request("act", "p", "R", {"n": 1}, {})))


def test_n4_a_scopes_duck_with_only_restriction_is_accepted_and_the_miss_is_a_bounded_reason_at_use():
    got, exc = _landed(scopes=types.SimpleNamespace(restriction=lambda scope: {}))
    assert isinstance(exc, AttributeError | ValueError), kit.brief(
        got, exc
    )  # the parent: an AttributeError
    assert kit.verdict(got, exc, quiet=False) is None, kit.brief(got, exc)


def test_n4_a_waivers_duck_with_only_check_is_accepted_and_the_miss_is_a_bounded_reason_at_use():
    got, exc = _landed(waivers=types.SimpleNamespace(check=lambda *a, **k: None))
    assert isinstance(exc, AttributeError | ValueError), kit.brief(got, exc)
    assert kit.verdict(got, exc, quiet=False) is None, kit.brief(got, exc)


def test_n4_a_mock_of_the_scopes_and_of_the_waivers_is_simply_called():
    got, exc = _landed(scopes=create_autospec(ScopeDeclaration, instance=True), waivers=MagicMock())
    assert exc is None, kit.brief(got, exc)


def test_b1_the_actor_is_judged_only_where_the_action_requires_one():
    permissions = Permissions(ONTOLOGY)
    for actor in (5, b"p", ["p"], object(), None):
        got, exc = outcome(lambda a=actor: permissions.require_actor("sign", a))
        assert exc is None and isinstance(got, Refusal), kit.brief(got, exc)
        assert got.kind in (RefusalKind.DECLARATION_UNMET, RefusalKind.ACTOR_MISSING)
        for action in ("act", "peek"):
            got, exc = outcome(lambda a=actor, n=action: permissions.require_actor(n, a))
            assert exc is None and got is None, kit.brief(got, exc)
    assert accepted(lambda: permissions.require_actor("sign", "p")) is None
    got = accepted(lambda: permissions.require_actor("sign", ""))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.ACTOR_MISSING


def _gen(items):
    return (x for x in items)


UNREADABLE = {
    "an iterator of ints": lambda: iter([1, 2]),
    "a generator of ints": lambda: _gen([1, 2]),
    "a deque of ints": lambda: collections.deque([1, 2]),
    "a list of ints": lambda: [1, 2],
    "a set of ints": lambda: {1},
    "an iterator of a list key": lambda: iter([([], 1)]),
    "an iterator of a triple": lambda: iter([("a", 1, 2)]),
    "keys of a dict": lambda: {"a": 1}.keys(),
    "a text": lambda: "ab",
    "bytes": lambda: b"ab",
    "an object with keys and no item getter": lambda: KeysOnly(),
    "an object whose keys are no iterable": lambda: KeysBad(),
}


@pytest.mark.parametrize("make", UNREADABLE.values(), ids=UNREADABLE)
@pytest.mark.parametrize("part", ["operations", "record_names"])
def test_b2_what_dict_cannot_read_is_one_bounded_line_of_both_classes(part, make):
    got, exc = outcome(lambda: Step(ONTOLOGY, InMemoryTrialPort("A", {}), **{part: make()}))
    assert isinstance(exc, ValueError) and isinstance(exc, TypeError), kit.brief(got, exc)
    assert kit.one_line(str(exc)) and len(str(exc)) < kit.BOUND


class KeysOnly:
    def keys(self):
        return ["a"]


class KeysBad:
    def keys(self):
        return 5


class KeysRaisesTypeError:
    def keys(self):
        raise TypeError("the author's own TypeError")


class OwnIterRaises:
    def __iter__(self):
        raise RuntimeError("the author's own")


class OwnIterTypeError:
    def __iter__(self):
        raise TypeError("the author's own TypeError")


@pytest.mark.parametrize("part", ["operations", "record_names"])
def test_b2_an_authors_own_iterator_raise_propagates(part):
    got, exc = outcome(
        lambda: Step(ONTOLOGY, InMemoryTrialPort("A", {}), **{part: OwnIterRaises()})
    )
    assert type(exc) is RuntimeError, kit.brief(got, exc)
    got, exc = outcome(
        lambda: Step(ONTOLOGY, InMemoryTrialPort("A", {}), **{part: OwnIterTypeError()})
    )
    assert type(exc) is TypeError and str(exc) == "the author's own TypeError", kit.brief(got, exc)

    got, exc = outcome(
        lambda: Step(ONTOLOGY, InMemoryTrialPort("A", {}), **{part: KeysRaisesTypeError()})
    )
    assert type(exc) is TypeError and str(exc) == "the author's own TypeError", kit.brief(got, exc)

    def gen():
        yield ("a", 1)
        raise ZeroDivisionError

    got, exc = outcome(lambda: Step(ONTOLOGY, InMemoryTrialPort("A", {}), **{part: gen()}))
    assert type(exc) is ZeroDivisionError, kit.brief(got, exc)


NON_TRANSITIONS = {
    "an int": 5,
    "a text": "t0",
    "none": None,
    "an object": object(),
    "a namespace": types.SimpleNamespace(),
}


@pytest.mark.parametrize("value", NON_TRANSITIONS.values(), ids=NON_TRANSITIONS)
def test_advise_and_check_decider_handed_no_transition_give_a_bounded_reason(value):
    engine = StageEngine(ONTOLOGY, port())
    got, exc = outcome(partial(engine.advise, value, None))
    assert isinstance(exc, AttributeError | ValueError | TypeError), kit.brief(got, exc)
    assert kit.verdict(got, exc, quiet=False) is None, kit.verdict(got, exc, quiet=False)
    got, exc = outcome(partial(engine.check_decider, value, "R"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
        got, exc
    )
    assert kit.verdict(got, exc, quiet=False) is None


def test_advise_and_check_decider_take_a_duck_transition_as_the_parent_did():
    engine = StageEngine(ONTOLOGY, port())
    duck = Mock()
    assert accepted(lambda: engine.advise(duck, None)) is None  # its trigger is no detect predicate
    got, exc = outcome(partial(engine.check_decider, duck, "R"))
    assert exc is None, kit.brief(got, exc)


class NoIter:
    """`__iter__ = None` and a `__getitem__`: `iter()` refuses it."""

    __iter__ = None

    def __getitem__(self, i):
        return ["T"][i]


def test_a_written_that_sets_its_iterator_to_none_is_a_bounded_refusal():
    got, exc = outcome(lambda: check_writes(ONTOLOGY, "act", NoIter()))
    assert exc is None and isinstance(got, Refusal), kit.brief(got, exc)
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert kit.verdict(got, exc, quiet=False) is None


def test_the_step_is_landed_as_before_with_a_duck_ontology_and_a_mock_port():
    duck = DUCKS["a namespace"]

    def act(copy, params):
        copy.records["r1"] = {"type": "T"}

    step = accepted(
        lambda: Step(
            duck, InMemoryTrialPort("A", {}), operations={"act": act}, record_names={"T": "T"}
        )
    )
    got, exc = outcome(lambda: step.land(Request("act", "p", "R", {"n": 1}, {})))
    assert exc is None and isinstance(got, Landing), kit.brief(got, exc)


def test_a_declaration_of_the_right_kind_is_read_itself_and_not_through_a_proxy():
    # the speed of the parent: a process ontology (or a subclass) is read directly, a duck only is read by proxy
    for engine in (
        Permissions(ONTOLOGY),
        StatusGate(ONTOLOGY, None),
        StageEngine(ONTOLOGY, port()),
        Admissibility(ONTOLOGY),
        Step(ONTOLOGY, InMemoryTrialPort("A", {})),
    ):
        assert getattr(engine, "_onto", None) is ONTOLOGY, type(engine).__name__
    assert getattr(Permissions(DUCKS["a namespace"]), "_onto", None) is not DUCKS["a namespace"]


class AsksItsClass:
    """A value whose `__class__` raises: the kind of a value is judged by its type, never by what it says it is."""

    @property
    def __class__(self):
        raise RuntimeError("the class of the value was asked")


def test_the_kind_of_an_ontology_is_judged_by_its_type_and_never_asks_the_value_for_its_class():
    engine = accepted(lambda: Permissions(AsksItsClass()))
    got, exc = outcome(lambda: engine.check("R", "act", stage="A"))
    assert isinstance(exc, ValueError | AttributeError), kit.brief(got, exc)
    assert not isinstance(exc, RuntimeError)
    assert str(exc) == "the process ontology: AsksItsClass, which is not a ProcessOntology"


def test_what_cannot_be_read_names_the_kind_and_what_was_required_in_one_line():
    got, exc = outcome(lambda: Permissions(5).check("R", "act", stage="A"))
    assert str(exc) == "the process ontology: 5, which is not a ProcessOntology", kit.brief(
        got, exc
    )
    got, exc = outcome(lambda: pending_attachments(ONTOLOGY.action("act"), 5))
    assert str(exc) == "the attachments supplied: 5, which is not a mapping", kit.brief(got, exc)
    got, exc = outcome(lambda: StageEngine(ONTOLOGY, port()).advise(5, None))
    assert str(exc) == "the transition: 5, which is not a Transition", kit.brief(got, exc)


def test_a_check_handed_what_it_cannot_read_refuses_with_where_and_what_was_required():
    for call, where, required in (
        (
            lambda: check_attachments(ONTOLOGY, "act", 5, "R"),
            "the attachments supplied",
            "a mapping",
        ),
        (lambda: check_attachments(5, "act", {}, "R"), "the process ontology", "a ProcessOntology"),
        (lambda: check_trial_supported(5, "act"), "the process ontology", "a ProcessOntology"),
        (lambda: check_writes(5, "act", ["T"]), "the process ontology", "a ProcessOntology"),
        (lambda: check_writes(ONTOLOGY, "act", ["T"], 5), "the record-type map", "a mapping"),
        (
            lambda: StageEngine(ONTOLOGY, port()).check_decider(5, "R"),
            "the transition",
            "a Transition",
        ),
    ):
        got = accepted(call)
        assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET
        assert (got.where, got.required) == (where, required), kit.brief(got, None)


class CountsIterations:
    def __init__(self):
        self.iterated = 0

    def __iter__(self):
        self.iterated += 1
        return iter(["T"])


def test_what_is_written_is_iterated_once():
    written = CountsIterations()
    assert accepted(lambda: check_writes(ONTOLOGY, "act", written)) is None
    assert written.iterated == 1


class CountsItems:
    def __init__(self):
        self.asked = 0

    def items(self):
        self.asked += 1
        return iter([("n", 1)])


def test_the_attachments_supplied_are_asked_for_their_items_as_often_as_the_parent_asked():
    supplied = CountsItems()
    assert accepted(lambda: check_attachments(ONTOLOGY, "act", supplied, "R")) is None
    assert (
        supplied.asked == 2
    )  # the parent read the items twice in `check_attachments`, once in `pending_attachments`
    supplied = CountsItems()
    assert accepted(lambda: pending_attachments(ONTOLOGY.action("act"), supplied)) == ()
    assert supplied.asked == 1
