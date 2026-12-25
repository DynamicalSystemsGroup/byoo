"""The agent users' sandbox refuses a read of the repository and of everything but its own folders (UC-25).

The protocol keeps synthetic agent users out of the repository and the test files by the sandbox the binding
provides (protocol section 9; criteria UC-25: a user reads only the documents their kind is given). Its form,
`scripts/usertest/sandbox.sh [--client PATH] [--home DIR] WORKDIR COMMAND...`, denies reads by default: the
process and every process it starts read only its working folder (outside the repository), a fresh empty home
that HOME points at, the system's libraries and tools, and the one client path it is given. Every other folder
is refused: each checkout of the repository (every worktree git lists for it), the user's own agent settings
(`~/.claude/projects`) and any copy of the repository elsewhere (a scratch copy, made here outside the
sandbox's folders). Each refused path is read outside the sandbox first, so the refusal is the sandbox's; a
file of its own working folder, its home and its client are read inside, so the sandbox is otherwise usable. A
working folder inside the repository is refused before anything runs. The network is not limited.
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


def sandboxed(
    workdir: Path, *command: str, client: Path | None = None
) -> subprocess.CompletedProcess:
    given = [] if client is None else ["--client", str(client)]
    return subprocess.run(
        ["bash", str(SANDBOX), *given, str(workdir), *command],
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


def refused_inside_and_read_outside(workdir: Path, folder: Path, file: Path) -> None:
    """`folder` is listed and `file` (under it) read outside the sandbox, and both are refused inside it. A
    failure shows sizes and exit statuses only, never what was read."""
    ls, cat = shutil.which("ls"), shutil.which("cat")
    assert ls and cat
    name = file.relative_to(folder).parts[0]
    outside = subprocess.run([ls, str(folder)], capture_output=True, text=True, check=False)
    assert outside.returncode == 0 and name in outside.stdout.splitlines(), (
        folder,
        outside.returncode,
    )
    read = subprocess.run([cat, str(file)], capture_output=True, text=True, check=False)
    assert read.returncode == 0 and read.stdout, (file, read.returncode, read.stderr)
    listed = sandboxed(workdir, ls, str(folder))
    shown = name in listed.stdout.splitlines()
    assert listed.returncode != 0 and not shown, (folder, listed.returncode, shown)
    read = sandboxed(workdir, cat, str(file))
    assert read.returncode != 0 and read.stdout == "", (file, read.returncode, len(read.stdout))


def test_a_scratch_copy_of_the_repository_is_unreadable_in_the_sandbox(tmp_path):
    workdir = prepared(tmp_path)
    copy = tmp_path / "copy"
    copy.mkdir()
    shutil.copy2(FILE, copy / FILE.name)
    refused_inside_and_read_outside(workdir, copy, copy / FILE.name)


def test_the_user_s_agent_settings_are_unreadable_in_the_sandbox(tmp_path):
    projects = Path.home() / ".claude" / "projects"
    files = sorted(f for f in projects.rglob("*") if f.is_file()) if projects.is_dir() else []
    if not files:
        pytest.skip(f"{projects} holds no file on this machine: nothing to refuse")
    workdir = prepared(tmp_path)
    memory = next((f for f in files if f.name == "MEMORY.md"), files[0])
    refused_inside_and_read_outside(workdir, projects, memory)


def test_the_user_s_home_is_fresh_and_empty_and_HOME_names_it(tmp_path):
    workdir = prepared(tmp_path)
    sh = shutil.which("sh")
    assert sh
    script = 'printf "%s\\n" "$HOME"; test -d "$HOME" && echo folder; ls -A "$HOME"; echo end'
    done = sandboxed(workdir, sh, "-c", script)
    assert done.returncode == 0, done
    home, *listed = done.stdout.splitlines()
    assert listed == ["folder", "end"], done.stdout  # a folder it can read, and empty
    assert Path(home).resolve() != Path.home().resolve(), home
    for checkout in checkouts():
        assert not Path(home).resolve().is_relative_to(checkout.resolve()), (home, checkout)
    assert not Path(home).exists(), home  # thrown away after the run


def test_the_sandbox_reads_the_client_it_is_given_and_no_other(tmp_path):
    workdir = prepared(tmp_path)
    client = tmp_path / "client"
    client.mkdir()
    sh = shutil.which("sh")
    assert sh
    (client / "lines.txt").write_text("the client's own data\n")
    cat = shutil.which("cat")
    assert cat
    given = sandboxed(workdir, cat, str(client / "lines.txt"), client=client)
    assert given.returncode == 0 and given.stdout == "the client's own data\n", given
    not_given = sandboxed(workdir, cat, str(client / "lines.txt"))
    assert not_given.returncode != 0 and not_given.stdout == "", not_given
