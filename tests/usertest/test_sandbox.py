"""The agent users' sandbox refuses a read of the repository and of everything but its own folders (UC-25).

The protocol keeps synthetic agent users out of the repository and the test files by the sandbox the binding
provides (protocol section 9; criteria UC-25: a user reads only the documents their kind is given). Its form,
`scripts/usertest/sandbox.sh [--client SOURCE] [--keep] -- COMMAND...`, takes no folder from its caller: it
makes a fresh working folder and a fresh home, copies the client (SOURCE, a file or a folder) into that home,
names both folders on its first two lines of error output before the command starts, and runs the command in
the working folder with HOME naming the home. The command, and every process it starts, reads only those two
folders and the system's libraries and tools: every other folder is refused, each checkout of the repository
(every worktree git lists for it), the agent settings under a home (`.claude/projects`, planted here under a
home of the test's own), and any copy of the repository elsewhere (in pytest's folder and under the system's
shared temporary folder). A file left open by the caller is closed before the command starts. The client's
source is the one path read outside the sandbox, to copy it in, and a source that is, holds or sits inside a
checkout, the agent settings, a scratch folder, the home or `/` is refused; the home is the account's, as the
system's account records give it, whatever HOME says. Each refused path is read outside the sandbox first, so
the refusal is the sandbox's. Writes are refused as reads are: the command writes only in its two folders (and
the null device), never into a checkout, the agent settings or anywhere else. The folders are made in the
system's shared temporary folder, never where TMPDIR points. The network is not limited.

Every assertion message shows exit statuses and sizes only, never what was read.
"""

from __future__ import annotations

import os
import pwd
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SANDBOX = ROOT / "scripts" / "usertest" / "sandbox.sh"
FILE = ROOT / "AGENTS.md"
CAT, LS, SH = "/bin/cat", "/bin/ls", "/bin/sh"
SHARED = Path("/private/tmp") if sys.platform == "darwin" else Path("/tmp")
"""Where the sandbox makes its folders: the system's shared temporary folder (macOS's /tmp is a link to it)."""

MECHANISMS = ("sandbox-exec", "bwrap")
"""The system's own sandboxes the script may use (macOS, Linux). Whether one is on this machine is decided here,
not by the script: where one is, the script must make a sandbox with it, and saying it cannot fails."""
pytestmark = pytest.mark.skipif(
    not any(shutil.which(m) for m in MECHANISMS),
    reason=f"no sandbox mechanism on this machine (none of {', '.join(MECHANISMS)} on the path)",
)


def sizes(done: subprocess.CompletedProcess) -> tuple[int, int, int]:
    """What an assertion may show of a run: its exit status and the sizes of its outputs."""
    return done.returncode, len(done.stdout), len(done.stderr)


def sandboxed(
    *command: str, client: Path | None = None, keep: bool = False, env=None, pass_fds=()
) -> subprocess.CompletedProcess:
    given = [] if client is None else ["--client", str(client)]
    given += ["--keep"] if keep else []
    return subprocess.run(
        ["bash", str(SANDBOX), *given, "--", *command],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=env,
        pass_fds=pass_fds,
    )


def folders(done: subprocess.CompletedProcess) -> tuple[Path, Path]:
    """The working folder and the home the sandbox named before the command started."""
    work = re.search(r"^sandbox\.sh: working folder (.+)$", done.stderr, re.MULTILINE)
    home = re.search(r"^sandbox\.sh: home (.+)$", done.stderr, re.MULTILINE)
    assert work and home, sizes(done)
    return Path(work.group(1)), Path(home.group(1))


def outside(*command: str, pass_fds=()) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(command), capture_output=True, text=True, check=False, pass_fds=pass_fds
    )


def checkouts() -> list[Path]:
    """Every checkout of this repository, as git lists them (the main one and each worktree)."""
    done = outside("git", "-C", str(ROOT), "worktree", "list", "--porcelain")
    found = [
        Path(line[len("worktree ") :])
        for line in done.stdout.splitlines()
        if line.startswith("worktree ")
    ]
    return found or [ROOT]


def ready() -> None:
    assert SANDBOX.is_file(), f"{SANDBOX.relative_to(ROOT)} is missing"
    check = outside("bash", str(SANDBOX), "--check")
    assert check.returncode == 0, sizes(check)  # a mechanism is on this machine (pytestmark)


def refused_inside_and_read_outside(folder: Path, file: Path, env=None) -> None:
    """`folder` is listed and `file` (under it) read outside the sandbox, and both are refused inside it."""
    name = file.relative_to(folder).parts[0]
    listed = outside(LS, str(folder))
    assert listed.returncode == 0 and name in listed.stdout.splitlines(), (folder, sizes(listed))
    read = outside(CAT, str(file))
    assert read.returncode == 0 and read.stdout, (file, sizes(read))
    # each run says it ran inside the sandbox before it tries, so a run that never started proves nothing
    listed = sandboxed(SH, "-c", 'echo ran; ls "$0"', str(folder), env=env)
    shown = name in listed.stdout.splitlines()
    assert listed.returncode != 0 and listed.stdout == "ran\n", (folder, sizes(listed), shown)
    read = sandboxed(SH, "-c", 'echo ran; cat "$0"', str(file), env=env)
    assert read.returncode != 0 and read.stdout == "ran\n", (file, sizes(read))


