"""The static import scan for mission R-11 (WP5c R-29): read the source of a base, never import it.

`import_violations(root)` walks every `.py` file under `<root>/byoo` and reads its syntax tree. It
finds imports at module level, inside functions and under `if` (all nodes are walked), written absolute or
relative, as `import a.b`, `from a import b` (the name `b` may itself be a module, so `a.b` is judged as
well), as a string handed to `importlib.import_module` or `__import__`, as an attribute chain rooted at a
module the file imported (`import byoo; byoo.process.X`), and through `from a import *` (resolved to the
names `a` may bind). A call to `import_module` or `__import__` whose argument is not a constant the file
always gives it is itself a finding in the two independent halves. It reports:

- a file of `byoo.domain` that reaches `byoo.process`, and a file of `byoo.process` that reaches `byoo.domain`;
- any file of the base that reaches a pairing, which is any workspace member's package (`packages/*/src/*`)
  and the names of the two test pairings' tools, `scat_tools` and `ant_rdf`.

A file is not run, so the scan cannot be fooled by an import that is guarded, lazy or never executed.
"""

from __future__ import annotations

import ast
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_SRC = ROOT / "src"
NAMED_PAIRINGS = ("scat_tools", "ant_rdf")


def pairing_packages() -> frozenset[str]:
    """Every top-level package a workspace member provides, and the two named pairings."""
    found = {p.name for p in (ROOT / "packages").glob("*/src/*") if p.is_dir()}
    return frozenset(found | set(NAMED_PAIRINGS))


def _module_name(root: Path, path: Path) -> tuple[str, str]:
    """The dotted module of a file under `root`, and the package that relative imports in it start from."""
    parts = list(path.relative_to(root).with_suffix("").parts)
    if parts[-1] == "__init__":
        return ".".join(parts[:-1]), ".".join(parts[:-1])
    return ".".join(parts), ".".join(parts[:-1])


@cache
def _parsed(source: str) -> tuple[ast.Module, tuple[ast.AST, ...]]:
    """The syntax tree of a source text and every node of it, read once (the scan is a pure function of the text)."""
    tree = ast.parse(source)
    return tree, tuple(ast.walk(tree))


def _module_file(root: Path, dotted: str) -> Path | None:
    """The source file of a module of the base under `root`, or None when it is not one of the base's."""
    base = root.joinpath(*dotted.split("."))
    for cand in (base / "__init__.py", base.with_suffix(".py")):
        if cand.is_file():
            return cand
    return None


def star_names(root: Path, dotted: str) -> list[str]:
    """The names `from <dotted> import *` may bind, for a module of the base: its `__all__` when that is a
    literal list, else (conservatively) every public name it binds at the top level and every submodule it has
    (a star import binds a submodule that is already imported, and what is imported is not known here). A module
    that is not the base's (a library) binds nothing the scan can name."""
    path = _module_file(root, dotted)
    if path is None:
        return []
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        is_all = isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets
        )
        literal = is_all and isinstance(node.value, (ast.List, ast.Tuple))
        if literal and all(
            isinstance(e, ast.Constant) and isinstance(e.value, str) for e in node.value.elts
        ):
            return [e.value for e in node.value.elts]
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names |= {(a.asname or a.name).split(".")[0] for a in node.names if a.name != "*"}
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for t in node.targets if isinstance(node, ast.Assign) else [node.target]:
                names |= {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
    if path.name == "__init__.py":
        names |= {c.stem for c in path.parent.glob("*.py") if c.stem != "__init__"}
        names |= {c.name for c in path.parent.iterdir() if (c / "__init__.py").is_file()}
    return sorted(n for n in names if not n.startswith("_"))


def _dynamic_name(fn: ast.expr) -> str:
    return fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else ""


def _is_dynamic_import(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Call)
        and bool(node.args)
        and _dynamic_name(node.func) in ("import_module", "__import__")
    )


def _constants(nodes) -> dict[str, str]:
    """Names bound to a string constant exactly once in the file (and to nothing else): a name whose value is
    known statically. Any other binding of the name (a second assignment, a loop, a parameter, an import)
    removes it."""
    seen: dict[str, list[ast.expr | None]] = {}
    for node in nodes:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    seen.setdefault(t.id, []).append(node.value)
                else:
                    for n in ast.walk(t):
                        if isinstance(n, ast.Name):
                            seen.setdefault(n.id, []).append(None)
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)) and isinstance(node.target, ast.Name):
            seen.setdefault(node.target.id, []).append(None)
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
            for n in ast.walk(node.target):
                if isinstance(n, ast.Name):
                    seen.setdefault(n.id, []).append(None)
        elif isinstance(node, ast.arg):
            seen.setdefault(node.arg, []).append(None)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                seen.setdefault((a.asname or a.name).split(".")[0], []).append(None)
        elif isinstance(node, ast.NamedExpr):
            seen.setdefault(node.target.id, []).append(None)
    out: dict[str, str] = {}
    for name, values in seen.items():
        only = values[0] if len(values) == 1 else None
        if isinstance(only, ast.Constant) and isinstance(only.value, str):
            out[name] = only.value
    return out


