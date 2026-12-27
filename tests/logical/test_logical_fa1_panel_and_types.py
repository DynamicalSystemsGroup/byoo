"""FA-1's relevant information and the panel (WP14d-U8a; T-13 of ``notes/mission-2/logical/FA-1.md``).

``Action.rel`` declares Rel_a; undeclared, it is what the action's guards read (K_phi, and y where a condition
reads it), its writes and the positions, and for the measurement y and the positions. A declared Rel_a replaces
the default whole. ``ClassDecl.panel(role, stage)`` is the union of Rel_a over the actions the role is granted
there (the measurement through its stage-free grant). The three reduced examples with roles give the derivation
of ``notes/mission-2/logical/crew-stations.md`` section 7.1.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from logical.declarations import A_Y, Action, ClassDecl, Condition, Roles
from logical.examples import eligibility as eligibility_ex
from logical.examples import letters as letters_ex
from logical.examples import traceability as traceability_ex

S = "σ"


def panel(decl: ClassDecl, role: str, stage: str | None) -> set[str]:
    return set(decl.panel(role, stage))


def override(decl: ClassDecl, name: str, rel: frozenset[str]) -> ClassDecl:
    actions = tuple(replace(a, rel=rel) if a.name == name else a for a in decl.actions)
    return replace(decl, actions=actions)


def test_logical_fa1_the_default_rel_is_guards_reads_writes_and_positions_with_y_for_a_condition_reading_it():
    d = letters_ex.letters()
    assert d.rel("write") == {"draft", S}  # writes draft; no guard
    assert d.rel("finish") == {"draft", S}  # guard has_draft reads draft
    assert d.rel("open") == {"request", S}
    assert d.rel("submit") == {S}  # no write, no guard: the position alone
    assert d.rel("send") == {"y", S}  # measured_complete reads y (C-K4's condition read)
    assert d.rel("sign") == {"signature", S}
    assert d.rel(A_Y) == {"y", S}  # a_y includes y
    # the default is a frozenset inside K u {sigma, y}
    assert isinstance(d.rel("write"), frozenset)


def test_logical_fa1_the_default_rel_of_a_system_written_action_uses_its_fixed_wr():
    d = eligibility_ex.eligibility()
    assert d.rel("release") == {"released", "y", S}  # wr fixed; within_tolerance reads y
    assert d.rel("submit") == {"changed", S}  # SHOULD changes_something reads changed
    assert d.rel("review") == {S}


def test_logical_fa1_a_declared_rel_replaces_the_default_whole():
    d = override(letters_ex.letters(), "submit", frozenset({"request"}))
    assert d.rel("submit") == {"request"}  # the position is not there unless the override names it
    d = override(letters_ex.letters(), "write", frozenset({"draft", "request", "y"}))
    assert d.rel("write") == {"draft", "request", "y"}
    assert d.rel("finish") == {"draft", S}  # other actions keep their default


def test_logical_fa1_the_panel_is_the_union_of_rel_over_granted_actions():
    d = letters_ex.letters()
    # the table of crew-stations 7.1, with the measurement's {y, sigma} where the role holds a_y
    assert panel(d, "requester", None) == {"request", S}  # open, granted at no case
    assert panel(d, "requester", "intake") == {S}  # submit
    assert panel(d, "drafter", "drafting") == {"draft", "y", S}  # write, finish, and a_y at "*"
    assert panel(d, "signer", "signing") == {"signature", "y", S}  # sign, return, send, a_y at none
    # a role at a stage it holds nothing: the empty panel
    assert panel(d, "requester", "signing") == set()
    assert panel(d, "nobody", "signing") == set()


def test_logical_fa1_a_stage_free_grant_reaches_the_panel_at_every_stage():
    d = eligibility_ex.eligibility()  # the one role none, every action granted at "*"
    every = {"changed", "draft", "released", "y", S}
    for stage in (None, "amend", "review", "released"):
        assert panel(d, "none", stage) == every


def test_logical_fa1_the_panel_of_a_role_with_an_overridden_rel_is_exactly_the_union_with_it():
    d = override(letters_ex.letters(), "submit", frozenset({"request"}))
    assert panel(d, "requester", "intake") == {"request"}  # replaced, no sigma
    d = override(letters_ex.letters(), "write", frozenset({"request"}))
    assert panel(d, "drafter", "drafting") == {
        "request",
        "draft",
        "y",
        S,
    }  # finish keeps its default
    d = override(d, "finish", frozenset({"y"}))
    assert panel(d, "drafter", "drafting") == {"request", "y", S}  # sigma only from a_y's default
    d = override(d, "finish", frozenset({"request"}))
    d = replace(d, roles=Roles(d.roles.mu, d.roles.grants - {("drafter", A_Y, "*")}))  # type: ignore[union-attr]
    assert panel(d, "drafter", "drafting") == {"request"}  # nothing but the overrides


def test_logical_fa1_the_panels_of_traceability_follow_its_grants():
    d = traceability_ex.trace()
    # pass and redirect write nothing and have no guard: sigma; the measurement adds y
    assert panel(d, "reviewer", "review") == {"y", S}
    assert panel(d, "engineer", "attest") == {"attestation", "evidence", "requirements", "y", S}
    assert panel(d, "operator", "analyse") == {"evidence", "requirements", S}  # no measurement
    assert panel(d, "operator", "closed") == {"evidence", "requirements", S}  # reopen at "*"


def test_logical_fa1_the_null_role_policy_grants_every_action_the_process_declares():
    d = letters_ex.letters()
    bare = replace(d, roles=None)
    every = set().union(*(bare.rel(a.name) for a in bare.actions)) | bare.rel(A_Y)
    for stage in (None, "intake", "drafting", "signing", "sent"):
        assert panel(bare, "none", stage) == every
    # without a metric part there is no measurement to hold
    plain = replace(bare, metric=None, logging=None)
    with pytest.raises(KeyError):
        plain.rel(A_Y)
    assert panel(plain, "none", "drafting") == every - set()  # y stays: send's guard reads it
    assert not plain.holds({"none"}, A_Y, None)


def test_logical_fa1_a_roles_part_with_a_null_mu_reads_its_grants_for_the_role_none():
    d = replace(letters_ex.letters(), roles=Roles(None, frozenset({("none", "write", "*")})))
    assert panel(d, "none", "signing") == {"draft", S}


def test_logical_fa1_rel_names_stay_inside_k_sigma_and_y():
    d = traceability_ex.trace()
    known = {"requirements", "evidence", "attestation"}
    for a in d.actions:
        assert d.rel(a.name) <= known | {S, "y"}, a.name


def test_logical_fa1_an_action_has_a_kind_and_it_defaults_to_write():
    assert Action("x").kind == "write"
    assert Action("x", kind="read").kind == "read"
    with pytest.raises(ValueError, match="kind"):
        Action("x", kind="peek")


def test_logical_fa1_a_read_writes_nothing_and_has_no_rule():
    values = Action("v", frozenset({"a"}), ("s",), kind="read")
    assert values.written({"a": 1}) == frozenset()
    assert values.declared({"a": 1}) == {}
    with pytest.raises(ValueError, match="read"):
        Action("v", kind="read", values=lambda p: {"a": 1})
    with pytest.raises(ValueError, match="read"):
        Action("v", kind="read", wr=frozenset({"a"}))
    with pytest.raises(ValueError, match="read"):
        Action("v", kind="read", rule=object())  # type: ignore[arg-type]


def test_logical_fa1_a_condition_reading_y_puts_y_into_the_default_rel():
    never = Condition("c", lambda x: True, frozenset({"k"}), y=False)
    ready = Condition("r", lambda x: True, y=True)
    d = ClassDecl(
        "t",
        (Action("g", at=("s",), guards=(("MUST", "c"), ("MUST", "r"))), Action("h", at=("s",))),
        lambda a, at, p: None,  # type: ignore[arg-type,return-value]
        conditions=(never, ready),
    )
    assert d.rel("g") == {"k", "y", S}
    assert d.rel("h") == {S}
