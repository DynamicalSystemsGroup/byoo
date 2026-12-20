"""WP24-R5: `merge` plans, refuses with nothing written, and otherwise folds one node page into another."""

import importlib
import json

import pytest
from mergeutil import (
    CLEAN,
    DUPLICATE_SEED,
    MODES,
    RANGE_CLEAN,
    WITH_BODY,
    assert_graph_equal,
    copy_of,
    tree,
)

import scat_tools
from scat_tools.ops.merge import rewrite_body


@pytest.fixture(params=MODES)
def vault(request, tmp_path):
    return copy_of(request.param, tmp_path)


def link_targets_left(root, name):
    return [
        (p.path, l.line)
        for p in scat_tools.load(root).vault.pages
        if p.type != "contributor"
        for l in p.links
        if l.target == name
    ]


def test_two_rows_for_one_edge_become_one_row_with_the_notes_joined(vault):
    path = vault / "narrative" / "weekly-digest-trial.md"
    plan = scat_tools.merge(*DUPLICATE_SEED, plan=True, root=vault)
    assert plan.ok and any("tell one edge" in n and "joined by `; `" in n for n in plan.notes)
    assert "tell one edge" in "\n".join(plan.lines())
    r = scat_tools.merge(*DUPLICATE_SEED, root=vault)
    assert r.ok, str(r)
    rows = [
        x for x in path.read_text().splitlines() if x.startswith("| [[members-lose-the-thread]]")
    ]
    assert len(rows) == 1
    assert "Posted to the forum.; Sent to the inbox." in rows[0]
    assert not scat_tools.check(root=vault).errors


def test_an_empty_note_is_dropped_when_rows_are_joined(vault):
    path = vault / "narrative" / "weekly-digest-trial.md"
    text = path.read_text().replace("| Posted to the forum. |", "| |")
    path.write_text(text)
    assert scat_tools.merge(*DUPLICATE_SEED, root=vault).ok
    rows = [
        x for x in path.read_text().splitlines() if x.startswith("| [[members-lose-the-thread]]")
    ]
    assert len(rows) == 1 and rows[0].endswith("| Sent to the inbox. |")


def test_a_clean_merge_in_every_mode(vault):
    g0 = scat_tools.load(vault)
    a, b = CLEAN
    status_b = g0.node(b).status
    done = {n.name for n in g0.narratives if n.status == "done" and a in n.nodes}
    assert done  # the seed: a done narrative links a
    r = scat_tools.merge(a, b, root=vault)
    assert r.ok, str(r)
    assert not (vault / f"concern/{a}.md").exists()
    assert r.removed == (f"concern/{a}.md",) and r.plan is False
    assert set(r.done_narratives) == done
    assert {n.name: n.status for n in scat_tools.load(vault).narratives if n.name in done} == {
        n: "done" for n in done
    }
    assert scat_tools.load(vault).node(b).status == status_b
    assert not scat_tools.check(root=vault).errors
    assert_graph_equal(g0, vault, a, b)
    assert link_targets_left(vault, a) == []
    assert (vault / "index" / "concern.base").is_file()
    assert sum(n for _, n in r.links_rewritten) == len(
        [l for l in g0.links if l.target == a and not l.source.startswith("contributor/")]
    )
    assert "created" not in str(r) or not r.created


def test_a_merge_moves_no_text_and_makes_no_page(vault):
    a, b = WITH_BODY
    g0 = scat_tools.load(vault)
    body_a = next(p for p in g0.vault.pages if p.name == a).body.strip()
    assert body_a
    before_b = (vault / f"technology/{b}.md").read_text(encoding="utf-8")
    files = {p.name for p in vault.rglob("*.md")}
    r = scat_tools.merge(a, b, root=vault)
    assert r.ok, str(r)
    after_b = (vault / f"technology/{b}.md").read_text(encoding="utf-8")
    assert after_b == before_b  # B's body and description are unchanged
    texts = "\n".join(p.read_text(encoding="utf-8") for p in vault.rglob("*.md"))
    assert "## From" not in texts and body_a.splitlines()[0] not in texts
    assert not (vault / f"technology/{a}.md").exists()
    assert {p.name for p in vault.rglob("*.md")} == files - {f"{a}.md"}  # no link page, no new page
    assert_graph_equal(g0, vault, a, b)
    assert not scat_tools.check(root=vault).errors


