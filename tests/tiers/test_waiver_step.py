"""WP6b-1 unit A6, the waiver route (D-4; R-8): PC-29, RR-85, MX-6, MX-9 and the per-action Waivability row.

A waiver rule names its tier, its waive action, the action's justification attachment (required, landing in
X_P), optionally its expiry attachment, and the two parameters of a landing that name the finding excused
(the rule id and the record). A waiver lands through the step as a landing of that action. Before it lands
the step reads the tier of the finding the parameters name (the finding standing in the state the landing is
made on, else the rule's own tier, read through the name map's tier part) and refuses a landing at a tier
that is not waivable with `NOT_WAIVABLE`. The base maps the judge's findings to the waiver filter's by rule
id and record, every landing keeps its parameters (SN-15), and the desk and the step give the same answer at
every tier (R-8).

The tiers are those every pairing declares: SCAT's, ANT's and the test pairings' (one case per tier), each
put over one small synthetic world whose domain has one soft rule per tier.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
from ant_entry import process as ant_process
from scat_tools import pairing as scat_pairing

from byoo.assembly.domain import Completeness, Constraint, DomainDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration, check_tiers, waiver_route
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribution,
    Effect,
    PermissionRule,
    Permissions,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.records import Declaration, RecordStore
from byoo.step import (
    STEP_KINDS,
    Finding,
    InMemoryTrialPort,
    Landing,
    RecordsTrialPort,
    Request,
    Step,
    WholeJudge,
)
from byoo.tiers import (
    Finding as WaiverFinding,
)
from byoo.tiers import (
    InMemoryLedger,
    Waiver,
    WaiverDesk,
    WaiverRule,
    waiver_finding,
)

ROOT = Path(__file__).resolve().parents[2]

PERSON, MACHINE = "keeper", "helper"
JUST, EXP = "justification", "expiry"
RULE_P, RECORD_P = "rule", "record"

T0 = datetime(2026, 12, 21, 12, 0, 0, tzinfo=UTC)
AT = T0.isoformat()
LATER = "2027-01-01T00:00:00+00:00"
AFTER_LATER = "2027-02-01T00:00:00+00:00"
EARLIER = "2026-12-01T00:00:00+00:00"

ONTOLOGY = ProcessOntology(
    roles=(Role(PERSON, RoleKind.PERSON), Role(MACHINE, RoleKind.MACHINE)),
    actions=(
        Action("put", Effect.RECORD, Attribution.REQUIRED, writes=("book",)),
        Action(
            "waive",
            Effect.RECORD,
            Attribution.REQUIRED,
            writes=(),
            attachments=(
                Attachment(JUST, Attribution.REQUIRED, lands=True, person_only=True),
                Attachment(EXP, Attribution.OPTIONAL, lands=True, person_only=True),
            ),
        ),
    ),
    admissibility=(AdmissibilityEntry("put"), AdmissibilityEntry("waive")),
    permissions=(PermissionRule(MACHINE, "waive", allow=False, reason="a waiver is a person's"),),
)


def _put(copy, params):
    for name, record in params.get("books", {}).items():
        copy.records[name] = dict(record)


def _waive(copy, params):  # a waiver writes no record: what lands is X_P only
    return None


OPERATIONS = {"put": _put, "waive": _waive}


def _load(path: str):
    """A module of another test directory, by its path (the pairings' tiers are read from it, unchanged).
    It is held under its own name, as its neighbours import it, and reused when already imported."""
    name = Path(path).stem
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _sources() -> dict[str, TierDeclaration]:
    """Every tier declaration the pairings carry: SCAT, ANT and the test pairings."""
    lab = _load("tests/pairings/lab_pairing.py")
    worked = _load("tests/pairings/test_worked_examples.py")
    crates = _load("tests/surface/entries_kit.py")  # the crates are declared here since WP6f-U4b
    _load("tests/surface/surface_kit.py")  # sets_kit imports it by name
    sets = _load("tests/surface/sets_kit.py")
    check3 = _load("tests/assembly/test_check3.py")
    return {
        "scat": scat_pairing.TIERS,
        "ant": ant_process.TIERS,
        "lab": lab.tiers(),
        "worked": worked.ant().tiers,
        "crates": crates.CRATES_TIERS,
        "sets": sets.TIERS,
        "check3": check3.TIERS,
    }


SOURCES = _sources()
CASES = [(source, t.name) for source, decl in SOURCES.items() for t in decl.tiers]


def rule_of(tier: str) -> str:
    return f"rule-{tier}"


def full_rule(tier: str) -> WaiverRule:
    return WaiverRule(tier, "waive", JUST, EXP, RULE_P, RECORD_P)


def with_rules(decl: TierDeclaration) -> TierDeclaration:
    """The declaration with a full waiver rule for each waivable tier (RR-85's parts), the tiers unchanged.

    A pairing with no waivable tier (SCAT) declares no waive action, so nothing could be landed as a waiver;
    the world then adds one waivable tier, `carrier`, whose rule carries the waive action. The pairing's own
    tiers are still the cases, and none of them gains a rule."""
    tiers = tuple(decl.tiers)
    if not any(t.waivable for t in tiers):
        tiers = (*tiers, TierDecl("carrier", blocks=False, waivable=True, advisory=False))
    return replace(
        decl, tiers=tiers, waiver_rules=tuple(full_rule(t.name) for t in tiers if t.waivable)
    )


def domain_of(names) -> DomainDeclaration:
    """One soft rule per tier: a book missing the rule's field is a finding of that rule at that tier."""
    return DomainDeclaration(
        constraints=tuple(
            Constraint(rule_of(n), "field-presence", n, "soft", ("book",), (("book", f"f-{n}"),))
            for n in names
        )
    )


def world(
    decl,
    *,
    tier_map=None,
    grade=None,
    port=None,
    seed=None,
    ontology=ONTOLOGY,
    operations=OPERATIONS,
    completeness=(),
    hot_tier=None,
    also=None,
):
    """A step over a synthetic world with `decl`'s tiers; `grade` re-tiers named findings as a coupling would,
    and `hot_tier` re-tiers every finding on a record marked `hot`. `completeness` adds completeness rules
    to the domain (they have no finding here: only their own tier is read)."""
    names = [(tier_map or {}).get(t.name, t.name) for t in decl.tiers]
    domain = replace(domain_of(names), completeness=tuple(completeness))
    route = waiver_route(decl, domain, tier_map=tier_map)
    grade = grade or {}

    def findings_of(copy):
        for name, rec in sorted(copy.records.items()):
            if rec.get("type") != "book":
                continue
            for c in domain.constraints:
                field = c.fields[0][1]
                if field not in rec:
                    tier = grade.get((c.id, name), c.tier)
                    if hot_tier is not None and rec.get("hot"):
                        tier = hot_tier
                    yield Finding("constraint", c.id, name, tier, "soft", f"no {field}")
                    for more in (also or {}).get((c.id, name), ()):
                        yield Finding("constraint", c.id, name, more, "soft", f"no {field}")

    if port is None:
        records = {"b1": {"type": "book"}, "b2": {"type": "book"}} if seed is None else seed
        port = InMemoryTrialPort(stage="", records=json.loads(json.dumps(records)))
    step = Step(
        ontology,
        port,
        operations,
        judge=WholeJudge(findings_of),
        clock=lambda: T0,
        waivers=route,
    )
    return step, port, route, findings_of


def waive(rule=None, record=None, *, justification="known", expiry=None, actor="Kim", role=PERSON):
    params = {}
    if rule is not None:
        params[RULE_P] = rule
    if record is not None:
        params[RECORD_P] = record
    attachments = {}
    if justification is not None:
        attachments[JUST] = justification
    if expiry is not None:
        attachments[EXP] = expiry
    return Request("waive", actor, role, attachments, params)


def desk_for(route, ledger=None):
    return WaiverDesk(
        ledger if ledger is not None else InMemoryLedger(),
        route.domain_tiers,
        Permissions(ONTOLOGY),
    )


def standing(findings_of, port, rule, record) -> Finding:
    (f,) = [f for f in findings_of(port.copy()) if (f.id, f.record) == (rule, record)]
    return f


def complete(refusal):
    assert refusal.found and refusal.where and refusal.required, refusal


def nothing_landed(port):
    assert port.trajectory() == () and port.process_records() == ()


# ---- one case per tier: the step and the desk agree (R-8) ----------------------------------------------


@pytest.mark.parametrize(("source", "tier"), CASES)
def test_one_case_per_tier_the_step_route_and_the_desk_route_give_the_same_answer(source, tier):
    """Elements: PC-29, MX-6, the per-action Waivability row; R-8."""
    decl = with_rules(SOURCES[source])
    step, port, route, findings_of = world(decl)
    version = port.version()
    finding = standing(findings_of, port, rule_of(tier), "b1")
    desk_ledger = InMemoryLedger()
    got = step.land(waive(rule_of(tier), "b1", expiry=LATER))
    by_desk = desk_for(route, desk_ledger).waive(
        PERSON, waiver_finding(finding), "known", "Kim", AT, LATER
    )
    if route.domain_tiers.tier(tier).waivable:
        assert isinstance(got, Landing), got
        assert isinstance(by_desk, Waiver), by_desk
        # attributed; the justification and the expiry are in X_P
        assert [
            (r.name, r.content, r.actor, r.role, r.at, r.action) for r in port.process_records()
        ] == [
            (JUST, "known", "Kim", PERSON, AT, "waive"),
            (EXP, LATER, "Kim", PERSON, AT, "waive"),
        ]
        # the waiver read back from the records and declarations alone is the desk's own waiver
        ledger = route.ledger(port.trajectory(), port.process_records())
        assert ledger.records() == (by_desk,)
        # the product: the same report from both routes; the waived finding is the one named, no other
        now = tuple(findings_of(port.copy()))
        by_step = route.marked(now, ledger, at=AT)
        assert by_step == route.marked(now, desk_ledger, at=AT)
        waived = {(r.finding.constraint, r.finding.subject) for r in by_step if r.waived}
        assert waived == {(rule_of(tier), "b1")}
        assert port.version() == version  # a waiver writes no record
    else:
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
        assert isinstance(by_desk, Refusal) and by_desk.kind is RefusalKind.NOT_WAIVABLE
        complete(got)
        assert (got.found, got.where, got.required) == (
            by_desk.found,
            by_desk.where,
            by_desk.required,
        )
        nothing_landed(port)
        assert desk_ledger.records() == ()


def test_the_table_of_both_routes_is_equal_at_every_tier_of_every_pairing():
    """R-8 as one table: for each (pairing, tier), the step's outcome and the desk's are the same."""
    table_step, table_desk = {}, {}
    for source, tier in CASES:
        step, port, route, findings_of = world(with_rules(SOURCES[source]))
        finding = standing(findings_of, port, rule_of(tier), "b1")
        got = step.land(waive(rule_of(tier), "b1"))
        by_desk = desk_for(route).waive(PERSON, waiver_finding(finding), "known", "Kim", AT)
        table_step[source, tier] = got.kind if isinstance(got, Refusal) else "appended"
        table_desk[source, tier] = by_desk.kind if isinstance(by_desk, Refusal) else "appended"
    assert table_step == table_desk
    assert set(table_step.values()) == {"appended", RefusalKind.NOT_WAIVABLE}
    assert table_step["scat", "error"] == table_step["ant", "tier-1"] == RefusalKind.NOT_WAIVABLE
    assert table_step["ant", "tier-2"] == "appended"


def test_a_machine_role_is_refused_by_both_routes_alike():
    """Who may append is the permission rule (PC-22), on both routes."""
    step, port, route, findings_of = world(with_rules(SOURCES["lab"]))
    got = step.land(waive(rule_of("flag"), "b1", actor="bot", role=MACHINE))
    finding = standing(findings_of, port, rule_of("flag"), "b1")
    by_desk = desk_for(route).waive(MACHINE, waiver_finding(finding), "known", "bot", AT)
    assert got.kind is by_desk.kind is RefusalKind.NOT_PERMITTED
    nothing_landed(port)


# ---- the tier the step reads ----------------------------------------------------------------------------


def test_the_step_reads_the_tier_of_the_standing_finding_not_only_the_rule_s_own():
    """A finding re-tiered in the state (as a coupling grades it) is waived at its tier as found."""
    step, port, _route, _ = world(
        with_rules(SOURCES["lab"]), grade={(rule_of("flag"), "b1"): "gate"}
    )
    got = step.land(waive(rule_of("flag"), "b1"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE
    complete(got)
    assert "gate" in got.found
    assert (
        got.cause is None
    )  # the tier itself is not waivable (the desk's form), not a rule mismatch
    nothing_landed(port)
    assert isinstance(step.land(waive(rule_of("flag"), "b2")), Landing)  # b2's finding is at flag


def test_where_no_finding_stands_the_rule_s_own_tier_is_read():
    """DC-9: the rule's own tier, when the record has no finding of the rule."""
    seed = {"b3": {"type": "book", **{f"f-{t.name}": "x" for t in SOURCES["lab"].tiers}}}
    step, port, _route, findings_of = world(with_rules(SOURCES["lab"]), seed=seed)
    assert tuple(findings_of(port.copy())) == ()
    refused = step.land(waive(rule_of("gate"), "b3"))
    assert isinstance(refused, Refusal) and refused.kind is RefusalKind.NOT_WAIVABLE
    complete(refused)
    assert isinstance(step.land(waive(rule_of("flag"), "b3")), Landing)


def test_the_tier_is_read_through_the_name_map():
    """PC-35: the domain names its tiers its own way; the process side's tier says whether it is waivable."""
    decl = with_rules(
        TierDeclaration(
            (
                TierDecl("P1", blocks=True, waivable=False, advisory=False),
                TierDecl("P2", blocks=False, waivable=True, advisory=False),
                TierDecl("P3", blocks=False, waivable=False, advisory=True),
            )
        )
    )
    tier_map = {"P1": "D1", "P2": "D2", "P3": "D3"}
    step, port, route, findings_of = world(decl, tier_map=tier_map)
    for blocked in ("D1", "D3"):
        got = step.land(waive(rule_of(blocked), "b1"))
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE
    assert isinstance(step.land(waive(rule_of("D2"), "b1")), Landing)
    ledger = route.ledger(port.trajectory(), port.process_records())
    reported = route.marked(tuple(findings_of(port.copy())), ledger, at=AT)
    assert {(r.finding.constraint, r.finding.subject) for r in reported if r.waived} == {
        (rule_of("D2"), "b1")
    }
    assert {r.finding.tier for r in reported} == {"D1", "D2", "D3"}  # the finding's tier is kept


# ---- the refusals of the declaration --------------------------------------------------------------------


@pytest.mark.parametrize("justification", [None, "  "])
def test_a_waiver_with_no_justification_is_refused_as_the_declaration_unmet(justification):
    step, port, _, _ = world(with_rules(SOURCES["lab"]))
    got = step.land(waive(rule_of("flag"), "b1", justification=justification))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET
    complete(got)
    nothing_landed(port)


@pytest.mark.parametrize(
    ("rule", "record"),
    [(None, "b1"), (rule_of("flag"), None), (None, None), ("rule-nowhere", "b1")],
    ids=["no rule named", "no record named", "neither named", "a rule the domain does not have"],
)
def test_a_waiver_naming_no_finding_is_refused_as_the_declaration_not_met(rule, record):
    step, port, _, _ = world(with_rules(SOURCES["lab"]))
    got = step.land(waive(rule, record))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET
    complete(got)
    nothing_landed(port)


@pytest.mark.parametrize(
    "expiry",
    ["next week", "2027-01-01T00:00:00", EARLIER, AT],
    ids=["words", "no offset", "past", "now"],
)
def test_a_malformed_or_already_expired_expiry_is_refused_as_the_declaration_unmet(expiry):
    """The desk raises on both (a `Waiver` needs an ISO time with an offset, after the time given)."""
    step, port, route, findings_of = world(with_rules(SOURCES["lab"]))
    got = step.land(waive(rule_of("flag"), "b1", expiry=expiry))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET
    complete(got)
    nothing_landed(port)
    finding = standing(findings_of, port, rule_of("flag"), "b1")
    with pytest.raises(ValueError):
        desk_for(route).waive(PERSON, waiver_finding(finding), "known", "Kim", AT, expiry)


def test_an_expired_waiver_counts_as_none_on_both_routes():
    """PC-29: an expired waiver is treated as none; the finding is reported, not waived."""
    step, port, route, findings_of = world(with_rules(SOURCES["lab"]))
    assert isinstance(step.land(waive(rule_of("flag"), "b1", expiry=LATER)), Landing)
    desk_ledger = InMemoryLedger()
    finding = standing(findings_of, port, rule_of("flag"), "b1")
    desk_for(route, desk_ledger).waive(PERSON, waiver_finding(finding), "known", "Kim", AT, LATER)
    ledger = route.ledger(port.trajectory(), port.process_records())
    now = tuple(findings_of(port.copy()))
    for at, waived in ((AT, True), (LATER, False), (AFTER_LATER, False)):
        by_step = route.marked(now, ledger, at=at)
        assert by_step == route.marked(now, desk_ledger, at=at)
        got = {(r.finding.constraint, r.finding.subject): r.waived for r in by_step}
        assert got[rule_of("flag"), "b1"] is waived


def test_the_step_s_refusal_of_a_waiver_is_the_base_s_own():
    """`NOT_WAIVABLE` comes from the base's step, as a base refusal of PC-25's kind, not a layer's."""
    step, _port, _, _ = world(with_rules(SOURCES["ant"]))
    got = step.land(waive(rule_of("tier-1"), "b1"))
    assert type(got) is Refusal and got.kind is RefusalKind.NOT_WAIVABLE
    assert type(got).__module__.startswith("byoo.process")
    assert got.kind.value == "not-waivable"


# ---- the mapping, by rule id and record -----------------------------------------------------------------


def test_the_step_s_finding_maps_to_the_filter_s_by_rule_id_and_record_with_its_tier_kept():
    """SN-14."""
    f = Finding("constraint", "r-1", "rec-1", "tier-x", "soft", "m", "place")
    assert waiver_finding(f) == WaiverFinding("r-1", "rec-1", "tier-x")


def test_two_records_of_one_rule_waiving_one_leaves_the_other():
    step, port, route, findings_of = world(with_rules(SOURCES["ant"]))
    assert isinstance(step.land(waive(rule_of("tier-2"), "b2")), Landing)
    ledger = route.ledger(port.trajectory(), port.process_records())
    reported = route.marked(tuple(findings_of(port.copy())), ledger, at=AT)
    marks = {(r.finding.constraint, r.finding.subject): r.waived for r in reported}
    assert marks[rule_of("tier-2"), "b2"] is True
    assert marks[rule_of("tier-2"), "b1"] is False


def test_two_rules_on_one_record_waiving_one_leaves_the_other():
    decl = with_rules(
        TierDeclaration(
            (
                TierDecl("w1", blocks=False, waivable=True, advisory=False),
                TierDecl("w2", blocks=False, waivable=True, advisory=False),
            )
        )
    )
    step, port, route, findings_of = world(decl)
    assert isinstance(step.land(waive(rule_of("w1"), "b1")), Landing)
    ledger = route.ledger(port.trajectory(), port.process_records())
    reported = route.marked(tuple(findings_of(port.copy())), ledger, at=AT)
    assert {(r.finding.constraint, r.finding.subject) for r in reported if r.waived} == {
        (rule_of("w1"), "b1")
    }


# ---- append-only, and every landing's parameters kept (SN-15, MX-9) -----------------------------------


def test_waivers_are_appended_and_earlier_ones_never_change():
    step, port, route, _ = world(with_rules(SOURCES["lab"]))
    step.land(waive(rule_of("flag"), "b1", justification="first"))
    held = (port.trajectory(), port.process_records())
    step.land(waive(rule_of("flag"), "b2", justification="second"))
    assert port.trajectory()[:1] == held[0] and port.process_records()[:1] == held[1]
    ledger = route.ledger(port.trajectory(), port.process_records())
    assert sorted((w.subject, w.justification) for w in ledger.records()) == [
        ("b1", "first"),
        ("b2", "second"),
    ]


def _both_ports(tmp_path):
    memory = InMemoryTrialPort(stage="", records={"b1": {"type": "book"}, "b2": {"type": "book"}})
    store = RecordStore(tmp_path / "r", Declaration(kinds=STEP_KINDS))
    stored = RecordsTrialPort(
        store, stage="", records={"b1": {"type": "book"}, "b2": {"type": "book"}}
    )
    return memory, stored


def test_every_landing_keeps_its_parameters_and_they_read_back_from_the_records_alone(tmp_path):
    """SN-15, MX-9: on the in-memory port and on the records store, read back by a fresh port."""
    decl = with_rules(SOURCES["lab"])
    entries = {}
    for kind, port in zip(("memory", "store"), _both_ports(tmp_path), strict=True):
        step, _, route, _ = world(decl, port=port)
        step.land(Request("put", "Kim", PERSON, {}, {"books": {"b3": {"type": "book"}}, "note": 7}))
        step.land(waive(rule_of("flag"), "b1", expiry=LATER))
        got = port.trajectory()
        assert [e.parameters for e in got] == [
            {"books": {"b3": {"type": "book"}}, "note": 7},
            {RULE_P: rule_of("flag"), RECORD_P: "b1"},
        ]
        entries[kind] = (got, route.ledger(got, port.process_records()).records())
    assert entries["memory"] == entries["store"]
    again = RecordsTrialPort(RecordStore(tmp_path / "r", Declaration(kinds=STEP_KINDS)), stage="")
    assert again.trajectory() == entries["store"][0]
    _, _, route, _ = world(decl)
    assert (
        route.ledger(again.trajectory(), again.process_records()).records() == entries["store"][1]
    )


def test_a_landing_with_no_parameters_keeps_none():
    step, port, _, _ = world(with_rules(SOURCES["lab"]))
    step.land(Request("put", "Kim", PERSON, {}, {"books": {}}))
    step.land(Request("put", "Kim", PERSON, {}, {}))
    assert [e.parameters for e in port.trajectory()] == [{"books": {}}, {}]
    assert port.trajectory()[1].params == ""


# ---- RR-85: the waiver rule is well formed (check 1, AX-7) ----------------------------------------------

T1 = TierDecl("t1", blocks=True, waivable=False, advisory=False)
T2 = TierDecl("t2", blocks=False, waivable=True, advisory=False)
T3 = TierDecl("t3", blocks=False, waivable=False, advisory=True)
GOOD = WaiverRule("t2", "waive", JUST, EXP, RULE_P, RECORD_P)


def decl_with(rule) -> TierDeclaration:
    return TierDeclaration((T1, T2, T3), waiver_rules=(rule,))


def only_rr85(decl, process=ONTOLOGY):
    reasons = check_tiers(decl, process)
    assert {r.id for r in reasons} == {"RR-85"}, [str(r) for r in reasons]
    for r in reasons:
        assert r.found and r.where and r.required
        assert "waiver rule for tier t2" in r.where
        assert str(r).startswith("RR-85: found ") and "; at check 1, process ontology, " in str(r)
    return reasons


def test_rr85_a_well_formed_waiver_rule_is_accepted():
    assert check_tiers(decl_with(GOOD), ONTOLOGY) == ()
    assert (
        check_tiers(decl_with(replace(GOOD, expiry=None)), ONTOLOGY) == ()
    )  # the expiry is optional


def test_rr85_a_desk_only_rule_naming_its_tier_alone_is_refused():
    """The ACE's settlement of open question 6: desk-only waiver rules are retired."""
    only_rr85(decl_with("t2"))
    only_rr85(decl_with(WaiverRule("t2")))


@pytest.mark.parametrize(
    "broken",
    [
        replace(GOOD, action="a9"),
        replace(GOOD, action=None),
        replace(GOOD, justification="n9"),
        replace(GOOD, justification=None),
        replace(GOOD, expiry="n9"),
        replace(GOOD, constraint=None),
        replace(GOOD, record=None),
        replace(GOOD, record=" "),
    ],
    ids=[
        "action not declared",
        "no action",
        "justification not an attachment",
        "no justification",
        "expiry not an attachment",
        "no parameter for the rule",
        "no parameter for the record",
        "a blank parameter name",
    ],
)
def test_rr85_a_waiver_rule_that_does_not_resolve_is_refused(broken):
    """BI-88: each case alone triggers RR-85."""
    only_rr85(decl_with(broken))


@pytest.mark.parametrize(
    "attachment",
    [
        Attachment(JUST, Attribution.OPTIONAL, lands=True, person_only=True),
        Attachment(JUST, Attribution.REQUIRED, lands=False, person_only=True),
    ],
    ids=["justification optional", "justification does not land"],
)
def test_rr85_a_justification_that_is_not_required_or_does_not_land_is_refused(attachment):
    waive_action = ONTOLOGY.action("waive")
    loose = replace(
        waive_action,
        attachments=(attachment, *[a for a in waive_action.attachments if a.name != JUST]),
    )
    onto = replace(
        ONTOLOGY, actions=tuple(loose if a.name == "waive" else a for a in ONTOLOGY.actions)
    )
    only_rr85(decl_with(GOOD), onto)


def test_rr26_and_rr27_read_a_full_rule_s_tier():
    assert {r.id for r in check_tiers(TierDeclaration((T1, T2, T3)), ONTOLOGY)} == {"RR-26"}
    two = TierDeclaration((T1, T2, T3), waiver_rules=(GOOD, replace(GOOD, tier="t1")))
    assert {r.id for r in check_tiers(two, ONTOLOGY)} == {"RR-27"}


def test_rr85_is_judged_against_the_process_ontology_it_is_given():
    """RR-85 resolves the rule's action and attachments against the process ontology. `check` does not yet
    hand the ontology to the tier half (the call is in `byoo.assembly`, outside this unit), so a
    declaration checked without one is judged on RR-26 to RR-28 and RR-72 alone, as before."""
    assert check_tiers(decl_with("t2")) == ()
    assert {r.id for r in check_tiers(decl_with("t2"), ONTOLOGY)} == {"RR-85"}


def test_the_route_is_built_from_the_declarations_alone():
    """The waiver rules, the tiers, the domain's rule tiers and the name map's tier part."""
    decl = with_rules(SOURCES["ant"])
    route = waiver_route(decl, domain_of([t.name for t in decl.tiers]))
    assert route.rules == (full_rule("tier-2"),)
    assert [t.name for t in route.domain_tiers.tiers] == ["tier-1", "tier-2", "tier-3"]
    assert route.rule_tiers == {rule_of(t.name): t.name for t in decl.tiers}


# ---- the review's fix round: the rule matched to the tier read, and the survivors killed -----------------


def test_a_role_permitted_one_waive_action_cannot_waive_another_tier_s_finding_through_it():
    """PC-22 and PC-29: a waive action lands waivers of its own rule's tier only. A role denied
    `waive-high` lands `waive-low` naming a high-tier finding: refused as not waivable, nothing appended."""
    onto = ProcessOntology(
        roles=(Role("senior", RoleKind.PERSON), Role("junior", RoleKind.PERSON)),
        actions=tuple(
            Action(
                name,
                Effect.RECORD,
                Attribution.REQUIRED,
                attachments=(Attachment(why, Attribution.REQUIRED, lands=True, person_only=True),),
            )
            for name, why in (("waive-low", "why-low"), ("waive-high", "why-high"))
        ),
        admissibility=(AdmissibilityEntry("waive-low"), AdmissibilityEntry("waive-high")),
        permissions=(
            PermissionRule(
                "junior", "waive-high", allow=False, reason="seniors waive high findings"
            ),
        ),
    )
    decl = TierDeclaration(
        (
            TierDecl("gate", blocks=True, waivable=False, advisory=False),
            TierDecl("high", blocks=False, waivable=True, advisory=False),
            TierDecl("low", blocks=False, waivable=True, advisory=False),
        ),
        waiver_rules=(
            WaiverRule("high", "waive-high", "why-high", None, RULE_P, RECORD_P),
            WaiverRule("low", "waive-low", "why-low", None, RULE_P, RECORD_P),
        ),
    )
    assert check_tiers(decl, onto) == ()
    ops = {"waive-low": _waive, "waive-high": _waive}
    step, port, route, _ = world(decl, ontology=onto, operations=ops)
    params = {RULE_P: rule_of("high"), RECORD_P: "b1"}
    got = step.land(Request("waive-low", "Jo", "junior", {"why-low": "mine"}, params))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
    complete(got)
    assert "waive-high" in got.required
    nothing_landed(port)
    denied = step.land(Request("waive-high", "Jo", "junior", {"why-high": "mine"}, params))
    assert denied.kind is RefusalKind.NOT_PERMITTED
    nothing_landed(port)
    low = {RULE_P: rule_of("low"), RECORD_P: "b1"}
    assert isinstance(
        step.land(Request("waive-low", "Jo", "junior", {"why-low": "ok"}, low)), Landing
    )
    high = step.land(Request("waive-high", "Al", "senior", {"why-high": "ok"}, params))
    assert isinstance(high, Landing)
    ledger = route.ledger(port.trajectory(), port.process_records())
    assert sorted((w.constraint, w.by) for w in ledger.records()) == [
        (rule_of("high"), "Al"),
        (rule_of("low"), "Jo"),
    ]


def test_two_rules_on_one_action_each_keep_their_own_justification():
    """A waiver under rule B reads back B's justification, not A's."""
    onto = replace(
        ONTOLOGY,
        actions=tuple(
            replace(
                a,
                attachments=(
                    Attachment("why-a", Attribution.REQUIRED, lands=True, person_only=True),
                    Attachment("why-b", Attribution.REQUIRED, lands=True, person_only=True),
                ),
            )
            if a.name == "waive"
            else a
            for a in ONTOLOGY.actions
        ),
    )
    decl = TierDeclaration(
        (
            TierDecl("wa", blocks=False, waivable=True, advisory=False),
            TierDecl("wb", blocks=False, waivable=True, advisory=False),
        ),
        waiver_rules=(
            WaiverRule("wa", "waive", "why-a", None, RULE_P, RECORD_P),
            WaiverRule("wb", "waive", "why-b", None, RULE_P, RECORD_P),
        ),
    )
    assert check_tiers(decl, onto) == ()
    step, port, route, _ = world(decl, ontology=onto)
    for tier, record in (("wb", "b1"), ("wa", "b2")):
        got = step.land(
            Request(
                "waive",
                "Kim",
                PERSON,
                {"why-a": "A", "why-b": "B"},
                {RULE_P: rule_of(tier), RECORD_P: record},
            )
        )
        assert isinstance(got, Landing), got
    ledger = route.ledger(port.trajectory(), port.process_records())
    assert sorted((w.constraint, w.justification) for w in ledger.records()) == [
        (rule_of("wa"), "A"),
        (rule_of("wb"), "B"),
    ]


def test_a_waiver_with_no_actor_is_refused_where_the_action_does_not_require_one():
    """PC-29: a waiver names the person who gave it, even where the action's attribution is optional."""
    onto = replace(
        ONTOLOGY,
        actions=tuple(
            replace(a, attribution=Attribution.OPTIONAL) if a.name == "waive" else a
            for a in ONTOLOGY.actions
        ),
    )
    step, port, _, _ = world(with_rules(SOURCES["lab"]), ontology=onto)
    got = step.land(waive(rule_of("flag"), "b1", actor=None))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.ACTOR_MISSING, got
    complete(got)
    nothing_landed(port)


def test_a_completeness_rule_s_own_tier_is_read_where_no_finding_stands():
    """DC-9: completeness rules carry a tier too; one at a tier that is not waivable is refused."""
    rules = (
        Completeness("k-gate", "completeness-coverage", ("book",), tier="gate"),
        Completeness("k-flag", "completeness-coverage", ("book",), tier="flag"),
    )
    step, port, _, _ = world(with_rules(SOURCES["lab"]), completeness=rules)
    got = step.land(waive("k-gate", "b1"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
    nothing_landed(port)
    assert isinstance(step.land(waive("k-flag", "b1")), Landing)


@pytest.mark.parametrize(
    ("rule", "record"),
    [("  ", "b1"), (rule_of("flag"), " "), (7, "b1")],
    ids=["blank rule", "blank record", "not text"],
)
def test_blank_or_non_text_parameters_name_no_finding(rule, record):
    step, port, _, _ = world(with_rules(SOURCES["lab"]))
    got = step.land(waive(rule, record))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET
    assert got.cause == "waiver-names-no-finding"
    nothing_landed(port)


def _cool(copy, params):
    copy.records[params[RECORD_P]].pop("hot", None)


def test_the_tier_is_read_on_the_state_the_landing_is_made_on_not_the_state_it_makes():
    """A waive operation that changes the finding's tier does not change the tier the step reads."""
    onto = replace(
        ONTOLOGY,
        actions=tuple(
            replace(a, writes=("book",)) if a.name == "waive" else a for a in ONTOLOGY.actions
        ),
    )
    seed = {"b1": {"type": "book", "hot": True}}
    step, port, _, _ = world(
        with_rules(SOURCES["lab"]),
        ontology=onto,
        operations={"put": _put, "waive": _cool},
        seed=seed,
        hot_tier="gate",
    )
    got = step.land(waive(rule_of("flag"), "b1"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
    nothing_landed(port)
    assert port.records["b1"].get("hot") is True


@pytest.mark.parametrize(
    "expiry", [5, 2027.0, ["2027-01-01T00:00:00+00:00"]], ids=["int", "float", "list"]
)
def test_a_non_text_expiry_is_refused_as_malformed(expiry):
    step, port, _, _ = world(with_rules(SOURCES["lab"]))
    got = step.land(waive(rule_of("flag"), "b1", expiry=expiry))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, got
    assert got.cause == "waiver-expiry-malformed"
    nothing_landed(port)


def test_a_waiver_under_a_graded_tier_reads_back_the_rule_s_own_tier_justification_the_stated_limit():
    """Two rules on one action, a declaration RR-85 accepts (both justifications required, so both land on
    every landing). A finding graded from its rule's own tier `wa` to `wb` lands under `wb` (the step checks
    wb's justification). The tier read at landing is not kept, so the read-back takes the rule for the rule's
    own tier and reads back wa's justification: the stated limit of `WaiverRoute.ledger`, not the rule the
    waiver landed under (a fix would keep the rule or the tier read with the landing)."""
    onto = replace(
        ONTOLOGY,
        actions=tuple(
            replace(
                a,
                attachments=(
                    Attachment("why-a", Attribution.REQUIRED, lands=True, person_only=True),
                    Attachment("why-b", Attribution.REQUIRED, lands=True, person_only=True),
                ),
            )
            if a.name == "waive"
            else a
            for a in ONTOLOGY.actions
        ),
    )
    decl = TierDeclaration(
        (
            TierDecl("wa", blocks=False, waivable=True, advisory=False),
            TierDecl("wb", blocks=False, waivable=True, advisory=False),
        ),
        waiver_rules=(
            WaiverRule("wa", "waive", "why-a", None, RULE_P, RECORD_P),
            WaiverRule("wb", "waive", "why-b", None, RULE_P, RECORD_P),
        ),
    )
    assert check_tiers(decl, onto) == ()
    step, port, route, _ = world(decl, ontology=onto, grade={(rule_of("wa"), "b1"): "wb"})
    params = {RULE_P: rule_of("wa"), RECORD_P: "b1"}
    blank_b = step.land(Request("waive", "Kim", PERSON, {"why-a": "A", "why-b": " "}, params))
    assert blank_b.kind is RefusalKind.DECLARATION_UNMET and blank_b.cause == "waiver-unjustified"
    got = step.land(Request("waive", "Kim", PERSON, {"why-a": "A", "why-b": "B"}, params))
    assert isinstance(got, Landing), got
    ledger = route.ledger(port.trajectory(), port.process_records())
    assert [(w.constraint, w.subject, w.justification) for w in ledger.records()] == [
        (rule_of("wa"), "b1", "A")
    ]


def _two_rule_world(rules, attachments, **kw):
    onto = replace(
        ONTOLOGY,
        actions=tuple(
            replace(a, attachments=attachments) if a.name == "waive" else a
            for a in ONTOLOGY.actions
        ),
    )
    decl = TierDeclaration(
        (
            TierDecl("gate", blocks=True, waivable=False, advisory=False),
            TierDecl("high", blocks=False, waivable=True, advisory=False),
            TierDecl("low", blocks=False, waivable=True, advisory=False),
        ),
        waiver_rules=rules,
    )
    return world(decl, ontology=onto, **kw)


WHY = Attachment(JUST, Attribution.REQUIRED, lands=True, person_only=True)


def test_one_action_two_rules_with_other_parameter_names_a_high_finding_through_the_low_names_is_refused():
    """The rule is the one whose own parameters name the finding: the low rule's names, naming a high
    finding, find no rule for its tier."""
    rules = (
        WaiverRule("high", "waive", JUST, None, "rule-h", "record-h"),
        WaiverRule("low", "waive", JUST, None, "rule-l", "record-l"),
    )
    step, port, _, _ = _two_rule_world(rules, (WHY,))
    got = step.land(
        Request("waive", "Kim", PERSON, {JUST: "x"}, {"rule-l": rule_of("high"), "record-l": "b1"})
    )
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
    assert got.cause == "waiver-other-tier"
    nothing_landed(port)
    ok = {"rule-h": rule_of("high"), "record-h": "b1"}
    assert isinstance(step.land(Request("waive", "Kim", PERSON, {JUST: "x"}, ok)), Landing)


def test_every_tier_found_for_the_finding_must_have_a_rule_of_the_action():
    """A judge reporting the rule on b1 at both low and high: `waive` (the low rule's action) is refused,
    since the high tier's rule names another action."""
    rules = (
        WaiverRule("low", "waive", JUST, None, RULE_P, RECORD_P),
        WaiverRule("high", "waive-high", JUST, None, RULE_P, RECORD_P),
    )
    step, port, _, _ = _two_rule_world(rules, (WHY,), also={(rule_of("low"), "b1"): ("high",)})
    got = step.land(waive(rule_of("low"), "b1"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
    assert got.cause == "waiver-other-tier" and "high" in got.found
    nothing_landed(port)
    assert isinstance(step.land(waive(rule_of("low"), "b2")), Landing)


def test_two_rules_at_the_same_tier_on_one_action_are_refused_at_assembly_and_the_route_reads_the_first():
    """WP6b-A6b, the ACE's ruling: assembly refuses a second rule at one tier (RR-85), so no assembled tool
    reaches this; a route built directly from such a declaration reads the first declared rule's expiry
    (documented in `WaiverRoute`)."""
    rules = (
        WaiverRule("low", "waive", JUST, "exp-1", RULE_P, RECORD_P),
        WaiverRule("low", "waive", JUST, "exp-2", RULE_P, RECORD_P),
    )
    attachments = (
        WHY,
        Attachment("exp-1", Attribution.OPTIONAL, lands=True, person_only=True),
        Attachment("exp-2", Attribution.OPTIONAL, lands=True, person_only=True),
    )
    step, port, _, _ = _two_rule_world(rules, attachments)
    onto = replace(
        ONTOLOGY,
        actions=tuple(
            replace(a, attachments=attachments) if a.name == "waive" else a
            for a in ONTOLOGY.actions
        ),
    )
    decl = TierDeclaration((TierDecl("low", False, True, False),), waiver_rules=rules)
    assert [r.id for r in check_tiers(decl, onto)] == ["RR-85"]
    bad_first = {JUST: "x", "exp-1": "words", "exp-2": LATER}
    got = step.land(
        Request("waive", "Kim", PERSON, bad_first, {RULE_P: rule_of("low"), RECORD_P: "b1"})
    )
    assert isinstance(got, Refusal) and got.cause == "waiver-expiry-malformed", got
    assert got.detail == "exp-1"
    nothing_landed(port)
    good_first = {JUST: "x", "exp-1": LATER, "exp-2": "words"}
    landed = step.land(
        Request("waive", "Kim", PERSON, good_first, {RULE_P: rule_of("low"), RECORD_P: "b1"})
    )
    assert isinstance(landed, Landing), landed
