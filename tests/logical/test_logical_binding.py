"""The binding seam and the emulated world (WP14d-U9, G4, D-4; R-10, R-17's clock sensor).

LR-40: one game, bound by one ``bind`` to whatever fills its sensors and actuators, unchanged: ``bind`` checks no
filling's type or origin, and an example's sensors and actuators rebind to a second source. LR-41: the emulated world supplies the disturbance apart from the sensors, so one sensor can be faulted
alone, and it drifts or departs from the declared writes by option. LR-43: a clock read is a sensor in ISO 8601,
and the custodian's clock sensor stamps each log envelope's time.
"""

from __future__ import annotations

import inspect
import re
from dataclasses import fields, is_dataclass, replace
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
from functional import base as ex
from functional.base import Act, HeldState, MoveResult, Permissible, Pos, Read, Shock
from functional.evaluate import Evaluator
from functional.examples import letters as fx
from functional.examples import sensing as sx
from functional.model import UnfedInputError
from logical import binding as bd
from logical import components, listing
from logical.components import BASE
from logical.examples import letters as ll
from logical.examples import sensing as ls
from support.faults import Bias, Dropout, Noise, Stuck
from support.harness import actuate, permissible
from support.hookup import drop
from support.world import Actuator, EmulatedWorld, Sensor, emulated_world, resolution_instant

# The seam: a variable two sensors claim, and the clock in the actuator's stale test.


def test_a_variable_two_sensors_both_claim_is_refused_at_bind_time():
    world = EmulatedWorld({("c1", "v"): 1.0})
    a, b = (
        Sensor("a", world, {"x": "v"}, procedure="emulated read"),
        Sensor("b", world, {"x": "v"}, procedure="emulated read"),
    )
    with pytest.raises(ValueError, match="x"):
        bd.bind(ls.watch(), [a, b], Actuator(ls.watch(), world), CUSTODIAN())


def CUSTODIAN():
    post = sx.Post()
    return components.Custodian(post.identify, None, post.ledger_pipeline)


def test_a_clock_variable_takes_no_part_in_the_stale_test_and_an_ordinary_one_still_does():
    """A clock is no record of the world: reading it advances its token, so a guard on it never goes stale."""
    world = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    clock = bd.clock_sensor(lambda: datetime(2026, 12, 26, 9, tzinfo=UTC))
    act = Actuator(ls.watch(), world, supply=lambda p, case, action, params: {"accepted": 12.0})
    reading = Sensor("world", world, {"reading_a": "reading_a"}, procedure="emulated read")
    bound = bd.bind(ls.watch(), [reading, clock], act, CUSTODIAN())
    act = bound.binds[
        "actuate"
    ].__self__  # bind works on its own copy, the one that knows the clocks
    for _ in range(3):
        clock.read(0)  # the count is 3, and the emulated world holds no record of "clock"
    held = {("c1", "clock"): clock.count, ("c1", "reading_a"): 1}
    assert actuate(act, permissible(tokens=held))["move_result"] == MoveResult(
        "applied", ("accepted",)
    )
    world.put(("c1", "reading_a"), 13.0)  # an outside change of an ordinary variable
    assert actuate(act, permissible(tokens=held))["move_result"] == MoveResult("stale")
    only_clock = {("c1", "clock"): clock.count}
    assert actuate(act, permissible(tokens=only_clock))["move_result"] == MoveResult(
        "applied", ("accepted",)
    )


# The seam.


def sensing_parts(*, bias=None, stuck_b=None, drop_b=False):
    world = EmulatedWorld({("c1", "level"): 10.0, ("c1", "accepted"): 10.0})
    alias = {"reading_a": "level", "reading_b": "level"}
    a = Sensor(
        "sensor a",
        world,
        {"reading_a": "level"},
        reports="reading reported",
        procedure="emulated read",
    )
    b = Sensor(
        "sensor b",
        world,
        {"reading_b": "level"},
        reports="reading reported",
        procedure="emulated read",
    )
    if bias is not None:
        b = b.faulted(Bias(bias))
    if stuck_b is not None:
        b = b.faulted(Stuck(at=stuck_b))
    if drop_b:
        b = b.faulted(Dropout())
    record = Sensor("watch record", world, {"accepted": "accepted"}, procedure="emulated read")
    decl = ls.watch()
    act = Actuator(
        decl,
        world,
        alias=alias,
        supply=lambda p, case, action, params: {"accepted": p.values()[(case, "level")]},
    )
    post = sx.Post()
    custodian = components.Custodian(post.identify, None, post.ledger_pipeline)
    return world, post, bd.bind(decl, [a, b, record], act, custodian)