def _constant_text(node: ast.expr, consts: dict[str, str]) -> str | None:
    """The text a string expression always has, when it is built from constants only; else None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return consts.get(node.id)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _constant_text(node.left, consts), _constant_text(node.right, consts)
        return left + right if left is not None and right is not None else None
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            piece = _constant_text(v.value if isinstance(v, ast.FormattedValue) else v, consts)
            if piece is None or (
                isinstance(v, ast.FormattedValue) and (v.conversion != -1 or v.format_spec)
            ):
                return None
            parts.append(piece)
        return "".join(parts)
    return None


def _constants_if_needed(nodes) -> dict[str, str]:
    """`_constants`, read only when the file has a call that imports by name (else nothing asks for one)."""
    return _constants(nodes) if any(_is_dynamic_import(n) for n in nodes) else {}


def non_literal_imports(source: str) -> list[int]:
    """The lines of each call to `importlib.import_module` or `__import__` whose argument is not a string the
    file always gives it (a literal, or built only from constants that are bound once). Its target cannot be
    named from the source, so it cannot be shown not to reach the other factor or a pairing."""
    _, nodes = _parsed(source)
    consts = _constants_if_needed(nodes)
    return sorted(
        node.lineno
        for node in nodes
        if _is_dynamic_import(node) and _constant_text(node.args[0], consts) is None
    )


def _aliases(nodes, package: str) -> dict[str, str]:
    """Each name an import binds to a module, and the module: `import byoo` (byoo -> byoo), `import byoo as b`
    (b -> byoo), `import byoo.process as bp` (bp -> byoo.process), `from byoo import process as p`
    (p -> byoo.process). `import a.b` binds `a`."""
    out: dict[str, str] = {}
    for node in nodes:
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.asname:
                    out[a.asname] = a.name
                else:
                    out[a.name.split(".")[0]] = a.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom):
            base = _from_base(node, package)
            for a in node.names:
                if a.name != "*":
                    out[a.asname or a.name] = f"{base}.{a.name}"
    return out


def _from_base(node: ast.ImportFrom, package: str) -> str:
    base = node.module or ""
    if node.level:
        up = package.split(".")[: len(package.split(".")) - (node.level - 1)]
        base = ".".join([*up, *([node.module] if node.module else [])])
    return base


def _chain(node: ast.expr, aliases: dict[str, str], consts: dict[str, str]) -> str | None:
    """The dotted name an attribute chain reaches, when it is rooted at a module an import bound or at a call
    that imports a module by a constant name (`byoo.process.Refusal`, `__import__('byoo').process`)."""
    attrs: list[str] = []
    while isinstance(node, ast.Attribute):
        attrs.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name) and node.id in aliases:
        root = aliases[node.id]
    elif _is_dynamic_import(node):
        root = _constant_text(node.args[0], consts)
    else:
        return None
    return ".".join([root, *reversed(attrs)]) if root else None


def imports_of(source: str, package: str, root: Path | None = None) -> list[tuple[int, str]]:
    """(line, dotted module) for each module a source text may import, relative imports resolved.

    Besides the import statements and the string given to `import_module` or `__import__` (a constant the file
    always gives it counts as a string): an attribute chain rooted at a module the file imported
    (`import byoo; byoo.process.X`, `import byoo as b; b.process.X`, `__import__("byoo").process`) reaches the
    module it names; and `from a import *` reaches `a` and each name `a` may bind (`star_names`, read from
    `root`, default `BASE_SRC`). A call with an argument that is not constant is in `non_literal_imports`.
    """
    root = BASE_SRC if root is None else root
    _, nodes = _parsed(source)
    consts = _constants_if_needed(nodes)
    aliases = _aliases(nodes, package)
    out: list[tuple[int, str]] = []
    for node in nodes:
        if isinstance(node, ast.Import):
            out += [(node.lineno, a.name) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = _from_base(node, package)
            out.append((node.lineno, base))
            out += [(node.lineno, f"{base}.{a.name}") for a in node.names if a.name != "*"]
            if any(a.name == "*" for a in node.names):
                out += [(node.lineno, f"{base}.{n}") for n in star_names(root, base)]
        elif _is_dynamic_import(node):
            text = _constant_text(node.args[0], consts)
            if text is not None:
                out.append((node.lineno, text))
        elif isinstance(node, ast.Attribute):
            name = _chain(node, aliases, consts)
            if name is not None:
                out.append((node.lineno, name))
    return list(dict.fromkeys(out))


def _within(name: str, package: str) -> bool:
    return name == package or name.startswith(package + ".")


def halves(module: str) -> bool:
    """Whether a module is in one of the two independent halves (the places a non-constant import is refused)."""
    return _within(module, "byoo.domain") or _within(module, "byoo.process")


def non_literal_sites(root: Path = BASE_SRC) -> list[str]:
    """Every non-constant `import_module` or `__import__` call anywhere in the base under `root/byoo`, as
    `file:line`: the sites the halves rule does not cover, so a test can pin the list."""
    return [
        f"{path.relative_to(root)}:{line}"
        for path in sorted((root / "byoo").rglob("*.py"))
        for line in non_literal_imports(path.read_text(encoding="utf-8"))
    ]


def import_violations(root: Path = BASE_SRC, pairings: frozenset[str] | None = None) -> list[str]:
    """Each import of the base under `root/byoo` that breaks R-11, as `file:line: what`."""
    pairings = pairing_packages() if pairings is None else pairings
    found: list[str] = []
    for path in sorted((root / "byoo").rglob("*.py")):
        module, package = _module_name(root, path)
        rel = path.relative_to(root)
        source = path.read_text(encoding="utf-8")
        for line in non_literal_imports(source) if halves(module) else ():
            found.append(
                f"{rel}:{line}: {module} calls import_module or __import__ with an argument that is not "
                "constant, so what it imports cannot be named from the source"
            )
        for line, name in imports_of(source, package, root):
            where = f"{rel}:{line}"
            if name.split(".")[0] in pairings:
                found.append(f"{where}: the base imports a pairing, `{name}`")
            if _within(module, "byoo.domain") and _within(name, "byoo.process"):
                found.append(f"{where}: byoo.domain imports byoo.process (`{name}`)")
            if _within(module, "byoo.process") and _within(name, "byoo.domain"):
                found.append(f"{where}: byoo.process imports byoo.domain (`{name}`)")
    return found
