"""R-9 (F-4): refusals whole. For each refusal kind the base can return, the layer passes the base's own object,
equal to what the base's step returns when called directly on the same state, and the encoder writes its kind,
found, where and required (and cause, detail, findings) unchanged. No refusal becomes a bare error or a pass.

One case per kind: the ten PC-25 kinds, `not-in-state-space`, `state-changed`, and a sample of assembly reasons.
Two of the ten never reach the layer through the step: `not-waivable` is issued only by the base's waiver desk,
which appends to X_P outside the step and is not used by the surface (R-3), and `actor-missing` cannot arise
because the binding always supplies the actor. For those two, the base's own object is shown to pass the
encoder whole. The surface's own errors keep to their namespace.
"""

from __future__ import annotations

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import (
    RAISED,
    Refused,
    SurfaceError,
    data,
    encode,
    refusal_fields,
    rejection_fields,
)
from surface_kit import ANA, BO, BOT, crate, crates_installed, direct_step, started

from byoo.assembly import check
from byoo.process import Refusal, RefusalKind
from byoo.step import Request, StateSpaceRefusal, StepRefusalKind, TrialCopy
from byoo.tiers import Finding as WaivableFinding
from byoo.tiers import InMemoryLedger

FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"


def _copy(s, instance) -> tuple[TrialCopy, str]:
    st = ops.state(s.session(ANA, instance))
    return TrialCopy(st.stage, dict(st.records)), st.version


def _seeded(kind, seed):
    """A started instance of `kind` from `seed` (the crates' other seeds)."""
    from surface_kit import bindings_for, kind_installed, surface

    inst = kind_installed(kind)
    s = surface(inst, bindings=bindings_for(kind, f"{kind}-2"))
    ops.start(s.session(ANA, f"{kind}-2"), kind, "first", seed)
    return s, f"{kind}-2"


def assert_whole(s, instance, got, who, action, attachments, params, kind):
    """`got` is the base's refusal of the request, as the base's step returns it called directly."""
    copy, version = _copy(s, instance)
    request = s.session(who, instance).request(action, attachments, params)
    installed = s.registry.lookup(kind).installed
    direct = direct_step(installed, copy, version).land(request)
    assert isinstance(got, Refused), got
    assert got.refusal == direct
    assert got.refusal.kind == kind_of(direct)
    encoded = encode(got)
    assert encoded["outcome"] == "refused"
    assert_fields(encoded, direct)
    return got.refusal


def assert_fields(encoded, refusal):
    """The encoded refusal against the base's object, field by field, named here."""
    assert encoded["kind"] == refusal.kind.value
    assert encoded["found"] == refusal.found
    assert encoded["where"] == refusal.where
    assert encoded["required"] == refusal.required
    assert encoded["cause"] == refusal.cause
    assert encoded["detail"] == data(refusal.detail)


def kind_of(r: Refusal):
    return r.kind


CASES = {
    # kind: (pairing, seed or None, identity, action, attachments, params)
    RefusalKind.NOT_ADMISSIBLE: (
        "scat",
        None,
        ANA,
        "record_edge",
        {},
        {"record": "narratives/n2.md", "node": "c1"},
    ),
    RefusalKind.NOT_PERMITTED: ("ant", None, BOT, "remove_record", {}, {"name": FOB}),
    RefusalKind.GUARD_FAILED: (
        "crates",
        "shut",
        ANA,
        "seal",
        {},
        {"record": "c0", "to": "shipped"},
    ),
    RefusalKind.DECIDER_NOT_ALLOWED: (
        "crates",
        "shut",
        BOT,
        "seal",
        {},
        {"record": "c1", "to": "shipped"},
    ),
    RefusalKind.UNDECLARED_MOVE: (
        "crates",
        None,
        ANA,
        "seal",
        {},
        {"record": "c1", "to": "shipped"},
    ),
    RefusalKind.MACHINE_DECIDES_PERSON: (
        "scat",
        None,
        BOT,
        "set_status",
        {"signature": "a machine signs"},
        {"record": "concerns/c1.md", "to": "draft"},
    ),
    RefusalKind.PLAN_WITHOUT_PERSON: (
        "crates",
        None,
        ANA,
        "load_all",
        {"stamp": "Ana"},
        {"crates": {"c7": crate()}},
    ),
    RefusalKind.DECLARATION_UNMET: ("ant", None, ANA, "waive", {}, {"record": FOB}),
}


@pytest.mark.parametrize("kind", list(CASES), ids=[k.value for k in CASES])
def test_R9_each_process_refusal_kind_reaches_the_caller_whole(kind):
    pairing, seed, who, action, attachments, params = CASES[kind]
    s, instance = started(pairing) if seed is None else _seeded(pairing, seed)
    before = ops.state(s.session(ANA, instance))
    got = ops.act(s.session(who, instance), action, "land", None, attachments, params)
    refusal = assert_whole(s, instance, got, who, action, attachments, params, pairing)
    assert refusal.kind is kind
    assert ops.state(s.session(ANA, instance)) == before  # nothing written


def test_R9_the_same_refusals_pass_the_dispatcher_whole():
    for kind, (pairing, seed, who, action, attachments, params) in CASES.items():
        s, instance = started(pairing) if seed is None else _seeded(pairing, seed)
        got = ops.call(
            s, who, instance, f"act.{action}", {"mode": "land", "params": params, **attachments}
        )
        assert isinstance(got, Refused) and got.refusal.kind is kind, (kind, got)


