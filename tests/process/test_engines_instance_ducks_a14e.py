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


def test_a_value_that_carries_the_methods_on_the_instance_is_simply_called_whatever_its_lookup():
    # the instance attribute is found before `__getattr__` is asked: the value is read as the parent read it
    quiet = lambda **m: _carrying(Quiet, **m)
    assert check_writes(ONTOLOGY, "act", ["U"], quiet(get=lambda k, d=None: "T")) is None
    assert check_attachments(ONTOLOGY, "act", quiet(items=lambda: iter([("n", 1)])), "R") is None
    assert pending_attachments(ONTOLOGY.action("act"), quiet(items=lambda: iter(()))) == ("n",)
    assert not CALLS


def test_a_value_of_none_of_the_shapes_is_refused_with_a_reason_that_names_its_kind():
    # a value that lacks what is read is asked (its own `__getattr__` ticks, as it did for the parent's call)
    # and the answer is the reason, not the bare `AttributeError`
    got, exc = outcome(lambda: check_writes(ONTOLOGY, "act", ["T"], Quiet()))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, kit.brief(
        got, exc
    )
    assert "Quiet" in got.found and kit.verdict(got, exc, quiet=False) is None
    got, exc = outcome(lambda: pending_attachments(ONTOLOGY.action("act"), Quiet()))
    assert isinstance(exc, ValueError | AttributeError | TypeError) and "Quiet" in str(exc)
    for part in ("scopes", "waivers"):
        got, exc = outcome(partial(_step, **{part: Quiet()}))
        assert exc is None  # built as the parent built it: read where a request lands


def test_an_exception_the_authors_own_lookup_raises_is_the_authors():
    # a collaborator's own raise propagates as the parent propagated it
    got, exc = outcome(lambda: check_writes(ONTOLOGY, "act", ["T"], Loud()))
    assert type(exc) is RuntimeError, kit.brief(got, exc)
    got, exc = outcome(lambda: pending_attachments(ONTOLOGY.action("act"), Loud()))
    assert type(exc) is RuntimeError, kit.brief(got, exc)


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
