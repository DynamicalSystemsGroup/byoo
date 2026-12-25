"""The pairing `agentic-glossary`, installed by name, enforces its deciders (PC-12) through the surface.

The agentic process declares one transition, `accept`, from `draft` to `accepted`, decided by the chief
engineer, a person. Where a pairing declares enforcement, the base refuses a move signed by another role and the
trajectory records the decider as `enforced`; where it declares none, the decider is recorded as `claimed` only
(PC-12, MX-9). A person's sign-off that the base never checked would leave the human checkpoint to the agent's
good faith, so this pairing declares enforcement.

Everything is driven as a user drives it, through the surface's own layer (`Registry.load` by the installed
name, the operator's bindings, `start`, `act`, `signoff` and the trajectory read), on the seed `lanterns`:

- the chief engineer's sign-off of `accept` lands, recorded `enforced`;
- an agent in either machine role still lands the writing actions the process lets any role take (`add_entry`,
  `revise_entry`, `retire_entry`); they are not transitions, so they carry no decider (PC-12 declares deciders
  for transitions only, and MX-9 records one only where there is one);
- the ACE lands `approve`, and `waive` of the seed's `GLO-GAP` warning; neither is a transition, so neither
  carries a decider. The PM is refused both with the guide's kind `not-permitted` ("your role may not do this"),
  by the process's own permission rules, and nothing is written;
- an agent trying the chief engineer's move, carrying the person's acceptance, is refused with the guide's kind
  `decider-not-allowed` ("the move belongs to another role"), and nothing is written.
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from agentic_entry import process as agentic
from byoo_surface.layer import flags, operations
from byoo_surface.layer.identity import Binding, Bindings, Claim
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.refusals import Refused
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface

NAME = "agentic-glossary"
SEED = "lanterns"
INSTANCE = "glossary-1"
FACE = "canonical-definition"
ISSUER = "https://issuer.example.test"

ENFORCED = "enforced"
"""The decider of a transition the pairing enforces, as the trajectory records it (PC-12, MX-9)."""
NO_DECIDER = None
"""What the trajectory records for an action that is not a transition: it has no decider (PC-12, MX-9)."""
DECIDER_NOT_ALLOWED = "decider-not-allowed"
"""The guide's kind for a move that belongs to another role (`docs/guide/user.md`, its refusal table)."""
NOT_PERMITTED = "not-permitted"
"""The guide's kind for an act the actor's role may not do (`docs/guide/user.md`, its refusal table)."""
DENIED = {(r.role, r.action): r for r in agentic.PERMISSIONS if not r.allow}
"""The acts the process's own permission rules deny, by role and action (its declared `PERMISSIONS`)."""
GAP_RULE = "GLO-GAP"
"""A glossary warning the seed holds, which the process's `gap` tier lets the ACE waive."""

CHIEF = Claim(ISSUER, "chief", "chief-client")
ACE = Claim(ISSUER, "ace-bot", "ace-client")
PM = Claim(ISSUER, "pm-bot", "pm-client")
AGENTS = {agentic.ACE: ACE, agentic.PM: PM}

CARRIED = {
    agentic.JUSTIFICATION: "the entry is needed",
    agentic.LOG_ENTRY: "written from the source",
}
ACCEPTANCE = {agentic.ACCEPTANCE: "I accept this definition"}
ACCEPTING = {"to": agentic.ACCEPTED, "by": "Chief", "at": "2026-12-24"}


def _clock() -> datetime:
    return datetime(2026, 12, 24, 12, 0, 0, tzinfo=UTC)


def _binding(claim: Claim, role: str) -> Binding:
    return Binding(
        INSTANCE,
        claim.issuer,
        claim.subject,
        actor=claim.subject.capitalize(),
        role=role,
        clients=frozenset({claim.client}),
    )


@pytest.fixture
def surface() -> Surface:
    """The pairing installed by name, one person and two agents bound in the process's roles, the seed started."""
    bindings = Bindings(
        [
            _binding(CHIEF, agentic.CHIEF_ENGINEER),
            _binding(ACE, agentic.ACE),
            _binding(PM, agentic.PM),
        ]
    )
    s = Surface(Registry.load([NAME]), MemoryStore(), bindings, clock=_clock)
    got = operations.start(s.session(CHIEF, INSTANCE), NAME, "the first state", SEED)
    assert type(got).__name__ == "Admitted", got
    return s