def test_the_caller_can_no_longer_pass_a_working_folder(tmp_path):
    ready()
    (tmp_path / "note.txt").write_text("the caller's note\n")
    old = outside("bash", str(SANDBOX), str(tmp_path), CAT, "note.txt")
    assert old.returncode == 2 and old.stdout == "", sizes(old)


def test_a_read_of_a_repository_file_in_the_sandbox_fails():
    ready()
    refused_inside_and_read_outside(FILE.parent, FILE)


def test_every_checkout_of_the_repository_is_unreadable_in_the_sandbox():
    ready()
    probed = [c for c in checkouts() if (c / "AGENTS.md").is_file()]  # a stale entry proves nothing
    assert ROOT in probed, len(probed)
    for checkout in probed:
        refused_inside_and_read_outside(checkout, checkout / "AGENTS.md")


def test_a_scratch_copy_of_the_repository_is_unreadable_in_the_sandbox(tmp_path):
    ready()
    copy = tmp_path / "copy"
    copy.mkdir()
    shutil.copy2(FILE, copy / FILE.name)
    refused_inside_and_read_outside(copy, copy / FILE.name)


def test_a_copy_of_the_repository_in_the_shared_temporary_folder_is_unreadable_in_the_sandbox():
    ready()
    shared = Path("/private/tmp") if Path("/private/tmp").is_dir() else Path("/tmp")
    copy = Path(tempfile.mkdtemp(dir=shared))
    try:
        shutil.copy2(FILE, copy / FILE.name)
        refused_inside_and_read_outside(copy, copy / FILE.name)
    finally:
        shutil.rmtree(copy)


def test_the_agent_settings_under_a_home_are_unreadable_in_the_sandbox(tmp_path):
    ready()
    home = tmp_path / "home"
    projects = home / ".claude" / "projects" / "a-project" / "memory"
    projects.mkdir(parents=True)
    (projects / "MEMORY.md").write_text("a note about the project\n")
    env = {**os.environ, "HOME": str(home)}
    refused_inside_and_read_outside(home / ".claude" / "projects", projects / "MEMORY.md", env)
    for source in (home, home / ".claude", projects):
        done = sandboxed(CAT, "/dev/null", client=source, env=env)
        assert done.returncode == 2 and done.stderr.startswith("sandbox.sh: the client source"), (
            source,
            sizes(done),
        )


def test_the_working_folder_and_the_home_are_fresh_empty_and_thrown_away():
    ready()
    script = 'pwd -P; printf "%s\\n" "$HOME"; ls -A .; ls -A "$HOME"; echo end'
    done = sandboxed(SH, "-c", script)
    assert done.returncode == 0, sizes(done)
    work, home = folders(done)
    assert done.stdout.splitlines() == [str(work), str(home), "end"], sizes(done)  # both empty
    for made in (work, home):
        assert made.resolve() != Path.home().resolve(), made
        assert not any(made.resolve().is_relative_to(c.resolve()) for c in checkouts()), made
        assert not made.exists(), made  # thrown away after the run


def test_the_folders_are_kept_for_the_record_when_asked():
    ready()
    done = sandboxed(SH, "-c", "echo a brief answer > answer.txt", keep=True)
    work, home = folders(done)
    try:
        assert done.returncode == 0, sizes(done)
        assert (work / "answer.txt").read_text() == "a brief answer\n"
        assert home.is_dir()
    finally:
        shutil.rmtree(work.parent)


def test_the_client_is_copied_into_the_home_and_its_source_is_not_readable(tmp_path):
    ready()
    client = tmp_path / "client"
    client.mkdir()
    (client / "lines.txt").write_text("the client's own data\n")
    done = sandboxed(SH, "-c", 'cat "$SANDBOX_CLIENT/lines.txt"', client=client)
    assert done.returncode == 0 and done.stdout == "the client's own data\n", sizes(done)
    _work, home = folders(done)
    copied = re.search(r"^sandbox\.sh: client (.+)$", done.stderr, re.MULTILINE)
    assert copied and Path(copied.group(1)).parent == home, sizes(done)
    source = sandboxed(SH, "-c", 'echo ran; cat "$0"', str(client / "lines.txt"), client=client)
    assert source.returncode != 0 and source.stdout == "ran\n", sizes(source)


@pytest.mark.parametrize(
    "source",
    [
        ROOT.parent,
        ROOT,
        ROOT / "docs",
        Path("/"),
        Path.home(),
        Path("/private/tmp"),
    ],
    ids=["holds-a-checkout", "a-checkout", "inside-a-checkout", "root", "home", "shared-temporary"],
)
def test_a_client_source_that_is_holds_or_sits_inside_a_denied_place_is_refused(source):
    ready()
    done = sandboxed(CAT, str(FILE), client=source)
    assert done.returncode == 2 and done.stdout == "", sizes(done)
    assert done.stderr.startswith("sandbox.sh: the client source"), sizes(done)


