"""The installed `byoo-surface` admits an outside change, or returns to the last written version (R-17, MX-8).

Every row runs the console script as a subprocess in a fresh temporary directory with only the settings a user
gives: `--store DIR`, `--installed module:attribute` (the tests' own bundle, a file on `PYTHONPATH`), `--instance`,
`--actor` and a binding file. A row checks what the user sees on standard output and the status.

The outside change is made the way any other program would: a clone of the instance's repository in the store
folder, a file changed, a commit, a push to the version ref.

* After a file is changed outside, an ordinary command answers `surface:outside-change`, naming the commit.
* `admit-outside --justification TEXT` admits the state as it is, when it is in X: the trajectory shows one
  admission with the actor, role and justification of the identity that ran it, and an ordinary act lands after.
* `return --outside --justification TEXT` returns to the last written version; an ordinary act lands after.
  `return --name NAME` stays the return to a snapshot, unchanged.
* A state not in X is refused in the surface's own form and nothing is written; the return still works.
* An identity with no grant is refused `surface:not-granted`, whatever the change; nothing is written.
* The two commands are local-form commands; `--help` names them.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from byoo_surface.cli.main import ERROR_LIMIT

HERE = Path(__file__).resolve().parent
SCRIPT = Path(sys.executable).parent / "byoo-surface"
BUNDLE = "surface_kit:CRATES"
INSTANCE = "yard-1"
START = ("start", "--entry", "crates", "--justification", "first", "--seed", "two")
RESULT, REFUSED, ERROR = 0, 3, 4
GRANTED = ["start", "snapshot", "admit-outside", "return"]
CRATE = {"type": "crate", "status": "open", "weight": 3, "colour": "red"}
LONG_OPTION_FACTOR = 30
"""How many times `ERROR_LIMIT` the unknown long option holds (the surface must show it bounded)."""


def _binding(subject, actor, role, capabilities=None):
    row = {"instance": INSTANCE, "subject": subject, "actor": actor, "role": role}
    if capabilities is not None:
        row["capabilities"] = capabilities
    return row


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
                    _binding("ana", "Ana", "keeper", GRANTED),
                    _binding("bo", "Bo", "keeper", ["start"]),
                    _binding("bot", "Bot", "robot"),
                ]
            }
        )
    )

    def run(*argv, actor="ana", store=None, stored=True):
        env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
        env["PYTHONPATH"] = str(HERE)
        place = (
            ["--store", str(store if store is not None else tmp_path / "store")] if stored else []
        )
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
                actor,
                "--json",
                *place,
                *argv,
            ],
            capture_output=True,
            text=True,
            cwd=work,
            env=env,
            timeout=60,
            check=False,
        )

    run.store = tmp_path / "store"
    run.work = tmp_path
    return run


def said(done):
    return json.loads(done.stdout)


def clean(done):
    assert "Traceback" not in done.stderr + done.stdout, done.stderr
    assert "surface:raised" not in done.stdout, done.stdout


def kind_of(done, status):
    got = said(done)
    clean(done)
    assert done.returncode == status, (done.returncode, done.stdout, done.stderr)
    assert all(
        isinstance(got.get(k), str) and got[k] for k in ("kind", "found", "where", "required")
    ), got
    return got["kind"]


def records(user):
    done = user("state")
    assert done.returncode == RESULT, (done.stdout, done.stderr)
    return said(done)["value"]["records"]


def started(user):
    assert user(*START).returncode == RESULT
    pack = user(
        "act", "pack", "--mode", "land", "--params", json.dumps({"name": "c3", "crate": CRATE})
    )
    assert pack.returncode == RESULT, (pack.stdout, pack.stderr)
    return records(user)


def git(*args, cwd=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Mallory",
        GIT_AUTHOR_EMAIL="mallory@outside.invalid",
        GIT_COMMITTER_NAME="Mallory",
        GIT_COMMITTER_EMAIL="mallory@outside.invalid",
    )
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


def outside_edit(user, crate, **fields):
    """Another program changes the stored file of `crate` in a clone of the instance's repository and pushes."""
    repo = next(user.store.glob("*.git"))
    work = user.work / f"outsider-{len(list(user.work.glob('outsider-*')))}"
    git("clone", "-q", str(repo), str(work))
    for path in sorted((work / "form").rglob("*.json")):
        held = json.loads(path.read_text())
        if held["name"] == crate:
            held["record"] = {**held["record"], **fields}
            held["record"] = {k: v for k, v in held["record"].items() if v is not None}
            path.write_text(json.dumps(held, sort_keys=True, separators=(",", ":")))
            break
    else:
        raise AssertionError(f"no stored file for {crate}")
    git("add", "-A", cwd=work)
    git("commit", "-q", "-m", "an edit made outside", cwd=work)
    git("push", "-q", "origin", "HEAD:refs/heads/state", cwd=work)
    return git("rev-parse", "HEAD", cwd=work)


def lands(user, name="c9"):
    done = user(
        "act", "pack", "--mode", "land", "--params", json.dumps({"name": name, "crate": CRATE})
    )
    assert done.returncode == RESULT, (done.stdout, done.stderr)
    assert name in records(user)


def last_entry(user):
    done = user("trajectory")
    assert done.returncode == RESULT, (done.stdout, done.stderr)
    return said(done)["value"]["entries"][-1]


def test_a_file_changed_outside_makes_an_ordinary_command_say_so(user):
    started(user)
    made = outside_edit(user, "c1", weight=9)
    done = user("state")
    assert kind_of(done, ERROR) == "surface:outside-change"
    assert made in done.stdout and "Mallory" in done.stdout


