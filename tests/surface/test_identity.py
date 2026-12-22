"""R-11 (F-13): identity. Every call carries an identity bound to a role at the surface; a call with no identity,
or claiming another identity, is refused; a machine role attempting a person's act is refused by the base
(PC-21), and the surface neither pre-empts nor softens it; test identities are marked as such in the
trajectory; one identity bound to one role is recorded identically on every path the layer offers (the
library call and the dispatcher the adapters use).

Three identities on each instance: two persons (`ana`, `bo`) and one agent (`bot`).
"""

from __future__ import annotations

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.identity import LOCAL, Binding, Bindings, Claim
from byoo_surface.layer.refusals import BAD_ARGUMENTS, UNBOUND, Refused, SurfaceError
from surface_kit import (
    ANA,
    BO,
    BOT,
    BOT_MARKED,
    ISSUER,
    ROLES,
    bindings_for,
    crate,
    direct_step,
    kind_installed,
    started,
    surface,
)

from byoo.process import RefusalKind
from byoo.step import Step, TrialCopy

KINDS = ("crates", "scat", "ant")


@pytest.mark.parametrize("kind", KINDS)
def test_R11_three_identities_are_each_bound_to_their_own_role(kind):
    s, instance = started(kind)
    for claim, role in zip((ANA, BO, BOT), ROLES[kind], strict=True):
        who = ops.whoami(s.session(claim, instance))
        assert (who.actor, who.role, who.test) == (claim.subject.capitalize(), role, False)
        assert (who.issuer, who.subject) == (claim.issuer, claim.subject)


def _refused_unbound(s, instance, claim):
    before = ops.state(s.session(ANA, instance))
    got = ops.call(
        s, claim, instance, "act.pack", {"mode": "land", "params": {"name": "x", "crate": crate()}}
    )
    assert isinstance(got, SurfaceError) and got.kind == UNBOUND, got
    assert ops.state(s.session(ANA, instance)) == before
    return got


def test_R11_a_call_with_no_identity_is_refused():
    s, instance = started("crates")
    got = _refused_unbound(s, instance, None)
    assert "no identity" in got.found


def test_R11_a_call_claiming_another_identity_is_refused():
    s, instance = started("crates")
    # a person's subject presented through the agent's client
    _refused_unbound(s, instance, Claim(ISSUER, "ana", "bot-client"))
    # a subject the operator never bound, and a bound subject of another issuer
    _refused_unbound(s, instance, Claim(ISSUER, "eve", "eve-client"))
    _refused_unbound(s, instance, Claim("https://elsewhere.example.test", "ana", "ana-client"))
    # a claim bound on another instance only
    elsewhere = ops.call(s, ANA, "crates-other", "surface.whoami", {})
    assert isinstance(elsewhere, SurfaceError) and elsewhere.kind == UNBOUND


def test_R11_a_call_cannot_name_its_own_actor_or_role():
    s, instance = started("crates")
    for extra in ({"actor": "Bo"}, {"role": "keeper"}):
        got = ops.call(
            s,
            BOT,
            instance,
            "act.pack",
            {"mode": "land", "params": {"name": "x", "crate": crate()}, **extra},
        )
        assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS
    assert [e.actor for e in ops.trajectory(s.session(ANA, instance)).entries] == ["Ana"]


def test_R11_a_marked_claim_binds_only_a_test_identity():
    s, instance = started("crates")
    _refused_unbound(s, instance, BOT_MARKED)


def test_R11_test_identities_are_marked_in_the_trajectory():
    s, instance = started("crates", test=True)
    who = ops.whoami(s.session(BOT_MARKED, instance))
    assert who.test and who.actor == "synthetic:Bot"
    tried = ops.act(
        s.session(BOT_MARKED, instance), "load_all", "trial", None, {}, {"crates": {"c4": crate()}}
    )
    landed = ops.act(
        s.session(BOT_MARKED, instance), "pack", "land", None, {}, {"name": "c3", "crate": crate()}
    )
    assert isinstance(tried, ops.Tried) and isinstance(landed, ops.Landed)
    entries = ops.trajectory(s.session(ANA, instance)).entries
    assert [e.actor for e in entries] == ["Ana", "synthetic:Bot"]
    assert ops.outstanding(s.session(ANA, instance)).trials[0].actor == "synthetic:Bot"


