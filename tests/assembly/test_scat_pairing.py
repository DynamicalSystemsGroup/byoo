"""WP5c R-20 (SCAT run through assembly) and R-15 (SCAT has no waiver): SCAT's real pairing, taken whole as
one bundle (`scat_tools.pairing`), is accepted by the composing entry; its coupling grades what SCAT's own
code grades; and it declares tiers `error` and `warning`, no waivable tier and no waiver rule.

`-k no_waiver` selects the R-15 tests.
"""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from scat_tools import coupling
from scat_tools import pairing as scat
from scat_tools.checks.problem import REGISTRY
from scat_tools.ops.status import GUARDS
from scat_tools.process import instance, readers
from scat_tools.tbox import TBOX

from byoo.assembly import ConcreteTool, assemble, check
from byoo.assembly.domain import DECLARED_EXCEPTIONS, Constraint, check_domain
from byoo.assembly.pair import Ask, GuardDecl
from byoo.coupling import Coupling, Finding
from byoo.process import Effect, RefusalKind
from byoo.process.refusal import Refusal
from byoo.tiers import Finding as WaiverFinding
from byoo.tiers import InMemoryLedger

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "packages/scat-tools/contracts/machine-interface.schema.json"
T0 = "2026-01-01T00:00:00+00:00"


def test_scat_pairing_is_accepted_by_all_three_checks_and_check_3_ran():
    outcome = check(scat.PAIRING)
    assert outcome.reasons == (), [str(r) for r in outcome.reasons]
    assert outcome.check3_ran and "check 3, pair, ran" in str(outcome)
    assert isinstance(assemble(scat.PAIRING), ConcreteTool)


def test_scat_pairing_is_made_of_scats_own_parts_and_declares_nothing_of_its_own_here():
    p = scat.PAIRING
    assert p.process == instance.ontology()
    assert tuple(p.readers) == readers.REGISTRY.names()
    assert p.pair.couplings == coupling.COUPLINGS
    assert [t.name for t in p.tiers.tiers] == list(coupling.TIERS.names)
    # WP6b-1 (ACE): the index is a generated type the state holds, declared with no domain rule (RR-82)
    assert {t.key for t in p.domain.types} == set(TBOX.page_types)


def test_scat_domain_holds_each_rule_of_the_registry_and_records_the_exceptions_with_their_reasons():
    """Every rule of `rules.ini` is a constraint or a completeness rule of the declaration; the rules of a kind
    no domain contract names (recorded exceptions) carry their kind, and the declaration carries the reasons."""
    d = scat.PAIRING.domain
    declared = {c.id for c in d.constraints} | {k.id for k in d.completeness}
    assert {r.id for r in REGISTRY.rules.values()} <= declared
    exceptions = {r.kind for r in REGISTRY.rules.values() if r.kind in REGISTRY.exceptions}
    assert exceptions and dict(d.exceptions) == REGISTRY.exceptions
    tiers = {t.name for t in scat.PAIRING.tiers.tiers}
    assert {c.tier for c in d.constraints} | {k.tier for k in d.completeness} <= tiers


def _excepted(**over):
    """SCAT's declaration with one more constraint of a declared-exception kind, with what `over` changes."""
    d = scat.PAIRING.domain
    c = Constraint(
        "X-1",
        "written-form",
        "error",
        "soft",
        ("narrative",),
        (("narrative", "title"),),
        reason="the layout of a test table",  # a rule of an exception kind states its own reason
    )
    return replace(d, constraints=(*d.constraints, replace(c, **over)))


def test_scat_pairing_a_recorded_exception_is_accepted_with_its_reason_and_refused_without():
    """RR-41 (BI-42's neighbour): a kind outside DC-10 is accepted only as a declared exception with a reason."""
    d = scat.PAIRING.domain
    assert check_domain(d) == ()
    no_reason = replace(d, exceptions={**d.exceptions, "written-form": " "})
    got = check_domain(no_reason)
    assert {r.id for r in got} == {"RR-41"} and all("written-form" in r.found for r in got)
    unrecorded = replace(d, exceptions={})
    assert {r.id for r in check_domain(unrecorded)} == {"RR-41"}


def test_scat_pairing_the_set_of_exception_kinds_is_closed_and_a_pairing_cannot_extend_it():
    """A kind of no contract is not accepted by recording it with a reason of the pairing's own."""
    assert DECLARED_EXCEPTIONS == ("written-form", "configuration", "exception")
    d = scat.PAIRING.domain
    wide = replace(
        d,
        exceptions={**d.exceptions, "sum-equals": "because I say so"},
        constraints=(*d.constraints, Constraint("X-2", "sum-equals", "error", "soft")),
    )
    got = check_domain(wide)
    assert {r.id for r in got} == {"RR-41"} and all("sum-equals" in r.found for r in got)
    assert len(got) == 2  # the exception recorded, and the constraint that uses it
    only_recorded = replace(d, exceptions={**d.exceptions, "sum-equals": "because I say so"})
    assert {r.id for r in check_domain(only_recorded)} == {
        "RR-41"
    }  # refused though no constraint uses it
    assert not check(replace(scat.PAIRING, domain=wide)).accepted


