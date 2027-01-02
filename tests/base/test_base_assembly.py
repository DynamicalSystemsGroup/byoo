"""The frame of the game and its assembly (WP42-W1, D-2): a declaration with no parts yet, every refusal gathered."""

import dataclasses

import pytest
from base_minimal import RULES, WORLD

from byoo.assembly import assemble, check
from byoo.declared import AssemblyRefused, DeclaredNames, Refusal
from byoo.game import Declaration, Game
from byoo.rules import names_of

LEAST = {"world": WORLD, "rules": RULES}
"""The parts every declaration holds (the ACE's ruling: a game has a world model and rules)."""
NAMES = DeclaredNames(**names_of(RULES))


class Counted:
    """A slot standing in for WP43's ledger slot (test support): counts its calls and gives planted refusals."""

    def __init__(self, part, *checks):
        self.part, self.checks, self.calls = part, checks, []

    def refusals(self, names):
        self.calls.append(names)
        return tuple(Refusal(c, self.part, ("x",)) for c in self.checks)


def test_a_declaration_of_the_least_parts_assembles_to_a_frozen_game_object():
    declaration = Declaration("fishery", **LEAST)
    game = assemble(declaration)
    assert type(game) is Game and game.declaration is declaration
    assert game.names == NAMES
    with pytest.raises(dataclasses.FrozenInstanceError):
        game.names = None


def test_assembly_reads_each_slots_check_once_over_the_declared_names():
    slot = Counted("ledger")
    assert check(Declaration("fishery", (slot,), **LEAST)) == ()
    assert slot.calls == [NAMES]


def test_every_refusal_of_a_declaration_is_reported_at_once():
    a, b = Counted("ledger", "a trigger names a declared event kind"), Counted("hookups", "c", "d")
    declaration = Declaration(10**400, (a, "not an assembly check", b), **LEAST)
    with pytest.raises(AssemblyRefused) as refused:
        assemble(declaration)
    assert [str(r) for r in refused.value.refusals] == [
        "a declared name is exact text: game (name)",
        "a trigger names a declared event kind: ledger (x)",
        "an entry is an assembly check: game (checks[1])",
        "c: hookups (x)",
        "d: hookups (x)",
    ]
    assert "10" not in str(refused.value)  # the offending value is never shown (LR-6)


@pytest.mark.parametrize("value", [None, "fishery", object(), 10**400])
def test_a_value_that_is_no_declaration_is_refused_never_raised(value):
    assert [str(r) for r in check(value)] == ["a game supplies a declaration: game"]


@pytest.mark.parametrize("checks", ["ledger", [Counted("ledger")], {"ledger": None}])
def test_checks_held_in_anything_but_a_tuple_are_refused_and_the_other_checks_still_run(checks):
    assert [str(r) for r in check(Declaration("", checks, **LEAST))] == [
        "a declared name is exact text: game (name)",
        "the checks are a tuple: game (checks)",
    ]


def test_an_assembly_check_giving_no_tuple_of_refusals_is_refused_never_raised_nor_shown():
    none, text = Counted("ledger"), Counted("hookups")
    none.refusals, text.refusals = (lambda names: None), (lambda names: "secret value 123")
    refused = [str(r) for r in check(Declaration("fishery", (none, text), **LEAST))]
    assert refused == [
        "an assembly check gives a tuple of refusals: game (checks[0])",
        "an assembly check gives a tuple of refusals: game (checks[1])",
    ]


def test_a_declaration_with_no_world_model_is_refused_naming_the_part():
    assert [str(r) for r in check(Declaration("fishery", rules=RULES))] == [
        "a game declares a world model: world model"
    ]


def test_a_declaration_with_no_rules_is_refused_naming_the_part():
    refused = [str(r) for r in check(Declaration("fishery", world=WORLD))]
    assert refused == ["a game declares its rules: rules"]
    assert [str(r) for r in check(Declaration("fishery"))] == [
        "a game declares a world model: world model",
        "a game declares its rules: rules",
    ]
