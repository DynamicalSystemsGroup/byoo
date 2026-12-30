"""A guard reads the prior state, the move's parameters and the posterior state, and nothing else (C-P2.6, C-B5.4, C-B5.9).

The planted game has three facts, ``a``, ``b`` and ``c``, and one action per input a guard may read: ``by_param``
(a guard over a parameter), ``by_post`` (over a posterior value), ``by_prior`` (over the prior), and ``mute``, which
writes ``a`` with no update (a guard over a fact it writes). A listing row has no parameters and no posterior state.
"""

from __future__ import annotations

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Pos, Shock
from functional.evaluate import Evaluator
from logical import components, listing
from logical.components import BASE
from logical.declarations import Action, Condition, GameDeclaration, Updates
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE = "k"
CANNOT = "cannot be determined"
NO_PARAMS = "a listing row has no parameters"
NO_POST = "a listing row has no posterior state"


def tau(action, at, p):
    return Pos("s")


def prior_a(x):
    return x.observation[(x.case, "a")].value < 10


GUARDS = {
    "by_param": Condition("small_haul", lambda x: x.param("by") <= 5, frozenset({"a"})),
    "by_post": Condition("room_after", lambda x: x.after("a") < 10, frozenset({"a"})),
    "by_prior": Condition("room_now", prior_a, frozenset({"a"})),
    "mute": Condition("room_after_mute", lambda x: x.after("a") < 10, frozenset({"a"})),
}


def game() -> GameDeclaration:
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
    return GameDeclaration(
        "guard inputs",
        (
            act("by_param", "bump"),
            act("by_post", "bump"),
            act("by_prior", "bump"),
            act("mute", None),
        ),
        tau,
        {"s": {"a"}},
        tuple(GUARDS.values()),
        updates=Updates({"bump": bump}, writes={"bump": frozenset({"a"})}),
    )


class Rig:
    def __init__(self, a: float = 1.0) -> None:
        self.decl = game()
        self.world = EmulatedWorld({(CASE, "a"): a})
        self.binding = emulated_bind(
            self.decl,
            [Sensor("rec", self.world)],
            Actuator(self.decl, self.world),
            components.Custodian(lambda i: self._who(i), None, None),
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": {}, "held": HeldState({CASE: Pos("s")})}

    @staticmethod
    def _who(i):
        stop = ex.ended(i["after"])
        who = ex.Who(i["credential"], ("boss",) if i["credential"] == "boss" else ())
        return {"actor": None if stop else who, "verdict": stop or ex.ALLOWED}

    def act(self, action, by=1.0, credential="any"):
        given = {
            "request": {"credential": credential, "draft": Act(action, CASE, {"by": by})},
            "disturbance input": {"disturbance": Shock()},
        }
        _, v = self.ev.resolve(
            self.x, given
        )  # a permissible act writes the world: a test acts once on a rig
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


def cannot(name):
    return (("state check", (CANNOT,), (name,)),)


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
