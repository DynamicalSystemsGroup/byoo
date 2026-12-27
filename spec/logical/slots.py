"""R-3's check: a reduced class fills slots and defines no block, wire, port type or block body (WP14d).

:func:`fills_only_slots` reads the source of a reduced example and returns its violations, none when it
declares and fills slots only. The rules, each a way a class could write the board's structure or a block's
body instead of declaring what the base components compute from:

- no function or lambda takes a parameter named ``i`` (the input mapping of a block's fill), of any kind
  (positional-only, positional, keyword-only, ``*args``, ``**kwargs``), and nothing subscripts a name ``i``;
- no import of ``functional.model``, ``functional.byoo`` or ``logical.step`` (in any form, aliased or by
  ``from functional import model``), and none of ``importlib`` or ``__import__``;
- no class definition, no ``type(...)`` call, no ``make_dataclass``, and none of the structural names
  (``Block``, ``Wire``, ``CrossWire``, ``DataType``, ``Port``, ``Step``, ``Filling``, ``Binding``) as a name
  or an attribute, nor the modules ``model``, ``byoo`` and ``step`` reached as attributes;
- every module-level function either appears only as an argument of a declaration constructor (``Action``,
  ``Condition``, ``Loss``, ``Rule``, ``EventKind``, ``ClassDecl``, ``Metric``, ``Roles``, ``LogRule``) or of a
  call that binds slots (``board``, ``Custodian``, ``oracle_calls``), or inside a module-level table (dict,
  tuple, list or set of names), or is an assembly function, one that itself calls ``ClassDecl`` or ``board``.
  A function that is none of these is a block body, or a helper a block body might hide behind.
"""

from __future__ import annotations

import ast

BANNED_MODULES = ("functional.model", "functional.byoo", "logical.step", "importlib")
BANNED_NAMES = frozenset(
    {"Block", "Wire", "CrossWire", "DataType", "Port", "Step", "Filling", "Binding"}
)
BANNED_ATTRS = BANNED_NAMES | {"model", "byoo", "step"}
BANNED_CALLS = frozenset({"type", "make_dataclass", "__import__"})
DECLARING = frozenset(
    {"Action", "Condition", "Loss", "Rule", "EventKind", "ClassDecl", "Metric", "Roles", "LogRule"}
)
BINDING = frozenset({"board", "Custodian", "oracle_calls"})
ASSEMBLING = frozenset({"ClassDecl", "board"})
TABLE = (ast.Dict, ast.Tuple, ast.List, ast.Set, ast.Starred)


def _called(node: ast.Call) -> str | None:
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None


def _banned_module(name: str) -> bool:
    return any(name == m or name.startswith(m + ".") for m in BANNED_MODULES)


def _imports(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Import):
        return [f"import {a.name}" for a in node.names if _banned_module(a.name)]
    if isinstance(node, ast.ImportFrom):
        mod = node.module or ""
        return [
            f"from {mod} import {a.name}"
            for a in node.names
            if _banned_module(mod) or _banned_module(f"{mod}.{a.name}")
        ]
    return []


def _params(node: ast.AST) -> list[ast.arg]:
    if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda):
        return []
    a = node.args
    return [*a.posonlyargs, *a.args, *a.kwonlyargs, *[x for x in (a.vararg, a.kwarg) if x]]


def _placed(name: ast.Name, parents: dict[ast.AST, ast.AST]) -> bool:
    """Whether a reference is an argument of a declaring or binding call, or inside a module-level table."""
    child, node = name, parents.get(name)
    only_table = True
    while node is not None:
        if (
            isinstance(node, ast.Call)
            and child is not node.func
            and _called(node) in DECLARING | BINDING
        ):
            return True
        if isinstance(node, ast.Assign | ast.AnnAssign):
            return only_table and isinstance(parents.get(node), ast.Module)
        only_table = only_table and isinstance(node, (*TABLE, ast.keyword))
        child, node = node, parents.get(node)
    return False


def fills_only_slots(source: str) -> list[str]:
    """The violations of R-3 in a reduced example's source: an empty list when it only fills slots.

    Parameters
    ----------
    source
        The Python source of the example.

    Returns
    -------
    list of str
        One line per violation, naming the rule and the place; empty when there is none.
    """
    tree = ast.parse(source)
    parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    out: list[str] = []

    def at(node: ast.AST, what: str) -> None:
        out.append(f"line {getattr(node, 'lineno', 0)}: {what}")

    for node in ast.walk(tree):
        for imp in _imports(node):
            at(node, f"banned import: {imp}")
        for p in _params(node):
            if p.arg == "i":
                at(p, "a function takes the block input mapping `i`")
        if (
            isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name)
            and node.value.id == "i"
        ):
            at(node, "subscripts the block input mapping `i`")
        if isinstance(node, ast.ClassDef):
            at(node, f"defines a class: {node.name}")
        if isinstance(node, ast.Call) and _called(node) in BANNED_CALLS:
            at(node, f"builds a type or imports dynamically: {_called(node)}")
        if isinstance(node, ast.Name) and node.id in BANNED_NAMES | BANNED_CALLS - {"type"}:
            at(node, f"structural name: {node.id}")
        if isinstance(node, ast.Attribute) and node.attr in BANNED_ATTRS:
            at(node, f"structural attribute: {node.attr}")
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)}
    refs: dict[str, list[ast.Name]] = {n: [] for n in funcs}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in funcs and isinstance(node.ctx, ast.Load):
            refs[node.id].append(node)
    for name, fn in funcs.items():
        if isinstance(fn, ast.AsyncFunctionDef):
            at(fn, f"an async function: {name}")
        if not refs[name]:
            assembles = any(
                isinstance(n, ast.Call) and _called(n) in ASSEMBLING for n in ast.walk(fn)
            )
            if not assembles:
                at(fn, f"function {name} is not a slot's content: never passed, never assembling")
        for ref in refs[name]:
            if not _placed(ref, parents):
                at(ref, f"function {name} is used other than as a slot's content")
    return out
