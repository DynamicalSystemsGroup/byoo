"""A state the step can be asked about never raises out of its version, and an ordinary state keeps its text (round 2).

The review of the first round found three states on which the version failed: a default mapping whose factory has no
`__name__` (a partial, an instance, a lambda: the step refuses such a state, as it did at cb0fbf04, and the version it asks
first must not raise nor run anything of the factory); an ordinary state with a text ending in `)`, `}`, a quote or `j`
beside a whole number of 14001 to 14284 bits (written in hex where JSON wrote digits: the golden versions are those of
cb0fbf04); and an ordered mapping whose order changed in place (`move_to_end`), which was read in storage order.
"""

from __future__ import annotations

import functools
import json
import time
from collections import OrderedDict, defaultdict

import pytest
from step_kit import SEED, make, req
from support import budgets

from byoo.step import InMemoryTrialPort
from byoo.step.state import plain_copy, state_version, version_text

TICKS: list[str] = []


class Ticking:
    """A factory of an author's class: nothing of it may run."""

    def __getattr__(self, name):
        TICKS.append(name)
        raise RuntimeError(name)

    def __call__(self):
        TICKS.append("call")
        return []

    def __eq__(self, other):
        TICKS.append("eq")
        return False

    def __hash__(self):
        TICKS.append("hash")
        return 1

    def __repr__(self):
        TICKS.append("repr")
        return "x"


FACTORIES = {
    "a partial": lambda: functools.partial(list),
    "an instance of an author's class": Ticking,
    "a lambda": lambda: lambda: [1],
    "an author's type": lambda: type("Made", (), {}),
}


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


@pytest.fixture(autouse=True)
def clean():
    TICKS.clear()
    yield
    TICKS.clear()


def held(factory):
    records = json.loads(json.dumps(SEED))
    records[next(iter(records))]["note"] = defaultdict(factory)
    return InMemoryTrialPort(stage="", records=records)


@pytest.mark.parametrize("name", FACTORIES)
def test_the_version_of_a_default_mapping_with_a_factory_of_no_name_is_a_text(name):
    got = caught(held(FACTORIES[name]()).version)
    assert isinstance(got, str), repr(got)[:120]
    assert TICKS == []


@pytest.mark.parametrize("op", ["trial", "land"])
@pytest.mark.parametrize("name", FACTORIES)
def test_the_step_refuses_a_state_with_such_a_factory_as_it_did_at_cb0fbf04(name, op):
    step, _ = make(port=held(FACTORIES[name]()))
    got = caught(getattr(step, op), req("put", books={}))
    assert type(got).__name__ == "Refusal", repr(got)[:120]
    assert got.kind == "declaration-unmet"
    assert TICKS == []


def test_default_mappings_of_the_stdlib_factories_are_told_apart_by_the_factory():
    texts = {version_text([defaultdict(f)]) for f in (list, dict, set, int, str, None)}
    assert len(texts) == 6


GOLDEN = {
    (14000, "x (y)"): "9522908bb4d26ac1f5a45e08ac5321bb06186ab5f74b59f27f2745bbecc3752e",
    (14000, "{x}"): "0431e8d8f24aa218de4e9a2e94c0e987117f539b71189ce8ffb43ba60d4cfd33",
    (14000, "it'"): "dff160445aae86a54ae5a3673dbff47c495928746451eba2a40391316c377a6e",
    (14000, 'q"'): "b5db288d767415f44f97f63df3a19816e521928dacca763747f76b42a43655e3",
    (14000, "Raj"): "e3b1a26aace8d9248e37554caeb684e8ed46551a12a2c827951fb521fea80b8b",
    (14000, "plain"): "9b8ef84334b290551fc622715d4b29299d35bad2dc2d83728fde20ecca11bd18",
    (14001, "x (y)"): "3af3133c08c804e6c6120df578894c505ba0816c240ccdbe7a089a2fd9a192ce",
    (14001, "{x}"): "82af216e7ccf096fec8df6e586586fbbcd109dbf3bfa949ceaf68c0663817974",
    (14001, "it'"): "4427d3a9d2112aeb5fa56a4f84b877ad065611538b9b44c194e6017ece112e69",
    (14001, 'q"'): "45ffbea75ed352a337a1033cf4702dca09d7e7eaf3d0c5e473bf07092a1e5891",
    (14001, "Raj"): "9c5732f05b974784cdbeb9154a97eef11d9acd237cc4b8fb0ae8ff4544c46efd",
    (14001, "plain"): "031dc7d060277333fd19634ac4a9cb315af68f56d660f2dd6cb20190a85f54f5",
    (14284, "x (y)"): "f8991a62672f7947c3bc2f59e84bdbb53892d3b9ad10c77f7d99ab2609861e23",
    (14284, "{x}"): "7889efc4a43c52936a5d4c82c63d6b99c04e040ae7f22df7f5f1b7864edecad6",
    (14284, "it'"): "5aeebe09148f7625a9ffbcfa41683ce047a93b9448222566778d6e4e51dc4091",
    (14284, 'q"'): "2fc6671c23f44cbf905bd4346e2aec8f2b450c822f640b8d0ac61af40f3deb00",
    (14284, "Raj"): "354f9d771ed5bf6996edb90aeda2a40a57854cb58967d345e172ea8825075e3c",
    (14284, "plain"): "87952a6382f31c931de71421b82f458f57b6cf40dd1ed0142f0068a68693f7d1",
    (14285, "x (y)"): "88fe15e846a8063ba491bd77061982801f4d3f3750f6a26221ae561b685a7709",
    (14285, "{x}"): "7fd7559467b12d7c8791681e23faab6c232f8b95288ff3a95acde935a39a7a5e",
    (14285, "it'"): "2c102adceab9c646e4a7558a3267e7a2b3d442eb269df3432a8d0a5ac0fe4661",
    (14285, 'q"'): "73869ded46a7f4524ca7c72703de5cde4a9f568b2da48155d9760f067feac6e6",
    (14285, "Raj"): "f020b00be047247d366570777d54c9018c004716f95050ee9ad2a7b43bbcb47b",
    (14285, "plain"): "4e5fa24c852d223bfa18479e21f2843485ee63f081346e3c3c0b6faa35f9e05f",
}


