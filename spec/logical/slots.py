"""R-3's check: a reduced class fills slots and defines no block, wire, port type or block body (WP14d).

:func:`fills_only_slots` reads the source of a reduced example and returns its violations, none when it
declares and fills slots only. The rules, each a way a class could write the board's structure or a block's
body instead of declaring what the base components compute from:

- no function or lambda takes a parameter named ``i`` (the input mapping of a block's fill), of any kind
  (positional-only, positional, keyword-only, ``*args``, ``**kwargs``), and nothing subscripts a name ``i``;
- every import is on an allow-list taken from what the nine examples use (below); any other import, plain,
  aliased, relative or of a name the list does not give, is a finding, which closes ``operator``, ``sys``,
  ``inspect``, ``typing``, ``enum``, ``importlib``, ``builtins`` and every helper module at once;
- no class definition, no ``type(...)`` call, ``type`` read other than as the function of a call (assigned, passed, returned,
  aliased; the class an ``isinstance`` or ``issubclass`` tests against is not one), no ``make_dataclass``, and none of the structural names
  (``Block``, ``Wire``, ``CrossWire``, ``DataType``, ``Port``, ``Resolution``, ``Filling``, ``Binding``) as a name
  or an attribute, nor the modules ``model``, ``byoo`` and ``resolution``, nor the method ``resolve``, reached as attributes;
- no ``exec``, ``eval``, ``compile``, ``getattr``, ``setattr``, ``delattr``, ``globals``, ``locals``, ``vars``,
  ``new_class`` or ``FunctionType`` call or name, no import of ``builtins``, no dunder attribute but ``__name__``, and no decorator,
  and no import of a structural name (``from functional.base import Block``), whether aliased or not;
- no nested function, and no lambda unless it is a direct argument of a declaration constructor;
- the arguments of a call that binds slots (``board``, ``Custodian``) are references to the instance (a parameter
  of the enclosing function, or a local built from them) or to imported objects, or calls on them, and never a
  module-level function, lambda or table; ``oracle_calls`` alone takes the example's own measure functions. No
  ``*`` or ``**`` splat goes into a binding call;
- a function that assembles (calls ``GameDeclaration`` or ``board``) is only ever called; any other module-level
  function is only ever placed (never called, never aliased, never read through a name), as follows:
- every module-level function either appears only as an argument of a declaration constructor (``Action``,
  ``Condition``, ``Metric``, ``Rule``, ``EventKind``, ``GameDeclaration``, ``Metrics``, ``Roles``, ``LogRule``) or of a
  call that binds slots (``board``, ``Custodian``, ``oracle_calls``), or inside a module-level table (dict,
  tuple, list or set of names), or is an assembly function, one that itself calls ``GameDeclaration`` or ``board``.
  A function that is none of these is a block body, or a helper a block body might hide behind.

The allow-list (``ALLOWED_MODULES``, ``ALLOWED_NAMES``): ``__future__``, ``collections.abc``,
``functional.examples.*`` as modules; from ``datetime`` the names ``datetime`` and
``timedelta``, from ``functools`` ``partial``, from ``types`` ``SimpleNamespace``, from ``functional`` the module
``base`` and from ``logical`` the modules ``components`` and ``oracles``, from ``functional.base``
``Pos`` and from ``logical.declarations`` the declaration constructors and helpers the examples import. A star
import is a finding. An attribute read off an imported allowed module must be one the examples use
(``MODULE_ATTRS``), which closes ``components.sys``, ``base.b`` and the like.

Limit: a block body passed as a Condition or tau function is placed and passes: semantics cannot be checked
syntactically. What the check closes is the other ways in: structure, reflection and imports.
"""

from __future__ import annotations

import ast

