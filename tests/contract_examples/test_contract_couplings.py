"""The coupling slot played against its contract (C-K7.1 to C-K7.8): an oracle in a slot that answers a condition.

One case, ``k``, at the stage ``s``. The action ``open`` carries a MUST guard on the condition ``cleared``, which
observes the kinds ``pressure`` and ``latched`` and, where the game is built with ``posterior=True``, reads the posterior
state; ``advise`` carries a SHOULD guard on it. ``fill`` writes ``level`` through a move update that gives nothing,
under a MUST guard on ``level_ok``, which reads the posterior state. ``three`` carries MUST guards on ``c1`` to ``c3``.
Each condition's own function cannot be determined, with its own reason, so a guard that reads its coupling's answer is
told apart from one that does not. A coupling declares the facts it reads, by name, each with a schema, and the schema
of its answer; a stub stands for what answers. Every expected result comes from the clauses, never the code.
"""

from __future__ import annotations

import http.client  # noqa: F401  its import loads the name resolver, whose error is read by its name below
from collections.abc import Mapping
from dataclasses import replace

import pytest
from functional import byoo
from functional.base import Act, HeldState, Pos, Read, UnknownFact
from logical import components, resolution
from logical.declarations import (
    Action,
    Condition,
    Coupling,
    GameDeclaration,
    Undetermined,
    Updates,
    with_declared_reads,
)

CASE, STAGE, CANNOT = "k", "s", "cannot be determined"
READINGS = {"pressure": 3.0, "latched": True}
NAME = "cleared by the plan"
GONE = "an unknown fact: no record of 'pressure'"
NO_LEVEL = "an unknown fact: no record of 'level'"


def real(v: object) -> bool:
    return isinstance(v, float)


def flag(v: object) -> bool:
    return isinstance(v, bool)


def three_valued(v: object) -> bool:
    """The answer's schema: true, false or cannot be determined, with or without a reason."""
    return v is None or isinstance(v, bool | Undetermined)


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    return Pos(STAGE)


class Stub:
    """What answers: it records each call's arguments, then answers as told, or raises what it is told."""

    def __init__(self, says: object = True) -> None:
        self.says, self.calls = says, []

    def __call__(self, *args: object, **kwargs: object) -> object:
        self.calls.append((args, kwargs))
        if isinstance(self.says, BaseException):
            raise self.says
        return self.says


def coupling(fn, name=NAME, condition="cleared", facts=None, answer=three_valued) -> Coupling:
    facts = {"pressure": real} if facts is None else facts
    return Coupling(name, condition, facts, answer, fn)


def game(
    *couplings: Coupling, off: tuple[str, ...] = (), shape=None, fn=None, posterior=False
) -> GameDeclaration:
    own = Undetermined("the condition's own function")
    no = fn or (lambda x: own)  # the function a coupling's answer stands in for
    conditions = (
        Condition("cleared", no, frozenset({"pressure", "latched"}), posterior=posterior),
        Condition("level_ok", no, frozenset({"level"}), posterior=True),
        *(Condition(c, no, frozenset({"latched"})) for c in ("c1", "c2", "c3")),
    )
    actions = (
        Action("open", at=(STAGE,), guards=(("MUST", "cleared"),)),
        Action("advise", at=(STAGE,), guards=(("SHOULD", "cleared"),)),
        Action(
            "fill",
            at=(STAGE,),
            wr=frozenset({"level"}),
            guards=(("MUST", "level_ok"),),
            update="fill",
        ),
        Action("three", at=(STAGE,), guards=tuple(("MUST", c) for c in ("c1", "c2", "c3"))),
    )
    updates = Updates(
        {"fill": lambda state, p, t: {}},
        writes={"fill": frozenset({"level"})},
        reads={"fill": frozenset()},
    )
    return GameDeclaration(
        "coupled gate",
        actions,
        tau,
        {STAGE: {"level"}},
        conditions,
        off=off,
        updates=updates,
        shape=shape or {},
        couplings=couplings,
    )


def check(d: GameDeclaration, action: str, readings: Mapping = READINGS, row: bool = False):
    def read(v):
        return v if isinstance(v, Read) else Read(v, 1, "records", 0, "records lookup")

    obs = {(CASE, k): read(v) for k, v in readings.items()}
    i = {"move": Act(action, CASE), "positions": {CASE: Pos(STAGE)}, "afforded": True, "row": row}
    return components.state_check(d)(i | {"observation": obs})["verdict"]


