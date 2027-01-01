"""Every example game, swept: a draft that holds a value no draft should is refused or resolved, never raised.

The games are read from the declarations, so a new one is swept too: every function of ``logical.examples`` that
gives a game with no argument, bound to the emulated world, and every functional example's rig beside the board of
its reduced declarations, on the rig's own records where it declares them. ``placement.verification`` takes an
argument and is not swept; it declares no ledger and no metric. Each write action of a game gives a base draft, at a
case held at a stage it is afforded at, with a value for each parameter. Each value of :data:`POISONS` goes into each
field of each base draft: the action, the case, the identity, the parameters whole (and the declared names whose
entries raise), one more parameter key, each parameter's value (also under an action the game does not declare, so
that the order of intake's checks shows), and inside that value. Each draft is sent by
an actor the game verifies and by one it does not, so a move can pass intake and one is refused after it.
Where the declarations give a metric, each draft is also the candidate of the expected-metric execute, added to the
game.

The sweep asserts only the contract's promise. Nothing raises out of resolve. A field of the draft's form, and a value
Log cannot hash in a game that logs its moves, is a malformed draft (C-B5.6, C-B5.29, C-B3.4); every refusal is of a
kind the contracts name. The two layers agree on every port where both exist, the measure inputs' questions only on
whether they are given, since their form is the rig's own in the functional game.
"""

from __future__ import annotations

import importlib
import inspect
import math
import pkgutil
from collections.abc import Iterable, Mapping
from dataclasses import fields, is_dataclass, replace

import functional.examples as fexamples
import logical.examples as lexamples
import pytest
from functional import base as ex
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, Permissible, Pos, Refusal, Shock, Who
from functional.evaluate import Evaluator
from logical import components, listing, oracles
from logical.components import BASE
from logical.declarations import GameDeclaration, Updates
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor
from test_logical_world_updates import START, Rig, bump_a


class Keys(Mapping):
    """Parameters with one more key, of any type."""

    def __init__(self, params: Mapping, key: object) -> None:
        self.params, self.key = params, key

    def __getitem__(self, k: object) -> object:
        return self.params.get(k, 1) if isinstance(k, str) else 1

    def __iter__(self):
        return iter([*self.params, self.key])

    def __len__(self) -> int:
        return len(self.params) + 1


class Raising(Mapping):
    """A mapping with the given keys, whose entries raise when read."""

    def __init__(self, keys: Iterable) -> None:
        self.keys_ = list(keys)

    def __getitem__(self, k: object) -> object:
        return 1 / 0

    def __iter__(self):
        return iter(self.keys_)

    def __len__(self) -> int:
        return len(self.keys_)


def nested(n: int) -> list:
    """A value nested ``n`` deep."""
    v: list | int = 0
    for _ in range(n):
        v = [v]
    return v


CYCLE: list = []
CYCLE.append(CYCLE)
POISONS = {
    "no canonical form": object(),
    "a list key": Keys({}, ["k"]),
    "nan": float("nan"),
    "inf": float("inf"),
    "-inf": float("-inf"),
    "65 deep": nested(65),
    "3000 deep": nested(3000),
    "cyclic": CYCLE,
    "entries that raise": Raising(["k"]),
}
FORM = ("action", "case", "identity", "params", "key")
"""The fields of the draft's form; a value or a value inside one is of its content."""
FA1_PORTS = {"metric evaluation.processed"}
"""The ports the reduced resolution adds to the functional one's (FA-1); every other port is compared."""
FORM_PORTS = {"measure inputs.questions"}
"""The port whose form is the base's in one layer and the rig's own in the other (the game's): compared as given or
not."""


def alike(a: object, b: object) -> bool:
    """Equal, or equal with each NaN a measure computed from the NaN given read as the same NaN."""

    def plain(v: object) -> object:
        if is_dataclass(v) and not isinstance(v, type):
            v = (type(v).__name__, *(getattr(v, f.name) for f in fields(v) if f.compare))
        if isinstance(v, Mapping):
            return sorted((repr(k), plain(x)) for k, x in v.items())
        if isinstance(v, tuple | list):
            return [plain(x) for x in v]
        return "nan" if isinstance(v, float) and math.isnan(v) else v

    return a == b or plain(a) == plain(b)


