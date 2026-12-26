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
system's shared temporary folder, never where TMPDIR points. The network is not limited. A signal to the
sandbox (an interrupt to its process group, a termination or a hang-up) stops every process the command
started and removes the folders it made, and the sandbox exits with 128 and the signal's number. A shared
folder the caller names (`--share FOLDER`, an existing empty folder) is read and written by the command beside
its own two, and opens nothing else: a repository read is still refused, and so is a read of the folder's
neighbours. A shared folder that is not empty, or that is, holds or sits inside a denied place (a home may
hold it, but it is never a home itself), is refused.

What a run reads never enters the test's output: each run writes its standard output and error to files in
the test's own folder (tmp_path), and the test holds only a run's exit status and those files' paths. A check
of what a file holds gives a yes or a no, and every assertion message shows exit statuses and sizes only.
"""

from __future__ import annotations

import itertools
import os
import pwd
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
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


OUTPUTS: list[Path] = []
"""The folder the current test's runs write their outputs to: its tmp_path (set for each test below)."""
COUNT = itertools.count()


@pytest.fixture(autouse=True)
def outputs_in_the_tests_own_folder(tmp_path):
    OUTPUTS[:] = [tmp_path]
    yield
    OUTPUTS.clear()


@dataclass(frozen=True, repr=False)
class Run:
    """A finished run: its exit status and the files holding its standard output and error. It shows of
    itself only its status and the files' sizes, never what they hold."""

    returncode: int
    out: Path
    err: Path

    def __repr__(self) -> str:
        return f"Run{sizes(self)}"


def sizes(done: Run) -> tuple[int, int, int]:
    """What an assertion may show of a run: its exit status and the sizes of its outputs."""
    return done.returncode, done.out.stat().st_size, done.err.stat().st_size


def outputs() -> tuple[Path, Path]:
    n = next(COUNT)
    return OUTPUTS[0] / f"run-{n}.out", OUTPUTS[0] / f"run-{n}.err"


def run(command: list[str], env=None, pass_fds=(), timeout=60) -> Run:
    """Run `command`, its outputs copied from pipes into the files as they come: the test never holds them.
    (A pipe, not the file itself, is the command's output: inside the sandbox some tools, cat among them,
    cannot write to a file they were given open.)"""
    out, err = outputs()
    with out.open("wb") as o, err.open("wb") as e:
        process = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=pass_fds
        )
        copies = [
            threading.Thread(target=shutil.copyfileobj, args=(process.stdout, o)),
            threading.Thread(target=shutil.copyfileobj, args=(process.stderr, e)),
        ]
        for copy in copies:
            copy.start()
        try:
            returncode = process.wait(timeout=timeout)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            for copy in copies:
                copy.join()
            process.stdout.close()
            process.stderr.close()
    return Run(returncode, out, err)


def holds(file: Path, text: str) -> bool:
    """Whether `file` holds exactly `text`: a yes or a no, never what it holds."""
    return file.read_bytes() == text.encode()


def same(file: Path, other: Path) -> bool:
    """Whether two files hold the same bytes: a yes or a no, never what they hold."""
    return file.read_bytes() == other.read_bytes()


def lists(file: Path, name: str) -> bool:
    """Whether `name` is one of the lines in `file`: a yes or a no, never what it holds."""
    return name in file.read_text().splitlines()


def sandbox_lines(err: Path) -> list[str]:
    """The sandbox's own first lines of error output, before anything of the command's."""
    lines = []
    with err.open() as f:
        for line in f:
            if not line.startswith("sandbox.sh: ") or len(lines) == 3:
                break
            lines.append(line.rstrip("\n"))
    return lines


def refused_with_its_message(done: Run) -> bool:
    """Whether the run's error output starts with the sandbox's refusal of a client source."""
    first = sandbox_lines(done.err)[:1]
    return bool(first) and first[0].startswith("sandbox.sh: the client source")


