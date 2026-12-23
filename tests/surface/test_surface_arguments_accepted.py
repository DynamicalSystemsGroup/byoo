"""The arguments of a call, in the forms callers hand them in: what the dispatcher took as a mapping before the
bounded-text work it still takes, and answers as it answers the same arguments in a plain dict (a subclass of an
ordered dict, which can override what it likes, is the one refusal)."""

from __future__ import annotations

import collections
import types
from collections import Counter, OrderedDict, defaultdict

import pytest
import surface_layer

# isort: split

from byoo_surface.layer import operations as ops
from shown_hostile import TRIPWIRE, _ticking
from surface_kit import ANA


class _Missing(dict):
    def __missing__(self, key):
        return 0


class _Noted(dict):
    kept = 1

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.note = "x"


class _Mapped(collections.abc.Mapping):
    def __init__(self, held):
        self._held = held

    def __getitem__(self, key):
        return self._held[key]

    def __iter__(self):
        return iter(self._held)

    def __len__(self):
        return len(self._held)


class _Ticking(OrderedDict):
    """A subclass of the ordered dict that overrides all it can but its iteration: nothing of it may run."""


_ticking(
    _Ticking,
    "keys",
    "items",
    "values",
    "get",
    "copy",
    "__getitem__",
    "__contains__",
    "__len__",
    "__eq__",
    "__hash__",
    "__repr__",
)


class _Iterating(OrderedDict):
    """A subclass of the ordered dict that iterates itself its own way."""


_ticking(_Iterating, "__iter__", "keys", "items", "__getitem__")


FORMS = {
    "OrderedDict": OrderedDict,
    "defaultdict": lambda held: defaultdict(int, held),
    "Counter": Counter,
    "a dict subclass with __missing__": _Missing,
    "a dict subclass with attributes": _Noted,
    "MappingProxyType": lambda held: types.MappingProxyType(dict(held)),
    "a Mapping that is no dict": _Mapped,
}
SHAPES = {
    "none given": ("surface.state", {}),
    "a trial": ("act.weigh", {"mode": "trial", "params": {}}),
    "an undeclared argument": ("act.weigh", {"mode": "trial", "params": {}, "zz": 1}),
    "a missing argument": ("act.weigh", {"params": {}}),
    "an ordered dict as a value": ("act.weigh", {"mode": "trial", "params": OrderedDict(a=1)}),
}


def _signature(got) -> tuple:
    return (type(got).__name__, getattr(got, "kind", ""), getattr(got, "found", ""))


@pytest.mark.parametrize("shape", SHAPES.values(), ids=list(SHAPES))
@pytest.mark.parametrize("form", FORMS.values(), ids=list(FORMS))
def test_arguments_in_a_form_a_caller_hands_them_in_are_answered_as_the_same_in_a_plain_dict(
    form, shape
):
    name, held = shape
    s = surface_layer.started_crates()
    plain = ops.call(s, ANA, surface_layer.INSTANCE, name, dict(held))
    got = ops.call(s, ANA, surface_layer.INSTANCE, name, form(held))
    assert _signature(got) == _signature(plain), got


def test_a_subclass_of_the_ordered_dict_that_overrides_its_iteration_is_refused_unread():
    s = surface_layer.started_crates()
    held = _Iterating(mode="trial", params={})
    TRIPWIRE.reset()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "act.weigh", held)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert getattr(got, "kind", None) == "surface:bad-arguments"


@pytest.mark.parametrize("shape", SHAPES.values(), ids=list(SHAPES))
def test_a_subclass_of_the_ordered_dict_that_does_not_override_its_iteration_is_copied_and_none_of_it_runs(
    shape,
):
    name, held = shape
    s = surface_layer.started_crates()
    plain = ops.call(s, ANA, surface_layer.INSTANCE, name, dict(held))
    given = _Ticking(held)
    TRIPWIRE.reset()
    got = ops.call(s, ANA, surface_layer.INSTANCE, name, given)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert _signature(got) == _signature(plain), got


def _bad_two() -> OrderedDict:
    """Two arguments of a kind no argument may be, so that the one refused first is the one met first."""
    return OrderedDict([("mode", "trial"), ("params", OrderedDict(a=1)), ("zz", OrderedDict(b=2))])


@pytest.mark.parametrize("how", ["move_to_end", "move_to_front", "pop_and_add"])
def test_an_ordered_dict_that_was_reordered_is_read_in_its_own_order(how):
    """The first argument refused, and its text, follow the order the ordered dict gives, not the order it was filled in."""
    held = _bad_two()
    if how == "move_to_end":
        held.move_to_end("params")
    elif how == "move_to_front":
        held.move_to_end("zz", last=False)
    else:
        held["params"] = held.pop("params")
    assert list(held) != list(_bad_two())
    s = surface_layer.started_crates()
    call = lambda given: ops.call(s, ANA, surface_layer.INSTANCE, "act.weigh", given)
    in_its_order = _signature(call(dict(held)))
    assert _signature(call(held)) == in_its_order
    assert _signature(call(dict(reversed(held.items())))) != in_its_order, (
        "the case does not tell the orders apart"
    )
