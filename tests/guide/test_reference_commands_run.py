"""The `byoo-surface` commands the reference shows run as shown (the installed command, as a subprocess).

The fenced `bash` blocks of `docs/reference/README.md` (and of any page under `docs/guide/`, as it comes) are
read back; each line that starts with `byoo-surface` is run in a fresh temporary directory with a store of its
own in it where a line names none, and must end with status 0: a user who types a documented command is not
refused. The commands need no instance and no identity, so none is given here.
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAGES = [ROOT / "docs" / "reference" / "README.md", *sorted((ROOT / "docs" / "guide").glob("*.md"))]
BIN = Path(sys.executable).parent
FENCE = re.compile(r"^```bash\n(.*?)^```", re.DOTALL | re.MULTILINE)
PROGRAM = "byoo-surface"


def commands() -> list[tuple[str, str]]:
    found = []
    for page in PAGES:
        if not page.is_file():
            continue
        for block in FENCE.findall(page.read_text()):
            found += [
                (page.name, line.strip())
                for line in block.splitlines()
                if line.strip().startswith(PROGRAM + " ")
            ]
    return found


def test_the_reference_shows_commands_to_run():
    assert any(page == "README.md" for page, _ in commands())


@pytest.mark.parametrize("command", [c for _, c in commands()])
def test_a_shown_command_runs_as_shown(command, tmp_path):
    words = shlex.split(command)
    argv = [str(BIN / words[0]), *words[1:]]
    if "--store" not in words:
        argv[1:1] = ["--store", str(tmp_path / "store")]
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    done = subprocess.run(
        argv, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=120, check=False
    )
    assert done.returncode == 0, (command, done.returncode, done.stdout[:400], done.stderr[:400])
    assert "Traceback" not in done.stderr
