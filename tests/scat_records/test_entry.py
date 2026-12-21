"""The entry a person runs: `python -m scat_tools.records` (R-8, WP5d-U7; decision I4: no `scat records`)."""

from __future__ import annotations

import io
import subprocess
import sys

from adoptkit import ACTOR, tree
from scat_tools import records
from scat_tools.cli import main as scat_main


def run(*argv, **kwargs) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = records.main(list(argv), stdout=out, stderr=err, **kwargs)
    return code, out.getvalue(), err.getvalue()


def test_init_adopts_the_vault_and_a_second_run_says_it_found_the_store(examples):
    code, out, _ = run("init", "--vault", str(examples))
    assert code == 0 and out.startswith("initialised the store at ")
    assert "baseline status change(s) recorded" in out and "0 baseline" not in out
    code, out, _ = run("init", "--vault", str(examples))
    assert (
        code == 0 and out.startswith("found the store at ") and "0 baseline status change(s)" in out
    )


def test_init_reports_a_page_it_could_not_baseline(examples):
    page = examples / "concern" / "quick-checkout.md"
    page.write_text(page.read_text().replace("status: done", "status: wip"), encoding="utf-8")
    code, out, _ = run("init", "--vault", str(examples))
    assert code == 0 and "skipped quick-checkout: its status 'wip' is not one of" in out
    code, out, _ = run("check", "--vault", str(examples))
    assert code == 1 and "unrecorded-status: quick-checkout" in out


def test_check_is_clean_after_init_and_names_a_hand_edit_after_it(examples):
    run("init", "--vault", str(examples))
    code, out, _ = run("check", "--vault", str(examples))
    assert code == 0 and out.startswith("ok: ") and "records" in out
    page = examples / "concern" / "quick-checkout.md"
    page.write_text(page.read_text().replace("status: done", "status: draft"), encoding="utf-8")
    code, out, _ = run("check", "--vault", str(examples))
    assert code == 1
    assert (
        "unrecorded-status: quick-checkout" in out
        and "fix: record-status quick-checkout (to draft)" in out
    )


def test_check_on_a_vault_with_no_store_says_so_and_creates_nothing(examples):
    before = tree(examples)
    code, out, _ = run("check", "--vault", str(examples))
    assert code == 5 and "no records store has been initialised" in out
    assert tree(examples) == before


def test_the_other_subcommands_are_the_bases_with_scats_status_set(examples):
    run("init", "--vault", str(examples))
    code, out, _ = run(
        "status-change", "--vault", str(examples), "--subject", "later", "--to", "draft",
    )  # fmt: skip
    assert code == 0 and f"by {ACTOR} via env" in out
    code, _, err = run("status-change", "--vault", str(examples), "--subject", "x", "--to", "wip")
    assert code == 3 and "refused" in err and "wip" in err


def test_it_runs_as_a_module(examples):
    env_actor = {"BYOO_ACTOR": ACTOR, "PATH": ""}
    for argv in (["init"], ["check"]):
        done = subprocess.run(
            [sys.executable, "-m", "scat_tools.records", *argv, "--vault", str(examples)],
            capture_output=True,
            text=True,
            env=env_actor,
            check=False,
        )
        assert done.returncode == 0, done.stderr
    assert records.has_store(examples)


def test_there_is_no_scat_records_command():
    try:
        code = scat_main(["records", "init"])
    except SystemExit as stop:
        code = stop.code
    assert code != 0


def test_running_it_as_a_module_prints_no_runtime_warning(examples):
    """`-m scat_tools.records` must not find the module already imported (runpy would warn on stderr)."""
    for argv in (["--help"], ["init", "--vault", str(examples)]):
        done = subprocess.run(
            [sys.executable, "-W", "error::RuntimeWarning", "-m", "scat_tools.records", *argv],
            capture_output=True,
            text=True,
            env={"BYOO_ACTOR": ACTOR, "PATH": ""},
            check=False,
        )
        assert "RuntimeWarning" not in done.stderr, done.stderr
        assert done.returncode == 0, done.stderr
