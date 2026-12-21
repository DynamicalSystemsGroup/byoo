"""The remaining literal status reads in SCAT's source follow the process instance (R-10; the by-status move).

Four places named the top status (`done`) or the status a page is reopened to (`draft`) as literals:

1. the detect reader `narratives_done` counted the narratives whose status equals `"done"`;
2. the refusal of `record_statement` and its kin said "the narrative is `done`" and told the coder to go through `draft`;
3. `where_used` listed the narratives whose status equals `"done"` and wrote the same two words in its note;
4. the shared fix builders `fixes.set_status` and `text.set_status_cmd` defaulted the status they name to `"draft"`.

They now read the top status from the process instance (`instance.TOP`) and the reopened status from the admissibility
table (`coupling.reopened`), as the edge operations and `set-status` do. Each test plants a process instance that names
those statuses differently and shows the place follows it. SCAT's own tests (output byte for byte) are unchanged: the
instance SCAT declares gives the words it always gave.

It runs in the root environment with the workspace installed (`uv run --frozen --all-packages pytest`).
"""

import shutil
from pathlib import Path

import pytest
import scat_tools
from scat_tools import coupling
from scat_tools.checks import fixes, text
from scat_tools.process import instance
from scat_tools.process.readers import narratives_done

EXAMPLES = Path(scat_tools.__file__).parents[2] / "contracts" / "examples"
LENDING_DESK = "narrative/saturday-at-the-lending-desk.md"


@pytest.fixture
def vault(tmp_path):
    """SCAT's example vault reduced to the one narrative, set to the status given; its check has no errors."""

    def make(status: str = "done"):
        root = tmp_path / "v"
        shutil.copytree(EXAMPLES, root, dirs_exist_ok=True)
        for p in (root / "narrative").glob("*.md"):
            if p.name != Path(LENDING_DESK).name:
                p.unlink()
        page = root / LENDING_DESK
        page.write_text(
            page.read_text(encoding="utf-8").replace("status: done", f"status: {status}", 1),
            encoding="utf-8",
        )
        return root

    return make


@pytest.fixture(autouse=True)
def scats_instance_first():
    """The admissibility table is cached: build it from SCAT's own instance before any test plants another."""
    instance.admissibility.cache_clear()
    instance.admissibility()
    yield
    instance.admissibility.cache_clear()


@pytest.fixture
def instance_names(monkeypatch):
    """A process instance that names the top status `sealed` and reopens to the lowest status."""
    names = coupling.STATUSES.names
    real = instance.refuses_status
    monkeypatch.setattr(instance, "TOP", "sealed")
    monkeypatch.setattr(
        instance,
        "refuses_status",
        lambda a, s: real(a, s) or (a in instance.LOCKS and s == names[-2]),
    )
    coupling.reopened.cache_clear()
    yield "sealed", names[0]
    monkeypatch.undo()
    coupling.reopened.cache_clear()


# 1. the detect reader


def test_narratives_done_counts_the_narratives_at_the_instances_top_status(vault, monkeypatch):
    root = vault("draft")
    assert narratives_done(root)[0] is False  # `draft` is not the top of SCAT's instance
    monkeypatch.setattr(instance, "TOP", "draft")
    holds, detail = narratives_done(root)
    assert holds is True and detail.startswith("1 of 1 narratives draft;")


def test_narratives_done_is_unchanged_for_scats_instance(vault):
    root = vault("done")
    assert narratives_done(root) == (True, "1 of 1 narratives done; the check has 0 errors")


# 2. the refusal of the statement operations


