"""Each example rig declares the versions in force of its game, by a literal oracle."""

from __future__ import annotations

import pytest
from functional.examples.eligibility import Board
from functional.examples.minimal import Desk
from functional.examples.sensing import Post
from functional.examples.traceability import Office

PINNED = {
    Desk: {"document review": "1"},
    Board: {"eligibility amendment": "1"},
    Post: {"sensing": "1"},
    Office: {"traceability": "1"},
}


@pytest.mark.parametrize("rig", PINNED, ids=lambda cls: cls.__name__)
def test_each_rig_declares_the_versions_its_game_is_in_force_at(rig):
    assert rig().versions == PINNED[rig]