def sandboxed(
    *command: str,
    client: Path | None = None,
    keep: bool = False,
    env=None,
    pass_fds=(),
    shares: tuple[Path, ...] = (),
) -> Run:
    given = [] if client is None else ["--client", str(client)]
    given += ["--keep"] if keep else []
    for share in shares:
        given += ["--share", str(share)]
    return run(["bash", str(SANDBOX), *given, "--", *command], env=env, pass_fds=pass_fds)


def named(err: Path) -> dict[str, Path]:
    """The folders the sandbox named before the command started: working folder, home and client."""
    found = {}
    for line in sandbox_lines(err):
        for key in ("working folder", "home", "client"):
            if line.startswith(f"sandbox.sh: {key} "):
                found[key] = Path(line[len(f"sandbox.sh: {key} ") :])
    return found


def folders(done: Run) -> tuple[Path, Path]:
    """The working folder and the home the sandbox named before the command started."""
    found = named(done.err)
    assert "working folder" in found and "home" in found, sizes(done)
    return found["working folder"], found["home"]


def outside(*command: str, pass_fds=()) -> Run:
    return run(list(command), pass_fds=pass_fds)


def checkouts() -> list[Path]:
    """Every checkout of this repository, as git lists them (the main one and each worktree)."""
    done = outside("git", "-C", str(ROOT), "worktree", "list", "--porcelain")
    found = [
        Path(line[len("worktree ") :])
        for line in done.out.read_text().splitlines()
        if line.startswith("worktree ")
    ]
    return found or [ROOT]


def ready() -> None:
    assert SANDBOX.is_file(), f"{SANDBOX.relative_to(ROOT)} is missing"
    check = outside("bash", str(SANDBOX), "--check")
    assert check.returncode == 0, sizes(check)  # a mechanism is on this machine (pytestmark)


def mechanism() -> str:
    """The mechanism the sandbox uses on this machine, as its `--check` names it (sandbox-exec or bwrap)."""
    check = outside("bash", str(SANDBOX), "--check")
    first = check.out.read_text().splitlines()[:1]
    assert check.returncode == 0 and first and first[0].startswith("mechanism: "), sizes(check)
    name = first[0][len("mechanism: ") :]
    assert name in MECHANISMS, name
    return name


# With bwrap, /tmp is a fresh tmpfs of bwrap's own, and pytest's tmp_path sits under /tmp on Linux. Binding a
# shared folder at its path makes the folders above it in that tmpfs, empty but for the mount point, so inside
# the sandbox tmp_path is bwrap's own folder, never the caller's, and gone with the run: it may be listed and
# written there, and nothing of the caller's is read or written. Where tmp_path is not under /tmp, the folders
# above the share are made in bwrap's root tmpfs instead, as much its own. sandbox-exec's profile refuses both.


def refused_inside_and_read_outside(folder: Path, file: Path, env=None) -> None:
    """`folder` is listed and `file` (under it) read outside the sandbox, and both are refused inside it."""
    name = file.relative_to(folder).parts[0]
    listed = outside(LS, str(folder))
    assert listed.returncode == 0 and lists(listed.out, name), (folder, sizes(listed))
    read = outside(CAT, str(file))
    assert read.returncode == 0 and read.out.stat().st_size, (file, sizes(read))
    # each run says it ran inside the sandbox before it tries, so a run that never started proves nothing
    listed = sandboxed(SH, "-c", 'echo ran; ls "$0"', str(folder), env=env)
    shown = lists(listed.out, name)
    assert listed.returncode != 0 and holds(listed.out, "ran\n"), (folder, sizes(listed), shown)
    read = sandboxed(SH, "-c", 'echo ran; cat "$0"', str(file), env=env)
    assert read.returncode != 0 and holds(read.out, "ran\n"), (file, sizes(read))


def test_the_caller_can_no_longer_pass_a_working_folder(tmp_path):
    ready()
    (tmp_path / "note.txt").write_text("the caller's note\n")
    old = outside("bash", str(SANDBOX), str(tmp_path), CAT, "note.txt")
    assert old.returncode == 2 and old.out.stat().st_size == 0, sizes(old)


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
        assert done.returncode == 2 and refused_with_its_message(done), (source, sizes(done))


