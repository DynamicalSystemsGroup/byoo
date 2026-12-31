"""The generic evaluator runs a toy resolution, and each run-time check catches its planted fault (D-5)."""

import pytest
from functional import evaluate as ev
from functional import model as m
from functional.model import Block, Port, Role, Tier


class Num(m.DataType):
    """A count."""


N = (Port("n", Num),)
SOURCE = Block("source", Role.BOUNDARY, Tier.BOUND, outputs=N)
GAIN = Block("gain", Role.POLICY, Tier.CONCRETE, outputs=(Port("k", Num),), null_filling=True)
SCALE = Block("scale", Role.POLICY, Tier.CONCRETE, (*N, Port("k", Num)), (Port("m", Num),))
TOTAL = (Port("total", Num),)
ACC = Block("acc", Role.MECHANISM, Tier.CONCRETE, (Port("m", Num), *TOTAL), TOTAL)
SHOW = Block("show", Role.CONTROL, Tier.ABSTRACT, TOTAL, (Port("out", Num),))
PEEK = Block("peek", Role.POLICY, Tier.CONCRETE, TOTAL, (Port("was", Num),))  # reads the carry
RESOLUTION = m.Resolution(
    "toy",
    (SHOW, ACC, SCALE, GAIN, PEEK, SOURCE),  # out of order: the evaluator sorts by the wires
    (
        m.Wire(SOURCE, "n", SCALE, "n"),
        m.Wire(GAIN, "k", SCALE, "k"),
        m.Wire(SCALE, "m", ACC, "m"),
        m.Wire(ACC, "total", SHOW, "total"),
    ),
    (
        m.CrossWire(ACC, "total", ACC, "total", name="total"),
        m.CrossWire(ACC, "total", PEEK, "total", name="total"),
    ),
    {"total"},
)
FILLS = {
    "scale": lambda i: {"m": i["n"] * i["k"]},
    "gain": m.NullFill("one"),
    "acc": lambda i: {"total": i["total"] + i["m"]},
    "peek": lambda i: {"was": i["total"]},
}
KW = {
    "base": {"show": lambda i: {"out": i["total"]}},
    "constants": {"one": 1},
    "conforms": {Num: lambda v: isinstance(v, int)},
}


def toy(**fills):
    return m.Binding(
        m.Filling(RESOLUTION, "toy", {**FILLS, **fills}), "toy", {"source": "the input"}
    )


def feed(*ns):
    return [{"source": {"n": n}} for n in ns]


def test_a_run_carries_the_state_across_resolutions_and_gives_the_outputs():
    run = ev.run(toy(), {"total": 0}, feed(2, 3), **KW)
    assert run.trajectory == ({"total": 0}, {"total": 2}, {"total": 5})
    assert run.outputs == ({"show.out": 2}, {"show.out": 5})


def test_a_null_filling_gives_its_constant_and_a_callable_fill_is_evaluated():
    run = ev.run(toy(gain=lambda i: {"k": 10}), {"total": 0}, feed(2), **KW)
    assert run.outputs[-1] == {"show.out": 20}


def test_the_late_state_feeds_only_the_mechanisms():
    nxt, values = ev.Evaluator(toy(), **KW).resolve({"total": 0}, feed(1)[0], late={"total": 100})
    assert values["peek.was"] == 0  # a Policy reads x
    assert nxt == {"total": 101} and values["show.out"] == 101  # the Mechanism reads late


@pytest.mark.parametrize(
    ("fills", "error", "match"),
    [
        ({"scale": lambda i: {"wrong": 1}}, ev.WrongPortError, "scale: gives"),  # wrong port
        ({"scale": lambda i: {"m": 1, "extra": 1}}, ev.WrongPortError, "scale: gives"),
        ({"scale": lambda i: {1: 1, "m": 1}}, ev.WrongPortError, r"\['1', 'm'\]"),  # a non-str key
        ({"scale": lambda i: {"m": "two"}}, ev.ValueTypeError, "scale.m"),  # planted: wrong type
    ],
)
def test_a_fill_that_breaks_its_ports_or_types_is_caught(fills, error, match):
    with pytest.raises(error, match=match):
        ev.run(toy(**fills), {"total": 0}, feed(1), **KW)


@pytest.mark.parametrize(
    ("fills", "kw", "match"),
    [
        ({"scale": "words, not a map"}, {}, "'scale' has no callable fill"),  # planted
        ({}, {"base": {}}, "'show' has no callable fill .the base's"),  # planted: base missing
        ({}, {"constants": {}}, "null filling 'one' has no value"),  # planted: no constant
    ],
)
def test_a_missing_fill_is_refused_before_any_resolution(fills, kw, match):
    with pytest.raises(ev.MissingFillError, match=match):
        ev.Evaluator(toy(**fills), **KW | kw)


@pytest.mark.parametrize(
    ("name", "error"),
    [
        ("scale", m.WrongTierError),  # planted: the base overriding a game's fill
        ("gain", m.WrongTierError),  # planted: the base naming a folded block
        ("nowhere", m.DeclarationError),  # planted: the base naming no block
    ],
)
def test_the_base_fills_only_abstract_blocks(name, error):
    base = KW["base"] | {name: lambda i: {"m": 999}}
    with pytest.raises(error, match=name):
        ev.Evaluator(toy(), **KW | {"base": base})