def test_a_file_the_caller_left_open_is_closed_before_the_command_starts():
    ready()
    fd = os.open(FILE, os.O_RDONLY)
    try:
        read = outside(CAT, f"/dev/fd/{fd}", pass_fds=(fd,))
        assert read.returncode == 0 and read.stdout, sizes(read)
        os.lseek(fd, 0, os.SEEK_SET)
        inside = sandboxed(SH, "-c", 'echo ran; cat "$0"', f"/dev/fd/{fd}", pass_fds=(fd,))
        assert inside.returncode != 0 and inside.stdout == "ran\n", sizes(inside)
    finally:
        os.close(fd)


def account_home() -> Path:
    """The account's home as the system's account records give it, whatever HOME says."""
    return Path(pwd.getpwuid(os.getuid()).pw_dir)


@contextmanager
def planted_in_the_account_home() -> Iterator[Path]:
    """A fresh, empty folder in the account's home, removed afterwards: it sits inside the home as ~/.claude
    does, and a run that wrongly accepts it as a client copies nothing of the account's own settings."""
    folder = Path(tempfile.mkdtemp(dir=account_home(), prefix=".sandbox-probe-"))
    try:
        yield folder
    finally:
        shutil.rmtree(folder)


def refused_as_a_client(source: Path, env: dict[str, str]) -> None:
    done = sandboxed("/usr/bin/true", client=source, env=env)
    assert done.returncode == 2 and done.stdout == "", (source, sizes(done))
    assert done.stderr.startswith("sandbox.sh: the client source"), (source, sizes(done))


def test_the_home_a_client_source_is_checked_against_is_the_accounts_whatever_home_says(tmp_path):
    ready()
    unset = {k: v for k, v in os.environ.items() if k != "HOME"}
    elsewhere = {**os.environ, "HOME": "/nonexistent"}
    linked_from = {**os.environ, "HOME": "/x"}
    link = tmp_path / "link"
    with planted_in_the_account_home() as planted:
        link.symlink_to(planted)
        refused_as_a_client(planted, elsewhere)
        refused_as_a_client(planted, unset)
        refused_as_a_client(link, linked_from)
    # the account's own settings, only once the planted folder is refused (a run that wrongly accepted them
    # would copy them all)
    settings = account_home() / ".claude"
    if settings.is_dir():
        link.unlink()
        link.symlink_to(settings)
        refused_as_a_client(settings, elsewhere)
        refused_as_a_client(settings, unset)
        refused_as_a_client(link, linked_from)


def listing(folder: Path) -> list[tuple[str, int]]:
    """Every path under `folder` with its size (-1 for a folder): compared, never shown by content."""
    return sorted(
        (str(p.relative_to(folder)), -1 if p.is_dir() else p.stat().st_size)
        for p in folder.rglob("*")
    )


def test_writes_outside_the_working_folder_and_the_home_are_refused(tmp_path):
    ready()
    copy = tmp_path / "repository"  # a copy, so that a failing run moves nothing of the checkout
    (copy / "docs").mkdir(parents=True)
    shutil.copy2(FILE, copy / FILE.name)
    shutil.copy2(FILE, copy / "docs" / FILE.name)
    before = listing(copy)
    settings = tmp_path / "home" / ".claude" / "projects"
    settings.mkdir(parents=True)
    planted = ROOT / "PLANTED"
    assert not planted.exists()
    try:
        for script, target in (
            ('echo ran; mv "$0" "$HOME/"', copy / FILE.name),
            ('echo ran; echo x > "$0/PLANTED"', copy),
            ('echo ran; echo x > "$0/PLANTED"', ROOT),
            ('echo ran; echo x > "$0/PLANTED"', settings),
        ):
            done = sandboxed(SH, "-c", script, str(target))
            assert done.returncode != 0 and done.stdout == "ran\n", (target, sizes(done))
        assert listing(copy) == before, len(listing(copy))
        assert listing(settings) == [], len(listing(settings))
        assert not planted.exists()
    finally:
        planted.unlink(missing_ok=True)
    # its own two folders and the null device stay writable
    done = sandboxed(SH, "-c", 'echo x > a && echo y > "$HOME/b" && echo z > /dev/null && echo ok')
    assert done.returncode == 0 and done.stdout == "ok\n", sizes(done)


def test_the_folders_are_made_in_the_shared_temporary_folder_never_where_tmpdir_points():
    ready()
    before = sorted(p.name for p in ROOT.iterdir())
    done = sandboxed("/usr/bin/true", env={**os.environ, "TMPDIR": str(ROOT)})
    assert done.returncode == 0, sizes(done)
    work, home = folders(done)
    assert work.parent == home.parent and work.parent.parent == SHARED, (work, home)
    assert re.fullmatch(r"sandbox\.[A-Za-z0-9]{6}", work.parent.name), work
    assert sorted(p.name for p in ROOT.iterdir()) == before