def test_the_working_folder_and_the_home_are_fresh_empty_and_thrown_away():
    ready()
    script = 'pwd -P; printf "%s\\n" "$HOME"; ls -A .; ls -A "$HOME"; echo end'
    done = sandboxed(SH, "-c", script)
    assert done.returncode == 0, sizes(done)
    work, home = folders(done)
    assert holds(done.out, f"{work}\n{home}\nend\n"), sizes(done)  # both empty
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
        assert holds(work / "answer.txt", "a brief answer\n")
        assert home.is_dir()
    finally:
        shutil.rmtree(work.parent)


def test_the_client_is_copied_into_the_home_and_its_source_is_not_readable(tmp_path):
    ready()
    client = tmp_path / "client"
    client.mkdir()
    # data of its own, made fresh for each run: no line of the test's source holds it
    (client / "lines.txt").write_text(f"the client's own data {os.urandom(8).hex()}\n")
    done = sandboxed(SH, "-c", 'cat "$SANDBOX_CLIENT/lines.txt"', client=client)
    assert done.returncode == 0 and same(done.out, client / "lines.txt"), sizes(done)
    _work, home = folders(done)
    copied = named(done.err).get("client")
    assert copied and copied.parent == home, sizes(done)
    source = sandboxed(SH, "-c", 'echo ran; cat "$0"', str(client / "lines.txt"), client=client)
    assert source.returncode != 0 and holds(source.out, "ran\n"), sizes(source)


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
    assert done.returncode == 2 and done.out.stat().st_size == 0, sizes(done)
    assert refused_with_its_message(done), sizes(done)


def test_a_file_the_caller_left_open_is_closed_before_the_command_starts():
    ready()
    fd = os.open(FILE, os.O_RDONLY)
    try:
        read = outside(CAT, f"/dev/fd/{fd}", pass_fds=(fd,))
        assert read.returncode == 0 and read.out.stat().st_size, sizes(read)
        os.lseek(fd, 0, os.SEEK_SET)
        inside = sandboxed(SH, "-c", 'echo ran; cat "$0"', f"/dev/fd/{fd}", pass_fds=(fd,))
        assert inside.returncode != 0 and holds(inside.out, "ran\n"), sizes(inside)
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
    assert done.returncode == 2 and done.out.stat().st_size == 0, (source, sizes(done))
    assert refused_with_its_message(done), (source, sizes(done))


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
            assert done.returncode != 0 and holds(done.out, "ran\n"), (target, sizes(done))
        assert listing(copy) == before, len(listing(copy))
        assert listing(settings) == [], len(listing(settings))
        assert not planted.exists()
    finally:
        planted.unlink(missing_ok=True)
    # its own two folders and the null device stay writable
    done = sandboxed(SH, "-c", 'echo x > a && echo y > "$HOME/b" && echo z > /dev/null && echo ok')
    assert done.returncode == 0 and holds(done.out, "ok\n"), sizes(done)


def test_the_folders_are_made_in_the_shared_temporary_folder_never_where_tmpdir_points():
    ready()
    before = sorted(p.name for p in ROOT.iterdir())
    done = sandboxed("/usr/bin/true", env={**os.environ, "TMPDIR": str(ROOT)})
    assert done.returncode == 0, sizes(done)
    work, home = folders(done)
    assert work.parent == home.parent and work.parent.parent == SHARED, (work, home)
    assert re.fullmatch(r"sandbox\.[A-Za-z0-9]{6}", work.parent.name), work
    assert sorted(p.name for p in ROOT.iterdir()) == before


def until(condition: Callable[[], bool], seconds: float = 30) -> bool:
    end = time.monotonic() + seconds
    while not condition():
        if time.monotonic() > end:
            return False
        time.sleep(0.05)
    return True


def descendants(pid: int) -> list[int]:
    """Every process below `pid`, from the system's process table, read outside the sandbox."""
    table = outside("ps", "-A", "-o", "pid=,ppid=")
    below: dict[int, list[int]] = {}
    for line in table.out.read_text().splitlines():
        child, parent = (int(n) for n in line.split())
        below.setdefault(parent, []).append(child)
    found, todo = [], [pid]
    while todo:
        for child in below.get(todo.pop(), []):
            found.append(child)
            todo.append(child)
    return found


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


