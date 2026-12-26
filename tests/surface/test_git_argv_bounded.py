"""The git store hands git no value of the caller's as a command-line argument.

Linux refuses a process whose one argument (or one environment string) is over 128 KiB, and the arguments and
environment together over a few MiB (`E2BIG`, an `OSError` out of the driver); macOS takes far more, so a run
there never meets the limit. These tests do not wait for a platform: they record what every git process the
store starts is given (the arguments, and the identity strings the store puts in the environment) and hold it to
the same small bounds on any platform: no one element over 4096 bytes, no call's arguments together over 16 KiB.

A value that can be carried is carried (on the standard input, which has no such limit) and read back whole; a
value that cannot be carried at all (an identity of more than 1024 bytes, a NUL, a lone surrogate) is refused by
name with the surface's refusal form, never an `OSError` or a `ValueError` out of the driver.
"""

from __future__ import annotations

import dataclasses
import subprocess
from pathlib import Path

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import BAD_ARGUMENTS, Stop
from byoo_surface.layer.snapshot import Tagged
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import ARG_ELEMENT, ARG_TOGETHER, GitFailure, GitStore
from probes_kit import GRANTS
from surface_kit import ANA, bindings_for, kind_installed, surface

INSTANCE = "crates-1"
ELEMENT = ARG_ELEMENT
"""The most bytes one argument, or one identity string of the environment, may hold."""
TOGETHER = ARG_TOGETHER
"""The most bytes the arguments of one call may hold together."""
ASTRAL = "\U0001f600"
IDENTITY_KEYS = (
    "GIT_AUTHOR_NAME",
    "GIT_AUTHOR_EMAIL",
    "GIT_AUTHOR_DATE",
    "GIT_COMMITTER_NAME",
    "GIT_COMMITTER_EMAIL",
    "GIT_COMMITTER_DATE",
)

ACTIONS = {
    "200000 astral characters": ASTRAL * 200_000,
    "a mebibyte of text": ("ab" * 1024 + "\u00e9" + ASTRAL) * 520,
    "a short action": "stow",
}


@pytest.fixture
def sent(monkeypatch) -> list[tuple[list[str], dict[str, str]]]:
    """Every git process the store starts from now on: its arguments and the identity strings of its environment."""
    seen: list[tuple[list[str], dict[str, str]]] = []
    real = subprocess.Popen

    class Spy(real):  # type: ignore[valid-type, misc]
        def __init__(self, args, *rest, **kept):
            env = kept.get("env") or {}
            seen.append(([str(a) for a in args], {k: env[k] for k in IDENTITY_KEYS if k in env}))
            super().__init__(args, *rest, **kept)

    monkeypatch.setattr(subprocess, "Popen", Spy)
    return seen


def _size(text: str) -> int:
    return len(text.encode("utf-8", "surrogatepass"))


def too_big(seen: list[tuple[list[str], dict[str, str]]]) -> list[str]:
    """What the recorded calls hold over the bounds: `command: what` lines (a command is named by its first word)."""
    out = []
    for argv, identity in seen:
        words = [a for a in argv[1:] if not a.startswith("--git-dir=")]
        command = words[0] if words else "?"
        for a in argv:
            if _size(a) > ELEMENT:
                out.append(f"{command}: one argument of {_size(a)} bytes")
        total = sum(_size(a) + 1 for a in argv)
        if total > TOGETHER:
            out.append(f"{command}: arguments of {total} bytes together")
        for key, value in identity.items():
            if _size(value) > ELEMENT:
                out.append(f"{command}: {key} of {_size(value)} bytes")
    return out


@pytest.fixture
def store(tmp_path: Path):
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", INSTANCE, ana=GRANTS),
        store=GitStore(tmp_path / "repos"),
    )
    begun = ops.call(s, ANA, INSTANCE, "surface.start", {"entry": "crates", "justification": "j"})
    assert type(begun).__name__ == "Admitted", begun
    return s.store


def _entry(store: GitStore, **fields):
    return dataclasses.replace(store.open(INSTANCE).trajectory()[0], attachments=(), **fields)


def _land(store: GitStore, entry) -> None:
    view = store.open(INSTANCE)
    view.replace(view.copy(), [], entry)


def _outcome(call):
    """What `call` gives, `Stop` turned into its error; any other exception is a failed assertion."""
    try:
        return call()
    except Stop as stopped:
        return stopped.error
    except Exception as exc:  # noqa: BLE001 (a raw exception is the failure under test)
        raise AssertionError(f"raised {type(exc).__name__}: {str(exc)[:160]}") from None


@pytest.mark.parametrize("label", list(ACTIONS))
def test_an_action_of_any_length_is_sent_to_git_whole_and_not_as_an_argument(store, sent, label):
    action = ACTIONS[label]
    before = len(store.history(INSTANCE))
    assert _outcome(lambda: _land(store, _entry(store, action=action))) is None
    assert too_big(sent) == []
    acts = store.history(INSTANCE)
    assert len(acts) == before + 1
    assert acts[-1].action == action and acts[-1].actor == "Ana" and acts[-1].role == "keeper"


def test_an_actor_of_exactly_the_most_bytes_is_stored_whole(store, sent):
    actor = "a" * 1022 + "\u00e9"
    assert _size(actor) == 1024
    _land(store, _entry(store, actor=actor))
    assert too_big(sent) == []
    assert store.history(INSTANCE)[-1].actor == actor