@pytest.mark.parametrize(("bits", "text"), GOLDEN)
def test_an_ordinary_state_with_a_whole_number_near_the_limit_keeps_the_version_of_cb0fbf04(
    bits, text
):
    note = {"a": text, "n": 2 ** (bits - 1)}
    assert state_version("s", {"b": {"type": "book", "note": note}}) == GOLDEN[(bits, text)]


def moved_to_end():
    od = OrderedDict([("a", 1), ("b", 2)])
    od.move_to_end("a")
    return od


def moved_to_front():
    od = OrderedDict([("a", 1), ("b", 2)])
    od.move_to_end("b", last=False)
    return od


def popped_and_added():
    od = OrderedDict([("a", 1), ("b", 2), ("c", 3)])
    od.popitem(last=False)
    od["a"] = 1
    return od


ORDERS = {
    "moved to the end": (moved_to_end, [("b", 2), ("a", 1)]),
    "moved to the front": (moved_to_front, [("b", 2), ("a", 1)]),
    "popped and added": (popped_and_added, [("b", 2), ("c", 3), ("a", 1)]),
}


@pytest.mark.parametrize("name", ORDERS)
def test_the_version_of_an_ordered_mapping_follows_its_own_order(name):
    make_od, order = ORDERS[name]
    od = make_od()
    built = OrderedDict(order)
    assert list(od) == list(built)
    assert version_text([od]) == version_text([built])
    assert version_text([od]) == version_text([plain_copy(od)])


def test_ordered_mappings_of_two_orders_have_two_versions_whatever_was_done_to_them():
    assert version_text([OrderedDict([("a", 1), ("b", 2)])]) != version_text([moved_to_end()])


def records(n, tail):
    return {
        f"r{i}": {"type": "book", "title": f"T{i} {tail}", "tags": ["a", {"k": i}], "s": "open"}
        for i in range(n)
    }


def best_of_both(first, second, runs=5):
    """The fastest of `runs` timings of each of `first` and `second`, timed in turn (one of each, then again), so
    that a load that comes and goes during the run slows both sides alike and the fastest of each is kept."""
    out = [float("inf"), float("inf")]
    for _ in range(runs):
        for i, fn in enumerate((first, second)):
            start = time.perf_counter()
            fn()
            out[i] = min(out[i], time.perf_counter() - start)
    return out


@pytest.mark.parametrize("tail", ["(x)", "{x}", "it's'", 'say "hi"', "Raj"])
def test_the_version_of_20000_records_each_holding_a_text_with_such_a_tail_costs_little_more_than_json(
    tail,
):
    state = records(20000, tail)
    version, as_json = best_of_both(
        lambda: state_version("", state),
        lambda: json.dumps(["", state], sort_keys=True, default=repr),
    )
    assert version < 6 * as_json + budgets.seconds(0.02), (version, as_json)


def test_a_default_mapping_of_a_stdlib_factory_is_written_by_the_name_of_the_factory():
    assert version_text([defaultdict(list)]) == '[{"<defaultdict>": ["list", {}]}]'
    assert version_text([defaultdict(None)]) == '[{"<defaultdict>": [null, {}]}]'


@pytest.mark.parametrize("bits", [14001, 14284])
def test_a_whole_number_near_the_limit_is_written_in_digits_by_the_writer_of_other_states_too(bits):
    n = 2 ** (bits - 1)
    for state in ({(1,): 1, "n": n}, {"a": "Decimal('1')", "n": n}, {"n": n, "m": [n]}):
        text = version_text(["s", state])
        assert str(n) in text and "<int" not in text
