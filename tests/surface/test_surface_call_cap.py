"""The most values one call's arguments hold: 100000 by default, the store setting `call_values` (variable
`BYOO_SURFACE_CALL_VALUES`) raises or lowers it. A call over it is refused as every argument of the wrong shape
is, before any of its values is read: the hosted entry (the real `/mcp`, in a child process) takes a body of up
to 4 MiB, so a request must not cost more than the request body. The count is of values (a scalar where it stands, a
container once, the arguments themselves included), not of keys."""

from __future__ import annotations

import tracemalloc

import pytest
import surface_layer
import surface_producers  # noqa: F401 (registers the surface's drivers)
from support import budgets

# isort: split

from byoo_surface.layer import operations as ops
from byoo_surface.layer import store as layer_store
from byoo_surface.layer.refusals import Stop, SurfaceError
from byoo_surface.mcp import sdk
from byoo_surface.mcp.server import Service, hosted_app
from byoo_surface.stores.git import GitStore
from probes_kit import GRANTS
from surface_checks import problems
from surface_hosted import post
from surface_kit import ANA, bindings_for, kind_installed, surface

CAP = 100_000
WEIGHT = '{"mode":"trial","params":{"name":"c","crate":{"type":"crate","status":"open","weight":#,"colour":"red"}}}'
CRATE = '{"mode":"trial","params":{"crate":#}}'


def _have() -> None:
    assert "call_values" in layer_store.SETTING_VARIABLES, "there is no store setting `call_values`"


def _lists(n: int) -> str:
    return "[" + ",".join(["[]"] * n) + "]"


def _entries(n: int) -> str:
    return "{" + ",".join(f'"{i}":0' for i in range(n)) + "}"


def _call(s, values: int):
    """`surface.state` with an undeclared argument holding exactly `values` values in all (one more than the
    list: the arguments themselves): refused for the argument, or for the count."""
    return ops.call(s, ANA, surface_layer.INSTANCE, "surface.state", {"x": [0] * (values - 2)})


def _counted(got) -> bool:
    return isinstance(got, SurfaceError) and "call_values" in got.found


# ---- the default, and what the call does at the limit ------------------------------------------------------


def test_the_default_is_100000_values_and_a_call_at_the_limit_goes_on_and_one_more_is_refused():
    assert getattr(layer_store, "CALL_VALUES", None) == CAP
    s = surface_layer.started_crates()
    at, over = _call(s, CAP), _call(s, CAP + 1)
    assert not _counted(at) and at.kind == "surface:bad-arguments"
    assert _counted(over) and over.kind == "surface:bad-arguments"
    assert str(CAP) in over.found and problems([over]) == []
    assert "\n" not in over.found + over.where + over.required


def test_the_texts_of_the_refusal_name_the_limit_and_the_setting_and_show_no_value():
    s = surface_layer.started_crates()
    got = ops.call(
        s, ANA, surface_layer.INSTANCE, "surface.state", {"x": [["secret"] for _ in range(CAP)]}
    )
    assert _counted(got)
    assert "secret" not in repr(got)
    assert got.where == "operation `surface.state`" and "100000" in got.required


def test_one_container_met_again_is_counted_once_and_each_distinct_one_is_counted():
    """A library entry shares parts (JSON cannot): a list repeated a hundred thousand times holds one value."""
    s = surface_layer.started_crates()
    shared, own = [], [[] for _ in range(CAP + 1)]
    assert not _counted(
        ops.call(s, ANA, surface_layer.INSTANCE, "surface.state", {"x": [shared] * (CAP + 1)})
    )
    assert _counted(ops.call(s, ANA, surface_layer.INSTANCE, "surface.state", {"x": own}))


WIDE = {
    "a million empty lists": lambda: {"x": [[] for _ in range(10**6)]},
    "a million entries": lambda: {"x": {str(i): 0 for i in range(10**6)}},
    "a million scalars": lambda: {"x": [0] * 10**6},
}


@pytest.mark.parametrize("build", WIDE.values(), ids=list(WIDE))
def test_the_count_of_a_wide_argument_holds_memory_to_the_values_it_counts_not_to_the_width(build):
    """The memory the count takes is the ids of what it has counted, whatever the width of the level it is on."""
    value = build()
    tracemalloc.start()
    tracemalloc.reset_peak()
    try:
        over = ops._holds_more_than(value, CAP)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert over
    assert peak <= budgets.held_under(20 * 10**6), (
        f"the count held {peak / 1e6:.0f} MB for a limit of {CAP} values"
    )


# ---- the store setting --------------------------------------------------------------------------------------


def _in(tmp_path, **settings):
    store = GitStore(tmp_path / "store", **settings)
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", surface_layer.INSTANCE, ana=GRANTS),
        store=store,
    )
    return s


