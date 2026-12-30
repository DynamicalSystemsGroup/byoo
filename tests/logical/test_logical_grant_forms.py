"""A grant names an action and may name a role and a stage (C-K1.3 to C-K1.5, C-P5.3, C-P5.4, C-B5.8).

With no role a grant holds for every declared role, with no stage at every stage. An identity the roles
slot maps to no role is bound to none and is refused even under a grant with no role. Permission reads the
actor's roles, the action and the case's stage, and nothing of the state of play. A grant is
``(role, action, stage)``, ``"*"`` standing for no role named or no stage named, and ``None`` for no case yet.
"""

from __future__ import annotations

import pytest
from functional.base import Act, Pos, Who
from logical import components
from logical.declarations import Action, GameDeclaration, Roles

MU = {"staff": {"r1"}, "lead": {"r2"}, "ghosts": set()}
REFUSED = ("not permissible to the role",)


def tau(action, at, p):
    return Pos("s1")


def desk(*grants) -> GameDeclaration:
    actions = tuple(Action(n, at=("s1", "s2")) for n in ("a", "b", "c"))
    return GameDeclaration("grant desk", actions, tau, roles=Roles(MU, frozenset(grants)))


def verdict(d, action, claims, stage, state=None):
    roles = components.role_assignment(d)({"actor": Who("ann", claims)})["roles"]
    at = Pos(stage, status=state) if stage else None
    i = {"move": Act(action, "c1"), "roles": roles, "positions": {"c1": at}}
    return components.role_check(d)(i)["verdict"]


def allowed(d, action, claims, stage):
    v = verdict(d, action, claims, stage)
    assert v.status in ("allowed", "refused")
    assert v.status == "allowed" or v.kinds == REFUSED
    return v.status == "allowed"


def test_a_grant_with_no_role_holds_for_every_declared_role():
    d = desk(("*", "a", "s1"))
    assert allowed(d, "a", ("staff",), "s1") and allowed(d, "a", ("lead",), "s1")
    assert not allowed(d, "a", ("staff",), "s2")  # the stage it names still binds


def test_a_grant_with_no_stage_holds_at_every_stage():
    d = desk(("r1", "a", "*"))
    assert all(allowed(d, "a", ("staff",), s) for s in ("s1", "s2", None))
    assert not allowed(d, "a", ("lead",), "s1")  # the role it names still binds


def test_a_grant_with_no_role_and_no_stage_holds_for_every_role_at_every_stage():
    d = desk(("*", "b", "*"))
    assert all(allowed(d, "b", (c,), s) for c in ("staff", "lead") for s in ("s1", "s2", None))
    assert not allowed(d, "a", ("staff",), "s1")  # only the action it names


@pytest.mark.parametrize("claims", [("ghosts",), ("nobody",), ()])
def test_an_identity_mapped_to_no_role_is_refused_even_under_a_grant_with_no_role(claims):
    d = desk(("*", "a", "*"))
    assert not allowed(d, "a", claims, "s1")


def test_a_grant_at_one_stage_allows_there_and_refuses_at_the_others():
    d = desk(("r1", "a", "s1"), ("r2", "b", "*"))
    assert allowed(d, "a", ("staff", "lead"), "s1")
    assert not allowed(d, "a", ("staff", "lead"), "s2")
    assert not allowed(d, "a", ("lead",), "s1")


def test_the_role_check_does_not_read_the_state_of_play():
    d = desk(("*", "a", "s1"))
    for stage, expected in (("s1", "allowed"), ("s2", "refused")):
        states = [verdict(d, "a", ("staff",), stage, state=s) for s in (None, "open", "closed")]
        assert {v.status for v in states} == {expected}

