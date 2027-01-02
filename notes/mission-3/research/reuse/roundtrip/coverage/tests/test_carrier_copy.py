"""A copy of the carrier leaves the original alone (WP36-E1b's finding, fixed in ``carrier.py``): a copy
built from an application's game wraps it afresh, so the original's pipeline and ledger stay its own."""

import c8
import carrier
from sequences import gating

RECORD = {"r": 1, "check": "identify", "kinds": ["credential not verified"]}
RECORD |= {"names": ["credential"], "arrived": 1, "source": 1}


def test_a_link_after_a_copy_lands_in_the_originals_own_ledger():
    app = carrier.Carrier(gating.GAME)
    made = carrier.Carrier(app.game)  # as c8.Worked.copy and replay_g.Proposed.copy build theirs
    app._link(RECORD)
    assert [z.env.kind for z in app.run.ledger] == ["refusal"] and made.run.ledger == []
    assert app.no_case == app.run.ledger[-1].env.hash and made.no_case == ""


def test_c8s_proposer_copy_leaves_the_original_alone():
    app = c8.Worked(gating.GAME, gating.GAME.run().world)
    made = app.copy()
    app._link(RECORD)
    assert len(app.run.ledger) == 1 and made.run.ledger == []
