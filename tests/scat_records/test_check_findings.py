"""SCAT's one new check, `SCAT-RECORDS` (R-7, WP5d OD2): in a vault with a store, `scat check` names each place
where the pages and the records disagree, under one rule id, a warning, with the page or the records named, what
was found, what is required, and the fix options as data. Each finding is made on a scratch copy of a sample
vault; each fix is applied and the finding is gone."""

from __future__ import annotations

import shlex
import shutil

from adoptkit import ACTOR, Ticker, adopted, page_at
from scat_tools import records
from scat_tools.checks import check_page, check_vault
from scat_tools.checks.problem import REGISTRY, SEVERITY
from scat_tools.vault import read_vault

RULE = "SCAT-RECORDS"
STORE = ".byoo/records"


def ours(root, page=None):
    vault = read_vault(root)
    report = check_vault(vault) if page is None else check_page(vault, page)
    return [p for p in report.problems if p.rule == RULE]


def path_of(root, name) -> str:
    return next(p.path for p in read_vault(root).pages if p.name == name)


def edit_status(root, name, old, new):
    page = root / path_of(root, name)
    page.write_text(page.read_text().replace(f"status: {old}", f"status: {new}"), encoding="utf-8")


def command_of(option) -> list[str]:
    """The words of the `python -m scat_tools.records ...` command in an option's text, after the module."""
    words = shlex.split(option.text.split("`")[1])
    assert words[:3] == ["python", "-m", "scat_tools.records"]
    return words[3:]


# ------------------------------------------------------------------------------------ the rule itself


def test_the_rule_is_declared_a_warning_with_no_status_behaviour():
    from scat_tools import coupling

    rule = REGISTRY.rules[RULE] if hasattr(REGISTRY, "rules") else None
    assert SEVERITY[RULE] == "warning"  # a fixed tier, not the marker of a rule graded by status
    assert RULE not in coupling.LADDERED
    assert rule is not None and (rule.kind, rule.tier, rule.sense) == (
        "exception",
        "warning",
        "soft",
    )


# ------------------------------------------------------------------------------------ (a) a status with no record


def test_a_hand_edit_of_status_is_an_unrecorded_status_naming_the_page(examples, ticker):
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    edit_status(examples, name, "done", "draft")
    (p,) = ours(examples)
    assert (p.severity, p.file) == ("warning", path_of(examples, name))
    assert p.where == "field `status`" and p.field == "status"
    assert p.line == read_vault(examples).by_name[name][0].field_lines["status"]
    assert p.what.startswith("unrecorded-status: ")
    assert "draft" in p.what and "done" in p.what  # what was found, what is required
    assert p.what.count("required:") == 1


def test_the_finding_is_given_at_page_scope_for_that_page_only(examples, ticker):
    adopted(examples, ticker)
    name, other = page_at(examples, "done", "concern"), "quick-checkout"
    edit_status(examples, name, "done", "draft")
    assert len(ours(examples, name)) == 1
    other = next(
        p.name for p in read_vault(examples).pages if p.name != name and p.type == "concern"
    )
    assert ours(examples, other) == []


def test_unrecorded_status_offers_the_edit_as_data_and_the_command_as_text(examples, ticker):
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    edit_status(examples, name, "done", "draft")
    (p,) = ours(examples)
    kinds = [o.kind for o in p.fix_data.options]
    assert p.fix_data.kind == "options" and kinds == ["manual", "exact"]
    manual, exact = p.fix_data.options
    (edit,) = exact.edits
    assert (edit.action, edit.file, edit.field, edit.value) == (
        "set-field",
        p.file,
        "status",
        "done",
    )
    words = command_of(manual)
    assert words[0] == "status-change" and words[words.index("--subject") + 1] == name
    assert words[words.index("--from") + 1] == "done" and words[words.index("--to") + 1] == "draft"
    assert str(examples) in manual.text


def test_the_page_edit_clears_the_finding(examples, ticker):
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    edit_status(examples, name, "done", "draft")
    (p,) = ours(examples)
    (edit,) = p.fix_data.options[1].edits
    edit_status(examples, name, "draft", edit.value)
    assert ours(examples) == []


def test_the_record_command_clears_the_finding(examples, ticker):
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    edit_status(examples, name, "done", "draft")
    (p,) = ours(examples)
    words = command_of(p.fix_data.options[0])
    assert records.main([*words, "--actor", ACTOR]) == 0
    assert ours(examples) == []


def test_a_page_above_the_initial_status_with_no_record_is_named_with_the_initial_status(
    examples, ticker
):
    """No status change held: the required status is the initial one, and the command has no `--from`."""
    adopted(examples, ticker)
    name = page_at(examples, "stub")
    edit_status(examples, name, "stub", "draft")
    (p,) = ours(examples)
    assert "stub" in p.what and "initial status" in p.what
    manual, exact = p.fix_data.options
    assert exact.edits[0].value == "stub"
    assert "--from" not in command_of(manual)


# ------------------------------------------------------------------------------------ (b) a record with no page


