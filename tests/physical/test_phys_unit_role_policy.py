"""UT-7 (test design 2): PD-7's role lookup, on the base components' role assignment and role check.

``role_assignment`` is the union of the declared claim-to-role map over the actor's claims; a claim that maps to
nothing gives no role, and the role check then refuses "not permissible to the role"; under the null role policy every
verified actor holds the one role ``none``. A grant at a stage allows at that stage only, one at ``*`` at every stage.
"""

from __future__ import annotations

import pytest
from functional.base import Act, Pos, Who
from logical import components
from logical.declarations import Action, GameDeclaration, Roles

MU = {"staff": {"agent"}, "lead": {"approver"}, "both": {"agent", "approver"}}
GRANTS = frozenset(
    {
        ("agent", "triage", "new"),
        ("approver", "close", "*"),
        ("agent", "open", None),
    }
)


def tau(action, at, p):
    return Pos("new")


def decl(mu=MU, grants=GRANTS) -> GameDeclaration:
    actions = tuple(Action(n, at=("new", "triaged")) for n in ("triage", "close", "open"))
    return GameDeclaration("policy desk", actions, tau, roles=Roles(mu, frozenset(grants)))


def roles_of(*claims: str, d: GameDeclaration | None = None):
    who = Who("ann", claims)
    return components.role_assignment(d or decl())({"actor": who})["roles"]


def check(action: str, roles, stage: str | None, d: GameDeclaration | None = None):
    at = None if stage is None else Pos(stage)
    i = {"move": Act(action, "c1"), "roles": roles, "positions": {"c1": at}}
    return components.role_check(d or decl())(i)["verdict"]


def test_the_roles_are_the_union_of_the_map_over_the_claims_in_any_order():
    assert roles_of("staff") == frozenset({"agent"})
    assert (
        roles_of("staff", "lead") == roles_of("lead", "staff") == frozenset({"agent", "approver"})
    )
    assert roles_of("both", "staff") == frozenset({"agent", "approver"})


def test_a_claim_that_maps_to_nothing_gives_no_role_and_the_check_refuses_the_role():
    assert roles_of("ghost") == frozenset()
    assert roles_of("ghost", "staff") == frozenset({"agent"})  # the unmapped claim adds nothing
    verdict = check("triage", roles_of("ghost"), "new")
    assert verdict.status == "refused" and verdict.kinds == ("not permissible to the role",)
    assert verdict.names == ("triage",)
    assert roles_of(d=decl()) == frozenset()  # no claim at all: no role


def test_no_actor_gives_no_roles_at_all():
    assert components.role_assignment(decl())({"actor": None})["roles"] is None


def test_under_the_null_role_policy_every_verified_actor_holds_the_one_role_none():
    d = decl(mu=None, grants={("none", "triage", "new")})
    for claims in ((), ("staff",), ("staff", "ghost")):
        assert roles_of(*claims, d=d) == frozenset({"none"})
    assert check("triage", frozenset({"none"}), "new", d).status == "allowed"
    assert (
        check("close", frozenset({"none"}), "new", d).status == "refused"
    )  # none is granted what is declared


@pytest.mark.parametrize(
    ("stage", "permissible"), [("new", True), ("triaged", False), (None, False)]
)
def test_a_grant_at_a_stage_allows_at_that_stage_only(stage, permissible):
    verdict = check("triage", frozenset({"agent"}), stage)
    assert (verdict.status == "allowed") is permissible
    assert permissible or verdict.kinds == ("not permissible to the role",)


@pytest.mark.parametrize("stage", ["new", "triaged", "closed", None])
def test_a_grant_at_star_allows_at_every_stage(stage):
    assert check("close", frozenset({"approver"}), stage).status == "allowed"


def test_a_grant_belongs_to_its_role_and_a_grant_at_none_is_for_no_case_yet():
    assert check("close", frozenset({"agent"}), "new").status == "refused"  # approver's grant
    assert check("open", frozenset({"agent"}), None).status == "allowed"
    assert check("open", frozenset({"agent"}), "new").status == "refused"  # a case now exists
