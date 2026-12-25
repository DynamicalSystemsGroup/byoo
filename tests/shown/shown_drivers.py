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


SHAPES = frozenset(
    {
        "returns_text",  # `return f"...{v}..."`
        "returns_format",  # `return "...".format(...)`
        "returns_percent",  # `return "..." % v`
        "dunder_text",  # a `__str__`, `__repr__` or `__format__`
        "lambda_text",  # a lambda whose body is one of the three expressions above
        "assert_message",  # `assert c, <message that is not a literal>`
        "keyword_raise",  # `raise E(key=<not a literal>)`
        "reraise_name",  # `raise err` (a name, not a call)
    }
)
_DUNDERS = ("__str__", "__repr__", "__format__")


def _text_shape(node: ast.AST | None) -> str | None:
    if isinstance(node, ast.JoinedStr) and any(
        isinstance(v, ast.FormattedValue) for v in node.values
    ):
        return "returns_text"
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "format"
    ):
        return "returns_format" if isinstance(node.func.value, ast.Constant) else None
    if (
        isinstance(node, ast.BinOp)
        and isinstance(node.op, ast.Mod)
        and isinstance(node.left, ast.Constant)
    ):
        return "returns_percent" if isinstance(node.left.value, str) else None
    return None


class _Finder(ast.NodeVisitor):
    def __init__(
        self,
        module: str,
        constructors: frozenset[str],
        raising: bool,
        shapes: frozenset[str] = frozenset(),
    ) -> None:
        self.module = module
        self.constructors = constructors
        self.raising = raising
        self.shapes = shapes
        self.assigned: set[int] = set()
        self.stack: list[tuple[bool, str]] = []
        self.found: set[tuple[str, str]] = set()

    def _scope(self, node: ast.AST, is_function: bool) -> None:
        self.stack.append((is_function, node.name))  # type: ignore[attr-defined]
        if is_function and "dunder_text" in self.shapes and node.name in _DUNDERS:  # type: ignore[attr-defined]
            self.found.add(self._here())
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

    def visit_Return(self, node: ast.Return) -> None:
        if _text_shape(node.value) in self.shapes:
            self.found.add(self._here())
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        value, target = node.value, node.targets[0]
        plain = isinstance(value, ast.Lambda) and isinstance(target, ast.Name)
        if (
            plain
            and "lambda_text" in self.shapes
            and not any(f for f, _ in self.stack)
            and _text_shape(value.body)  # type: ignore[attr-defined]
        ):
            self.found.add((self.module, ".".join([n for _, n in self.stack] + [target.id])))  # type: ignore[attr-defined]
            self.assigned.add(id(value))
        self.generic_visit(node)

    def visit_Lambda(self, node: ast.Lambda) -> None:
        if (
            "lambda_text" in self.shapes
            and _text_shape(node.body)
            and id(node) not in self.assigned
        ):
            self.found.add(self._here())
        self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> None:
        if (
            "assert_message" in self.shapes
            and node.msg is not None
            and not isinstance(node.msg, ast.Constant)
        ):
            self.found.add(self._here())
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        exc = node.exc
        if "reraise_name" in self.shapes and isinstance(exc, ast.Name):
            self.found.add(self._here())
        if (
            "keyword_raise" in self.shapes
            and isinstance(exc, ast.Call)
            and any(not isinstance(k.value, ast.Constant) for k in exc.keywords)
        ):
            self.found.add(self._here())
        if (
            self.raising
            and isinstance(exc, ast.Call)
            and any(not isinstance(a, ast.Constant) for a in exc.args)
        ):
            self.found.add(self._here())
        self.generic_visit(node)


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
    `raising=False` leaves out the rule for an exception whose message is not a literal.

    **What it finds, exactly.** By default (what the registry test uses): a call of a constructor (`CONSTRUCTORS`
    and the package's own), and `raise E(<arguments of which one is not a literal>)`. On request, `shapes` (names of
    `SHAPES`) adds: a `return` of an f-string with a field, of `"...".format(...)`, of `"..." % x`; a `__str__`,
    `__repr__` or `__format__`; a lambda assigned at module or class level, or inside a function, whose body is one
    of those three expressions; `assert c, <message that is not a literal>`; `raise E(key=<not a literal>)`;
    `raise err` (a name). A nested function is its enclosing function's.
    **What it does not find, by design of a scan that reads one module at a time:** a text built by a helper in
    another module, `functools.partial`, a line written by `print`, `logging` or `warnings`, a lambda stored
    elsewhere than in a plain assignment, a text built by `"".join`, concatenation or a call, and a producer built
    at run time. A new producer of those kinds is not found; a new one of the others is."""
    names = CONSTRUCTORS | frozenset(constructors)
    asked = frozenset(shapes)
    unknown = asked - SHAPES
    if unknown:
        raise ValueError(f"unknown shapes {sorted(unknown)}; the shapes are {sorted(SHAPES)}")
    found: set[tuple[str, str]] = set()
    for path in sorted(root.rglob("*.py")):
        parts = [package, *path.relative_to(root).with_suffix("").parts]
        if parts[-1] == "__init__":
            parts.pop()
        finder = _Finder(".".join(parts), names, raising, asked)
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


def code_family(code: types.CodeType) -> set[types.CodeType]:
    """`code` and the code objects nested in it, recursively: a decorator's `run` is the code that enters when
    the function it wraps is called, and a nested producer is entered through its parent."""
    out = {code}
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            out |= code_family(const)
    return out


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