# C-K7.1: facts in by declared name, among those the condition may read; one declared condition.


def test_a_coupling_reads_only_its_declared_facts_by_name_among_those_its_condition_reads():
    stub = Stub(True)
    assert check(game(coupling(stub)), "open").status == "allowed"
    # exactly its declared fact, and not ``latched``, which the condition observes too
    assert stub.calls == [(({"pressure": 3.0},), {})]
    with pytest.raises(ValueError, match=f"{NAME!r}.*'depth'"):
        game(coupling(stub, facts={"depth": real}))
    with pytest.raises(ValueError, match=f"{NAME!r}.*'nowhere'"):
        game(coupling(stub, condition="nowhere"))


# C-K7.2: one answer per call, three-valued, or a typed failure.


@pytest.mark.parametrize(
    "says, kinds, reasons",
    [
        (True, (), {}),
        (False, ("not admissible",), {}),
        (None, (CANNOT,), {}),
        (Undetermined(), (CANNOT,), {}),
        (Undetermined("the plan is not filed"), (CANNOT,), {"cleared": "the plan is not filed"}),
        ("yes", ("malformed answer",), None),
        (RuntimeError("broken"), ("code failure",), None),
    ],
)
def test_each_answer_reaches_the_guard_as_given_and_each_failure_as_its_type(says, kinds, reasons):
    v = check(game(coupling(Stub(says))), "open")
    assert v.kinds == kinds
    if reasons is not None:
        assert dict(v.reasons) == reasons


# C-K7.3: an unknown fact never counts as false.


def test_an_unknown_fact_is_given_as_cannot_be_determined_and_that_answer_is_never_read_as_false():
    stub = Stub(Undetermined())
    v = check(game(coupling(stub, condition="level_ok", facts={"level": real})), "fill")
    assert [len(args) for args, _ in stub.calls] == [1]
    ((given,), _) = stub.calls[0]
    assert set(given) == {"level"} and isinstance(given["level"], Undetermined)
    assert v.kinds == (CANNOT,)  # never not admissible
    unseen = Stub(True)
    check(game(coupling(unseen)), "open", readings={"latched": True})
    assert [isinstance(args[0]["pressure"], Undetermined) for args, _ in unseen.calls] == [True]


def echo(fact: str) -> Coupling:
    """A coupling that answers with the fact it was given: its guard's result is what its fact reads as."""
    return coupling(lambda facts: facts[fact], condition="level_ok", facts={fact: real})


@pytest.mark.parametrize("row", [False, True])
def test_a_couplings_fact_is_read_as_its_condition_reads_it_one_read_one_result(row):
    """C-P2.6: a posterior fact unknown, or a posterior a row lacks, is cannot be determined with its reason."""
    own = check(game(fn=lambda x: x.after("level")), "fill", row=row)
    coupled = check(game(echo("level")), "fill", row=row)
    assert (coupled.kinds, dict(coupled.reasons)) == (own.kinds, dict(own.reasons))
    assert coupled.kinds == (CANNOT,)


@pytest.mark.parametrize("posterior", [False, True])
@pytest.mark.parametrize(
    "reading, reason",
    [
        (Read(UnknownFact(GONE), 0, "records", 0, "records lookup"), GONE),
        ("high", None),
    ],
)
def test_an_absent_or_wrongly_shaped_fact_goes_to_the_coupling_as_cannot_be_determined(
    reading, reason, posterior
):
    """C-K7.3 and 6.1 (c): the fact goes to the coupling as cannot be determined with its reason, the posterior read or
    not, and the coupling's answer is the guard's. C-K2.3: a shape reason names the fact and the shape found, not the value."""
    stub = Stub(True)
    d = game(coupling(stub), shape={"pressure": float}, posterior=posterior)
    coupled = check(d, "open", {"pressure": reading, "latched": True})
    assert [set(args[0]) for args, _ in stub.calls] == [{"pressure"}]
    given = stub.calls[0][0][0]["pressure"]
    assert isinstance(given, Undetermined), given
    if reason:
        assert given.reason == reason
    else:
        assert "'pressure'" in given.reason and "str" in given.reason and "high" not in given.reason
    assert (coupled.status, coupled.kinds) == ("allowed", ())


