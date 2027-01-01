"""WP40-G1: the guild's moves, played in process on the base filling; each test is named by what it shows."""

import subprocess
import sys
from pathlib import Path

import declaration as d
import hookups as h
from play import Guild


def refused_for(reply):
    """The kinds and the names a refusal gives, together; empty for a decision admitted."""
    if reply.decision_state != "refused":
        return set()
    return {x for _, kinds, names in reply.decision.refusals for x in (*kinds, *names)}


def claimed_merged_and_run(g, who="tok-alice", claimant="alice", author="alice", cred=5.0):
    """Alice claims i1, the host merges a pull request closing it, and the credit tool runs."""
    assert g.move(who, "claim", "i1", claimant=claimant).move_state == "applied"
    h.merge(g.host, "i1", author)
    h.credit_run(g.host, {"i1": cred})


# R-4's core: a claim admitted and credited from a reading, and a claim refused


def test_a_claim_is_admitted_and_credited_from_a_credit_reading_through_a_sensor():
    g = Guild()
    claimed_merged_and_run(g)
    assert (
        g.host.values()[("i1", "claimant")] == "alice"
    )  # the host's assignee, written by the actuator
    reply = g.move("tok-cy", "credit", "i1")
    assert reply.move_state == "applied" and g.host.values()[("i1", "credited")] == 5.0
    (entry,) = [e for e in g.registry.entries if e.env.kind == "credited"]
    assert entry.payload["cred"] == 5.0 and entry.payload["merged_by"] == "alice"
    assert entry.payload["reading"] == (h.CREDIT, "credit run, weights w1")
    assert entry.env.versions == {"guild": "w1"}  # the game version in force (C-B3.3)


def test_a_claim_on_an_issue_already_claimed_is_refused_the_first_to_arrive_holds_it():
    g = Guild()
    assert g.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    second = g.move("tok-bob", "claim", "i1", claimant="bob")
    assert second.decision_state == "refused" and "not afforded" in refused_for(second)
    assert g.host.values()[("i1", "claimant")] == "alice"


def test_a_claim_past_the_claim_limit_is_refused():
    g = Guild()
    for issue in ("i1", "i2"):
        assert g.move("tok-alice", "claim", issue, claimant="alice").move_state == "applied"
    third = g.move("tok-alice", "claim", "i3", claimant="alice")
    assert "under_claim_limit" in refused_for(third)
    assert g.move("tok-bob", "claim", "i3", claimant="bob").move_state == "applied"


def test_a_claim_on_an_issue_not_open_for_claims_is_refused():
    assert "help_wanted" in refused_for(Guild().move("tok-alice", "claim", "i4", claimant="alice"))


# Credit from readings, never from the claimant's say-so


def test_credit_waits_for_the_merge_to_be_read():
    g = Guild()
    assert g.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    h.credit_run(g.host, {"i1": 5.0})
    assert "merged_by_claimant" in refused_for(g.move("tok-cy", "credit", "i1"))


def test_credit_is_refused_where_someone_else_merged_the_work():
    g = Guild()
    claimed_merged_and_run(g, author="bob")
    assert "merged_by_claimant" in refused_for(g.move("tok-cy", "credit", "i1"))


def test_credit_waits_for_a_credit_reading():
    g = Guild()
    assert g.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    h.merge(g.host, "i1", "alice")
    assert "credit_read" in refused_for(g.move("tok-cy", "credit", "i1"))


def test_credit_takes_no_amount_so_one_offered_is_refused():
    g = Guild()
    claimed_merged_and_run(g)
    assert g.move("tok-cy", "credit", "i1", amount=100.0).decision_state == "refused"
    assert ("i1", "credited") not in g.host.values()


def test_only_a_curator_credits_and_only_a_contributor_claims():
    g = Guild()
    claimed_merged_and_run(g)
    assert g.move("tok-alice", "credit", "i1").decision_state == "refused"
    assert g.move("tok-cy", "claim", "i2", claimant="cy").decision_state == "refused"


# Claim ageing


def test_a_maintainer_expires_a_claim_only_past_the_age_limit_and_the_issue_reopens():
    g = Guild()
    assert g.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    g.clock.advance(days=10)
    assert "claim_aged" in refused_for(g.move("tok-mia", "expire", "i1"))
    g.clock.advance(days=d.AGE_LIMIT)
    assert g.move("tok-mia", "expire", "i1").move_state == "applied"
    assert g.host.values()[("i1", "claimant")] is None
    assert g.move("tok-bob", "claim", "i1", claimant="bob").move_state == "applied"


def test_a_contributor_releases_a_claim_and_the_issue_reopens():
    g = Guild()
    assert g.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    assert g.move("tok-alice", "release", "i1").move_state == "applied"
    assert g.move("tok-bob", "claim", "i1", claimant="bob").move_state == "applied"


# Weights as revisions


def test_a_reweighting_is_a_revision_and_a_reading_under_the_old_weights_is_refused():
    g = Guild()
    claimed_merged_and_run(g)
    assert g.move("tok-cy", "credit", "i1").move_state == "applied"
    assert g.move("tok-bob", "claim", "i2", claimant="bob").move_state == "applied"
    h.merge(g.host, "i2", "bob")
    h.credit_run(g.host, {"i1": 3.0, "i2": 4.0})
    g.revise("w2", rerun=False)  # the new version is in force; the tool still runs under w1
    assert "credit_read" in refused_for(g.move("tok-cy", "credit", "i2"))
    g.revise("w2", rerun=True)
    assert g.move("tok-cy", "credit", "i2").move_state == "applied"
    credited = {e.env.case: e.payload for e in g.registry.entries if e.env.kind == "credited"}
    assert credited["i1"]["cred"] == 5.0 and credited["i1"]["reading"][1].endswith("w1")
    assert credited["i2"]["cred"] == 4.0 and credited["i2"]["reading"][1].endswith("w2")
    assert g.host.values()[("i1", "credited")] == 5.0  # the credit entered stays as credited


# Bad inputs are refused, never a crash (the 09:55 rule)


def test_bad_inputs_are_refused_not_crashed():
    g = Guild()
    bad = [
        ("tok-alice", "claim", "i1", {"claimant": 42}),
        ("tok-alice", "claim", "i1", {}),
        ("tok-alice", "claim", "i1", {"claimant": ""}),
        ("tok-nobody", "claim", "i1", {"claimant": "alice"}),
        ("tok-alice", "claim", "i9", {"claimant": "alice"}),
        ("tok-alice", "merge", "i1", {}),
        ("tok-mia", "expire", "i1", {}),
    ]
    for token, action, case, params in bad:
        assert g.move(token, action, case, **params).decision_state == "refused", (action, params)


def test_the_declaration_names_its_grants_and_the_contract_versions():
    d.guild().check_grants()
    assert set(d.CONTRACTS) == {"parts", "couplings", "bindings", "adapter"}


def test_the_command_plays_the_game_and_prints_its_moves():
    here = Path(__file__).resolve().parents[1] / "play.py"
    out = subprocess.run([sys.executable, str(here)], capture_output=True, text=True, check=True)
    assert "credit" in out.stdout and "refused" in out.stdout and "applied" in out.stdout