def test_R9_not_in_state_space_carries_its_findings_whole():
    s, instance = started("crates")
    params = {"name": "c8", "crate": crate(weight=None)}
    got = ops.act(s.session(ANA, instance), "pack", "land", None, {}, params)
    refusal = assert_whole(s, instance, got, ANA, "pack", {}, params, "crates")
    assert isinstance(refusal, StateSpaceRefusal) and refusal.findings
    encoded = encode(got)
    assert [f["id"] for f in encoded["findings"]] == [f.id for f in refusal.findings]
    assert encoded["present"] == []


def test_R9_state_changed_is_the_step_s_own_and_the_second_writer_can_trial_again():
    s, instance = started("crates")
    tried = ops.act(
        s.session(ANA, instance), "pack", "trial", None, {}, {"name": "c5", "crate": crate()}
    )
    ops.act(s.session(BO, instance), "pack", "land", None, {}, {"name": "c6", "crate": crate()})
    before = ops.state(s.session(ANA, instance))
    got = ops.act(s.session(ANA, instance), "pack", "land", tried.handle, {}, None)
    copy, version = _copy(s, instance)
    direct = direct_step(s.registry.lookup("crates").installed, copy, version).land(
        s.session(ANA, instance).request("pack", {}, tried.trial.params), tried.trial
    )
    assert isinstance(got, Refused) and got.refusal == direct
    assert got.refusal.kind is StepRefusalKind.STATE_CHANGED
    assert encode(got)["kind"] == "state-changed"
    assert [a.actor for a in got.since] == ["Bo"]  # what changed, beside the refusal
    assert ops.state(s.session(ANA, instance)) == before
    again = ops.act(
        s.session(ANA, instance), "pack", "trial", None, {}, {"name": "c5", "crate": crate()}
    )
    landed = ops.act(s.session(ANA, instance), "pack", "land", again.handle, {}, None)
    assert isinstance(landed, ops.Landed)


def test_R9_not_waivable_the_desk_s_own_object_passes_the_encoder_whole():
    inst = crates_installed()
    from byoo.assembly import ConcreteTool

    desk = ConcreteTool(inst.pairing).waiver_desk(InMemoryLedger())
    refusal = desk.waive(
        "keeper",
        WaivableFinding("crate-weight", "c9", "stop"),
        "fine",
        "Ana",
        "2026-12-21T12:00:00+00:00",
    )
    assert isinstance(refusal, Refusal) and refusal.kind is RefusalKind.NOT_WAIVABLE
    assert encode(refusal) == {"outcome": "refused", **refusal_fields(refusal)}
    assert_fields(encode(refusal), refusal)
    assert encode(Refused(refusal))["kind"] == "not-waivable"


def test_R9_actor_missing_the_base_s_own_object_passes_the_encoder_whole():
    s, instance = started("ant")
    copy, version = _copy(s, instance)
    direct = direct_step(s.registry.lookup("ant").installed, copy, version).land(
        Request("edit_record", None, "scribe", {}, {"name": FOB, "fields": {}})
    )
    assert direct.kind is RefusalKind.ACTOR_MISSING
    assert encode(Refused(direct))["kind"] == "actor-missing"
    assert_fields(encode(direct), direct)


def test_R9_a_sample_of_assembly_reasons_is_encoded_field_for_field():
    import dataclasses

    from surface_kit import CRATES_PAIRING

    from byoo.assembly.domain import TypeDecl

    broken = dataclasses.replace(
        CRATES_PAIRING,
        domain=dataclasses.replace(CRATES_PAIRING.domain, types=(TypeDecl("crate"),)),
    )
    outcome = check(broken)
    assert outcome.reasons
    for r in outcome.reasons:
        assert {k: encode(r)[k] for k in ("id", "found", "where", "required")} == rejection_fields(
            r
        )
    assert encode(outcome)["reasons"] == [rejection_fields(r) for r in outcome.reasons]
    for r, e in zip(outcome.reasons, encode(outcome)["reasons"], strict=True):
        assert (e["id"], e["found"], e["where"], e["required"]) == (
            r.id,
            r.found,
            r.where,
            r.required,
        )
    assert encode(outcome)["note"] == outcome.note


def test_R9_no_refusal_becomes_a_bare_error_or_a_pass():
    for kind, (pairing, seed, who, action, attachments, params) in CASES.items():
        s, instance = started(pairing) if seed is None else _seeded(pairing, seed)
        got = ops.act(s.session(who, instance), action, "land", None, attachments, params)
        assert not isinstance(got, ops.Landed | SurfaceError), kind
        assert encode(got)["outcome"] == "refused"


def test_R9_an_exception_of_the_pairing_s_code_is_reported_as_the_surface_s_own_error():
    s, instance = started("crates")
    before = ops.state(s.session(ANA, instance))
    got = ops.call(s, ANA, instance, "act.unpack", {"mode": "land", "params": {"record": "absent"}})
    assert isinstance(got, SurfaceError) and got.kind == RAISED and "KeyError" in got.found
    assert ops.state(s.session(ANA, instance)) == before


def test_R9_the_surface_s_own_errors_keep_to_their_namespace():
    s, instance = started("crates")
    for got in (
        ops.call(s, None, instance, "surface.state", {}),
        ops.call(s, ANA, "never", "surface.state", {}),
        ops.call(s, ANA, instance, "act.pack", {"mode": "land", "trial": "no-such-handle"}),
        ops.call(s, ANA, instance, "act.pack", {"mode": "sideways"}),
    ):
        assert isinstance(got, SurfaceError) and got.kind.startswith("surface:")
        assert got.found and got.where and got.required
        assert encode(got)["outcome"] == "error"