@pytest.mark.parametrize("shape", [None, {"pressure": float}])
@pytest.mark.parametrize("coupled", [False, True])
def test_an_absent_record_is_the_unknown_mark_at_the_source_and_its_guard_cannot_be_determined(
    coupled, shape
):
    """C-P2.6: the declared reads give a record the world does not hold as the unknown mark, with token 0 and its
    reason. A guard reading it cannot be determined with that reason, a shape declared or not; a coupled guard's
    coupling is given it as cannot be determined with the reason, and its answer is the guard's (C-K7.3)."""
    couplings = (coupling(lambda facts: facts["pressure"]),) if coupled else ()
    d = game(*couplings, shape=shape)
    world = {(CASE, "latched"): (True, 1)}
    i = {"move": Act("open", CASE), "held": HeldState({CASE: Pos(STAGE)}), "world": world}
    seen = with_declared_reads(lambda i: {"observation": {}}, d, "records")(i)["observation"]
    assert (seen[(CASE, "pressure")].value, seen[(CASE, "pressure")].token) == (
        UnknownFact(GONE),
        0,
    )
    v = check(d, "open", {k: r for (_, k), r in seen.items()})
    assert (v.kinds, dict(v.reasons)) == ((CANNOT,), {"cleared": GONE})


@pytest.mark.parametrize("coupled", [False, True])
@pytest.mark.parametrize("posterior", [True, False])
def test_a_fact_the_move_overwrites_is_read_on_the_posterior_as_the_moves_value(posterior, coupled):
    """C-P2.6, C-K2.3, C-K7.3: ``fill`` gives ``level`` 2.0 over a record of the wrong shape. A guard reading the
    posterior reads the move's value, found admissible, and is met; one reading the prior state reads the record:
    cannot be determined with the shape reason, which names the fact and the shape found, not the value."""
    stub = Stub(True)
    d = game(
        *([coupling(stub, condition="level_ok", facts={"level": real})] if coupled else []),
        shape={"level": float},
        fn=lambda x: x.after("level") == 2.0,
    )
    level_ok = replace(d.condition("level_ok"), posterior=posterior)
    d = replace(
        d,
        conditions=tuple(level_ok if c.name == "level_ok" else c for c in d.conditions),
        updates=replace(d.updates, moves={"fill": lambda state, p, t: {"level": 2.0}}),
    )
    v = check(d, "fill", {"level": "high"})
    seen = stub.calls[0][0][0]["level"] if coupled else None
    if posterior:
        assert (v.status, v.kinds) == ("allowed", ())
        assert seen == (2.0 if coupled else None)
    else:
        assert v.kinds == (() if coupled else (CANNOT,))
        why = seen.reason if coupled else v.reasons["level_ok"]
        assert "'level'" in why and "str" in why and "high" not in why


@pytest.mark.parametrize(
    "reading, reason",
    [
        (True, None),
        (Read(UnknownFact(NO_LEVEL), 0, "records", 0, "records lookup"), NO_LEVEL),
    ],
)
def test_a_posterior_guards_read_of_the_prior_of_a_fact_the_move_writes_is_as_before(
    reading, reason
):
    """C-P2.6: a guard that reads the posterior reads the prior of ``level`` as before, though ``fill`` gives it 2.0.
    C-K2.3: a record of the wrong shape cannot be determined, naming the fact and the shape found, not the value; an
    absent record under a declared shape is an unknown fact."""
    d = game(
        shape={"level": float}, fn=lambda x: x.after("level") >= x.observation[CASE, "level"].value
    )
    d = replace(d, updates=replace(d.updates, moves={"fill": lambda state, p, t: {"level": 2.0}}))
    v = check(d, "fill", {"level": reading})
    assert v.kinds == (CANNOT,)
    why = v.reasons["level_ok"]
    if reason:
        assert why == reason
    else:
        assert "'level'" in why and "bool" in why and "True" not in why


def test_a_conditions_own_function_is_never_called_while_a_coupling_answers_it():
    called = []
    v = check(game(coupling(Stub(True)), fn=lambda x: called.append(x)), "open")
    assert (v.status, called) == ("allowed", [])


# C-K7.4: a declared schema for each fact and for the answer.


def test_a_declaration_with_no_schema_for_a_fact_or_for_the_answer_is_refused_naming_the_coupling():
    with pytest.raises(ValueError, match=f"{NAME!r}.*'pressure'.*no schema"):
        game(coupling(Stub(), facts={"pressure": None}))
    with pytest.raises(ValueError, match=f"{NAME!r}.*answer.*no schema"):
        game(coupling(Stub(), answer=None))