def test_a_page_file_renamed_by_hand_is_an_orphan_record_and_an_unrecorded_status(examples, ticker):
    adopted(examples, ticker)
    old = page_at(examples, "done", "concern")
    path = examples / path_of(examples, old)
    path.rename(path.with_name("renamed-by-hand.md"))
    found = {p.what.split(":")[0]: p for p in ours(examples)}
    assert set(found) == {"orphan-record", "unrecorded-status"}
    orphan = found["orphan-record"]
    assert (orphan.file, orphan.severity) == (STORE, "warning")
    assert old in orphan.where and old in orphan.what
    assert found["unrecorded-status"].file == "concern/renamed-by-hand.md"
    kinds = [o.kind for o in orphan.fix_data.options]
    assert kinds == ["manual", "manual"]


def test_a_renaming_record_clears_the_orphan_and_the_unrecorded_status(examples, ticker):
    adopted(examples, ticker)
    old = page_at(examples, "done", "concern")
    path = examples / path_of(examples, old)
    path.rename(path.with_name("renamed-by-hand.md"))
    orphan = next(p for p in ours(examples) if p.what.startswith("orphan-record"))
    words = command_of(orphan.fix_data.options[0])
    assert words[0] == "renaming" and words[words.index("--from") + 1] == old
    assert (
        words[words.index("--to") + 1] == "<new-page-name>"
    )  # the new name is the author's to fill
    words[words.index("--to") + 1] = "renamed-by-hand"
    assert records.main([*words, "--actor", ACTOR]) == 0
    assert ours(examples) == []


def test_restoring_the_page_clears_the_orphan(examples, ticker):
    adopted(examples, ticker)
    old = page_at(examples, "done", "concern")
    path = examples / path_of(examples, old)
    path.rename(path.with_name("renamed-by-hand.md"))
    (examples / "concern" / "renamed-by-hand.md").rename(path)
    assert ours(examples) == []


# ------------------------------------------------------------------------------------ (c) a fork


def make_a_fork(examples, tmp_path):
    clone = tmp_path / "clone"
    shutil.copytree(examples, clone)
    records.adopt(examples, actor=ACTOR, clock=Ticker("2026-12-21T10:00:00+00:00"))
    records.adopt(clone, actor="other", clock=Ticker("2026-12-21T11:00:00+00:00"))
    for path in records.store_path(clone).glob("*.ttl"):
        shutil.copy(path, records.store_path(examples) / path.name)


def test_two_heads_are_a_fork_naming_the_page_even_when_the_page_agrees(examples, tmp_path):
    make_a_fork(examples, tmp_path)
    found = ours(examples)
    above = {p.name for p in read_vault(examples).pages if p.status != "stub"}
    assert found and {p.what.split(":")[0] for p in found} == {"fork"}
    assert {p.file for p in found} == {path_of(examples, n) for n in above}
    p = found[0]
    assert (p.severity, p.where) == ("warning", "the record history")
    assert "2 heads" in p.what and "required: one head" in p.what
    (only,) = p.fix_data.options
    assert only.kind == "manual"


def test_one_status_change_after_the_heads_clears_each_fork(examples, tmp_path):
    make_a_fork(examples, tmp_path)
    for p in ours(examples):
        words = command_of(p.fix_data.options[0])
        assert words[0] == "status-change" and "--from" in words and "--to" in words
        assert records.main([*words, "--actor", ACTOR]) == 0
    assert ours(examples) == []


# ------------------------------------------------------------------------------------ typed findings of the adapter


def test_conflict_markers_are_named_beside_the_parser_error(examples, ticker):
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    path = examples / path_of(examples, name)
    text = path.read_text().replace(
        "status: done\n", "<<<<<<< HEAD\nstatus: draft\n=======\nstatus: done\n>>>>>>> other\n"
    )
    path.write_text(text, encoding="utf-8")
    (p,) = ours(examples)
    assert (p.severity, p.file, p.where) == ("warning", path_of(examples, name), "frontmatter")
    assert p.what.startswith("conflict-markers: git conflict markers at line 3, 5, 7")
    (only,) = p.fix_data.options
    assert only.kind == "manual" and "<<<<<<<" in only.text
    parse = [q for q in check_vault(read_vault(examples)).problems if q.rule == "SCAT-FM-PARSE"]
    assert len(parse) == 1  # SCAT's own error is as it was


def test_an_altered_record_is_a_store_error_finding_and_the_check_still_runs(examples, ticker):
    adopted(examples, ticker)
    some = min(records.store_path(examples).glob("*.ttl"))
    some.write_text(some.read_text().replace("adopted", "tampered"), encoding="utf-8")
    (p,) = ours(examples)
    assert (p.severity, p.file) == ("warning", STORE)
    assert p.what.startswith("store-error: ")
    (only,) = p.fix_data.options
    assert only.kind == "manual"
    assert len(check_vault(read_vault(examples)).problems) >= 1


# ------------------------------------------------------------------------------------ silent where it should be


def test_a_clean_adopted_vault_has_no_finding_at_any_scope(sample, ticker):
    for root in sample.roots:
        records.adopt(root, actor=ACTOR, clock=ticker)
        assert ours(root) == []
        for page in read_vault(root).pages[:5]:
            assert ours(root, page) == []


def test_each_vault_of_node_pages_is_judged_by_its_own_store(sample, ticker):
    """A page of one sub-vault is not an orphan of another's store: each vault root has its own."""
    for root in sample.roots:
        records.adopt(root, actor=ACTOR, clock=ticker)
    for root in sample.roots:
        assert ours(root) == []
