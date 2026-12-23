"""The arguments of a dispatcher call, as a caller can build them: a dict subclass that overrides every method it
could be read with, a key that is no text. No method of the value runs, whatever the call is refused for."""

from __future__ import annotations

import pytest
import surface_layer

# isort: split

from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import RAISED, SurfaceError, data
from byoo_surface.mcp import tools
from shown_hostile import TRIPWIRE, HostileStr, _ticking
from surface_checks import problems
from surface_kit import ANA


class _Dict(dict):
    """A dict whose every method, the ones that read it included, ticks the tripwire and raises."""


_ticking(
    _Dict,
    "__iter__",
    "keys",
    "__getitem__",
    "items",
    "values",
    "get",
    "__len__",
    "__contains__",
    "copy",
    "__bool__",
    "__eq__",
    "__repr__",
)


@pytest.mark.parametrize("arguments", [lambda: _Dict(x=1), lambda: _Dict()], ids=["held", "empty"])
def test_a_dict_subclass_that_overrides_every_method_is_copied_without_running_one(arguments):
    s = surface_layer.started_crates()
    value = arguments()
    TRIPWIRE.reset()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "surface.state", value)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert problems([got]) == []


@pytest.mark.parametrize(
    "held", [surface_layer._Key, lambda: (surface_layer._Key(),)], ids=["key", "tuple"]
)
@pytest.mark.parametrize("level", ["top", "params"])
def test_a_key_that_is_no_text_is_shown_by_its_kind_without_a_method_of_it(held, level):
    s = surface_layer.started_crates()
    key = held()
    arguments = {key: 1} if level == "top" else {"mode": "land", "params": {key: 1}}
    TRIPWIRE.reset()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "act.weigh", arguments)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert getattr(got, "kind", None) != RAISED and problems([got]) == []


class _Late:
    """A key that is hashed only to be stored: a hash it is asked for afterwards is a method of the value that ran."""

    __slots__ = ()

    def __hash__(self) -> int:
        TRIPWIRE.tick("_Late.__hash__")
        return 7

    def __eq__(self, other: object) -> bool:
        TRIPWIRE.tick("_Late.__eq__")
        return self is other


class _Plain(dict):
    """A subclass that overrides nothing."""


class _Copying(dict):
    """A subclass that overrides what copies it, without iterating it."""


_ticking(
    _Copying, "copy", "items", "keys", "values", "get", "__getitem__", "__len__", "__contains__"
)


class _Iterating(_Copying):
    """... and its iteration too."""


_ticking(_Iterating, "__iter__")


@pytest.mark.parametrize("held", [dict, _Plain, _Copying, _Iterating], ids=lambda t: t.__name__)
def test_a_key_is_not_hashed_again_when_the_arguments_are_copied(held):
    s = surface_layer.started_crates()
    arguments = held()
    TRIPWIRE.reset()
    dict.__setitem__(arguments, _Late(), 1)
    TRIPWIRE.reset()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "act.weigh", arguments)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert getattr(got, "kind", None) != RAISED and problems([got]) == []


def test_a_subclass_that_iterates_itself_its_own_way_is_refused_not_read():
    s = surface_layer.started_crates()
    arguments = _Iterating()
    dict.__setitem__(arguments, "x", 1)
    TRIPWIRE.reset()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "surface.state", arguments)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert getattr(got, "kind", None) == "surface:bad-arguments" and problems([got]) == []


def test_a_subclass_that_overrides_nothing_is_taken_as_a_dict():
    s = surface_layer.started_crates()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "surface.state", _Plain())
    assert not isinstance(got, SurfaceError), got


@pytest.mark.parametrize(
    "key", [lambda: HostileStr("k"), lambda: HostileStr("k" * 5000)], ids=["short", "long"]
)
def test_a_text_subclass_as_a_key_of_data_is_the_text_it_holds_made_without_a_method_of_it(key):
    held = {key(): 1}
    TRIPWIRE.reset()
    got = data(held)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert [type(k) for k in got] == [str] and list(got.values()) == [1]


def test_a_text_subclass_as_a_key_of_a_result_is_shown_without_a_method_of_it():
    """The adapter makes the tool result of whatever an operation returns, through `data`."""
    held = {HostileStr("k" * 5000): {HostileStr("j"): 1}}
    TRIPWIRE.reset()
    rendered = tools.result(held)
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    assert problems([rendered]) == []


def _deep(n: int) -> list:
    out: list = []
    for _ in range(n):
        out = [out]
    return out


@pytest.mark.parametrize(
    "detail",
    [lambda: {str(i): [i] for i in range(10**6)}, lambda: _deep(100_000), lambda: ["x" * 10**6]],
    ids=["a million entries", "a hundred thousand deep", "a megabyte text"],
)
def test_the_detail_of_a_surface_error_is_bounded_whatever_it_holds(detail):
    error = SurfaceError("surface:x", "found", "where", "required", detail())
    try:
        found = problems([error]) + problems([tools.result(error)])
    except RecursionError:
        raise AssertionError("the error's detail cannot be serialised: RecursionError") from None
    assert found == []
