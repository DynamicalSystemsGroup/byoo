"""WP40-G1.2: the guild at level 2 (``guild_level2.py``, loaded from its file), played in process on the base."""

import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import pytest

GAME = Path(__file__).resolve().parents[1] / "guild_level2.py"


@pytest.fixture(scope="module")
def g():
    spec = importlib.util.spec_from_file_location("guild_level2", GAME)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def why(reply):  # the kinds and the names a refusal gives; empty for a decision admitted
    if reply.decision_state != "refused":
        return set()
    return {x for _, kinds, names in reply.decision.refusals for x in (*kinds, *names)}


def claimed_merged_and_run(g, guild, author="alice", cred=5.0):  # claimed, merged, credit run
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    g.merge(guild.host, "i1", author)
    g.credit_run(guild.host, {"i1": cred})


# R-4's core: a claim admitted and credited from a reading through a sensor, and a claim refused


def test_a_claim_is_admitted_and_credited_from_a_credit_reading_through_a_sensor(g):
    guild = g.Guild()
    claimed_merged_and_run(g, guild)
    assert guild.host.values()[("i1", "claimant")] == "alice"  # the host's assignee, actuated
    assert guild.move("tok-cy", "credit", "i1").move_state == "applied"
    assert guild.host.values()[("i1", "credited")] == 5.0
    (entry,) = [e for e in guild.entries if e.env.kind == "credited"]
    assert entry.payload["cred"] == 5.0 and entry.payload["merged_by"] == "alice"
    assert entry.payload["reading"] == (g.CREDIT, "credit run, weights w1")
    assert entry.env.versions == {"guild": "w1"}  # the game version in force (C-B3.3)


def test_a_claim_on_an_issue_already_claimed_is_refused_the_first_to_arrive_holds_it(g):
    guild = g.Guild()
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    assert "not afforded" in why(guild.move("tok-bob", "claim", "i1", claimant="bob"))
    assert guild.host.values()[("i1", "claimant")] == "alice"


def test_a_claim_past_the_claim_limit_is_refused_until_a_release_or_a_merge_frees_one(g):
    guild = g.Guild()
    for issue in ("i1", "i2"):
        assert guild.move("tok-alice", "claim", issue, claimant="alice").move_state == "applied"
    assert "under_claim_limit" in why(guild.move("tok-alice", "claim", "i3", claimant="alice"))
    assert guild.move("tok-alice", "release", "i1").move_state == "applied"
    assert guild.move("tok-alice", "claim", "i3", claimant="alice").move_state == "applied"
    g.merge(guild.host, "i2", "alice")  # a merged claim no longer counts against the limit
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"


def test_a_claim_on_an_issue_not_labelled_help_wanted_is_refused(g):
    assert "help_wanted" in why(g.Guild().move("tok-alice", "claim", "i4", claimant="alice"))


# Credit from readings, never from the claimant's say-so


def test_credit_waits_for_the_claimants_merge_and_a_credit_reading_both_read(g):
    guild = g.Guild()
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    assert {"merged_by_claimant", "credit_read"} <= why(guild.move("tok-cy", "credit", "i1"))
    g.merge(guild.host, "i1", "bob")
    g.credit_run(guild.host, {"i1": 5.0})
    assert "merged_by_claimant" in why(guild.move("tok-cy", "credit", "i1"))
    g.merge(guild.host, "i1", "alice")
    assert guild.move("tok-cy", "credit", "i1").move_state == "applied"


def test_a_credit_reading_that_is_not_a_number_of_credit_is_refused(g):
    for cred in (-1.0, "5", True, None, math.inf, math.nan, 10**400):
        guild = g.Guild()
        claimed_merged_and_run(g, guild, cred=cred)
        assert {"not admissible", "credit_read"} <= why(guild.move("tok-cy", "credit", "i1")), cred
        assert ("i1", "credited") not in guild.host.values()


def test_credit_takes_no_amount_and_only_a_curator_credits_only_a_contributor_claims(g):
    guild = g.Guild()
    claimed_merged_and_run(g, guild)
    assert "malformed draft" in why(guild.move("tok-cy", "credit", "i1", amount=100.0))
    assert "not permissible to the role" in why(guild.move("tok-alice", "credit", "i1"))
    assert "not permissible to the role" in why(guild.move("tok-cy", "claim", "i2", claimant="cy"))
    assert "not permissible to the role" in why(guild.move("tok-alice", "expire", "i1"))
    assert "not permissible to the role" in why(guild.move("tok-cy", "release", "i1"))
    assert ("i1", "credited") not in guild.host.values()


