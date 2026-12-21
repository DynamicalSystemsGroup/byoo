"""The statement operations, in a vault that tells its edges in statements only."""

import scat_tools

NARRATIVE = '---\ntype: narrative\nstatus: {status}\ntitle: "Saturday desk"\ndescription: "One account."\n---\n\nThe account.\n'


def vault(tmp_path, status="draft", statements_only=True):
    (tmp_path / "scat.toml").write_text(
        'attribution = "disallowed"\n' + ('edges = "statements"\n' if statements_only else ""),
        encoding="utf-8",
    )
    (tmp_path / "narrative").mkdir()
    (tmp_path / "narrative" / "saturday-desk.md").write_text(
        NARRATIVE.format(status=status), encoding="utf-8"
    )
    return tmp_path


def text(root):
    return (root / "narrative" / "saturday-desk.md").read_text(encoding="utf-8")


def test_a_statement_is_written_with_its_note_and_its_missing_nodes_are_stubbed(tmp_path):
    root = vault(tmp_path)
    r = scat_tools.record_statement(
        "saturday-desk",
        ["borrowers", "quick-checkout", "signing-out-a-tool", "paper-ledger"],
        ["holds", "is addressed by", "provided-by"],
        "the note",
        root=root,
    )
    assert r.ok and r.changed == ("narrative/saturday-desk.md",)
    assert set(r.created) == {
        "stakeholder/borrowers.md",
        "concern/quick-checkout.md",
        "affordance/signing-out-a-tool.md",
        "technology/paper-ledger.md",
    }
    assert (
        "## Statements\n\n- [[borrowers]] holds [[quick-checkout]] is addressed by [[signing-out-a-tool]] is provided by [[paper-ledger]]\n  the note\n"
        in text(root)
    )
    assert scat_tools.check(root=root).ok
    again = scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    assert again.ok and again.changed
    same = scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    assert same.ok and same.unchanged and not same.changed


def test_what_cannot_be_a_statement_is_refused_and_nothing_is_written(tmp_path):
    root = vault(tmp_path)
    scat_tools.record_statement(
        "saturday-desk",
        ["borrowers", "quick-checkout", "signing-out-a-tool", "paper-ledger"],
        ["holds", "is addressed by", "is provided by"],
        root=root,
    )
    before = text(root)
    for nodes, verbs, why in (
        (["borrowers", "paper-ledger"], ["holds"], "layer jump"),
        (["quick-checkout", "unknown-thing"], ["reinforces"], "no hop says its layer"),
        (["borrowers", "quick-checkout"], ["likes"], "is not an edge type"),
        (["borrowers"], [], "not a path"),
        (["borrowers", "quick-checkout"], ["holds", "holds"], "not a path"),
    ):
        r = scat_tools.record_statement("saturday-desk", nodes, verbs, root=root)
        assert not r.ok and why in str(r), (nodes, str(r))
    assert "signing-out-a-tool" in str(
        scat_tools.record_statement(
            "saturday-desk", ["borrowers", "paper-ledger"], ["holds"], root=root
        )
    )
    assert not scat_tools.record_statement(
        "nope", ["borrowers", "quick-checkout"], ["holds"], root=root
    ).ok
    assert text(root) == before and not (root / "concern" / "unknown-thing.md").exists()


def test_a_done_narrative_is_left_alone(tmp_path):
    root = vault(tmp_path, status="done")
    before = text(root)
    r = scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    assert not r.ok and "`done`" in str(r) and not r.created
    assert not scat_tools.remove_statement("saturday-desk", 1, root=root).ok
    assert text(root) == before and not (root / "stakeholder").exists()


def test_a_statement_is_removed_by_its_number_with_its_note(tmp_path):
    root = vault(tmp_path)
    scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], "first", root=root
    )
    scat_tools.record_statement(
        "saturday-desk",
        ["quick-checkout", "signing-out-a-tool"],
        ["is addressed by"],
        "second",
        root=root,
    )
    r = scat_tools.remove_statement("saturday-desk", 1, root=root)
    assert r.ok and r.changed == ("narrative/saturday-desk.md",)
    assert "first" not in text(
        root
    ) and "- [[quick-checkout]] is addressed by [[signing-out-a-tool]]\n  second" in text(root)
    assert not scat_tools.remove_statement("saturday-desk", 5, root=root).ok


