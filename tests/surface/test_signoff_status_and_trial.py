"""WP8-CI1-V: a person's sign-off lands a status change, and lands a trial-by-default action on its trial.

`surface.signoff` lands a declared action once over a batch, through the base's step. A status change names
the one record it moves in `params.record` and where it moves it in `params.to` (the base's step, its
module docstring); an action whose default is a trial lands only on a person's act on a trial of it (PC-30).
So a person signs off:

1. SCAT's `set_status` (heavy), with its signature: one record, the status given;
2. the agentic `accept`, as the chief engineer with the acceptance, the agentic entry paired here with a
   synthetic domain written for this test (no installed pairing carries it);
3. ANT's `ingest` (light): the ethnographer lands the scribe's trial of it, with the confirmation.

The same act by a machine role is the base's refusal, unsoftened, named as the user guide's table of refusals
names it (`docs/guide/user.md`): `machine-decides-person` for the two status changes, `plan-without-person`
for the ingest. A sign-off over a list of records (`params.records`) is unchanged.
"""

from __future__ import annotations

import json

from agentic_entry import process as ag
from byoo_surface.layer import flags
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import Binding
from byoo_surface.layer.refusals import Refused
from entries_kit import EntryBundle
from sets_kit import held
from sets_kit import started as sets_started
from surface_kit import ANA, BOT, started, surface
from test_mcp_paths import DESK, INGEST

from byoo.assembly import Pairing
from byoo.assembly.domain import Constraint, DomainDeclaration, FieldDecl, TypeDecl
from byoo.assembly.pair import PairDeclaration
from byoo.step import TrialCopy, WholeJudge

SIGNOFF = "surface.signoff"
STUB = "concerns/c1.md"
"""The concern of the scat seed (`entries_kit.scat_seed`) at status `stub`, which the coder may set to draft."""

MACHINE_DECIDES_PERSON = "machine-decides-person"
PLAN_WITHOUT_PERSON = "plan-without-person"
"""The refusal kinds as the user guide's table names them (`docs/guide/user.md`)."""


def _kind(got) -> str:
    assert isinstance(got, Refused), got
    return str(got.refusal.kind)


def _signature(s, instance, name: str):
    """The one attestation called `name` the instance holds, and the action and parameters it is over."""
    (record,) = [r for r in held(s, instance)[2] if r.name == name]
    action, _, params = record.over.partition(" ")
    return record, action, json.loads(params)


# ---- heavy: SCAT's set_status ------------------------------------------------------------------------


def _set_status(who, signature: str):
    s, instance = started("scat")
    got = ops.call(
        s,
        who,
        instance,
        SIGNOFF,
        {
            "action": "set_status",
            "attachments": {"signature": signature},
            "batch": [STUB],
            "params": {"to": "draft"},
        },
    )
    return s, instance, got


def test_a_person_s_sign_off_of_set_status_lands_the_status_change():
    s, instance, got = _set_status(ANA, "Ana signs")
    assert isinstance(got, flags.Signed), got
    assert got.batch == (STUB,)
    _, copy, _, trajectory = held(s, instance)
    assert copy.records[STUB]["status"] == "draft"
    assert (trajectory[-1].action, trajectory[-1].actor, trajectory[-1].role) == (
        "set_status",
        "Ana",
        "coder",
    )
    signature, action, params = _signature(s, instance, "signature")
    assert signature.attests and signature.actor == "Ana"
    assert action == "set_status" and params == {"record": STUB, "to": "draft"}


def test_a_machine_role_s_sign_off_of_set_status_is_the_base_s_refusal():
    s, instance, got = _set_status(BOT, "Bot signs")
    assert _kind(got) == MACHINE_DECIDES_PERSON
    assert held(s, instance)[1].records[STUB]["status"] == "stub"


# ---- agentic: accept, on a synthetic domain -------------------------------------------------------------

AGENTIC = "agentic-signoff"
BRIEF = "brief"


def _agentic_installed():
    process = ag.ontology(written=(BRIEF,))
    domain = DomainDeclaration(
        types=(
            TypeDecl(
                BRIEF, identity="by its name", fields=(FieldDecl("text"), FieldDecl("status"))
            ),
        ),
        constraints=(
            Constraint("brief-text", "field-presence", "gap", "soft", (BRIEF,), ((BRIEF, "text"),)),
        ),
    )

    def accept(copy, params):
        copy.records[params["record"]]["status"] = params["to"]

    def change(copy, params):
        return None

    operations = {name: change for name in ag.CHANGING}
    writing = frozenset({*ag.CHANGING, "approve", "waive"})
    operations |= {"approve": change, "waive": change, "accept": accept}
    pair = PairDeclaration(state_fields=((BRIEF, "status"),), operations=writing)
    seed = {
        "b1": {"type": BRIEF, "text": "t", "status": ag.DRAFT},
        "b2": {"type": BRIEF, "text": "u", "status": ag.DRAFT},
    }
    bundle = EntryBundle(
        name=AGENTIC,
        pairing=Pairing(process, domain, ag.TIERS, pair),
        operations=operations,
        judge=WholeJudge(lambda copy: ()),
        versions={"process": ag.NAME},
        seeds={"one": lambda: TrialCopy("", json.loads(json.dumps(seed)))},
    )
    got = installed_of(bundle)
    assert type(got).__name__ == "Installed", got
    return got


