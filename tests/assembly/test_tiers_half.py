"""WP5c R-18, the tier half of check 1 (AX-7, RR-26 to RR-28 and the amendment RR-72).

One test per reason, named by it and by the broken instance (`BI-n` of docs/contracts/assembly-checks.md)
that raises it. Each broken instance is the accepted tier declaration with one change, so each test asserts
that the reason named is the only one raised. Names are the neutral ones of the document: tiers t1 (blocks,
not waivable), t2 (surfaces, waivable), t3 (advisory).
"""

from dataclasses import replace

from byoo.assembly.reason import Rejection
from byoo.assembly.tiers import TierDecl, TierDeclaration, check_tiers

T1 = TierDecl("t1", blocks=True, waivable=False, advisory=False)
T2 = TierDecl("t2", blocks=False, waivable=True, advisory=False)
T3 = TierDecl("t3", blocks=False, waivable=False, advisory=True)


def base() -> TierDeclaration:
    return TierDeclaration(tiers=(T1, T2, T3), waiver_rules=("t2",))


def ids(reasons: tuple[Rejection, ...]) -> set[str]:
    return {r.id for r in reasons}


def only(decl: TierDeclaration, rr: str) -> tuple[Rejection, ...]:
    reasons = check_tiers(decl)
    assert ids(reasons) == {rr}, [str(r) for r in reasons]
    for r in reasons:
        text = str(r)
        assert text.startswith(f"{rr}: found ") and "; at check 1, process ontology, " in text
        assert text.index("found ") < text.index("; at ") < text.index("; required ")
        assert r.found and r.where and r.required
    return reasons


def test_base_is_accepted():
    assert check_tiers(base()) == ()


def test_a_degenerate_tier_set_with_no_waivable_tier_and_no_rule_is_accepted():
    """Form and not policy: SCAT-like tiers (an error that blocks, a warning that does not), no waiver."""
    error = TierDecl("error", blocks=True, waivable=False, advisory=False)
    warning = TierDecl("warning", blocks=False, waivable=False, advisory=False)
    assert check_tiers(TierDeclaration(tiers=(error, warning))) == ()


def test_rr26_bi27_waivable_tier_without_waiver_rule():
    """Elements: AX-7, PC-28, PC-29."""
    reasons = only(replace(base(), waiver_rules=()), "RR-26")
    assert len(reasons) == 1 and "t2" in reasons[0].where


def test_rr27_bi28_waiver_declared_for_the_top_tier():
    """Elements: AX-7, PC-28, PC-29."""
    reasons = only(replace(base(), waiver_rules=("t2", "t1")), "RR-27")
    assert len(reasons) == 1 and "t1" in reasons[0].found


def test_rr27_a_waiver_rule_for_an_advisory_or_undeclared_tier():
    """Elements: AX-7, PC-28, PC-29."""
    only(replace(base(), waiver_rules=("t2", "t3")), "RR-27")
    only(replace(base(), waiver_rules=("t2", "t9")), "RR-27")


def test_rr28_bi29_unordered_tier_set():
    """Tiers t1, t2, t3 held as a set have no order.

    Elements: AX-7, PC-28.
    """
    only(replace(base(), tiers=frozenset((T1, T2, T3))), "RR-28")


def test_rr28_bi29_tier_that_does_not_say_what_it_does():
    """Elements: AX-7, PC-28."""
    t4 = TierDecl("t4")  # says neither whether it blocks, nor can be waived, nor is advisory
    reasons = only(replace(base(), tiers=(T1, T2, T3, t4)), "RR-28")
    assert len(reasons) == 1 and "t4" in reasons[0].where
    only(replace(base(), tiers=(T1, T2, T3, replace(T1, name="t4", waivable=None))), "RR-28")
    only(replace(base(), tiers=(T1, T2, T3, replace(T3, name="t4", advisory=None))), "RR-28")
    only(replace(base(), tiers=(T1, T2, T3, replace(T3, name="t4", blocks=None))), "RR-28")


def test_rr72_bi74_two_tiers_with_one_name():
    """Elements: AX-7, PC-28."""
    reasons = only(replace(base(), tiers=(T1, T2, T3, replace(T3, blocks=False))), "RR-72")
    assert len(reasons) == 1 and "t3" in reasons[0].found


def test_every_reason_is_reported_not_the_first():
    decl = TierDeclaration(
        tiers=frozenset((T1, T2, T3)),
        waiver_rules=("t1",),  # no rule for the waivable t2, and one for the blocking t1
    )
    assert ids(check_tiers(decl)) == {"RR-26", "RR-27", "RR-28"}


def test_rr23_is_not_raised_here():
    """Plan mode (RR-23) is WP5f's; no tier declaration raises it."""
    assert "RR-23" not in ids(check_tiers(TierDeclaration(tiers=frozenset((TierDecl("x"),)))))