def test_a_statements_only_vault_refuses_a_row_and_names_the_statement_operation(tmp_path):
    root = vault(tmp_path)
    scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    before = text(root)
    r = scat_tools.record_edge("holds", "borrowers", "quick-checkout", ["saturday-desk"], root=root)
    assert not r.ok and "scat record-statement" in str(r)
    r = scat_tools.remove_edge("borrowers", "quick-checkout", root=root)
    assert not r.ok and "scat remove-statement" in str(r)
    assert text(root) == before


def test_stub_links_makes_the_pages_a_hand_written_statement_names(tmp_path):
    root = vault(tmp_path)
    (root / "narrative" / "saturday-desk.md").write_text(
        text(root)
        + "\n## Statements\n\n- [[borrowers]] holds [[quick-checkout]]\n- [[speed]] pulls against [[care]]\n",
        encoding="utf-8",
    )
    r = scat_tools.stub_links(root=root)
    assert set(r.created) == {"stakeholder/borrowers.md", "concern/quick-checkout.md"}
    assert any("[[speed]] reaches no page" in n for n in r.notes)


def test_a_link_page_may_name_a_node_a_statement_names(tmp_path):
    root = vault(tmp_path)
    scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    assert scat_tools.link_page("saturday-desk", "quick-checkout", root=root).ok
    assert scat_tools.check(root=root).ok


def test_a_merge_goes_through_when_one_narrative_tells_both_pages(tmp_path):
    root = vault(tmp_path)
    scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], "one", root=root
    )
    scat_tools.record_statement(
        "saturday-desk", ["borrowers", "fast-checkout"], ["holds"], root=root
    )
    scat_tools.stub("late-returns", type="concern", root=root)
    scat_tools.record_statement(
        "saturday-desk", ["quick-checkout", "late-returns"], ["reinforces"], root=root
    )
    r = scat_tools.merge("quick-checkout", "late-returns", root=root)
    assert not r.ok and "scat remove-statement saturday-desk 3" in str(r)
    r = scat_tools.merge("fast-checkout", "quick-checkout", root=root)
    assert r.ok and not (root / "concern" / "fast-checkout.md").exists()
    assert scat_tools.check(root=root).ok


def test_a_node_is_grouped_under_a_wider_node_of_its_type_and_ungrouped(tmp_path):
    root = vault(tmp_path)
    scat_tools.record_statement(
        "saturday-desk", ["borrowers", "quick-checkout"], ["holds"], root=root
    )
    for name in ("fast-checkout", "easy-borrowing"):
        scat_tools.stub(name, type="concern", root=root)
    page = root / "concern" / "quick-checkout.md"
    r = scat_tools.set_broader("quick-checkout", "easy-borrowing", root=root)
    assert (
        r.ok
        and r.changed == ("concern/quick-checkout.md",)
        and 'broader: "[[easy-borrowing]]"' in page.read_text()
    )
    assert scat_tools.set_broader("quick-checkout", "easy-borrowing", root=root).unchanged
    assert (
        scat_tools.set_broader("quick-checkout", "fast-checkout", root=root).ok
        and 'broader: "[[fast-checkout]]"' in page.read_text()
    )
    assert page.read_text().count("broader") == 1 and scat_tools.check(root=root).ok
    assert not scat_tools.set_broader("quick-checkout", "borrowers", root=root).ok  # another type
    assert not scat_tools.set_broader("quick-checkout", "quick-checkout", root=root).ok
    assert "loop" in str(scat_tools.set_broader("fast-checkout", "quick-checkout", root=root))
    assert not scat_tools.set_broader(
        "saturday-desk", "quick-checkout", root=root
    ).ok  # not a node page
    assert (
        scat_tools.set_broader("quick-checkout", root=root).ok and "broader" not in page.read_text()
    )
    assert (
        scat_tools.set_broader("quick-checkout", root=root).unchanged
        and scat_tools.check(root=root).ok
    )
