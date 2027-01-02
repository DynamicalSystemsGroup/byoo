"""WP40-G1.3: the guild at level 3 (``guild_level3.py``, loaded from its file), played in process on the base."""

import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import pytest
from functional.base import Receipt, Shock

GAME = Path(__file__).resolve().parents[1] / "guild_level3.py"
PASS = {"code_review": 8, "ci_tests": 9}  # the change's checks, each at or over the floor


@pytest.fixture(scope="module")
def g():
    spec = importlib.util.spec_from_file_location("guild_level3", GAME)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def why(reply):  # the kinds and the names a refusal gives; empty for a decision admitted
    if reply.decision_state != "refused":
        return set()
    return {x for _, kinds, names in reply.decision.refusals for x in (*kinds, *names)}


def ready(g, guild, issue, who, cred, checks=PASS):  # claimed, merged, checked, the credit tool run
    assert guild.move(f"tok-{who}", "claim", issue, claimant=who).move_state == "applied"
    g.l2.merge(guild.host, issue, who)
    g.checks_run(guild.host, {issue: checks})
    g.l2.credit_run(guild.host, {issue: cred})


def credited(g, guild, issue, who, cred, checks=PASS):  # and then credited by the curator
    ready(g, guild, issue, who, cred, checks)
    return guild.move("tok-cy", "credit", issue)


# The steward distributes from the credit entered (H5), under the allocation rule


def test_the_steward_distributes_the_pool_by_credit_entered_and_no_one_else_nor_from_nothing(g):
    guild = g.Guild()
    assert credited(g, guild, "i1", "alice", 6.0).move_state == "applied"
    assert credited(g, guild, "i2", "bob", 2.0).move_state == "applied"
    assert guild.move("tok-sam", "distribute", g.LIBRARY).move_state == "applied"
    assert guild.host.values()[(g.LIBRARY, "payouts")] == {"alice": 750.0, "bob": 250.0}
    (entry,) = [e for e in guild.entries if e.env.kind == "distributed"]
    assert entry.payload["credit_by"] == {"alice": 6.0, "bob": 2.0}
    paid = entry.payload["move_result"].changes[0].facts  # the entry carries the payouts
    assert paid == {"payouts": guild.host.values()[(g.LIBRARY, "payouts")]}
    assert guild.assess("tok-mia").values[0] == 0.75  # concentration with two contributors
    guild.host.put((g.LIBRARY, "pool"), 400.0)
    assert guild.move("tok-sam", "distribute", g.LIBRARY).move_state == "applied"
    assert guild.host.values()[(g.LIBRARY, "payouts")] == {"alice": 300.0, "bob": 100.0}
    assert "not permissible to the role" in why(guild.move("tok-cy", "distribute", g.LIBRARY))
    for pool in (0.0, "x", math.nan, math.inf, None):
        guild.host.put((g.LIBRARY, "pool"), pool)
        assert "pool_funded" in why(guild.move("tok-sam", "distribute", g.LIBRARY)), pool
    assert "credit_entered" in why(g.Guild().move("tok-sam", "distribute", g.LIBRARY))


# The standards readings (H3): a coupling answers the credit's standards guard; a metric reads the library's


def test_credit_waits_for_the_changes_checks_to_meet_the_floor_as_the_coupling_answers(g):
    low, text = {"code_review": 6, "ci_tests": 9}, {"code_review": "9", "ci_tests": 9}
    for checks, found in (
        (low, "not admissible"),
        ({"code_review": 9, "ci_tests": 6}, "not admissible"),
        (text, "not admissible"),
        (None, "cannot be determined"),
    ):
        assert {found, "standards"} <= why(credited(g, g.Guild(), "i1", "alice", 5.0, checks))
    assert credited(g, g.Guild(), "i1", "alice", 5.0).move_state == "applied"
    at_floor = {"code_review": 7, "ci_tests": 7}
    assert credited(g, g.Guild(), "i1", "alice", 5.0, at_floor).move_state == "applied"


# The metrics, with their derived kinds and the credit's estimate


