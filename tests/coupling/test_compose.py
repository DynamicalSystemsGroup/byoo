"""R-4 (CC-4, CC-8, CC-7d): composition of a threshold and a ladder, exhaustive over the statuses.

Each row is read off CC-8 (a) to (d) by hand: (a) a rung covering s decides; (b) below a declared ladder's
lowest rung, no finding; (c) with no ladder, the threshold; (d) neither, the own tier. Tiers: None is no finding.
"""

import pytest

from byoo.coupling import Evaluator, Finding

from .shelf import FACTS, STATUSES, ladder, threshold

PART = [("sprout", "note"), ("bloom", "flag")]
FULL = [("seed", None), ("sprout", "note"), ("bloom", "flag")]
FULL_NONSILENT = [("seed", "note"), ("bud", "flag")]

# (name, threshold, ladder, expected tier per status seed, sprout, bud, bloom, law deciding each status)
ROWS = [
    ("neither", None, None, [("flag", None)] * 4),
    ("threshold only", "bud", None, [(None, "th"), (None, "th"), ("flag", "th"), ("flag", "th")]),
    ("partial ladder", None, PART, [(None, "ld"), ("note", "ld"), ("note", "ld"), ("flag", "ld")]),
    ("full ladder", None, FULL, [(None, "ld"), ("note", "ld"), ("note", "ld"), ("flag", "ld")]),
    (
        "threshold and partial ladder",
        "bud",
        PART,
        [(None, "ld"), ("note", "ld"), ("note", "ld"), ("flag", "ld")],
    ),
    (
        "threshold and nonsilent full ladder",
        "bud",
        FULL_NONSILENT,
        [("note", "ld"), ("note", "ld"), ("flag", "ld"), ("flag", "ld")],
    ),
    (
        "threshold and silent-low full ladder",
        "sprout",
        FULL,
        [(None, "ld"), ("note", "ld"), ("note", "ld"), ("flag", "ld")],
    ),
]


def build(th, ld):
    decls = []
    if th:
        decls.append(threshold("c1", th, id="th"))
    if ld:
        decls.append(ladder("c1", ld, id="ld"))
    return Evaluator(tuple(decls), FACTS)


@pytest.mark.parametrize(("name", "th", "ld", "expected"), ROWS, ids=[r[0] for r in ROWS])
def test_table(name, th, ld, expected):
    """Elements: CC-4, CC-8, CC-7 (a)."""
    ev = build(th, ld)
    for status, (tier, law) in zip(STATUSES, expected, strict=True):
        out = ev.evaluate([Finding("c1", "p")], lambda r, s=status: s)
        if tier is None:
            assert out == ()
            continue
        (g,) = out
        assert g.tier == tier
        assert g.status == (status if law else None)
        assert g.law == law
        if law == "th":
            assert g.reason == "c1 applies from bud"
        elif law == "ld":
            assert g.reason == "c1 is graded by status"
        assert g.constraint == "c1" and g.record == "p"


def test_a_ladder_never_raises_a_finding_past_the_own_tier():
    # own tier of c1 is flag (rank 1): no table row grades it as block.
    """Elements: CC-4, CC-8."""
    for _, th, ld, _exp in ROWS:
        ev = build(th, ld)
        for s in STATUSES:
            for g in ev.evaluate([Finding("c1", "p")], lambda r, s=s: s):
                assert g.tier in ("flag", "note")


def test_hard_constraint_ladder_silent_then_own_tier():
    """Elements: CC-4, CC-8."""
    ev = Evaluator((ladder("c2", [("seed", None), ("bud", "block")]),), FACTS)
    got = [bool(ev.evaluate([Finding("c2", "p")], lambda r, s=s: s)) for s in STATUSES]
    assert got == [False, False, True, True]


def test_each_finding_of_a_law_carries_the_law_the_status_the_tier_and_the_reason():
    """Elements: CC-2, CC-7 (d)."""
    ev = build("bud", None)
    (g,) = ev.evaluate([Finding("c1", "p")], lambda r: "bloom")
    assert (g.law, g.status, g.tier, g.reason) == ("th", "bloom", "flag", "c1 applies from bud")
