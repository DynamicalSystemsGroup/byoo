"""No example rig keeps a store, and the specification has no block for one: the base keeps no store of its own.

The record of a run is the events its resolutions raise (:func:`support.record.record`) and the entries the
ledger pipeline appends; a rig has no store of its own, and the ledger pipeline is the one block of either
specification that outputs entries.
"""

from __future__ import annotations

import pytest
from functional import byoo
from functional.examples import eligibility, game, letters, minimal, sensing, traceability
from logical.examples import eligibility as le
from logical.examples import game as lg
from logical.examples import letters as ll
from logical.examples import minimal as lm
from logical.examples import sensing as ls
from logical.examples import traceability as lt

RIGS = {
    "minimal": (minimal.Desk, lambda _: lm.board(minimal.Desk(lm.review()))),
    "letters": (letters.Office, lambda o: ll.board(o, ll.letters())),
    "eligibility": (eligibility.Board, lambda b: le.board(b, le.eligibility())),
    "game": (game.Floor, lambda f: lg.board(f, lg.work_queue())),
    "sensing": (sensing.Post, lambda p: ls.board(p)),
    "traceability": (traceability.Office, lambda o: lt.board(o)),
}


@pytest.mark.parametrize("name", RIGS)
def test_a_rig_has_no_store_and_the_ledger_pipeline_is_the_one_block_that_outputs_entries(name):
    make, board = RIGS[name]
    rig = make()
    assert not hasattr(rig, "persist") and not hasattr(rig, "store")
    blocks = {b.name for b in byoo.RESOLUTION.blocks}
    assert set(rig.binding().binds) <= blocks and set(board(rig).binds) <= blocks
    appends = [
        b.name for b in byoo.RESOLUTION.blocks if any(p.type is byoo.Entries for p in b.outputs)
    ]
    assert appends == ["ledger pipeline"]