def test_the_assessment_gives_each_metric_against_its_range_and_moves_with_the_clock(g):
    guild = g.Guild()
    credited(g, guild, "i1", "alice", 6.0)
    assert guild.move("tok-bob", "claim", "i2", claimant="bob").move_state == "applied"
    metrics = lambda: dict(zip(g.METRICS, zip(*guild.assess("tok-mia")[:2], strict=True)))
    assert metrics() == {
        "concentration": (1.0, False),  # alice holds all the credit entered
        "stale_claims": (0.0, True),
        "first_claim_days": (0.0, True),
        "standards_shortfall": (2.0, True),  # the library's security policy reads 5, under 7
    }
    guild.days = g.l2.AGE_LIMIT  # bob's claim ages; i3 waits with no claim
    assert metrics()["stale_claims"] == (1.0, False) and metrics()["first_claim_days"] == (
        10.0,
        True,
    )
    assert "not permissible to the role" in why(guild.assess("tok-alice"))


def test_the_curator_reads_an_estimate_of_concentration_and_a_credit_is_never_refused_for_it(g):
    guild = g.Guild()
    ready(g, guild, "i1", "alice", 6.0)
    (row,) = [r for r in guild.listing("tok-cy").rows if (r.action, r.case) == ("credit", "i1")]
    assert row.estimate.l_hat[0] == 1.0 and row.estimate.delta[0] == 1.0
    assert guild.move("tok-cy", "credit", "i1").move_state == "applied"  # out of range: inform only


# Retroactive re-credit (S03's retroactive weights), and the playbook


def test_after_a_reweighting_the_curator_recredits_a_credited_issue_from_the_rerun(g):
    guild = g.Guild()
    credited(g, guild, "i1", "alice", 6.0)
    guild.revise("w2", rerun=False)
    assert "credit_read" in why(guild.move("tok-cy", "recredit", "i1"))
    guild.revise("w2", rerun=True)
    g.l2.credit_run(guild.host, {"i1": 4.0})
    assert guild.move("tok-cy", "recredit", "i1").move_state == "applied"
    assert guild.host.values()[("i1", "credited")] == 4.0
    kinds = [(e.env.kind, e.env.versions["guild"]) for e in guild.entries if e.env.case == "i1"]
    assert kinds == [("claimed", "w1"), ("credited", "w1"), ("recredited", "w2")]
    assert guild.entries[-1].payload["reading"] == (g.l2.CREDIT, "credit run, weights w2")
    assert guild.x["held"].sigma["i1"].stage == "credited"
    assert "not afforded" in why(guild.move("tok-cy", "recredit", "i2"))


def test_the_listing_gives_each_role_the_contributing_guides_plays_for_the_stage(g):
    guild = g.Guild()
    plays = {(r.action, r.case): [p.role for p in r.plays] for r in guild.listing("tok-alice").rows}
    assert plays[("claim", "i1")] == ["contributor"]
    plays = {(r.action, r.case): [p.role for p in r.plays] for r in guild.listing("tok-sam").rows}
    assert plays[("distribute", g.LIBRARY)] == ["steward"]


# Sequencing: two claims at once are ordered by the base filling, with no sequencing rule


def test_two_claims_at_once_the_one_landing_second_is_found_stale_not_applied_over(g):
    guild = g.Guild()  # bob's claim lands on the host between alice's decision and her write
    bob_first = Shock({("i1", "claimant"): "bob"})
    reply = guild.move("tok-alice", "claim", "i1", bob_first, claimant="alice")
    assert reply.decision_state == "admitted" and reply.move_state == "stale"
    assert guild.host.values()[("i1", "claimant")] == "bob"
    guild = g.Guild()  # nor can two at once take a contributor past the claim limit
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    her_other = Shock({("i3", "claimant"): "alice"})  # her claim on i3 lands first
    assert guild.move("tok-alice", "claim", "i2", her_other, claimant="alice").move_state == "stale"
    assert "under_claim_limit" in why(guild.move("tok-alice", "claim", "i2", claimant="alice"))
    assert guild.host.values()[("i2", "claimant")] is None


# The actor guards stay gap tests (base defect 18); bad inputs are refused, never a crash


def test_any_contributor_may_still_claim_in_anothers_name_and_release_it_f18(g):
    guild = g.Guild()  # no guard sees the actor yet (trades/c-p2-6-actor.md, section 7)
    assert guild.move("tok-bob", "claim", "i1", claimant="alice").move_state == "applied"
    assert guild.move("tok-bob", "release", "i1").move_state == "applied"


