"""The frame of the game and its assembly (WP42-W1, D-2): a declaration with no parts yet, every refusal gathered."""

import dataclasses

import pytest

from byoo.assembly import assemble, check
from byoo.declared import AssemblyRefused, DeclaredNames, Refusal
from byoo.game import Declaration, Game


class Counted:
    """A slot standing in for WP43's ledger slot (test support): counts its calls and gives planted refusals."""

    def __init__(self, part, *checks):
        self.part, self.checks, self.calls = part, checks, []

    def refusals(self, names):
        self.calls.append(names)
        return tuple(Refusal(c, self.part, ("x",)) for c in self.checks)


def test_a_declaration_with_no_parts_assembles_to_a_frozen_game_object():
    declaration = Declaration("fishery")
    game = assemble(declaration)
    assert type(game) is Game and game.declaration is declaration
    assert game.names == DeclaredNames()
    with pytest.raises(dataclasses.FrozenInstanceError):
        game.names = None


def test_assembly_reads_each_slots_check_once_over_the_declared_names():
    slot = Counted("ledger")
    assert check(Declaration("fishery", (slot,))) == ()
    assert slot.calls == [DeclaredNames()]


def test_every_refusal_of_a_declaration_is_reported_at_once():
    a, b = Counted("ledger", "a trigger names a declared event kind"), Counted("hookups", "c", "d")
    declaration = Declaration(10**400, [a, "not a slot", b])
    with pytest.raises(AssemblyRefused) as refused:
        assemble(declaration)
    assert [str(r) for r in refused.value.refusals] == [
        "a declared name is exact text: game (name)",
        "a trigger names a declared event kind: ledger (x)",
        "a slot brings its own check: game (slots[1])",
        "c: hookups (x)",
        "d: hookups (x)",
    ]
    assert "10" not in str(refused.value)  # the offending value is never shown (LR-6)


@pytest.mark.parametrize("value", [None, "fishery", object(), 10**400])
def test_a_value_that_is_no_declaration_is_refused_never_raised(value):
    assert [str(r) for r in check(value)] == ["a game supplies a declaration: game"]


def test_slots_held_in_a_text_or_a_mapping_are_refused_by_their_place():
    assert [str(r) for r in check(Declaration("fishery", "ledger"))] == [
        "the slots are a tuple or a list: game (slots)"
    ]
