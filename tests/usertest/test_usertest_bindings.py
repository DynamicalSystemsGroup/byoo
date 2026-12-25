"""The user-test runs' own identities on the disposable form, read only when the run harness asks for them.

WP6e's hosted runs bind identities the shipped form does not (earlier identities in a seed, a second agent, the
maker's instance). They are in `deploy/disposable/operator/bindings-usertest.json`, each a test identity, and
the form reads that file only under the flag `BYOO_DISPOSABLE_USERTEST=1`, given to `up.sh` by the run harness:
`up.sh` then writes a throwaway bearer for each of its subjects too, marks the run's bearer file as a user-test
run (`"usertest": true`), writes the run's binding file (the form's committed rows and the file's rows) in the
runtime folder and lays `compose.walker.yaml` over the form, which points the service at it. The hook names the
file's subjects, each marked, only for a bearer file so marked. Without the flag the form is the one shipped.

The file's rows are not typed here: each is derived from the E-1 identity table of a hosted run record under
`work-packages/WP6e-runs/pass-1/` (the instance from the record's form, or its installed pairing), less the
rows the shipped binding file already holds and less an identity the record says is not bound. A row no record
names, or a record's identity the file does not bind, fails.
"""

from __future__ import annotations

import importlib
import json
import re
import sys
from pathlib import Path

import pytest
from byoo_surface.mcp import settings as config
from test_walker_identity import (
    ENTRIES,
    NAME,
    OPERATOR_DIR,
    ROLE,
    ROOT,
    TESTS_SUBJECTS,
    digested,
    rows_of,
    upped,
    walked,
)

USERTEST = OPERATOR_DIR / "bindings-usertest.json"
RECORDS = ROOT / "work-packages" / "WP6e-runs" / "pass-1"
FLAG = {"BYOO_DISPOSABLE_USERTEST": "1"}


def derived(records: Path, shipped: list[dict]) -> list[dict]:
    """The run identities the hosted run records under `records` bind and `shipped` does not, as rows."""
    held = {(r["instance"], r["subject"]) for r in shipped}
    out: dict[tuple[str, str], dict] = {}
    for record in sorted(records.glob("*.md")):
        text = record.read_text()
        form = re.search(r"^- Form: (.*)$", text, re.MULTILINE)
        if form is None or not re.search(r"\bhosted\b", form.group(1)):
            continue
        named = re.search(r"instance `?([a-z][a-z0-9-]*-1)\b", form.group(1))
        pairing = re.search(r"installed pairing `([a-z][a-z0-9-]*)`", text)
        assert named or pairing, f"{record.name}: a hosted run with no instance"
        instance = named.group(1) if named else f"{pairing.group(1)}-1"
        table = text.split("## E-1", 1)[1].split("\n## ", 1)[0]
        for line in table.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 5 or cells[0] == "id" or not re.fullmatch(r"[a-z][a-z0-9]*", cells[0]):
                continue
            subject, _kind, role, _class, client = cells
            if (instance, subject) in held or "not bound" in client:
                continue
            row = {
                "instance": instance,
                "subject": subject,
                "actor": subject.capitalize(),
                "role": role,
                "clients": [f"{subject}-client"],
                "test": True,
            }
            assert out.setdefault((instance, subject), row) == row, (record.name, row)
    return sorted(out.values(), key=lambda r: (r["instance"], r["subject"]))


def test_the_file_binds_exactly_the_run_identities_the_records_name():
    assert USERTEST.is_file(), f"{USERTEST}: missing"
    rows = sorted(rows_of(USERTEST), key=lambda r: (r["instance"], r["subject"]))
    assert rows == derived(RECORDS, rows_of(ENTRIES))


