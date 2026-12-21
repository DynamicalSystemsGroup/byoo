"""A declared exception shows its reason per rule (ACE ruling on the declared exceptions, 21 Dec).

Each constraint that uses a kind of the declared exceptions carries its own reason (`Constraint.reason`); the
outcome lists it against the rule (`RecordedException.rule_reasons`) and prints it, in addition to the reason of
the kind. A constraint of such a kind with no reason of its own, or a blank one, is refused (RR-41). Every other
check still applies to the excepted constraint, and the kind-level reason requirement is unchanged (see
`test_compose.py` and `test_scat_pairing.py`).
"""

from dataclasses import replace

import pytest
from scat_tools import pairing as scat
from scat_tools.checks.problem import REGISTRY
from test_check3 import TIERS, domain, pair, process

from byoo.assembly import Pairing, check
from byoo.assembly.domain import DECLARED_EXCEPTIONS, Constraint, check_domain

KIND_REASON = "the rule checks how a record is written"
OWN_REASON = "the layout of the table text"


def excepted(kind="written-form", reason=OWN_REASON, cid="X-1", **over) -> Constraint:
    return Constraint(cid, kind, "t1", "soft", ("T1",), (("T1", "f1"),), reason=reason, **over)


def declaration(*constraints, kinds=DECLARED_EXCEPTIONS):
    d = domain()
    return replace(
        d,
        constraints=(*d.constraints, *constraints),
        exceptions={k: KIND_REASON for k in kinds},
    )


def pairing_with(d) -> Pairing:
    return Pairing(process(), d, TIERS, pair())


# ---- the reason of each rule is in the outcome, and printed against the rule


def test_the_own_reason_of_an_excepted_rule_is_in_the_outcome_and_printed_against_the_rule():
    d = declaration(
        excepted(cid="X-1", reason="the layout of the table text"),
        excepted(kind="exception", cid="X-2", reason="no kind states acyclicity"),
    )
    outcome = check(pairing_with(d))
    assert outcome.accepted
    by_kind = {e.kind: e for e in outcome.exceptions}
    assert dict(by_kind["written-form"].rule_reasons) == {"X-1": "the layout of the table text"}
    assert dict(by_kind["exception"].rule_reasons) == {"X-2": "no kind states acyclicity"}
    assert by_kind["configuration"].rule_reasons == ()  # recorded, used by none
    lines = str(outcome).splitlines()
    assert "  X-1: the layout of the table text" in lines
    assert "  X-2: no kind states acyclicity" in lines
    # the kind line stays, and the rule lines follow the kind line of their own kind
    kind_line = next(
        i for i, ln in enumerate(lines) if ln.startswith("exception recorded: written-form")
    )
    assert lines[kind_line + 1] == "  X-1: the layout of the table text"
    assert f"exception recorded: written-form ({KIND_REASON}); used by X-1" in lines


def test_a_rule_that_is_not_an_exception_adds_no_line_to_the_outcome():
    outcome = check(pairing_with(declaration(excepted())))
    assert all(
        ln.startswith(("exception recorded:", "  X-1:")) or not ln.startswith("  ")
        for ln in str(outcome).splitlines()
    )
    assert "c1:" not in str(outcome)


def test_every_exception_rule_of_scat_shows_the_reason_of_its_rules_ini_note():
    """Generic: each rule of the registry that is an exception, whatever their number."""
    outcome = check(scat.PAIRING)
    shown = {rid: why for e in outcome.exceptions for rid, why in e.rule_reasons}
    text = str(outcome).splitlines()
    rules = [r for r in REGISTRY.rules.values() if r.kind in REGISTRY.exceptions]
    assert rules
    for r in rules:
        assert r.note and r.note.strip(), f"{r.id} is an exception and has no reason of its own"
        assert shown[r.id] == r.note
        assert f"  {r.id}: {r.note}" in text
    assert set(shown) == {r.id for r in rules}
    by_kind = {e.kind: e for e in outcome.exceptions}
    for r in rules:
        assert r.id in by_kind[r.kind].used_by and (r.id, r.note) in by_kind[r.kind].rule_reasons


# ---- a missing or blank reason of the rule is refused (RR-41), by that rule alone


