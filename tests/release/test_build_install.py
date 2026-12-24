"""R-12: the release set builds, installs from its built artefacts alone into a fresh virtual environment
outside the workspace, imports, runs `byoo-surface describe` on an installed pairing, passes its smoke checks,
and carries every bundled licence file in the installed artefacts (WP8 W-A; H-15). OD4: PEP 440 versions,
one number across byoo's own distributions.

The fast part reads metadata only. The build-and-install part is slow and runs with `scripts/check.sh --full`
(BYOO_FULL=1). It is offline: the distributions are built with `uv build --offline`, and the third-party
packages come from uv's cache at the versions `uv.lock` pins: `uv sync --frozen --offline` installs them into
the clean environment, the four wheels go on with `uv pip install --offline --no-deps`, `uv pip check`
confirms their declared dependencies are met by that set, and a resolving `uv pip install --offline` of the
wheels confirms their extras are too (see `install_steps`). It needs uv and a Python 3.12
that uv can find; a cache that lacks a locked wheel makes it fail, naming the package, rather than reach the
network.
"""

from __future__ import annotations

import importlib
import json
import os
import subprocess
from pathlib import Path

import pytest
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version
from release_kit import ROOT, Dist, artefact_stem, build, release_set

DISTS = release_set()
IDS = [d.name for d in DISTS]
NAMES = {d.name: d for d in DISTS}

VERSION = "0.1.0"
OWN_NUMBERING = {"scat-tools"}
"""Distributions that keep their own version line: scat-tools is numbered by its own project (its deploy
tests derive image tags from it), so OD4's one number covers byoo, byoo-surface and the entries."""

BACKENDS = {"byoo": "uv_build"}
"""The build backend of each distribution, as the repository has it (hatchling otherwise): never changed."""


# ---- fast: metadata ---------------------------------------------------------------------------------


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R12_versions_follow_pep440_and_byoo_shares_one_number(dist: Dist):
    assert str(Version(dist.version)) == dist.version
    if dist.name not in OWN_NUMBERING:
        assert dist.version == VERSION


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R12_requires_python_matches_the_root(dist: Dist):
    assert dist.project["requires-python"] == NAMES["byoo"].project["requires-python"] == ">=3.12"


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R12_inter_member_requirements_are_workspace_sources_admitting_the_member(dist: Dist):
    for req in dist.requirements:
        name = canonicalize_name(req.name)
        if name not in NAMES:
            continue
        assert name in dist.workspace_sources, f"{dist.name}: {name} is not a workspace source"
        assert req.specifier != SpecifierSet(), f"{dist.name}: {name} has no constraint"
        assert req.specifier.contains(NAMES[name].version, prereleases=True), f"{dist.name}: {req}"


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R12_build_backend_is_unchanged(dist: Dist):
    backend = dist.pyproject["build-system"]["build-backend"]
    assert (
        backend
        == {"uv_build": "uv_build", "hatchling": "hatchling.build"}[
            BACKENDS.get(dist.name, "hatchling")
        ]
    )


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R12_entry_point_scripts_name_importable_functions(dist: Dist):
    for script, target in dist.project.get("scripts", {}).items():
        module, _, function = target.partition(":")
        assert callable(getattr(importlib.import_module(module), function, None)), (
            f"{script} = {target}"
        )


OWN_NAME = {"scat-tools"}
"""Distributions that keep their project's own name; the rest are `byoo` or `byoo-` prefixed (OD2)."""


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R12_names_are_byoo_prefixed(dist: Dist):
    assert dist.name in OWN_NAME or dist.name == "byoo" or dist.name.startswith("byoo-")


def test_R12_ants_entry_is_byoo_ant_and_imports_as_ant_entry():
    ant = NAMES["byoo-ant"]
    assert ant.directory == ROOT / "packages" / "ant-entry" and ant.top_modules == {"ant_entry"}


def test_R12_byoo_surface_offers_its_command():
    assert NAMES["byoo-surface"].project["scripts"]["byoo-surface"] == "byoo_surface.cli.main:main"


# ---- slow: build, install outside the workspace, run ----------------------------------------------