def _draft_face(surface: Surface) -> str:
    view = surface.session(CHIEF, INSTANCE).view()
    records = view.copy().records
    return next(
        n for n, r in sorted(records.items()) if r["type"] == FACE and r["status"] == agentic.DRAFT
    )


def _last_entry(surface: Surface, claim: Claim):
    return operations.trajectory(surface.session(claim, INSTANCE)).entries[-1]


def test_the_chief_engineer_s_sign_off_of_accept_records_the_decider_as_enforced(surface):
    face = _draft_face(surface)
    got = flags.signoff(surface.session(CHIEF, INSTANCE), "accept", ACCEPTANCE, [face], ACCEPTING)
    assert isinstance(got, flags.Signed), got
    assert got.landed.landing.entry.decider == ENFORCED
    entry = _last_entry(surface, CHIEF)
    assert (entry.action, entry.role, entry.decider) == (
        "accept",
        agentic.CHIEF_ENGINEER,
        ENFORCED,
    )


@pytest.mark.parametrize("role", sorted(AGENTS))
def test_an_agent_still_lands_its_own_writing_acts_which_carry_no_decider(surface, role):
    claim = AGENTS[role]
    session = surface.session(claim, INSTANCE)
    name = f"term-by-{role}"
    acts = (
        ("add_entry", {"record": name, "type": "term", "fields": {"name": "lantern"}}),
        ("revise_entry", {"record": name, "fields": {"name": "lanterns"}}),
        ("retire_entry", {"record": name}),
    )
    for action, params in acts:
        got = operations.act(session, action, operations.LAND, None, CARRIED, params)
        assert isinstance(got, operations.Landed), (action, got)
        entry = _last_entry(surface, claim)
        assert (entry.action, entry.role, entry.decider) == (action, role, NO_DECIDER)


@pytest.mark.parametrize("role", sorted(AGENTS))
def test_an_agent_trying_the_chief_engineer_s_move_is_refused_as_a_decider_not_allowed(
    surface, role
):
    claim = AGENTS[role]
    face = _draft_face(surface)
    before = operations.trajectory(surface.session(CHIEF, INSTANCE))
    got = flags.signoff(surface.session(claim, INSTANCE), "accept", ACCEPTANCE, [face], ACCEPTING)
    assert isinstance(got, Refused), got
    assert str(got.refusal.kind.value) == DECIDER_NOT_ALLOWED, got.refusal
    assert agentic.CHIEF_ENGINEER in got.refusal.required, got.refusal
    after = operations.trajectory(surface.session(CHIEF, INSTANCE))
    assert after.version == before.version
    assert _draft_face(surface) == face


def _gap(surface: Surface):
    findings = operations.findings(surface.session(CHIEF, INSTANCE)).findings
    return next(r.finding for r in findings if r.finding.id == GAP_RULE and not r.waived)


def _ruled(surface: Surface) -> dict[str, dict]:
    """The process's two acts under the mandate, each with the parameters of a landing on the seed."""
    gap = _gap(surface)
    return {
        "approve": {},
        "waive": {agentic.RULE_PARAM: gap.id, agentic.RECORD_PARAM: gap.record},
    }


def test_the_ace_lands_approve_and_waive_which_carry_no_decider(surface):
    session = surface.session(ACE, INSTANCE)
    ruled = _ruled(surface)
    gap = _gap(surface)
    for action, params in ruled.items():
        assert (agentic.ACE, action) not in DENIED
        got = operations.act(session, action, operations.LAND, None, CARRIED, params)
        assert isinstance(got, operations.Landed), (action, got)
        entry = _last_entry(surface, ACE)
        assert (entry.action, entry.role, entry.decider) == (action, agentic.ACE, NO_DECIDER)
    findings = operations.findings(surface.session(CHIEF, INSTANCE)).findings
    assert [r.waived for r in findings if r.finding == gap] == [True]


@pytest.mark.parametrize("action", sorted(a for r, a in DENIED if r == agentic.PM))
def test_the_pm_is_refused_approve_and_waive_by_the_process_s_permission_rules(surface, action):
    params = _ruled(surface)[action]
    before = operations.trajectory(surface.session(CHIEF, INSTANCE))
    session = surface.session(PM, INSTANCE)
    got = operations.act(session, action, operations.LAND, None, CARRIED, params)
    assert isinstance(got, Refused), got
    assert str(got.refusal.kind.value) == NOT_PERMITTED, got.refusal
    after = operations.trajectory(surface.session(CHIEF, INSTANCE))
    assert after.version == before.version
    assert len(after.entries) == len(before.entries)