def declarations():
    """Every game a function of ``logical.examples`` gives with no argument, by module and function."""
    for m in pkgutil.iter_modules(lexamples.__path__):
        mod = importlib.import_module(f"logical.examples.{m.name}")
        for name, f in inspect.getmembers(mod, inspect.isfunction):
            sig = inspect.signature(f, eval_str=True)
            gives = sig.return_annotation is GameDeclaration
            bare = all(p.default is not p.empty for p in sig.parameters.values())
            if f.__module__ == mod.__name__ and gives and bare:
                yield f"{m.name}.{name}", f


GAMES = dict(declarations())


def rigs():
    """Each functional example's rig, with the module of its reduced declarations, by module name."""
    for m in pkgutil.iter_modules(fexamples.__path__):
        mod = importlib.import_module(f"functional.examples.{m.name}")
        found = [
            c
            for _, c in inspect.getmembers(mod, inspect.isclass)
            if c.__module__ == mod.__name__ and hasattr(c, "identify")
        ]
        if found and hasattr(
            reduced := importlib.import_module(f"logical.examples.{m.name}"), "board"
        ):
            yield m.name, (mod, found[0], reduced)


RIGS = dict(rigs())


def test_the_sweep_finds_every_example_game_and_rig():
    assert len(GAMES) >= 16 and len(RIGS) >= 6, (sorted(GAMES), sorted(RIGS))


def write_moves(d: GameDeclaration):
    """Each write action with a value for each parameter, and where case c1 is for it (none: no case yet).

    A key of Aff_P is a stage or a stage and its status."""
    for a in (a for a in d.actions if a.kind == "write"):
        key = None if None in a.at else min(a.at, key=str)
        stage, status = key if isinstance(key, tuple) else (key, "open")
        yield (
            Act(a.name, "c1", dict.fromkeys(sorted(a.params), 1)),
            stage and Pos(stage, status=status),
        )


def drafts(base: Act):
    """``(field, draft)``: each field of ``base`` holding each poison."""
    for v in POISONS.values():
        yield from [("action", replace(base, action=v)), ("case", replace(base, case=v))]
        yield from [("identity", replace(base, identity=v)), ("params", replace(base, params=v))]
        yield "key", replace(base, params=Keys(base.params, v))
        if base.params:  # the declared names exactly, whose entries raise
            yield "params", replace(base, params=Raising(base.params))
        for k in base.params or ("extra",):
            yield "value", replace(base, params={**base.params, k: v})
            yield "value", replace(base, action="undeclared", params={**base.params, k: v})
            yield "nested", replace(base, params={**base.params, k: {"inside": [v]}})


def swept(d: GameDeclaration):
    """``((base, at), (field, draft))`` for every write action of the game and every field of its drafts."""
    return ((m, f) for m in write_moves(d) for f in drafts(m[0]))


def ask(credential: str, draft: Act) -> dict:
    return {
        "request": {"credential": credential, "draft": draft},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": ()},
    }


def check(d: GameDeclaration, field: str, move: Act, v: Mapping, candidate: bool) -> None:
    """The contract's promise for one resolution that did not raise."""
    decision = v["decide.decision"]
    assert all(set(kinds) <= ex.KINDS for _, kinds, _ in getattr(decision, "refusals", ()))
    if (d.ledger is not None and not ex.loggable(move.params)) or (field in FORM and not candidate):
        assert isinstance(decision, Refusal), (field, move)
        assert decision.refusals[0][:2] == ("intake", ("malformed draft",)), (field, move)
    elif candidate and isinstance(decision, Permissible):
        (answer,) = v["metric evaluation.processed"].answers
        assert answer.ruling is None or set(answer.ruling.kinds) <= ex.KINDS, (field, move)
        if field in FORM:
            assert getattr(answer.ruling, "kinds", None) == ("malformed draft",), (field, move)


