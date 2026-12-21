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
from byoo.coupling import Finding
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
    assert {t.key for t in p.domain.types} == set(TBOX.page_types) - {"index"}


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


def test_scat_pairing_a_recorded_exception_is_accepted_with_its_reason_and_refused_without():
    """RR-41 (BI-42's neighbour): a kind outside DC-10 is accepted only as a recorded exception with a reason."""
    from byoo.assembly.domain import check_domain

    d = scat.PAIRING.domain
    assert check_domain(d) == ()
    no_reason = replace(d, exceptions={**d.exceptions, "written-form": " "})
    got = check_domain(no_reason)
    assert {r.id for r in got} == {"RR-41"} and all("written-form" in r.found for r in got)
    unrecorded = replace(d, exceptions={})
    assert {r.id for r in check_domain(unrecorded)} == {"RR-41"}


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
