"""The trades' picks a stub can show, each through the base with the file authority."""

import json

from file_authority import digest, write_claim_sets
from functional.base import Pos, Receipt, canonical
from rig import Rig, desk, kinds, permissible

OIDC = "https://id.example.org"
CREW = "team:acme/crew"


def test_t2_a_the_credential_is_not_kept_after_entry(authority):
    """T2's A: neither the credential nor its digest is in any port but the request's, nor in the held state (C-B4.4, C-B5.29)."""
    secret = "k7q2-opaque"
    rig = Rig(authority({secret: {"iss": OIDC, "sub": "u1", "claims": [CREW]}}))
    ports = [rig.call(secret, "take"), rig.call(secret, "close", "c2"), rig.call("zz91", "take")]
    seen = [{k: v for k, v in p.items() if k != "request.credential"} for p in ports]
    text = json.dumps(canonical([seen, rig.held]))  # every field, those repr hides included
    assert all(c not in text and digest(c) not in text for c in (secret, "zz91"))


def test_t2_r1_a_queued_move_keeps_the_actor_bound_at_entry(authority, tmp_path):
    """T2's R1: a move queued at actuation settles on its receipt after the actor's claim is withdrawn (C-B5.29, C-B5.16)."""
    ann = {"iss": OIDC, "sub": "ann", "claims": [CREW]}
    rig = Rig(authority({"t-ann": ann, "t-bo": {"iss": OIDC, "sub": "bo", "claims": []}}))
    sent = rig.call("t-ann", "take", identity="m1", unreachable=True)
    assert sent["actuate.move_result"].kind == "queued"
    write_claim_sets(tmp_path / "claims.json", {"t-bo": {"iss": OIDC, "sub": "bo", "claims": []}})
    rig.call("t-bo", "take", "c3", receipts=(Receipt("c1", "m1", "done"),))
    assert rig.held.sigma["c1"] == Pos("taken")
    decided, state = rig.held.spent[("c1", "m1")]
    assert decided.actor.subject == f"{OIDC}#ann" and state.kind == "applied"
    assert kinds(rig.call("t-ann", "take", "c3")) == ("credential not verified",)


def test_t3_a_an_agent_plays_as_its_own_player_under_its_own_role(authority, tmp_path):
    """T3's A (WP37's shape): the agent's own subject and role, its grants alone; a withdrawn claim refuses its next move."""
    agent = {"iss": OIDC, "sub": "agent-3", "claims": ["agent", "principal:ann"]}
    rig = Rig(authority({"t-agent": agent}))
    flagged = rig.call("t-agent", "flag", "c2")
    assert permissible(flagged) and flagged["role assignment.roles"] == {"assistant"}
    assert flagged["identify.actor"].subject == f"{OIDC}#agent-3"
    assert kinds(rig.call("t-agent", "close", "c2")) == ("not permissible to the role",)
    write_claim_sets(tmp_path / "claims.json", {"t-agent": {**agent, "claims": []}})
    assert kinds(rig.call("t-agent", "flag", "c2")) == ("not permissible to the role",)


def test_t3_c_a_delegated_token_names_the_principal_and_its_act_claim_is_mapped_or_ignored(
    authority,
):
    """T3's C: the principal is the actor (C-B4.3); the ``act`` party is a claim, ignored unless mapped (C-B4.7)."""
    token = {"iss": OIDC, "sub": "ann", "claims": [CREW, "act:agent-3"]}
    plain = Rig(authority({"t-del": token}))
    assert plain.call("t-del", "take")["role assignment.roles"] == {"worker"}
    mapped = Rig(plain.authority, desk(mu={CREW: {"worker"}, "act:agent-3": {"assistant"}}))
    assert mapped.call("t-del", "take")["role assignment.roles"] == {"worker", "assistant"}
