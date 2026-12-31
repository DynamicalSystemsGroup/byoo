"""A guard answers true, false or cannot be determined, with an optional reason (C-P2.5, C-K2.8, C-B5.9, C-B5.24).

With no handler a MUST guard that cannot be determined refuses as cannot be determined and a SHOULD warns, each
naming the reason where there is one. A binding may name a handler, which receives the action, the guard and the
reason and answers refuse, warn, hold or allow; a move it would let land past a MUST guard that was not true is
refused as cannot be determined. The handler is the binding's: the declaration names none.
"""

from __future__ import annotations

import dataclasses

import pytest
from contract_examples.review_desk import Desk, desk, reasons, refusals, warnings
from functional.base import Act, Pos
from logical import components
from logical.declarations import Action, Condition, GameDeclaration, Undetermined, Updates

OUTSTANDING = {("m1", "reports"): ("accept", None)}
SETTLED = {("m1", "reports"): ("accept", "accept")}
CANNOT = "cannot be determined"
UNDETERMINED = (("state check", (CANNOT,), ("reports_settled",)),)


def tau(action, at, p):
    return Pos("s")


def game(answer) -> GameDeclaration:
    actions = (
        Action("must", at=("s",), guards=(("MUST", "c"),)),
        Action("should", at=("s",), guards=(("SHOULD", "c"),)),
    )
    return GameDeclaration(
        "guard game", actions, tau, conditions=(Condition("c", lambda x: answer),)
    )


def check(answer, action, handler=None):
    d = game(answer)
    i = {"move": Act(action, "k"), "positions": {"k": Pos("s")}, "afforded": True}
    return components.state_check(d, handler)(i)["verdict"]


def handler_answering(says, seen=None):
    def handle(act, guard, reason):
        if seen is not None:
            seen.append((act.action, guard, reason))
        return says

    return handle


@pytest.mark.parametrize(
    "answer, reason", [(None, None), (Undetermined(), None), (Undetermined("why"), "why")]
)
def test_with_no_handler_a_must_refuses_as_cannot_be_determined_naming_the_reason(answer, reason):
    v = check(answer, "must")
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    assert dict(v.reasons) == ({} if reason is None else {"c": reason})


@pytest.mark.parametrize(
    "answer, reason", [(None, None), (Undetermined(), None), (Undetermined("why"), "why")]
)
def test_with_no_handler_a_should_warns_naming_the_reason(answer, reason):
    v = check(answer, "should")
    assert (v.status, v.warnings) == ("allowed", ((CANNOT, "c"),))
    assert dict(v.reasons) == ({} if reason is None else {"c": reason})


def test_a_true_and_a_false_answer_have_no_reason_and_cannot_be_determined_is_neither():
    assert check(True, "must").status == "allowed"
    assert check(False, "must").kinds == ("not admissible",)
    assert check(False, "should").warnings == (("not met", "c"),)
    with pytest.raises(TypeError):
        bool(Undetermined("why"))
    assert Undetermined("why") != Undetermined() and Undetermined("a") == Undetermined("a")


def test_a_handler_receives_the_action_the_guard_and_the_reason_only_when_undetermined():
    seen: list = []
    check(Undetermined("why"), "must", handler_answering("refuse", seen))
    check(None, "should", handler_answering("warn", seen))
    check(True, "must", handler_answering("refuse", seen))
    check(False, "should", handler_answering("refuse", seen))
    assert seen == [("must", ("MUST", "c"), "why"), ("should", ("SHOULD", "c"), None)]


def test_a_handler_that_refuses_refuses_the_move_under_a_must_and_a_should():
    for action, strength in (("must", "MUST"), ("should", "SHOULD")):
        v = check(Undetermined("why"), action, handler_answering("refuse"))
        assert (v.status, v.kinds, v.names, dict(v.reasons)) == (
            "refused",
            (CANNOT,),
            ("c",),
            {"c": "why"},
        ), strength


def test_a_handler_that_warns_leaves_a_should_warned_and_a_must_refused():
    should = check(None, "should", handler_answering("warn"))
    assert (should.status, should.warnings) == ("allowed", ((CANNOT, "c"),))
    must = check(None, "must", handler_answering("warn"))
    assert (must.status, must.kinds, must.warnings) == ("refused", (CANNOT,), ((CANNOT, "c"),))


def test_a_handler_that_holds_the_move_for_a_person_refuses_it_as_cannot_be_determined_under_both_strengths():
    for action in ("must", "should"):
        v = check(Undetermined("why"), action, handler_answering("hold"))
        assert (v.status, v.kinds, v.names, dict(v.reasons)) == (
            "refused",
            (CANNOT,),
            ("c",),
            {"c": "why"},
        )


