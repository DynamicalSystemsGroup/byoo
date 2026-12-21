"""R-2 (CC-1): no coupling declared means two independent factors."""

import pytest

from byoo.coupling import Evaluator, Finding

from .shelf import FACTS, STATUSES

FINDINGS = [Finding("c1", "p1"), Finding("c2", "p1"), Finding("c3", "p2")]
OWN = {"c1": "flag", "c2": "block", "c3": "note"}


def never_read(record):
    raise AssertionError(f"X_P was read for {record}")


def test_default_gives_domain_findings_alone_without_reading_x_p():
    """Elements: CC-1."""
    out = Evaluator((), FACTS).evaluate(FINDINGS, never_read)
    assert [(g.constraint, g.record, g.tier) for g in out] == [
        (f.constraint, f.record, OWN[f.constraint]) for f in FINDINGS
    ]
    assert all(g.law is None and g.status is None for g in out)


def test_default_without_a_status_source_at_all():
    """Elements: CC-1."""
    assert len(Evaluator((), FACTS).evaluate(FINDINGS)) == 3


@pytest.mark.parametrize("status", STATUSES)
def test_default_changing_a_status_changes_no_finding(status):
    """Elements: CC-1."""
    evaluator = Evaluator((), FACTS)
    base = evaluator.evaluate(FINDINGS, lambda r: "seed")
    assert evaluator.evaluate(FINDINGS, lambda r: status) == base


def test_default_a_declaration_on_another_constraint_leaves_this_one_unread():
    """Elements: CC-1."""
    from .shelf import threshold

    seen = []

    def status_of(record):
        seen.append(record)
        return "bloom"

    evaluator = Evaluator((threshold("c3", "bud"),), FACTS)
    out = evaluator.evaluate([Finding("c1", "p1")], status_of)
    assert [g.tier for g in out] == ["flag"] and seen == []
