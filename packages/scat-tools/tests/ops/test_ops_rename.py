"""WP44-G2, R2: rename moves a node page and rewrites every link and every table cell that names it."""

import re

import pytest
from mergeutil import MODES, copy_of, tree

import scat_tools

OLD, NEW = "data-retention", "record-keeping"


@pytest.fixture(params=MODES)
def vault(request, tmp_path):
    return copy_of(request.param, tmp_path)


def test_the_page_moves_and_every_link_and_cell_follows(vault):
    g0 = scat_tools.load(vault)
    r = scat_tools.rename(OLD, NEW, root=vault)
    assert r.ok, str(r)
    assert not (vault / f"concern/{OLD}.md").exists() and (vault / f"concern/{NEW}.md").exists()
    for p in vault.rglob("*.md"):
        text = p.read_text(encoding="utf-8")
        assert not re.search(rf"\[\[{OLD}(?![-\w])", text), p
    g1 = scat_tools.load(vault)
    old_edges = {
        (e.type, NEW if e.from_node == OLD else e.from_node, NEW if e.to_node == OLD else e.to_node)
        for e in g0.edges
    }
    assert {(e.type, e.from_node, e.to_node) for e in g1.edges} == old_edges
    assert not scat_tools.check(root=vault).errors


def test_the_title_is_kept_unless_asked(vault):
    page = vault / f"concern/{OLD}.md"
    title = next(
        ln for ln in page.read_text(encoding="utf-8").splitlines() if ln.startswith("title:")
    )
    assert scat_tools.rename(OLD, NEW, root=vault).ok
    new = (vault / f"concern/{NEW}.md").read_text(encoding="utf-8")
    assert title in new.splitlines()


def test_a_title_can_be_given(vault):
    assert scat_tools.rename(OLD, NEW, title="Record keeping", root=vault).ok
    assert 'title: "Record keeping"' in (vault / f"concern/{NEW}.md").read_text(encoding="utf-8")


def test_a_plan_writes_nothing_and_is_what_apply_does(vault):
    before = tree(vault)
    plan = scat_tools.rename(OLD, NEW, plan=True, root=vault)
    assert plan.ok and plan.plan and tree(vault) == before
    done = scat_tools.rename(OLD, NEW, root=vault)
    assert done.ok and not done.plan
    assert plan.changed == done.changed and plan.links_rewritten == done.links_rewritten
    assert plan.moved == done.moved == (f"concern/{OLD}.md", f"concern/{NEW}.md")


@pytest.mark.parametrize(
    "c,why",
    [
        ("data-retention-schedule", "already has this name"),  # taken: that is a merge
        ("Not Legal", "a-z"),
        (OLD, "already has this name"),
        ("", "empty"),
    ],
)
def test_a_name_that_is_taken_or_illegal_is_refused_and_nothing_is_written(vault, c, why):
    before = tree(vault)
    r = scat_tools.rename(OLD, c, root=vault)
    assert not r.ok and why in str(r), str(r)
    assert tree(vault) == before


def test_a_taken_name_points_to_merge(vault):
    r = scat_tools.rename(OLD, "data-retention-schedule", root=vault)
    assert "scat merge" in str(r)


@pytest.mark.parametrize("a", ["nobody", "weekly-digest-trial", 3])
def test_a_page_that_is_no_node_is_refused(vault, a):
    before = tree(vault)
    assert not scat_tools.rename(a, NEW, root=vault).ok
    assert tree(vault) == before


def test_a_contributor_page_cannot_be_renamed(tmp_path):
    root = copy_of("required", tmp_path)
    before = tree(root)
    r = scat_tools.rename("lab-member-a", NEW, root=root)
    assert not r.ok and "contributor" in str(r)
    assert tree(root) == before


def test_a_contributor_page_that_links_the_page_stops_the_rename(tmp_path):
    root = copy_of("required", tmp_path)
    page = root / "contributor" / "lab-member-a.md"
    page.write_text(page.read_text(encoding="utf-8") + f"\nSee [[{OLD}]].\n", encoding="utf-8")
    before = tree(root)
    r = scat_tools.rename(OLD, NEW, root=root)
    assert not r.ok and "contributor/lab-member-a.md" in str(r)
    assert tree(root) == before


def test_a_link_page_of_the_node_follows_it(tmp_path):
    root = copy_of("disallowed", tmp_path)
    g = scat_tools.load(root)
    nar = next(n for n in g.narratives if OLD in n.nodes)
    made = scat_tools.link_page(nar.name, OLD, root=root)
    assert made.ok, str(made)
    path = root / made.created[0]
    assert scat_tools.rename(OLD, NEW, root=root).ok
    assert f'node: "[[{NEW}]]"' in path.read_text(encoding="utf-8")
    assert not scat_tools.check(root=root).errors


def test_the_document_has_the_fields_the_schema_names(vault):
    d = scat_tools.rename(OLD, NEW, plan=True, root=vault).to_dict()
    assert d["operation"] == "rename" and d["plan"] is True
    assert d["moved"] == {"from": f"concern/{OLD}.md", "to": f"concern/{NEW}.md"}
    assert d["links_rewritten"] and "done_narratives" in d


def test_a_title_on_a_page_with_crlf_line_endings(tmp_path):
    root = copy_of("disallowed", tmp_path)
    page = root / f"concern/{OLD}.md"
    page.write_bytes(page.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    r = scat_tools.rename(OLD, NEW, title="Record keeping", root=root)
    assert r.ok, str(r)
    text = (root / f"concern/{NEW}.md").read_bytes()
    assert b'title: "Record keeping"\r\n' in text and b"\r\n" in text