def test_the_derivation_takes_hosted_records_only_and_leaves_out_the_shipped_and_the_unbound(
    tmp_path,
):
    table = "| id | kind | role | class | client |\n|---|---|---|---|---|\n"
    hosted = (
        "- Form: hosted, the disposable form\n- Pairing: installed pairing `agentic-glossary`\n"
    )
    (tmp_path / "a.md").write_text(
        f"{hosted}\n## E-1 Identity\n\n{table}| ana | person | chief-engineer | s | x |\n"
        "| eli | agent | ace | machine | A2 |\n| a2 | agent | ace | machine | A2: not bound |\n\n## E-2\n"
        "| zed | agent | ace | machine | after E-1 |\n"
    )
    (tmp_path / "b.md").write_text(
        f"- Form: local\n\n## E-1\n\n{table}| lo | person | coder | s | local |\n"
    )
    (tmp_path / "c.md").write_text(
        f"- Form: the maker's own; the instance hosted, instance `maker-1`\n\n## E-1\n\n{table}"
        "| ana | person | ethnographer | s | M1 |\n"
    )
    shipped = [{"instance": "agentic-glossary-1", "subject": "ana"}]
    got = [(r["instance"], r["subject"], r["actor"], r["role"]) for r in derived(tmp_path, shipped)]
    assert got == [
        ("agentic-glossary-1", "eli", "Eli", "ace"),
        ("maker-1", "ana", "Ana", "ethnographer"),
    ]


def test_every_row_is_a_test_identity_through_its_own_client():
    assert USERTEST.is_file(), f"{USERTEST}: missing"
    for row in rows_of(USERTEST):
        assert row["test"] is True and row["clients"] == [f"{row['subject']}-client"], row


def test_without_the_flag_the_form_is_the_shipped_one(tmp_path):
    done, calls, run = upped(tmp_path, "--entries", "agentic-glossary")
    assert done.returncode == 0, done.stderr
    held = json.loads((run / "bearers.json").read_text())
    assert set(held) == {"audience", "bearers"}
    assert sorted(held["bearers"].values()) == sorted(TESTS_SUBJECTS)
    assert "compose.walker.yaml" not in calls and not (run / "bindings.json").exists()


def test_with_the_flag_up_makes_a_bearer_for_each_run_identity_and_binds_the_union(tmp_path):
    assert USERTEST.is_file(), f"{USERTEST}: missing"
    extra = rows_of(USERTEST)
    for argv, form in (
        (("--entries", "agentic-glossary"), ENTRIES),
        ((), OPERATOR_DIR / "bindings.json"),
    ):
        done, calls, run = upped(tmp_path, *argv, **FLAG)
        assert done.returncode == 0, done.stderr
        held = json.loads((run / "bearers.json").read_text())
        assert held["usertest"] is True
        subjects = sorted({*TESTS_SUBJECTS, *(r["subject"] for r in extra)})
        assert sorted(held["bearers"].values()) == subjects
        assert rows_of(run / "bindings.json") == [*rows_of(form), *extra], argv
        assert "compose.walker.yaml" in calls, calls


def test_with_the_flag_and_a_walker_one_row_only_is_not_a_test_identity(tmp_path):
    assert USERTEST.is_file(), f"{USERTEST}: missing"
    assert walked(tmp_path, NAME, ROLE, "agentic-glossary-1")[0].returncode == 0
    done, _, run = upped(tmp_path, "--entries", "agentic-glossary", **FLAG)
    assert done.returncode == 0, done.stderr
    rows = rows_of(run / "bindings.json")
    assert [r["actor"] for r in rows if r["test"] is not True] == [NAME]
    assert len(rows) == len(rows_of(ENTRIES)) + len(rows_of(USERTEST)) + 1


def test_up_refuses_a_flag_that_is_neither_set_nor_one(tmp_path):
    done, calls, _ = upped(tmp_path, "--entries", "ant", BYOO_DISPOSABLE_USERTEST="yes")
    assert done.returncode == 2 and "BYOO_DISPOSABLE_USERTEST" in done.stderr, done
    assert calls == ""


@pytest.fixture
def disposable(monkeypatch):
    """The operator module, imported afresh with no binding file named, given back afterwards."""
    monkeypatch.syspath_prepend(str(OPERATOR_DIR))
    monkeypatch.delitem(sys.modules, "byoo_disposable", raising=False)
    monkeypatch.delenv(config.BINDINGS_VARIABLE, raising=False)
    yield importlib.import_module("byoo_disposable")
    sys.modules.pop("byoo_disposable", None)


