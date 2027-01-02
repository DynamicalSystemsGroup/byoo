"""UT-17 (test design 2): PD-1, PD-8, R-2, the import graph: the spec's half and the base's thin core.

The spec's half. No module of ``spec/logical/`` or ``spec/functional/`` imports ``mcp``, ``rdflib`` or ``pyshacl``
(the spec is representation-free and free of the MCP and command-line adapter, so a physical binding is added to it,
never built into it). The scan reads the syntax tree, so an import inside a function or under ``TYPE_CHECKING``, and a
dynamic ``import_module`` or ``__import__`` of one of them by a constant name, are found as well as a top-level
statement.

The base's half (phase 4, WP41). The rules are the data below: the core (``src/byoo`` less ``OUTSIDE_CORE``) imports
only the standard library (``sys.stdlib_module_names``) and its own modules, and no module of an outside-core part;
``mcp`` is imported only by the seam file ``SEAM`` names (none yet); ``rdflib`` and ``pyshacl`` nowhere under
``src/byoo``; and ``import byoo``, in a fresh interpreter, loads no outside-core module and nothing outside the
standard library. The base's scan reads the same forms as the spec's and, for the outside-core rule, a relative
import resolved against its module. Each rule is shown failing on a planted module in a scratch folder, for each form,
and passing on the real tree.
"""

from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest

SPEC = Path(__file__).resolve().parents[2] / "spec"
FORBIDDEN = frozenset({"mcp", "rdflib", "pyshacl"})
LAYERS = ("logical", "functional")

SRC = Path(__file__).resolve().parents[2] / "src"
PACKAGE = "byoo"
OUTSIDE_CORE = ("adapters", "stores", "engines")
"""The outside-core parts of the layout (WP41, "The layout that stands"); WP47 adds the adapter's place."""
SEAM: tuple[str, ...] = ()
"""The one file allowed to import ``mcp``, as a path under ``src/``; WP47 names it."""
SDK = "mcp"
NOWHERE = frozenset({"rdflib", "pyshacl"})


