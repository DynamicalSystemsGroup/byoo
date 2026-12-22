"""R-10: every third-party module a distribution of the release set imports directly is declared, with a
constraint that admits the locked version (WP8 W-A; H-13).

How imports are read, and which need no declaration (`TYPE_CHECKING`-only and guarded imports), is stated in
`release_kit`'s module note. The checker itself is tested on a scratch copy of a member with a planted import.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from release_kit import (
    ROOT,
    Dist,
    imports,
    locked_versions,
    module_providers,
    read_toml,
    release_set,
    undeclared,
)

DISTS = release_set()
IDS = [d.name for d in DISTS]
PROVIDERS = module_providers()
LOCKED = locked_versions()

GUARDED = {
    "scat-tools": {"nbformat", "nbclient", "matplotlib"},
}
"""The guarded imports each distribution makes (optional features reported as missing when absent):
scat-tools' notebook run needs nbclient and nbformat, which are not locked; matplotlib's guard is the
`draw` feature's own check, and the extra declares it."""


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R10_every_direct_import_is_declared(dist: Dist):
    missing = undeclared(dist, PROVIDERS)
    assert not missing, (
        f"{dist.name} imports modules whose distributions it does not declare: "
        + "; ".join(
            f"{m} (from {sorted(PROVIDERS.get(m, {'?'}))}) at {w[0]}" for m, w in missing.items()
        )
    )


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R10_every_imported_module_has_a_known_provider(dist: Dist):
    got = imports(dist.sources, dist.top_modules)
    unknown = sorted(m for m in got.checked if m not in PROVIDERS)
    assert not unknown, f"{dist.name}: no installed distribution provides {unknown}"


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R10_guarded_imports_are_the_named_ones(dist: Dist):
    got = imports(dist.sources, dist.top_modules)
    assert set(got.guarded) == GUARDED.get(dist.name, set())


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R10_every_constraint_admits_the_locked_version(dist: Dist):
    wrong = []
    for req in dist.requirements:
        name = canonicalize_name(req.name)
        assert name in LOCKED, f"{dist.name} declares {name}, which uv.lock does not resolve"
        if not req.specifier.contains(LOCKED[name], prereleases=True):
            wrong.append(f"{req} excludes the locked {LOCKED[name]}")
    assert not wrong, f"{dist.name}: " + "; ".join(wrong)


UNBOUNDED = {"scat-tools": {"matplotlib", "uvicorn"}}
"""Requirements that today lack a floor or an upper bound, named exactly: scat-tools' `draw` and `mcp`
extras (`matplotlib>=3.8`, bare `uvicorn`), SCAT's upstream constraints, left as they are until the ACE rules.
Every other requirement is bounded below and above, so a bare name cannot pass the check above vacuously."""


def _unbounded(dist: Dist) -> set[str]:
    out = set()
    for req in dist.requirements:
        ops = {s.operator for s in req.specifier}
        if not (ops & {">=", ">", "~=", "=="}) or not (ops & {"<", "<=", "~=", "=="}):
            out.add(canonicalize_name(req.name))
    return out


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R10_every_constraint_is_bounded_below_and_above(dist: Dist):
    assert _unbounded(dist) == UNBOUNDED.get(dist.name, set()), dist.name


TESTED_FLOORS = {"byoo-surface": {"mcp": ">=1.30,<2"}}
"""Constraints the ACE set to what was tested (the surface's MCP code is exercised on mcp 1.30)."""


def test_R10_constraints_start_at_what_was_tested():
    for name, wanted in TESTED_FLOORS.items():
        dist = next(d for d in DISTS if d.name == name)
        given = {canonicalize_name(r.name): r.specifier for r in dist.requirements}
        for dep, spec in wanted.items():
            assert given[dep] == SpecifierSet(spec), f"{name}: {dep}{given[dep]}"


def test_R10_the_lock_records_what_the_metadata_declares():
    """uv.lock's requires-dist for each workspace distribution names the declared requirements."""
    lock = {canonicalize_name(p["name"]): p for p in read_toml(ROOT / "uv.lock")["package"]}
    for dist in DISTS:
        recorded = {
            canonicalize_name(r["name"]) for r in lock[dist.name]["metadata"]["requires-dist"]
        }
        assert recorded == dist.declared, dist.name


# ---- the checker, tested on a scratch copy ---------------------------------------------------------


def _scratch_copy(tmp_path: Path, name: str) -> Dist:
    source = next(d for d in DISTS if d.name == name)
    copy = tmp_path / name
    shutil.copytree(source.directory / "src", copy / "src")
    shutil.copy(source.directory / "pyproject.toml", copy / "pyproject.toml")
    return Dist(copy, read_toml(copy / "pyproject.toml"))


def _plant(dist: Dist, text: str) -> None:
    package = min(dist.top_modules)
    (dist.sources / package / "planted.py").write_text(text, encoding="utf-8")


def test_R10_a_planted_undeclared_import_is_caught(tmp_path):
    copy = _scratch_copy(tmp_path, "byoo-ant")
    assert undeclared(copy, PROVIDERS) == {}
    _plant(copy, "def f():\n    import yaml\n    return yaml\n")
    assert set(undeclared(copy, PROVIDERS)) == {"yaml"}


def test_R10_a_dropped_declaration_is_caught(tmp_path):
    copy = _scratch_copy(tmp_path, "byoo-surface")
    deps = [r for r in copy.project["dependencies"] if not r.startswith("starlette")]
    dropped = Dist(
        copy.directory, {**copy.pyproject, "project": {**copy.project, "dependencies": deps}}
    )
    assert set(undeclared(dropped, PROVIDERS)) == {"starlette"}


def test_R10_only_a_type_checking_block_is_exempt(tmp_path):
    """An import under any other condition is a direct import and must be declared."""
    copy = _scratch_copy(tmp_path, "byoo-ant")
    _plant(copy, "import os\nif os.name:\n    import yaml\nelse:\n    import matplotlib\n")
    got = imports(copy.sources, copy.top_modules)
    assert not got.typing_only and not got.guarded
    assert set(undeclared(copy, PROVIDERS)) == {"yaml", "matplotlib"}


def test_R10_typing_dot_type_checking_is_exempt_too(tmp_path):
    copy = _scratch_copy(tmp_path, "byoo-ant")
    _plant(copy, "import typing\nif typing.TYPE_CHECKING:\n    import yaml\n")
    assert set(imports(copy.sources, copy.top_modules).typing_only) == {"yaml"}
    assert undeclared(copy, PROVIDERS) == {}


def test_R10_type_checking_and_guarded_imports_need_no_declaration(tmp_path):
    copy = _scratch_copy(tmp_path, "byoo-ant")
    _plant(
        copy,
        "from typing import TYPE_CHECKING\n"
        "if TYPE_CHECKING:\n    import yaml\n"
        "try:\n    import matplotlib\nexcept ImportError:\n    matplotlib = None\n",
    )
    got = imports(copy.sources, copy.top_modules)
    assert set(got.typing_only) == {"yaml"} and set(got.guarded) == {"matplotlib"}
    assert undeclared(copy, PROVIDERS) == {}
