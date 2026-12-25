"""The agent users' sandbox refuses a read of the repository (UC-25).

The protocol keeps synthetic agent users out of the repository and the test files by the sandbox the binding
provides (protocol section 9; criteria UC-25: a user reads only the documents their kind is given). Its form: a
process started by `scripts/usertest/sandbox.sh WORKDIR COMMAND...` works in WORKDIR, a folder outside the
repository, and every read under each checkout of the repository (every worktree git lists for it) is refused
to it and to every process it starts. Here a process started in that form tries to read a repository file and to list the
repository, and fails; the same read outside the sandbox succeeds, and a file of its own working folder is read,
so the refusal is the sandbox's and the sandbox is otherwise usable. A working folder inside the repository is
refused before anything runs.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SANDBOX = ROOT / "scripts" / "usertest" / "sandbox.sh"
FILE = ROOT / "AGENTS.md"

MECHANISMS = ("sandbox-exec", "bwrap")
"""The system's own sandboxes the script may use (macOS, Linux). Whether one is on this machine is decided here,
not by the script: where one is, the script must make a sandbox with it, and saying it cannot fails."""
pytestmark = pytest.mark.skipif(
    not any(shutil.which(m) for m in MECHANISMS),
    reason=f"no sandbox mechanism on this machine (none of {', '.join(MECHANISMS)} on the path)",
)


def sandboxed(workdir: Path, *command: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SANDBOX), str(workdir), *command],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


def checkouts() -> list[Path]:
    """Every checkout of this repository, as git lists them (the main one and each worktree)."""
    done = subprocess.run(
        ["git", "-C", str(ROOT), "worktree", "list", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    found = [
        Path(line[len("worktree ") :])
        for line in done.stdout.splitlines()
        if line.startswith("worktree ")
    ]
    return found or [ROOT]


def prepared(tmp_path: Path) -> Path:
    """A working folder for the sandbox, outside the repository, once the script says it can make one."""
    assert SANDBOX.is_file(), f"{SANDBOX.relative_to(ROOT)} is missing"
    check = subprocess.run(
        ["bash", str(SANDBOX), "--check"], capture_output=True, text=True, check=False
    )
    assert check.returncode == 0, check.stderr  # a mechanism is on this machine (pytestmark)
    here = tmp_path / "user"
    here.mkdir()
    (here / "note.txt").write_text("the user's own note\n")
    return here


def test_a_read_of_a_repository_file_in_the_sandbox_fails(tmp_path):
    workdir = prepared(tmp_path)
    cat = shutil.which("cat")
    assert cat
    head = FILE.read_text().splitlines()[0]
    outside = subprocess.run([cat, str(FILE)], capture_output=True, text=True, check=False)
    assert (
        outside.returncode == 0 and head in outside.stdout
    )  # the same read, unsandboxed, succeeds
    inside = sandboxed(workdir, cat, str(FILE))
    assert inside.returncode != 0 and head not in inside.stdout, inside


def test_every_checkout_of_the_repository_is_unreadable_in_the_sandbox(tmp_path):
    workdir = prepared(tmp_path)
    ls, cat = shutil.which("ls"), shutil.which("cat")
    assert ls and cat
    probed = [c for c in checkouts() if (c / "AGENTS.md").is_file()]  # a stale entry proves nothing
    assert ROOT in probed, probed
    for checkout in probed:
        # each path is read outside the sandbox first, so its refusal inside is the sandbox's
        outside = subprocess.run([ls, str(checkout)], capture_output=True, text=True, check=False)
        assert outside.returncode == 0 and "AGENTS.md" in outside.stdout, (checkout, outside)
        listed = sandboxed(workdir, ls, str(checkout))
        assert listed.returncode != 0 and "AGENTS.md" not in listed.stdout, (checkout, listed)
        file = checkout / "AGENTS.md"
        outside = subprocess.run([cat, str(file)], capture_output=True, text=True, check=False)
        assert outside.returncode == 0 and outside.stdout, (checkout, outside.stderr)
        read = sandboxed(workdir, cat, str(file))
        assert read.returncode != 0 and read.stdout == "", (checkout, read)


def test_the_sandbox_works_in_its_own_folder(tmp_path):
    workdir = prepared(tmp_path)
    cat, pwd = shutil.which("cat"), shutil.which("pwd")
    assert cat and pwd
    read = sandboxed(workdir, cat, "note.txt")
    assert read.returncode == 0 and read.stdout == "the user's own note\n", read
    where = sandboxed(workdir, pwd, "-P")
    assert Path(where.stdout.strip()) == workdir.resolve(), where


def test_a_working_folder_inside_the_repository_is_refused(tmp_path):
    prepared(tmp_path)
    touch = shutil.which("touch")
    assert touch
    marker = tmp_path / "ran"
    done = sandboxed(ROOT / "docs", touch, str(marker))
    assert done.returncode != 0 and not marker.exists(), done