READ_ONLY = "mkdir d && touch d/f && chmod 555 d && echo ready; sleep 300"
"""A command that leaves a folder it cannot write in behind (as Go's module cache does)."""


def throw_away(made: Path) -> None:
    """Remove a folder the sandbox left, read-only folders in it included, while it has mktemp's name."""
    if made.exists() and re.fullmatch(r"sandbox\.\w{6}", made.name):
        for folder in [made, *(p for p in made.rglob("*") if p.is_dir() and not p.is_symlink())]:
            folder.chmod(0o700)
        shutil.rmtree(made)


@pytest.mark.parametrize(
    ("sig", "to_the_group", "command", "interrupt_at_entry"),
    [
        (signal.SIGINT, True, "sleep 300 & echo ready; wait", signal.SIG_DFL),
        (signal.SIGTERM, False, "sleep 300 & echo ready; wait", signal.SIG_DFL),
        (signal.SIGHUP, False, "sleep 300 & echo ready; wait", signal.SIG_DFL),
        (signal.SIGTERM, False, READ_ONLY, signal.SIG_DFL),
        (signal.SIGTERM, False, "sleep 300 & echo ready; wait", signal.SIG_IGN),
    ],
    ids=[
        "interrupt-to-the-group",
        "termination-to-the-script",
        "hang-up-to-the-script",
        "termination-with-a-read-only-folder-left",
        "termination-with-the-interrupt-ignored-at-entry",
    ],
)
def test_a_signal_stops_every_process_of_the_command_and_removes_the_made_folder(
    sig, to_the_group, command, interrupt_at_entry
):
    # The script starts with the interrupt as given here, whatever this run's own is: at its
    # default, as a terminal gives it, or ignored, as a shell gives a command it starts in the
    # background. A shell cannot trap a signal ignored when it starts, so that interrupt stays
    # ignored; a termination still stops the run.
    ready()
    out, err = outputs()
    seen: list[int] = []
    made = None
    with out.open("wb") as o, err.open("wb") as e:
        script = subprocess.Popen(
            ["bash", str(SANDBOX), "--", SH, "-c", command],
            stdout=o,
            stderr=e,
            start_new_session=True,  # its own process group, which an interrupt is sent to
            # no thread of this test runs while it starts, so the hook is safe
            preexec_fn=lambda: signal.signal(signal.SIGINT, interrupt_at_entry),  # noqa: PLW1509
        )
    try:
        started = until(lambda: out.stat().st_size == len("ready\n"))
        assert started, (script.poll(), out.stat().st_size, err.stat().st_size)
        work, home = named(err)["working folder"], named(err)["home"]
        made = work.parent
        assert home.parent == made and made.is_dir(), made
        seen = descendants(script.pid)
        assert len(seen) >= 2, len(seen)  # the command and the process it started
        if to_the_group:
            os.killpg(script.pid, sig)
        else:
            script.send_signal(sig)
        status = script.wait(timeout=30)
        left = [pid for pid in seen if not until(lambda pid=pid: not alive(pid), 5)]
        assert (status, left, made.exists()) == (128 + sig, [], False), made
    finally:
        for pid in [*seen, script.pid]:
            if alive(pid):
                os.kill(pid, signal.SIGKILL)
        script.wait(timeout=30)
        if made is not None:
            throw_away(made)


def test_a_read_only_folder_the_command_leaves_is_removed_and_its_status_kept():
    ready()
    done = sandboxed(SH, "-c", READ_ONLY.replace("; sleep 300", ""))
    work, _home = folders(done)
    try:
        assert (done.returncode, work.parent.exists()) == (0, False), (sizes(done), work.parent)
    finally:
        throw_away(work.parent)


SHIM, SELECTED = Path("/usr/bin/python3"), Path("/var/db/xcode_select_link")
TOOLS = Path("/Library/Developer/CommandLineTools")