# C-K7.5: a typed failure, as C-B2.5 types an oracle's.


@pytest.mark.parametrize(
    "says, kind", [("yes", "malformed answer"), (RuntimeError("broken"), "code failure")]
)
def test_a_failure_refuses_a_must_and_warns_a_should_with_its_type_naming_the_coupling(says, kind):
    must = check(game(coupling(Stub(says))), "open")
    assert (must.status, must.kinds, must.names) == ("refused", (kind,), (NAME,))
    should = check(game(coupling(Stub(says))), "advise")
    assert (should.status, should.warnings) == ("allowed", ((kind, NAME),))


# The resolver's error, for a name that will not resolve.
UNRESOLVED = next(c for c in OSError.__subclasses__() if c.__name__ == "gaierror")


@pytest.mark.parametrize(
    "failure", [TimeoutError("late"), ConnectionError("gone"), UNRESOLVED(8, "no name")]
)
def test_what_answers_and_times_out_or_cannot_be_reached_gives_cannot_be_determined(failure):
    stub = Stub(failure)
    v = check(game(coupling(stub)), "open")
    assert (len(stub.calls), v.kinds, v.names) == (1, (CANNOT,), ("cleared",))


@pytest.mark.parametrize(
    "fault", [{"answer": "the-secret-value"}, {"facts": ("the-secret-value",)}]
)
def test_a_malformed_declaration_is_a_conformance_finding_naming_the_coupling_and_no_value(fault):
    with pytest.raises(ValueError, match=f"{NAME!r}.*malformed") as found:
        game(coupling(Stub(), **fault))
    assert "the-secret-value" not in str(found.value)


def test_two_couplings_answering_one_condition_are_refused_naming_both():
    with pytest.raises(ValueError, match="'a'.*'b'.*'cleared'"):
        game(coupling(Stub(True), name="a"), coupling(Stub(False), name="b"))


def test_an_answer_of_the_three_values_outside_its_declared_schema_is_a_malformed_answer():
    v = check(game(coupling(Stub(None), answer=lambda v: isinstance(v, bool))), "open")
    assert (v.status, v.kinds, v.names) == ("refused", ("malformed answer",), (NAME,))


# C-K7.6: one coupling's failure does not stop the others.


def test_one_couplings_failure_does_not_stop_the_others():
    stubs = Stub(False), Stub(RuntimeError("broken")), Stub(Undetermined("late"))
    names = ("first", "second", "third")
    slot = (
        coupling(s, n, c, {"latched": flag}) for s, n, c in zip(stubs, names, ("c1", "c2", "c3"))
    )
    v = check(game(*slot), "three")
    assert [len(s.calls) for s in stubs] == [1, 1, 1]
    assert (v.kinds, v.names) == (
        ("not admissible", "code failure", CANNOT),
        ("c1", "second", "c3"),
    )


# C-K7.7: no reach to an actuator.


def test_a_coupling_is_given_its_facts_alone_and_its_answer_has_no_wire_of_its_own():
    stub = Stub(True)
    with_slot, without = game(coupling(stub)), game()
    check(with_slot, "open")
    # one argument, the facts by name: no actuator and no system of record
    assert stub.calls == [(({"pressure": 3.0},), {})]
    # the answer is read inside the state check, whose one output is the guard's verdict (C-P2.5)
    block = next(b for b in resolution.BLOCKS if b.name == "state check")
    assert [p.name for p in block.outputs] == ["verdict"]
    one, other = components.filling(with_slot), components.filling(without)
    assert (one.base, set(one.fills), one.off) == (other.base, set(other.fills), other.off)


# C-K7.8: the six joins are not couplings of this slot.


def assembled(d: GameDeclaration) -> object:
    try:
        f = components.filling(d)
    except Exception as refused:  # noqa: BLE001  the refusal is the outcome compared
        return type(refused).__name__, str(refused)
    return dict(f.base.couplings), f.off


def test_a_coupling_in_the_slot_adds_no_join_and_changes_no_refusal_of_the_matrix():
    slot = (coupling(Stub()),)
    assert assembled(game(*slot)) == assembled(game())
    assert assembled(game())[0] == dict(byoo.COUPLINGS)  # M-1's six kinds, and no seventh
    for join in byoo.COUPLINGS:
        assert assembled(game(*slot, off=(join,))) == assembled(game(off=(join,)))
