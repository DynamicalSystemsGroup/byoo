"""WP5f R-17 (RR-79, BI-82): check 2 refuses a rule id used twice, so that a refusal or a finding names one rule.

Each broken instance is the well-formed base declaration of `test_check2` with one change, so the test asserts that
RR-79 is the only reason raised, and that it is raised at the second declaration.
"""

from dataclasses import replace

from test_check2 import base, ids, only

from byoo.assembly.domain import Completeness, Constraint, check_domain


def second_constraint_named_c1():
    """BI-82: a field-presence constraint on f1 of T1 and a value-in-set constraint on f2 of T1, both named c1."""
    first = base().constraints[0]  # c1, field-presence on (T1, f1)
    second = Constraint(
        "c1",
        "value-in-set",
        tier="t1",
        sense="hard",
        types=("T1",),
        fields=(("T1", "f2"),),
    )
    return replace(base(), constraints=(first, second))


def test_rr79_bi82_two_constraints_under_one_id():
    reasons = only(second_constraint_named_c1(), "RR-79")
    assert len(reasons) == 1
    assert "c1" in reasons[0].found
    assert reasons[0].where.endswith("constraint c1")


def test_rr79_bi82_a_completeness_rule_under_the_id_of_a_constraint():
    k = Completeness("c1", "completeness-coverage", types=("T1", "T2"), tier="t2")
    reasons = only(replace(base(), completeness=(k,)), "RR-79")
    assert len(reasons) == 1
    assert reasons[0].where.endswith("completeness rule c1"), "the second declaration is named"


def test_rr79_bi82_two_completeness_rules_under_one_id():
    k = Completeness("k1", "completeness-coverage", types=("T1",), tier="t2")
    only(replace(base(), completeness=(base().completeness[0], k)), "RR-79")


def test_rr79_a_third_declaration_is_refused_too():
    d = second_constraint_named_c1()
    third = replace(d.constraints[1], kind="field-presence", fields=(("T1", "f1"),))
    reasons = only(replace(d, constraints=(*d.constraints, third)), "RR-79")
    assert len(reasons) == 2


def test_rr79_the_reason_states_what_is_required():
    reason = only(second_constraint_named_c1(), "RR-79")[0]
    assert "one rule" in reason.required


def test_rr79_a_declaration_with_each_id_once_is_accepted():
    assert ids(check_domain(base())) == set()


def test_rr79_other_reasons_are_still_raised_with_it():
    d = second_constraint_named_c1()
    bad = replace(d.constraints[1], sense="medium")
    assert ids(check_domain(replace(d, constraints=(d.constraints[0], bad)))) == {"RR-79", "RR-43"}