def ask(action, shock=None, who="wes", case="c1", params=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def run(binding, world, script):
    ev = Evaluator(binding, **BASE)
    x = {"world": world.snapshot(), "held": HeldState({"c1": Pos("monitoring")})}
    out = []
    for action, outside in script:
        x, v = ev.resolve(x, ask(action, world.disturbance(outside=outside)))
        out.append(v)
    return x, out


JUMP = {("c1", "level"): 30.0}
ANOMALY = [("accept", JUMP), ("flag", None), ("confirm", None)]


def kinds(v):
    d = v["decide.decision"]
    return d.refusals[0][1] if isinstance(d, ex.Refusal) else ("permissible",)


def test_an_unfaulted_pair_of_sensors_corroborates_and_confirm_actuates():
    world, _, b = sensing_parts()
    x, vs = run(b, world, ANOMALY)
    assert (
        vs[0]["actuate.move_result"].kind == "stale"
    )  # the jump arrives while accept is actuating
    assert (
        vs[1]["actuate.move_result"].kind == "applied"
        and vs[1]["actuate.move_result"].written == ()
        and x["held"].sigma["c1"].stage == "monitoring"
    )
    assert vs[2]["actuate.move_result"] == MoveResult("applied", ("accepted",))
    assert world.values()[("c1", "accepted")] == 30.0


def test_a_biased_sensor_alone_fails_corroboration_and_the_declarations_refuse_confirm():
    world, _, b = sensing_parts(bias=3.0)
    x, vs = run(b, world, [*ANOMALY[:2], ("confirm", None), ("reject", None)])
    assert vs[1]["actuate.move_result"].kind == "applied"
    assert vs[1]["actuate.move_result"].written == ()
    assert vs[2]["decide.decision"].refusals[0][1] == ("not admissible",)
    assert vs[2]["decide.decision"].refusals[0][2] == ("corroborated",)
    assert vs[2]["actuate.move_result"] is None and world.values()[("c1", "accepted")] == 10.0
    assert (
        vs[3]["actuate.move_result"].kind == "applied"
        and vs[3]["actuate.move_result"].written == ()
        and x["held"].sigma["c1"].stage == "monitoring"
    )
    assert isinstance(vs[3]["decide.decision"], Permissible)
    seen = vs[2]["observation.observation"]
    assert seen[("c1", "reading_a")].value == 30.0  # sensor a kept reading the truth
    assert (
        seen[("c1", "reading_b")].value == 33.0 and seen[("c1", "reading_b")].source == "sensor b"
    )


def test_a_stuck_sensor_alone_contradicts_the_other_and_reject_is_what_the_game_affords():
    world, _, b = sensing_parts(stuck_b=10.0)
    x, vs = run(b, world, [*ANOMALY[:2], ("confirm", None), ("reject", None)])
    assert vs[2]["decide.decision"].refusals[0][2] == ("corroborated",)
    # reject is permissible on the contradiction, but the stuck sensor's record keeps its old token, so the
    # the stale test of the systems of record refuses the actuation: the case waits at corroborating
    assert (
        isinstance(vs[3]["decide.decision"], Permissible)
        and vs[3]["actuate.move_result"].kind == "stale"
    )
    assert x["held"].sigma["c1"].stage == "corroborating"


def test_a_dropout_of_one_sensor_leaves_corroboration_undetermined_and_the_game_says_so():
    world, _, b = sensing_parts(drop_b=True)
    _, vs = run(b, world, [*ANOMALY[:2], ("confirm", None)])
    refusal = vs[2]["decide.decision"].refusals[0]
    assert refusal[1] == ("cannot be determined",) and refusal[2] == ("corroborated",)
    assert ("c1", "reading_b") not in vs[2]["observation.observation"]


def test_reporting_sensors_raise_the_games_reading_reported_once_per_change():
    world, post, b = sensing_parts()
    _, vs = run(b, world, [("accept", None), ("accept", JUMP), ("accept", None)])
    kinds_ = [[e.kind for e in v["raise events.events"]] for v in vs]
    assert "reading reported" not in kinds_[0]
    assert kinds_[2].count("reading reported") == 2  # sensor a and sensor b each see the new level
    logged = [z for z in post.stores["watch log"] if z.env.kind == "reading reported"]
    assert {tuple(z.payload) for z in logged} == {("reading_a",), ("reading_b",)}


# The seam.


def test_bind_leaves_the_callers_actuator_alone_and_each_bind_keeps_its_own_clocks():
    world = EmulatedWorld({("c1", "level"): 1.0})
    decl = ls.watch()
    act = Actuator(decl, world)
    now = lambda: datetime(2026, 1, 1, tzinfo=UTC)
    c1, c2 = bd.ClockSensor(now, "t1"), bd.ClockSensor(now, "t2")
    b1 = bd.bind(decl, [c1], act, CUSTODIAN())
    b2 = bd.bind(decl, [c2], act, CUSTODIAN())
    assert act.clocks == frozenset()
    assert b1.binds["actuate"].__self__.clocks == {"t1"}
    assert b2.binds["actuate"].__self__.clocks == {"t2"}


def test_an_emulated_world_is_bound_through_the_harness_as_any_emulated_world(emulated_bind):
    decl = ls.watch()
    world = emulated_world({("c1", "level"): 10.0})
    binding = emulated_bind(
        decl, [Sensor("s", world, procedure="emulated read")], Actuator(decl, world), CUSTODIAN()
    )
    assert binding.decl is decl


def test_every_test_module_that_binds_goes_through_the_emulated_harness():
    """Collection-time guard: a module that calls ``bd.bind(`` also uses the harness's ``emulated_bind``."""
    here = Path(__file__).parent
    binds = re.compile(r"\b(?:bd|binding)\.bind\(")
    bare = []
    for path in sorted(here.glob("test_*.py")):
        text = path.read_text(encoding="utf-8")
        if binds.search(text) and "emulated_bind" not in text:
            bare.append(path.name)
    assert not bare, f"binds with no emulated harness: {bare}"


# A second source, the game unchanged (R-10).


class LedgerEmulatedWorld(EmulatedWorld):
    """A second source of another representation: an append-only ledger, a record's token its entry's number."""

    def __init__(self, state=None, **kw):
        self.ledger = []
        super().__init__(state, **kw)

    def record(self, key):
        for n in range(len(self.ledger) - 1, -1, -1):
            if self.ledger[n][0] == key:
                return self.ledger[n][1], 1000 + 7 * n
        return None

    def put(self, key, value):
        self.ledger.append((key, value))

    def held(self):
        return tuple(dict.fromkeys(k for k, _ in self.ledger))


def letters_binding(world, decl=None):
    decl = decl or ll.letters()
    office = fx.Office()
    sensor = Sensor(
        "letters", world, procedure="letter register", clock=fx.instant
    )  # the functional office's own
    binding = bd.bind(
        decl,
        [sensor],
        Actuator(decl, world),
        components.Custodian(office.identify, office.persist, office.ledger_pipeline),
        oracle_calls=components.oracle_calls(office.measures),
        afforded=lambda u: u.action != "open" or bool(u.params.get("request")),
    )
    return office, decl, binding


FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}
OPEN = ("rae", "open", "c1", {"request": "A letter for a grant"})
TO_SIGNING = [
    OPEN,
    ("rae", "submit", "c1"),
    ("dov", "write", "c1", {"draft": FULL}),
    ("dov", "finish", "c1"),
]
SIGN = ("sol", "sign", "c1", {"signature": "S. O. L."})
TAKE_READING = ("sol", "a_y", None)
SCRIPTS = {
    "to sent": [*TO_SIGNING, SIGN, TAKE_READING, ("sol", "send", "c1")],
    "send blocked until measured": [*TO_SIGNING, ("sol", "send", "c1"), SIGN, TAKE_READING],
    "outside change": [
        *TO_SIGNING,
        TAKE_READING,
        (*TAKE_READING, {}, Shock({("c1", "request"): "Amended"})),
    ],
    "a stale actuation": [
        *TO_SIGNING[:3],
        ("dov", "finish", "c1", {}, Shock({("c1", "draft"): {}})),
    ],
    "silent systems of record": [
        OPEN,
        ("rae", "submit", "c1", {}, Shock(disposition="no answer")),
        OPEN,
    ],
    "refusals": [
        ("rae", "open", "c9", {"request": "R"}),
        ("rae", "open", "c1", {"request": ""}),
        OPEN,
    ],
}


