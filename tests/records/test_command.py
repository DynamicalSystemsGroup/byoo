"""R-17 and R-8 (base side): the command. Each subcommand on a scratch store, the exit codes, the order of
actor sources, the usage text, the empty store.

The command is a thin shell over the Python API (TS-5 decision I4), so most tests call `main(argv, ...)` with
every source injected (environment, git configuration, operating-system user, clock, streams): nothing here
reads the machine's git configuration or user. Two tests run `python -m byoo.records` as a process.
"""

from __future__ import annotations

import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from byoo.process import Attribution
from byoo.records import (
    KINDS,
    Declaration,
    KindRegistry,
    KindSpec,
    RecordLedger,
    RecordStore,
    check,
    default_directory,
)
from byoo.records import command as cmd
from byoo.records.kinds import TEXT

from .vaultkit import FilePages, make_fork, write_vault

ID = re.compile(r"[0-9a-f]{32}")


class Result:
    def __init__(self, code: int, out: str, err: str):
        self.code, self.out, self.err = code, out, err


@pytest.fixture
def run(ticker):
    """`run(*argv, **injected)`: the command with every source injected; returns code, stdout, stderr."""

    def go(*argv: str, env=None, git=None, os_user=lambda: "osuser", clock=None, **more) -> Result:
        out, err = io.StringIO(), io.StringIO()
        code = cmd.main(
            list(argv),
            env={} if env is None else env,
            git_config=(lambda key: (git or {}).get(key)),
            os_user=os_user,
            clock=clock or ticker,
            stdout=out,
            stderr=err,
            **more,
        )
        return Result(code, out.getvalue(), err.getvalue())

    return go


@pytest.fixture
def vault(tmp_path, run) -> Path:
    root = tmp_path / "vault"
    root.mkdir()
    assert run("init", "--vault", str(root)).code == 0
    return root


def store_of(vault: Path) -> RecordStore:
    return RecordStore(default_directory(vault))


def files(vault: Path) -> dict[str, bytes]:
    root = vault / ".byoo"
    return {
        str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()
    }


# ------------------------------------------------------------------------- the usage text


def test_the_usage_text_names_init_check_and_every_kind_of_the_registry(run):
    done = run("--help")
    assert done.code == 0
    for name in ("init", "check", *(cmd.subcommand_name(k) for k in KINDS.names())):
        assert name in done.out, name


def test_the_subcommands_are_derived_from_the_registry_so_a_pairings_kind_has_one(run, tmp_path):
    extra = KindRegistry([*KINDS, KindSpec("Endorsement", required={"of": TEXT})])
    assert "endorsement" in cmd.subcommand_names(extra)
    assert "endorsement" not in cmd.subcommand_names()
    done = run("--help", declaration=Declaration(kinds=extra))
    assert "endorsement" in done.out
    root = tmp_path / "v"
    root.mkdir()
    decl = Declaration(kinds=extra)
    assert run("init", "--vault", str(root)).code == 0
    done = run("endorsement", "--vault", str(root), "--of", "x", declaration=decl)
    assert done.code == 0, done.err
    assert RecordStore(default_directory(root), decl).records()[0].kind == "Endorsement"


def test_no_subcommand_is_a_usage_error(run):
    done = run()
    assert done.code == cmd.EXIT_USAGE
    assert "init" in done.err


def test_an_unknown_subcommand_and_a_missing_required_flag_are_usage_errors(run, vault):
    assert run("nonsense").code == cmd.EXIT_USAGE
    done = run("waiver", "--vault", str(vault), "--constraint", "c")
    assert done.code == cmd.EXIT_USAGE
    assert "--subject" in done.err


# ------------------------------------------------------------------------- init and the empty store


def test_init_makes_the_directory_and_the_marker_and_says_so(run, tmp_path):
    root = tmp_path / "fresh"
    root.mkdir()
    done = run("init", "--vault", str(root))
    assert done.code == 0
    assert (root / ".byoo" / "records").is_dir()
    assert (root / ".byoo" / "records" / cmd.EMPTY_STORE_MARKER).is_file()
    assert "records" in done.out and done.err == ""
    assert cmd.has_store(root)


