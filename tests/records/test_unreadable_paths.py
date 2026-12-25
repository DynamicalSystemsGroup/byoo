"""A store the process may not read is not a store that is missing.

A name the file system cannot hold (too long, a NUL, a lone surrogate) is no directory, and the entry points read
it as empty or refuse (`test_unusable_paths.py`). A directory that is there but that the process is not allowed
to look into (permission denied) is another failure and is raised as it was raised before: a real store must
never read as empty, as no store, or be created over. Each test makes the directory unreadable with `chmod 000`
and restores it; where the process is root (which ignores the mode) a stand-in for `Path.is_dir` and
`Path.exists` raises `PermissionError` for the paths under it instead.
"""

from __future__ import annotations

import io
import os
import pathlib
from datetime import UTC, datetime

import pytest

from byoo.records import RecordStore, check
from byoo.records import command as cmd

CLOCK = lambda: datetime(2026, 1, 1, tzinfo=UTC)


@pytest.fixture
def locked(tmp_path, monkeypatch):
    """(vault, its store, the parent made unreadable): a store with one record under a vault directory the
    process may not enter."""
    vault = tmp_path / "vault"
    store = RecordStore(cmd.store_directory(vault), clock=CLOCK, actor=lambda: "alice")
    store.append("SignOff", over="x")
    if os.geteuid() == 0:
        real = {name: getattr(pathlib.Path, name) for name in ("is_dir", "exists")}

        def guard(name):
            def test(self):
                if str(self).startswith(str(vault)):
                    raise PermissionError(13, "Permission denied", str(self))
                return real[name](self)

            return test

        for name in real:
            monkeypatch.setattr(pathlib.Path, name, guard(name))
        yield vault, store
        return
    vault.chmod(0)
    try:
        yield vault, store
    finally:
        vault.chmod(0o755)


def raises_permission(fn, *args, **kwargs):
    """The test fails unless `fn` raises `PermissionError`: a return, a refusal or another error is a failure."""
    try:
        done = fn(*args, **kwargs)
    except PermissionError:
        return
    except Exception as raised:  # noqa: BLE001 (the test reports what escaped)
        pytest.fail(f"raised {type(raised).__name__}, not PermissionError")
    pytest.fail(f"returned {done!r}, not PermissionError")


def cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    code = cmd.main(
        list(argv),
        env={},
        git_config=lambda key: None,
        os_user=lambda: "osuser",
        clock=CLOCK,
        stdout=out,
        stderr=err,
    )
    return code, out.getvalue(), err.getvalue()


def test_a_store_in_a_directory_the_process_may_not_enter_is_not_read_as_empty(locked):
    _, store = locked
    raises_permission(store.records)
    raises_permission(store.verify)
    raises_permission(len, store)
    raises_permission(lambda: "0" * 32 in store)


def test_reconciliation_of_such_a_store_raises_and_does_not_report_it_clean(locked):
    _, store = locked
    raises_permission(check, store, {"p": "draft"})


def test_a_check_against_an_earlier_copy_in_such_a_directory_raises(locked, tmp_path):
    _, store = locked
    raises_permission(RecordStore(tmp_path / "held").check_since, store.directory)


def test_a_write_into_such_a_store_raises(locked):
    _, store = locked
    raises_permission(store.append, "SignOff", over="y")


@pytest.mark.parametrize(
    "argv", [("check",), ("init",), ("sign-off", "--over", "z")], ids=["check", "init", "append"]
)
def test_the_command_raises_for_such_a_vault_and_says_nothing_of_a_missing_store(locked, argv):
    vault, _ = locked
    out, err = io.StringIO(), io.StringIO()
    with pytest.raises(PermissionError):
        cmd.main(
            [argv[0], "--vault", str(vault), *argv[1:]],
            env={},
            git_config=lambda key: None,
            os_user=lambda: "osuser",
            clock=CLOCK,
            stdout=out,
            stderr=err,
        )
    assert out.getvalue() == "" and err.getvalue() == ""


def test_such_a_store_is_not_made_over_by_init(locked):
    vault, _ = locked
    raises_permission(cmd.init_store, vault)


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores the mode of a directory")
def test_a_store_directory_that_is_itself_unreadable_behaves_as_it_always_did(tmp_path):
    """The directory listing of an unreadable directory is empty (the standard library says so), a write raises, and
    `init` raises: unchanged."""
    store = RecordStore(cmd.store_directory(tmp_path), clock=CLOCK, actor=lambda: "alice")
    store.append("SignOff", over="x")
    store.directory.chmod(0)
    try:
        assert store.records() == () and check(store, {}) == ()
        raises_permission(store.append, "SignOff", over="y")
        raises_permission(cmd.init_store, tmp_path)
        assert cli("check", "--vault", str(tmp_path))[0] == cmd.EXIT_OK
        raises_permission(cli, "sign-off", "--vault", str(tmp_path), "--over", "z")
    finally:
        store.directory.chmod(0o755)
