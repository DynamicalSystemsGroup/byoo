"""The game's declaration and the assembled game object (WP42, D-2).

A game supplies one :class:`Declaration`; :func:`byoo.assembly.assemble` reads it and gives back the :class:`Game`
every later part reads. At WP42-W1 the declaration holds the game's name and the slots that bring their own checks
(:class:`byoo.declared.Slot`); each part (the world model, the rules, the metrics, the roles, the playbook and the
couplings) joins it as its unit builds it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from byoo.declared import DeclaredNames, Slot

__all__ = ["Declaration", "Game"]


@dataclass(frozen=True)
class Declaration:
    """What a game declares, read once at assembly: its `name`, exact text, and the `slots` that bring their own
    assembly check, a tuple or a list."""

    name: str
    slots: Sequence[Slot] = ()


@dataclass(frozen=True)
class Game:
    """The assembled game object: the `declaration` assembly read, unchanged, and the declared `names` every part's
    check read."""

    declaration: Declaration
    names: DeclaredNames
