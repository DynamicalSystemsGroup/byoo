"""The record a test reads equals what a rig's persisting hookup stored, versions in force included.

While the hookup is bound, :func:`support.record.record` must give exactly the entries the rig stored, so that
the rig's one statement of its versions (``versions``) is what its entries and the record both carry.
"""

from __future__ import annotations

import pytest
from functional.base import BASE, Act, HeldState, Shock
from functional.examples import eligibility, minimal, sensing, traceability

from support.hookup import with_persisting_hookup
from support.record import record, run


def _ask(who, action, case, params=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": Shock()},
    }


_DRAFT = {"version": 2, "min_age": 18, "max_income": 36000, "intended": ("a4",)}
_REQS = {"R1": traceability.Req(0.9, 1)}
CASES = {
    "desk": (
        minimal.Desk,
        {"world": {}, "held": HeldState({"c1": None, "c2": None})},
        [("ana", "write", "c1", {"text": "A first draft"}), ("zed", "write", "c1", {})],
    ),
    "board": (
        eligibility.Board,
        eligibility.initial(),
        [("ivy", "amend", "p1", {"draft": _DRAFT}), ("oto", "a_y", "p1")],
    ),
    "post": (sensing.Post, sensing.x0(), [("wes", "accept", "c1"), ("wes", "flag", "c1")]),
    "office": (
        traceability.Office,
        {"world": {("c1", "requirements"): (_REQS, 1)}, "held": HeldState({"c1": None})},
        [("ash", "open", "c1"), ("zed", "open", "c1")],
    ),
}


@pytest.mark.parametrize("name", CASES)
def test_the_record_equals_what_the_bound_hookup_stored_with_the_rig_s_versions(name):
    make, x0, moves = CASES[name]
    rig = make()
    r = run(
        with_persisting_hookup(rig.binding(), rig.persist), x0, [_ask(*m) for m in moves], **BASE
    )
    assert rig.store and record(rig, r.values) == rig.store
    assert all(z.env.versions == rig.versions for z in rig.store)
