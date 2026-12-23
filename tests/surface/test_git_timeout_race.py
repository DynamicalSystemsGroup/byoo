"""The load race in the hardening test of the git limit, made certain.

The test of the children a hung git forked has its stand-in `git` write the pids of two sleepers to a file
before the store's limit stops it. On a loaded machine the stand-in can be stopped before it has echoed: the
file is then missing and the test fails on a `FileNotFoundError` that says nothing of the cause. Here the
stand-in is made slow on purpose: it sleeps longer than the old limit (0.3 s) before it echoes, then runs the
same body, and the very test of the hardening file is run against it. The limit of that test must be one the
stand-in always beats, so this passes only when the limit is long enough that a stand-in which is late by
this much still writes its pids first; with the old limit it fails on the assertion below.
"""

from __future__ import annotations

import pytest
import test_git_timeout_hardening as hardening

SLOW = 0.6
"""How long the stand-in waits before it echoes its pids, in seconds: longer than the old limit of 0.3."""


@pytest.fixture
def real() -> str:
    return hardening.gitstore.program()


def test_a_stand_in_that_is_late_to_write_its_pids_is_still_beaten_by_the_limit(
    tmp_path, monkeypatch, real
):
    stand = hardening._stand

    def slow(folder, real_git, pattern, body):
        return stand(folder, real_git, pattern, f"    sleep {SLOW}\n{body}")

    monkeypatch.setattr(hardening, "_stand", slow)
    name = (
        "test_the_children_a_hung_git_forked_are_stopped_with_it_one_that_ignores_the_request_too"
    )
    try:
        getattr(hardening, name)(tmp_path, monkeypatch, real)
    except FileNotFoundError as missing:
        pytest.fail(
            f"load race: the store stopped the stand-in git before it wrote its pids "
            f"(it was {SLOW} s late; the limit is too short): {missing}"
        )
