"""Assembly (WP42, D-2): read a game's declaration alone, refuse it with every fault found, or give back the game.

Assembly reads the declaration and calls no hookup, oracle or coupling. Its checks are independent, so each runs and
every refusal is gathered, in the order the checks run (after the first mission's ``check`` and ``assemble``); a
declaration is never accepted with a repair and never changed. Each part's check joins :func:`check` as its unit
builds it, over the declared names the parts give; a slot brings its own check (:class:`byoo.declared.Slot`).
"""

from __future__ import annotations

from byoo.declared import AssemblyRefused, DeclaredNames, Refusal, Slot
from byoo.game import Declaration, Game
from byoo.values import is_name

__all__ = ["assemble", "check"]

GAME = "game"


def _names(declaration: Declaration) -> DeclaredNames:
    """The names the declaration's parts declare; empty until a part is built."""
    return DeclaredNames()


def check(declaration: object) -> tuple[Refusal, ...]:
    """Every refusal of `declaration`, in the order the checks run, empty when it assembles; a value that is no
    :class:`~byoo.game.Declaration` is refused. Never raises on a declaration's fault."""
    if type(declaration) is not Declaration:
        return (Refusal("a game supplies a declaration", GAME),)
    refusals: list[Refusal] = []
    if not is_name(declaration.name):
        refusals.append(Refusal("a declared name is exact text", GAME, ("name",)))
    names = _names(declaration)
    slots = declaration.slots if type(declaration.slots) is tuple else ()
    if type(declaration.slots) is not tuple:
        refusals.append(Refusal("the slots are a tuple", GAME, ("slots",)))
    for k, slot in enumerate(slots):
        if not isinstance(slot, Slot):
            refusals.append(Refusal("a slot brings its own check", GAME, (f"slots[{k}]",)))
        elif type(got := slot.refusals(names)) is tuple and all(type(r) is Refusal for r in got):
            refusals.extend(got)
        else:
            refusals.append(
                Refusal("a slot's check gives a tuple of refusals", GAME, (f"slots[{k}]",))
            )
    return tuple(refusals)


def assemble(declaration: object) -> Game:
    """The game object of `declaration`: the declaration as given, with the names its parts declare.

    Raises
    ------
    AssemblyRefused
        With every refusal :func:`check` finds.
    """
    if refusals := check(declaration):
        raise AssemblyRefused(refusals)
    return Game(declaration, _names(declaration))  # type: ignore[arg-type]