def test_the_statement_refusal_names_the_instances_statuses(vault, instance_names):
    top, reopen = instance_names
    root = vault(coupling.STATUSES.names[-2])  # refused by the planted table
    r = scat_tools.record_statement(
        "saturday-at-the-lending-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    assert not r.ok
    (refusal,) = r.refused
    assert refusal.why == f"the narrative is `{top}`, so `record-statement` did not change it"
    assert refusal.fix == (
        f"the coder sets it to `{reopen}` first and to `{top}` again after: that is the coder's step"
    )


def test_the_statement_refusal_is_unchanged_for_scats_instance(vault):
    root = vault("done")
    r = scat_tools.record_statement(
        "saturday-at-the-lending-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    (refusal,) = r.refused
    assert refusal.why == "the narrative is `done`, so `record-statement` did not change it"
    assert refusal.fix == (
        "the coder sets it to `draft` first and to `done` again after: that is the coder's step"
    )


# 3. where-used


def test_where_used_does_not_list_a_narrative_below_the_instances_top(vault, instance_names):
    """The narrative is at `done`, SCAT's own top and the old literal; the planted top is `sealed`: it is below the
    instance's top, so no locked narrative is named. (A narrative at `draft` would pass on the literal too.)"""
    root = vault("done")
    plan = scat_tools.where_used("borrowers", root=root)
    assert plan.ok and not [n for n in plan.notes if "keep" in n]


def test_where_used_follows_the_instances_top_and_reopened_status(
    vault, monkeypatch, instance_names
):
    _, reopen = instance_names
    monkeypatch.setattr(instance, "TOP", coupling.STATUSES.names[-2])
    root = vault(coupling.STATUSES.names[-2])
    plan = scat_tools.where_used("borrowers", root=root)
    (note,) = [n for n in plan.notes if "keep" in n]
    top_now = coupling.STATUSES.names[-2]
    assert note == (
        f"merge and rename keep {top_now} narratives {top_now}; to edit a {top_now} narrative by hand, "
        f"set it to {reopen} first: saturday-at-the-lending-desk"
    )


def test_where_used_note_is_unchanged_for_scats_instance(vault):
    root = vault("done")
    plan = scat_tools.where_used("borrowers", root=root)
    assert (
        "merge and rename keep done narratives done; to edit a done narrative by hand, "
        "set it to draft first: saturday-at-the-lending-desk"
    ) in plan.notes


# 4. the shared fix builders


def test_the_fix_builders_default_to_the_reopened_status_of_the_instance(instance_names):
    _, reopen = instance_names
    cmd = fixes.set_status("x")
    assert cmd.argv == ("set-status", "x", reopen)
    assert cmd.repl == f'scat_tools.set_status("x", "{reopen}")'
    assert text.set_status_cmd("x") == fixes.phrase(cmd)
    assert f"`scat set-status x {reopen}`" in text.set_status_cmd("x")


def test_the_fix_builders_default_is_unchanged_for_scats_instance():
    assert fixes.set_status("x").argv == ("set-status", "x", "draft")
    assert text.set_status_cmd("x") == (
        '`scat set-status x draft` (REPL: `scat_tools.set_status("x", "draft")`)'
    )


def test_a_status_given_to_the_fix_builders_is_kept(instance_names):
    assert fixes.set_status("x", "done").argv == ("set-status", "x", "done")
    assert "`scat set-status x done`" in text.set_status_cmd("x", "done")


# 5. the statement functions the operations call, and the drawing's label


def test_record_refuses_a_narrative_at_the_instances_top_and_names_its_statuses(
    vault, instance_names
):
    from scat_tools import statements

    top, reopen = instance_names
    root = vault(top)
    got = statements.record(
        "saturday-at-the-lending-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    assert got["result"] == "refused"
    assert got["why"] == (
        f"the narrative is `{top}`; set it to `{reopen}` first, then to `{top}` again: "
        "that is the coder's step"
    )


def test_remove_refuses_a_narrative_at_the_instances_top(vault, instance_names):
    from scat_tools import statements

    top, _ = instance_names
    root = vault(top)
    got = statements.remove("saturday-at-the-lending-desk", 1, root=root)
    assert got == {
        "result": "refused",
        "why": f"the narrative is `{top}`; changing it is the coder's step",
    }


def test_the_statement_functions_are_unchanged_for_scats_instance(vault):
    from scat_tools import statements

    root = vault("done")
    got = statements.record(
        "saturday-at-the-lending-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    assert got["why"] == (
        "the narrative is `done`; set it to `draft` first, then to `done` again: that is the coder's step"
    )
    assert statements.remove("saturday-at-the-lending-desk", 1, root=root)["why"] == (
        "the narrative is `done`; changing it is the coder's step"
    )


def test_the_drawing_leaves_the_instances_top_status_unlabelled(monkeypatch):
    from scat_tools import draw

    assert draw._label({"name": "n", "status": "done"}) == "n"
    assert draw._label({"name": "n", "status": "draft"}) == "n (draft)"
    monkeypatch.setattr(instance, "TOP", "draft")
    assert draw._label({"name": "n", "status": "draft"}) == "n"
    assert draw._label({"name": "n", "status": "done"}) == "n (done)"


# 6. merge and rename name the status a narrative stays at


@pytest.fixture
def draft_is_top(monkeypatch):
    """A process instance whose top status is `draft`, and whose merge and rename keep a `draft` narrative as it is."""
    monkeypatch.setattr(instance, "TOP", "draft")
    monkeypatch.setattr(instance, "keeps_status", lambda action, status: status == "draft")


@pytest.mark.parametrize(
    ("call", "text"),
    [
        (
            lambda root: scat_tools.merge("borrowers", "volunteer-staff", plan=True, root=root),
            "merge",
        ),
        (lambda root: scat_tools.rename("borrowers", "lenders", plan=True, root=root), "rename"),
    ],
    ids=["merge", "rename"],
)
def test_merge_and_rename_name_the_instances_top_status(vault, draft_is_top, call, text):
    root = vault("draft")
    result = call(root)
    assert result.ok, str(result)
    assert result.done_narratives == ("saturday-at-the-lending-desk",)
    assert "1 `draft` narrative (they stay `draft`): saturday-at-the-lending-desk" in str(result)
    assert "a `draft` narrative whose text changes stays `draft`: read it again" in str(result)


@pytest.mark.parametrize(
    "call",
    [
        lambda root: scat_tools.merge("borrowers", "volunteer-staff", plan=True, root=root),
        lambda root: scat_tools.rename("borrowers", "lenders", plan=True, root=root),
    ],
    ids=["merge", "rename"],
)
def test_merge_and_rename_text_is_unchanged_for_scats_instance(vault, call):
    result = call(vault("done"))
    assert result.ok, str(result)
    assert "1 `done` narrative (they stay `done`): saturday-at-the-lending-desk" in str(result)
    assert "a `done` narrative whose text changes stays `done`: read it again" in str(result)


# 7. the skeleton of a new page is born with the process instance's initial status


def test_the_new_page_skeleton_carries_the_initial_status_of_the_instance(monkeypatch):
    from scat_tools.ops.stub import stub_text

    assert stub_text("concern", "A") == '---\ntype: concern\nstatus: stub\ntitle: "A"\n---\n'
    monkeypatch.setattr(coupling, "INITIAL", coupling.STATUSES.names[1])
    assert stub_text("concern", "A") == (
        f'---\ntype: concern\nstatus: {coupling.STATUSES.names[1]}\ntitle: "A"\n---\n'
    )