ALLOWED_MODULES = frozenset({"__future__", "collections.abc"})
ALLOWED_PREFIXES = ("functional.examples.",)
ALLOWED_NAMES = {
    "datetime": frozenset({"datetime", "timedelta"}),
    "functools": frozenset({"partial"}),
    "types": frozenset({"SimpleNamespace"}),
    "functional": frozenset({"base"}),
    "logical": frozenset({"components", "oracles"}),
    "functional.base": frozenset({"Pos"}),
    "logical.declarations": frozenset(
        {"A_Y", "Action", "GameDeclaration", "Condition", "DeclaredReads", "EventKind", "LogRule"}
        | {
            "Metric",
            "Metrics",
            "Roles",
            "Rule",
            "SIGMA",
            "as_real",
            "declares",
            "with_declared_reads",
        }
    ),
}
MODULE_ATTRS = {
    "functional.base": frozenset({"Belief", "Event"}),
    "logical.components": frozenset({"Custodian", "LoopBinding", "board", "oracle_calls"}),
    "logical.declarations": frozenset(),
    "logical.oracles": frozenset({"consider"}),
}
"""The attributes an example may read off an imported allowed module (what the nine examples use)."""
BANNED_NAMES = frozenset(
    {"Block", "Wire", "CrossWire", "DataType", "Port", "Resolution", "Filling", "Binding"}
)
BANNED_ATTRS = BANNED_NAMES | {
    "model",
    "byoo",
    "resolution",
    "resolve",
    "new_class",
    "FunctionType",
    "CodeType",
}
REFLECTION = frozenset(
    {"exec", "eval", "compile", "getattr", "setattr", "delattr", "globals", "locals", "vars"}
)
BANNED_CALLS = frozenset({"type", "make_dataclass", "__import__", "new_class"}) | REFLECTION
DECLARING = frozenset(
    {
        "Action",
        "Condition",
        "Metric",
        "Rule",
        "EventKind",
        "GameDeclaration",
        "Metrics",
        "Roles",
        "LogRule",
    }
)
BINDING = frozenset({"board", "Custodian", "oracle_calls"})
ASSEMBLING = frozenset({"GameDeclaration", "board"})
TABLE = (ast.Dict, ast.Tuple, ast.List, ast.Set, ast.Starred)
ASSIGNING = (ast.Assign, ast.AnnAssign, ast.AugAssign)


def _called(node: ast.Call) -> str | None:
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None


def _module_ok(name: str) -> bool:
    return name in ALLOWED_MODULES or name.startswith(ALLOWED_PREFIXES)


def _imports(node: ast.AST) -> list[str]:
    """The disallowed imports of one node: off the allow-list, relative, structural, or an alias of a declaring name."""
    names = BANNED_NAMES | BANNED_ATTRS | BANNED_CALLS
    out = []
    if isinstance(node, ast.Import):
        for a in node.names:
            if not _module_ok(a.name):
                out.append(f"import {a.name}")
    elif isinstance(node, ast.ImportFrom):
        mod = node.module or ""
        for a in node.names:
            text = f"from {'.' * node.level}{mod} import {a.name}"
            ok = (
                node.level == 0
                and a.name != "*"
                and (_module_ok(mod) or a.name in ALLOWED_NAMES.get(mod, ()))
            )
            if not ok or a.name in names:
                out.append(text)
            elif a.asname and a.name in DECLARING | BINDING:
                out.append(f"{text} as {a.asname}")
    return out


def _tested_against(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> bool:
    """Whether a reference is the class (or a tuple of classes) an ``isinstance`` or ``issubclass`` tests against."""
    parent = parents.get(node)
    if isinstance(parent, ast.Tuple):
        node, parent = parent, parents.get(parent)
    return (
        isinstance(parent, ast.Call)
        and _called(parent) in ("isinstance", "issubclass")
        and node in parent.args[1:]
    )


def _params(node: ast.AST) -> list[ast.arg]:
    if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda):
        return []
    a = node.args
    return [*a.posonlyargs, *a.args, *a.kwonlyargs, *[x for x in (a.vararg, a.kwarg) if x]]


def _placed(name: ast.Name, parents: dict[ast.AST, ast.AST]) -> bool:
    """Whether a reference is an argument of a declaring or binding call, or inside a module-level table.

    A bare name assigned to a name (an alias) is not in a table.
    """
    child, node = name, parents.get(name)
    in_table = False
    while node is not None:
        if (
            isinstance(node, ast.Call)
            and child is not node.func
            and _called(node) in DECLARING | BINDING
        ):
            return True
        if isinstance(node, ASSIGNING):
            return in_table and isinstance(parents.get(node), ast.Module)
        if not isinstance(node, (*TABLE, ast.keyword)):
            return False
        in_table = in_table or isinstance(node, TABLE)
        child, node = node, parents.get(node)
    return False


def _function_of(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> ast.AST | None:
    """The innermost function or lambda around the node, None at module level."""
    while (node := parents.get(node)) is not None:  # type: ignore[assignment]
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda):
            return node
    return None


