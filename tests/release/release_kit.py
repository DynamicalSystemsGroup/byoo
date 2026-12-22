"""Shared reading for the release tests: the release set, each distribution's metadata, its direct imports.

The release set is every distribution the workspace builds: the root project (`byoo`) and every member
the root's `[tool.uv.workspace] members` globs name. A member added later is walked without a change here.

A direct import is an absolute `import x` or `from x import ...` anywhere in a distribution's sources
(module level or inside a function), reduced to its top-level module. Two kinds are set apart:

- imports under `if TYPE_CHECKING:` are never run, so they need no declaration;
- *guarded* imports, inside a `try` whose handler catches `ImportError` or `ModuleNotFoundError`, are
  optional features the code reports as missing; they need no declaration either, but they are listed by
  `imports()` so a test can name each one (a new guarded import is seen, not silently exempt).

An import is declared when the distribution that provides it is named in the distribution's
`[project] dependencies` or in any `[project.optional-dependencies]` extra (an extra declares the import of
the feature it gates: scat-tools' `draw` and `mcp`).

`packaging` is read through pytest, which depends on it; it is not a dependency of any distribution here.
"""

from __future__ import annotations

import ast
import glob
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from importlib.metadata import packages_distributions
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "uv.lock"


def read_toml(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def member_dirs(root: Path = ROOT) -> list[Path]:
    """The root project's directory, then each workspace member's, in name order."""
    globs = read_toml(root / "pyproject.toml")["tool"]["uv"]["workspace"]["members"]
    found = {
        Path(p)
        for g in globs
        for p in glob.glob(str(root / g))
        if Path(p, "pyproject.toml").is_file()
    }
    return [root, *sorted(found)]


@dataclass(frozen=True)
class Dist:
    """One distribution of the release set, read from its `pyproject.toml`."""

    directory: Path
    pyproject: dict

    @property
    def project(self) -> dict:
        return self.pyproject["project"]

    @property
    def name(self) -> str:
        return canonicalize_name(self.project["name"])

    @property
    def version(self) -> str:
        return self.project["version"]

    @property
    def requirements(self) -> list[Requirement]:
        """Every declared requirement: the dependencies, then each extra's."""
        extras = self.project.get("optional-dependencies", {})
        given = [*self.project.get("dependencies", []), *(r for v in extras.values() for r in v)]
        return [Requirement(r) for r in given]

    @property
    def declared(self) -> set[str]:
        return {canonicalize_name(r.name) for r in self.requirements}

    @property
    def sources(self) -> Path:
        return self.directory / "src"

    @property
    def top_modules(self) -> set[str]:
        """The top-level importable names the distribution's own sources provide."""
        return {
            p.name if p.is_dir() else p.stem
            for p in self.sources.iterdir()
            if (p.is_dir() and (p / "__init__.py").is_file()) or p.suffix == ".py"
        }

    @property
    def workspace_sources(self) -> set[str]:
        sources = self.pyproject.get("tool", {}).get("uv", {}).get("sources", {})
        return {canonicalize_name(k) for k, v in sources.items() if v.get("workspace") is True}


def release_set(root: Path = ROOT) -> list[Dist]:
    return [Dist(d, read_toml(d / "pyproject.toml")) for d in member_dirs(root)]


def by_name(root: Path = ROOT) -> dict[str, Dist]:
    return {d.name: d for d in release_set(root)}


def locked_versions(lock: Path = LOCK) -> dict[str, str]:
    """Each package's version as `uv.lock` resolves it."""
    return {
        canonicalize_name(p["name"]): p["version"]
        for p in read_toml(lock)["package"]
        if "version" in p
    }


# ---- imports ----------------------------------------------------------------------------------------


@dataclass
class Imports:
    """A distribution's direct imports, by top-level module: where each is made."""

    checked: dict[str, list[str]] = field(default_factory=dict)
    guarded: dict[str, list[str]] = field(default_factory=dict)
    typing_only: dict[str, list[str]] = field(default_factory=dict)


def _is_type_checking(test: ast.expr) -> bool:
    return (isinstance(test, ast.Name) and test.id == "TYPE_CHECKING") or (
        isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING"
    )


def _catches_import_error(handler: ast.ExceptHandler) -> bool:
    names = {"ImportError", "ModuleNotFoundError"}
    t = handler.type
    if t is None:
        return False
    elts = t.elts if isinstance(t, ast.Tuple) else [t]
    return any(isinstance(e, ast.Name) and e.id in names for e in elts)


def _walk(node: ast.AST, kind: str, out: list[tuple[str, str, int]]) -> None:
    if isinstance(node, ast.Import):
        out.extend((a.name.split(".")[0], kind, node.lineno) for a in node.names)
        return
    if isinstance(node, ast.ImportFrom):
        if node.level == 0 and node.module:
            out.append((node.module.split(".")[0], kind, node.lineno))
        return
    if isinstance(node, ast.If) and _is_type_checking(node.test):
        for child in node.body:
            _walk(child, "typing_only", out)
        for child in node.orelse:
            _walk(child, kind, out)
        return
    if isinstance(node, ast.Try) and any(_catches_import_error(h) for h in node.handlers):
        for child in node.body:
            _walk(child, "guarded" if kind == "checked" else kind, out)
        for child in [*node.handlers, *node.orelse, *node.finalbody]:
            _walk(child, kind, out)
        return
    for child in ast.iter_child_nodes(node):
        _walk(child, kind, out)


def imports(sources: Path, own: set[str]) -> Imports:
    """The third-party direct imports under `sources`: stdlib, `__future__` and `own` modules left out."""
    found = Imports()
    for path in sorted(sources.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        made: list[tuple[str, str, int]] = []
        _walk(tree, "checked", made)
        for module, kind, line in made:
            if module in sys.stdlib_module_names or module == "__future__" or module in own:
                continue
            getattr(found, kind).setdefault(module, []).append(
                f"{path.relative_to(sources)}:{line}"
            )
    return found


def module_providers(root: Path = ROOT) -> dict[str, set[str]]:
    """Top-level module -> the distributions that provide it: the installed environment's map, with the
    workspace's own distributions read from their sources (an editable install does not list them)."""
    found = {m: {canonicalize_name(d) for d in ds} for m, ds in packages_distributions().items()}
    for dist in release_set(root):
        for module in dist.top_modules:
            found[module] = {dist.name}
    return found


def undeclared(dist: Dist, providers: dict[str, set[str]]) -> dict[str, list[str]]:
    """Each checked import none of whose providers is declared: module -> where it is made."""
    got = imports(dist.sources, dist.top_modules)
    return {
        m: where
        for m, where in got.checked.items()
        if not (providers.get(m, set()) & dist.declared)
    }


# ---- building ---------------------------------------------------------------------------------------


def build(out: Path, root: Path = ROOT, from_sdist: bool = False) -> list[Path]:
    """Build every distribution of the release set into `out`, offline from uv's cache: the sdist, and the
    wheel from the source tree (not from the sdist, so what the sdist leaves out is seen in the sdist).
    With `from_sdist`, uv's default build instead: the sdist, then the wheel built from that sdist."""
    for kind in [None] if from_sdist else ["--sdist", "--wheel"]:
        subprocess.run(
            [
                "uv",
                "build",
                "--offline",
                "--all-packages",
                *([kind] if kind else []),
                "--out-dir",
                str(out),
                "-q",
            ],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
    return sorted(out.iterdir())


def artefact_stem(name: str, version: str) -> str:
    return f"{re.sub(r'[-_.]+', '_', name)}-{version}"