def test_a_handler_that_would_let_a_move_through_past_a_must_that_was_not_true_is_refused():
    v = check(Undetermined("why"), "must", handler_answering("allow"))
    assert (v.status, v.kinds, v.names, dict(v.reasons)) == (
        "refused",
        (CANNOT,),
        ("c",),
        {"c": "why"},
    )
    should = check(Undetermined("why"), "should", handler_answering("allow"))
    assert (should.status, should.warnings) == (
        "allowed",
        (),
    )  # the handler's answer stands under a SHOULD


def test_the_declaration_names_no_handler_and_one_game_assembles_under_every_binding():
    names = {f.name for f in dataclasses.fields(GameDeclaration)}
    assert not {n for n in names if "handl" in n.lower()}
    d = game(None)
    for h in (None, handler_answering("refuse"), handler_answering("hold")):
        components.filling(d, h)


def test_a_binding_names_the_handler_and_the_desk_is_played_under_it():
    seen: list = []
    d = Desk(OUTSTANDING, handler=handler_answering("hold", seen))
    v = d.resolve("ed", "decide")
    assert refusals(v) == (("state check", (CANNOT,), ("reports_settled",)),)
    assert reasons(v) == {"reports_settled": "a report is outstanding"}
    assert seen == [("decide", ("MUST", "reports_settled"), "a report is outstanding")]
    assert d.world.values() == OUTSTANDING and d.x["held"].sigma["m1"] == Pos("review")
    assert not refusals(Desk(SETTLED, handler=handler_answering("hold")).resolve("ed", "decide"))
    for says in ("warn", "allow"):  # a MUST is refused whatever a handler would let through
        w = Desk(OUTSTANDING, handler=handler_answering(says))
        assert refusals(w.resolve("ed", "decide")) == UNDETERMINED
        assert w.world.values() == OUTSTANDING and w.x["held"].sigma["m1"] == Pos("review")
    warned = Desk(OUTSTANDING, handler=handler_answering("warn")).resolve("ed", "advise")
    assert not refusals(warned) and warnings(warned) == ((CANNOT, "reports_settled"),)
    assert desk().conditions == Desk(OUTSTANDING).decl.conditions


def strict_check(fn, strength, handler=None):
    actions = (Action("act", at=("s",), guards=((strength, "c"),)),)
    d = GameDeclaration("strict game", actions, tau, conditions=(Condition("c", fn),))
    i = {"move": Act("act", "k"), "positions": {"k": Pos("s")}, "afforded": True}
    return components.state_check(d, handler)(i)["verdict"]


RAISED = [RuntimeError, ValueError, KeyError, ZeroDivisionError]


def failing(kind):
    def fn(x):
        raise kind("boom")

    return fn


@pytest.mark.parametrize("kind", RAISED)
def test_a_must_guard_that_raises_refuses_as_cannot_be_determined_naming_the_failure(kind):
    v = strict_check(failing(kind), "MUST")
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    assert f"the condition failed: {kind.__name__}:" in dict(v.reasons)["c"]


@pytest.mark.parametrize("kind", RAISED)
def test_a_should_guard_that_raises_warns_naming_the_failure(kind):
    v = strict_check(failing(kind), "SHOULD")
    assert (v.status, v.warnings) == ("allowed", ((CANNOT, "c"),))
    assert f"the condition failed: {kind.__name__}:" in dict(v.reasons)["c"]


def forecast_check(strength, forecast, fn):
    actions = (Action("act", at=("s",), guards=((strength, "c"),)),)
    cond = Condition("c", fn, forecast=frozenset({"f"}), over=1)
    d = GameDeclaration(
        "forecast game", actions, tau, conditions=(cond,), updates=Updates(forecast=forecast)
    )
    i = {"move": Act("act", "k"), "positions": {"k": Pos("s")}, "afforded": True}
    return components.state_check(d)(i)["verdict"]


def refused_or_warned(v, strength):
    if strength == "MUST":
        assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    else:
        assert (v.status, v.warnings) == ("allowed", ((CANNOT, "c"),))


@pytest.mark.parametrize("strength", ["MUST", "SHOULD"])
def test_a_forecast_that_raises_makes_the_guard_cannot_be_determined_naming_the_forecast(strength):
    def forecast(state, interval):
        raise ValueError("no model")

    v = forecast_check(strength, forecast, lambda x: True)
    assert "the forecast failed: ValueError: no model" in dict(v.reasons)["c"]
    refused_or_warned(v, strength)
    assert "forecasts" not in v.reads


@pytest.mark.parametrize("strength", ["MUST", "SHOULD"])
def test_a_condition_that_raises_after_its_forecast_ran_names_the_condition(strength):
    def condition(x):
        raise ValueError("bad")

    v = forecast_check(strength, lambda state, interval: {"f": 1}, condition)
    reason = dict(v.reasons)["c"]
    assert "the condition failed: ValueError" in reason
    assert "forecast failed" not in reason
    refused_or_warned(v, strength)
    assert "c" in v.reads["forecasts"]


