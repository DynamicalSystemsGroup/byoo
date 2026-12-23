"""The test side of the registry of text producers (`byoo.shown_registry`): the drivers, the finder of producers in
a source tree, and the proof that a driver reached the producer it is registered for.

A **driver** is a function `run(value) -> iterable` that calls a real entry point of the package with one hostile
value placed where the producer echoes it, and returns every text object that came out of it: the refusals,
findings, reasons, exceptions it caught or got back, and serialised replies. It never catches an error of the
property (a producer that raises on a hostile value is the finding): a text built by raising is returned as the
exception. Which hostile values it is given is `values`: `"names"` (texts and names that are long or odd), `"declaration"`
(texts and scalars, what a pairing author may write) or `"data"` (everything, the objects with raising methods
included: records and requests).

A package registers its drivers with `driver(name, values=...)` and its producers with
`byoo.shown_registry.register`; `tests/test_bounded_everywhere.py` drives them all.
"""

from __future__ import annotations

import ast
import importlib
import sys
import types
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from shown_hostile import DECLARATION, HOSTILE, NAMES

VALUES = ("names", "declaration", "data")

CONSTRUCTORS = frozenset({"Refusal", "Finding", "Rejection", "Reason", "reason"})
"""The names whose call builds a shown text: a producer is a function that calls one of them, or raises an
exception whose message is not a literal."""


@dataclass(frozen=True)
class Driver:
    name: str
    run: Callable[[Any], Iterable[object]]
    values: str
    unfit: frozenset[str] = frozenset()

    def hostile(self) -> dict[str, Callable[[], Any]]:
        if self.values == "names":
            chosen = dict(NAMES)
        elif self.values == "declaration":
            chosen = {label: HOSTILE[label] for label in DECLARATION}
        else:
            chosen = dict(HOSTILE)
        return {k: v for k, v in chosen.items() if k not in self.unfit}


DRIVERS: dict[str, Driver] = {}


def driver(
    name: str, values: str = "data", unfit: Iterable[str] = ()
) -> Callable[[Callable[[Any], Iterable[object]]], Any]:
    """Register a driver under `name` (a duplicate is refused). `unfit` names the hostile values (labels) its
    builders cannot place where the producer echoes them (the case table it runs has a name there that must be
    a text of some length); each is a value the driver is not given, and says so here."""
    if values not in VALUES:
        raise ValueError(f"values is one of {VALUES}")

    def add(run: Callable[[Any], Iterable[object]]) -> Callable[[Any], Iterable[object]]:
        if name in DRIVERS:
            raise ValueError(f"a driver {name!r} is already registered")
        DRIVERS[name] = Driver(name, run, values, frozenset(unfit))
        return run

    return add


# ---- finding the producers of a source tree ---------------------------------------------------------------


def _callee(node: ast.Call) -> str | None:
    f = node.func
    return f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)


class _Finder(ast.NodeVisitor):
    def __init__(self, module: str, constructors: frozenset[str], raising: bool) -> None:
        self.module = module
        self.constructors = constructors
        self.raising = raising
        self.stack: list[tuple[bool, str]] = []
        self.found: set[tuple[str, str]] = set()

    def _scope(self, node: ast.AST, is_function: bool) -> None:
        self.stack.append((is_function, node.name))  # type: ignore[attr-defined]
        self.generic_visit(node)
        self.stack.pop()

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._scope(node, False)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._scope(node, True)

    visit_AsyncFunctionDef = visit_FunctionDef  # type: ignore[assignment]

    def _here(self) -> tuple[str, str]:
        names: list[str] = []
        for is_function, name in self.stack:
            names.append(name)
            if is_function:
                break
        return (self.module, ".".join(names) or "<module>")

    def visit_Call(self, node: ast.Call) -> None:
        if _callee(node) in self.constructors:
            self.found.add(self._here())
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        exc = node.exc
        if (
            self.raising
            and isinstance(exc, ast.Call)
            and any(not isinstance(a, ast.Constant) for a in exc.args)
        ):
            self.found.add(self._here())
        self.generic_visit(node)


SHAPES: frozenset[str] = frozenset()


def discover(
    root: Path,
    package: str,
    constructors: Iterable[str] = frozenset(),
    raising: bool = True,
    shapes: Iterable[str] = (),
) -> set[tuple[str, str]]:
    """The `(module, name)` of every function under `root` (the directory of the top package `package`) that
    builds a shown text: it calls `CONSTRUCTORS` or raises an exception with a message that is not a literal.
    `name` is the function, or `Class.method`, outermost (a nested function is its enclosing function's).
    A package whose own constructors build texts passes their names as `constructors` (added to the base set);
    `raising=False` leaves out the rule for an exception whose message is not a literal."""
    names = CONSTRUCTORS | frozenset(constructors)
    found: set[tuple[str, str]] = set()
    for path in sorted(root.rglob("*.py")):
        parts = [package, *path.relative_to(root).with_suffix("").parts]
        if parts[-1] == "__init__":
            parts.pop()
        finder = _Finder(".".join(parts), names, raising)
        finder.visit(ast.parse(path.read_text(encoding="utf-8")))
        found |= finder.found
    return found


# ---- proving a driver reached its producer ----------------------------------------------------------------


def code_of(module: str, name: str) -> types.CodeType | None:
    """The code object of the function `name` (`f` or `Class.method`) of `module`, or none if it is not one."""
    try:
        obj: Any = importlib.import_module(module)
    except ImportError:
        return None
    for part in name.split("."):
        if obj is None:
            return None
        obj = obj.__dict__.get(part) if isinstance(obj, (type, types.ModuleType)) else None
    obj = getattr(obj, "fget", getattr(obj, "__func__", obj))
    return getattr(obj, "__code__", None)


def called_codes(
    fn: Callable[[], Any], watch: set[types.CodeType]
) -> tuple[Any, set[types.CodeType]]:
    """Run `fn()` and return its result and which of the `watch` code objects were entered meanwhile."""
    seen: set[types.CodeType] = set()

    def profile(frame: types.FrameType, event: str, arg: Any) -> None:
        if event == "call" and frame.f_code in watch:
            seen.add(frame.f_code)

    old = sys.getprofile()
    sys.setprofile(profile)
    try:
        result = fn()
    finally:
        sys.setprofile(old)
    return result, seen
