"""WP6b-1 unit A6b: the waiver route switched on (D-4; R-8).

What A5 and A6 left because each needed the other, each tested through the assembled tool:

- RR-85 is judged by `check()`: a waivable tier whose waiver rule names its tier alone, or whose rule's
  justification is not required, or that omits a parameter name, refuses the pairing, the reason naming the
  rule's tier (PC-29, RR-85);
- `ConcreteTool.step` carries the pairing's waiver route (MX-6), and none where the pairing declares no waiver
  rule; the tier of a finding is read through the tier part of the name map (PC-35);
- an action that only appends process records needs no domain operation (PC-13's last sentence);
- the waiver desk goes through the waiver rules: a role permitted one waive action cannot waive another tier's
  finding through it, and desk and step agree at every tier, in a world of an action per tier and in a world of
  two rules on one action (PC-29, "two routes, one answer");
- the step's region route runs the base's checkers too (DC-15, N-15): the region equals the whole.

ANT's own migration (its `tier-2` rule a `WaiverRule`, desk results kept) is in `tests/ant/test_waiver_rule.py`.
"""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from byoo.assembly import Pairing, assemble, check
from byoo.assembly.domain import Constraint, DomainDeclaration, FieldDecl, TypeDecl
from byoo.assembly.pair import NameMap, PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import (
    REQUIRED_KEYS,
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribute,
    Attribution,
    Effect,
    PermissionRule,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.step import Finding, InMemoryTrialPort, Landing, Request, WholeJudge
from byoo.tiers import InMemoryLedger, Waiver, WaiverDesk, WaiverRoute, WaiverRule, waiver_finding

T0 = datetime(2026, 12, 22, 12, 0, 0, tzinfo=UTC)
AT = T0.isoformat()
RULE_P, RECORD_P = "rule", "record"
SENIOR, JUNIOR, HELPER = "senior", "junior", "helper"

GATE = TierDecl("gate", blocks=True, waivable=False, advisory=False)
LOW = TierDecl("low", blocks=False, waivable=True, advisory=False)


def waivable(name: str) -> TierDecl:
    return TierDecl(name, blocks=False, waivable=True, advisory=False)


def rule_of(tier: str) -> str:
    return f"rule-{tier}"


def field_of(tier: str) -> str:
    return f"f-{tier}"


def attachment(name: str, requirement=Attribution.REQUIRED, lands=True) -> Attachment:
    return Attachment(name, requirement, lands=lands, person_only=True)


def waive_action(name: str, *justifications: str, effect=Effect.PROCESS_RECORD) -> Action:
    return Action(
        name,
        effect,
        Attribution.REQUIRED,
        attachments=tuple(attachment(j) for j in justifications),
    )


def full(tier: str, action: str = "waive", justification: str = "why") -> WaiverRule:
    return WaiverRule(tier, action, justification, None, RULE_P, RECORD_P)


SILENT = tuple(Attribute(k, silent=True, reason="a test pairing") for k in sorted(REQUIRED_KEYS))


def pairing(
    tiers=(GATE, LOW),
    rules=None,
    actions=None,
    permissions=(),
    tier_map=None,
) -> Pairing:
    """A small pairing: books with one soft rule per tier (a book missing `f-<tier>` is a finding of
    `rule-<tier>` at that tier), a `put` action and the waive actions given (default one, `waive`, with a
    required justification `why`), each waivable tier with the rules given (default one full rule on `waive`).
    `tier_map` is the tier part of the name map: the domain's rules then carry the mapped names."""
    tiers = tuple(tiers)
    names = dict(tier_map or {})
    if actions is None:
        actions = (waive_action("waive", "why"),)
    if rules is None:
        rules = tuple(full(t.name) for t in tiers if t.waivable)
    process = ProcessOntology(
        roles=(
            Role(SENIOR, RoleKind.PERSON),
            Role(JUNIOR, RoleKind.PERSON),
            Role(HELPER, RoleKind.MACHINE),
        ),
        actions=(Action("put", Effect.RECORD, Attribution.REQUIRED, writes=("book",)), *actions),
        admissibility=tuple(AdmissibilityEntry(a) for a in ("put", *(x.name for x in actions))),
        permissions=(
            *(
                PermissionRule(HELPER, a.name, allow=False, reason="a waiver is a person's")
                for a in actions
            ),
            *permissions,
        ),
        attributes=SILENT,
    )
    domain_tiers = [names.get(t.name, t.name) for t in tiers]
    domain = DomainDeclaration(
        types=(
            TypeDecl(
                "book",
                identity="by its name",
                fields=tuple(FieldDecl(field_of(n)) for n in domain_tiers),
            ),
        ),
        constraints=tuple(
            Constraint(rule_of(n), "field-presence", n, "soft", ("book",), (("book", field_of(n)),))
            for n in domain_tiers
        ),
    )
    return Pairing(
        process,
        domain,
        TierDeclaration(tiers, waiver_rules=tuple(rules)),
        PairDeclaration(operations=frozenset({"put"}), names=NameMap(tiers=names)),
    )


def _put(copy, params):
    copy.records[params["record"]] = dict(params["book"])


def _noop(copy, params):
    return None


def findings_of(domain: DomainDeclaration):
    def found(copy):
        for name, rec in sorted(copy.records.items()):
            for c in domain.constraints:
                if rec.get("type") == "book" and c.fields[0][1] not in rec:
                    yield Finding("constraint", c.id, name, c.tier, "soft", "missing")

    return found


def stepped(p: Pairing, operations=None, records=None):
    """The assembled tool's step over two empty books, judged by the domain's rules."""
    tool = assemble(p)
    records = {"b1": {"type": "book"}, "b2": {"type": "book"}} if records is None else records
    port = InMemoryTrialPort(stage="", records=json.loads(json.dumps(records)))
    ops = {"put": _put} if operations is None else operations
    step = tool.step(port, ops, judge=WholeJudge(findings_of(p.domain)), clock=lambda: T0)
    return tool, step, port


def waive(tier: str, action: str = "waive", role: str = SENIOR, why: str = "why", record="b1"):
    return Request(action, "Kim", role, {why: "known"}, {RULE_P: rule_of(tier), RECORD_P: record})


def rr85(p: Pairing) -> list:
    return [r for r in check(p).reasons if r.id == "RR-85"]


# ---- (1) RR-85 is switched on in check() ------------------------------------------------------------------


def test_a_well_formed_waiver_rule_is_accepted_by_check():
    out = check(pairing())
    assert out.accepted and out.check3_ran, [str(r) for r in out.reasons]


def test_check_refuses_a_waivable_tier_whose_rule_names_its_tier_alone_rr85():
    """RR-85 through `check()`: the desk-only rule (its tier's name alone) refuses the pairing, and the reason
    names the rule by its tier."""
    got = rr85(pairing(rules=("low",)))
    assert got, "RR-85 is not judged by check()"
    assert all("waiver rule for tier low" in r.where for r in got), [str(r) for r in got]
    assert not check(pairing(rules=("low",))).accepted


def test_check_refuses_a_rule_whose_justification_is_not_required_rr85():
    p = pairing(
        actions=(
            Action(
                "waive",
                Effect.PROCESS_RECORD,
                Attribution.REQUIRED,
                attachments=(attachment("why", Attribution.OPTIONAL),),
            ),
        )
    )
    (got,) = rr85(p)
    assert "waiver rule for tier low" in got.where and "does not require" in got.found, str(got)


def test_check_refuses_a_rule_whose_justification_does_not_land_rr85():
    p = pairing(
        actions=(
            Action(
                "waive",
                Effect.PROCESS_RECORD,
                Attribution.REQUIRED,
                attachments=(attachment("why", lands=False),),
            ),
        )
    )
    (got,) = rr85(p)
    assert "waiver rule for tier low" in got.where and "does not land" in got.found, str(got)


@pytest.mark.parametrize("part", ["constraint", "record"])
def test_check_refuses_a_rule_that_omits_a_parameter_name_rr85(part):
    p = pairing(rules=(replace(full("low"), **{part: None}),))
    (got,) = rr85(p)
    assert "waiver rule for tier low" in got.where and "no parameter naming" in got.found, str(got)


def test_check_refuses_a_rule_whose_action_is_not_declared_rr85():
    (got,) = rr85(pairing(rules=(full("low", action="pardon"),)))
    assert "`pardon`" in got.found and "waiver rule for tier low" in got.where, str(got)


def test_scat_and_ant_are_accepted_with_rr85_on():
    from ant_entry import pairing as ant
    from scat_tools import pairing as scat

    for p in (scat.PAIRING, ant.PAIRING):
        out = check(p)
        assert out.accepted, [str(r) for r in out.reasons]


# ---- (2) the route is passed to the step -----------------------------------------------------------------


def test_the_tool_s_step_carries_the_pairing_s_waiver_route():
    _, step, _ = stepped(pairing())
    assert isinstance(step.waivers, WaiverRoute)
    assert step.waivers.rules == (full("low"),)


def test_a_pairing_with_no_waiver_rule_gets_a_step_with_no_route():
    """SCAT declares no waivable tier and no waiver rule: its step carries none (`waivers` None), and the tool
    is built and stepped as before."""
    from scat_tools import pairing as scat

    tool = assemble(scat.PAIRING)
    step = tool.step(InMemoryTrialPort(stage="", records={}), {})
    assert step.waivers is None
    p = pairing(tiers=(GATE,), rules=(), actions=())
    _, step, _ = stepped(p)
    assert step.waivers is None


def test_through_the_tool_s_step_a_waiver_of_a_gate_finding_is_refused_and_a_low_one_lands():
    p = pairing()
    _, step, port = stepped(p)
    got = step.land(waive("gate"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
    assert port.trajectory() == () and port.process_records() == ()
    landed = step.land(waive("low"))
    assert isinstance(landed, Landing), landed
    ledger = step.waivers.ledger(port.trajectory(), port.process_records())
    now = tuple(findings_of(p.domain)(port.copy()))
    waived = {
        (r.finding.constraint, r.finding.subject)
        for r in step.waivers.marked(now, ledger, at=AT)
        if r.waived
    }
    assert waived == {(rule_of("low"), "b1")}


def test_through_the_tool_s_step_the_tier_of_a_finding_is_read_through_the_name_map():
    """PC-35's tier part: the domain's rules carry `soft-ish` where the process says `low`. A finding at
    `soft-ish` is waivable through the map, and the gate is still not."""
    p = pairing(tier_map={"low": "soft-ish"})
    assert check(p).accepted, [str(r) for r in check(p).reasons]
    _, step, _ = stepped(p)
    landed = step.land(
        Request("waive", "Kim", SENIOR, {"why": "known"}, {RULE_P: "rule-soft-ish", RECORD_P: "b1"})
    )
    assert isinstance(landed, Landing), landed
    assert step.land(waive("gate")).kind is RefusalKind.NOT_WAIVABLE


# ---- (3) PC-13: a process-record action needs no domain operation ----------------------------------------


def test_a_process_record_action_with_no_operation_lands_its_record():
    """PC-13: an action that only appends process records needs no operation on the domain side; given none,
    its landing lands its justification and its trajectory entry, and the state is unchanged."""
    _, step, port = stepped(pairing(), operations={"put": _put})
    version = port.version()
    landed = step.land(waive("low"))
    assert isinstance(landed, Landing), landed
    assert [(r.name, r.content) for r in port.process_records()] == [("why", "known")]
    assert port.version() == version


def test_a_process_record_action_given_an_operation_still_runs_it():
    """ANT keeps its no-op `waive` operation: given one, the step still runs it."""
    ran = []

    def op(copy, params):
        ran.append(params[RULE_P])

    _, step, _ = stepped(pairing(), operations={"put": _put, "waive": op})
    assert isinstance(step.land(waive("low")), Landing)
    assert ran == [rule_of("low")]


def test_a_writing_action_with_no_operation_is_still_an_error():
    _, step, _ = stepped(pairing(), operations={})
    with pytest.raises(LookupError):
        step.land(Request("put", "Kim", SENIOR, {}, {"record": "b3", "book": {"type": "book"}}))


# ---- (5) the desk goes through the waiver rules -----------------------------------------------------------


def _high_low():
    return pairing(
        tiers=(GATE, waivable("high"), waivable("low")),
        actions=(waive_action("waive-high", "why-high"), waive_action("waive-low", "why-low")),
        rules=(full("high", "waive-high", "why-high"), full("low", "waive-low", "why-low")),
        permissions=(
            PermissionRule(JUNIOR, "waive-high", allow=False, reason="seniors waive high findings"),
        ),
    )


def finding(p: Pairing, tier: str, record: str = "b1"):
    return waiver_finding(Finding("constraint", rule_of(tier), record, tier, "soft"))


def test_the_desk_bypass_is_refused_a_junior_cannot_waive_a_high_finding_through_waive_low():
    """A6's re-check: a junior permitted `waive-low` waived a HIGH-tier finding through the desk. The desk now
    matches the rule to the tier as the step does: refused as not waivable, naming `waive-high`, the same
    refusal as the step's, and nothing appended."""
    p = _high_low()
    tool, step, port = stepped(p)
    ledger = InMemoryLedger()
    by_desk = tool.waiver_desk(ledger, action="waive-low").waive(
        JUNIOR, finding(p, "high"), "mine", "Jo", AT
    )
    assert isinstance(by_desk, Refusal) and by_desk.kind is RefusalKind.NOT_WAIVABLE, by_desk
    assert "waive-high" in by_desk.required
    assert ledger.records() == ()
    by_step = step.land(waive("high", "waive-low", JUNIOR, "why-low"))
    assert (by_step.kind, by_step.found, by_step.where, by_step.required) == (
        by_desk.kind,
        by_desk.found,
        by_desk.where,
        by_desk.required,
    )
    assert port.process_records() == ()


def test_a_desk_built_with_a_route_refuses_the_bypass_too():
    p = _high_low()
    tool = assemble(p)
    route = tool.step(InMemoryTrialPort(stage="", records={}), {"put": _put}).waivers
    desk = WaiverDesk(
        InMemoryLedger(), route.domain_tiers, tool.permissions(), "waive-low", route=route
    )
    assert desk.waive(JUNIOR, finding(p, "high"), "mine", "Jo", AT).kind is RefusalKind.NOT_WAIVABLE
    assert isinstance(desk.waive(JUNIOR, finding(p, "low"), "mine", "Jo", AT), Waiver)


def test_the_tool_s_desk_defaults_to_the_one_waive_action_of_the_rules():
    """A pairing whose rules all name one action gets a desk on that action (the crates' `excuse`, ANT's
    `waive`); with several actions the desk is given its action."""
    p = pairing(actions=(waive_action("excuse", "why"),), rules=(full("low", "excuse"),))
    assert isinstance(
        assemble(p).waiver_desk().waive(SENIOR, finding(p, "low"), "w", "Kim", AT), Waiver
    )


def _outcome(got):
    return got.kind if isinstance(got, Refusal) else "appended"


def _table(p: Pairing, actions, roles=(SENIOR,)):
    table_step, table_desk = {}, {}
    for action, why in actions:
        for role in roles:
            for t in p.tiers.tiers:
                tool, step, _ = stepped(p)
                by_step = step.land(waive(t.name, action, role, why))
                by_desk = tool.waiver_desk(InMemoryLedger(), action=action).waive(
                    role, finding(p, t.name), "known", "Kim", AT
                )
                table_step[action, role, t.name] = _outcome(by_step)
                table_desk[action, role, t.name] = _outcome(by_desk)
                if isinstance(by_step, Refusal) and isinstance(by_desk, Refusal):
                    assert (by_step.found, by_step.where, by_step.required) == (
                        by_desk.found,
                        by_desk.where,
                        by_desk.required,
                    ), (action, role, t.name)
    return table_step, table_desk


def test_desk_and_step_agree_in_a_world_of_three_waivable_tiers_each_with_its_own_action():
    """Three waivable tiers and a gate, three waive actions, each the action of one tier's rule; a junior is
    denied the top one. Every (action, role, tier) gives the same answer on both routes, and an action
    appends only at its own tier."""
    tiers = (GATE, waivable("t-a"), waivable("t-b"), waivable("t-c"))
    acts = [("w-a", "why-a"), ("w-b", "why-b"), ("w-c", "why-c")]
    p = pairing(
        tiers=tiers,
        actions=tuple(waive_action(a, why) for a, why in acts),
        rules=tuple(
            full(t, a, why) for t, (a, why) in zip(("t-a", "t-b", "t-c"), acts, strict=True)
        ),
        permissions=(PermissionRule(JUNIOR, "w-a", allow=False, reason="seniors waive t-a"),),
    )
    assert check(p).accepted, [str(r) for r in check(p).reasons]
    by_step, by_desk = _table(p, acts, roles=(SENIOR, JUNIOR))
    assert by_step == by_desk
    assert len(by_step) == 3 * 2 * 4
    appended = {k for k, v in by_step.items() if v == "appended"}
    assert appended == {
        ("w-a", SENIOR, "t-a"),
        ("w-b", SENIOR, "t-b"),
        ("w-b", JUNIOR, "t-b"),
        ("w-c", SENIOR, "t-c"),
        ("w-c", JUNIOR, "t-c"),
    }
    assert by_step["w-a", JUNIOR, "t-a"] is RefusalKind.NOT_PERMITTED
    assert by_step["w-b", SENIOR, "t-a"] is RefusalKind.NOT_WAIVABLE
    assert by_step["w-a", SENIOR, "gate"] is RefusalKind.NOT_WAIVABLE


def test_desk_and_step_agree_in_a_world_of_two_rules_on_one_action():
    """Two waivable tiers whose rules both name `waive` (two justifications, both required), and a third
    waivable tier whose rule names `pardon`: `waive` appends at its two tiers, `pardon` at its own."""
    tiers = (GATE, waivable("high"), waivable("low"), waivable("odd"))
    p = pairing(
        tiers=tiers,
        actions=(
            waive_action("waive", "why-high", "why-low"),
            waive_action("pardon", "why-odd"),
        ),
        rules=(
            full("high", "waive", "why-high"),
            full("low", "waive", "why-low"),
            full("odd", "pardon", "why-odd"),
        ),
    )
    assert check(p).accepted, [str(r) for r in check(p).reasons]
    table_step, table_desk = {}, {}
    for action, attachments in (
        ("waive", {"why-high": "known", "why-low": "known"}),
        ("pardon", {"why-odd": "known"}),
    ):
        for t in tiers:
            tool, step, _ = stepped(p)
            params = {RULE_P: rule_of(t.name), RECORD_P: "b1"}
            got = step.land(Request(action, "Kim", SENIOR, attachments, params))
            desk = tool.waiver_desk(InMemoryLedger(), action=action)
            table_step[action, t.name] = _outcome(got)
            table_desk[action, t.name] = _outcome(
                desk.waive(SENIOR, finding(p, t.name), "known", "Kim", AT)
            )
    assert table_step == table_desk
    assert {k for k, v in table_step.items() if v == "appended"} == {
        ("waive", "high"),
        ("waive", "low"),
        ("pardon", "odd"),
    }


# ---- the fix round: a second rule at one tier, the desk's unknown tier and unknown action ------------------


def test_a_second_waiver_rule_at_one_tier_is_refused_rr85():
    """The ACE's ruling: PC-29 declares one waiver rule per waivable tier, so a second rule at the same tier
    is refused at assembly (an RR-85 reason, naming the tier), on one action or on two."""
    for second in (full("low"), full("low", "pardon", "why-p")):
        p = pairing(
            actions=(waive_action("waive", "why"), waive_action("pardon", "why-p")),
            rules=(full("low"), second),
        )
        got = [r for r in rr85(p) if "second waiver rule" in r.found]
        assert len(got) == 1, [str(r) for r in check(p).reasons]
        assert "waiver rule for tier low" in got[0].where and "`low`" in got[0].found
        assert not check(p).accepted


def test_two_rules_at_two_tiers_on_one_action_are_still_accepted():
    p = pairing(
        tiers=(GATE, waivable("high"), LOW),
        actions=(waive_action("waive", "why-high", "why-low"),),
        rules=(full("high", "waive", "why-high"), full("low", "waive", "why-low")),
    )
    assert check(p).accepted, [str(r) for r in check(p).reasons]


def test_the_desk_refuses_a_finding_whose_tier_is_no_tier_of_the_pairing_read_through_the_map():
    """A finding carrying the process side's tier name where the domain's is mapped (`low` read as
    `soft-ish`) names no tier the desk reads: refused as not waivable, not raised, and nothing appended. The
    step reads its findings from the judge in the domain's names, and a rule's own tier likewise; the desk
    gives the same kind for a tier it cannot find as for one that is not waivable."""
    p = pairing(tier_map={"low": "soft-ish"})
    ledger = InMemoryLedger()
    got = assemble(p).waiver_desk(ledger).waive(SENIOR, finding(p, "low"), "w", "Kim", AT)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, got
    assert got.found and got.where and got.required and "`low`" in got.found
    assert ledger.records() == ()


def test_the_desk_on_an_undeclared_action_gives_the_step_s_answer_not_admissible():
    """A desk given an action the process does not declare refuses as the step refuses a landing of it:
    not admissible (PC-14), with the step's own refusal."""
    p = pairing()
    tool, step, port = stepped(p)
    by_desk = tool.waiver_desk(InMemoryLedger(), action="pardon").waive(
        SENIOR, finding(p, "low"), "w", "Kim", AT
    )
    by_step = step.land(waive("low", "pardon"))
    assert isinstance(by_desk, Refusal) and by_desk.kind is RefusalKind.NOT_ADMISSIBLE, by_desk
    assert (by_desk.kind, by_desk.found, by_desk.where, by_desk.required) == (
        by_step.kind,
        by_step.found,
        by_step.where,
        by_step.required,
    )
    assert port.process_records() == ()
