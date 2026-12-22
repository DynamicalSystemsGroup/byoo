"""R-11, R-12: each built sdist holds only what a build needs and what must travel with it: the sources
(`src/`), `pyproject.toml`, a README, `LICENSE`, `NOTICE`, the licence files the metadata lists, and the files
the wheel takes from outside `src/` (scat-tools' force-included ontology and guide). Nothing else: no
research, records, tests, documents, deploy files or vault fixtures (WP8 W-A, ACE ruling).

Two files are the build tools' own: `PKG-INFO`, and the `.gitignore` hatchling always copies in (it cannot be
excluded; it holds ignore patterns only). A wheel built from each sdist holds the same files as the wheel
built from the source tree, so the trim leaves nothing out that the wheel needs.
"""

from __future__ import annotations

import subprocess
import tarfile
import zipfile
from pathlib import Path

import pytest
from release_kit import ROOT, Dist, artefact_stem, release_set

DISTS = release_set()
IDS = [d.name for d in DISTS]

TOP_FILES = {"pyproject.toml", "PKG-INFO", "README.md", "LICENSE", "NOTICE", ".gitignore"}


def force_included(dist: Dist) -> set[str]:
    hatch = dist.pyproject.get("tool", {}).get("hatch", {}).get("build", {}).get("targets", {})
    return set(hatch.get("wheel", {}).get("force-include", {}))


def sdist_files(dist: Dist, built: Path) -> tuple[Path, set[str]]:
    stem = artefact_stem(dist.name, dist.version)
    (sdist,) = built.glob(f"{stem}.tar.gz")
    with tarfile.open(sdist) as tar:
        names = {m.name.removeprefix(f"{stem}/") for m in tar.getmembers() if m.isfile()}
    return sdist, names


def allowed(dist: Dist, name: str) -> bool:
    return (
        name.startswith("src/")
        or name in TOP_FILES
        or name in dist.project.get("license-files", [])
        or name in force_included(dist)
    )


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_the_sdist_holds_only_sources_metadata_readme_and_licences(dist: Dist, built: Path):
    _, names = sdist_files(dist, built)
    extra = sorted(n for n in names if not allowed(dist, n))
    assert not extra, f"{dist.name}: {len(extra)} files beyond the allowed ones, e.g. {extra[:5]}"
    assert {"pyproject.toml", "PKG-INFO"} <= names


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_the_sdist_holds_every_listed_licence_file_and_forced_file(dist: Dist, built: Path):
    _, names = sdist_files(dist, built)
    wanted = {*dist.project.get("license-files", []), *force_included(dist)}
    assert wanted <= names, sorted(wanted - names)


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_a_wheel_built_from_the_sdist_equals_the_wheel_from_the_tree(
    dist: Dist, built: Path, tmp_path
):
    subprocess.run(  # uv's default build: the sdist, then the wheel from that sdist
        ["uv", "build", "--offline", "--package", dist.name, "--out-dir", str(tmp_path), "-q"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    stem = artefact_stem(dist.name, dist.version)
    (from_sdist,) = tmp_path.glob(f"{stem}-*.whl")
    (from_tree,) = built.glob(f"{stem}-*.whl")

    def listing(wheel: Path) -> set[str]:
        with zipfile.ZipFile(wheel) as z:
            return {n for n in z.namelist() if not n.endswith("/RECORD")}

    assert listing(from_sdist) == listing(from_tree)