@pytest.mark.parametrize("kind", DECLARED_EXCEPTIONS)
@pytest.mark.parametrize("blank", [None, "", " ", "\t"])
def test_an_excepted_constraint_with_no_reason_of_its_own_is_refused_naming_the_constraint(
    kind, blank
):
    d = declaration(excepted(kind=kind, reason=blank))
    got = check_domain(d)
    assert [r.id for r in got] == ["RR-41"], [str(r) for r in got]
    assert "X-1" in got[0].where and "no reason of its own" in got[0].found
    assert kind in got[0].found and "reason" in got[0].required
    report = check(pairing_with(d))
    assert report.accepted is False and report.check3_ran is False


def test_one_blank_among_rules_of_one_kind_refuses_that_rule_only():
    d = declaration(excepted(cid="X-1"), excepted(cid="X-2", reason=" "), excepted(cid="X-3"))
    got = check_domain(d)
    assert [r.id for r in got] == ["RR-41"] and "X-2" in got[0].where


def test_the_reason_of_the_kind_does_not_stand_in_for_the_reason_of_the_rule():
    d = declaration(excepted(reason=None))
    assert d.exceptions["written-form"].strip()
    assert [r.id for r in check_domain(d)] == ["RR-41"]


def test_a_kind_not_recorded_is_refused_once_for_the_rule_not_twice():
    d = declaration(excepted(), kinds=("configuration", "exception"))
    got = check_domain(d)
    assert [r.id for r in got] == ["RR-41"] and "no reason of its own" not in got[0].found


def test_the_kind_level_reason_is_still_required_when_the_rule_has_its_own():
    d = replace(declaration(excepted()), exceptions={"written-form": " "})
    got = check_domain(d)
    assert {r.id for r in got} == {"RR-41"} and any("no reason" in r.found for r in got)


# ---- every other check still applies to an excepted constraint


@pytest.mark.parametrize(
    "over,code",
    [
        ({"types": ("nope",)}, "RR-44"),
        ({"tier": None}, "RR-42"),
        ({"sense": "firm"}, "RR-43"),
    ],
)
def test_an_excepted_constraint_with_its_reason_is_still_judged_like_any_other(over, code):
    assert {r.id for r in check_domain(declaration(replace(excepted(), **over)))} == {code}


# ---- SCAT's own declaration: the shape of the `_excepted()` fixture of test_scat_pairing.py, without a reason


def _scat_with_excepted(**over):
    d = scat.PAIRING.domain
    c = Constraint(
        "X-1", "written-form", "error", "soft", ("narrative",), (("narrative", "title"),), **over
    )
    return replace(d, constraints=(*d.constraints, c))


def test_scat_declaration_with_an_excepted_constraint_and_no_reason_is_refused_by_rr_41_alone():
    d = _scat_with_excepted()
    assert d.constraints[-1].reason is None
    assert {r.id for r in check_domain(d)} == {"RR-41"}
    got = check(replace(scat.PAIRING, domain=d))
    assert {r.id for r in got.reasons} == {"RR-41"} and not got.accepted and not got.check3_ran
    assert {
        r.id for r in check(scat.PAIRING).reasons
    } == set()  # the same declaration, without it, is accepted
    with_reason = _scat_with_excepted(reason="the layout of a test table")
    assert check(replace(scat.PAIRING, domain=with_reason)).accepted


@pytest.mark.parametrize("blank", [None, "", " "])
def test_the_reason_of_the_kind_is_never_shown_as_the_reason_of_a_refused_rule(blank):
    """A rule with no reason of its own is refused, and the outcome does not lend it the reason of its kind."""
    d = declaration(excepted(reason=blank))
    outcome = check(pairing_with(d))
    assert [r.id for r in outcome.reasons] == ["RR-41"]
    lines = str(outcome).splitlines()
    assert f"  X-1: {KIND_REASON}" not in lines
    assert not any(ln.startswith("  X-1:") and KIND_REASON in ln for ln in lines)
    (rec,) = [e for e in outcome.exceptions if e.kind == "written-form"]
    assert dict(rec.rule_reasons)["X-1"] != KIND_REASON
    assert (
        f"exception recorded: written-form ({KIND_REASON}); used by X-1" in lines
    )  # the kind line stays
