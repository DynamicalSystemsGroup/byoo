"""No module of the tests changes process-wide state when it is imported (the test guide, rule 5).

The whole tree runs in one process. A module that edits `sys.path`, `sys.modules`, `os.environ` or the working
directory at import (under any name it imported them by: an alias, `from sys import path`, `setattr(sys, ...)`,
`site.addsitedir`) leaves the edit for every file imported after it, so the first file imported decides which copy of a kit a later
file gets; the folders the tests share are put on the path once, by pytest's `pythonpath` setting. A cache on a
helper that more than one test file imports carries one file's results into another's tests; such a result is
held by a fixture, which gives it back.

What is import time: the statements of a module's body and of its class bodies, and decorators and default
values, but not the body of a function or a lambda (that runs when called) and not the body of an
`if __name__ == "__main__":` block (that runs only when the file is a program). The text of a child's script is
a string, so it is not code here. The scan reads the syntax tree; nothing is imported.

Four registrations at import are designed exemptions (`EXEMPTIONS`): each fills an append-only registry once, by
decorator or by a call beside what it registers, and the scan does not look for registrations.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parent
SHARED = ("sys.path", "sys.modules", "os.environ", "os.environb")
MODULES = (
    "sys",
    "os",
)  # an attribute of these set, deleted or rebound (`setattr(sys, ...)`) is shared state
STATE_CALLS = frozenset({"os.putenv", "os.unsetenv", "os.chdir", "os.fchdir", "site.addsitedir"})
EXEMPTIONS = {
    "register_hostile": "tests/shown/shown_hostile.py: surface_layer and surface_producers add hostile values "
    "(HOSTILE, NAMES, NAME_LIKE) once, at import, beside the drivers that use them",
    "driver": "tests/shown/shown_drivers.py: @driver adds each driver to DRIVERS where it is defined, once",
    "REGISTRY": "src/byoo/shown_registry.py: shown_producers and surface_producers add the producers' rows once, "
    "an append-only table the repo-wide net reads",
    "_measured": "tests/support/budgets.py: the session's time factor, measured once by design and read by every "
    "budget after",
}
"""The registrations at import that rule 5 allows, by name, each with its reason (the ACE's ruling of 24 Dec)."""
MUTATORS = frozenset(
    {
        "append",
        "clear",
        "extend",
        "insert",
        "pop",
        "popitem",
        "remove",
        "reverse",
        "setdefault",
        "sort",
        "update",
        "__setitem__",
        "__delitem__",
    }
)
CACHES = frozenset({"cache", "lru_cache", "functools.cache", "functools.lru_cache"})


def _is_main_block(node: ast.AST) -> bool:
    if not isinstance(node, ast.If) or not isinstance(node.test, ast.Compare):
        return False
    return ast.unparse(node.test) in ("__name__ == '__main__'", "'__main__' == __name__")


def import_time_nodes(tree: ast.Module):
    """Every node that runs when the module is imported (see the module text)."""
    todo: list[ast.AST] = list(tree.body)
    while todo:
        node = todo.pop()
        yield node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            todo += node.decorator_list
            todo += [d for d in (*node.args.defaults, *node.args.kw_defaults) if d is not None]
            continue
        if isinstance(node, ast.Lambda):
            todo += [d for d in (*node.args.defaults, *node.args.kw_defaults) if d is not None]
            continue
        if _is_main_block(node):
            todo += node.orelse
            continue
        todo += list(ast.iter_child_nodes(node))


def bindings(nodes: list[ast.AST]) -> dict[str, str]:
    """The names a module binds to `sys`, `os`, `site` or one of their attributes, by what they stand for:
    `import sys as s` gives s -> sys, `from os import environ as e` gives e -> os.environ."""
    names = {module: module for module in (*MODULES, "site")}
    for node in nodes:
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in names:
                    names[alias.asname or alias.name.split(".")[0]] = alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module in names:
            for alias in node.names:
                names[alias.asname or alias.name] = f"{node.module}.{alias.name}"
    return names


def _canon(node: ast.AST, names: dict[str, str]) -> str | None:
    """What a name or a dotted attribute stands for (`s.path` -> `sys.path`), or None."""
    if isinstance(node, ast.Name):
        return names.get(node.id, node.id)
    if isinstance(node, ast.Attribute):
        base = _canon(node.value, names)
        return None if base is None else f"{base}.{node.attr}"
    return None


def _shared(node: ast.AST, names: dict[str, str]) -> str | None:
    """The shared object a target or receiver names (`sys.path`, `sys.path[0]` ...), or None."""
    while isinstance(node, ast.Subscript):
        node = node.value
    text = _canon(node, names)
    return text if text in SHARED else None


def state_edits(source: str) -> list[tuple[int, str]]:
    """(line, what) of every edit of `sys.path`, `sys.modules`, `os.environ` or the working directory that runs
    at import."""
    found = []
    nodes = list(import_time_nodes(ast.parse(source)))
    names = bindings(nodes)
    for node in nodes:
        if isinstance(node, ast.Call):
            called = _canon(node.func, names)
            mutates = isinstance(node.func, ast.Attribute) and node.func.attr in MUTATORS
            on_module = called in ("setattr", "delattr") and node.args
            if (
                (mutates and _shared(node.func.value, names))
                or called in STATE_CALLS
                or (on_module and _canon(node.args[0], names) in MODULES)
            ):
                found.append((node.lineno, ast.unparse(node.func)))
        targets: list[ast.AST] = []
        if isinstance(node, ast.Assign):
            targets = list(node.targets)
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets = [node.target]
        elif isinstance(node, ast.Delete):
            targets = list(node.targets)
        for target in targets:
            for part in target.elts if isinstance(target, ast.Tuple | ast.List) else [target]:
                rebinds = isinstance(part, ast.Attribute) and _canon(part.value, names) in MODULES
                if _shared(part, names) or rebinds:
                    found.append(
                        (node.lineno, f"{type(node).__name__.lower()} {ast.unparse(part)}")
                    )
    return sorted(found)


def cached_helpers(source: str) -> list[tuple[int, str]]:
    """(line, name) of every function of the module's body under `functools.cache` or `lru_cache`."""
    found = []
    for node in ast.parse(source).body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            called = decorator.func if isinstance(decorator, ast.Call) else decorator
            if ast.unparse(called) in CACHES:
                found.append((node.lineno, node.name))
    return found


def imported_names(source: str) -> set[str]:
    """The top-level module names a file imports, wherever in the file the import is."""
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


def modules(root: Path = TESTS) -> dict[Path, str]:
    return {
        path: path.read_text(encoding="utf-8")
        for path in sorted(root.rglob("*.py"))
        if "__pycache__" not in path.parts
    }


def edits_at_import(root: Path = TESTS) -> list[str]:
    return [
        f"{path.relative_to(root.parent)}:{line}: {what}"
        for path, source in modules(root).items()
        for line, what in state_edits(source)
    ]


def shared_caches(root: Path = TESTS) -> list[str]:
    sources = modules(root)
    importers: dict[str, set[Path]] = {}
    for path, source in sources.items():
        if path.name.startswith("test_"):
            for name in imported_names(source):
                importers.setdefault(name, set()).add(path)
    return [
        f"{path.relative_to(root.parent)}:{line}: {name} (imported by "
        f"{', '.join(sorted(str(p.relative_to(root.parent)) for p in importers[path.stem]))})"
        for path, source in sources.items()
        for line, name in cached_helpers(source)
        if len(importers.get(path.stem, set()) - {path}) > 1
    ]


# ---- the scan itself, on texts whose answer is known


def test_the_scan_sees_an_edit_at_import_and_not_one_in_a_function_a_main_block_or_a_string():
    source = (
        "import os, sys\n"
        "sys.path.insert(0, 'a')\n"  # 2
        "sys.path[:0] = ['b']\n"  # 3
        "sys.modules['m'] = None\n"  # 4
        "os.environ.update(X='1')\n"  # 5
        "del os.environ['Y']\n"  # 6
        "if True:\n"
        "    sys.path.append('c')\n"  # 8
        "class C:\n"
        "    sys.modules.pop('n', None)\n"  # 10
        "def f(p=sys.path.remove('d')):\n"  # 11
        "    sys.path.insert(0, 'e')\n"
        "g = lambda: sys.path.append('f')\n"
        "CHILD = 'import sys; sys.path.insert(0, \"g\")'\n"
        "if __name__ == '__main__':\n"
        "    sys.path.insert(0, 'h')\n"
        "print(sys.path[0], os.environ.get('Z'))\n"
    )
    assert [line for line, _ in state_edits(source)] == [2, 3, 4, 5, 6, 8, 10, 11]


def test_the_scan_sees_a_cache_on_a_helper_only_where_two_test_files_import_it(tmp_path):
    (tmp_path / "tests" / "a").mkdir(parents=True)
    (tmp_path / "tests" / "a" / "kit.py").write_text(
        "import functools\n@functools.cache\ndef once(x):\n    return x\n", encoding="utf-8"
    )
    (tmp_path / "tests" / "a" / "alone.py").write_text(
        "from functools import lru_cache\n@lru_cache(maxsize=None)\ndef once(x):\n    return x\n",
        encoding="utf-8",
    )
    (tmp_path / "tests" / "a" / "test_one.py").write_text("import kit, alone\n", encoding="utf-8")
    (tmp_path / "tests" / "test_two.py").write_text("from kit import once\n", encoding="utf-8")
    assert shared_caches(tmp_path / "tests") == [
        "tests/a/kit.py:3: once (imported by tests/a/test_one.py, tests/test_two.py)"
    ]


# every other way to change the path, the loaded modules, the environment or the working directory at import:
# each is planted alone in a module, at its line 2
PLANTED = {
    "an alias of sys": "import sys as s\ns.path.insert(0, 'x')\n",
    "an alias of os": "import os as o\no.environ['X'] = '1'\n",
    "sys.path imported by its name": "from sys import path\npath.append('x')\n",
    "sys.modules imported under an alias": "from sys import modules as m\nm['x'] = None\n",
    "os.environ imported by its name": "from os import environ\nenviron.update(X='1')\n",
    "a site directory": "import site\nsite.addsitedir('x')\n",
    "a site directory imported by its name": "from site import addsitedir\naddsitedir('x')\n",
    "setattr on sys": "import sys\nsetattr(sys, 'path', [])\n",
    "setattr on os": "import os\nsetattr(os, 'environ', {})\n",
    "os.environb": "import os\nos.environb[b'X'] = b'1'\n",
    "a change of directory": "import os\nos.chdir('/')\n",
    "a change of directory imported by its name": "from os import chdir\nchdir('/')\n",
}


@pytest.mark.parametrize("form", PLANTED)
def test_the_guard_names_each_form_planted_in_a_module(tmp_path, form):
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "planted.py").write_text(PLANTED[form], encoding="utf-8")
    assert [edit.split(": ")[0] for edit in edits_at_import(tests)] == ["tests/planted.py:2"]


def test_each_exemption_names_a_registration_that_exists():
    for name, reason in EXEMPTIONS.items():
        where = TESTS.parent / reason.split(":")[0]
        assert where.is_file() and name in where.read_text(encoding="utf-8"), (name, reason)


# ---- the tests


def test_no_module_of_the_tests_edits_sys_path_sys_modules_or_the_environment_at_import():
    edits = edits_at_import()
    assert not edits, f"{len(edits)} edits at import:\n" + "\n".join(edits)


def test_no_helper_that_two_test_files_import_holds_a_cache():
    caches = shared_caches()
    assert not caches, f"{len(caches)} caches shared by test files:\n" + "\n".join(caches)