@pytest.mark.skipif(
    sys.platform != "darwin"
    or not SHIM.exists()
    or not SELECTED.is_symlink()
    or SELECTED.resolve() != TOOLS,
    reason="no macOS python3 shim choosing the command-line tools on this machine",
)
def test_the_systems_python3_shim_starts_in_the_sandbox():
    ready()
    done = sandboxed(str(SHIM), "-c", "pass")
    assert done.returncode == 0, sizes(done)


@pytest.mark.skipif(sys.platform != "darwin", reason="no /Library on this system (macOS only)")
def test_the_command_line_tools_open_nothing_else_of_library():
    ready()
    other = Path("/Library/Preferences")
    listed = outside(LS, str(other))
    assert listed.returncode == 0 and listed.out.stat().st_size, sizes(listed)
    listed = sandboxed(SH, "-c", 'echo ran; ls "$0"', str(other))
    assert listed.returncode != 0 and holds(listed.out, "ran\n"), sizes(listed)


@pytest.mark.skipif(sys.platform != "darwin", reason="the sandbox-exec profile (macOS only)")
@pytest.mark.parametrize(
    ("script", "expected"),
    [
        ('cd "$PWD" && pwd', "work"),
        ('cd "$HOME" && pwd', "home"),
        ('mkdir -p "$HOME/a/b" && cd "$HOME/a/b" && echo made', None),
    ],
    ids=["cd-into-the-working-folder", "cd-into-the-home", "mkdir-p-in-the-home"],
)
def test_the_system_shell_resolves_the_sandboxs_own_folders(script, expected):
    # /bin/sh's cd and mkdir -p look at every folder on the way down (their metadata only): a run whose
    # agent works in a plain shell fails on the sandbox, not on what it was given, unless they can.
    ready()
    done = sandboxed(SH, "-c", script)
    assert done.returncode == 0, sizes(done)
    work, home = folders(done)
    shown = {"work": f"{work}\n", "home": f"{home}\n", None: "made\n"}[expected]
    assert holds(done.out, shown), sizes(done)


@pytest.mark.skipif(sys.platform != "darwin", reason="the sandbox-exec profile (macOS only)")
def test_the_folders_on_the_way_to_the_sandboxs_own_are_not_listed():
    # what lets a shell resolve its folders (the metadata of each folder on the way) lists none of them
    ready()
    for folder in (SHARED, None):
        target = str(folder) if folder else '$(dirname "$PWD")'
        listed = sandboxed(SH, "-c", f'echo ran; ls "{target}"')
        assert listed.returncode != 0 and holds(listed.out, "ran\n"), (folder, sizes(listed))
    refused_inside_and_read_outside(FILE.parent, FILE)


def test_a_shared_folder_is_read_and_written_and_opens_nothing_else(tmp_path):
    ready()
    shared, neighbour = tmp_path / "shared", tmp_path / "neighbour.txt"
    shared.mkdir()
    neighbour.write_text("a neighbour of the shared folder\n")
    done = sandboxed(
        SH, "-c", 'echo made > "$0/entry"; cat "$0/entry"', str(shared), shares=(shared,)
    )
    assert done.returncode == 0 and holds(done.out, "made\n"), sizes(done)
    assert holds(shared / "entry", "made\n")  # on the caller's side, as the command left it
    (shared / "entry").unlink()  # a shared folder is given empty
    read = sandboxed(SH, "-c", 'echo ran; cat "$0"', str(FILE), shares=(shared,))
    assert read.returncode != 0 and holds(read.out, "ran\n"), sizes(read)
    read = sandboxed(SH, "-c", 'echo ran; cat "$0"', str(neighbour), shares=(shared,))
    assert read.returncode != 0 and holds(read.out, "ran\n"), sizes(read)
    listed = sandboxed(SH, "-c", 'echo ran; ls "$0"', str(tmp_path), shares=(shared,))
    kind = mechanism()
    if kind == "sandbox-exec":
        assert listed.returncode != 0 and holds(listed.out, "ran\n"), sizes(listed)
    elif kind == "bwrap":
        # bwrap's own folder may be listed (above): it names nothing of the caller's
        lines = listed.out.read_text().splitlines()
        alone = lines[:1] == ["ran"] and set(lines[1:]) <= {shared.name}
        assert alone and not lists(listed.out, neighbour.name), sizes(listed)
    else:
        pytest.fail(f"no expectation for the mechanism {kind!r}")


