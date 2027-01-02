"""Assembly (WP42, D-2): read a game's declaration alone, refuse it with every fault found, or give back the game.

Assembly reads the declaration and calls no hookup, oracle or coupling. Its checks are independent, so each runs and
every refusal is gathered, in the order the checks run (after the first mission's ``check`` and ``assemble``); a
declaration is never accepted with a repair and never changed. Each part's check joins :func:`check` as its unit
builds it, over the declared names the parts give; a part or hookup brings its own (``AssemblyCheck``).
"""

from __future__ import annotations

from byoo.declared import AssemblyCheck, AssemblyRefused, DeclaredNames, Refusal
from byoo.game import Declaration, Game
from byoo.rules import names_of, refusals_of  # WP42-W3
from byoo.values import is_name
from byoo.world import refusals as world_refusals
from byoo.world import with_names as with_world

__all__ = ["assemble", "check"]

GAME = "game"


def _names(declaration: Declaration) -> DeclaredNames:
    """The names the declaration's parts declare; empty until a part is built."""
    rules = DeclaredNames(**names_of(declaration.rules))  # WP42-W3
    return with_world(declaration.world, rules)  # the world model's (WP42-W2)


def check(declaration: object) -> tuple[Refusal, ...]:
    """Every refusal of `declaration`, in the order the checks run, empty when it assembles; a value that is no
    :class:`~byoo.game.Declaration` is refused. Never raises on a declaration's fault."""
    if type(declaration) is not Declaration:
        return (Refusal("a game supplies a declaration", GAME),)
    refusals: list[Refusal] = []
    if not is_name(declaration.name):
        refusals.append(Refusal("a declared name is exact text", GAME, ("name",)))
    names = _names(declaration)
    # WP42-W3b: a game has a world model and rules (the ACE's ruling); either left out is refused, naming it.
    for part, value, said in (
        ("world model", declaration.world, "a world model"),
        ("rules", declaration.rules, "its rules"),
    ):
        if value is None:
            refusals.append(Refusal(f"a game declares {said}", part))
    refusals.extend(world_refusals(declaration.world, names))  # the world model (WP42-W2)
    checks = declaration.checks if type(declaration.checks) is tuple else ()
    if type(declaration.checks) is not tuple:
        refusals.append(Refusal("the checks are a tuple", GAME, ("checks",)))
    for k, each in enumerate(checks):
        if not isinstance(each, AssemblyCheck):
            refusals.append(Refusal("an entry is an assembly check", GAME, (f"checks[{k}]",)))
        elif type(got := each.refusals(names)) is tuple and all(type(r) is Refusal for r in got):
            refusals.extend(got)
        else:
            refusals.append(
                Refusal("an assembly check gives a tuple of refusals", GAME, (f"checks[{k}]",))
            )
    refusals.extend(refusals_of(declaration.rules, names))  # WP42-W3: the rules (C-P2)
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