def _bound_in(fn: ast.AST | None) -> set[str]:
    """The names a function binds: its parameters and every name it assigns (comprehension targets too)."""
    if fn is None:
        return set()
    names = {p.arg for p in _params(fn)}
    return names | {
        n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
    }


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
    aliases: dict[str, str] = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.level == 0:
            for a in n.names:
                if f"{n.module}.{a.name}" in MODULE_ATTRS:
                    aliases[a.asname or a.name] = f"{n.module}.{a.name}"

    def at(node: ast.AST, what: str) -> None:
        out.append(f"line {getattr(node, 'lineno', 0)}: {what}")

    for node in ast.walk(tree):
        for imp in _imports(node):
            at(node, f"import off the allow-list: {imp}")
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
            at(node, f"builds a type, reflects or imports dynamically: {_called(node)}")
        if isinstance(node, ast.Name) and node.id in BANNED_NAMES | (BANNED_CALLS - {"type"}):
            at(node, f"structural name: {node.id}")
        if (
            isinstance(node, ast.Name)
            and node.id == "type"
            and isinstance(node.ctx, ast.Load)
            and not (isinstance(parents.get(node), ast.Call) and parents[node].func is node)
            and not _tested_against(node, parents)
        ):
            at(node, "structural name: type")  # a call of type is reported on its own, above
        if isinstance(node, ast.Name) and node.id == "__builtins__":
            at(node, "reaches the builtins")
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id in aliases
            and node.attr not in MODULE_ATTRS[aliases[node.value.id]]
        ):
            at(node, f"an attribute of {aliases[node.value.id]} no example uses: {node.attr}")
        if isinstance(node, ast.Attribute) and node.attr in BANNED_ATTRS:
            at(node, f"structural attribute: {node.attr}")
        if (
            isinstance(node, ast.Attribute)
            and node.attr.startswith("__")
            and node.attr.endswith("__")
            and node.attr != "__name__"
        ):
            at(node, f"dunder attribute: {node.attr}")
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            if node.decorator_list:
                at(node, f"a decorated function: {node.name}")
            if not isinstance(parents.get(node), ast.Module):
                at(node, f"a nested function: {node.name}")
        if isinstance(node, ast.Lambda):
            call = (
                parents.get(parents[node])
                if isinstance(parents[node], ast.keyword)
                else parents[node]
            )
            if not (isinstance(call, ast.Call) and _called(call) in DECLARING):
                at(node, "a lambda that is not a direct argument of a declaration")
        if isinstance(node, ast.Assign | ast.AnnAssign) and isinstance(
            node.value, ast.Name | ast.Attribute
        ):
            v = node.value
            if (v.id if isinstance(v, ast.Name) else v.attr) in DECLARING | BINDING:
                at(node, "an alias of a declaring or binding callable")
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)}
    module = set(funcs) | {
        t.id
        for n in tree.body
        if isinstance(n, (*ASSIGNING, ast.ClassDef))
        for t in ast.walk(n)
        if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)
    }
    assembling = {
        name
        for name, fn in funcs.items()
        if any(isinstance(n, ast.Call) and _called(n) in ASSEMBLING for n in ast.walk(fn))
    }

    def deployment_only(node: ast.AST, where: ast.Call, scope: set[str]) -> None:
        """Every name under a binding call's argument is the instance's, an import, or builds from them."""
        if isinstance(node, ast.Call) and _called(node) == "oracle_calls":
            for a in (*node.args, *(k.value for k in node.keywords)):
                splat(a, node)
            return  # the measures are the example's own functions
        if isinstance(node, ast.Name) and node.id in module and node.id not in scope:
            call_of = isinstance(parents.get(node), ast.Call) and parents[node].func is node
            if not (call_of and node.id in assembling):
                at(node, f"{node.id}, of the module, is bound to a slot of {_called(where)}")
        for child in ast.iter_child_nodes(node):
            deployment_only(child, where, scope)

    def splat(node: ast.AST, call: ast.Call) -> None:
        if isinstance(node, ast.Starred):
            at(node, f"a * splat into {_called(call)}")

    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and _called(node) in BINDING):
            continue
        scope = _bound_in(_function_of(node, parents))
        for k in node.keywords:
            if k.arg is None:
                at(k, f"a ** splat into {_called(node)}")
        for a in (*node.args, *(k.value for k in node.keywords)):
            splat(a, node)
            if _called(node) != "oracle_calls":
                deployment_only(a, node, scope)
    refs: dict[str, list[ast.Name]] = {n: [] for n in funcs}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in funcs and isinstance(node.ctx, ast.Load):
            refs[node.id].append(node)
    for name, fn in funcs.items():
        if isinstance(fn, ast.AsyncFunctionDef):
            at(fn, f"an async function: {name}")
        if not refs[name] and name not in assembling:
            at(fn, f"function {name} is not a slot's content: never passed, never assembling")
        for ref in refs[name]:
            called = isinstance(parents.get(ref), ast.Call) and parents[ref].func is ref
            if name in assembling:
                if not called:
                    at(ref, f"assembling function {name} is used other than by calling it")
            elif called or not _placed(ref, parents):
                at(ref, f"function {name} is used other than as a slot's content")
    return out