def test_the_range_vault(tmp_path):
    root = copy_of("range", tmp_path)
    g0 = scat_tools.load(root)
    a, b = RANGE_CLEAN
    r = scat_tools.merge(a, b, root=root)
    assert r.ok, str(r)
    assert not scat_tools.check(root=root).errors
    assert_graph_equal(g0, root, a, b)
    assert link_targets_left(root, a) == []
    # and the pair that would make a duplicate row joins the two rows in a `done` narrative
    g1 = scat_tools.load(root)
    joined = scat_tools.merge("obsidian", "telescope", root=root)
    assert joined.ok and joined.done_narratives == ("ethnographic-loop",)
    assert not scat_tools.check(root=root).errors
    assert_graph_equal(g1, root, "obsidian", "telescope")


@pytest.mark.parametrize("mode", ["optional", "required"])
def test_contributor_pages_are_byte_identical(mode, tmp_path):
    root = copy_of(mode, tmp_path)
    before = tree(root)
    assert scat_tools.merge(*CLEAN, root=root).ok
    after = tree(root)
    people = [p for p in before if p.startswith("contributor/")]
    assert people and all(after[p] == before[p] for p in people)


@pytest.mark.parametrize("mode", ["optional", "required"])
def test_attributed_to_lines_survive(mode, tmp_path):
    root = copy_of(mode, tmp_path)

    def front(root):
        out = {}
        for p in (root / "narrative").glob("*.md"):
            out[p.name] = p.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        return out

    before = front(root)
    assert scat_tools.merge(*CLEAN, root=root).ok
    assert front(root) == before


def test_a_contributor_page_that_links_a_stops_the_merge(tmp_path):
    root = copy_of("required", tmp_path)
    page = root / "contributor" / "lab-member-a.md"
    page.write_text(
        page.read_text(encoding="utf-8").rstrip("\n") + f"\n\nLooks after [[{CLEAN[0]}]].\n",
        encoding="utf-8",
    )
    before = tree(root)
    r = scat_tools.merge(*CLEAN, root=root)
    assert not r.ok
    assert "contributor/lab-member-a.md" in str(r)
    assert tree(root) == before


@pytest.mark.parametrize(
    "a,b,why",
    [
        ("right-to-be-forgotten", "digest-email", "of one type"),  # cross-type
        ("lab-member-a", "data-retention", "contributor page"),
        ("data-retention", "lab-member-a", "contributor page"),
        ("weekly-digest-trial", "data-retention", "narrative"),
        ("data-retention", "weekly-digest-trial", "narrative"),
        ("no-such-page", "data-retention", "no page has this name"),
        ("data-retention", "no-such-page", "no page has this name"),
        ("data-retention", "data-retention", "same page"),
    ],
)
def test_refusals_write_nothing(a, b, why, tmp_path):
    root = copy_of("required", tmp_path)
    before = tree(root)
    for plan in (True, False):
        r = scat_tools.merge(a, b, plan=plan, root=root)
        assert not r.ok and why in str(r), str(r)
        assert tree(root) == before


@pytest.mark.parametrize("bad", [None, 3, ["a"], {"a": 1}])
def test_non_text_arguments_are_refused(bad, tmp_path):
    root = copy_of("disallowed", tmp_path)
    before = tree(root)
    assert not scat_tools.merge(bad, "data-retention", root=root).ok
    assert not scat_tools.merge("data-retention", bad, root=root).ok
    assert not scat_tools.merge(
        "data-retention", "data-retention-schedule", plan="yes", root=root
    ).ok
    assert not scat_tools.where_used(bad, root=root).ok
    assert tree(root) == before


def test_a_vault_with_an_error_in_a_page_it_reads_is_refused(tmp_path):
    root = copy_of("disallowed", tmp_path)
    page = root / "concern" / "data-retention.md"
    page.write_text(
        page.read_text(encoding="utf-8") + "\nA [[nowhere-at-all]] link.\n", encoding="utf-8"
    )
    before = tree(root)
    r = scat_tools.merge("data-retention-schedule", "data-retention", root=root)
    assert not r.ok and "concern/data-retention.md" in str(r)
    assert tree(root) == before