def test_scat_pairing_an_excepted_constraint_is_judged_like_any_other_by_check_2():
    cases = [
        ({"types": ("nope",)}, "RR-44"),
        ({"fields": (("narrative", "nope"),)}, "RR-44"),
        ({"edge_types": ("nope",)}, "RR-44"),
        ({"tier": None}, "RR-42"),
        ({"tier": " "}, "RR-42"),
        ({"sense": "firm"}, "RR-43"),
    ]
    for over, code in cases:
        assert {r.id for r in check_domain(_excepted(**over))} == {code}, over


def test_scat_pairing_an_excepted_constraint_is_judged_like_any_other_by_check_3():
    p = scat.PAIRING
    # a tier the process does not declare (RR-54)
    got = check(replace(p, domain=_excepted(tier="nope")))
    assert {r.id for r in got.reasons} == {"RR-54"}
    # a coupling on an excepted rule: its constraint, status and tier are read like any other's
    rows = [c for c in p.pair.couplings if c.constraint == "SCAT-TABLE-ROW"]
    (ladder,) = [c for c in rows if c.kind == "ladder"]
    for rung, code in (
        (replace(ladder.ladder[0], tier="nope"), "RR-60"),
        (replace(ladder.ladder[0], status="nope"), "RR-59"),
    ):
        bad = replace(ladder, ladder=(rung, *ladder.ladder[1:]))
        couplings = tuple(bad if c is ladder else c for c in p.pair.couplings)
        outcome = check(replace(p, pair=replace(p.pair, couplings=couplings)))
        assert code in {r.id for r in outcome.reasons}, (code, [str(r) for r in outcome.reasons])
    gone = replace(ladder, constraint="SCAT-NOT-A-RULE")
    couplings = tuple(gone if c is ladder else c for c in p.pair.couplings)
    outcome = check(replace(p, pair=replace(p.pair, couplings=couplings)))
    assert "RR-57" in {r.id for r in outcome.reasons}
    threshold = Coupling(
        "th-extra", "threshold", "SCAT-STATEMENT", "narrative", "x", threshold="nope"
    )
    outcome = check(replace(p, pair=replace(p.pair, couplings=(*p.pair.couplings, threshold))))
    assert "RR-59" in {r.id for r in outcome.reasons}


def test_scat_pairing_a_guard_may_ask_for_the_findings_of_an_excepted_rule_and_only_of_a_declared_one():
    p = scat.PAIRING
    ask = Ask("findings-of-check", check="SCAT-TABLE-ROW")
    ok = replace(p, pair=replace(p.pair, guards=(*p.pair.guards, GuardDecl("g-x", asks=(ask,)))))
    assert check(ok).accepted
    bad = replace(
        p,
        pair=replace(
            p.pair,
            guards=(*p.pair.guards, GuardDecl("g-x", asks=(replace(ask, check="SCAT-NOPE"),))),
        ),
    )
    assert {r.id for r in check(bad).reasons} == {"RR-51"}


def test_scat_pairing_nothing_of_rules_ini_is_filtered_before_assembly_sees_it():
    """The bundle holds exactly the rules of `rules.ini`, read here from the file and not from the registry."""
    from scat_tools.checks.problem import RULES_FILE

    from byoo.domain import parse_declarations

    in_file = set(parse_declarations(RULES_FILE.read_text(encoding="utf-8"))["rules"])
    d = scat.PAIRING.domain
    in_bundle = {c.id for c in d.constraints if not c.id.startswith("field:")} | {
        k.id for k in d.completeness
    }
    assert len(in_file) == 32 and in_bundle == in_file
    assert set(REGISTRY.rules) == in_file and dict(d.exceptions) == REGISTRY.exceptions


@pytest.mark.parametrize("rule", sorted(REGISTRY.rules))
def test_scat_pairing_each_rule_of_rules_ini_is_judged_by_assembly_and_not_taken_on_trust(rule):
    """Each of the 32 reaches check 2: unrepaired (its kind or family unknown) it is refused, naming it."""
    d = scat.PAIRING.domain
    if rule in {k.id for k in d.completeness}:
        broken = replace(
            d,
            completeness=tuple(
                replace(k, family="nope") if k.id == rule else k for k in d.completeness
            ),
        )
    else:
        broken = replace(
            d,
            constraints=tuple(
                replace(c, kind="nope") if c.id == rule else c for c in d.constraints
            ),
        )
    got = check_domain(broken)
    assert got and all(rule in r.where for r in got), [str(r) for r in got]


