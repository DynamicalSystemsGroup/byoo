"""R-12: a tier set is ordered; each tier states whether it blocks, can be waived, is advisory."""

import pytest

from byoo.tiers import Tier, TierSet

# Names share nothing with any pairing.
HARD = Tier("alpha", blocks=True, waivable=False, advisory=False)
SOFT = Tier("beta", blocks=False, waivable=True, advisory=False)
NOTE = Tier("gamma", blocks=False, waivable=False, advisory=True)


def test_tier_set_is_ordered_most_severe_first():
    """Elements: PC-28."""
    ts = TierSet((HARD, SOFT, NOTE))
    assert [t.name for t in ts.tiers] == ["alpha", "beta", "gamma"]
    assert ts.rank("alpha") < ts.rank("beta") < ts.rank("gamma")
    assert ts.more_severe("alpha", "beta")
    assert not ts.more_severe("gamma", "beta")


def test_tier_lookup_gives_the_three_statements():
    """Elements: PC-28."""
    ts = TierSet((HARD, SOFT, NOTE))
    assert (
        ts.tier("alpha").blocks and not ts.tier("alpha").waivable and not ts.tier("alpha").advisory
    )
    assert ts.tier("beta").waivable and not ts.tier("beta").blocks
    assert ts.tier("gamma").advisory


def test_lookup_of_an_undeclared_tier_is_refused():
    with pytest.raises(KeyError, match="zeta"):
        TierSet((HARD,)).tier("zeta")
    with pytest.raises(KeyError):
        TierSet((HARD,)).rank("zeta")


def test_each_tier_must_state_all_three():
    """Elements: PC-28."""
    with pytest.raises(TypeError):
        Tier("x", blocks=True, waivable=False)  # type: ignore[call-arg]


def test_a_tier_cannot_be_both_blocking_and_advisory():
    with pytest.raises(ValueError, match="advisory"):
        Tier("x", blocks=True, waivable=False, advisory=True)


def test_an_advisory_tier_is_not_waivable():
    with pytest.raises(ValueError, match="advisory"):
        Tier("x", blocks=False, waivable=True, advisory=True)


def test_duplicate_names_are_refused():
    with pytest.raises(ValueError, match="alpha"):
        TierSet((HARD, Tier("alpha", False, True, False)))


def test_an_empty_tier_set_is_refused():
    with pytest.raises(ValueError):
        TierSet(())


def test_a_tier_set_is_immutable():
    ts = TierSet((HARD, SOFT))
    assert isinstance(ts.tiers, tuple)
    with pytest.raises(AttributeError):
        ts.tiers = ()  # type: ignore[misc]


def test_tier_names_are_data_the_base_does_not_know():
    ts = TierSet((Tier("severe", True, False, False), Tier("mild", False, True, False)))
    assert ts.tier("mild").waivable