def lask(who, action, case, params=None, shock=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def untoken(v):
    """A value with every record token zeroed: what is left is the source's representation-free content."""
    if isinstance(v, Read):
        return replace(v, token=0)
    if isinstance(
        v, ex.Entry
    ):  # the hash and id cover the tokens in the payload, so they follow them
        return (replace(v.env, id="", hash=""), untoken(v.payload))
    if is_dataclass(v) and not isinstance(v, type):
        return replace(v, **{f.name: untoken(getattr(v, f.name)) for f in fields(v) if f.init})
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if k == "tokens":
                out[k] = dict.fromkeys(x, 0)
            elif (
                isinstance(k, tuple)
                and isinstance(x, tuple)
                and len(x) == 2
                and isinstance(x[1], int)
            ):
                out[k] = (untoken(x[0]), 0)  # a world's (value, token)
            else:
                out[k] = untoken(x)
        return out
    if isinstance(v, tuple):
        return tuple(untoken(x) for x in v)
    return v


def drive(script, reference, world, binding):
    """The functional-rig board and the one bound over an emulated world, side by side: each resolution's every port."""
    a, b = Evaluator(reference, **BASE), Evaluator(binding, **BASE)
    x = y = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
    resolutions = []
    for move in script:
        move, shock = (
            (list(move[:-1]), move[-1]) if isinstance(move[-1], Shock) else (list(move), None)
        )
        x, vx = a.resolve(x, lask(*move, shock=shock))
        sent = world.disturbance(
            outside=shock and shock.change, disposition=shock.disposition if shock else "answer"
        )
        y, vy = b.resolve(y, lask(*move, shock=sent))
        resolutions.append((x, vx, y, vy))
        assert {k: v[0] for k, v in x["world"].items()} == world.values()
    return resolutions


@pytest.mark.parametrize("name", SCRIPTS)
def test_the_default_emulated_world_gives_the_functional_deployments_every_value(name):
    """R-10: the emulated world bound apart gives the same decisions, writes, events and entries."""
    decl = ll.letters()
    ref = fx.Office()
    world = EmulatedWorld({})
    office, _, binding = letters_binding(world, decl)
    for x, vx, y, vy in drive(SCRIPTS[name], ll.board(ref, decl), world, binding):
        assert vx == vy and x == y
    assert office.stores == ref.stores


@pytest.mark.parametrize("name", SCRIPTS)
def test_an_examples_sensors_and_actuators_rebind_to_a_second_source_with_the_game_unchanged(name):
    """LR-40: a second, differently represented source; the same GameDeclaration object; the same results."""
    decl = ll.letters()
    ref = fx.Office()
    world = LedgerEmulatedWorld()
    office, same_decl, binding = letters_binding(world, decl)
    assert same_decl is decl and binding.decl is decl
    resolutions = drive(SCRIPTS[name], ll.board(ref, decl), world, binding)
    for x, vx, y, vy in resolutions:
        assert untoken(vx) == untoken(vy)
        assert [e.kind for e in vx["raise events.events"]] == [
            e.kind for e in vy["raise events.events"]
        ]
        assert vx["actuate.move_result"] == vy["actuate.move_result"]
    mine = [e for *_, vy in resolutions for e in vy["raise events.events"]]
    theirs = [e for _, vx, *_ in resolutions for e in vx["raise events.events"]]
    assert len(mine) == len(theirs) and len(mine) > 0
    assert [untoken(e.payload) for e in mine] == [untoken(e.payload) for e in theirs]
    assert [e.kind for e in mine] == [e.kind for e in theirs]
    assert {k: [untoken(z.payload) for z in zs] for k, zs in office.stores.items()} == {
        k: [untoken(z.payload) for z in zs] for k, zs in ref.stores.items()
    }


def test_the_second_source_numbers_tokens_otherwise_and_the_game_is_unchanged():
    one, two = EmulatedWorld({}), LedgerEmulatedWorld()
    for p in (one, two):
        p.put(("c1", "request"), "r")
    assert one.record(("c1", "request"))[1] != two.record(("c1", "request"))[1]
    assert ll.letters() is not ll.letters()  # the test is of one declaration object, bound twice
    decl = ll.letters()
    bound = [letters_binding(p, decl)[2] for p in (one, two)]
    assert bound[0].decl is bound[1].decl is decl


# Time is a sensor.


class Emulated:
    """A deterministic emulated clock: each read is a tick later, at a fixed offset."""

    def __init__(self, start="2026-12-26T09:00:00-05:00", tick=30):
        self.now = datetime.fromisoformat(start)
        self.tick = timedelta(seconds=tick)
        self.reads = 0

    def __call__(self):
        out = self.now + self.tick * self.reads
        self.reads += 1
        return out


def test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians():
    """LR-43: ISO 8601 with offset, from an injected source; the custodian's stamper times each envelope."""
    clock = bd.clock_sensor(Emulated())
    first, second = clock.read(3), clock.read(4)
    assert first == Read(
        "2026-12-26T09:00:00-05:00", 1, "clock", 3, "injected clock", "2026-12-26T09:00:00-05:00"
    )
    assert second == Read(
        "2026-12-26T09:00:30-05:00", 2, "clock", 4, "injected clock", "2026-12-26T09:00:30-05:00"
    )
    assert datetime.fromisoformat(first.value).utcoffset() == timedelta(hours=-5)
    utc = bd.clock_sensor(lambda: datetime(2026, 12, 26, 14, 0, tzinfo=UTC)).read(0).value
    assert utc == "2026-12-26T14:00:00+00:00"
    with pytest.raises(ValueError, match="offset"):
        bd.clock_sensor(lambda: datetime(2026, 12, 26, 14, 0)).read(0)  # no offset, no instant
    # byoo has no clock of its own: a clock with no source cannot be made
    with pytest.raises(TypeError):
        bd.clock_sensor()
    assert clock.sense(("c1", "clock"), 7).source == "clock" and clock.sense(("c1", "v"), 7) is None

    clock = bd.clock_sensor(Emulated())
    stamper = bd.Stamper(clock)
    office = fx.Office()
    custodian = stamper.custodian(
        components.Custodian(office.identify, office.persist, office.ledger_pipeline)
    )
    world = EmulatedWorld({})
    decl = ll.letters()
    binding = bd.bind(
        decl,
        [Sensor("letters", world, procedure="emulated read")],
        Actuator(decl, world),
        custodian,
        oracle_calls=components.oracle_calls(office.measures),
    )
    ev = Evaluator(binding, **BASE)
    x = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
    x, v = ev.resolve(x, lask("rae", "open", "c1", {"request": "R"}, world.disturbance()))
    persisted, logged = v["verbose persistence.entries"], v["ledger pipeline.entries"]
    assert persisted and logged
    times = [z.env.time for z in (*persisted, *logged)]
    assert all(datetime.fromisoformat(t).utcoffset() is not None for t in times)
    start = datetime.fromisoformat("2026-12-26T09:00:00-05:00")
    # each envelope stamped at its own read of the clock: the first read, the second, and so on
    assert sorted(times) == [
        (start + timedelta(seconds=30 * j)).isoformat() for j in range(len(times))
    ]
    assert all(ex.intact(z) for z in (*persisted, *logged))  # the hash and id cover the time
    tampered = replace(
        persisted[0], env=replace(persisted[0].env, time="2000-01-01T00:00:00+00:00")
    )
    assert not ex.intact(tampered)
    assert len(stamper.entries) == len(times) and all(
        z in stamper.entries for z in (*persisted, *logged)
    )
    # the stamp changes only the time (and so the hash and id): the content is the rig's own
    plain = office.store[0]
    assert (persisted[0].payload, persisted[0].env.kind, persisted[0].env.n) == (
        plain.payload,
        plain.env.kind,
        plain.env.n,
    )
    assert not hasattr(plain.env, "time")  # the rig's own store keeps its unstamped copy


def test_a_stamper_bound_to_a_clock_with_another_offset_stamps_that_offset():
    tz = timezone(timedelta(hours=9))
    stamper = bd.Stamper(bd.clock_sensor(lambda: datetime(2026, 1, 2, 3, 4, 5, tzinfo=tz)))
    z = ex.entry(ex.Event("decision", None, 0, None, None, {}))
    assert stamper.stamp(z).env.time == "2026-01-02T03:04:05+09:00"


def test_the_binding_module_defines_no_clock_of_its_own():
    spec = Path(bd.__file__).parent
    support = Path(__file__).resolve().parents[1] / "support"
    for path in (
        spec / "binding.py",
        spec / "clock.py",
        support / "faults.py",
        support / "world.py",
    ):
        text = path.read_text(encoding="utf-8")
        assert "datetime.now" not in text and "time.time" not in text and "utcnow" not in text, (
            path.name
        )


def _reduced(binding):
    """What a reduction gives, or the error it raises: blocks, wire ends, cross wire ends."""
    ends = lambda w: (w.source.name, w.source_port, w.target.name, w.target_port)
    try:
        resolution = binding.reduce()
    except UnfedInputError as err:
        return "unfed", str(err)
    return (
        [b.name for b in resolution.blocks],
        sorted(ends(w) for w in resolution.wires),
        sorted(ends(w) for w in resolution.cross),
    )


def _functional_bindings():
    """Functional bindings with nulls, folded slots, off couplings and (planted) unfed inputs."""
    from dataclasses import replace as rep

    from functional import byoo
    from functional import model as m
    from functional.examples import eligibility, game

    minimal = byoo.minimal()
    held = m.Filling(
        byoo.RESOLUTION,
        "held",
        byoo.full().filling.fills | {"rule check": m.NullFill("allowed")},
        (),
        ("C-K4:rule",),
    )

    def without(wires):
        resolution = rep(
            byoo.RESOLUTION, wires=tuple(w for k, w in byoo.WIRES.items() if k not in wires)
        )
        return m.Binding(
            m.Filling(resolution, "cut", minimal.filling.fills, ("role", "metric", "ledger")),
            "cut",
            minimal.binds,
        )

    decide_move = [
        k for k, w in byoo.WIRES.items() if w.target.name == "decide" and w.target_port == "move"
    ]
    return {
        "full": byoo.full(),
        "minimal": minimal,
        "minimal quiet": drop(byoo.minimal()),
        "minimal, C-K2 null": drop(byoo.minimal(null_couplings=("C-K2",))),
        "a coupling held null with a folded rule check": m.Binding(held, "held", byoo.full().binds),
        "letters": fx.Office().binding(),
        "letters quiet": drop(fx.Office().binding()),
        "eligibility": eligibility.Board().binding(),
        "game": drop(game.Floor().binding()),
        "state check unfed": without({"W-18"}),
        "decide.move unfed": without(decide_move),
    }


@pytest.mark.parametrize("name", sorted(_functional_bindings()))
def test_the_loop_binding_reduce_agrees_with_the_functional_one_on_nulls_folds_and_unfed_inputs(
    name,
):
    from logical import resolution

    old = _functional_bindings()[name]
    mine = resolution.LoopBinding(old.filling, old.by, old.binds)
    assert _reduced(mine) == _reduced(old)
    if name.endswith("unfed"):
        assert _reduced(old)[0] == "unfed"


def test_the_loop_binding_reduce_agrees_with_the_functional_one_but_for_the_loop_fed_ports(
    monkeypatch,
):
    from logical import resolution

    ends = lambda w: (w.source.name, w.source_port, w.target.name, w.target_port)
    office = fx.Office().binding()  # functional's own binding: no loop-fed port in it
    mine = resolution.LoopBinding(office.filling, office.by, office.binds)
    old, new = office.reduce(), mine.reduce()
    assert {ends(w) for w in old.wires} == {ends(w) for w in new.wires}
    assert [b.name for b in old.blocks] == [b.name for b in new.blocks]
    # the one difference is the loop-fed test: functional refuses the full game, and so does the loop's
    # once LOOP_FED is emptied, with the same message
    full = resolution.full()
    with pytest.raises(UnfedInputError) as functional:
        super(resolution.LoopBinding, full).reduce()
    monkeypatch.setattr(resolution, "LOOP_FED", frozenset())
    with pytest.raises(UnfedInputError) as loop:
        full.reduce()
    assert str(functional.value) == str(loop.value) and "reply.listing" in str(loop.value)


def _memory(sensors):
    """Every memory of the sensors, compared generically: vars, with each fault's vars and generator state."""
    out = []
    for s in sensors:
        state = {k: dict(v) if isinstance(v, dict) else v for k, v in vars(s).items()}
        fault = state.pop("fault", None)
        out.append((state, None if fault is None else _state_of(fault)))
    return out


def _state_of(obj):
    return {
        k: (v.getstate() if hasattr(v, "getstate") else dict(v) if isinstance(v, dict) else v)
        for k, v in vars(obj).items()
    }


def _observation_inputs():
    return {
        "move": Act("accept", "c1", {}),
        "held": HeldState({"c1": Pos("holding")}),
        "after": ex.ALLOWED,
    }


def test_a_binding_over_the_kits_sensors_binds_an_observation_with_an_apart_fill():
    _, _, b = sensing_parts()
    assert callable(b.binds["observation"].apart)


def test_apart_reads_as_the_fill_does_and_leaves_the_originals_memories_untouched():
    world = EmulatedWorld({("c1", "level"): 10.0, ("c1", "accepted"): 10.0})
    now = lambda: datetime(2026, 12, 26, 9, tzinfo=UTC)
    decl = ls.watch()
    for fault in (Stuck(), Bias(1.0), Dropout(0.5, seed=3), Noise(0.5, seed=4)):
        s = Sensor("s", world, {"reading_a": "level"}, procedure="emulated read").faulted(fault)
        fill = bd.observation(decl, [s], None)
        before = _memory([s])
        twin = fill.apart()
        got = [twin(_observation_inputs()) for _ in range(3)]
        assert _memory([s]) == before, type(fault).__name__
        again = [fill(_observation_inputs()) for _ in range(3)]
        assert got == again, type(fault).__name__  # same values, so the copies began equal
    clock = bd.clock_sensor(now, "clock")
    fill = bd.observation(
        decl, [Sensor("s", world, {"reading_a": "level"}, procedure="emulated read"), clock], None
    )
    before = _memory([clock])
    fill.apart()(_observation_inputs())
    assert _memory([clock]) == before and clock.count == 0
    assert callable(fill.apart().apart)  # an apart fill has its own apart


def test_apart_does_not_deepcopy_a_clock_source_holding_a_lock():
    import threading

    class Source:
        def __init__(self):
            self.lock = threading.Lock()

        def now(self):
            return datetime(2026, 12, 26, 9, tzinfo=UTC)

    clock = bd.clock_sensor(Source().now, "clock")
    twin = bd.observation(ls.watch(), [clock], None).apart()
    assert callable(twin)
    plain = SimpleNamespace(name="x", procedure="x", claims=None, news=lambda n: [])
    assert not hasattr(
        bd.observation(ls.watch(), [plain], None), "apart"
    )  # no copy to read through


def test_the_copy_of_a_sensor_has_its_own_memory():
    world = EmulatedWorld({("c1", "level"): 10.0})
    now = lambda: datetime(2026, 12, 26, 9, tzinfo=UTC)
    s = Sensor(
        "s", world, {"reading_a": "level"}, reports="reading reported", procedure="emulated read"
    )
    clock = bd.clock_sensor(now, "clock")
    for original in (s, clock):
        before = _memory([original])
        twin = original.apart()
        assert twin is not original and twin.world is original.world
        twin.sense(("c1", "reading_a" if original is s else "clock"), 1)
        twin.news(1)
        assert _memory([original]) == before


def test_a_sensor_whose_fault_cannot_be_deep_copied_is_refused_when_it_is_copied():
    import threading

    class Locked:
        def __init__(self):
            self.lock = threading.Lock()

        def apply(self, key, record):
            return record

    world = EmulatedWorld({("c1", "level"): 1.0})
    sensor = Sensor("gauge", world, procedure="emulated read").faulted(Locked())
    with pytest.raises(ValueError, match="cannot be deep-copied"):
        sensor.apart()
    with pytest.raises(ValueError, match="cannot be deep-copied"):
        bd.observation(ls.watch(), [sensor], None).apart()


def test_the_listing_refuses_a_sensor_whose_fault_cannot_be_deep_copied_and_moves_no_memory():
    """The refusal is at the listing's first read, not at ``bind``: the binding is made, the listing is not."""
    import threading

    class Locked:
        def __init__(self):
            self.lock = threading.Lock()

        def apply(self, key, record):
            return record

    world = EmulatedWorld({("c1", "level"): 10.0, ("c1", "accepted"): 10.0})
    sensors = [
        Sensor(
            "sensor a",
            world,
            {"reading_a": "level"},
            reports="reading reported",
            procedure="emulated read",
        ).faulted(Locked()),
        Sensor(
            "sensor b",
            world,
            {"reading_b": "level"},
            reports="reading reported",
            procedure="emulated read",
        ),
        Sensor("watch record", world, {"accepted": "accepted"}, procedure="emulated read"),
    ]
    decl = ls.watch()
    binding = bd.bind(decl, sensors, Actuator(decl, world), CUSTODIAN())  # no refusal here
    x = {"world": world.snapshot(), "held": HeldState({"c1": Pos("monitoring")})}
    before = _memory(sensors)
    with pytest.raises(ValueError, match="cannot be deep-copied"):
        listing.evaluate(binding, x, "tok-wes")
    assert _memory(sensors) == before


# One binding: any filling that offers what observation and actuate use.


class DictWorld:
    """A world as a plain dict, ``(case, variable) -> (value, token)``: nothing of the kit."""

    def __init__(self):
        self.records = {}

    def put(self, key, value):
        self.records[key] = (value, self.records.get(key, (None, 0))[1] + 1)

    def snapshot(self):
        return dict(self.records)


class DictSensor:
    """A hand-written sensor: it offers what observation uses (claims, name, news, sense, reports) and no copy."""

    reports = None
    procedure = "letter register"

    def __init__(self, world, name="letters", claims=None):
        self.world, self.name, self._claims, self.looks = world, name, claims, 0

    @property
    def claims(self):
        return self._claims

    def sense(self, key, n):
        self.looks += 1
        got = self.world.records.get(key)
        return (
            None
            if got is None
            else Read(got[0], got[1], self.name, n, self.procedure, fx.instant(n))
        )

    def news(self, n):
        return []


class DictSensorApart(DictSensor):
    """The same sensor, offering the optional copy of itself: its own memory, the world shared."""

    def apart(self):
        twin = DictSensorApart(self.world, self.name, self._claims)
        twin.looks = self.looks
        return twin


class DictActuator:
    """A hand-written actuator: it offers ``actuate`` alone (no ``clocks``, no emulated world)."""

    def __init__(self, decl, world):
        self.decl, self.world = decl, world

    def actuate(self, i):
        d, shock = i["decision"], i["disturbance"]
        for key, value in shock.change.items():
            self.world.put(key, value)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": self.world.snapshot()}
        u = d.move
        a = self.decl.action(u.action)
        names = a.written(u.params) if a and self.decl.coupled else frozenset()
        values = dict(self.decl.writes(u.action, u.params))
        for name in sorted(names):
            self.world.put((u.case, name), values[name])
        kind = "applied"
        return {
            "move_result": MoveResult(kind, tuple(sorted(names))),
            "world": self.world.snapshot(),
        }


def standin_letters(sensor_class):
    """The letters game bound over hand-written fillings: (world, sensor, binding)."""
    decl, office, world = ll.letters(), fx.Office(), DictWorld()
    sensor = sensor_class(world)
    binding = bd.bind(
        decl,
        [sensor],
        DictActuator(decl, world),
        components.Custodian(office.identify, office.persist, office.ledger_pipeline),
        oracle_calls=components.oracle_calls(office.measures),
        afforded=lambda u: u.action != "open" or bool(u.params.get("request")),
    )
    return world, sensor, binding


def opened(binding):
    """The state and values after the letters game's first resolution: rae opens case c1."""
    ev = Evaluator(binding, **BASE)
    x = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
    return ev.resolve(x, lask("rae", "open", "c1", {"request": "A letter for a grant"}, Shock()))


@pytest.mark.parametrize("sensor_class", [DictSensor, DictSensorApart])
def test_a_hand_written_sensor_and_actuator_are_bound_the_game_runs_and_its_listing_reads(
    sensor_class,
):
    """R-2: fillings that are not the kit's, with or without the optional copy; the listing is the kit's."""
    assert not issubclass(sensor_class, Sensor | bd.ClockSensor)
    world, _, binding = standin_letters(sensor_class)
    x, v = opened(binding)
    assert v["actuate.move_result"] == MoveResult("applied", ("request",))
    assert (
        world.records[("c1", "request")][0] == "A letter for a grant"
    )  # the declared write actuated
    shown = listing.evaluate(binding, x, "tok-rae")
    assert ("submit", "c1") in {(r.action, r.case) for r in shown.rows}  # what rae may do next
    _, _, kit_binding = letters_binding(EmulatedWorld({}))
    kit_x, _ = opened(kit_binding)
    assert shown == listing.evaluate(
        kit_binding, kit_x, "tok-rae"
    )  # the same, whatever fills the sensors


def standin_sensing(sensor_class):
    """The sensing game over hand-written fillings, one sensor to a variable: (sensors, binding, state)."""
    decl, post, world = ls.watch(), sx.Post(), DictWorld()
    for key, value in {("c1", "level"): 10.0, ("c1", "accepted"): 10.0}.items():
        world.put(key, value)
    for var in ("reading_a", "reading_b"):
        world.put(("c1", var), 10.0)
    sensors = [
        sensor_class(world, name, frozenset(claims))
        for name, claims in (("a", ["reading_a"]), ("b", ["reading_b"]), ("record", ["accepted"]))
    ]
    binding = bd.bind(
        decl,
        sensors,
        DictActuator(decl, world),
        components.Custodian(post.identify, None, post.ledger_pipeline),
    )
    return (
        sensors,
        binding,
        {"world": world.snapshot(), "held": HeldState({"c1": Pos("monitoring")})},
    )


def test_a_listing_reads_through_a_copy_when_the_sensor_offers_one_and_as_given_when_it_does_not():
    apart, with_apart, x_a = standin_sensing(DictSensorApart)
    plain, without, x_p = standin_sensing(DictSensor)
    assert listing.evaluate(with_apart, x_a, "tok-wes").rows  # the listing has rows to read for
    assert listing.evaluate(without, x_p, "tok-wes").rows
    assert [s.looks for s in apart] == [
        0,
        0,
        0,
    ]  # read apart: the original sensors were never looked at
    assert sum(s.looks for s in plain) > 0  # no copy to read through: the filling is read as given


def test_observation_offers_apart_only_when_every_sensor_offers_one():
    decl, world = ls.watch(), DictWorld()
    only_a, only_b = frozenset({"reading_a"}), frozenset({"reading_b"})
    assert not hasattr(bd.observation(decl, [DictSensor(world)], None), "apart")
    assert callable(bd.observation(decl, [DictSensorApart(world)], None).apart)
    both = [DictSensorApart(world, "a", only_a), DictSensorApart(world, "b", only_b)]
    assert callable(bd.observation(decl, both, None).apart)
    mixed = [DictSensorApart(world, "a", only_a), DictSensor(world, "b", only_b)]
    assert not hasattr(bd.observation(decl, mixed, None), "apart")
    kit = Sensor("k", EmulatedWorld({}), {"reading_a": "level"}, procedure="emulated read")
    assert not hasattr(bd.observation(decl, [kit, DictSensor(world, "b", only_b)], None), "apart")


def test_bind_checks_no_type_of_a_filling_and_takes_the_actuators_actuate_as_actuate():
    decl, world = ls.watch(), EmulatedWorld({("c1", "level"): 1.0})

    class Faking(Sensor):  # a subclass of the kit's: not refused
        def read(self, key, n):
            return Read(99.0, 1, "faking", n, "faked read", resolution_instant(n))

    class Overriding(Actuator):  # an overridden actuate: not refused
        def actuate(self, i):
            return {"move_result": None, "world": {}}

    assert isinstance(
        bd.bind(
            decl,
            [Faking("s", world, procedure="faked read")],
            Overriding(decl, world),
            CUSTODIAN(),
        ),
        bd.Bound,
    )
    foreign = SimpleNamespace(
        name="foreign",
        procedure="foreign",
        claims=None,
        reports=None,
        sense=lambda k, n: None,
        news=lambda n: [],
    )
    actuator = SimpleNamespace(actuate=lambda i: {"move_result": None, "world": {}})
    bound = bd.bind(decl, (foreign,), actuator, CUSTODIAN())
    assert bound.binds["actuate"] is actuator.actuate
    assert (
        bd.bind(decl, [], actuator, CUSTODIAN()).binds["actuate"] is actuator.actuate
    )  # none, even


def test_bind_has_one_form_and_a_binding_carries_neither_a_mode_nor_a_seal():
    parameters = list(inspect.signature(bd.bind).parameters)
    assert parameters == [
        "decl",
        "sensors",
        "actuators",
        "custodian",
        "oracle_calls",
        "afforded",
        "handler",
    ]
    assert {f.name for f in fields(bd.Bound)} == {f.name for f in fields(components.Declared)}


def test_the_clock_exclusion_is_set_on_a_copy_only_for_an_actuator_that_has_clocks():
    decl, world = ls.watch(), EmulatedWorld({("c1", "level"): 1.0})
    clock = bd.ClockSensor(lambda: datetime(2026, 1, 1, tzinfo=UTC), "t1")
    kit = Actuator(decl, world)
    actuated_by = bd.bind(decl, [clock], kit, CUSTODIAN()).binds["actuate"].__self__
    assert actuated_by is not kit and actuated_by.clocks == {"t1"} and kit.clocks == frozenset()
    plain = DictActuator(decl, DictWorld())
    assert not hasattr(plain, "clocks")
    bound = bd.bind(decl, [clock], plain, CUSTODIAN())
    assert bound.binds["actuate"].__self__ is plain  # a general actuator is never copied or touched
    assert not hasattr(plain, "clocks")


def test_emulated_bind_refuses_a_stand_in_and_binds_the_kits_own(emulated_bind):
    decl, emulated = ls.watch(), EmulatedWorld({("c1", "level"): 1.0})
    kit_sensor, kit_actuator = (
        Sensor("s", emulated, {"reading_a": "level"}, procedure="emulated read"),
        Actuator(decl, emulated),
    )
    clock = bd.ClockSensor(lambda: datetime(2026, 1, 1, tzinfo=UTC))
    assert isinstance(emulated_bind(decl, [kit_sensor, clock], kit_actuator, CUSTODIAN()), bd.Bound)

    class Faking(Sensor):
        pass

    class Overriding(Actuator):
        def actuate(self, i):
            return {"move_result": None, "world": {}}

    world = DictWorld()
    refused = [
        ([DictSensor(world)], kit_actuator),  # a sensor that is not the kit's
        (
            [Faking("s", emulated, procedure="emulated read")],
            kit_actuator,
        ),  # a subclass of the kit's sensor
        ([kit_sensor], DictActuator(decl, world)),  # an actuator that is not the kit's
        ([kit_sensor], Overriding(decl, emulated)),  # an actuate method that is not the kit's
        ([kit_sensor], kit_actuator.actuate),  # a function is no actuator
    ]
    for sensors, actuator in refused:
        with pytest.raises(AssertionError):
            emulated_bind(decl, sensors, actuator, CUSTODIAN())
