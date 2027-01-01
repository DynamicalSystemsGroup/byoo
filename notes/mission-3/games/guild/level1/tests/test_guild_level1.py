"""WP40-G1.1: the guild at level 1 (``guild_level1.py``, loaded from its file) plays on the base alone."""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

GAME = Path(__file__).resolve().parents[1] / "guild_level1.py"


@pytest.fixture
def g():
    spec = importlib.util.spec_from_file_location("guild_level1", GAME)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_claim_is_admitted_and_holds_the_issue(g):
    play = g.rig()
    assert play("tok-alice", "claim", "i1", claimant="alice") == "admitted; i1 is claimed"


def test_a_claim_on_an_issue_already_claimed_is_refused_the_first_to_arrive_holds_it(g):
    play = g.rig()
    assert play("tok-alice", "claim", "i1", claimant="alice") == "admitted; i1 is claimed"
    assert play("tok-bob", "claim", "i1", claimant="bob") == "refused (not afforded); i1 is claimed"


def test_a_release_reopens_the_issue_for_another_claim(g):
    play = g.rig()
    play("tok-alice", "claim", "i1", claimant="alice")
    assert play("tok-alice", "release", "i1") == "admitted; i1 is open"
    assert play("tok-bob", "claim", "i1", claimant="bob") == "admitted; i1 is claimed"


def test_any_contributor_may_release_a_claim_since_no_guard_sees_the_caller(g):
    play = g.rig()  # a friction note, shown: F-4 (C-P2.6 gives a guard nothing about the actor)
    play("tok-alice", "claim", "i1", claimant="alice")
    assert play("tok-bob", "release", "i1") == "admitted; i1 is open"


def test_a_release_of_an_issue_no_one_holds_is_refused(g):
    assert g.rig()("tok-alice", "release", "i2") == "refused (not afforded); i2 is open"


@pytest.mark.parametrize("params", [{"claimant": 42}, {"claimant": " "}, {}])
def test_a_claim_naming_no_claimant_is_refused_not_crashed(g, params):
    said = g.rig()("tok-alice", "claim", "i1", **params)
    assert said.startswith("refused (") and said.endswith("i1 is open")


@pytest.mark.parametrize(
    "request_",
    [
        ("tok-zed", "claim", "i1", {"claimant": "zed"}),
        ("tok-alice", "claim", "i9", {"claimant": "alice"}),
        ("tok-alice", "credit", "i1", {}),
        ("tok-alice", "claim", ["i1"], {"claimant": "alice"}),
    ],
)
def test_an_unknown_card_issue_or_action_is_refused_not_crashed(g, request_):
    card, action, issue, params = request_
    assert g.rig()(card, action, issue, **params).startswith("refused (")


def test_the_command_plays_the_game_and_prints_its_moves():
    root = GAME.parents[5]
    env = {"PYTHONPATH": f"{root / 'spec'}:{root / 'tests'}"}
    out = subprocess.run(
        [sys.executable, str(GAME)], capture_output=True, text=True, check=True, env=env
    )
    assert "admitted; i1 is claimed" in out.stdout and "refused (not afforded)" in out.stdout
