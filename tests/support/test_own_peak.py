"""The one reading of a process's own peak memory, used by every memory watcher (`own_peak.py`).

On Linux `ru_maxrss` is kept across `execve`, so a child of a large parent read over a gigabyte at once and was
stopped by its own watcher (the CI of 22 Dec: about 450 tests "grew past 1 GB"). `VmHWM` of the status file is
the process's own peak. The Linux branch is tested here by injection (the text of a status file), so it runs on
a machine that is not Linux; the test of a real child by exec runs on Linux only.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from own_peak import own_peak_bytes, parse_vmhwm
from support import budgets

HERE = Path(__file__).resolve().parent
TESTS = HERE.parent
MB = 1 << 20

STATUS = """Name:\tpython
Umask:\t0022
State:\tR (running)
VmPeak:\t  900000 kB
VmSize:\t  800000 kB
VmHWM:\t   12345 kB
VmRSS:\t    9000 kB
RssAnon:\t    7000 kB
Threads:\t1
"""
WITHOUT = STATUS.replace("VmHWM:\t   12345 kB\n", "")


def test_the_vmhwm_line_is_read_in_kilobytes_as_bytes():
    assert parse_vmhwm(STATUS) == 12345 * 1024


def test_another_vm_line_is_not_taken_for_it():
    assert parse_vmhwm("VmRSS:\t 5 kB\nVmHWMX:\t 7 kB\nXVmHWM:\t 9 kB\n") is None


def test_a_status_text_with_no_vmhwm_gives_none():
    assert parse_vmhwm(WITHOUT) is None
    assert parse_vmhwm("") is None


@pytest.mark.parametrize("line", ["VmHWM:\t1 kB\n", "VmHWM:   1 kB", "VmHWM:\t\t  1 kB   \n"])
def test_the_spacing_of_the_line_does_not_matter(line):
    assert parse_vmhwm("Name:\tx\n" + line) == 1024


def test_on_linux_the_peak_is_the_vmhwm_not_the_maxrss():
    got = own_peak_bytes(platform="linux", status_text=STATUS, maxrss=999_999)
    assert got == 12345 * 1024


def test_on_linux_without_a_vmhwm_the_maxrss_is_kilobytes():
    got = own_peak_bytes(platform="linux", status_text=WITHOUT, maxrss=5000)
    assert got == 5000 * 1024


def test_on_macos_the_maxrss_is_bytes_and_the_status_text_is_not_looked_at():
    assert own_peak_bytes(platform="darwin", status_text=STATUS, maxrss=7_000_000) == 7_000_000


def test_on_another_unix_the_maxrss_is_kilobytes():
    assert own_peak_bytes(platform="freebsd14", maxrss=3000) == 3000 * 1024


# Read in a fresh child, not in the process that runs the tests: a high-water mark already raised by earlier
# tests would not rise with 80 MB more.
RISE = """
import sys
sys.path.insert(0, sys.argv[1])
from own_peak import own_peak_bytes
before = own_peak_bytes()
held = b"\\x01" * (80 << 20)  # touched, so that it is resident
after = own_peak_bytes()
print(type(before).__name__, type(after).__name__, before, after, len(held))
"""


def test_the_reading_here_is_a_plausible_peak_and_rises_with_memory_held():
    done = subprocess.run(
        [sys.executable, "-c", RISE, str(HERE)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-400:]
    kind_before, kind_after, before, after, held = done.stdout.split()[-5:]
    assert (kind_before, kind_after) == ("int", "int")
    before, after = int(before), int(after)
    assert 1 * MB < before < budgets.held_under(200 * MB), before
    assert after >= before + 60 * MB, (before, after)
    assert after < 2048 * MB, after
    assert int(held) == 80 * MB


# The check above runs in whatever process runs the tests. In CI that is one pytest process for the whole tree,
# whose high-water mark is already past a gigabyte; a new allocation smaller than the memory freed before it
# does not raise a high-water mark. This child raises its own mark first (300 MB mapped and touched, then
# unmapped, so the pages go back) and runs the check there: it must hold in a process whose peak is already high.
HIGH = """
import mmap
import os
import sys
sys.path.insert(0, sys.argv[1])
sys.path.append(os.path.dirname(sys.argv[1]))  # tests/, for `support`
big = mmap.mmap(-1, 300 << 20)
for _ in range(300):
    big.write(b"\\x01" * (1 << 20))
big.close()
import test_own_peak
try:
    test_own_peak.test_the_reading_here_is_a_plausible_peak_and_rises_with_memory_held()
except AssertionError as error:
    print("FAILED", repr(error))
else:
    print("PASSED")
"""


def test_the_plausible_peak_check_holds_in_a_process_whose_peak_is_already_high():
    done = subprocess.run(
        [sys.executable, "-c", HIGH, str(HERE)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-400:]
    assert done.stdout.split()[-1:] == ["PASSED"], done.stdout[-400:]


CHILD = """
import sys
sys.path.insert(0, sys.argv[1])
from own_peak import own_peak_bytes
print(own_peak_bytes())
"""


@pytest.mark.skipif(
    not sys.platform.startswith("linux"), reason="the peak kept across exec is Linux's"
)
def test_a_child_started_by_exec_reads_its_own_peak_not_its_parents():
    held = b"\x01" * (300 * MB)  # the parent's peak is now over 300 MB
    assert own_peak_bytes() >= 300 * MB
    done = subprocess.run(
        [sys.executable, "-c", CHILD, str(HERE)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-400:]
    child = int(done.stdout.split()[-1])
    assert child < 100 * MB, (
        f"the child read {child / MB:.0f} MB; {len(held) // MB} MB is the parent's"
    )


# ---- every watcher of the surface group reads it ------------------------------------------------------------

WATCHERS = (
    "surface/surface_child.py",
    "surface/surface_hosted.py",
    "surface/test_exact_kinds.py",
    "surface/test_codec_presize.py",
    "surface/test_codec_front_floor.py",
    "surface/test_codec_front_floor_bounds.py",
    "surface/test_codec_turtle_presize.py",
    "surface/test_git_timeout_hardening.py",
    "test_bounded_everywhere.py",
)


def test_no_file_of_the_surface_group_reads_ru_maxrss_or_rusage_itself():
    paths = [*sorted((TESTS / "surface").glob("*.py")), TESTS / "test_bounded_everywhere.py"]
    found = [
        f"{path.name}:{number}"
        for path in paths
        for number, line in enumerate(path.read_text().splitlines(), 1)
        if "ru_maxrss" in line or "RUSAGE" in line
    ]
    assert not found, found


@pytest.mark.parametrize("name", WATCHERS)
def test_each_watcher_of_the_group_reads_the_shared_helper(name):
    assert "own_peak" in (TESTS / name).read_text(), name
