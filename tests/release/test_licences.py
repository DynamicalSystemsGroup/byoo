"""R-11: each distribution of the release set states its licence (SPDX) and lists its licence files, and the
built wheel and sdist carry them; ANT's entry carries ant-rdf's notices (CC0-1.0, CC-BY-4.0) (WP8 W-A;
H-14, H-15).

Each member's `LICENSE` is a verbatim copy of the repository's own. Its `NOTICE` is the root `NOTICE`
verbatim where the member holds SCAT's code (scat-tools: the root `NOTICE` licenses `packages/scat-tools/`
under the same terms), and otherwise the root `NOTICE` without that paragraph (`OWN_NOTICE`).
Any file named `LICENSE*` or `NOTICE*` a member ships under `src/` (bundled data with its own terms) must be listed as a licence file.
The distributions are built once, offline, into a temporary directory outside the repository.
"""

from __future__ import annotations

import tarfile
import zipfile
from email.parser import HeaderParser
from pathlib import Path

import pytest
from release_kit import ROOT, Dist, artefact_stem, release_set

DISTS = release_set()
IDS = [d.name for d in DISTS]

LICENCE = "Apache-2.0"
LICENCES = {"byoo-ant": "Apache-2.0 AND CC0-1.0 AND CC-BY-4.0"}
"""The SPDX expression each distribution states: Apache-2.0, and for ANT's entry also the terms of the
ant-rdf data it ships (ontology and shapes CC0-1.0, case records CC-BY-4.0: its `cases/NOTICE.md`)."""

ANT_NOTICES = [
    "src/ant_entry/cases/LICENSE.md",
    "src/ant_entry/cases/LICENSE-DOCS",
    "src/ant_entry/cases/LICENSE-ONTOLOGY",
    "src/ant_entry/cases/NOTICE.md",
]


def licence_files(dist: Dist) -> list[str]:
    return list(dist.project.get("license-files", []))


ROOT_NOTICE = (ROOT / "NOTICE").read_text(encoding="utf-8")
OWN_NOTICE = ROOT_NOTICE.replace(
    "\n\n"
    + next(p for p in ROOT_NOTICE.split("\n\n") if p.startswith("packages/scat-tools/")).rstrip(
        "\n"
    ),
    "",
)
"""The root NOTICE without its scat-tools paragraph: the notice of a member that holds no SCAT code."""
SCAT_NOTICE = {"byoo", "scat-tools"}
"""The distributions whose NOTICE is the root one verbatim."""


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R11_states_its_licence_as_spdx(dist: Dist):
    assert dist.project.get("license") == LICENCES.get(dist.name, LICENCE)


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R11_lists_the_repository_licence_and_its_notice(dist: Dist):
    listed = licence_files(dist)
    assert {"LICENSE", "NOTICE"} <= set(listed), f"{dist.name} lists {listed}"
    assert (dist.directory / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes(), dist.name
    notice = (dist.directory / "NOTICE").read_text(encoding="utf-8")
    assert notice == (ROOT_NOTICE if dist.name in SCAT_NOTICE else OWN_NOTICE), dist.name
    missing = [f for f in listed if not (dist.directory / f).is_file()]
    assert not missing, f"{dist.name} lists licence files it does not have: {missing}"


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R11_every_bundled_licence_or_notice_is_a_licence_file(dist: Dist):
    bundled = {
        str(p.relative_to(dist.directory))
        for p in dist.sources.rglob("*")
        if p.is_file() and p.name.upper().startswith(("LICENSE", "NOTICE"))
    }
    assert bundled <= set(licence_files(dist)), sorted(bundled - set(licence_files(dist)))


def test_R11_ant_entry_carries_the_ant_rdf_notices():
    ant = next(d for d in DISTS if d.name == "byoo-ant")
    assert set(ANT_NOTICES) <= set(licence_files(ant))


def _metadata(text: str):
    return HeaderParser().parsestr(text)


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R11_the_built_wheel_carries_licence_metadata_and_files(dist: Dist, built: Path):
    stem = artefact_stem(dist.name, dist.version)
    wheels = list(built.glob(f"{stem}-*.whl"))
    assert len(wheels) == 1, f"{stem}: {sorted(p.name for p in built.iterdir())}"
    with zipfile.ZipFile(wheels[0]) as whl:
        meta = _metadata(whl.read(f"{stem}.dist-info/METADATA").decode())
        assert meta["License-Expression"] == LICENCES.get(dist.name, LICENCE)
        assert sorted(meta.get_all("License-File") or []) == sorted(licence_files(dist))
        for f in licence_files(dist):
            got = whl.read(f"{stem}.dist-info/licenses/{f}")
            assert got == (dist.directory / f).read_bytes(), f"{dist.name}: {f}"


@pytest.mark.parametrize("dist", DISTS, ids=IDS)
def test_R11_the_built_sdist_carries_licence_metadata_and_files(dist: Dist, built: Path):
    stem = artefact_stem(dist.name, dist.version)
    sdists = list(built.glob(f"{stem}.tar.gz"))
    assert len(sdists) == 1, f"{stem}: {sorted(p.name for p in built.iterdir())}"
    with tarfile.open(sdists[0]) as sdist:
        names = set(sdist.getnames())
        meta = _metadata(sdist.extractfile(f"{stem}/PKG-INFO").read().decode())
        assert meta["License-Expression"] == LICENCES.get(dist.name, LICENCE)
        for f in licence_files(dist):
            assert f"{stem}/{f}" in names, f"{dist.name}: {f} is not in the sdist"
            got = sdist.extractfile(f"{stem}/{f}").read()
            assert got == (dist.directory / f).read_bytes(), f"{dist.name}: {f}"


def test_R11_the_own_notice_is_the_root_notice_less_the_scat_tools_paragraph():
    assert OWN_NOTICE == (
        "byoo\nCopyright 2026 Dynamical Systems Group\n\n"
        "Licensed under the Apache License, Version 2.0 (see LICENSE).\n"
    )
