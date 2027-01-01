"""The cases ``cases.md`` calls handled, through the base with the file authority, each naming its clauses."""

import json
from types import SimpleNamespace

import pytest
from functional.base import Pos, canonical
from rig import Rig, desk, kinds, permissible

OIDC = "https://id.example.org"
CREW, WARDENS = "team:acme/crew", "team:acme/wardens"


def claims(iss: str, sub: str, *names: str) -> dict:
    return {"iss": iss, "sub": sub, "claims": list(names)}


def test_oidc_a_mapped_group_grants_its_role_and_only_that_role(authority):
    """4.3 OIDC: C-B4.1 verified, C-B4.5 the mapped role, C-B4.7 an unnamed claim ignored."""
    rig = Rig(authority({"t-ann": claims(OIDC, "u1", CREW, "staff:payroll")}))
    taken = rig.call("t-ann", "take")
    assert permissible(taken)
    assert taken["identify.actor"].subject == f"{OIDC}#u1"
    assert taken["role assignment.roles"] == {"worker"}
    assert kinds(rig.call("t-ann", "close", "c2")) == ("not permissible to the role",)


def test_oidc_unknown_and_unreachable_are_refused_with_different_types(authority, tmp_path):
    """4.3 OIDC: C-B4.1 and C-B4.2, not verified against cannot be determined; C-B5.2 both end the call."""
    rig = Rig(authority({"t-ann": claims(OIDC, "u1", CREW)}))
    assert kinds(rig.call("t-bad", "take")) == ("credential not verified",)
    (tmp_path / "claims.json").unlink()
    assert kinds(rig.call("t-ann", "take")) == ("authority unreachable",)
    assert rig.held.sigma["c1"] == Pos("open")


def test_oidc_another_provider_changes_the_mapping_alone(authority):
    """4.3 OIDC: C-B4.8, another provider's claim names need only the game's mapping revised."""
    other = authority({"t-ann": claims("https://sso.example.net", "x9", "grp-crew")})
    rig = Rig(other, desk(mu={"grp-crew": {"worker"}}))
    assert permissible(rig.call("t-ann", "take"))


def test_several_identities_one_subject_two_issuers_are_two_actors(authority):
    """4.8, and C-B4.3's test form: two actors; a move identity spent by one is no repeat for the other (C-B5.26)."""
    rig = Rig(
        authority({"t-a": claims(OIDC, "u1", CREW), "t-b": claims("https://b.example", "u1", CREW)})
    )
    first = rig.call("t-a", "take", identity="m1")
    other = rig.call("t-b", "take", identity="m1")
    assert first["identify.actor"] != other["identify.actor"]
    assert permissible(first) and not getattr(other["decide.decision"], "repeat", False)
    assert permissible(rig.call("t-a", "take", identity="m1"))  # its own repeat: the first decision


def test_email_the_verified_address_is_a_claim_never_the_actor(authority):
    """4.2: C-B4.3 the provider's opaque subject; C-B4.7 a domain claim mapped by name."""
    ann = claims(OIDC, "u1", "email:ann@example.org", "email_domain:example.org")
    rig = Rig(authority({"t-ann": ann}), desk(mu={"email_domain:example.org": {"worker"}}))
    taken = rig.call("t-ann", "take")
    assert permissible(taken) and "ann@" not in taken["identify.actor"].subject


def test_public_keys_an_account_subject_keeps_the_actor_across_rotation(authority):
    """4.4 and T2's K2: a key registry with the account as subject; a rotated key is the same actor (C-B4.3, C-B5.26)."""
    account = claims("registry:acme", "acct-7", CREW)
    rig = Rig(authority({"kid-old.sig": account, "kid-new.sig": account}))
    first = rig.call("kid-old.sig", "take", identity="m1")
    again = rig.call("kid-new.sig", "take", identity="m1")
    assert again["decide.decision"].repeat
    assert again["decide.decision"].move == first["decide.decision"].move


