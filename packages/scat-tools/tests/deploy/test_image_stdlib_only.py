"""The image test runs in the Image workflow with the standard library and pytest only: no project install. A fixture
in `tests/conftest.py` that imports the package breaks it there, at setup. This runs that test in a clean
interpreter that cannot import the package, with a stand-in `docker` so the test is not skipped and its fixtures
run, so the break shows here and not only in the workflow."""

import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).parents[2]
DOCKER = '#!/bin/sh\necho "layered png trace png"\n'  # answers `docker info` and the probe
RUN = """
import sys
class Block:
    def find_spec(self, name, path=None, target=None):
        if name == "scat_tools" or name.startswith("scat_tools."):
            raise ModuleNotFoundError("No module named 'scat_tools'", name=name)
sys.meta_path.insert(0, Block())
import pytest
sys.exit(pytest.main(sys.argv[1:]))
"""


def test_the_image_test_runs_without_the_package(tmp_path):
    docker = tmp_path / "docker"
    docker.write_text(DOCKER)
    docker.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env.update(PATH=f"{tmp_path}{os.pathsep}{env['PATH']}", SCAT_IMAGE_TEST="1")
    run = subprocess.run(
        [sys.executable, "-c", RUN, "tests/deploy/test_image.py", "-q", "-p", "no:cacheprovider"]
        + ["--rootdir", ".", "-c", "/dev/null"],
        check=False,
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert run.returncode == 0 and "1 passed" in run.stdout, run.stdout + run.stderr
