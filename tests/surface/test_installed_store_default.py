"""The installed `byoo-surface` opens a git store at `--store DIR` (or `BYOO_SURFACE_STORE`) by default.

Every row runs the console script as a subprocess in a fresh temporary directory with only the settings a user
gives: `--store`, `--installed module:attribute` (the tests' own bundle, a file on `PYTHONPATH`: the by-name form
comes with the entry distributions), `--instance`, `--actor` and a binding file. A row checks what the user
sees on standard output and the status, and what is (or is not) left in the store folder.

* State persists: one process starts an instance, another reads it, another lands a change that a fourth sees.
* With no store root the store stays in memory for the one process, as before.
* What cannot be opened is a refusal in the surface's form (kind, found, where, required; status 4) before any
  command runs, with no traceback and no `surface:raised`: a missing `git` program, a root that is a file or
  under one, a root this user cannot write, a folder holding what is not this store's. A refused open leaves
  the folder as it was.
* The hosted form opens the same store class.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPT = Path(sys.executable).parent / "byoo-surface"
BUNDLE = "surface_kit:CRATES"
REFUSED_STATUS = 4
INSTANCE = "yard-1"


@pytest.fixture
def user(tmp_path):
    """One user's place: a working folder, a binding file, and a runner of the console script there."""
    work = tmp_path / "work"
    work.mkdir()
    bindings = work / "bindings.json"
    bindings.write_text(
        json.dumps(
            {
                "bindings": [
                    {"instance": INSTANCE, "subject": "ana", "actor": "Ana", "role": "keeper"}
                ]
            }
        )
    )

    def run(*argv, environ=None, path=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
        env["PYTHONPATH"] = str(HERE)
        if path is not None:
            env["PATH"] = str(path)
        env.update(environ or {})
        return subprocess.run(
            [
                str(SCRIPT),
                "--installed",
                BUNDLE,
                "--bindings",
                str(bindings),
                "--instance",
                INSTANCE,
                "--actor",
                "ana",
                "--json",
                *argv,
            ],
            capture_output=True,
            text=True,
            cwd=work,
            env=env,
            timeout=60,
            check=False,
        )

    run.work = work
    return run


START = ("start", "--entry", "crates", "--justification", "first", "--seed", "two")


def said(done):
    return json.loads(done.stdout)


def refusal_of(done, *kinds):
    """The refusal a command ended in: four parts, one of `kinds`, a status of 4, no traceback."""
    got = said(done)
    assert done.returncode == REFUSED_STATUS, (done.returncode, done.stdout, done.stderr)
    assert got["outcome"] == "error" and got["kind"] in kinds, got
    assert got["kind"] != "surface:raised", got
    assert all(isinstance(got[k], str) and got[k] for k in ("found", "where", "required")), got
    assert "Traceback" not in done.stderr + done.stdout and "KeyError" not in done.stdout
    return got


def entries(folder: Path):
    return sorted(p.name for p in folder.iterdir())


def test_state_started_in_one_command_is_read_by_the_next(user, tmp_path):
    store = tmp_path / "store"
    started = user("--store", str(store), *START)
    assert started.returncode == 0, started.stderr
    assert said(started)["value"]["act"] == "start"
    assert [n for n in entries(store) if n.endswith(".git")], entries(store)
    read = user("--store", str(store), "state")
    assert read.returncode == 0, read.stderr
    value = said(read)["value"]
    assert value["stage"] == "yard" and {"c1", "c2"} <= set(value["records"])


def test_a_change_landed_in_one_command_is_seen_in_a_later_one(user, tmp_path):
    store = tmp_path / "store"
    assert user("--store", str(store), *START).returncode == 0
    before = said(user("--store", str(store), "state"))["value"]
    landed = user(
        "--store", str(store), "act", "pack", "--mode", "land", "--params",
        '{"name": "c3", "crate": {}}',
    )  # fmt: skip
    assert landed.returncode in (0, 3), landed.stderr
    after = said(user("--store", str(store), "state"))["value"]
    if landed.returncode == 0:
        assert "c3" in after["records"] and "c3" not in before["records"]
    else:
        assert after["records"] == before["records"]


def test_the_environment_names_the_store_as_the_option_does(user, tmp_path):
    store = tmp_path / "from-env"
    env = {"BYOO_SURFACE_STORE": str(store)}
    assert user(*START, environ=env).returncode == 0
    read = user("state", environ=env)
    assert read.returncode == 0 and {"c1", "c2"} <= set(said(read)["value"]["records"])
    assert [n for n in entries(store) if n.endswith(".git")]


def test_an_existing_empty_folder_is_a_store_root(user, tmp_path):
    store = tmp_path / "empty"
    store.mkdir()
    assert user("--store", str(store), *START).returncode == 0
    assert user("--store", str(store), "state").returncode == 0


def test_a_second_start_of_the_same_instance_in_the_store_is_refused_by_name(user, tmp_path):
    store = tmp_path / "store"
    assert user("--store", str(store), *START).returncode == 0
    again = user("--store", str(store), *START)
    refusal_of(again, "surface:instance-exists")


def test_with_no_store_root_the_store_is_in_memory_for_one_process(user):
    started = user(*START)
    assert started.returncode == 0, started.stderr
    gone = user("state")
    refusal_of(gone, "surface:unknown-instance")
    assert entries(user.work) == ["bindings.json"]  # nothing was written anywhere


def test_a_store_root_that_is_a_file_is_refused_and_left_alone(user, tmp_path):
    file = tmp_path / "afile"
    file.write_text("not a folder")
    got = refusal_of(user("--store", str(file), *START), "surface:bad-arguments")
    assert "file" in got["found"]
    assert file.read_text() == "not a folder"


def test_a_store_root_under_a_file_is_refused(user, tmp_path):
    file = tmp_path / "afile"
    file.write_text("x")
    got = refusal_of(user("--store", str(file / "sub"), "state"), "surface:bad-arguments")
    assert "under a file" in got["found"]


@pytest.mark.skipif(os.geteuid() == 0, reason="the superuser can write any folder")
def test_a_store_root_this_user_cannot_write_is_refused(user, tmp_path):
    held = tmp_path / "readonly"
    held.mkdir()
    held.chmod(0o555)
    try:
        for root in (held, held / "sub"):
            got = refusal_of(user("--store", str(root), *START), "surface:bad-arguments")
            assert "write" in got["found"]
        assert entries(held) == []
    finally:
        held.chmod(0o755)


def test_a_folder_holding_what_is_not_this_store_is_refused_and_left_alone(user, tmp_path):
    foreign = tmp_path / "documents"
    foreign.mkdir()
    (foreign / "notes.txt").write_text("mine")
    (foreign / "plain").mkdir()
    got = refusal_of(user("--store", str(foreign), *START), "surface:bad-arguments")
    assert "notes.txt" in got["found"] or "plain" in got["found"]
    assert entries(foreign) == ["notes.txt", "plain"]
    assert (foreign / "notes.txt").read_text() == "mine"


def test_a_git_repository_is_not_a_store_root(user, tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    before = entries(repo)
    refusal_of(user("--store", str(repo), *START), "surface:bad-arguments")
    assert entries(repo) == before


def test_a_missing_git_program_is_a_refusal_naming_it(user, tmp_path):
    bare = tmp_path / "no-programs"
    bare.mkdir()
    store = tmp_path / "store"
    got = refusal_of(user("--store", str(store), *START, path=bare), "surface:not-installed")
    assert "git" in got["found"] and "git" in got["required"]
    assert not store.exists()


def test_a_long_hostile_store_name_is_shown_bounded(user, tmp_path):
    file = tmp_path / "afile"
    file.write_text("x")
    long_root = str(file) + "/" + "d" * 200 + "/" + "e" * 200
    done = user("--store", long_root, "state")
    refusal_of(done, "surface:bad-arguments")
    assert len(done.stdout) < 4000 and "\n" in done.stdout.strip()  # pretty JSON, a bounded body


def test_the_hosted_form_opens_the_same_store_class():
    from byoo_surface.cli import local
    from byoo_surface.mcp import operator

    assert local.GitStore is operator.GitStore
    assert shutil.which("git")  # the program both forms need