# Claim ageing, against the clock sensor


def test_a_maintainer_expires_a_claim_only_past_the_age_limit_and_the_issue_reopens(g):
    guild = g.Guild()
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    guild.days = g.AGE_LIMIT - 1
    assert "claim_aged" in why(guild.move("tok-mia", "expire", "i1"))
    guild.days = g.AGE_LIMIT
    assert guild.move("tok-mia", "expire", "i1").move_state == "applied"
    assert guild.host.values()[("i1", "claimant")] is None
    assert guild.move("tok-bob", "claim", "i1", claimant="bob").move_state == "applied"


# Weights as revisions: a new game version, never a move


def test_a_reweighting_is_a_revision_and_a_reading_under_the_old_weights_is_refused(g):
    guild = g.Guild()
    claimed_merged_and_run(g, guild)
    assert guild.move("tok-cy", "credit", "i1").move_state == "applied"
    assert guild.move("tok-bob", "claim", "i2", claimant="bob").move_state == "applied"
    g.merge(guild.host, "i2", "bob")
    g.credit_run(guild.host, {"i1": 3.0, "i2": 4.0})
    guild.revise("w2", rerun=False)  # the new version is in force; the tool still runs under w1
    assert "credit_read" in why(guild.move("tok-cy", "credit", "i2"))
    guild.revise("w2", rerun=True)
    assert guild.move("tok-cy", "credit", "i2").move_state == "applied"
    credited = {e.env.case: e for e in guild.entries if e.env.kind == "credited"}
    i1, i2 = credited["i1"], credited["i2"]
    assert i1.payload["reading"][1].endswith("w1") and i1.env.versions == {"guild": "w1"}
    assert i2.payload["cred"] == 4.0 and i2.env.versions == {"guild": "w2"}
    assert guild.host.values()[("i1", "credited")] == 5.0  # the credit entered stays as credited


# Bad inputs are refused, never a crash (the 09:55 rule); level 1 is imported, not edited


def test_bad_inputs_are_refused_not_crashed(g):
    bad = [
        ("tok-alice", "claim", "i1", {"claimant": 42}),
        ("tok-alice", "claim", "i1", {"claimant": ["alice"]}),
        ("tok-alice", "claim", "i1", {}),
        ("tok-alice", "claim", "i1", {"claimant": " "}),
        ("tok-nobody", "claim", "i1", {"claimant": "alice"}),
        ("tok-alice", "claim", "i9", {"claimant": "alice"}),
        ("tok-alice", "claim", ["i1"], {"claimant": "alice"}),
        ("tok-alice", "merge", "i1", {}),
        ("tok-mia", "expire", "i1", {}),
        ("tok-cy", "credit", "i1", {}),
    ]
    for card, action, issue, params in bad:
        said = g.Guild().move(card, action, issue, **params)
        assert said.decision_state == "refused", (action, issue, params)


def test_any_contributor_may_claim_in_anothers_name_and_release_anothers_claim_f18(g):
    guild = g.Guild()  # no guard sees the actor yet (trades/c-p2-6-actor.md, section 7)
    assert guild.move("tok-bob", "claim", "i1", claimant="alice").move_state == "applied"
    assert guild.move("tok-bob", "release", "i1").move_state == "applied"


def test_an_assignee_that_is_not_text_on_the_host_is_not_counted_not_crashed(g):
    guild = g.Guild()
    guild.host.put(("i2", "claimant"), ["bob"])
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"


def test_level_2_extends_level_1_its_issues_accounts_and_claim_check(g):
    assert set(g.l1.ISSUES) < set(g.ISSUES) and set(g.l1.CARDS) < set(g.ACCOUNTS)
    assert g.l1.names_a_claimant in {c.fn for c in g.guild().conditions}
    g.guild().check_grants()
    assert set(g.CONTRACTS) == {"parts", "couplings", "bindings", "adapter"}


def test_the_command_plays_a_season_and_prints_its_moves_and_the_registry():
    root = GAME.parents[5]
    env = {"PYTHONPATH": f"{root / 'spec'}:{root / 'tests'}"}
    out = subprocess.run(
        [sys.executable, str(GAME)], capture_output=True, text=True, check=True, env=env
    ).stdout
    assert "credit  i1" in out and "refused (" in out and "registry:" in out