def test_a_second_init_changes_nothing(run, vault):
    before = files(vault)
    stamps = {p: p.stat().st_mtime_ns for p in (vault / ".byoo").rglob("*")}
    done = run("init", "--vault", str(vault))
    assert done.code == 0
    assert "already" in done.out
    assert files(vault) == before
    assert {p: p.stat().st_mtime_ns for p in (vault / ".byoo").rglob("*")} == stamps


def test_init_does_not_disturb_the_records_already_held(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a")
    before = files(vault)
    assert run("init", "--vault", str(vault)).code == 0
    assert files(vault) == before


def test_init_adds_the_marker_to_a_store_that_has_none(run, tmp_path):
    root = tmp_path / "v"
    RecordStore(default_directory(root), actor=lambda: "alice").append(
        "SignOff", over="a", at="2026-01-01T00:00:00+00:00"
    )
    assert not (default_directory(root) / cmd.EMPTY_STORE_MARKER).exists()
    assert run("init", "--vault", str(root)).code == 0
    assert (default_directory(root) / cmd.EMPTY_STORE_MARKER).is_file()
    assert len(store_of(root).records()) == 1


def test_the_marker_is_no_record_to_the_store_the_ledger_and_reconciliation(vault):
    store = store_of(vault)
    assert (store.directory / cmd.EMPTY_STORE_MARKER).is_file()
    assert store.records() == ()
    assert len(store) == 0
    assert store.verify() == ()
    assert list(RecordLedger(store, lambda **k: k).records()) == []
    assert check(store, {"a": "x"}) == ()


def test_check_on_a_vault_with_no_store_says_so_names_the_vault_exits_five_and_creates_nothing(
    run, tmp_path
):
    root = tmp_path / "bare"
    root.mkdir()
    done = run("check", "--vault", str(root))
    assert done.code == cmd.EXIT_NO_STORE == 5
    assert done.out == f"no records store has been initialised in {root}\n" and done.err == ""
    assert list(root.iterdir()) == []
    assert not cmd.has_store(root)


def test_check_on_an_empty_store_is_clean_and_says_it_is_empty(run, vault):
    done = run("check", "--vault", str(vault))
    assert done.code == 0 and done.err == ""
    assert done.out == "ok: 0 records (empty store)\n"


def test_an_append_with_no_store_is_refused_and_does_not_opt_the_vault_in(run, tmp_path):
    root = tmp_path / "bare"
    root.mkdir()
    done = run("sign-off", "--vault", str(root), "--over", "a")
    assert done.code == cmd.EXIT_REFUSED
    assert "init" in done.err
    assert list(root.iterdir()) == []


# ------------------------------------------------------------------------- one subcommand per kind


def example(kind: str, vault: Path) -> list[str]:
    if kind == "Participation":
        signoff = store_of(vault).append("SignOff", over="a")
        return ["participation", "--signoff", signoff.id, "--who", "bob", "--role", "reviewer"]
    return {
        "StatusChange": ["status-change", "--subject", "a", "--to", "s1", "--reason", "first"],
        "SignOff": ["sign-off", "--over", "a", "--constraint", "c", "--note", "n"],
        "Waiver": [
            "waiver",
            "--constraint",
            "c",
            "--subject",
            "a",
            "--justification",
            "j",
            "--expires",
            "2027-01-01T00:00:00+00:00",
        ],
        "Renaming": ["renaming", "--from", "a", "--to", "b", "--how", "carries"],
    }[kind]


def test_every_kind_has_an_example_here_so_a_new_kind_fails_this_test_until_it_is_added(vault):
    for kind in KINDS.names():
        assert example(kind, vault)[0] == cmd.subcommand_name(kind)


@pytest.mark.parametrize("kind", KINDS.names())
def test_each_kind_is_appended_and_printed(run, vault, kind):
    argv = example(kind, vault)
    before = {r.id for r in store_of(vault).records()}
    done = run(*argv, "--vault", str(vault), env={"BYOO_ACTOR": "alice"})
    assert done.code == 0, done.err
    (new,) = [r for r in store_of(vault).records() if r.id not in before]
    assert new.kind == kind
    assert new["by"] == "alice" and new["via"] == "env"
    line = done.out.strip()
    assert "\n" not in line
    assert line.startswith("appended ")
    for word in (kind, new.id, "alice", "env", str(new["at"])):
        assert word in line, word


def test_a_status_change_follows_the_head_with_no_after_given(run, vault):
    first = run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    second = run(
        "status-change", "--vault", str(vault), "--subject", "a", "--to", "s2", "--from", "s1"
    )
    assert first.code == second.code == 0
    one, two = store_of(vault).records()
    assert two["after"] == (one.id,) and two["from"] == "s1"
    assert "--after" not in cmd.flags_of("StatusChange")


def test_the_flags_of_a_kind_come_from_its_fields(run):
    assert set(cmd.flags_of("Waiver")) >= {
        "--constraint", "--subject", "--justification", "--expires", "--note", "--role",
        "--actor", "--at", "--vault",
    }  # fmt: skip
    assert "--from" in cmd.flags_of("Renaming") and "--how" in cmd.flags_of("Renaming")
    assert "--role" in cmd.flags_of("StatusChange")
    # a kind with a `role` of its own has it once, as its own field
    assert cmd.flags_of("Participation").count("--role") == 1


def test_the_command_and_the_api_append_the_same_bytes(run, tmp_path, ticker):
    a, b = tmp_path / "a", tmp_path / "b"
    for root in (a, b):
        root.mkdir()
        run("init", "--vault", str(root))
    at = "2026-03-04T05:06:07+00:00"
    via_command = run(
        "waiver", "--vault", str(a), "--constraint", "c", "--subject", "s",
        "--justification", "j", "--actor", "alice", "--at", at,
    )  # fmt: skip
    assert via_command.code == 0
    done = cmd.append_kind(
        b, "Waiver", {"constraint": "c", "subject": "s", "justification": "j", "at": at},
        actor=lambda: cmd.Actor("alice", "flag"),
    )  # fmt: skip
    assert done.new
    assert files(a) == files(b)


def test_appending_the_same_record_again_says_it_is_already_held(run, vault):
    args = (
        "sign-off",
        "--vault",
        str(vault),
        "--over",
        "a",
        "--actor",
        "x",
        "--at",
        "2026-01-01T00:00:00Z",
    )
    first, second = run(*args), run(*args)
    assert first.code == second.code == 0
    assert first.out.startswith("appended ") and second.out.startswith("already held ")
    assert len(store_of(vault).records()) == 1


# ------------------------------------------------------------------------- actor and time sources


def test_the_actor_comes_from_the_flag_first(run, vault):
    done = run(
        "sign-off", "--vault", str(vault), "--over", "a", "--actor", "flagged",
        env={"BYOO_ACTOR": "envy"}, git={"user.name": "Gitty", "user.email": "g@x"},
    )  # fmt: skip
    (r,) = store_of(vault).records()
    assert (r["by"], r["via"]) == ("flagged", "flag"), done.err


def test_the_actor_comes_from_the_environment_second(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a", env={"BYOO_ACTOR": "envy"},
        git={"user.name": "Gitty", "user.email": "g@x"})  # fmt: skip
    (r,) = store_of(vault).records()
    assert (r["by"], r["via"]) == ("envy", "env")


def test_the_actor_comes_from_the_git_configuration_third_with_the_email(run, vault):
    run(
        "sign-off",
        "--vault",
        str(vault),
        "--over",
        "a",
        git={"user.name": "Gitty", "user.email": "g@x"},
    )
    (r,) = store_of(vault).records()
    assert (r["by"], r["via"]) == ("Gitty <g@x>", "git")


def test_a_git_name_with_no_email_is_the_name_alone(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a", git={"user.name": "Gitty"})
    (r,) = store_of(vault).records()
    assert (r["by"], r["via"]) == ("Gitty", "git")


def test_the_actor_comes_from_the_operating_system_user_last(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a")
    (r,) = store_of(vault).records()
    assert (r["by"], r["via"]) == ("osuser", "os")


def test_a_blank_flag_or_variable_falls_to_the_next_source(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a", "--actor", "  ", env={"BYOO_ACTOR": ""})
    (r,) = store_of(vault).records()
    assert (r["by"], r["via"]) == ("osuser", "os")


def test_the_actor_sources_are_named_in_the_order_the_doc_and_the_command_use():
    assert cmd.ACTOR_SOURCES == ("flag", "env", "git", "os")


def test_the_default_git_reader_reads_the_vaults_git_configuration(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    env = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    git_env = {**os.environ, **env}
    subprocess.run(["git", "init", "-q"], cwd=root, env=git_env, check=True)
    subprocess.run(["git", "config", "user.name", "Local Name"], cwd=root, env=git_env, check=True)
    read = cmd.git_config_reader(root, env)
    assert read("user.name") == "Local Name"
    assert read("user.email") is None


def test_with_no_source_at_all_a_required_actor_is_refused_as_actor_missing(run, vault):
    declared = Declaration(attribution={"SignOff": Attribution.REQUIRED})
    done = run(
        "sign-off", "--vault", str(vault), "--over", "a", os_user=lambda: None, declaration=declared
    )
    assert done.code == cmd.EXIT_REFUSED
    assert "actor-missing" in done.err
    assert store_of(vault).records() == ()


def test_with_no_source_at_all_an_optional_actor_leaves_the_record_unattributed(run, vault):
    done = run("sign-off", "--vault", str(vault), "--over", "a", os_user=lambda: None)
    assert done.code == 0
    (r,) = store_of(vault).records()
    assert "by" not in r.fields and "via" not in r.fields
    assert "by " not in done.out


def test_the_time_comes_from_the_flag_then_the_environment_then_the_clock(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a", "--at", "2030-01-01T00:00:00+00:00",
        env={"BYOO_NOW": "2029-01-01T00:00:00+00:00"})  # fmt: skip
    run(
        "sign-off",
        "--vault",
        str(vault),
        "--over",
        "b",
        env={"BYOO_NOW": "2029-01-01T00:00:00+00:00"},
    )
    run("sign-off", "--vault", str(vault), "--over", "c")
    at = {r["over"]: r["at"] for r in store_of(vault).records()}
    assert at["a"] == "2030-01-01T00:00:00+00:00"
    assert at["b"] == "2029-01-01T00:00:00+00:00"
    assert at["c"] == "2026-01-01T00:00:00+00:00"  # the injected clock's first tick


def test_a_time_is_written_in_utc_with_a_plus_zero_offset(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a", "--at", "2026-05-06T07:08:09Z")
    run("sign-off", "--vault", str(vault), "--over", "b", "--at", "2026-05-06T09:08:09+02:00")
    ats = {r["over"]: r["at"] for r in store_of(vault).records()}
    assert ats == {"a": "2026-05-06T07:08:09+00:00", "b": "2026-05-06T07:08:09+00:00"}


@pytest.mark.parametrize(
    ("at", "needle"),
    [("2026-05-06T07:08:09.5+00:00", "below the second"), ("2026-05-06T07:08:09", "no UTC offset")],
)
def test_a_time_below_the_second_or_with_no_offset_is_refused(run, vault, at, needle):
    done = run("sign-off", "--vault", str(vault), "--over", "a", "--at", at)
    assert done.code == cmd.EXIT_REFUSED
    assert needle in done.err
    assert store_of(vault).records() == ()


# ------------------------------------------------------------------------- refusals and exit codes


def test_a_refusal_prints_its_kind_and_cause_and_exits_three_writing_nothing(run, vault):
    run("renaming", "--vault", str(vault), "--from", "a", "--to", "b", "--how", "carries")
    before = files(vault)
    done = run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    assert done.code == cmd.EXIT_REFUSED == 3
    assert done.out == ""
    assert "not-admissible" in done.err and "subject-carried-away" in done.err
    assert "found:" in done.err and "where:" in done.err and "required:" in done.err
    assert files(vault) == before


def test_a_record_level_refusal_has_no_kind_of_the_closed_set_and_says_so(run, vault):
    done = run(
        "waiver", "--vault", str(vault), "--constraint", "c", "--subject", "s", "--justification", "j",
        "--at", "2026-01-01T00:00:00+00:00", "--expires", "2025-01-01T00:00:00+00:00",
    )  # fmt: skip
    assert done.code == cmd.EXIT_REFUSED
    assert "refused [record]" in done.err and "later than `at`" in done.err


def test_a_status_outside_the_pairings_status_set_is_refused(run, vault):
    declared = Declaration(statuses=lambda subject: {"x", "y"})
    done = run(
        "status-change", "--vault", str(vault), "--subject", "a", "--to", "z", declaration=declared
    )
    assert done.code == cmd.EXIT_REFUSED
    assert "x, y" in done.err


def test_the_exit_codes_are_pinned():
    assert (
        cmd.EXIT_OK,
        cmd.EXIT_FINDING,
        cmd.EXIT_USAGE,
        cmd.EXIT_REFUSED,
        cmd.EXIT_STORE,
        cmd.EXIT_NO_STORE,
        cmd.EXIT_SINCE,
    ) == (0, 1, 2, 3, 4, 5, 6)


def test_the_usage_text_lists_every_exit_status(run):
    text = run("--help").out
    for status in range(7):
        assert re.search(rf"^\s+{status}\s+\S", text, re.MULTILINE), status
    assert "no store" in text and "--since" in text


def test_an_altered_store_stops_an_append_with_a_store_error_not_a_trace(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a")
    (path,) = [p for p in default_directory(vault).glob("*.ttl")]
    path.write_text(path.read_text().replace('"a"', '"b"'), encoding="utf-8")
    done = run("status-change", "--vault", str(vault), "--subject", "c", "--to", "s1")
    assert done.code == cmd.EXIT_STORE
    assert "store error" in done.err and "Traceback" not in done.err


@pytest.mark.parametrize("altered", [False, True], ids=["unaltered", "altered"])
@pytest.mark.parametrize("kind", KINDS.names())
def test_every_append_verifies_the_store_first_so_an_altered_store_stops_every_kind(
    run, vault, kind, altered
):
    run("sign-off", "--vault", str(vault), "--over", "victim")
    argv = example(
        kind, vault
    )  # a participation needs its sign-off held: made before the alteration
    (victim,) = [
        p for p in default_directory(vault).glob("*.ttl") if '"victim"' in p.read_text("utf-8")
    ]
    if altered:
        text = victim.read_text("utf-8").replace('"victim"', '"other"')
        victim.write_text(text, encoding="utf-8")
    before = files(vault)
    done = run(*argv, "--vault", str(vault))
    if altered:
        assert done.code == cmd.EXIT_STORE, done.out
        assert done.err.startswith("store error:") and "Traceback" not in done.err
        assert done.out == "" and files(vault) == before
    else:
        assert done.code == 0, done.err
        assert done.out.startswith("appended ") and len(files(vault)) == len(before) + 1


# ------------------------------------------------------------------------- check


def test_check_on_a_clean_store_says_how_many_records_and_exits_zero(run, vault):
    run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    run("sign-off", "--vault", str(vault), "--over", "a")
    done = run("check", "--vault", str(vault))
    assert (done.code, done.out) == (0, "ok: 2 records\n")


def test_check_names_a_fork_with_its_fix_options_and_exits_one(run, vault, make_store):
    store = RecordStore(default_directory(vault), actor=lambda: "alice")
    store.status_change("a", "s1")
    make_fork(make_store, store, "a", "s2", "s3")
    done = run("check", "--vault", str(vault))
    assert done.code == cmd.EXIT_FINDING == 1
    assert "fork: a:" in done.out
    assert "fix: append-status-change-after-heads a" in done.out
    assert "ok:" not in done.out


def test_check_with_pages_names_the_page_whose_status_matches_no_record(run, vault, tmp_path):
    run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    pages = write_vault(tmp_path / "pages", {"a": "s9"})
    done = run("check", "--vault", str(vault), pages=FilePages(pages), initial="s0")
    assert done.code == 1
    assert "unrecorded-status: a:" in done.out
    assert "fix: record-status a (to s9)" in done.out
    assert "fix: restore-page-status a (to s1)" in done.out
    clean = run("check", "--vault", str(vault), pages={"a": "s1"}, initial="s0")
    assert clean.code == 0


def test_check_reports_an_altered_file_as_a_problem_and_exits_one(run, vault):
    run("sign-off", "--vault", str(vault), "--over", "a")
    (path,) = list(default_directory(vault).glob("*.ttl"))
    path.write_text(path.read_text().replace('"a"', '"b"'), encoding="utf-8")
    done = run("check", "--vault", str(vault))
    assert done.code == 1
    assert f"altered: {path.stem}" in done.out


def snapshot(vault: Path, to: Path) -> Path:
    shutil.copytree(default_directory(vault), to)
    return to


def test_check_since_an_earlier_copy_is_clean_when_only_records_were_added(run, vault, tmp_path):
    run("sign-off", "--vault", str(vault), "--over", "a")
    earlier = snapshot(vault, tmp_path / "earlier")
    run("sign-off", "--vault", str(vault), "--over", "b")
    done = run("check", "--vault", str(vault), "--since", str(earlier))
    assert (done.code, done.out) == (0, "ok: 2 records\n")


def test_check_since_names_a_removed_and_a_changed_record(run, vault, tmp_path):
    run("sign-off", "--vault", str(vault), "--over", "a")
    run("sign-off", "--vault", str(vault), "--over", "b")
    earlier = snapshot(vault, tmp_path / "earlier")
    gone, kept = sorted(default_directory(vault).glob("*.ttl"))
    gone.unlink()
    kept.write_text(kept.read_text() + "\n# edited\n", encoding="utf-8")
    done = run("check", "--vault", str(vault), "--since", str(earlier))
    assert done.code == 1
    assert f"since: removed: {gone.stem}" in done.out
    assert f"since: changed: {kept.stem}" in done.out


GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@x",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@x",
}


def git_in(vault: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=vault, env=GIT_ENV, check=True, capture_output=True)


def test_check_since_a_git_ref_reads_the_store_as_committed_at_that_ref_not_at_head(run, vault):
    git_in(vault, "init", "-q")
    run("sign-off", "--vault", str(vault), "--over", "a")
    git_in(vault, "add", "-A")
    git_in(vault, "commit", "-q", "-m", "one")
    git_in(vault, "tag", "had-the-record")
    (gone,) = default_directory(vault).glob("*.ttl")
    gone.unlink()
    git_in(vault, "add", "-A")
    git_in(vault, "commit", "-q", "-m", "two, with the record removed")

    def check(ref: str) -> Result:
        return run("check", "--vault", str(vault), "--since", ref, env=GIT_ENV)

    for earlier in ("had-the-record", "HEAD~1"):
        done = check(earlier)
        assert done.code == 1 and done.out.count("since:") == 1, earlier
        assert f"since: removed: {gone.stem}" in done.out
    assert check("HEAD").out == "ok: 0 records (empty store)\n"  # HEAD has already lost it


def test_check_since_a_working_tree_removal_is_seen_against_head(run, vault):
    git_in(vault, "init", "-q")
    run("sign-off", "--vault", str(vault), "--over", "a")
    git_in(vault, "add", "-A")
    git_in(vault, "commit", "-q", "-m", "one")
    (gone,) = default_directory(vault).glob("*.ttl")
    gone.unlink()
    done = run("check", "--vault", str(vault), "--since", "HEAD", env=GIT_ENV)
    assert done.code == 1 and f"since: removed: {gone.stem}" in done.out


def test_a_since_that_begins_with_a_hyphen_is_never_taken_for_a_ref(run, vault):
    git_in(vault, "init", "-q")
    done = run("check", "--vault", str(vault), "--since=-x", env=GIT_ENV)
    assert done.code == cmd.EXIT_SINCE and done.out == ""
    assert "'-x'" in done.err and "--since" in done.err


def test_since_a_git_ref_outside_a_git_repository_is_refused_with_its_own_code_and_no_output(
    run, vault, tmp_path
):
    env = {"GIT_CEILING_DIRECTORIES": str(tmp_path)}
    done = run("check", "--vault", str(vault), "--since", "HEAD", env=env)
    assert done.code == cmd.EXIT_SINCE == 6
    assert done.out == "" and "Traceback" not in done.err
    assert "[not-a-git-repository]" in done.err and "--since" in done.err
    assert "found:" in done.err and "required:" in done.err


def test_since_a_ref_that_does_not_exist_is_refused_with_its_own_code_and_no_output(run, vault):
    git_in(vault, "init", "-q")
    run("sign-off", "--vault", str(vault), "--over", "a")
    done = run("check", "--vault", str(vault), "--since", "no-such-ref", env=GIT_ENV)
    assert done.code == cmd.EXIT_SINCE
    assert done.out == "" and "Traceback" not in done.err
    assert "[no-such-ref]" in done.err and "'no-such-ref'" in done.err


@pytest.fixture
def committed(run, vault):
    git_in(vault, "init", "-q")
    run("sign-off", "--vault", str(vault), "--over", "a")
    git_in(vault, "add", "-A")
    git_in(vault, "commit", "-q", "-m", "one")
    return vault


def failing(monkeypatch, word: str) -> None:
    """Make every git call whose arguments hold `word` fail with status 1 (the others run for real)."""
    real = subprocess.run

    def fake(argv, *args, **kwargs):
        if word in argv:
            return subprocess.CompletedProcess(argv, 1, b"", b"fatal: stubbed failure")
        return real(argv, *args, **kwargs)

    monkeypatch.setattr(cmd.subprocess, "run", fake)


def refused_since(done: Result, cause: str) -> None:
    assert done.code == cmd.EXIT_SINCE and done.out == "", done
    assert done.err.startswith(f"unusable `--since` [{cause}]: found:"), done.err
    assert "Traceback" not in done.err and done.err.count("\n") == 1


def test_since_with_no_git_to_run_is_refused_as_git_unavailable(run, committed, tmp_path):
    nowhere = tmp_path / "empty-path"
    nowhere.mkdir()
    done = run("check", "--vault", str(committed), "--since", "HEAD", env={"PATH": str(nowhere)})
    refused_since(done, "git-unavailable")


def test_since_when_git_cannot_list_the_store_at_the_ref_is_refused_as_git_failed(
    run, committed, monkeypatch
):
    failing(monkeypatch, "ls-tree")
    done = run("check", "--vault", str(committed), "--since", "HEAD", env=GIT_ENV)
    refused_since(done, "git-failed")
    assert "could not be listed" in done.err


def test_since_when_git_cannot_read_a_record_at_the_ref_is_refused_as_git_failed(
    run, committed, monkeypatch
):
    failing(monkeypatch, "show")
    done = run("check", "--vault", str(committed), "--since", "HEAD", env=GIT_ENV)
    refused_since(done, "git-failed")
    assert "could not be read" in done.err


def test_a_ref_in_a_repository_with_no_commit_is_the_same_refusal(run, vault):
    git_in(vault, "init", "-q")
    done = run("check", "--vault", str(vault), "--since", "HEAD", env=GIT_ENV)
    assert done.code == cmd.EXIT_SINCE and done.out == ""


# ------------------------------------------------------------------------- the process


def test_python_dash_m_byoo_records_runs_init_append_and_check(tmp_path):
    root = tmp_path / "v"
    root.mkdir()
    env = {**os.environ, "BYOO_ACTOR": "proc", "GIT_CONFIG_GLOBAL": os.devnull}

    def go(*argv: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "byoo.records", *argv, "--vault", str(root)],
            env=env, capture_output=True, text=True, check=False, cwd=tmp_path,
        )  # fmt: skip

    assert go("init").returncode == 0
    done = go("waiver", "--constraint", "c", "--subject", "s", "--justification", "j")
    assert done.returncode == 0 and "Waiver" in done.stdout
    assert go("check").stdout == "ok: 1 record\n"
    refused = go(
        "waiver", "--constraint", "c", "--subject", "s", "--justification", "j", "--at", "garbage"
    )
    assert refused.returncode == 3 and "refused" in refused.stderr
    assert go("--help").returncode == 0


def test_check_since_a_copy_that_held_records_reports_them_removed_when_there_is_no_store(
    run, vault, tmp_path
):
    run("sign-off", "--vault", str(vault), "--over", "a")
    earlier = snapshot(vault, tmp_path / "earlier")
    bare = tmp_path / "bare"
    bare.mkdir()
    done = run("check", "--vault", str(bare), "--since", str(earlier))
    assert done.code == cmd.EXIT_NO_STORE and done.out.count("since: removed: ") == 1
    assert done.out.startswith("no records store has been initialised in ")
    assert list(bare.iterdir()) == []


def test_a_status_change_under_the_new_name_of_a_carries_renaming_follows_the_old_head(run, vault):
    run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    run("renaming", "--vault", str(vault), "--from", "a", "--to", "b", "--how", "carries")
    moved = run(
        "status-change", "--vault", str(vault), "--subject", "b", "--to", "s2", "--from", "s1"
    )
    assert moved.code == 0, moved.err
    old, _renaming, new = sorted(store_of(vault).records(), key=lambda r: r["at"])
    assert new["after"] == (old.id,) and new["from"] == "s1"
    assert run("check", "--vault", str(vault)).code == 0


def test_a_how_outside_the_two_ways_is_a_usage_error(run, vault):
    done = run("renaming", "--vault", str(vault), "--from", "a", "--to", "b", "--how", "melds")
    assert done.code == cmd.EXIT_USAGE and "carries" in done.err and "retires" in done.err


# ------------------------------------------------------------------------- --from, initial, usage names


@pytest.fixture
def from_spy(monkeypatch):
    """What the command hands `RecordStore.status_change` as `from_` (the call still goes through)."""
    seen: list[object] = []
    real = RecordStore.status_change

    def spy(self, subject, to, *, from_=None, **rest):
        seen.append(from_)
        return real(self, subject, to, from_=from_, **rest)

    monkeypatch.setattr(RecordStore, "status_change", spy)
    return seen


def test_a_status_change_passes_the_from_it_is_given_to_the_store_and_records_it(
    run, vault, from_spy
):
    run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    done = run(
        "status-change", "--vault", str(vault), "--subject", "a", "--to", "s2", "--from", "s1"
    )
    assert done.code == 0, done.err
    assert from_spy == [None, "s1"]
    assert store_of(vault).records()[1]["from"] == "s1"


def test_a_first_status_change_needs_no_from_and_passes_none(run, vault, from_spy):
    done = run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    assert done.code == 0 and from_spy == [None]
    (first,) = store_of(vault).records()
    assert "from" not in first.fields


def test_a_status_change_after_a_head_with_no_from_is_refused_as_from_missing(run, vault):
    run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    before = files(vault)
    done = run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s2")
    assert done.code == cmd.EXIT_REFUSED and done.out == ""
    assert "refused [not-admissible, from-missing]" in done.err
    assert files(vault) == before


def test_a_status_change_with_a_from_that_is_not_the_head_is_refused_as_from_not_head(run, vault):
    run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    before = files(vault)
    done = run(
        "status-change", "--vault", str(vault), "--subject", "a", "--to", "s2", "--from", "s0"
    )
    assert done.code == cmd.EXIT_REFUSED and done.out == ""
    assert "refused [not-admissible, from-not-head]" in done.err
    assert files(vault) == before


def test_a_status_change_with_the_correct_from_is_appended_and_records_it(run, vault):
    run("status-change", "--vault", str(vault), "--subject", "a", "--to", "s1")
    done = run(
        "status-change", "--vault", str(vault), "--subject", "a", "--to", "s2", "--from", "s1"
    )
    assert done.code == 0, done.err
    assert [r["to"] for r in store_of(vault).records()] == ["s1", "s2"]
    assert store_of(vault).records()[1]["from"] == "s1"


def test_the_usage_text_of_status_change_says_from_is_required_except_for_a_first_record(run):
    done = run("status-change", "--help")
    assert done.code == 0
    text = " ".join(done.out.split())
    assert "required unless this is the subject's first record" in text


def test_check_judges_a_page_with_no_record_against_the_initial_status_through_the_command(
    run, vault
):
    pages = {"fresh": "s9", "right": "s0"}
    done = run("check", "--vault", str(vault), pages=pages, initial="s0")
    assert done.code == 1
    assert "unrecorded-status: fresh:" in done.out and "right" not in done.out
    assert "fix: restore-page-status fresh (to s0)" in done.out
    # a per-page initial status (a function of the name) is honoured too
    by_name = run(
        "check",
        "--vault",
        str(vault),
        pages=pages,
        initial=lambda n: "s9" if n == "fresh" else "s0",
    )
    assert (by_name.code, by_name.out) == (0, "ok: 0 records (empty store)\n")
    # with no initial status declared, a page with no record is not judged
    assert run("check", "--vault", str(vault), pages=pages).code == 0
    api = cmd.check_store(vault, pages=pages, initial="s0")
    assert [f.subject for f in api.findings] == ["fresh"]


def test_the_usage_text_names_each_flags_value_by_what_it_is_not_by_the_internal_name(run):
    assert "FIELD" not in run("--help").out
    done = run("status-change", "--help")
    assert done.code == 0 and "FIELD" not in done.out
    for flag in ("--actor ACTOR", "--at TIME", "--subject SUBJECT", "--to TO", "--from FROM"):
        assert flag in done.out, flag
    check_usage = run("check", "--help").out
    assert "--since SOURCE" in check_usage and "--vault VAULT" in check_usage
