"""A guard reads the prior state, the move's parameters and the posterior state, and nothing else (C-P2.6, C-B5.4, C-B5.9).

The planted game has three facts, ``a``, ``b`` and ``c``, and one action per input a guard may read: ``by_param``
(a guard over a parameter), ``by_post`` (over a posterior value), ``by_prior`` (over the prior), and ``mute``, which
writes ``a`` with no update (a guard over a fact it writes). A listing row has no parameters and no posterior state.
"""

from __future__ import annotations

import dataclasses

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Pos, Shock
from functional.evaluate import Evaluator
from logical import components, listing
from logical.components import BASE
from logical.declarations import Action, Condition, GameDeclaration, Roles, Updates
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE = "k"
CANNOT = "cannot be determined"
NO_PARAMS = "a listing row has no parameters"
NO_POST = ex.NO_POSTERIOR


def tau(action, at, p):
    return Pos("s")


def prior_a(x):
    return x.observation[(x.case, "a")].value < 10


GUARDS = {
    "by_param": Condition("small_haul", lambda x: x.param("by") <= 5, frozenset({"a"})),
    "by_post": Condition(
        "room_after", lambda x: x.after("a") < 10, frozenset({"a"}), posterior=True
    ),
    "by_prior": Condition("room_now", prior_a, frozenset({"a"})),
    "mute": Condition(
        "room_after_mute", lambda x: x.after("a") < 10, frozenset({"a"}), posterior=True
    ),
    "mute_prior": Condition("room_now_mute", prior_a, frozenset({"a"})),
    "vals": Condition("room_now_vals", prior_a, frozenset({"a"})),
    "vals_post": Condition(
        "room_after_vals", lambda x: x.after("a") < 10, frozenset({"a"}), posterior=True
    ),
    "no_flag": Condition("room_unflagged", lambda x: x.after("a") < 10, frozenset({"a"})),
    "reads_b": Condition("room_now_b", prior_a, frozenset({"a"})),
    "by_two": Condition(
        "room_after_two", lambda x: x.after("a") < 10, frozenset({"a"}), posterior=True
    ),
}


def game(roles: Roles | None = None) -> GameDeclaration:
    def act(name, update):
        return Action(
            name,
            frozenset({"by"}),
            ("s",),
            wr=frozenset({"a"}),
            guards=(("MUST", GUARDS[name].name),),
            update=update,
        )

    bump = lambda s, p, t: {"a": s["a"] + p["by"]}
    plus_b = lambda s, p, t: {
        "a": s["a"] + s["b"] + p["by"]
    }  # reads the fact b, which no guard declares
    return GameDeclaration(
        "guard inputs",
        (
            act("by_param", "bump"),
            act("by_post", "bump"),
            act("by_prior", "bump"),
            act("mute", None),
            act("mute_prior", None),
            act("by_two", "plus_b"),
            act("no_flag", "bump"),
            act("reads_b", "plus_b"),
            *(
                Action(n, frozenset({"by"}), ("s",), values=v)  # values from the parameters, no wr
                for n, v in (
                    ("vals_out", lambda p: {"c": p["by"]}),  # c lies outside the step's scope
                    ("vals_in", lambda p: {"a": p["by"]}),
                )
            ),
            *(
                Action(  # values from the parameters, and no wr
                    n,
                    frozenset({"by"}),
                    ("s",),
                    values=lambda p: {"a": p["by"]},
                    guards=(("MUST", GUARDS[n].name),),
                )
                for n in ("vals", "vals_post")
            ),
        ),
        tau,
        {"s": {"a"}},
        tuple(GUARDS.values()),
        updates=Updates(
            {"bump": bump, "plus_b": plus_b},
            writes={"bump": frozenset({"a"}), "plus_b": frozenset({"a"})},
            reads={"bump": frozenset({"a"}), "plus_b": frozenset({"a", "b"})},
        ),
        roles=roles,
    )