def forbidden_imports(source: str) -> set[str]:
    """The top-level package names of FORBIDDEN that a module's source imports, statically or by a constant name."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        elif (
            isinstance(node, ast.Call)
            and (
                (isinstance(node.func, ast.Name) and node.func.id == "__import__")
                or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
            )
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            names = [node.args[0].value]
        else:
            continue
        found |= {n.split(".")[0] for n in names} & FORBIDDEN
    return found


def spec_modules() -> list[Path]:
    return sorted(p for layer in LAYERS for p in (SPEC / layer).rglob("*.py"))


def test_the_scan_reads_the_whole_spec_and_finds_each_form_of_a_forbidden_import():
    modules = spec_modules()
    assert {p.parent.name for p in modules} >= {"logical", "functional", "examples"}
    assert len(modules) > 30
    forms = {
        "import mcp": {"mcp"},
        "import rdflib.graph as g": {"rdflib"},
        "from pyshacl import validate": {"pyshacl"},
        "from mcp.server import fastmcp": {"mcp"},
        "def f():\n    import rdflib": {"rdflib"},
        "import importlib\nimportlib.import_module('pyshacl.x')": {"pyshacl"},
        "__import__('mcp')": {"mcp"},
        "import json, os\nfrom . import base\nfrom .mcp_like import x": set(),
        "from functional import base": set(),
    }
    for source, expected in forms.items():
        assert forbidden_imports(source) == expected, source


@pytest.mark.parametrize("path", spec_modules(), ids=lambda p: str(p.relative_to(SPEC)))
def test_no_spec_module_imports_the_mcp_sdk_or_a_representation_library(path):
    assert forbidden_imports(path.read_text()) == set()


# ---- the base's half: the thin core ----


def module_name(path: Path, src: Path) -> str:
    """The dotted module name of a file under src (a package's ``__init__.py`` is the package)."""
    parts = path.relative_to(src).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def imported_names(source: str, module: str, is_package: bool = False) -> set[str]:
    """The absolute dotted names a module's source imports: each statement's module, each ``from`` import's
    ``module.name``, a relative import resolved against the module, and a constant given to ``import_module``
    or ``__import__``."""
    here = module.split(".") if is_package else module.split(".")[:-1]
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = here[: len(here) - node.level + 1] if node.level else []
            stem = ".".join(base + ([node.module] if node.module else []))
            found |= {stem} | {f"{stem}.{a.name}" for a in node.names if a.name != "*"}
        elif (
            isinstance(node, ast.Call)
            and (
                (isinstance(node.func, ast.Name) and node.func.id == "__import__")
                or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
            )
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            found.add(node.args[0].value)
    return found - {""}


def base_modules(src: Path) -> list[tuple[Path, str, set[str]]]:
    """Each ``.py`` file under ``src/byoo``: its path, module name and imported names."""
    return [
        (
            p,
            module_name(p, src),
            imported_names(p.read_text(), module_name(p, src), p.stem == "__init__"),
        )
        for p in sorted((src / PACKAGE).rglob("*.py"))
    ]


def outside_core(name: str) -> bool:
    """Whether a dotted name is an outside-core part or a module in one."""
    parts = name.split(".")
    return len(parts) > 1 and parts[0] == PACKAGE and parts[1] in OUTSIDE_CORE


def core_violations(src: Path) -> list[str]:
    """A core module importing outside the standard library and the core's own modules."""
    return [
        f"{module} imports {name}"
        for _, module, names in base_modules(src)
        if not outside_core(module)
        for name in sorted(names)
        if name.split(".")[0] not in sys.stdlib_module_names | {PACKAGE}
    ]


def outside_part_violations(src: Path) -> list[str]:
    """A core module importing an outside-core part."""
    return [
        f"{module} imports {name}"
        for _, module, names in base_modules(src)
        if not outside_core(module)
        for name in sorted(names)
        if outside_core(name)
    ]


def sdk_importers(src: Path) -> list[str]:
    """The files under ``src/byoo`` that import the MCP SDK, as paths under src."""
    return [
        p.relative_to(src).as_posix()
        for p, _, names in base_modules(src)
        if any(n.split(".")[0] == SDK for n in names)
    ]


def nowhere_violations(src: Path) -> list[str]:
    """A file under ``src/byoo`` importing ``rdflib`` or ``pyshacl``."""
    return [
        f"{module} imports {name}"
        for _, module, names in base_modules(src)
        for name in sorted(names)
        if name.split(".")[0] in NOWHERE
    ]


def loaded_by_import(first: Path | None = None) -> list[str]:
    """The modules ``import byoo`` loads in a fresh interpreter (``first``: a folder put first on its path)."""
    code = (
        "import json, sys\n"
        + (f"sys.path.insert(0, {str(first)!r})\n" if first else "")
        + "before = set(sys.modules)\nimport byoo\nprint(json.dumps(sorted(set(sys.modules) - before)))\n"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], check=False, capture_output=True, text=True, timeout=60
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout.splitlines()[-1])


def fresh_violations(loaded: list[str]) -> list[str]:
    """A module ``import byoo`` loaded that is outside the core or outside the standard library."""
    return [
        name
        for name in loaded
        if outside_core(name) or name.split(".")[0] not in sys.stdlib_module_names | {PACKAGE}
    ]


# The forms the spec's scan reads, each with {m} the name imported.
FORMS = {
    "import": "import {m}\n",
    "import-dotted-as": "import {m}.x as g\n",
    "from": "from {m} import y\n",
    "from-dotted": "from {m}.x import y\n",
    "in-function": "def f():\n    import {m}\n",
    "import-module": "import importlib\nimportlib.import_module('{m}.x')\n",
    "dunder-import": "__import__('{m}')\n",
}
# The forms that reach an outside-core part by its parent or relatively, as (file under src/byoo, source).
PART_FORMS = {
    "from-package": ("planted.py", "from byoo import stores\n"),
    "relative-package": ("planted.py", "from . import engines\n"),
    "relative-module": ("planted.py", "from .stores import held\n"),
    "relative-parent": ("ledger/planted.py", "from .. import adapters\n"),
}
# Each rule of the base's half: (where the plant goes under src/byoo, the name planted, the rule's findings).
RULES = {
    "core-stdlib-only": ("planted.py", "yaml", core_violations),
    "core-no-outside-part": ("ledger/planted.py", "byoo.stores", outside_part_violations),
    "mcp-only-in-the-seam": ("stores/planted.py", SDK, sdk_importers),
    "no-rdflib": ("adapters/planted.py", "rdflib", nowhere_violations),
    "no-pyshacl": ("planted.py", "pyshacl", nowhere_violations),
}


def scratch_base(root: Path, files: dict[str, str]) -> Path:
    """A scratch ``src/`` holding a ``byoo`` package with every outside-core part, and the given files."""
    src = root / "src"
    for part in ("", "ledger", *OUTSIDE_CORE):
        (src / PACKAGE / part).mkdir(parents=True, exist_ok=True)
        (src / PACKAGE / part / "__init__.py").write_text('"""A part."""\n')
    for rel, text in files.items():
        (src / PACKAGE / rel).write_text(text)
    return src


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("rule", RULES)
def test_each_rule_fails_on_a_planted_module_in_each_form(tmp_path, rule, form):
    where, name, findings = RULES[rule]
    assert findings(scratch_base(tmp_path, {})) == []
    assert findings(scratch_base(tmp_path, {where: FORMS[form].format(m=name)})) != []


@pytest.mark.parametrize("form", PART_FORMS)
def test_a_core_module_reaching_an_outside_part_by_its_parent_or_relatively_fails(tmp_path, form):
    where, source = PART_FORMS[form]
    assert outside_part_violations(scratch_base(tmp_path, {where: source})) != []


def test_an_outside_part_may_import_the_core_and_the_named_seam_may_import_mcp(
    tmp_path, monkeypatch
):
    src = scratch_base(tmp_path, {"stores/s.py": "import byoo.ledger\nimport yaml\n"})
    assert core_violations(src) == outside_part_violations(src) == []
    src = scratch_base(tmp_path, {"adapters/seam.py": "import mcp\n"})
    assert sdk_importers(src) == ["byoo/adapters/seam.py"]
    monkeypatch.setattr(sys.modules[__name__], "SEAM", ("byoo/adapters/seam.py",))
    assert sdk_importers(src) == list(SEAM)
    src = scratch_base(
        tmp_path, {"adapters/seam.py": "import mcp\n", "stores/s.py": "import mcp\n"}
    )
    assert sdk_importers(src) != list(SEAM)


@pytest.mark.parametrize(
    "init",
    [
        "import byoo.stores\n",
        "import outsider\n",
        "import importlib\nimportlib.import_module('byoo.engines')\n",
    ],
)
def test_a_fresh_import_that_loads_an_outside_part_or_a_library_fails(tmp_path, init):
    src = scratch_base(tmp_path, {"__init__.py": init})
    (src / "outsider.py").write_text("")
    assert fresh_violations(loaded_by_import(src)) != []


def test_the_base_scan_reads_the_real_tree():
    modules = {module for _, module, _ in base_modules(SRC)}
    assert {PACKAGE, f"{PACKAGE}.stores"} <= modules


def test_the_core_imports_only_the_standard_library_and_its_own_modules():
    assert core_violations(SRC) == []


def test_no_core_module_imports_an_outside_core_part():
    assert outside_part_violations(SRC) == []


def test_only_the_named_seam_imports_mcp():
    assert sdk_importers(SRC) == list(SEAM)


def test_no_file_of_the_base_imports_rdflib_or_pyshacl():
    assert nowhere_violations(SRC) == []


def test_import_byoo_in_a_fresh_interpreter_loads_only_the_core_and_the_standard_library():
    loaded = loaded_by_import()
    assert PACKAGE in loaded
    assert fresh_violations(loaded) == []