def _agentic(who, instance="agentic-1"):
    bindings = [
        Binding(
            instance,
            claim.issuer,
            claim.subject,
            actor=claim.subject.capitalize(),
            role=role,
            clients=frozenset({claim.client}),
        )
        for claim, role in ((ANA, ag.CHIEF_ENGINEER), (BOT, ag.ACE))
    ]
    s = surface(_agentic_installed(), bindings=bindings)
    started_ = ops.start(s.session(ANA, instance), AGENTIC, "the first state", "one")
    assert type(started_).__name__ == "Admitted", started_
    got = ops.call(
        s,
        who,
        instance,
        SIGNOFF,
        {
            "action": "accept",
            "attachments": {ag.ACCEPTANCE: "accepted"},
            "batch": ["b1"],
            "params": {"to": ag.ACCEPTED},
        },
    )
    return s, instance, got


def test_the_chief_engineer_s_sign_off_of_accept_lands_the_acceptance():
    s, instance, got = _agentic(ANA)
    assert isinstance(got, flags.Signed), got
    assert got.batch == ("b1",)
    records = held(s, instance)[1].records
    assert records["b1"]["status"] == ag.ACCEPTED and records["b2"]["status"] == ag.DRAFT
    acceptance, action, params = _signature(s, instance, ag.ACCEPTANCE)
    assert acceptance.attests and acceptance.actor == "Ana"
    assert action == "accept" and params == {"record": "b1", "to": ag.ACCEPTED}


def test_a_machine_role_s_sign_off_of_accept_is_the_base_s_refusal():
    s, instance, got = _agentic(BOT)
    assert _kind(got) == MACHINE_DECIDES_PERSON
    assert held(s, instance)[1].records["b1"]["status"] == ag.DRAFT


# ---- light: ANT's ingest, on the scribe's trial ---------------------------------------------------------


def _scribe_s_trial():
    s, instance = started("ant")
    tried = ops.call(s, BOT, instance, "act.ingest", {"mode": "trial", "params": INGEST})
    assert isinstance(tried, ops.Tried), tried
    return s, instance, tried.handle


def _ingest_signoff(s, instance, who, handle):
    return ops.call(
        s,
        who,
        instance,
        SIGNOFF,
        {"action": "ingest", "attachments": {"confirmation": "yes"}, "trial": handle},
    )


def test_the_ethnographer_s_sign_off_lands_the_scribe_s_trial_of_ingest():
    s, instance, handle = _scribe_s_trial()
    assert DESK not in held(s, instance)[1].records
    got = _ingest_signoff(s, instance, ANA, handle)
    assert isinstance(got, flags.Signed), got
    assert got.batch == (DESK,)
    _, copy, _, trajectory = held(s, instance)
    assert DESK in copy.records
    assert (trajectory[-1].action, trajectory[-1].actor) == ("ingest", "Ana")
    confirmation, action, params = _signature(s, instance, "confirmation")
    assert confirmation.actor == "Ana" and action == "ingest" and params == INGEST


def test_a_machine_role_s_sign_off_of_its_own_trial_of_ingest_is_the_base_s_refusal():
    s, instance, handle = _scribe_s_trial()
    before = held(s, instance)
    got = _ingest_signoff(s, instance, BOT, handle)
    assert _kind(got) == PLAN_WITHOUT_PERSON
    assert held(s, instance) == before


def test_a_sign_off_of_a_trial_over_another_batch_is_refused_before_its_attachments_are_judged():
    """PC-30 comes before the declaration (MX-5): the second act on a trial of another request is refused
    as that, not for the confirmation it lacks."""
    s, instance, handle = _scribe_s_trial()
    before = held(s, instance)
    got = ops.call(
        s, ANA, instance, SIGNOFF, {"action": "ingest", "trial": handle, "batch": ["another"]}
    )
    assert _kind(got) == PLAN_WITHOUT_PERSON
    assert held(s, instance) == before


def test_a_sign_off_of_ingest_with_no_trial_is_the_base_s_refusal_even_for_a_person():
    s, instance = started("ant")
    got = ops.call(
        s,
        ANA,
        instance,
        SIGNOFF,
        {"action": "ingest", "attachments": {"confirmation": "yes"}, "batch": [DESK]},
    )
    assert _kind(got) == PLAN_WITHOUT_PERSON


# ---- the record-list sign-off, unchanged ----------------------------------------------------------------


def test_a_record_list_sign_off_is_unchanged():
    s, instance = sets_started()
    got = ops.call(
        s, ANA, instance, SIGNOFF, {"action": "endorse", "attachments": {"sign": "Ana signs"}}
    )
    assert isinstance(got, flags.Signed), got
    assert got.batch == ("q1", "q2")
    (signature,) = [r for r in held(s, instance)[2] if r.name == "sign"]
    assert signature.over == 'endorse {"records": ["q1", "q2"]}'
    assert (signature.actor, signature.role, signature.attests) == ("Ana", "keeper", True)
