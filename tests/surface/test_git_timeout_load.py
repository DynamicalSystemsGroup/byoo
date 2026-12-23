"""The load races left in the tests of the git limit, made certain.

The tests of the git limit run every git command of a read or a landing under a short limit (0.5 s, or 1.5 s
where the stand-in sets a trap first) and several assert on how long a whole landing took. On a loaded machine
an ordinary command is late (the stand-in shell starts slowly, the real git is not scheduled), so a test that
assumed "each command ends within the limit, the whole call within a fixed budget" fails on a machine that
is merely busy. Here a stand-in is made late by a controlled amount and the very tests of the three files are
run against it; each failure below is one load assumption, named:

- one ordinary command late by more than the limit: the store refuses that command, not the hung one;
- every ordinary command late by a little less than the limit: the sum passes the budget on the whole call;
- the stand-in late to write its pids or to set its trap by more than the limit of the hardening tests.

Each passes only when the test's time budgets are ones a late (but not hung) command still beats.
"""

from __future__ import annotations

import inspect
import stat
from pathlib import Path

import pytest
import test_git_timeout as limit_tests
import test_git_timeout_hardening as hardening
from byoo_surface.layer.refusals import Stop
from byoo_surface.stores import git as gitstore

ONCE = 0.7
"""One command late by this many seconds: longer than the limit of the short tests (0.5 s)."""
EACH = 0.2
"""Every command late by this many seconds: under the limit, but a landing makes about a dozen."""
STAND_IN = 2.0
"""The stand-in's own steps late by this many seconds: longer than the limit of the hardening tests (1.5 s)."""


@pytest.fixture
def real() -> str:
    return gitstore.program()


def _late(script: Path, seconds: float, once: bool) -> None:
    """Put a delay first in a stand-in `git` (a shell script): on the first run only, or on every run."""
    head, body = script.read_text().split("\n", 1)
    gate = script.parent / "late.once"
    delay = (
        f"if mkdir '{gate}' 2>/dev/null; then sleep {seconds}; fi" if once else f"sleep {seconds}"
    )
    script.write_text(f"{head}\n{delay}\n{body}")


def _fail_as_load(call, why: str):
    try:
        call()
    except (AssertionError, FileNotFoundError, Stop) as failed:
        pytest.fail(f"load race: {why}: {type(failed).__name__} {str(failed)[:300]}")


def _slow_real(tmp_path: Path, real: str, seconds: float) -> None:
    """The real git behind a script that is late once (for a test that has no stand-in of its own)."""
    script = tmp_path / "slow" / "git"
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text(f'#!/bin/sh\nexec "{real}" "$@"\n')
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    _late(script, seconds, once=True)
    gitstore._PROGRAM[:] = [str(script)]


LANDING = "test_a_landing_whose_git_command_hangs_is_refused_and_leaves_the_repository_as_it_was"


@pytest.mark.parametrize("once", [True, False], ids=["one-command-late", "every-command-late"])
def test_a_landing_with_a_late_ordinary_command_still_refuses_the_hung_one_within_its_budget(
    tmp_path, monkeypatch, real, once
):
    """A stand-in git that is late on its first command (0.7 s, over the limit) or on each (0.2 s, a dozen
    commands: over the budget of the whole landing, `HANG - 0.2`)."""
    hang = limit_tests._hang

    def late(monkeypatch, tmp_path, real, *patterns):
        fake = hang(monkeypatch, tmp_path, real, *patterns)
        _late(fake.script, ONCE if once else EACH, once)
        return fake

    monkeypatch.setattr(limit_tests, "_hang", late)
    _fail_as_load(
        lambda: getattr(limit_tests, LANDING)(tmp_path, monkeypatch, real, "mktree", "mktree"),
        "an ordinary command was late" if once else "every command was a little late",
    )


@pytest.mark.parametrize(
    "module,name",
    [
        (limit_tests, "test_a_git_stopped_while_it_holds_the_ref_locks_leaves_none"),
        (hardening, "test_a_move_stopped_after_git_moved_the_ref_says_the_landing_is_made"),
    ],
    ids=["ref-locks-held", "move-stopped-after-the-ref-moved"],
)
def test_a_landing_whose_real_git_is_late_once_still_ends_in_the_refusal_of_the_hook(
    tmp_path, monkeypatch, real, module, name
):
    """These two use a hook of the real git: the first command of the landing (late by 0.7 s) is refused in
    place of the hook's `update-ref`."""
    made = module._made

    def late(tmp_path, **settings):
        out = made(tmp_path, **settings)
        _slow_real(tmp_path, real, ONCE)
        return out

    monkeypatch.setattr(module, "_made", late)
    monkeypatch.setattr(gitstore, "_PROGRAM", [real])
    test = getattr(module, name)
    fixtures = {"tmp_path": tmp_path, "monkeypatch": monkeypatch}
    given = {k: v for k, v in fixtures.items() if k in inspect.signature(test).parameters}
    _fail_as_load(lambda: test(**given), "the first command of the landing was late")


@pytest.mark.parametrize(
    "name,what",
    [
        (
            "test_the_children_a_hung_git_forked_are_stopped_with_it_one_that_ignores_the_request_too",
            "wrote its pids",
        ),
        ("test_a_git_that_ignores_the_request_to_end_is_killed_after_the_grace", "set its trap"),
    ],
    ids=["pids", "trap"],
)
def test_a_stand_in_late_by_more_than_the_hardening_limit_is_still_beaten_by_it(
    tmp_path, monkeypatch, real, name, what
):
    stand = hardening._stand

    def late(folder, real_git, pattern, body):
        return stand(folder, real_git, pattern, f"    sleep {STAND_IN}\n{body}")

    monkeypatch.setattr(hardening, "_stand", late)
    _fail_as_load(
        lambda: getattr(hardening, name)(tmp_path, monkeypatch, real),
        f"the stand-in was {STAND_IN} s late to have {what}; the limit fired first",
    )
