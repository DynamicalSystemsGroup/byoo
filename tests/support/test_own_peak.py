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


def test_the_reading_here_is_a_plausible_peak_and_rises_with_memory_held():
    before = own_peak_bytes()
    assert isinstance(before, int)
    assert 1 * MB < before < 2048 * MB, before
    held = b"\x01" * (80 * MB)  # touched, so that it is resident
    after = own_peak_bytes()
    assert after >= before + 60 * MB, (before, after)
    assert len(held) == 80 * MB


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
