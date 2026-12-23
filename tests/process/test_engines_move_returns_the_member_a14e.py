"""What the parent returned as data it still returns: a stage named by a member of a str enumeration is the member in
the `ResolvedMove` and the `Moved` that come back, and the member the port is written; the plain characters are
only for comparing and for the text of a reason."""

from __future__ import annotations

import engine_kit_a14e as kit
from engine_kit_a14e import Named, accepted, port

from byoo.process import Moved, StageEngine
from byoo.process.stage import ResolvedMove


def test_resolve_move_returns_the_stage_as_it_was_passed():
    got = accepted(lambda: StageEngine(kit.ONTOLOGY, port()).resolve_move(Named.B))
    assert isinstance(got, ResolvedMove), kit.brief(got, None)
    assert got.to is Named.B and type(got.to) is Named


def test_move_returns_and_writes_the_stage_as_it_was_passed():
    p = port()
    got = accepted(lambda: StageEngine(kit.ONTOLOGY, p).move(Named.B, role="R"))
    assert isinstance(got, Moved), kit.brief(got, None)
    assert got.to is Named.B
    assert p.current_stage() is Named.B
