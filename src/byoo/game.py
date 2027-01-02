"""The game's declaration and the assembled game object (WP42, D-2).

A game supplies one :class:`Declaration`; :func:`byoo.assembly.assemble` reads it and gives back the :class:`Game`
every later part reads. At WP42-W1 the declaration holds the game's name and the assembly checks its parts and
hookups bring (:class:`byoo.declared.AssemblyCheck`); each part (the world model, the rules, the metrics, the roles,
the playbook and the couplings) joins it as its unit builds it; the world model and the rules are required.
"""

from __future__ import annotations

from dataclasses import dataclass

from byoo.declared import AssemblyCheck, DeclaredNames
from byoo.rules import Rules  # WP42-W3
from byoo.world import World

__all__ = ["Declaration", "Game"]


@dataclass(frozen=True)
class Declaration:
    """What a game declares, read once at assembly: its `name`, exact text, the assembly `checks` its parts and
    hookups bring, a tuple, and its parts; a game has a world model and rules, and ``None`` is refused at assembly."""

    name: str
    checks: tuple[AssemblyCheck, ...] = ()
    # The world model (WP42-W2, C-P1): exactly one per game; None is refused at assembly.
    world: World | None = None
    # WP42-W3: the rules (C-P2), required; None is refused at assembly.
    rules: Rules | None = None


@dataclass(frozen=True)
class Game:
    """The assembled game object: the `declaration` assembly read, unchanged, and the declared `names` every part's
    check read."""

    declaration: Declaration
    names: DeclaredNames
