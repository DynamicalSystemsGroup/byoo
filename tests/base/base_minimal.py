"""The least a game declares (WP42-W3b; the ACE's ruling, a game has a world model and rules): test support that
the base's tests share, imported by basename as ``tests/base`` is on the path of the tests in it."""

from byoo.rules import Action, Lifecycle, Position, Rules
from byoo.world import World

WORLD = World("minimal", 1)
"""A world model of no kinds, at version 1."""
RULES = Rules(
    (Lifecycle("minimal", ("open",), Position("open")),), (Action("start", (Position("open"),)),)
)
"""One lifecycle of one stage, and the action that starts a case there."""