@pytest.mark.parametrize("kind", ["written-form", "configuration", "exception"])
def test_scat_pairing_an_exception_kind_not_recorded_refuses_exactly_the_rules_of_that_kind(kind):
    d = scat.PAIRING.domain
    got = check_domain(replace(d, exceptions={k: v for k, v in d.exceptions.items() if k != kind}))
    ids = {r.where.rsplit(" ", 1)[-1] for r in got}
    assert {r.id for r in got} == {"RR-41"}
    assert ids == {r.id for r in REGISTRY.rules.values() if r.kind == kind} and ids


def test_scat_pairing_the_outcome_lists_each_recorded_exception_with_its_reason_and_its_constraints():
    outcome = check(scat.PAIRING)
    assert {e.kind for e in outcome.exceptions} == {"written-form", "configuration", "exception"}
    text = str(outcome)
    for rec in outcome.exceptions:
        assert rec.reason == REGISTRY.exceptions[rec.kind]
        assert rec.used_by and set(rec.used_by) == {
            r.id for r in REGISTRY.rules.values() if r.kind == rec.kind
        }
        assert f"exception recorded: {rec.kind} ({rec.reason})" in text
    assert (
        "SCAT-TABLE-ROW" in text
        and "SCAT-OLD-SHAPE" in text
        and "used by no constraint" not in text
    )


def test_scat_pairing_states_what_the_loader_keeps_none_of():
    """The loader keeps no identity statement, role name or cardinality; the bundle states them."""
    for t in scat.PAIRING.domain.types:
        assert t.identity and t.identity.strip()
        refs = [f for f in t.fields if f.target]
        assert all(f.role and f.cardinality for f in refs)
        assert len({f.role for f in refs}) == len(refs)


def test_scat_pairing_names_its_guards_its_operations_and_its_process_state():
    p = scat.PAIRING
    assert {g.name for g in p.pair.guards if g.kind == "guard"} == set(GUARDS.names())
    assert {g.name for g in p.pair.guards if g.kind == "reader"} == set(readers.REGISTRY.names())
    records = {a.name for a in p.process.actions if a.effect is Effect.RECORD}
    import scat_tools

    assert p.pair.operations == records and all(callable(getattr(scat_tools, n)) for n in records)
    assert set(p.pair.state_fields) == {(t, "status") for t in instance.STATUS_SCHEME.record_types}


@pytest.mark.parametrize("constraint", sorted(coupling.LADDERED))
def test_scat_pairing_the_entrys_evaluator_grades_as_scats_own_code_does(constraint):
    ev = assemble(scat.PAIRING).evaluator()
    for status in coupling.STATUSES.names:
        got = ev.evaluate([Finding(constraint, "p")], lambda _r, s=status: s)
        assert [g.tier for g in got] == ([coupling.tier_at(constraint, status)] if got else [])
        assert (coupling.tier_at(constraint, status) is None) == (got == ())


def test_scat_pairing_a_broken_copy_is_refused_by_check_3_so_the_bundle_is_not_vacuous():
    p = replace(scat.PAIRING, pair=replace(scat.PAIRING.pair, operations=frozenset()))
    outcome = check(p)
    assert {r.id for r in outcome.reasons} == {"RR-50"} and outcome.check3_ran


# ---- R-15: SCAT has no waiver and no new tier behaviour


def test_scat_pairing_no_waiver_tiers_are_error_and_warning_and_none_is_waivable():
    tiers = scat.PAIRING.tiers
    assert [t.name for t in tiers.tiers] == ["error", "warning"]
    assert not any(t.waivable for t in tiers.tiers) and tiers.waiver_rules == ()
    error, warning = tiers.tiers
    assert error.blocks and not warning.blocks and warning.advisory


def test_scat_pairing_no_waiver_the_process_has_no_waive_action_and_no_waiver_permission_rule():
    o = scat.PAIRING.process
    assert not any("waive" in a.name for a in o.actions)
    assert not any("waive" in r.action for r in o.permissions)


def test_scat_pairing_no_waiver_nobody_can_waive_a_finding_of_scat_and_the_ledger_stays_empty():
    tool = assemble(scat.PAIRING)
    ledger = InMemoryLedger()
    desk = tool.waiver_desk(ledger)
    for tier in ("error", "warning"):
        got = desk.waive("coder", WaiverFinding("SCAT-FIELD", "a-page", tier), "why", "ann", T0)
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE
    assert tuple(ledger.query("SCAT-FIELD", "a-page")) == ()


def test_scat_pairing_no_waiver_the_machine_interface_schema_gained_no_waiver_or_tier_field():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    text = json.dumps(schema).lower()
    assert "waiv" not in text and "tier" not in text
