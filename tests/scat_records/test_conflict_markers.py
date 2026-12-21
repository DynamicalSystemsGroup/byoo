"""A page whose frontmatter holds git conflict markers is reported as a named finding (WP5d-U7, the ACE's
requirement of 20 Dec 2026, 20:50, item 2).

SCAT's own check does catch such a page (`SCAT-FM-PARSE`: markers break the YAML), but its message is the
parser's and does not say what happened. The first test pins what SCAT says today, exactly; the others test the
status-specific name the adapter's reconciliation gives (`conflict-markers`)."""

from __future__ import annotations

import io

from adoptkit import adopted
from scat_tools import records
from scat_tools.checks import check_vault
from scat_tools.vault import read_vault

PAGE = "quick-checkout"
CONFLICTED = (
    "---\n"
    "type: concern\n"
    "<<<<<<< HEAD\n"
    "status: draft\n"
    "=======\n"
    "status: done\n"
    ">>>>>>> other-clone\n"
    'title: "Quick checkout"\n'
    'description: "Borrowers want to leave with a tool in a minute."\n'
    "---\n"
)


def conflict(root, text=CONFLICTED):
    (root / "concern" / f"{PAGE}.md").write_text(text, encoding="utf-8", newline="")


def test_scat_check_stops_at_the_page_with_the_parser_message_and_does_not_say_conflict(examples):
    conflict(examples)
    problems = [p for p in check_vault(read_vault(examples)).problems if PAGE in p.file]
    (found,) = problems
    assert (found.rule, found.severity, found.file, found.where) == (
        "SCAT-FM-PARSE",
        "error",
        f"concern/{PAGE}.md",
        "frontmatter",
    )
    assert found.what == "could not find expected ':'"
    assert "conflict" not in found.what.lower()  # why the adapter names it


def test_the_reconciliation_names_the_conflict_markers_and_the_lines(examples, ticker):
    adopted(examples, ticker)
    conflict(examples)
    (finding,) = records.reconcile(
        examples
    )  # no orphan-record, no unrecorded-status: the page is not judged
    assert (finding.kind, finding.subject) == ("conflict-markers", PAGE)
    assert finding.found == f"git conflict markers at line 3, 5, 7 of concern/{PAGE}.md"
    assert finding.where == f"page concern/{PAGE}.md, frontmatter"
    assert "no `<<<<<<<`, `=======` or `>>>>>>>` line" in finding.required
    assert [(f.action, f.subject) for f in finding.fix] == [("resolve-conflict", PAGE)]
    assert finding.as_data()["kind"] == "conflict-markers"
    assert finding.message.startswith(f"conflict-markers: {PAGE}: found: git conflict markers")


def test_the_markers_are_found_with_windows_line_endings(examples, ticker):
    adopted(examples, ticker)
    conflict(examples, CONFLICTED.replace("\n", "\r\n"))
    (finding,) = records.reconcile(examples)
    assert finding.kind == "conflict-markers" and "line 3, 5, 7" in finding.found


def test_markers_in_the_body_are_not_the_frontmatter_s(examples, ticker):
    adopted(examples, ticker)
    page = examples / "concern" / f"{PAGE}.md"
    page.write_text(
        page.read_text() + "\n<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", encoding="utf-8"
    )
    assert records.reconcile(examples) == ()


def test_the_finding_is_made_only_in_a_vault_with_a_store(examples):
    conflict(examples)
    assert records.reconcile(examples) == ()
    assert not (examples / ".byoo").exists()


def test_the_entry_a_person_runs_prints_the_finding_and_fails(examples, ticker):
    adopted(examples, ticker)
    conflict(examples)
    out, err = io.StringIO(), io.StringIO()
    assert records.main(["check", "--vault", str(examples)], stdout=out, stderr=err) == 1
    text = out.getvalue()
    assert f"conflict-markers: {PAGE}: found: git conflict markers at line 3, 5, 7" in text
    assert f"  fix: resolve-conflict {PAGE}" in text and "ok:" not in text


def test_bare_markers_with_no_label_are_found_with_windows_line_endings(examples, ticker):
    """`<<<<<<<` and `>>>>>>>` with nothing after them, each line ending in CR LF."""
    adopted(examples, ticker)
    bare = CONFLICTED.replace("<<<<<<< HEAD", "<<<<<<<").replace(">>>>>>> other-clone", ">>>>>>>")
    conflict(examples, bare.replace("\n", "\r\n"))
    (finding,) = records.reconcile(examples)
    assert finding.kind == "conflict-markers" and "line 3, 5, 7" in finding.found
