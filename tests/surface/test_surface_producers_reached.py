"""A driver puts its value where each producer registered for it shows it: with two different plain texts as the
value, the texts each producer is called with and ends with are different, producer by producer (a driver that
reaches a producer with another value, or none, proves nothing about that producer)."""

from __future__ import annotations

import ast
import dataclasses
import sys
import threading
import types
from pathlib import Path, PurePath
from typing import Any

import pytest
import surface_layer  # noqa: F401 (puts tests/shown on the path)

# isort: split

from byoo_surface.stores import git
from shown_drivers import DRIVERS, code_of
from shown_hostile import ODD, register_hostile
from surface_producers import rows

register_hostile("an odd text", lambda: ODD[:300] + "one", name_like=True)
register_hostile("another odd text", lambda: ODD[:300] + "two", name_like=True)
NAMES_OF_DRIVERS = sorted({driver for *_, driver in rows()})


def _texts(value: Any, depth: int = 4) -> set[str]:
    """The texts of a variable: itself if a text, else (to a depth of four) what a container or record holds."""
    if type(value) is str:
        return {value} if len(value) < 5000 else set()
    if type(value) is bytes and len(value) < 5000:
        return {value.decode("utf-8", "replace")}
    if isinstance(value, PurePath):
        return {str(value)}
    if depth == 0:
        return set()
    if isinstance(value, dict):
        value = [*dict.keys(value), *dict.values(value)]
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        value = [getattr(value, f.name, None) for f in dataclasses.fields(value)]
    if type(value) in (list, tuple, set, frozenset):
        return set().union(*(_texts(x, depth - 1) for x in list(value)[:50]))
    return set()


def _seen(driver: str, label: str, watch: dict[types.CodeType, list[Any]]) -> dict[Any, set]:
    """What each watched function was called with and ended with, the texts among its variables."""
    seen: dict[Any, set] = {key: set() for keys in watch.values() for key in keys}

    def profile(frame: types.FrameType, event: str, arg: Any) -> None:
        if event in ("call", "return") and frame.f_code in watch:
            held = frozenset((k, s) for k, v in list(frame.f_locals.items()) for s in _texts(v))
            for key in watch[frame.f_code]:
                seen[key].add(held)

    sys.setprofile(profile)
    threading.setprofile(profile)
    try:
        list(DRIVERS[driver].run(DRIVERS[driver].hostile()[label]()))
    finally:
        sys.setprofile(None)
        threading.setprofile(None)
    return seen


PAIRS = (
    ("an odd text", "another odd text"),
    ("a short odd mixed text", "4001 characters"),
    ("1001 characters", "4001 characters"),
    ("empty", "a str subclass"),
)
"""Two values to run a driver with: a producer must show a difference between the runs of one pair."""


UNSHOWN = {
    "forms:RdfTurtle._seen": "names the file the reader raised on (a name the driver gives), and the reader's own exception",
    "export.build:_Held.__enter__": "its text holds the exporter's wait in seconds",
    "export.reading:_got": "echoes a layer error's text, which `SurfaceError` has bounded already (the layer drivers cover it)",
    "export.reading:take": "its texts are the version numbers it saw and `_got`'s",
    "stores.git:GitStore.use_forms": "names an installed pairing, which the operator's registry gives (not a caller)",
    "layer.session:Session.entry": "names an instance and its installed pairing: the operator's bindings and registry give them",
    "layer.session:Session.settings": "names an instance of the operator's bindings",
    "layer.store:apply_limits": "names the setting variables of a store, which are the surface's constants",
}
"""The producers whose text a driver cannot make hold its value, each with the reason: the value is not a name a
caller can give there. The test fails for a name here that does show it (the list cannot outlive the driver)."""


@pytest.mark.parametrize("driver", NAMES_OF_DRIVERS)
def test_each_driver_puts_its_value_where_each_of_its_producers_shows_it(driver):
    mine = {(m, n): code_of(m, n) for m, n, _k, d in rows() if d == driver}
    watch: dict[types.CodeType, list[Any]] = {}
    for key, code in mine.items():
        watch.setdefault(code, []).append(key)
    labels = DRIVERS[driver].hostile()
    runs = {x: _seen(driver, x, watch) for pair in PAIRS for x in pair if x in labels}
    shown = {
        k for a, b in PAIRS if a in runs and b in runs for k in mine if runs[a][k] != runs[b][k]
    }
    unshown = {k for k in mine if f"{k[0][13:]}:{k[1]}" in UNSHOWN}
    assert sorted(set(mine) - shown - unshown) == []
    assert sorted(unshown & shown) == [], "shown by the driver now: take it out of UNSHOWN"


def test_the_git_command_a_refusal_names_is_a_literal_subcommand_of_the_store():
    """`_flooded` and `_hung` name the first word of the command that is no option: every call of the store's
    `run` and `raw` gives it as a literal, but the two that pass the arguments on (`commit-tree`'s among them)."""
    tree = ast.parse(Path(git.__file__).read_text(encoding="utf-8"))
    calls = [
        n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
    ]
    named = [n for n in calls if n.func.attr in ("run", "raw")]
    other = [n for n in named if not (n.args and isinstance(n.args[0], ast.Constant))]
    assert sorted(ast.unparse(n) for n in other) == [
        "repo.run(*args, env=env)",
        "self.raw(*args, input=data, env=env)",
    ]
    assert len(named) > 10
    assert "'commit-tree'" in ast.unparse(tree)