def test_the_plan_is_what_apply_then_does(vault):
    plan = scat_tools.merge(*CLEAN, plan=True, root=vault)
    assert plan.ok and plan.plan is True
    before = tree(vault)
    assert scat_tools.merge(*CLEAN, plan=True, root=vault).to_dict() == plan.to_dict()
    assert tree(vault) == before  # a plan writes nothing
    done = scat_tools.merge(*CLEAN, root=vault)
    after = tree(vault)
    changed = {p for p in before if p in after and before[p] != after[p]}
    removed = {p for p in before if p not in after}
    created = {p for p in after if p not in before}
    assert changed == set(plan.changed) == set(done.changed)
    assert removed == set(plan.removed) == set(done.removed)
    assert created == set(plan.created) == set(done.created) == set()
    d0, d1 = plan.to_dict(), done.to_dict()
    d0.pop("plan"), d1.pop("plan")
    assert d0 == d1


def test_merging_twice_is_refused(vault):
    assert scat_tools.merge(*CLEAN, root=vault).ok
    before = tree(vault)
    r = scat_tools.merge(*CLEAN, root=vault)
    assert not r.ok and "no page has this name" in str(r)
    assert tree(vault) == before


def test_the_document_carries_the_mode_and_the_new_fields(vault):
    d = scat_tools.merge(*CLEAN, plan=True, root=vault).to_dict()
    assert d["operation"] == "merge" and d["ok"] and d["plan"] is True
    assert d["mode"] in MODES
    assert d["removed"] and d["links_rewritten"] and "done_narratives" in d
    json.dumps(d)


# ---------------------------------------------------------------------------------------------------------
# How a link is rewritten
# ---------------------------------------------------------------------------------------------------------

TABLE = [
    "## Edges told",
    "",
    "| from | type | to | note |",
    "|---|---|---|---|",
    "| [[g]] | holds | [[a]] | see [[a]] and [[a|x]] |",
]


def test_links_in_prose_keep_what_the_reader_saw():
    body = [
        "Plain [[a]] and [[a|alias]] and [[a#Heading]] and [[a#^block]] and [[ a ]] here.",
        "Embedded: ![[a]] and ![[a|200]].",
        "Not this one: [[ab]] or [[a.png]] or [[x/a]].",
    ]
    out, n, _ = rewrite_body(body, "a", "b", narrative=False)
    assert n == 7
    assert out[0] == (
        "Plain [[b|a]] and [[b|alias]] and [[b#Heading]] and [[b#^block]] and [[ b |a]] here."
    )
    assert out[1] == "Embedded: ![[b]] and ![[b|200]]."
    assert out[2] == body[2]


def test_a_row_end_stays_bare_and_a_bar_in_a_cell_is_escaped():
    out, n, _ = rewrite_body(TABLE, "a", "b", narrative=True)
    assert n == 3
    assert out[-1] == "| [[g]] | holds | [[b]] | see [[b\\|a]] and [[b|x]] |"


def test_a_table_line_outside_the_edges_table_gets_an_escaped_alias():
    body = ["| name | what |", "|---|---|", "| [[a]] | [[a\\|shown]] |"]
    out, n, _ = rewrite_body(body, "a", "b", narrative=True)
    assert out[2] == "| [[b\\|a]] | [[b\\|shown]] |" and n == 2


def test_code_is_not_rewritten():
    body = ["```", "[[a]]", "```", "A span `[[a]]` and a link [[a]].", "~~~~", "[[a]]", "~~~~"]
    out, n, _ = rewrite_body(body, "a", "b", narrative=False)
    assert n == 1
    assert (
        out[1] == "[[a]]" and out[3] == "A span `[[a]]` and a link [[b|a]]." and out[5] == "[[a]]"
    )


def test_frontmatter_and_code_in_a_real_merge(tmp_path, make_vault):
    root = make_vault(
        {
            "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 4\n",
            "concern/a.md": '---\ntype: concern\nstatus: draft\ntitle: "A"\n'
            'description: "see [[a]] in frontmatter"\n---\nA body.\n',
            "concern/b.md": '---\ntype: concern\nstatus: draft\ntitle: "B"\n'
            'description: "B"\nrelated: "[[a]]"\n---\nB body.\n\n```\n[[a]]\n```\n',
            "narrative/n.md": '---\ntype: narrative\nstatus: draft\ntitle: "N"\n'
            'kind: scenario\nclaim_type: actual\ndescription: "[[a]]"\n---\n'
            "The account of [[a]], then [[b]].\n\n```\n[[a]]\n```\n",
        }
    )
    r = scat_tools.merge("a", "b", root=root)
    assert r.ok, str(r)
    b = (root / "concern/b.md").read_text(encoding="utf-8")
    assert 'related: "[[a]]"' in b  # frontmatter untouched
    assert "```\n[[a]]\n```" in b  # code untouched
    assert "## From" not in b and "A body." not in b  # no text of a is carried
    n = (root / "narrative/n.md").read_text(encoding="utf-8")
    assert 'description: "[[a]]"' in n and "The account of [[b|a]], then [[b]]." in n
    assert "```\n[[a]]\n```" in n