def test_admit_outside_takes_the_state_as_it_is_and_records_who_admitted_it(user):
    before = started(user)
    outside_edit(user, "c1", weight=9)
    done = user("admit-outside", "--justification", "the scales were read again")
    assert done.returncode == RESULT, (done.stdout, done.stderr)
    clean(done)
    now = records(user)
    assert now["c1"]["weight"] == 9 and before["c1"]["weight"] != 9
    entry = last_entry(user)
    assert (entry["action"], entry["actor"], entry["role"]) == ("@admit-outside", "Ana", "keeper")
    held = said(user("trajectory"))["value"]["process_records"]
    assert "the scales were read again" in json.dumps(held[-2:])
    lands(user)


def test_return_outside_goes_back_to_the_last_written_version(user):
    before = started(user)
    outside_edit(user, "c1", weight=9)
    done = user("return", "--outside", "--justification", "back to what we landed")
    assert done.returncode == RESULT, (done.stdout, done.stderr)
    clean(done)
    assert records(user) == before
    entry = last_entry(user)
    assert (entry["action"], entry["actor"], entry["role"]) == ("@return", "Ana", "keeper")
    lands(user)


def test_a_state_outside_X_is_refused_in_the_surfaces_form_and_nothing_is_written(user):
    before = started(user)
    outside_edit(user, "c1", weight=None)  # a crate with no weight: a hard finding
    done = user("admit-outside", "--justification", "take it as it is")
    clean(done)
    assert done.returncode in (REFUSED, ERROR), (done.stdout, done.stderr)
    assert said(done)["outcome"] in ("refused", "error")
    assert kind_of(user("state"), ERROR) == "surface:outside-change"  # still not accepted
    back = user("return", "--outside", "--justification", "back to what we landed")
    assert back.returncode == RESULT, (back.stdout, back.stderr)
    assert records(user) == before
    lands(user)


def test_with_nothing_changed_outside_there_is_nothing_to_admit_or_return(user):
    started(user)
    for argv in (("admit-outside",), ("return", "--outside")):
        done = user(*argv, "--justification", "nothing was changed")
        assert kind_of(done, ERROR) == "surface:nothing-outside"


@pytest.mark.parametrize(
    ("actor", "argv"),
    [
        ("bo", ("admit-outside",)),
        ("bo", ("return", "--outside")),
        ("bot", ("admit-outside",)),
        ("bot", ("return", "--outside")),
    ],
)
def test_an_identity_with_no_grant_is_refused_and_nothing_is_written(user, actor, argv):
    started(user)
    made = outside_edit(user, "c1", weight=9)
    done = user(*argv, "--justification", "no grant", actor=actor)
    assert kind_of(done, ERROR) == "surface:not-granted"
    assert (
        git("--git-dir", str(next(user.store.glob("*.git"))), "rev-parse", "refs/heads/state")
        == made
    )
    assert kind_of(user("state"), ERROR) == "surface:outside-change"


def test_an_identity_that_is_not_bound_is_refused_as_every_command_refuses_it(user):
    started(user)
    outside_edit(user, "c1", weight=9)
    done = user("admit-outside", "--justification", "who", actor="mallory")
    assert kind_of(done, ERROR) == "surface:unbound"


def test_the_justification_is_asked_for_and_nothing_is_written(user):
    started(user)
    outside_edit(user, "c1", weight=9)
    for argv in (("admit-outside",), ("return", "--outside")):
        assert kind_of(user(*argv), ERROR) == "surface:bad-arguments"
    assert kind_of(user("state"), ERROR) == "surface:outside-change"


def test_a_store_in_memory_has_no_outside_to_admit(user):
    done = user("admit-outside", "--justification", "none", stored=False)
    assert kind_of(done, ERROR) in ("surface:bad-arguments", "surface:unknown-instance")


def test_the_return_to_a_snapshot_is_unchanged(user):
    started(user)
    assert user("snapshot", "--name", "kept", "--justification", "before").returncode == RESULT
    lands(user)
    done = user("return", "--name", "kept", "--justification", "back to the snapshot")
    assert done.returncode == RESULT, (done.stdout, done.stderr)
    assert "c9" not in records(user)
    assert "snapshot" in json.dumps(last_entry(user)) or last_entry(user)["action"] == "@return"


def test_a_snapshot_name_with_the_outside_flag_is_refused(user):
    started(user)
    outside_edit(user, "c1", weight=9)
    done = user("return", "--outside", "--name", "kept", "--justification", "both")
    assert kind_of(done, ERROR) == "surface:bad-arguments"
    assert kind_of(user("state"), ERROR) == "surface:outside-change"


def test_the_help_names_the_two_local_commands(user):
    done = user("--help")
    assert done.returncode == 0
    assert "admit-outside" in done.stdout and "return --outside" in done.stdout


def test_a_long_option_the_command_does_not_have_is_shown_bounded(user):
    started(user)
    outside_edit(user, "c1", weight=9)
    # LONG_OPTION_FACTOR times what a usage error may print in all: far past it, and under Linux's limit for one
    # argument (`platform_limits.MAX_ARG_STRLEN`), which test_spawned_argv_bounded checks.
    option = "--" + "w" * (ERROR_LIMIT * LONG_OPTION_FACTOR)
    done = user("return", "--outside", "--justification", "x", option, "v")
    assert kind_of(done, ERROR) == "surface:bad-arguments"
    assert len(done.stdout) < 5_000
