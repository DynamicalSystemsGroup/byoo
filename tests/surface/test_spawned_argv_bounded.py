"""The programs two tests spawn are never handed one argument past Linux's per-argument limit (WP8-CI1-T).

Linux refuses to start a program when one element of its argument list is over `MAX_ARG_STRLEN` (named, with
its source, in `tests/support/platform_limits.py`): `exec` fails with E2BIG and Python raises `OSError: [Errno 7] Argument list too long`. macOS
allows far more, so a test can pass there and fail on Linux. Every process spawned from this process is
recorded here (a recording `subprocess.Popen`), and no element of any argument list may pass the limit:

* `probes_kit.index_file`, the outsider's edit that adds a file through git's index alone, given a path of a
  million characters: the path still reaches the index byte for byte (and so do paths with a tab, a newline,
  an escape, quotes and backslashes, direction controls), so the test that uses it still shows a path made
  outside byoo of a million characters;
* the command-line test of an unknown long option (`test_outside_commands`), run whole: the option is still
  at least `OPTION_FLOOR_FACTOR` times `ERROR_LIMIT`, the most a usage error of the surface may print.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import test_outside_commands as outside
from byoo_surface.cli.main import ERROR_LIMIT
from probes_kit import _env, index_file

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))  # tests/ is not a package

from platform_limits import MAX_ARG_STRLEN

OPTION_FLOOR_FACTOR = 20
"""The fewest times `ERROR_LIMIT` the unknown long option must hold, so the test still shows it cut short."""

user = outside.user

PATHS = {
    "a million characters": "records/" + "d" * 10**6 + ".json",
    "a tab": "records/a\tb.json",
    "a newline": "records/a\nb.json",
    "an escape": "records/a\x1bb.json",
    "quotes and backslashes": 'records/"a\\b\\".json',
    "direction controls": "records/a\u202eb\u2066c.json",
}


@pytest.fixture
def spawned(monkeypatch):
    """The argument lists of every process started from this process while the test runs."""
    seen: list[list[str | bytes | os.PathLike]] = []

    class Recording(subprocess.Popen):
        def __init__(self, args, *rest, **settings):
            seen.append([args] if isinstance(args, (str, bytes, os.PathLike)) else list(args))
            super().__init__(args, *rest, **settings)

    monkeypatch.setattr(subprocess, "Popen", Recording)
    return seen


def _size(arg) -> int:
    """The bytes `exec` copies for one argument, its terminating zero included."""
    return len(os.fsencode(arg)) + 1


def longest(seen) -> int:
    return max((_size(a) for argv in seen for a in argv), default=0)


def _git(work, *args, data: bytes | None = None) -> bytes:
    done = subprocess.run(
        ["git", *args], input=data, cwd=work, env=_env(work.parent), capture_output=True, check=True
    )
    return done.stdout


@pytest.mark.parametrize("label", list(PATHS))
def test_the_outsiders_index_edit_hands_git_no_argument_past_the_limit(tmp_path, spawned, label):
    work = tmp_path / "outsider"
    work.mkdir()
    _git(work, "init", "-q")
    path = PATHS[label]
    index_file(path, "{}")(work)
    assert spawned, "index_file started no program"
    assert longest(spawned) <= MAX_ARG_STRLEN, (label, longest(spawned))
    oid = _git(work, "hash-object", "--stdin", data=b"{}").decode().strip()
    assert _git(work, "ls-files", "-s", "-z") == f"100644 {oid} 0\t{path}\0".encode(), label


def test_the_unknown_long_option_hands_the_command_no_argument_past_the_limit(user, spawned):
    outside.test_a_long_option_the_command_does_not_have_is_shown_bounded(user)
    longest_option = max(
        (_size(a) for argv in spawned for a in argv if str(a).startswith("--w")), default=0
    )
    assert longest_option >= OPTION_FLOOR_FACTOR * ERROR_LIMIT, longest_option
    assert longest(spawned) <= MAX_ARG_STRLEN, longest(spawned)