def a_home_of_the_tests_own(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    (home / ".claude" / "projects").mkdir(parents=True)
    (home / "runs" / "maker").mkdir(parents=True)
    return home


@pytest.mark.parametrize(
    "share",
    ["home/.claude/projects", "home", "home/runs", "missing", "/"],
    ids=["inside-the-agent-settings", "a-home", "not-empty", "missing", "root"],
)
def test_a_shared_folder_that_is_not_empty_or_is_or_sits_in_a_denied_place_is_refused(
    tmp_path, share
):
    ready()
    home = a_home_of_the_tests_own(tmp_path)
    if share == "home":
        shutil.rmtree(home / ".claude")
        shutil.rmtree(home / "runs")  # empty: refused as a home, not for what it holds
    done = sandboxed(
        CAT, str(FILE), env={**os.environ, "HOME": str(home)}, shares=(tmp_path / share,)
    )
    assert done.returncode == 2 and done.out.stat().st_size == 0, sizes(done)
    first = sandbox_lines(done.err)[:1]
    assert first and first[0].startswith("sandbox.sh: the shared folder"), sizes(done)


def test_an_empty_shared_folder_inside_a_home_is_given(tmp_path):
    ready()
    home = a_home_of_the_tests_own(tmp_path)
    maker = home / "runs" / "maker"
    env = {**os.environ, "HOME": str(home)}
    done = sandboxed(SH, "-c", 'echo made > "$0/entry"', str(maker), env=env, shares=(maker,))
    assert done.returncode == 0 and holds(maker / "entry", "made\n"), sizes(done)


def test_a_write_outside_the_shared_folder_is_refused(tmp_path):
    ready()
    shared = tmp_path / "shared"
    shared.mkdir()
    (tmp_path / "sibling").mkdir()
    (tmp_path / "shared2").mkdir()  # a neighbour whose name begins with the shared folder's
    targets = [
        tmp_path / "escaped",  # the parent, by its own path
        shared / ".." / "escaped-up",  # the parent, through the shared folder
        shared / ".." / "sibling" / "escaped",  # a sibling, through the shared folder
        tmp_path / "shared2" / "escaped",
    ]
    kind = mechanism()
    for target in targets:
        done = sandboxed(
            SH, "-c", 'echo ran; echo escaped > "$1"', str(shared), str(target), shares=(shared,)
        )
        if kind == "sandbox-exec":
            assert done.returncode != 0 and holds(done.out, "ran\n"), (target, sizes(done))
        elif kind == "bwrap":
            # a write above the shared folder may be made, into bwrap's own /tmp (above)
            assert holds(done.out, "ran\n"), (target, sizes(done))
        else:
            pytest.fail(f"no expectation for the mechanism {kind!r}")
        assert not target.exists(), target
    assert listing(shared) == [], listing(shared)
    assert not any(p.name.startswith("escaped") for p in tmp_path.rglob("*"))
    if kind == "bwrap" and tmp_path.resolve().is_relative_to(SHARED):
        # the write is made, and lands where the command sees it and the caller never does; the folder it
        # lands in is bwrap's own: none of the caller's entries beside the share is listed there
        script = 'echo escaped > "$1" && ls "$0/.."'
        done = sandboxed(SH, "-c", script, str(shared), str(targets[0]), shares=(shared,))
        assert done.returncode == 0 and lists(done.out, targets[0].name), sizes(done)
        assert not lists(done.out, "sibling") and not lists(done.out, "shared2"), sizes(done)
        assert set(done.out.read_text().splitlines()) == {shared.name, "escaped"}, sizes(done)
        assert not targets[0].exists(), targets[0]