def test_bad_inputs_are_refused_not_crashed(g):
    bad = [
        ("tok-sam", "distribute", g.LIBRARY, {"amount": 5}),
        ("tok-sam", "distribute", "i1", {}),
        ("tok-cy", "recredit", "i1", {}),
        ("tok-cy", "credit", g.LIBRARY, {}),
        ("tok-alice", "claim", g.LIBRARY, {"claimant": "alice"}),
        ("tok-sam", "distribute", ["library"], {}),
    ]
    for card, action, case, params in bad:
        assert g.Guild().move(card, action, case, **params).decision_state == "refused", action
    guild = g.Guild()  # a metric over a dark source cannot be determined; a malformed one, refused
    del guild.host._rec[("i2", "help_wanted")]  # the host's webhook for i2 is never delivered
    assert "cannot be determined" in why(guild.assess("tok-mia"))
    guild.host.put((g.LIBRARY, "checks"), ["code_review"])
    assert "malformed measure output" in why(guild.assess("tok-mia"))
    for key, value in ((("i1", "opened_at"), "not a time"), (("i1", "claimed_at"), 7)):
        guild = g.Guild()  # a malformed time is unknown, not a code failure
        assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
        guild.host.put(key, value)
        assert "cannot be determined" in why(guild.assess("tok-mia")), key
    del guild.host._rec[(g.LIBRARY, "checks")]  # the library's checks never read
    assert "cannot be determined" in why(guild.assess("tok-mia"))


def test_a_credit_too_large_for_a_float_is_refused_not_crashed(g):
    guild = g.Guild()
    guild.host.put(("i1", "credited"), 10**400), guild.host.put(("i1", "claimant"), "alice")
    assert "credit_entered" in why(guild.move("tok-sam", "distribute", g.LIBRARY))
    assert guild.assess("tok-mia").values[0] == 0.0  # not credited on the game's stage


def test_a_release_and_a_reclaim_keep_the_issues_first_claim_time(g):
    guild = g.Guild()
    assert guild.move("tok-alice", "claim", "i1", claimant="alice").move_state == "applied"
    first = guild.host.values()[("i1", "first_claimed_at")]
    assert guild.move("tok-alice", "release", "i1").move_state == "applied"
    guild.days = 5
    assert guild.move("tok-bob", "claim", "i1", claimant="bob").move_state == "applied"
    assert guild.host.values()[("i1", "first_claimed_at")] == first
    assert guild.host.values()[("i1", "claimed_at")] == guild.now().isoformat() != first


# G1.3b: H7's tags and the contributors table, the fake-account review, H4's and H5's receipts
LATE = Shock(disposition="no receipt")  # the host or the reserve returns no receipt in the call
CANNOT = "cannot be determined"


def test_the_curator_recognises_non_code_work_from_a_consented_tag_h7(g):
    guild = g.Guild()
    assert "tag_consented" in why(guild.move("tok-cy", "recognise", "alice"))  # no tag read
    g.tagged(guild.host, "alice", "doc", consent=False)
    assert "tag_consented" in why(guild.move("tok-cy", "recognise", "alice"))  # consent declined
    for consent in ("yes", 1):  # neither none nor a bool: cannot be determined
        g.tagged(guild.host, "alice", "doc", consent)
        assert {"tag_consented", CANNOT} <= why(guild.move("tok-cy", "recognise", "alice"))
    for tag in ("doc", "review"):
        g.tagged(guild.host, "alice", tag, consent=True)
        assert guild.move("tok-cy", "recognise", "alice").move_state == "applied"
    assert guild.host.values()[("alice", "recognised")] == ("doc", "review")
    assert guild.x["held"].sigma["alice"].stage == "member"
    assert "not permissible to the role" in why(guild.move("tok-alice", "recognise", "alice"))


@pytest.mark.parametrize(
    "tag, table", [("bounty", ()), (["doc"], ()), ("doc", "doc"), ("doc", None), ("doc", (1,))]
)
def test_a_tag_or_a_table_out_of_form_is_refused_not_crashed(g, tag, table):  # F-28's face
    guild, kind = g.Guild(), "not admissible" if tag == "bounty" else CANNOT
    guild.host.put(("alice", "recognised"), table)
    g.tagged(guild.host, "alice", tag, consent=True)
    refused = why(guild.move("tok-cy", "recognise", "alice"))
    assert {"tag_consented", kind} <= refused and "code failure" not in refused  # F-36