BUNDLE = '''\
"""ANT's entry as an operator installs it: the bundle the release test names (`release_bundle:ANT`)."""
from types import SimpleNamespace

from ant_entry import attributes, cases, domain, pairing

ANT = SimpleNamespace(
    name="ant",
    pairing=pairing.PAIRING,
    operations=pairing.OPERATIONS,
    judge=cases.judge(),
    versions={"process": "ant light process", "domain": f"{domain.NAME} {domain.VERSION}"},
    attributes=attributes.ATTRIBUTES,
)
'''

SMOKE = """\
import importlib.resources as r, pathlib, sys
import byoo, byoo_surface, ant_entry, scat_tools
from ant_entry import cases, pairing
site = pathlib.Path(sys.argv[1]).resolve()
for m in (byoo, byoo_surface, ant_entry, scat_tools, cases, pairing):
    assert site in pathlib.Path(m.__file__).resolve().parents, f"{m.__name__} from {m.__file__}"
assert cases.read_case("hotel-keys"), "hotel-keys case is empty"
assert r.files("scat_tools").joinpath("scat.ttl").is_file(), "scat.ttl is not installed"
print("smoke ok")
"""


def _clean_env() -> dict[str, str]:
    drop = {"VIRTUAL_ENV", "PYTHONPATH", "UV_PROJECT_ENVIRONMENT", "UV_PROJECT", "CONDA_PREFIX"}
    return {k: v for k, v in os.environ.items() if k not in drop and not k.startswith("BYOO_")}


