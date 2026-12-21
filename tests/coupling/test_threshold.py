"""R-3 (CC-3, CC-2): a threshold is a position in the order, never a name."""

from byoo.coupling import Evaluator, Facts, Finding, OwnConstraint, StatusSet, TierSet

from .shelf import FACTS, STATUSES, threshold


def tiers_over(evaluator, statuses, constraint="c1"):
    return [
        (
            g.tier
            if (
                g := next(
                    iter(evaluator.evaluate([Finding(constraint, "p")], lambda r, s=s: s)), None
                )
            )
            else None
        )
        for s in statuses
    ]


def test_middle_threshold_on_four_statuses():
    """Elements: CC-3."""
    ev = Evaluator((threshold("c1", "sprout"),), FACTS)
    assert tiers_over(ev, STATUSES) == [None, "flag", "flag", "flag"]
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    assert tiers_over(ev, STATUSES) == [None, None, "flag", "flag"]


def test_threshold_at_top_only():
    """Elements: CC-3."""
    ev = Evaluator((threshold("c1", "bloom"),), FACTS)
    assert tiers_over(ev, STATUSES) == [None, None, None, "flag"]


def test_degenerate_threshold_at_least_element_equals_no_coupling():
    """Elements: CC-3."""
    coupled = Evaluator((threshold("c1", "seed"),), FACTS)
    plain = Evaluator((), FACTS)
    for s in STATUSES:
        a = [
            (g.constraint, g.record, g.tier)
            for g in coupled.evaluate([Finding("c1", "p")], lambda r, s=s: s)
        ]
        b = [
            (g.constraint, g.record, g.tier)
            for g in plain.evaluate([Finding("c1", "p")], lambda r, s=s: s)
        ]
        assert a == b


def test_threshold_by_order_not_by_name():
    """Elements: CC-2, CC-3."""
    # The names sort the other way round to the order: z < m < k < a in the set's order.
    names = ("z", "m", "k", "a")
    facts = Facts(
        statuses={"plant": StatusSet(names)},
        tiers=TierSet(("block", "flag", "note")),
        constraints={"c1": OwnConstraint("flag", "soft")},
    )
    ev = Evaluator((threshold("c1", "m"),), facts)
    assert tiers_over(ev, names) == [None, "flag", "flag", "flag"]