def test_public_keys_the_key_as_subject_splits_the_actor(authority):
    """4.4 and T2's K1, the losing option: each key a new actor, so the rotated key's repeat is refused."""
    rig = Rig(
        authority({"k1": claims("keys", "thumb-1", CREW), "k2": claims("keys", "thumb-2", CREW)})
    )
    rig.call("k1", "take", identity="m1")
    assert not getattr(rig.call("k2", "take", identity="m1")["decide.decision"], "repeat", False)


def test_trust_over_ip_an_unrecognised_issuers_claim_grants_nothing(authority):
    """4.5: claims named by issuer and kind; an issuer the mapping does not name maps no role (C-B4.6, C-B4.7)."""
    mu = {"vc:did:web:uni.example/crew-badge": {"worker"}}
    holders = {
        "vp-ann": claims("verifier:acme", "did:key:z6ann", "vc:did:web:uni.example/crew-badge"),
        "vp-bo": claims("verifier:acme", "did:key:z6bo", "vc:did:web:mill.example/crew-badge"),
    }
    rig = Rig(authority(holders), desk(mu=mu))
    assert permissible(rig.call("vp-ann", "take"))
    refused = rig.call("vp-bo", "take", "c3")
    assert kinds(refused) == ("not permissible to the role",)
    assert not refused["role assignment.roles"]
    assert "mill.example" not in json.dumps(canonical(refused["decide.decision"]))


def test_agents_the_principals_credential_makes_the_principal_the_actor(authority):
    """4.6, an agent using its principal's credential: the actor is the principal (C-B4.3, C-B4.5)."""
    rig = Rig(authority({"t-ann": claims(OIDC, "ann", CREW)}))
    assert rig.call("t-ann", "take")["identify.actor"].subject == f"{OIDC}#ann"


def test_anonymous_a_pseudonym_per_player_keeps_move_identities_apart(authority):
    """4.7: permissionless (no roles slot, C-P5); a guest subject each keeps C-B5.26 whole."""
    guests = {"g-1": claims("guest:desk", "p-1"), "g-2": claims("guest:desk", "p-2")}
    rig = Rig(authority(guests), desk(mu=None))
    assert permissible(rig.call("g-1", "take", identity="m1"))
    assert not getattr(rig.call("g-2", "take", identity="m1")["decide.decision"], "repeat", False)


def test_anonymous_one_shared_subject_collides_the_gap_named(authority):
    """4.7's gap: one shared subject makes every player one actor, so a second player's move is taken as a repeat."""
    shared = {"g-1": claims("open:desk", "anyone"), "g-2": claims("open:desk", "anyone")}
    rig = Rig(authority(shared), desk(mu=None))
    first = rig.call("g-1", "take", identity="m1")
    second = rig.call("g-2", "take", identity="m1")["decide.decision"]
    assert second.repeat and second.move == first["decide.decision"].move


def test_a_claim_set_the_actor_cannot_carry_is_a_code_failure(authority):
    """C-B4.1 and C-B4.3: no subject, or an issuer holding ``#`` (PD-7's split), is a reply of another shape."""
    bad = {"t-x": claims("a#b", "c"), "t-y": {"iss": OIDC, "claims": [CREW]}}
    for credential in bad:
        with pytest.raises(TypeError, match="C-B4.1"):
            Rig(authority(bad)).call(credential, "take")
    bogus = SimpleNamespace(verify=lambda credential: ("bogus", "x"))
    with pytest.raises(TypeError, match="one of three"):
        Rig(bogus).call("t-z", "take")


@pytest.mark.xfail(
    strict=True,
    reason="spec/ refuses another actor's move naming a spent identity; "
    "C-B5.26 decides it on its merits: phase 4 base defect",
)
def test_another_actors_move_naming_a_spent_identity_is_decided_on_its_merits(authority):
    """C-B5.26, the ACE's revised reading: the same identity value from another actor is another move."""
    rig = Rig(authority({"t-a": claims(OIDC, "a", CREW), "t-w": claims(OIDC, "w", WARDENS)}))
    rig.call("t-a", "take", identity="m1")
    assert permissible(rig.call("t-w", "close", "c2"))
    assert permissible(rig.call("t-w", "close", identity="m1"))