def allowed(d: GameDeclaration, who: Who, action: str, at: Pos | None) -> bool:
    """Whether the roles the actor's claims give (the one role none under an empty roles slot) are granted it there."""
    if d.roles is None:
        return True
    mu = d.roles.mu
    roles = {"none"} if mu is None else {r for c in who.claims for r in mu.get(c, ())}
    return d.roles.allows(roles, action, at and at.stage)


def with_consider(d: GameDeclaration) -> GameDeclaration:
    """The game with the expected-metric execute, afforded everywhere and granted to every role, if it has a metric."""
    if d.metric is None:
        return d
    at = {s for a in d.actions for s in a.at} | {None}
    roles = d.roles and replace(d.roles, grants=d.roles.grants | {("*", "consider", "*")})
    return replace(d, actions=(*d.actions, oracles.consider(at=at)), roles=roles)


def emulated(d: GameDeclaration, records=None, process=None) -> tuple[Evaluator, dict]:
    """The game on the emulated world (empty, or holding ``records``), with one verified actor holding every claim, a
    pipeline if it logs, and ``process`` as the expected-metric execute's oracle where given."""
    world, claims = EmulatedWorld(dict(records or {})), tuple((d.roles and d.roles.mu) or ())

    def identify(i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        if i["credential"] == "tok-all":
            return {"actor": Who("all", claims), "verdict": ex.ALLOWED}
        return {"actor": None, "verdict": ex.refused([("credential not verified", "credential")])}

    def pipeline(i: Mapping) -> dict:
        return {"entries": tuple(ex.entry(e, payload) for e, payload, _ in i["payloads"])}

    def supply(w, case, action, params):
        return dict.fromkeys(d.action(action).wr or (), ex.instant(1))

    custodian = components.Custodian(identify, pipeline if d.ledger is not None else None)
    measures = tuple(lambda cases: 0.0 for _ in d.metric.metrics) if d.metric else ()
    processes = {"consider": process} if process else None
    calls = components.oracle_calls(measures, processes) if d.metric else None
    sensors = [Sensor("world", world, procedure="emulated read")]
    bound = emulated_bind(
        d, sensors, Actuator(d, world, supply=supply), custodian, oracle_calls=calls
    )
    return Evaluator(bound, **BASE), world.snapshot()


@pytest.mark.parametrize("game", GAMES)
def test_every_field_of_a_draft_is_refused_or_resolved_never_raised_in_every_game(game):
    made = GAMES[game]()
    d = with_consider(made)
    ev, world = emulated(d)
    for (base, at), (field, draft) in swept(made):
        x0 = {"world": world, "held": HeldState({"c1": at})}
        moves = [(draft, False)] + (
            [(Act("consider", None, {"candidates": draft}), True)] * bool(d.metric)
        )
        for move, candidate in moves:
            for credential in ("tok-all", "tok-stranger"):
                _, v = ev.resolve(x0, ask(credential, move))
                check(d, field, move, v, candidate)


@pytest.mark.parametrize("example", RIGS)
def test_every_field_of_a_draft_gives_the_same_value_on_every_port_of_both_layers(example):
    mod, rig, reduced = RIGS[example]
    make = next(f for name, f in GAMES.items() if name.split(".")[0] == example)
    d, one = make(), len(inspect.signature(reduced.board).parameters) == 1  # its rig holds the game
    old, new = rig(), rig(d) if one else rig()
    board = reduced.board(new) if one else reduced.board(new, d)
    a, b = Evaluator(old.binding(), **BASE_OLD), Evaluator(board, **BASE)
    world = mod.x0()["world"] if hasattr(mod, "x0") else {}  # the rig's records, if declared
    for (base, at), (field, draft) in swept(d):
        granted = [t for t, who in mod.TOKENS.items() if allowed(d, who, base.action, at)]
        x0 = {"world": world, "held": HeldState({"c1": at})}
        for credential in (granted[0], "tok-stranger"):
            x, vx = a.resolve(x0, ask(credential, draft))
            y, vy = b.resolve(x0, ask(credential, draft))
            assert x == y, (field, draft)
            assert set(vx) <= set(vy) and set(vy) - set(vx) <= FA1_PORTS, (field, draft)
            assert all(alike(vy[k], vx[k]) for k in set(vx) - FORM_PORTS), (field, draft)
            assert all((vy[k] is None) == (vx[k] is None) for k in FORM_PORTS & set(vx))
            assert getattr(new, "stores", None) == getattr(old, "stores", None)
            check(d, field, draft, vx, False)


def raiser(error: Exception):
    """Game code that raises ``error``, whatever it is given."""

    def raising(*args: object) -> object:
        raise error

    return raising


raising = raiser(ArithmeticError("planted"))
RAISERS = {"ArithmeticError": raising, "KeyError": raiser(KeyError("planted"))}


def three_facts() -> GameDeclaration:
    """The world-update tests' three-fact game, with a move update, a forecast its guard reads and an observation
    update, so that each of the three slots is swept."""
    ups = Updates({"bump": bump_a}, lambda s, over: {"a": 1.0}, lambda s, var, r: {})
    return Rig(ups, asks={"forecast": frozenset({"a"}), "over": 2}).decl


ROW = {name: (make, None) for name, make in GAMES.items()}
ROW["world_updates.three_facts"] = (three_facts, {("c1", k): v for k, v in START.items()})


def _each(d: GameDeclaration, test, change):
    return tuple(change(x) if test(x) else x for x in d)


def with_raising(d: GameDeclaration, raising=raising):
    """``(slot, game)``: the game with one slot's code raising, for each slot the game fills; with the slot
    ``oracle`` the game is unchanged and the expected-metric execute's oracle raises.

    An event kind's and a log rule's ``derive`` are left out: each runs after the write, on the move's result and the
    position after it, so no check before the write can run it on the same inputs."""
    acts, up = d.actions, d.updates
    yield "tau", replace(d, tau=raising)
    yield (
        "values",
        replace(d, actions=_each(acts, lambda a: a.values, lambda a: replace(a, values=raising))),
    )
    null = replace(d, off=(*d.off, "C-K2"))
    values = _each(null.actions, lambda a: a.values, lambda a: replace(a, values=raising))
    yield "values, C-K2 null", replace(null, actions=values)
    yield (
        "valid",
        replace(d, actions=_each(acts, lambda a: a.valid, lambda a: replace(a, valid=raising))),
    )
    yield "moves", replace(d, updates=replace(up, moves=dict.fromkeys(up.moves, raising)))
    yield "forecast", replace(d, updates=replace(up, forecast=up.forecast and raising))
    yield "observation", replace(d, updates=replace(up, observation=up.observation and raising))
    yield "oracle", d
    yield "conditions", replace(d, conditions=tuple(replace(c, fn=raising) for c in d.conditions))
    yield "couplings", replace(d, couplings=tuple(replace(c, fn=raising) for c in d.couplings))
    hooks = lambda a: replace(a, hooks=replace(a.hooks, scope=raising, interpret=raising))
    yield "hooks", replace(d, actions=_each(acts, lambda a: a.hooks, hooks))
    if d.metric:
        metrics = tuple(replace(m, cond=raising) for m in d.metric.metrics)
        yield "cond", replace(d, metric=replace(d.metric, metrics=metrics))


@pytest.mark.parametrize("error", RAISERS)
@pytest.mark.parametrize("game", ROW)
def test_game_code_that_raises_is_refused_or_resolved_never_raised_in_every_game(game, error):
    """The boundary, checked by structure: each slot of game code raises in turn, an ArithmeticError and a KeyError.
    The functional rigs' code is their own, not slotted, so this runs on the reduced games; the rigs agree with them
    port for port above."""
    make, records = ROW[game]
    made = make()
    for slot, d in with_raising(with_consider(made), RAISERS[error]):
        ev, world = emulated(d, records, RAISERS[error] if slot == "oracle" else None)
        for base, at in write_moves(made):
            x0 = {"world": world, "held": HeldState({"c1": at})}
            for move in [base] + [Act("consider", None, {"candidates": base})] * bool(d.metric):
                for credential in ("tok-all", "tok-stranger"):
                    _, v = ev.resolve(x0, ask(credential, move))
                    check(d, slot, move, v, move.action == "consider")
            listing.evaluate(ev.binding, x0, "tok-all")  # the rows' checks and estimate too


def test_a_raise_in_game_code_is_refused_with_its_kind_by_the_check_that_runs_it():
    made = GAMES["game.work_queue"]()
    slots, ((take, _), (fix, at)) = (
        dict(with_raising(with_consider(made))),
        list(write_moves(made))[:2],
    )
    decided = {}
    for slot in ("tau", "values", "cond", "hooks"):
        ev, world = emulated(slots[slot])
        move = Act("consider", None, {"candidates": fix}) if slot == "hooks" else fix
        _, decided[slot] = ev.resolve(
            {"world": world, "held": HeldState({"c1": at})}, ask("tok-all", move)
        )
    for slot in ("tau", "values"):
        assert decided[slot]["decide.decision"].refusals[0][:2] == (
            "state check",
            ("code failure",),
        )
    check, kinds, _ = decided["cond"]["decide.decision"].refusals[0]
    assert check == "rule check" and set(kinds) == {"code failure"}
    (answer,) = decided["hooks"]["metric evaluation.processed"].answers
    assert answer.ruling.kinds == ("code failure",)  # a raise, not a timeout (C-B2.5)
    ev, world = emulated(slots["tau"])  # one answer per candidate, each refused with its kind
    two = Act("consider", None, {"candidates": (fix, take)})
    _, v = ev.resolve({"world": world, "held": HeldState({"c1": at})}, ask("tok-all", two))
    assert [a.ruling.kinds for a in v["metric evaluation.processed"].answers] == [
        ("code failure",)
    ] * 2
    make, records = ROW["world_updates.three_facts"]
    for error in RAISERS.values():  # a KeyError of the update's own is no missing prior value
        ev, world = emulated(dict(with_raising(make(), error))["moves"], records)
        bump = ask("tok-all", Act("bump", "c1", {"by": 1.0}))
        _, v = ev.resolve({"world": world, "held": HeldState({"c1": Pos("s")})}, bump)
        assert ("state check", ("code failure",), ("bump",)) in v["decide.decision"].refusals
    ev, world = emulated(dict(with_raising(make()))["observation"], records)
    _, v = ev.resolve({"world": world, "held": HeldState({"c1": Pos("s")})}, bump)
    assert isinstance(v["observation.observation"][("c1", "a")].value, ex.UnknownFact)
    late = raiser(TimeoutError("late"))  # an oracle that times out cannot say (C-B2.5)
    ev, world = emulated(with_consider(made), None, late)
    _, v = ev.resolve({"world": world, "held": HeldState({"c1": at})}, ask("tok-all", two))
    answers = v["metric evaluation.processed"].answers
    assert [a.ruling.kinds for a in answers] == [("cannot be determined",)] * 2


def test_a_listing_row_under_a_null_coupling_slot_runs_no_values_without_parameters():
    """With C-K2 null a row, which has no parameters, is not refused for values that need them."""
    made = three_facts()
    bump = replace(
        made.actions[0],
        values=lambda p: {"a": p["by"]},
        wr=None,
        update=None,
        at=(None,),
        guards=(),
    )
    d = replace(made, actions=(bump,), conditions=(), off=("C-K2",), updates=Updates())
    row = {"move": Act("bump", "c1"), "positions": {"c1": None}, "afforded": True, "row": True}
    verdict = components.state_check(d)({**row, "observation": {}})["verdict"]
    assert verdict.kinds == (), verdict
