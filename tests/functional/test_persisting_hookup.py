"""The persisting hookup is bound or not: the verbose setting is gone from the functional specification.

``verbose persistence`` is a droppable block of the step, and its binding is optional (a callable, or None:
no persisting hookup bound). The instances carry no setting that turns it on or off, and the class constructor
takes no argument for it: a caller binds the hookup or leaves it unbound with
:func:`functional.byoo.with_persisting_hookup`. Each example's default is what it was.
"""

from __future__ import annotations

import inspect
from dataclasses import fields

import pytest
from functional import byoo
from functional.examples import eligibility, game, letters, minimal, sensing, traceability

HOOK = "verbose persistence"
WIRE = "W-42"
# The six instances and whether each binds its persisting hookup by default.
INSTANCES = {
    "minimal": (minimal.Desk, True),
    "letters": (letters.Office, True),
    "eligibility": (eligibility.Board, True),
    "game": (game.Floor, True),
    "sensing": (sensing.Post, False),
    "traceability": (traceability.Office, False),
}


def names(step):
    return {b.name for b in step.blocks}


def wires(step):
    named = {**byoo.WIRES, **byoo.CROSS}
    return {k for k, w in named.items() if w in (*step.wires, *step.cross)}


@pytest.mark.parametrize("name", INSTANCES)
def test_an_instance_has_no_verbose_field_and_binds_its_persisting_hookup_by_default_as_it_did(
    name,
):
    cls, bound = INSTANCES[name]
    assert "verbose" not in {f.name for f in fields(cls)}
    instance = cls()
    binds = instance.binding().binds
    assert HOOK in binds
    if bound:
        assert binds[HOOK] == instance.persist
    else:
        assert binds[HOOK] is None


def test_the_class_constructor_takes_no_verbose_argument():
    assert "verbose" not in inspect.signature(byoo.minimal).parameters


def test_the_minimal_class_binds_its_persisting_hookup_and_the_helper_drops_it_with_its_wire():
    bound = byoo.minimal()
    assert bound.binds[HOOK] == byoo._INSTANCE[HOOK]
    unbound = byoo.with_persisting_hookup(bound, None)
    assert unbound.binds[HOOK] is None
    assert names(bound.reduce()) - names(unbound.reduce()) == {HOOK}
    assert wires(bound.reduce()) - wires(unbound.reduce()) == {WIRE}
    assert bound.binds[HOOK] == byoo._INSTANCE[HOOK]  # the binding given is not changed


def test_the_helper_binds_a_hookup_to_an_instance_that_leaves_it_unbound_by_default():
    post = sensing.Post()
    default = post.binding()
    bound = byoo.with_persisting_hookup(default, post.persist)
    assert bound.binds[HOOK] == post.persist and default.binds[HOOK] is None
    assert names(bound.reduce()) - names(default.reduce()) == {HOOK}
    assert wires(bound.reduce()) - wires(default.reduce()) == {WIRE}
    assert byoo.with_persisting_hookup(bound, None).reduce() == default.reduce()


@pytest.mark.parametrize("name", INSTANCES)
def test_the_helper_turns_an_instance_s_default_over_and_back(name):
    cls, bound = INSTANCES[name]
    instance = cls()
    default = instance.binding()
    flipped = byoo.with_persisting_hookup(default, None if bound else instance.persist)
    assert (HOOK in names(default.reduce())) is bound
    assert (HOOK in names(flipped.reduce())) is not bound
    back = byoo.with_persisting_hookup(flipped, instance.persist if bound else None)
    assert names(back.reduce()) == names(default.reduce())
    assert wires(back.reduce()) == wires(default.reduce())