@pytest.mark.parametrize(
    ("kw", "error", "match"),
    [
        ({"conforms": {}}, ev.EvaluationError, "Num has no predicate"),
        ({"constants": {"one": "1"}}, ev.ValueTypeError, "gain.k"),  # a constant of wrong type
    ],
)
def test_a_type_with_no_predicate_or_a_constant_of_the_wrong_type_is_refused(kw, error, match):
    with pytest.raises(error, match=match):
        ev.Evaluator(toy(), **KW | kw)


@pytest.mark.parametrize(
    ("x0", "inputs", "late", "error", "match"),
    [
        ({"total": 0}, [{"source": {"n": 1.5}}], None, ev.ValueTypeError, "source.n"),
        ({"total": 0}, [{"source": {}}], None, ev.WrongPortError, "source: gives"),
        ({"total": 0}, [{}], None, ev.WrongPortError, "inputs"),
        ({}, feed(1), None, ev.WrongPortError, "^state"),
        ({"total": "zero"}, feed(1), None, ev.ValueTypeError, "state.total"),
        ({"total": 0}, feed(1), {}, ev.WrongPortError, "late state"),
        ({"total": 0}, feed(1), {"total": "x"}, ev.ValueTypeError, "late state.total"),
    ],
)
def test_the_inputs_and_the_states_are_checked(x0, inputs, late, error, match):
    with pytest.raises(error, match=match):
        ev.Evaluator(toy(), **KW).resolve(x0, inputs[0], late=late)


def test_a_loop_that_leaves_two_ports_is_refused():
    two = m.CrossWire(SCALE, "m", PEEK, "total", name="total")
    resolution = m.Resolution(
        "two", RESOLUTION.blocks, RESOLUTION.wires, (RESOLUTION.cross[0], two), {"total"}
    )
    binding = m.Binding(m.Filling(resolution, "c", FILLS), "i", {"source": "the input"})
    with pytest.raises(ev.EvaluationError, match="loop 'total' leaves two ports"):
        ev.Evaluator(binding, **KW)


class Txt(m.DataType):
    """A word."""


def test_a_null_coupling_s_input_is_left_out_and_a_constant_may_differ_by_port():
    pair = Block(
        "pair", Role.POLICY, Tier.CONCRETE, outputs=(*N, Port("w", Txt)), null_filling=True
    )
    use = Block("use", Role.POLICY, Tier.CONCRETE, (*N, Port("w", Txt), Port("m", Num)), N)
    out = Block("out", Role.CONTROL, Tier.CONCRETE, N, N)
    wires = (m.Wire(SOURCE, "n", use, "m", coupling="K"), m.Wire(pair, "n", use, "n"))
    wires += (m.Wire(pair, "w", use, "w"), m.Wire(use, "n", out, "n"))
    resolution = m.Resolution("k", (SOURCE, pair, use, out), wires, couplings={"K": ("a", "b")})
    seen = []
    fills = {"pair": m.NullFill("none"), "use": lambda i: seen.append(dict(i)) or {"n": i["n"]}}
    filling = m.Filling(resolution, "c", fills | {"out": lambda i: dict(i)}, null_couplings={"K"})
    binding = m.Binding(filling, "i", {"source": "the input"})
    conforms = KW["conforms"] | {Txt: lambda v: isinstance(v, str)}
    constants = {"none": ev.ByPort(n=0, w="")}
    run = ev.run(binding, {}, feed(3), constants=constants, conforms=conforms)
    # The source's 3 never reaches use.m: its wire left with the null coupling.
    assert seen == [{"n": 0, "w": ""}]
    assert run.outputs == ({"out.n": 0},)
    with pytest.raises(ev.ValueTypeError, match="pair.w"):  # one value for both ports fails
        ev.Evaluator(binding, constants={"none": 0}, conforms=conforms)
    with pytest.raises(ev.WrongPortError, match="typo"):  # a ByPort key no port has
        ev.Evaluator(binding, constants={"none": ev.ByPort(n=0, w="", typo=1)}, conforms=conforms)
    anything = conforms | {Num: lambda v: True, Txt: lambda v: True}
    whole = {"n": 0, "w": ""}  # a plain mapping is one value, on every port, unsplit
    seen.clear()
    ev.run(binding, {}, feed(1), constants={"none": whole}, conforms=anything)
    assert seen == [{"n": whole, "w": whole}]


def doubled(fill):
    return lambda i: {k: 2 * v for k, v in fill(i).items()}


def test_an_around_wrapper_is_applied_to_the_fill_given_and_an_unknown_block_is_refused():
    out = ev.Evaluator(toy(), around={"scale": doubled}, **KW)
    shown = out.resolve({"total": 0}, feed(2)[0])[1]["show.out"]
    assert shown == 4  # n 2 times k 1 is 2, doubled
    with pytest.raises(m.DeclarationError, match="around"):
        ev.Evaluator(toy(), around={"nowhere": doubled}, **KW)


def test_run_keeps_a_base_that_has_no_fills_but_wrappers():
    empty = ev.Base({}, around={"nowhere": doubled})
    kw = {**KW, "base": empty}
    with pytest.raises(
        Exception
    ) as got:  # the unknown block is refused before the missing fill is noticed
        ev.run(toy(), {"total": 0}, feed(2), **kw)
    assert isinstance(got.value, m.DeclarationError), got.value


def test_a_copy_of_a_base_keeps_its_wrappers():
    b = ev.Base({"show": 1}, around={"scale": doubled})
    for copy in (b | {"show": 2}, b.copy(), ev.Base(b)):
        assert isinstance(copy, ev.Base) and getattr(copy, "around", None) == b.around
    assert ev.Base(b, around={}).around == {}
