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


class _Ordered(OrderedDict):
    """A subclass of the ordered dict: it can override anything."""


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


def test_a_subclass_of_the_ordered_dict_is_refused():
    s = surface_layer.started_crates()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "act.weigh", _Ordered(mode="trial", params={}))
    assert getattr(got, "kind", None) == "surface:bad-arguments"
