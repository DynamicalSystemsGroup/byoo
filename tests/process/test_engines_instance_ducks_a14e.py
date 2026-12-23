"""An object that carries the method read of it as an attribute of the instance (a `SimpleNamespace`) is as good as one
whose class has it (the ACE's ruling: a legitimate input is never narrowed; the parent called `names.get`,
`supplied.items()`, `scopes.restriction` and the like on whatever it was handed). The instance side is read without
running anything of the value: only where the type keeps the plain attribute lookup (no `__getattribute__`, no
`__getattr__`, a plain `__dict__`), and a value whose type overrides it is judged by its type alone. A value of none of
the shapes is refused with a bounded reason and no method of it runs.
"""

from __future__ import annotations

import types
from functools import partial

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import CALLS, ONTOLOGY, outcome

from byoo.process import Refusal, RefusalKind, check_attachments, check_writes, pending_attachments
from byoo.step import InMemoryTrialPort, ScopeDeclaration, Step


@pytest.fixture(autouse=True)
def _clean():
    CALLS.clear()


NS = types.SimpleNamespace


def test_a_name_map_that_carries_get_on_the_instance_is_a_name_map():
    assert (
        check_writes(ONTOLOGY, "act", ["U"], NS(get=lambda k, d=None: {"U": "T"}.get(k, d))) is None
    )
    got = check_writes(ONTOLOGY, "act", ["U"], NS(get=lambda k, d=None: d))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared"


def test_attachments_supplied_that_carry_items_on_the_instance_are_a_mapping():
    supplied = NS(items=lambda: iter([("n", 1)]))
    assert check_attachments(ONTOLOGY, "act", supplied, "R") is None
    assert pending_attachments(ONTOLOGY.action("act"), supplied) == ()
    none = NS(items=lambda: iter(()))
    got = check_attachments(ONTOLOGY, "act", none, "R")
    assert isinstance(got, Refusal) and got.cause == "attachment-missing"
    assert pending_attachments(ONTOLOGY.action("act"), none) == ("n",)


def _step(**over):
    return Step(ONTOLOGY, InMemoryTrialPort("A", {}), operations={}, **over)


def test_a_scope_declaration_and_a_waiver_route_that_carry_their_methods_on_the_instance_are_taken():
    scopes = NS(restriction=lambda scope: None, refuse=lambda *a: None)
    waivers = NS(rules_for=lambda *a: (), check=lambda *a: None)
    got, exc = outcome(lambda: _step(scopes=scopes, waivers=waivers))
    assert exc is None and got.scopes is scopes and got.waivers is waivers, kit.brief(got, exc)
    got, exc = outcome(lambda: _step(scopes=ScopeDeclaration()))
    assert exc is None


class Quiet:
    """Carries every method read as an instance attribute, and answers an attribute it has not by ticking."""

    def __getattr__(self, name):
        CALLS.append(f"__getattr__:{name}")
        raise AttributeError(name)


class Loud:
    """Keeps no plain attribute lookup: any attribute read raises (and ticks)."""

    def __getattribute__(self, name):
        CALLS.append(f"__getattribute__:{name}")
        raise RuntimeError("an attribute of the value was read")


def _carrying(cls, **methods):
    value = cls()
    for name, method in methods.items():
        object.__setattr__(value, name, method)  # the instance dict: nothing of the value runs
    return value


HOSTILE = {
    "a value whose __getattr__ ticks": lambda **m: _carrying(Quiet, **m),
    "a value whose __getattribute__ raises": lambda **m: _carrying(Loud, **m),
}


@pytest.mark.parametrize("make", HOSTILE.values(), ids=HOSTILE)
def test_a_value_of_none_of_the_shapes_is_refused_and_no_method_of_it_runs(make):
    for call in (
        lambda: check_writes(ONTOLOGY, "act", ["T"], make(get=lambda k, d=None: d)),
        lambda: check_attachments(ONTOLOGY, "act", make(items=lambda: iter(())), "R"),
    ):
        got, exc = outcome(call)
        assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
            got, exc
        )
        assert kit.verdict(got, exc) is None and not CALLS
    got, exc = outcome(
        lambda: pending_attachments(ONTOLOGY.action("act"), make(items=lambda: iter(())))
    )
    assert type(exc) is ValueError and kit.verdict(got, exc) is None and not CALLS
    for part, methods in (
        ("scopes", {"restriction": lambda s: None, "refuse": lambda *a: None}),
        ("waivers", {"rules_for": lambda *a: (), "check": lambda *a: None}),
    ):
        got, exc = outcome(partial(_step, **{part: make(**methods)}))
        assert type(exc) is ValueError and kit.verdict(got, exc) is None and not CALLS, kit.brief(
            got, exc
        )


def test_a_special_method_carried_on_the_instance_is_no_iterator():
    # `iter()` reads a special method from the type: an instance entry is never one
    got, exc = outcome(lambda: check_writes(ONTOLOGY, "act", NS(__iter__=lambda: iter(["T"]))))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
        got, exc
    )


class OwnDict:
    """Keeps its own `__dict__` (a property that ticks): the instance side is not read."""

    @property
    def __dict__(self):
        CALLS.append("__dict__")
        return {"get": lambda k, d=None: d}


def test_a_type_with_its_own_dict_is_judged_by_its_type_alone():
    got, exc = outcome(lambda: check_writes(ONTOLOGY, "act", ["T"], OwnDict()))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
        got, exc
    )
    assert not CALLS