@pytest.mark.parametrize(
    "kind, action, attachments, params, expected",
    [
        (
            "scat",
            "set_status",
            {"signature": "a machine signs"},
            {"record": "concerns/c1.md", "to": "draft"},
            RefusalKind.MACHINE_DECIDES_PERSON,
        ),
        (
            "ant",
            "waive",
            {"justification": {"rule": "r", "record": "x", "words": "fine"}},
            {},
            RefusalKind.NOT_PERMITTED,
        ),
        ("crates", "load_all", {"stamp": "Bot"}, {"crates": {"c4": crate()}}, None),
    ],
)
def test_R11_a_machine_role_attempting_a_person_s_act_is_refused_by_the_base_unsoftened(
    kind, action, attachments, params, expected, monkeypatch
):
    s, instance = started(kind)
    calls = []
    land = Step.land

    def counted(step, request, trial=None):
        calls.append(request)
        return land(step, request, trial)

    monkeypatch.setattr(Step, "land", counted)
    if (
        expected is None
    ):  # a trial-by-default action: the agent trials, and its own second act is refused
        tried = ops.act(s.session(BOT, instance), action, "trial", None, {}, params)
        got = ops.act(s.session(BOT, instance), action, "land", tried.handle, attachments, None)
        expected = RefusalKind.PLAN_WITHOUT_PERSON
    else:
        got = ops.act(s.session(BOT, instance), action, "land", None, attachments, params)
    assert isinstance(got, Refused) and got.refusal.kind is expected
    assert calls and calls[-1].role == ROLES[kind][2]  # the base made the refusal: the step ran
    st = ops.state(s.session(ANA, instance))
    request = calls[-1]
    trial = None
    if expected is RefusalKind.PLAN_WITHOUT_PERSON:
        trial = tried.trial
    monkeypatch.setattr(Step, "land", land)
    direct = direct_step(
        s.registry.lookup(kind).installed, TrialCopy(st.stage, dict(st.records)), st.version
    ).land(request, trial)
    assert got.refusal == direct


def test_R11_one_identity_in_one_role_is_recorded_identically_on_every_path():
    library, a = started("crates", "crates-lib")
    dispatched, b = started("crates", "crates-call")
    params = {"name": "c3", "crate": crate()}
    one = ops.act(library.session(BO, a), "pack", "land", None, {}, params)
    two = ops.call(dispatched, BO, b, "act.pack", {"mode": "land", "params": params})
    assert one.landing == two.landing
    ea = ops.trajectory(library.session(ANA, a)).entries[-1]
    eb = ops.trajectory(dispatched.session(ANA, b)).entries[-1]
    assert ea == eb and (ea.actor, ea.role) == ("Bo", "keeper")


def test_R11_the_local_form_binds_an_actor_given_by_flag_through_the_same_binding():
    inst = kind_installed("crates")
    local = Binding("crates-1", LOCAL, "ana", actor="Ana", role="keeper")
    s = surface(inst, bindings=[local])
    got = ops.start(s.session(Claim(LOCAL, "ana"), "crates-1"), "crates", "first", "two")
    assert got.entry.actor == "Ana" and got.entry.role == "keeper"
    other = ops.call(s, Claim(LOCAL, "bo"), "crates-1", "surface.whoami", {})
    assert isinstance(other, SurfaceError) and other.kind == UNBOUND


def test_R11_a_binding_lists_each_identity_once():
    entry = bindings_for("crates", "i")[0]
    with pytest.raises(ValueError):
        Bindings([entry, entry])