def test_a_store_setting_raises_the_limit_and_lowers_it(tmp_path):
    _have()
    raised, lowered = _in(tmp_path / "a", call_values=CAP * 2), _in(tmp_path / "b", call_values=50)
    assert not _counted(_call(raised, CAP + 1)) and _counted(_call(raised, CAP * 2 + 1))
    assert not _counted(_call(lowered, 50)) and _counted(_call(lowered, 51))


@pytest.mark.parametrize(
    "value", [0, -1, 1.5, "12", True, layer_store.CALL_VALUES_MAX + 1, 10**30], ids=repr
)
def test_a_setting_that_is_no_whole_number_in_range_is_refused_naming_the_setting(tmp_path, value):
    _have()
    with pytest.raises(Stop) as refused:
        GitStore(tmp_path / "s", call_values=value)
    error = refused.value.error
    assert error.kind == "surface:bad-arguments" and "\n" not in error.found
    assert "`call_values`" in error.found and "`call_values`" in error.where


def test_the_largest_setting_is_taken_and_set_limits_checks_it(tmp_path):
    _have()
    largest = layer_store.CALL_VALUES_MAX
    store = GitStore(tmp_path / "s", call_values=largest)
    assert store.call_values == largest and GitStore(tmp_path / "t").call_values == CAP
    with pytest.raises(Stop):
        store.set_limits(call_values=0)
    assert store.call_values == largest


@pytest.mark.parametrize(
    "text", ["0", "-5", "1.5", "12x", "", " 7", str(10**30), str(layer_store.CALL_VALUES_MAX + 1)]
)
def test_an_invalid_variable_is_refused_naming_the_variable(text):
    _have()
    with pytest.raises(Stop) as refused:
        layer_store.limits_from({"BYOO_SURFACE_CALL_VALUES": text})
    assert "BYOO_SURFACE_CALL_VALUES" in refused.value.error.found + refused.value.error.where


def test_the_variable_gives_the_setting_and_a_store_that_takes_none_is_refused():
    _have()
    assert layer_store.limits_from({"BYOO_SURFACE_CALL_VALUES": "250000"}) == {
        "call_values": 250_000
    }
    with pytest.raises(Stop) as refused:
        layer_store.apply_limits(object(), {"call_values": 5}, "here")
    assert "BYOO_SURFACE_CALL_VALUES" in refused.value.error.found


# ---- the hosted entry ---------------------------------------------------------------------------------------

HOSTED = [
    ("a million empty lists as a weight", "act.pack", WEIGHT.replace("#", _lists(10**6))),
    ("a million empty lists as the crate", "act.pack", CRATE.replace("#", _lists(10**6))),
    ("a dict of 380000 entries as a weight", "act.pack", WEIGHT.replace("#", _entries(380_000))),
    ("a dict of 380000 entries as an argument", "surface.state", '{"x":' + _entries(380_000) + "}"),
]


@pytest.mark.parametrize(("what", "tool", "arguments"), HOSTED, ids=[h[0] for h in HOSTED])
def test_the_hosted_entry_refuses_what_a_body_of_4_mib_can_hold_at_once_and_with_little_memory(
    what, tool, arguments
):
    got = post(tool, arguments)
    assert not got.get("killed"), "the entry grew past a gigabyte"
    assert got["status"] == 200 and "call_values" in got["reply"], got["reply"][:300]
    assert got["seconds"] <= budgets.seconds(1.0), (
        f"{got['seconds']:.1f} s: the body itself takes about 0.2"
    )
    assert got["grew_mb"] <= budgets.held_under(220 * 10**6) / 10**6, (
        f"grew {got['grew_mb']:.0f} MB: the body is parsed in about 175"
    )


# ---- the body limit of the hosted entry ----------------------------------------------------------------------

MIB4 = 4 * 1024 * 1024


def test_the_body_limit_of_the_hosted_entry_is_given_to_the_sdk_at_4_mib_and_holds_over_http(
    monkeypatch,
):
    """The SDK's own default is 4 MiB; the surface names it, so that an upgrade cannot lift it unseen."""
    seen: dict = {}
    real = sdk.StreamableHTTPSessionManager

    class Recording(real):
        def __init__(self, *args, **kwargs):
            seen.update(kwargs)
            super().__init__(*args, **kwargs)

    monkeypatch.setattr(sdk, "StreamableHTTPSessionManager", Recording)
    url = "http://127.0.0.1:1/mcp"
    hosted_app(
        Service(surface_layer.started_crates(), surface_layer.INSTANCE),
        lambda t: None,
        url,
        "https://i",
    )
    assert seen.get("max_request_body_size") == getattr(sdk, "REQUEST_BYTES", None) == MIB4
    assert post("", "x" * (MIB4 + 1))["status"] == 413
    assert post("", "x" * MIB4)["status"] != 413
