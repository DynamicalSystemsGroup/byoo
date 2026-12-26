"""The generic evaluator runs a toy step, and each run-time check catches its planted fault (D-5)."""

import pytest
from functional import evaluate as ev
from functional.model import Binding, Block, CrossWire, DataType, Filling, NullFill, Port
from functional.model import Role, Step, Tier, Wire


class Num(DataType):
    """A count."""


N = (Port("n", Num),)
SOURCE = Block("source", Role.BOUNDARY, Tier.BOUND, outputs=N)
GAIN = Block("gain", Role.POLICY, Tier.CONCRETE, outputs=(Port("k", Num),), null_filling=True)
SCALE = Block("scale", Role.POLICY, Tier.CONCRETE, (*N, Port("k", Num)), (Port("m", Num),))
TOTAL = (Port("total", Num),)
ACC = Block("acc", Role.MECHANISM, Tier.CONCRETE, (Port("m", Num), *TOTAL), TOTAL)
SHOW = Block("show", Role.CONTROL, Tier.ABSTRACT, TOTAL, (Port("out", Num),))
STEP = Step(
    "toy",
    (SHOW, ACC, SCALE, GAIN, SOURCE),  # out of order: the evaluator sorts by the wires
    (
        Wire(SOURCE, "n", SCALE, "n"),
        Wire(GAIN, "k", SCALE, "k"),
        Wire(SCALE, "m", ACC, "m"),
        Wire(ACC, "total", SHOW, "total"),
    ),
    (CrossWire(ACC, "total", ACC, "total", name="total"),),
    {"total"},
)
FILLS = {
    "scale": lambda i: {"m": i["n"] * i["k"]},
    "gain": NullFill("one"),
    "acc": lambda i: {"total": i["total"] + i["m"]},
}
KW = {
    "base": {"show": lambda i: {"out": i["total"]}},
    "constants": {"one": 1},
    "conforms": {Num: lambda v: isinstance(v, int)},
}


def toy(**fills):
    return Binding(Filling(STEP, "toy class", {**FILLS, **fills}), "toy", {"source": "the input"})


def feed(*ns):
    return [{"source": {"n": n}} for n in ns]


def test_a_run_carries_the_state_across_steps_and_gives_the_outputs():
    run = ev.run(toy(), {"total": 0}, feed(2, 3), **KW)
    assert run.trajectory == ({"total": 0}, {"total": 2}, {"total": 5})
    assert run.outputs == ({"show.out": 2}, {"show.out": 5})


def test_a_null_filling_gives_its_constant_and_a_callable_fill_is_evaluated():
    assert ev.run(toy(gain=lambda i: {"k": 10}), {"total": 0}, feed(2), **KW).outputs[-1] == {
        "show.out": 20
    }


def test_the_late_state_feeds_only_the_mechanisms():
    nxt, values = ev.Evaluator(toy(), **KW).step({"total": 0}, feed(1)[0], late={"total": 100})
    assert nxt == {"total": 101} and values["show.out"] == 101


@pytest.mark.parametrize(
    ("fills", "kw", "error"),
    [
        ({"scale": lambda i: {"wrong": 1}}, {}, ev.WrongPortError),  # planted: a fill's wrong port
        ({"scale": lambda i: {"m": "two"}}, {}, ev.ValueTypeError),  # planted: a wrong type
        ({"scale": lambda i: {"m": 1, "extra": 1}}, {}, ev.WrongPortError),
    ],
)
def test_a_fill_that_breaks_its_ports_or_types_is_caught(fills, kw, error):
    with pytest.raises(error):
        ev.run(toy(**fills), {"total": 0}, feed(1), **KW | kw)


@pytest.mark.parametrize(
    ("fills", "kw"),
    [
        ({"scale": "words, not a map"}, {}),  # planted: a fill that is not callable
        ({}, {"base": {}}),  # planted: the base's fill missing
        ({}, {"constants": {}}),  # planted: a null filling with no value
    ],
)
def test_a_missing_fill_is_refused_before_any_step(fills, kw):
    with pytest.raises(ev.MissingFillError):
        ev.Evaluator(toy(**fills), **KW | kw)


def test_a_type_with_no_predicate_is_refused():
    with pytest.raises(ev.EvaluationError, match="Num"):
        ev.Evaluator(toy(), **KW | {"conforms": {}})


@pytest.mark.parametrize(
    ("x0", "inputs", "error"),
    [
        ({"total": 0}, [{"source": {"n": 1.5}}], ev.ValueTypeError),
        ({"total": 0}, [{"source": {}}], ev.WrongPortError),
        ({"total": 0}, [{}], ev.WrongPortError),
        ({}, feed(1), ev.WrongPortError),
        ({"total": "zero"}, feed(1), ev.ValueTypeError),
    ],
)
def test_the_inputs_and_the_state_are_checked(x0, inputs, error):
    with pytest.raises(error):
        ev.run(toy(), x0, inputs, **KW)
