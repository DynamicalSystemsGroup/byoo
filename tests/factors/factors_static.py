"""The static import scan for mission R-11 (WP5c R-29): read the source of a base, never import it.

`import_violations(root)` walks every `.py` file under `<root>/byoo` and reads its syntax tree. It
finds imports at module level, inside functions and under `if` (all nodes are walked), written absolute or
relative, as `import a.b`, `from a import b` (the name `b` may itself be a module, so `a.b` is judged as
well) or as a string handed to `importlib.import_module` or `__import__`. It reports:

- a file of `byoo.domain` that reaches `byoo.process`, and a file of `byoo.process` that reaches `byoo.domain`;
- any file of the base that reaches a pairing, which is any workspace member's package (`packages/*/src/*`)
  and the names of the two test pairings' tools, `scat_tools` and `ant_rdf`.

A file is not run, so the scan cannot be fooled by an import that is guarded, lazy or never executed.
"""

from __future__ import annotations

import ast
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


def imports_of(source: str, package: str) -> list[tuple[int, str]]:
    """(line, dotted module) for each module a source text may import, relative imports resolved."""
    out: list[tuple[int, str]] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            out += [(node.lineno, a.name) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                up = package.split(".")[: len(package.split(".")) - (node.level - 1)]
                base = ".".join([*up, *([node.module] if node.module else [])])
            out.append((node.lineno, base))
            out += [(node.lineno, f"{base}.{a.name}") for a in node.names if a.name != "*"]
        elif isinstance(node, ast.Call) and node.args:
            fn = node.func
            name = (
                fn.id
                if isinstance(fn, ast.Name)
                else fn.attr
                if isinstance(fn, ast.Attribute)
                else ""
            )
            arg = node.args[0]
            dynamic = name in ("import_module", "__import__")
            if dynamic and isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                out.append((node.lineno, arg.value))
    return out


def _within(name: str, package: str) -> bool:
    return name == package or name.startswith(package + ".")


def import_violations(root: Path = BASE_SRC, pairings: frozenset[str] | None = None) -> list[str]:
    """Each import of the base under `root/byoo` that breaks R-11, as `file:line: what`."""
    pairings = pairing_packages() if pairings is None else pairings
    found: list[str] = []
    for path in sorted((root / "byoo").rglob("*.py")):
        module, package = _module_name(root, path)
        rel = path.relative_to(root)
        for line, name in imports_of(path.read_text(encoding="utf-8"), package):
            where = f"{rel}:{line}"
            if name.split(".")[0] in pairings:
                found.append(f"{where}: the base imports a pairing, `{name}`")
            if _within(module, "byoo.domain") and _within(name, "byoo.process"):
                found.append(f"{where}: byoo.domain imports byoo.process (`{name}`)")
            if _within(module, "byoo.process") and _within(name, "byoo.domain"):
                found.append(f"{where}: byoo.process imports byoo.domain (`{name}`)")
    return found