# ---------------------------------------------------------------------------------------------------------
# Review findings
# ---------------------------------------------------------------------------------------------------------


def test_done_narratives_lists_only_narratives(tmp_path):
    root = copy_of("disallowed", tmp_path)
    a, b = CLEAN
    page_b = root / f"concern/{b}.md"
    assert "status: done" in page_b.read_text(encoding="utf-8")  # b is done
    node = root / "affordance" / "forget-signal.md"  # a done node page that links a
    node.write_text(node.read_text(encoding="utf-8").rstrip("\n") + f"\n\nSee [[{a}]].\n")
    r = scat_tools.merge(a, b, plan=True, root=root)
    assert r.ok
    kinds = {n.name for n in scat_tools.load(root).narratives}
    assert r.done_narratives and set(r.done_narratives) <= kinds
    assert b not in r.done_narratives and "forget-signal" not in r.done_narratives
    assert "forget-signal.md" in " ".join(
        r.changed
    )  # the node page is rewritten, not listed as done


def test_a_read_only_folder_is_a_refusal_with_nothing_written(tmp_path):
    import os

    root = copy_of("disallowed", tmp_path)
    before = tree(root)
    os.chmod(root / "narrative", 0o555)
    try:
        if os.access(root / "narrative", os.W_OK):
            pytest.skip("permissions are not enforced for this user")
        for plan in (True, False):
            r = scat_tools.merge(*CLEAN, plan=plan, root=root)
            assert not r.ok and "could not write" in str(r)
    finally:
        os.chmod(root / "narrative", 0o755)
    assert tree(root) == before


def test_two_links_on_one_line_of_a_contributor_page_are_one_refusal(tmp_path):
    root = copy_of("required", tmp_path)
    page = root / "contributor" / "lab-member-a.md"
    page.write_text(
        page.read_text(encoding="utf-8").rstrip("\n") + f"\n\n[[{CLEAN[0]}]] and [[{CLEAN[0]}]].\n"
    )
    r = scat_tools.merge(*CLEAN, root=root)
    mine = [x for x in r.refused if x.subject == "contributor/lab-member-a.md"]
    assert len(mine) == 1 and str(r).count("lab-member-a.md") == 1


def test_a_link_to_a_heading_that_b_lacks_is_named(tmp_path, make_vault):
    front = '---\ntype: concern\nstatus: draft\ntitle: "{}"\ndescription: "d"\n---\n'
    narr = (
        '---\ntype: narrative\nstatus: draft\ntitle: "N"\nkind: scenario\nclaim_type: actual\n---\n'
    )
    root = make_vault(
        {
            "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 4\n",
            "concern/a.md": front.format("A") + "## Notes\n\nA's notes.\n",
            "concern/b.md": front.format("B") + "## Notes\n\nB's notes.\n",
            "narrative/n.md": narr + "See [[a#Notes]] and [[a]].\n",
            "narrative/m.md": narr + "Only [[a#Other]] and [[b]].\n",
        }
    )
    r = scat_tools.merge("a", "b", root=root)
    assert r.ok, str(r)
    said = [n for n in r.notes if "does not have" in n]
    assert len(said) == 1 and "narrative/m.md line 8" in said[0] and "[[a#Other]]" in said[0]
    assert "[[b#Notes]]" in (root / "narrative/n.md").read_text()


