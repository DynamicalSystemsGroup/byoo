"""The command a user types is `byoo`: the built `byoo-surface` wheel, installed into a fresh environment
outside the workspace, offers `byoo` (which answers `--help`) and no `byoo-surface` command.

The distribution stays `byoo-surface` and the import stays `byoo_surface`; only the console script is named
`byoo`. The build-and-install part is slow and runs with `scripts/check.sh --full` (BYOO_FULL=1), as it needs uv's offline cache; it is
offline, as the release build test is (see `test_build_install.install_steps`).
"""

from __future__ import annotations

import os
import subprocess

import pytest
from release_kit import ROOT, artefact_stem, by_name
from test_build_install import _clean_env, _run, install_steps


@pytest.mark.skipif(
    os.environ.get("BYOO_FULL") != "1",
    reason="builds and installs the wheel (needs uv's offline cache): run with scripts/check.sh --full (BYOO_FULL=1)",
)
def test_the_installed_wheel_offers_the_byoo_command_and_no_byoo_surface_command(tmp_path_factory):
    work = tmp_path_factory.mktemp("command")
    assert ROOT not in work.parents
    dists = by_name()
    names = ["byoo", "byoo-surface"]
    out = work / "dist"
    out.mkdir()
    for name in names:
        subprocess.run(
            ["uv", "build", "--offline", "--wheel", "--package", name, "--out-dir", str(out), "-q"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )  # fmt: skip
    wheels = [next(out.glob(f"{artefact_stem(n, dists[n].version)}-*.whl")) for n in names]

    venv = work / "venv"
    _run(["uv", "venv", "--offline", "--python", "3.12", str(venv)], cwd=work)
    for args, cwd, extra in install_steps(ROOT, work, venv, wheels)[:2]:
        _run(args, cwd=cwd, env=_clean_env() | extra)

    scripts = {p.name for p in (venv / "bin").iterdir()}
    assert "byoo" in scripts, sorted(scripts)
    assert "byoo-surface" not in scripts, sorted(scripts)
    helped = subprocess.run(
        [str(venv / "bin" / "byoo"), "--help"],
        cwd=work, env=_clean_env(), capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert helped.returncode == 0, (helped.stdout, helped.stderr)