@pytest.fixture
def values(tmp_path):
    def made(usertest: bool) -> Path:
        path = tmp_path / "bearers.json"
        bearers = {f"b-{who}": who for who in ("ana", "cy", "dex", "eli")}
        held = {
            "audience": "aud",
            "bearers": digested(bearers),
            **({"usertest": True} if usertest else {}),
        }
        path.write_text(json.dumps(held))
        return path

    return made


def test_the_hook_names_the_run_identities_marked_and_only_in_a_user_test_run(disposable, values):
    assert USERTEST.is_file(), f"{USERTEST}: missing"
    subjects = sorted({r["subject"] for r in rows_of(USERTEST)} - set(TESTS_SUBJECTS))
    assert subjects, "no run identity of their own"
    flagged = disposable.hook_from(values(True))
    for who in subjects:
        got = flagged(f"b-{who}")
        assert got is not None and got.claim.marked and got.claim.client == f"{who}-client", who
    assert flagged("b-ana").claim.marked
    shipped = disposable.hook_from(values(False))
    assert [w for w in subjects if shipped(f"b-{w}") is not None] == []
    assert shipped("b-ana").claim.marked


# ---- what the texts say binds the maker's instance ------------------------------------------------------

MAKER = "maker-1"
README = ROOT / "deploy" / "README.md"
COMMITTED_FILES = sorted(OPERATOR_DIR.glob("bindings*.json"))


def binding_maker(path: Path) -> bool:
    return any(r["instance"] == MAKER for r in rows_of(path))


def maker_entry(tmp_path: Path) -> Path:
    """A folder in a registry entry's own form, as up.sh reads it (statically: nothing is imported)."""
    folder = tmp_path / "entry"
    (folder / "own").mkdir(parents=True)
    (folder / "own" / "__init__.py").write_text("BUNDLE = None\n")
    group = '[project.entry-points."byoo_surface.entries"]\n'
    (folder / "pyproject.toml").write_text(
        f'[project]\nname = "own"\n\n{group}own = "own:BUNDLE"\n'
    )
    return folder


def test_up_names_what_binds_the_maker_s_instance_with_and_without_the_flag(tmp_path):
    assert USERTEST.is_file(), f"{USERTEST}: missing"
    binders = [p.name for p in COMMITTED_FILES if binding_maker(p)]
    assert binders, "no committed file binds maker-1"
    entry = maker_entry(tmp_path)
    for flag in ({}, FLAG):
        done, _, _ = upped(tmp_path / str(bool(flag)), "--entry-folder", str(entry), **flag)
        assert done.returncode == 0, done.stderr
        (line,) = [w for w in done.stdout.splitlines() if f"instance {MAKER}" in w]
        if flag:  # the run's binding file, its maker-1 row from the file that holds one
            assert "run/bindings.json" in line and all(f"operator/{b}" in line for b in binders), (
                line
            )
            assert "ana" in line, line
        else:  # the entries form's file, which has no row for maker-1: no one is bound
            assert not binding_maker(ENTRIES) and "no one bound" in line, line
        for p in COMMITTED_FILES:  # a file with no row for maker-1 is never said to bind it
            if not binding_maker(p):
                assert f"bound by operator/{p.name}" not in line, line


def test_the_readme_and_up_s_usage_name_what_binds_the_maker_s_instance():
    paragraph = next(
        p for p in README.read_text().split("\n\n") if "--entry-folder DIR`, where" in p
    )
    header = (ROOT / "deploy" / "disposable" / "up.sh").read_text().split("set -euo pipefail")[0]
    usage = header.split("up.sh --entry-folder DIR", 1)[1].split("#   up.sh --help", 1)[0]
    for text in (paragraph, usage):
        assert "BYOO_DISPOSABLE_USERTEST" in text, text
        for p in COMMITTED_FILES:
            if binding_maker(p):
                assert p.name in text, (p.name, text)
            else:
                assert not re.search(rf"bound by `?operator/{re.escape(p.name)}", text), (
                    p.name,
                    text,
                )