def _run(
    args: list[str], cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess:
    got = subprocess.run(
        args, cwd=cwd, env=env or _clean_env(), capture_output=True, text=True, check=False
    )
    assert got.returncode == 0, f"{args}\n{got.stdout}\n{got.stderr}"
    return got


Step = tuple[list[str], Path, dict[str, str]]
"""One command of the install: its arguments, its working directory, the variables added to the clean environment."""


def install_steps(root: Path, work: Path, venv: Path, wheels: list[Path]) -> list[Step]:
    """The offline install of the release set into the empty `venv`, as an ordered list of steps.

    uv's offline mode reads registry packages from the cache, and a cache that `uv sync --frozen` filled
    holds the locked wheels but not the registry's index entries that a name-resolving `uv pip install`
    needs. So the locked third-party set goes in by the lock itself, and the four wheels go on top without
    resolving anything, followed by a check that their declared dependencies are met by that set. The check
    does not look at the extras a wheel requires of a dependency, so the wheels are then installed once more,
    resolving: over the populated environment it has nothing to fetch unless a requirement is unmet."""
    python = str(venv / "bin" / "python")
    return [
        (
            ["uv", "sync", "--frozen", "--offline", "--all-packages", "--no-dev",
             "--no-install-workspace"],
            root,
            {"UV_PROJECT_ENVIRONMENT": str(venv)},
        ),
        (
            ["uv", "pip", "install", "--offline", "--no-deps", "--python", python,
             *map(str, wheels)],
            work,
            {},
        ),
        (["uv", "pip", "check", "--offline", "--python", python], work, {}),
        (["uv", "pip", "install", "--offline", "--python", python, *map(str, wheels)], work, {}),
    ]  # fmt: skip


# ---- fast: the shape of the offline install (needs no build, no cache) ---------------------------------


def _steps() -> list[Step]:
    work = Path("/w/clean")
    wheels = [work / "dist" / f"{d.name}.whl" for d in DISTS]
    steps = install_steps(ROOT, work, work / "venv", wheels)
    assert len(steps) == 4  # the locked set, the wheels, the check, the resolving install
    return steps


def test_R12_the_locked_set_goes_in_by_the_lock_offline_into_the_clean_venv():
    args, cwd, extra = _steps()[0]
    assert args[:2] == ["uv", "sync"]
    assert {"--frozen", "--offline", "--no-install-workspace", "--all-packages", "--no-dev"} <= set(
        args
    )
    assert (
        "--all-extras" not in args
    )  # only what the wheels declare: an extra's packages are not installed
    assert cwd == ROOT
    assert extra == {"UV_PROJECT_ENVIRONMENT": "/w/clean/venv"}


def test_R12_the_wheels_go_on_without_resolving_any_registry_name():
    args, _, _ = _steps()[1]
    wheels = [str(Path("/w/clean/dist") / f"{d.name}.whl") for d in DISTS]
    assert args[:3] == ["uv", "pip", "install"]
    assert "--offline" in args and "--no-deps" in args
    assert "--constraint" not in args
    assert [a for a in args if a.endswith(".whl")] == wheels
    bare = [a for a in args if not a.startswith("-") and a not in wheels]
    assert bare == [
        "uv",
        "pip",
        "install",
        "/w/clean/venv/bin/python",
    ]  # no package name to resolve


def test_R12_the_install_ends_by_checking_the_declared_dependencies_are_met():
    args, _, _ = _steps()[2]
    assert args[:3] == ["uv", "pip", "check"]
    assert "--offline" in args and args[args.index("--python") + 1] == "/w/clean/venv/bin/python"


def test_R12_a_resolving_install_of_the_wheels_confirms_the_set_offline():
    """`uv pip check` does not check the extras a wheel requires of a dependency (a member requiring
    `httpx[http2]` with h2 not locked passes it), so the wheels are installed once more, resolving their
    requirements, extras included, against the populated environment: offline, and without --no-deps."""
    args, cwd, extra = _steps()[3]
    wheels = [str(Path("/w/clean/dist") / f"{d.name}.whl") for d in DISTS]
    assert args[:3] == ["uv", "pip", "install"]
    assert "--offline" in args and "--no-deps" not in args
    assert args[args.index("--python") + 1] == "/w/clean/venv/bin/python"
    assert [a for a in args if a.endswith(".whl")] == wheels
    assert "--constraint" not in args and "--reinstall" not in args
    assert (cwd, extra) == (Path("/w/clean"), {})


@pytest.mark.skipif(
    os.environ.get("BYOO_FULL") != "1",
    reason="builds and installs the release set (over ~20 s): run with scripts/check.sh --full (BYOO_FULL=1)",
)
def test_R12_the_release_set_builds_installs_cleanly_and_runs(tmp_path_factory):
    work = tmp_path_factory.mktemp("clean")
    assert ROOT not in work.parents
    dist_dir = work / "dist"
    dist_dir.mkdir()
    build(dist_dir, from_sdist=True)  # the wheels installed are those built from the sdists
    wheels = []
    for dist in DISTS:
        found = list(dist_dir.glob(f"{artefact_stem(dist.name, dist.version)}-*.whl"))
        assert len(found) == 1, dist.name
        wheels.append(found[0])

    venv = work / "venv"
    _run(["uv", "venv", "--offline", "--python", "3.12", str(venv)], cwd=work)
    python = venv / "bin" / "python"
    for args, cwd, extra in install_steps(ROOT, work, venv, wheels):
        _run(args, cwd=cwd, env=_clean_env() | extra)

    site = Path(_run([str(python), "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
                     cwd=work).stdout.strip())  # fmt: skip
    assert ROOT not in site.parents
    for dist in DISTS:  # nothing from the workspace: each is a plain install, not an editable link
        info = site / f"{artefact_stem(dist.name, dist.version)}.dist-info"
        assert info.is_dir(), dist.name
        assert (
            not (info / "direct_url.json").exists()
            or '"editable": true' not in (info / "direct_url.json").read_text()
        )

    env = _clean_env() | {"PYTHONPATH": str(work / "bundle")}  # the bundle only: no workspace path
    assert ROOT not in (work / "bundle").parents
    (work / "bundle").mkdir()
    (work / "bundle" / "release_bundle.py").write_text(BUNDLE, encoding="utf-8")
    assert "smoke ok" in _run([str(python), "-c", SMOKE, str(site)], cwd=work, env=env).stdout

    described = _run(
        [str(venv / "bin" / "byoo-surface"), "--installed", "release_bundle:ANT",
         "describe", "--entry", "ant", "--json"],
        cwd=work, env=env,
    )  # fmt: skip
    value = json.loads(described.stdout)["value"]
    assert value["operations"], "describe listed no operation"

    _run([str(venv / "bin" / "scat"), "--help"], cwd=work, env=env)

    for dist in DISTS:
        info = site / f"{artefact_stem(dist.name, dist.version)}.dist-info"
        for f in dist.project.get("license-files", []):
            installed = info / "licenses" / f
            assert installed.is_file(), f"{dist.name}: {f} is not installed"
            assert installed.read_bytes() == (dist.directory / f).read_bytes()