@pytest.mark.parametrize("strength", ["MUST", "MUST NOT"])
@pytest.mark.parametrize("answer", ["no", 1, 0, "", []])
def test_a_malformed_answer_cannot_be_determined_under_must_and_must_not(strength, answer):
    v = strict_check(lambda x: answer, strength)
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    assert repr(answer) in dict(v.reasons)["c"]


@pytest.mark.parametrize(
    "strength, answer, status",
    [
        ("MUST", True, "allowed"),
        ("MUST", False, "refused"),
        ("MUST NOT", False, "allowed"),
        ("MUST NOT", True, "refused"),
    ],
)
def test_a_true_or_false_answer_behaves_as_before(strength, answer, status):
    v = strict_check(lambda x: answer, strength)
    assert v.status == status
    assert CANNOT not in getattr(v, "kinds", ())


class Unprintable(Exception):
    def __str__(self):
        raise RuntimeError("no text")


class Unshowable:
    def __repr__(self):
        raise RuntimeError("no repr")


def test_a_guard_raising_an_exception_that_cannot_be_printed_is_still_cannot_be_determined():
    def raising(x):
        raise Unprintable()

    must = strict_check(raising, "MUST")
    assert (must.status, must.kinds, must.names) == ("refused", (CANNOT,), ("c",))
    assert "Unprintable" in dict(must.reasons)["c"]
    should = strict_check(raising, "SHOULD")
    assert (should.status, should.warnings) == ("allowed", ((CANNOT, "c"),))
    assert "Unprintable" in dict(should.reasons)["c"]


@pytest.mark.parametrize("strength", ["MUST", "MUST NOT"])
def test_a_malformed_answer_that_cannot_be_shown_is_still_cannot_be_determined(strength):
    v = strict_check(lambda x: Unshowable(), strength)
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    assert "Unshowable" in dict(v.reasons)["c"]


class Exotic:
    """An answer whose ``__class__`` cannot be read: the type check of a guard's answer must not raise on it."""

    @property
    def __class__(self):
        raise RuntimeError("no class")


class Interrupting:
    """An answer whose ``__class__`` raises a BaseException: nothing reads it, so nothing is caught or escapes."""

    @property
    def __class__(self):
        raise KeyboardInterrupt


@pytest.mark.parametrize("strength", ["MUST", "MUST NOT"])
def test_an_answer_whose_class_raises_an_interrupt_is_still_cannot_be_determined(strength):
    v = strict_check(lambda x: Interrupting(), strength)
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))


@pytest.mark.parametrize("strength", ["MUST", "MUST NOT"])
def test_an_answer_whose_class_cannot_be_read_is_still_cannot_be_determined(strength):
    v = strict_check(lambda x: Exotic(), strength)
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    assert "Exotic" in dict(v.reasons)["c"]


class Disguised:
    """An answer that says its class is ``bool``: only its real type counts."""

    @property
    def __class__(self):
        return bool


@pytest.mark.parametrize("strength", ["MUST", "MUST NOT"])
def test_an_answer_that_claims_to_be_a_bool_is_not_believed(strength):
    v = strict_check(lambda x: Disguised(), strength)
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    assert "Disguised" in dict(v.reasons)["c"]


class DisguisedUndetermined:
    """An answer that says its class is ``Undetermined``: only its real type counts."""

    @property
    def __class__(self):
        return Undetermined


@pytest.mark.parametrize("strength", ["MUST", "MUST NOT"])
def test_an_answer_that_claims_to_be_undetermined_is_not_believed(strength):
    v = strict_check(lambda x: DisguisedUndetermined(), strength)
    assert (v.status, v.kinds, v.names) == ("refused", (CANNOT,), ("c",))
    assert "DisguisedUndetermined" in dict(v.reasons)["c"]


NAMELESS = {"on": False}


class Nameless(type):
    @property
    def __name__(cls):
        if NAMELESS["on"]:
            raise RuntimeError("no name")
        return "Nameless"


class NamelessError(Exception, metaclass=Nameless):
    def __str__(self):
        raise RuntimeError("no text")


class NamelessAnswer(metaclass=Nameless):
    def __repr__(self):
        raise RuntimeError("no repr")


def raises_nameless(x):
    raise NamelessError()


@pytest.mark.parametrize("guard", [raises_nameless, lambda x: NamelessAnswer()])
def test_a_reason_whose_type_name_cannot_be_read_is_still_cannot_be_determined(guard):
    NAMELESS["on"] = True
    try:
        v = strict_check(guard, "MUST")
    finally:
        NAMELESS["on"] = False
    assert (v.status, v.kinds) == ("refused", (CANNOT,))


def test_an_interrupt_raised_while_showing_a_failure_is_not_swallowed():
    class Interrupting(Exception):
        def __str__(self):
            raise KeyboardInterrupt

    def raising(x):
        raise Interrupting()

    with pytest.raises(KeyboardInterrupt):
        strict_check(raising, "MUST")