def test_a_link_page_of_a_follows_to_b(tmp_path, make_vault):
    front = '---\ntype: concern\nstatus: draft\ntitle: "{}"\ndescription: "d"\n---\n'
    narr = (
        '---\ntype: narrative\nstatus: draft\ntitle: "N"\nkind: scenario\nclaim_type: actual\n---\n'
        "[[a]] and [[b]].\n\n## Edges told\n\n| from | type | to | note |\n|---|---|---|---|\n"
    )
    stk = '---\ntype: stakeholder\nstatus: draft\ntitle: "S"\ndescription: "d"\n---\n'
    root = make_vault(
        {
            "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 4\n",
            "stakeholder/s.md": stk,
            "concern/a.md": front.format("A"),
            "concern/b.md": front.format("B"),
            "narrative/n.md": narr.replace("[[a]] and [[b]].", "[[s]], [[a]] and [[b]].")
            + "| [[s]] | holds | [[a]] | |\n",
            "link/n-a.md": '---\ntype: link\nnarrative: "[[n]]"\nnode: "[[a]]"\n---\nOnly this account says so.\n',
        }
    )
    r = scat_tools.merge("a", "b", root=root)
    assert r.ok, str(r)
    text = (root / "link/n-a.md").read_text()
    assert 'node: "[[b]]"' in text and "Only this account says so." in text
    assert not scat_tools.check(root=root).errors


def test_frontmatter_links_are_named_and_left(tmp_path, make_vault):
    front = '---\ntype: concern\nstatus: draft\ntitle: "{}"\ndescription: "d"\n{}---\n'
    root = make_vault(
        {
            "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 4\n",
            "concern/a.md": front.format("A", "") + "Body.\n",
            "concern/b.md": front.format("B", 'related: "[[a]]"\n') + "Body.\n",
        }
    )
    r = scat_tools.merge("a", "b", plan=True, root=root)
    assert r.ok and any("concern/b.md (field `related`)" in n for n in r.notes)


def test_path_and_extension_forms_are_not_links(tmp_path, make_vault):
    """`[[concern/a]]` and `[[a.md]]` are not page links to the reader of the vault, so a merge leaves them."""
    front = '---\ntype: concern\nstatus: draft\ntitle: "{}"\ndescription: "d"\n---\n'
    root = make_vault(
        {
            "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 4\n",
            "concern/a.md": front.format("A") + "Body.\n",
            "concern/b.md": front.format("B") + "Body.\n",
            "concern/c.md": front.format("C") + "See [[concern/a]] and [[a.md]] and [[a]].\n",
        }
    )
    assert scat_tools.load(root).vault.inbound("a")[0].source == "concern/c.md"
    assert len(scat_tools.load(root).vault.inbound("a")) == 1
    assert scat_tools.merge("a", "b", root=root).ok
    text = (root / "concern/c.md").read_text()
    assert "[[concern/a]]" in text and "[[a.md]]" in text and "[[b|a]]" in text


def test_an_interrupt_during_the_write_puts_the_files_back(tmp_path, monkeypatch):
    m = importlib.import_module("scat_tools.ops.merge")

    root = copy_of("disallowed", tmp_path)
    before = tree(root)
    real = m.replace_file
    calls = {"n": 0}

    def flaky(path, data):
        if not str(path).startswith(str(root)):  # the temporary copy is not the vault
            return real(path, data)
        calls["n"] += 1
        if calls["n"] == 2:
            raise KeyboardInterrupt
        return real(path, data)

    monkeypatch.setattr(m, "replace_file", flaky)
    with pytest.raises(KeyboardInterrupt):
        scat_tools.merge("forum-bot", "scheduler", root=root)
    monkeypatch.setattr(m, "replace_file", real)
    assert calls["n"] >= 2  # the interrupt came in the real write
    assert tree(root) == before


def test_a_failure_while_putting_back_does_not_escape(tmp_path, monkeypatch):
    m = importlib.import_module("scat_tools.ops.merge")

    root = copy_of("disallowed", tmp_path)
    real = m.replace_file
    calls = {"n": 0}

    def broken(path, data):
        if not str(path).startswith(str(root)):
            return real(path, data)
        calls["n"] += 1
        if calls["n"] >= 2:
            raise OSError("disk gone")
        return real(path, data)

    monkeypatch.setattr(m, "replace_file", broken)
    r = scat_tools.merge("forum-bot", "scheduler", root=root)
    assert not r.ok and "could not write" in str(r) and "could not be put back" in str(r)


def test_a_duplicate_in_a_done_narrative_is_joined_and_stays_done(tmp_path):
    root = copy_of("disallowed", tmp_path)
    r = scat_tools.merge("ethnographers", "ethics-committees", root=root)
    assert r.ok, str(r)
    assert "consent-and-ethics-gate" in r.done_narratives
    assert {n.name: n.status for n in scat_tools.load(root).narratives}[
        "consent-and-ethics-gate"
    ] == "done"
    assert any("consent-and-ethics-gate" in n and "tell one edge" in n for n in r.notes)
