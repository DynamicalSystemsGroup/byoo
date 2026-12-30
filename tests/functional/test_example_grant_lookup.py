"""The eligibility and sensing games read a grant's role ``"*"`` as the logical form does: it holds for every
declared role and never for an actor holding none (C-K1.3 to C-K1.5).

Each game builds its grants from a module constant, so the lookup is planted here with a ``"*"``-role grant.
"""

import pytest
from functional import base as ex
from functional.examples import eligibility, sensing
from functional.examples.eligibility import Eligibility
from functional.examples.sensing import Watch

ELIGIBILITY = (eligibility, Eligibility(), "amend", ex.Pos("amend"), "none")
SENSING = (sensing, Watch(), "accept", ex.Pos("monitoring"), "watch officer")


def check(game, roles):
    module, rule, action, at, _ = game
    move = ex.Act(action, "c1")
    return rule.role_check({"move": move, "roles": roles, "positions": {"c1": at}})["verdict"]


@pytest.fixture(params=[ELIGIBILITY, SENSING], ids=["eligibility", "sensing"])
def planted(request, monkeypatch):
    module, _, action, _, _ = request.param
    monkeypatch.setattr(module, "GRANTS", frozenset({("*", action, "*")}))
    return request.param


def test_a_star_role_grant_allows_a_declared_role(planted):
    assert check(planted, frozenset({planted[4]})).status == "allowed"


def test_a_star_role_grant_refuses_an_actor_holding_no_role(planted):
    assert check(planted, frozenset()).status == "refused"