def test_a_flagged_account_is_judged_by_a_maintainer_on_a_graduated_scale(g):
    guild = g.Guild()
    flag = lambda: guild.move("tok-cy", "flag", "bob", reason="paired new accounts")
    judge = lambda sanction: guild.move("tok-mia", "judge", "bob", sanction=sanction)
    assert "not afforded" in why(judge("warning"))  # not flagged
    for reason in (" ", None):
        assert "gives_a_reason" in why(guild.move("tok-cy", "flag", "bob", reason=reason))
    assert "not permissible to the role" in why(guild.move("tok-mia", "flag", "bob", reason="x"))
    steps = (("warning", "suspension"), ("cleared", "removal"), ("suspension", "warning"))
    for sanction, skipped in (*steps, ("removal", "warning")):
        assert flag().move_state == "applied"
        assert "graduated" in why(judge(skipped))
        assert judge(sanction).move_state == "applied"
    values = guild.host.values()  # the record, and the flag's reason
    assert values[("bob", "sanctions")] == ("warning", "suspension", "removal")
    assert values[("bob", "flag")] == "paired new accounts"
    assert guild.x["held"].sigma["bob"] == g.Pos("removed", status="closed")
    assert "not afforded" in why(flag())
    assert "not_removed" in why(guild.move("tok-bob", "claim", "i1", claimant="bob"))
    assert {"not_removed", CANNOT} <= why(guild.move("tok-bob", "claim", "i3", claimant=None))
    assert guild.move("tok-cy", "flag", "alice", reason="x").move_state == "applied"
    assert guild.move("tok-alice", "claim", "i2", claimant="alice").move_state == "applied"
    # out of form (a dict's keys would read as a prefix), off scale
    for record in (None, {"warning": 1}, ("foo",), ("removal",), ("warning", "warning")):
        guild.host.put(("alice", "sanctions"), record)
        refused = why(guild.move("tok-mia", "judge", "alice", sanction="warning"))
        assert {"graduated", CANNOT} <= refused and "code failure" not in refused


def test_a_claim_the_host_declines_to_assign_stays_queued_or_goes_stale_h4(g):  # question 8
    guild = g.Guild()
    assert guild.move("tok-alice", "claim", "i1", LATE, claimant="alice").move_state == "queued"
    key, held = guild.x["held"].queue["i1"][0].key, lambda: guild.x["held"]
    guild.receive(Receipt("i1", key, "declined", "deferred"))  # rate limited: still queued
    assert held().queue["i1"] and held().sigma["i1"].stage == "open"
    guild.receive(Receipt("i1", key, "declined", "compensated"))  # no standing: stale
    assert "i1" not in held().queue and held().sigma["i1"].stage == "open"
    assert guild.host.values()[("i1", "claimant")] is None


def test_a_move_on_a_case_with_a_queued_move_waits_for_its_receipt(g):  # F-34
    guild = g.Guild()
    guild.move("tok-alice", "claim", "i1", LATE, claimant="alice")
    assert "none_pending" in why(guild.move("tok-bob", "claim", "i1", claimant="bob"))


def test_a_distribution_settles_at_the_reserves_late_receipt_h5(g):  # question 5
    guild = g.Guild()
    credited(g, guild, "i1", "alice", 3.0)
    assert guild.move("tok-sam", "distribute", g.LIBRARY, LATE).move_state == "queued"
    assert guild.host.values()[(g.LIBRARY, "payouts")] is None  # the reserve has not paid
    key, queue = guild.x["held"].queue[g.LIBRARY][0].key, lambda: guild.x["held"].queue
    guild.receive(Receipt(g.LIBRARY, key, "declined", "staged"))  # awaiting its signers
    assert [q.key for q in queue()[g.LIBRARY]] == [key]
    assert "none_pending" in why(guild.move("tok-sam", "distribute", g.LIBRARY))  # F-34
    guild.receive(Receipt(g.LIBRARY, key, "done"))  # the held state settles; the host is unwritten
    assert g.LIBRARY not in queue() and guild.x["held"].sigma[g.LIBRARY].stage == "kept"
    assert guild.move("tok-sam", "distribute", g.LIBRARY).move_state == "applied"


def test_level_3_extends_level_2_its_actions_conditions_and_grants_unedited(g):
    lower, decl = g.l2.guild(), g.guild()
    assert {a.name for a in lower.actions} < {a.name for a in decl.actions}
    assert {c.name for c in lower.conditions} < {c.name for c in decl.conditions}
    assert lower.roles.grants < decl.roles.grants and lower.metric is None
    decl.check_grants()


def test_the_command_plays_a_season_and_prints_the_assessment_and_the_payouts():
    root = GAME.parents[5]
    env = {"PYTHONPATH": f"{root / 'spec'}:{root / 'tests'}"}
    out = subprocess.run(
        [sys.executable, str(GAME)], capture_output=True, text=True, check=True, env=env
    ).stdout
    assert "distribute" in out and "payouts:" in out and "stale" in out