def test_a_set_of_many_landings_is_sent_to_git_whole_and_not_as_an_argument(store, sent):
    many = [_entry(store, action=f"stow-{n:05d}") for n in range(400)]
    before = len(store.history(INSTANCE))
    view = store.open(INSTANCE)
    assert _outcome(lambda: view.replace_whole(view.copy(), [], many)) is None
    assert too_big(sent) == []
    acts = store.history(INSTANCE)
    assert [a.action for a in acts[before:]] == [e.action for e in many]


def test_the_commit_a_landing_makes_holds_the_same_bytes_as_before(store, sent):
    """The message is the action, a blank line, the fields (one line each), and one final newline; the author is
    the acting identity, the committer the service."""
    at = "2026-01-02T03:04:05+00:00"
    _land(store, _entry(store, action="stow", actor="Bo", role="keeper", at=at))
    repo = store.repository(INSTANCE)
    raw = repo.run("cat-file", "commit", store.head(INSTANCE)).stdout
    headers, message = raw.split("\n\n", 1)
    assert message == f"stow\n\nactor: Bo\nrole: keeper\nat: {at}\n"
    assert f"author Bo <{gitstore.MAIL}> " in headers
    assert f"committer {gitstore.SERVICE} <{gitstore.MAIL}> " in headers


REFUSED = [
    ("actor", ASTRAL * 200_000),
    ("actor", "a" * 1025),
    ("actor", ("a" * 1023) + "\u00e9"),
    ("at", "2026-01-02T03:04:05+00:00" + "\0"),
]
"""A value that goes in the environment of git (the author's name and date) and is over 1024 bytes, or that
holds a NUL, cannot be carried at all (the base already refuses a control character in an action, an actor or a
role, and a lone surrogate)."""


@pytest.mark.parametrize(
    ("field", "value"), REFUSED, ids=[f"{f}-{len(v)}-{ord(v[-1])}" for f, v in REFUSED]
)
def test_a_value_git_cannot_be_given_is_refused_by_name_and_nothing_is_written(
    store, sent, field, value
):
    version = store.head(INSTANCE)
    got = _outcome(lambda: _land(store, _entry(store, **{field: value})))
    assert getattr(got, "kind", None) == BAD_ARGUMENTS, got
    assert too_big(sent) == []
    assert store.head(INSTANCE) == version


def test_a_long_snapshot_name_is_refused_by_name_before_any_argument_is_made(store, sent):
    name = "/".join(["ab"] * 3000)
    view = store.open(INSTANCE)
    view.intent = Tagged(tag=name)
    version = store.head(INSTANCE)
    got = _outcome(lambda: view.replace(view.copy(), [], _entry(store, action="snap")))
    assert getattr(got, "kind", None) == BAD_ARGUMENTS, got
    assert too_big(sent) == []
    assert store.head(INSTANCE) == version


def test_a_caller_s_argument_over_the_bound_never_becomes_a_git_argument(store, sent):
    repo = store.repository(INSTANCE)
    huge = ASTRAL * 200_000
    for call in (
        lambda: repo.run("cat-file", "-p", huge),
        lambda: repo.listing(huge),
        lambda: repo.refs(huge),
        lambda: repo.run("rev-parse", "--verify", "refs/" + huge),
    ):
        with pytest.raises(GitFailure) as refused:
            call()
        assert len(str(refused.value)) < 4096
    assert too_big(sent) == []


def test_arguments_each_under_the_bound_but_over_it_together_are_refused_and_no_git_is_started(
    store, sent
):
    """WP8-CI1-G round 2 (kills the mutant that drops the together bound): five arguments of 4005 bytes each are
    each under the bound for one argument and over the bound for all of them together."""
    repo = store.repository(INSTANCE)
    patterns = ["refs/" + "a" * (ELEMENT - 96)] * (TOGETHER // (ELEMENT - 96) + 1)
    assert all(_size(p) <= ELEMENT for p in patterns)
    assert sum(_size(p) + 1 for p in patterns) > TOGETHER
    started = len(sent)
    with pytest.raises(GitFailure) as refused:
        repo.run("for-each-ref", *patterns)
    assert len(str(refused.value)) < ELEMENT and "\n" not in str(refused.value)
    assert len(sent) == started


SERVICES = {
    "2000 characters": "s" * 2000,
    "a NUL": "byoo\0surface",
    "a lone surrogate": "byoo\ud800surface",
}
"""Service names git cannot be given as the committer's name (WP8-CI1-G round 2: kills the mutant that leaves the
service out of the identity check)."""


@pytest.mark.parametrize("label", list(SERVICES))
def test_a_service_name_git_cannot_be_given_is_refused_by_name_and_nothing_is_written(
    store, sent, label
):
    version = store.head(INSTANCE)
    named = GitStore(store.root, service=SERVICES[label])
    got = _outcome(lambda: _land(named, _entry(named, action="stow")))
    assert getattr(got, "kind", None) == BAD_ARGUMENTS, got
    for part in (got.found, got.where, got.required):
        assert "\n" not in part and _size(part) < ELEMENT
    assert too_big(sent) == []
    assert store.head(INSTANCE) == version
