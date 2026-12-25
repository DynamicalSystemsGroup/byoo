"""A test in one directory leaves no process-wide state for the tests of another, in one process (WP7-T1).

The sharded runs never put these tests in one process; the one-process check of the whole tree does. Each case
below runs the test that left state behind, then the tests that found it, in ONE separate pytest process (never
in this one), and asks that those pass:

- `tests/guide` starts a hosted service in this process (`hosted`), which puts in the bounded record factory
  (`lines.install`) and sends warnings through logging; only `tests/surface` restored them, so the surface's
  tests that count on the factory they began with failed in the same process;
- `tests/test_bounded_everywhere.py` and the surface's tests import `surface_producers` as the files are
  collected, which registers three more hostile values among the names; `tests/shown` then found them
  where it counts the values a driver is given.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KILL_VICTIM = "test_a_record_that_carries_true_as_its_exception_is_shown_with_the_full_detail"


def run_in_one_process(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "-p",
            "no:randomly",
            *args,
        ],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_a_test_that_starts_the_service_in_the_guide_leaves_the_record_factory_as_it_found_it():
    started = "tests/guide/test_guide_getting_started.py::test_the_remote_form_takes_the_commands_the_pages_use"
    victims = [
        "tests/surface/test_factory_isolation.py",
        "tests/surface/test_lines.py::test_installing_twice_puts_one_factory_in_not_two",
        "tests/surface/test_lines_kill.py::" + KILL_VICTIM,
    ]
    done = run_in_one_process(started, *victims)
    assert done.returncode == 0 and "4 passed" in done.stdout, done.stdout[-3000:]


def test_the_values_the_surface_registers_at_collection_do_not_reach_the_shown_registry_tests():
    done = run_in_one_process(
        "tests/test_bounded_everywhere.py",
        "tests/shown/test_shown_registry.py",
        "-k",
        "test_the_values_a_driver_is_given_follow_its_kind",
    )
    assert done.returncode == 0 and "1 passed" in done.stdout, done.stdout[-3000:]
