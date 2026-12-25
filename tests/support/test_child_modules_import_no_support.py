"""A module a child process loads imports nothing from `support`.

A child's path holds the folders `surface_layer` puts there (`tests/surface`, `tests/shown`, `tests/support`), and not
`tests/`, so `from support import x` is a `ModuleNotFoundError` in the child though it works under pytest. The modules
the children start from are named below; every module of the tests they import, and those in turn, is read as source
(no import) for a `support` import. A size a child module needs is a product constant imported from byoo, or a bare
number."""

from __future__ import annotations

import ast
from pathlib import Path

TESTS = Path(__file__).resolve().parent.parent
CHILD_ROOTS = ("surface_child", "surface_layer", "shown_hostile", "shown_drivers")


def _files() -> dict[str, list[Path]]:
    found: dict[str, list[Path]] = {}
    for path in TESTS.rglob("*.py"):
        if "__pycache__" not in path.parts:
            found.setdefault(path.stem, []).append(path)
    return found


def _imports(path: Path) -> tuple[set[str], list[str]]:
    """The top-level names a source imports, and the ones among them that name `support`."""
    names: set[str] = set()
    bad: list[str] = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
            if node.module.split(".")[0] == "support":
                bad.append(f"{path.relative_to(TESTS)}:{node.lineno}")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name.split(".")[0])
                if alias.name.split(".")[0] == "support":
                    bad.append(f"{path.relative_to(TESTS)}:{node.lineno}")
    return names, bad


def test_the_modules_a_child_loads_import_nothing_from_support():
    files = _files()
    seen: set[Path] = set()
    todo = [path for root in CHILD_ROOTS for path in files[root]]
    bad: list[str] = []
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        names, here = _imports(path)
        bad += here
        for name in names:
            if name in files and name != "support":
                todo += [
                    p
                    for p in files[name]
                    if p.name != "__init__.py" and not p.name.startswith("test_")
                ]
    assert not bad, bad
    assert len(seen) > len(CHILD_ROOTS)