class Rig:
    def __init__(self, a: float = 1.0, roles: Roles | None = None) -> None:
        self.decl = game(roles)
        self.world = EmulatedWorld({(CASE, "a"): a, (CASE, "b"): 0.0})
        self.binding = emulated_bind(
            self.decl,
            [Sensor("rec", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world, supply=lambda w, c, a, p: {"a": 0.0}),
            components.Custodian(lambda i: self._who(i), None),
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": {}, "held": HeldState({CASE: Pos("s")})}

    @staticmethod
    def _who(i):
        stop = ex.ended(i["after"])
        who = ex.Who(i["credential"], ("boss",) if i["credential"] == "boss" else ())
        return {"actor": None if stop else who, "verdict": stop or ex.ALLOWED}

    def act(self, action, by=1.0, credential="any", shock=None):
        params = {} if by is None else {"by": by}  # None: a draft that omits the parameter
        given = {
            "request": {"credential": credential, "draft": Act(action, CASE, params)},
            "disturbance input": {"disturbance": shock or Shock()},
            "receipt input": {"receipts": ()},
        }
        # a permissible act writes the world: a test acts once on a rig
        self.x, v = self.ev.resolve(self.x, given)
        self.last = v
        return v["decide.decision"]

    def row(self, action, credential="any"):
        rows = listing.evaluate(self.binding, self.x, credential).rows
        return next(r for r in rows if r.action == action).verdict


def kinds(decision):
    return tuple((c, k, n) for c, k, n in getattr(decision, "refusals", ()))


def reason(decision):
    return dict(decision.reasons)


def not_admissible(name):
    return (("state check", ("not admissible",), (name,)),)


def cannot(*names):
    return (("state check", (CANNOT,), names),)


# Each input is read in a move.


def test_a_guard_over_a_parameter_reads_it_in_a_move():
    rig = Rig()
    assert isinstance(rig.act("by_param", 3.0), ex.Permissible)
    assert kinds(rig.act("by_param", 9.0)) == not_admissible("small_haul")


def test_a_guard_over_a_posterior_value_reads_the_update_applied_to_the_prior():
    assert isinstance(Rig(a=8.0).act("by_post", 1.0), ex.Permissible)  # 9 < 10
    assert kinds(Rig(a=8.0).act("by_post", 4.0)) == not_admissible("room_after")  # 12


def test_a_guard_over_the_prior_reads_the_state_before_the_move():
    assert isinstance(
        Rig(a=9.0).act("by_prior", 50.0), ex.Permissible
    )  # the haul is no input to it
    assert kinds(Rig(a=12.0).act("by_prior", 0.0)) == not_admissible("room_now")


def test_a_guard_over_a_fact_a_move_writes_with_an_empty_update_cannot_be_determined_naming_the_reason():
    refused = Rig().act("mute")
    assert kinds(refused) == cannot("room_after_mute")
    assert reason(refused) == {"room_after_mute": "the move's update gives no value of 'a'"}


# Each input is read as cannot be determined in a row, or as before.


def test_a_row_whose_guard_reads_a_parameter_cannot_be_determined_naming_that_reason():
    refused = Rig().row("by_param")
    assert kinds(refused) == cannot("small_haul")
    assert reason(refused) == {"small_haul": NO_PARAMS}


def test_a_row_whose_guard_reads_a_posterior_value_cannot_be_determined_naming_that_reason():
    refused = Rig().row("by_post")
    assert kinds(refused) == cannot("room_after")
    assert reason(refused) == {"room_after": NO_POST}


def test_a_row_whose_guard_reads_only_the_prior_is_as_before():
    assert isinstance(Rig(a=9.0).row("by_prior"), ex.Permissible)
    assert kinds(Rig(a=12.0).row("by_prior")) == not_admissible("room_now")


# Each input alone moves only its declared dependence.


@pytest.mark.parametrize(
    "action, prior, by, admitted",
    [
        ("by_param", 1.0, 3.0, True),
        ("by_param", 99.0, 3.0, True),  # the prior is no input to a guard over a parameter
        ("by_param", 1.0, 9.0, False),
        ("by_post", 1.0, 3.0, True),
        ("by_post", 8.0, 3.0, False),  # the prior moves the posterior
        ("by_post", 1.0, 12.0, False),  # so does the parameter
        ("by_prior", 9.0, 3.0, True),
        ("by_prior", 9.0, 99.0, True),  # the parameter is no input to a guard over the prior
        ("by_prior", 12.0, 3.0, False),
    ],
)
def test_varying_each_input_alone_changes_only_the_declared_dependence(action, prior, by, admitted):
    assert isinstance(Rig(prior).act(action, by), ex.Permissible) is admitted


@pytest.mark.parametrize("action", ["by_param", "by_post", "by_prior", "mute"])
def test_the_actor_varied_alone_changes_nothing(action):
    plain, boss = Rig(a=8.0).act(action, 3.0, "any"), Rig(a=8.0).act(action, 3.0, "boss")
    assert (type(plain), kinds(plain), reason(plain)) == (type(boss), kinds(boss), reason(boss))
    rig = Rig(a=8.0)  # a row writes nothing
    assert kinds(rig.row(action, "any")) == kinds(rig.row(action, "boss"))


# A draft that omits a declared parameter.

OMITTED = "the move gives no parameter 'by'"


def test_a_guard_over_an_omitted_parameter_cannot_be_determined_naming_the_reason():
    refused = Rig().act("by_param", None)
    assert [n for _, _, ns in kinds(refused) for n in ns] == [
        "bump",
        "small_haul",
    ]  # its update needs it too
    assert reason(refused) == {"bump": OMITTED, "small_haul": OMITTED}


def test_a_guard_over_a_posterior_whose_update_needs_an_omitted_parameter_names_that_reason():
    refused = Rig().act("by_post", None)
    assert [n for _, _, ns in kinds(refused) for n in ns] == ["bump", "room_after"]
    assert reason(refused) == {"bump": OMITTED, "room_after": OMITTED}


def test_an_update_that_needs_an_omitted_parameter_is_refused_at_the_check_never_in_the_actuator():
    rig = Rig(a=1.0)
    refused = rig.act("by_prior", None)  # its guard reads only the prior, which holds
    assert kinds(refused) == cannot("bump")
    assert reason(refused) == {"bump": OMITTED}
    assert rig.world.values() == {(CASE, "a"): 1.0, (CASE, "b"): 0.0}


# The role check does not reach the state check, and an empty update's prior is read as before.


def test_the_state_check_gives_the_same_result_whether_the_role_check_allows_or_refuses():
    roles = Roles({"boss": {"boss"}}, frozenset({("boss", "by_post", "s")}))
    allowed, refused = (
        Rig(8.0, roles).act("by_post", 4.0, "boss"),
        Rig(8.0, roles).act("by_post", 4.0, "any"),
    )
    assert "role check" not in [c for c, _, _ in allowed.refusals]
    assert "role check" in [c for c, _, _ in refused.refusals]
    state = lambda d: [r for r in d.refusals if r[0] == "state check"]
    assert state(allowed) == state(refused) == list(not_admissible("room_after"))


def test_a_guard_over_the_prior_of_a_fact_an_empty_update_writes_is_as_before_in_a_move_and_a_row():
    assert kinds(Rig(a=12.0).act("mute_prior")) == not_admissible("room_now_mute")
    assert isinstance(Rig(a=9.0).act("mute_prior"), ex.Permissible)
    assert isinstance(Rig(a=9.0).row("mute_prior"), ex.Permissible)
    assert kinds(Rig(a=12.0).row("mute_prior")) == not_admissible("room_now_mute")


def test_the_empty_update_action_is_listed_with_the_posterior_reason():
    refused = Rig().row("mute")
    assert kinds(refused) == cannot("room_after_mute")
    assert reason(refused) == {"room_after_mute": NO_POST}


# What a move update reads is read at the check, so a change to it is stale.


def test_a_fact_the_update_reads_and_the_guard_does_not_declare_goes_stale():
    rig = Rig(a=1.0)
    rig.act("by_two", 1.0, shock=Shock({(CASE, "b"): 50.0}))  # b changes after it was read
    assert rig.last["actuate.move_result"] is not None
    assert rig.last["actuate.move_result"].kind == "stale"
    assert rig.world.values()[(CASE, "a")] == 1.0


def test_a_fact_neither_the_update_reads_nor_the_guard_declares_does_not_make_a_move_stale():
    rig = Rig(a=1.0)
    rig.act("by_post", 1.0, shock=Shock({(CASE, "b"): 50.0}))  # the update of by_post reads a alone
    assert rig.last["actuate.move_result"].kind == "applied"
    assert rig.last["actuate.move_result"].written


def test_a_move_update_with_no_declared_reads_is_refused_at_assembly_naming_it():
    decl = game()
    bare = Updates(decl.updates.moves, writes=decl.updates.writes, reads={"bump": frozenset()})
    with pytest.raises(ValueError, match="the update 'plus_b' declares no facts it reads"):
        dataclasses.replace(decl, updates=bare)


# A write whose values need an omitted parameter.


@pytest.mark.parametrize("action", ["vals", "vals_post"])
def test_values_that_need_an_omitted_parameter_are_refused_at_the_check_with_no_raise(action):
    rig = Rig(a=1.0)
    refused = rig.act(action, None)
    assert refused.refusals[0][:2] == ("state check", (CANNOT,) * len(refused.refusals[0][1]))
    assert refused.refusals[0][2][0] == action
    assert reason(refused)[action] == OMITTED
    assert rig.world.values() == {(CASE, "a"): 1.0, (CASE, "b"): 0.0}


# What a row shows, and what is stale, follow what a guard declares it reads.


def test_rel_holds_the_facts_an_update_reads_only_for_an_action_whose_guard_reads_the_posterior():
    """Pins the reviewer's reading: a row is computed by the same checks (C-B5.4), so its relevant information
    shows what the verdict rests on. A posterior-reading guard rests on what the update reads; a prior-only guard
    on its own reads alone, though the same update runs at actuation."""
    decl = game()
    assert "b" in decl.rel("by_two")
    assert "b" not in decl.rel("reads_b")


def test_a_condition_that_reads_the_posterior_without_declaring_it_cannot_be_determined():
    refused = Rig().act("no_flag", 1.0)
    assert kinds(refused) == cannot("room_unflagged")
    assert reason(refused) == {"room_unflagged": ex.NO_POSTERIOR}
    listed = Rig().row("no_flag")
    assert kinds(listed) == cannot("room_unflagged")
    assert reason(listed) == {"room_unflagged": ex.NO_POSTERIOR}


def test_a_fact_the_update_reads_is_not_stale_where_the_guard_declares_only_the_prior():
    rig = Rig(a=1.0)
    rig.act("reads_b", 1.0, shock=Shock({(CASE, "b"): 50.0}))
    assert rig.last["actuate.move_result"].kind == "applied"
    assert rig.last["actuate.move_result"].written


# A write's scope is checked in a row as in an act.


def test_a_values_only_write_outside_the_scope_is_refused_the_same_in_an_act_and_a_row():
    acted, listed = Rig().act("vals_out", 1.0), Rig().row("vals_out")
    assert kinds(acted) == not_admissible("c")
    assert kinds(listed) == kinds(acted)


def test_a_values_only_write_within_the_scope_is_allowed_in_an_act_and_a_row():
    assert isinstance(Rig().act("vals_in", 1.0), ex.Permissible)
    assert isinstance(Rig().row("vals_in"), ex.Permissible)


def test_values_that_read_a_key_no_parameter_declares_are_a_code_failure_at_the_state_check():
    typo = Action("typo", frozenset({"by"}), ("s",), values=lambda p: {"a": p["tpyo"]})
    decl = GameDeclaration("typo", (typo,), tau, {"s": {"a"}})
    obs = {(CASE, "a"): ex.Read(1.0, 1, "rec", 0)}
    i = {"move": Act("typo", CASE, {"by": 1.0}), "positions": {CASE: Pos("s")}, "afforded": True}
    verdict = components.state_check(decl)({**i, "observation": obs})["verdict"]
    assert verdict.kinds == ("code failure",) and verdict.names == ("typo",)
    assert verdict.reasons == {"typo": "the game's code raised KeyError"}


def test_values_that_read_an_undeclared_key_are_a_code_failure_in_a_row_as_in_the_act():
    typo = Action("typo", frozenset({"by"}), ("s",), values=lambda p: {"a": p["tpyo"]})
    decl = GameDeclaration("typo", (typo,), tau, {"s": {"a"}})
    world = EmulatedWorld({(CASE, "a"): 1.0})
    binding = emulated_bind(
        decl,
        [Sensor("rec", world, procedure="emulated read")],
        Actuator(decl, world),
        components.Custodian(lambda i: Rig._who(i), None),
    )
    x = {"world": {}, "held": HeldState({CASE: Pos("s")})}
    (row,) = listing.evaluate(binding, x, "any").rows
    assert ("state check", ("code failure",), ("typo",)) in kinds(row.verdict)
