"""Reports: an outline becomes a notebook of scopes and plots, each plot with a slot for its interpretation."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_scope import vault

from scat_tools import report

OUTLINE = """
title: A report
brief: A day at a library desk.
vault: {root}
sections:
  - id: all
    title: Everything
    question: What was said?
    scope: whole
    at: 1
    plots:
      - size
      - {{plot: network, at_least: 1}}
      - {{plot: grid, layer: concern}}
      - {{plot: grid, layer: concern, at: coded, absent: false}}
      - {{plot: categories, layer: concern, depth: 2, at: coded}}
  - id: yard
    title: One narrative
    scope: {{narrative: yard-day}}
    plots: [narrative, statements, kinds, start-and-end]
  - id: more
    title: The other scopes
    scope: {{branch: handling, label: handling}}
    at: {{tier: coded, concern: 1}}
    plots:
      - {{plot: balance, layer: concern}}
      - {{plot: inside-a-layer, layer: concern, absent: false}}
"""


def outline(tmp_path, root=".", text=OUTLINE):
    p = tmp_path / "outline.yaml"
    p.write_text(text.format(root=root))
    return p


def test__an_outline_becomes_a_notebook_with_one_empty_slot_per_plot(tmp_path):
    nb = json.loads(report.build(outline(tmp_path)).read_text())
    found = report.slots(tmp_path / "outline.yaml")
    assert (
        [s["slot"] for s in found]
        == [
            "all.size",
            "all.network",
            "all.network.absent",
            "all.grid.concern",
            "all.grid.concern.absent",
            "all.grid.concern.2",
            "all.categories.concern",
            "yard.narrative",
            "yard.statements",
            "yard.kinds",
            "yard.start-and-end",
            "more.balance.concern",
            "more.balance.concern.absent",
            "more.inside-a-layer.concern",
        ]
    )  # fmt: skip  (relational plots get a second slot unless the outline says no; any plot can ask for one)
    assert all(s["text"] == "" and not s["ran"] for s in found)
    code = [c["source"] for c in nb["cells"] if c["cell_type"] == "code"]
    assert 'plots.heatmap(s.at(1), "concern")' in code and 'plots.heatmap(s, "concern")' in code
    assert 'plots.balance(s.at(None, concern=1), "concern")' in code
    assert 's = scope.branch("handling", ROOT).where(label="handling")' in code[-3]
    assert len({c["id"] for c in nb["cells"]}) == len(nb["cells"])


def test__the_code_cells_run_on_a_vault(tmp_path, make_vault):
    root = vault(make_vault)
    nb = json.loads(report.build(outline(tmp_path, root)).read_text())
    space: dict = {}
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            # the cells are code this tool generated from the fixture outline above, run to prove they work
            *body, last = c["source"].splitlines()
            exec("\n".join(body), space)  # noqa: S102
            if last.startswith("plots."):
                shown = eval(last, space)
                assert hasattr(shown, "_repr_png_") or hasattr(shown, "_repr_markdown_")
            else:
                exec(last, space)  # noqa: S102


def cell(nb_path, slot):
    nb = json.loads(Path(nb_path).read_text())
    return next(c for c in nb["cells"] if c["metadata"].get("scat", {}).get("slot") == slot)


def test__a_reading_is_a_plain_file_that_says_nothing_of_who_wrote_it(tmp_path):
    p = outline(tmp_path)
    nb = report.build(p)
    report.fill(p, "all.network", "People hold most worries.\n")
    assert report.readings(p)["all.network"].text == "People hold most worries."
    assert (tmp_path / "readings" / "all.network.md").read_text() == "People hold most worries.\n"
    assert cell(nb, "all.network")["source"] == "People hold most worries."
    with pytest.raises(report.OutlineError, match="--replace"):
        report.fill(
            p, "all.network", "Something else."
        )  # a reading that is there is not written over
    report.fill(p, "all.network", "Something else.", replace=True)
    assert report.readings(p)["all.network"].text == "Something else."
    with pytest.raises(report.OutlineError, match="no slot"):
        report.fill(p, "nowhere", "x")


def test__building_again_keeps_readings_and_takes_back_what_a_person_typed(tmp_path):
    p = outline(tmp_path)
    nb_path = report.build(p)
    report.fill(p, "all.network", "A draft.")
    report.fill(p, "all.size", "Another draft.")
    report.fill(p, "yard.kinds", "A third.")
    nb = json.loads(nb_path.read_text())
    for c in nb["cells"]:
        slot = c["metadata"].get("scat", {}).get("slot")
        if slot == "all.network":
            c["source"] = "A person rewrote this."  # typed over in Jupyter
        if slot == "all.size":
            c["source"] = "Changed in the notebook."
        if slot == "all.grid.concern":
            c["source"] = "Typed into an empty slot."
    nb_path.write_text(json.dumps(nb))
    report._write(
        p, "yard.narrative", report.Reading("Written while the notebook was not looking.")
    )
    p.write_text(p.read_text().replace("      - size\n", "      - size\n      - kinds\n"))
    report.build(p)
    have = report.readings(p)
    assert (
        have["yard.narrative"].text == "Written while the notebook was not looking."
    )  # a stale cell deletes nothing
    assert have["all.network"].text == "A person rewrote this."
    assert have["all.size"].text == "Changed in the notebook."
    assert have["all.grid.concern"].text == "Typed into an empty slot."
    assert have["yard.kinds"].text == "A third."  # untouched
    assert (
        cell(nb_path, "all.kinds")["source"] == ""
        and cell(nb_path, "yard.kinds")["source"] == "A third."
    )
    p.write_text(p.read_text().replace("      - {plot: network, at_least: 1}\n", ""))
    report.build(p)
    assert report.spare(p) == ["all.network"] and "all.network" in report.readings(
        p
    )  # kept on disk, not shown


def test__slots_hand_out_what_each_plot_showed(tmp_path):
    p = outline(tmp_path)
    nb_path = report.build(p)
    nb = json.loads(nb_path.read_text())
    for c in nb["cells"]:
        if c["source"] == "plots.layered(s.at(1), at_least=1)":
            c["outputs"] = [
                {"output_type": "execute_result", "data": {"image/png": "iVBORw0KGgo="}}
            ]
        if c["source"] == "plots.size(s.at(1))":
            c["outputs"] = [{"output_type": "execute_result", "data": {"text/markdown": "**all**"}}]
    nb_path.write_text(json.dumps(nb))
    by = {s["slot"]: s for s in report.slots(p, images=tmp_path / "img")}
    assert (
        by["all.network"]["ran"] and Path(by["all.network"]["shows"][0]).name == "all.network.png"
    )
    assert Path(by["all.size"]["shows"][0]).read_text() == "**all**"
    assert not by["all.grid.concern"]["ran"]


def test__a_prompt_carries_the_brief_the_ontology_the_scope_the_guide_and_the_numbers(
    tmp_path, make_vault
):
    p = outline(tmp_path, vault(make_vault))
    text = report.prompt(p, "all.grid.concern", picture="img/all.grid.concern.png")
    assert text == report.prompt(
        p, "all.grid.concern", picture="img/all.grid.concern.png"
    )  # the same every time
    for part in (
        "A day at a library desk.",  # the brief
        "*is raised by* (concern → affordance; told against)",  # the ontology, from the TBox
        "Every statement coded in the project: ",  # the scope
        "This plot reads it at: widest categories.",
        "a purple border marks a pair told both ways",  # how this kind of plot is read
        "Look at the file `img/all.grid.concern.png`",
        "concern (rows) / affordance (columns):",  # the numbers
        "reply with the single word EMPTY",
    ):
        assert part in text, part
    for item in report.plan(report.read(p)):
        assert report.GUIDES[item.name] in report.prompt(
            p, item.slot
        )  # every plot of the outline has a prompt
    assert set(report.GUIDES) == set(report.PLOTS)
    assert (
        "`safe-handling`" in report.prompt(p, "all.grid.concern.2")
        and "`safe-handling`" not in text
    )  # its own tier


def test__check_finds_a_number_or_an_item_the_plot_does_not_have(tmp_path, make_vault):
    p = outline(tmp_path, vault(make_vault))
    facts = report.prompt(p, "more.balance.concern")
    assert "`handling`: is addressed by" in facts
    report.fill(p, "more.balance.concern", "`handling` is addressed by 2 statements.")
    good = report.check(p)
    report.fill(
        p,
        "more.balance.concern",
        "`handling` is addressed by 97 statements, and booking-app too.",
        replace=True,
    )
    bad = report.check(p)
    assert ("more.balance.concern", "the number 97 is not in the plot's facts") in bad
    assert any("booking-app" in what for _, what in bad) and len(bad) > len(good)


@pytest.mark.parametrize(
    "change,says",
    [
        (("- size", "- pie"), "is not a plot"),
        (("{{plot: grid, layer: concern}}", "{{plot: grid}}"), "needs `layer`"),
        (("layer: concern, depth: 2", "layer: people, depth: 2"), "needs `layer`"),
        (("at_least: 1", "depth: 2"), "does not take depth"),
        (("scope: whole", "scope: {{shelf: four}}"), "a scope names exactly one of"),
        (("title: A report", "title: A report\nafter: 3"), "`after` is text"),
        (("title: A report", "title: A report\nbuilt: 3"), "`built` is a folder"),
        (("id: yard", "id: all"), "used once"),
        (("at: 1\n", "at: {{tier: 1, people: 2}}\n"), "not a layer"),
    ],
)
def test__an_outline_the_tool_cannot_build_is_refused_with_the_reason(tmp_path, change, says):
    with pytest.raises(report.OutlineError, match=says):
        report.read(outline(tmp_path, text=OUTLINE.replace(*change)))


def test__the_outline_names_the_folder_everything_made_goes_in(tmp_path):
    (tmp_path / "plan").mkdir()
    text = OUTLINE.replace("title: A report", "title: A report\nbuilt: ../out/made")
    p = outline(tmp_path / "plan", "../vault", text)
    nb = report.build(p)
    assert nb == tmp_path / "plan" / "../out/made" / "outline.ipynb" and nb.exists()
    assert (
        "ROOT = " in nb.read_text() and "../../vault" in nb.read_text()
    )  # the vault, as seen from the folder named
    assert not (tmp_path / "plan" / "built").exists()
    for bad in ("..", ".", "readings", "readings/made"):
        p.write_text(text.replace("../out/made", bad).format(root="../vault"))
        with pytest.raises(report.OutlineError, match="a folder of its own"):
            report.build(p)


def test__from_the_shell(tmp_path, capsys, make_vault):
    p = outline(tmp_path, vault(make_vault))
    assert (
        report.main(["build", str(p)]) == 0
        and "14 slots, 0 with a reading" in capsys.readouterr().out
    )
    assert report.main(["slots", str(p), "--empty"]) == 0
    assert "all.network  [empty; not run yet]" in capsys.readouterr().out
    assert report.main(["prompts", str(p), "--out", str(tmp_path / "prompts")]) == 0
    assert len(list((tmp_path / "prompts").glob("*.prompt.md"))) == 14
    assert report.main(["check", str(p)]) == 0
    assert report.main(["build", str(tmp_path / "missing.yaml")]) == 1


def test__the_site_is_myst_pages_with_a_glossary_of_what_they_point_at(tmp_path, make_vault):
    root = vault(make_vault)
    p = outline(tmp_path, root)
    with pytest.raises(report.OutlineError, match="has not been run"):
        report.site(p, tmp_path / "early")
    nb_path = report.build(p)
    nb = json.loads(nb_path.read_text())
    listing = "**all**: 1 statements\n\n- [[handling]] is addressed by [[booking-app]]\n  Imputed: x.\n  in [[yard-day]]"
    for c in nb["cells"]:
        if c["source"].endswith("plots.listing(s)"):
            c["outputs"] = [{"output_type": "execute_result", "data": {"text/markdown": listing}}]
        if c["source"] == "plots.layered(s.at(1), at_least=1)":
            c["outputs"] = [
                {"output_type": "execute_result", "data": {"image/png": "iVBORw0KGgo="}}
            ]
    nb_path.write_text(json.dumps(nb))
    report.fill(p, "yard.statements", "`handling` is addressed by 1 statement.")
    folder = report.site(p)
    page = (folder / "02-yard.md").read_text()
    names = {
        n.name
        for layer in report.TBOX.layers
        for n in __import__("scat_tools.graph", fromlist=["load"]).load(root).nodes[layer]
    }
    known = "handling" in names
    if known:
        assert (
            "{term}`handling` *is addressed by*" in page
        )  # underlined once under a heading, then plain
        assert "handling {term}`is addressed by` 1" in page and ":::{note} Key" in page
        assert "\nhandling\n: A concern." in (folder / "glossary.md").read_text()
    assert "{term}`Imputed <imputed>`: x.  \n" in page and "[[" not in page
    assert (
        "signed" not in page
        and "Draft" not in page
        and "```{image} img/all.network.png\n:alt: Network\n:class: col-page-right\n```"
        in (folder / "01-all.md").read_text()
    )
    assert (
        "\nimputed\n: " in (folder / "glossary.md").read_text() and (folder / "myst.yml").exists()
    )
    p.write_text(p.read_text() + "after: |\n  ## More\n\n  Ask for `{id}`: {title}.\n")
    folder = report.site(p)  # again, over its own folder
    assert (
        (folder / "02-yard.md")
        .read_text()
        .rstrip()
        .endswith("## More\n\nAsk for `yard`: One narrative.")
    )
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "notes.txt").write_text("mine")
    with pytest.raises(report.OutlineError, match="holds something else"):
        report.site(p, tmp_path / "other")
    (tmp_path / "served" / "_build").mkdir(parents=True)  # what serving the pages leaves behind
    assert (report.site(p, tmp_path / "served") / "index.md").exists()


def test__vault_text_is_dressed_for_reading():
    from scat_tools import plots

    said = plots.dress('- [[a-b]] is raised by [[c]]\n  Text: "x".\n  in [[n]]')
    assert said == '- `a-b` *is raised by* `c`  \n  Text: "x".  \n  in `n`'


def test__the_second_slot_says_what_is_not_there(tmp_path, make_vault):
    p = outline(
        tmp_path,
        vault(make_vault),
        OUTLINE.replace("      - size\n", "      - {{plot: size, absent: true}}\n"),
    )
    slots = [s["slot"] for s in report.slots(p)]
    assert "all.size.absent" in slots  # any plot can ask for one
    text = report.prompt(p, "all.grid.concern.absent")
    for part in (
        "# Say what is not there",
        "what appears to be missing, why it would make sense for it to be there, and what might",
        "### Left out by the plot or the coding (not a gap in what was said)",
        "A statement links neighbouring layers only",
        "### Could have been told here, and was not",
        "## The reading already under the plot",
    ):
        assert part in text, part
    assert "### Could have been told" not in report.prompt(p, "all.grid.concern")
    report.fill(p, "all.grid.concern.absent", "Nothing links 97 of them.")
    assert ("all.grid.concern.absent", "the number 97 is not in the plot's facts") in report.check(
        p
    )
    nb = json.loads(report.build(p).read_text())
    assert report.NOT_HERE in [c["source"] for c in nb["cells"]]
    assert cell(report._notebook_path(p), "all.grid.concern.absent")["source"]
    with pytest.raises(report.OutlineError, match="true or false"):
        report.read(
            outline(tmp_path, text=OUTLINE.replace("- size", "- {{plot: size, absent: maybe}}"))
        )


def test__data_gives_every_plot_as_rows_and_export_writes_csv_and_json(tmp_path, make_vault):
    import csv
    import io

    root = vault(make_vault)
    path = outline(tmp_path, root)
    doc = report.read(path)
    items = report.plan(doc)
    for item in items:
        _, at = report._scope_of(path, doc, item)
        rows = report.data(item, at)
        assert isinstance(rows, list) and all(isinstance(x, dict) for x in rows), item.name
        back = list(csv.DictReader(io.StringIO(report.as_csv(rows))))
        assert len(back) == len(rows) and json.loads(report.as_json(rows)) == rows, item.name
    made = report.export(path, tmp_path / "data")
    assert len(made) == 2 * len(items) and {p.suffix for p in made} == {".csv", ".json"}


def test__a_chat_gets_a_plot_of_the_report_as_a_picture_in_one_call(tmp_path, make_vault):
    import asyncio

    from mcp.shared.memory import create_connected_server_and_client_session as connected

    from scat_tools.mcp_server import reader

    root = vault(make_vault)
    p = outline(tmp_path, root)

    def ask(args, tool="report_section"):
        async def run():
            async with connected(reader.build(root, outline=str(p))._mcp_server) as s:
                return (await s.call_tool(tool, args)).content

        return asyncio.run(run())

    got = ask({"section": "all", "plot": 2, "picture": True})
    assert [c.type for c in got] == ["image", "text"] and "attached to this result" in got[1].text
    assert "no link and no file name" in got[1].text and "plot 2, Network" in got[1].text
    got = ask({"section": "all", "plot": 1, "picture": True})  # a plot that is text
    assert [c.type for c in got] == ["text"] and "has no picture" in got[0].text
    for tool, args in (
        ("report_section", {"section": "all", "plot": 2, "picture": True, "at_least": 99}),
        ("plot", {"plot": "network", "tier": 1, "picture": True, "at_least": 99}),
    ):
        got = ask(args, tool)
        assert [c.type for c in got] == ["text"], tool
        assert "told by 99 statements or more (the most is " in got[0].text
        assert "lower `at_least`" in got[0].text
    assert "add `picture` true" in ask({"section": "all"})[0].text


def test__a_count_of_one_is_said_in_the_singular():
    assert (
        report._n(1, "narrative") == "1 narrative" and report._n(2, "narrative") == "2 narratives"
    )
    assert report._n(0, "link") == "0 links"


def test__a_step_inside_one_layer_is_counted_once_for_each_of_its_two_items():
    from types import SimpleNamespace

    inside = {  # inside one layer every pair sits in both cells
        "rows": "concern",
        "cols": "concern",
        "row_names": ["a", "b"],
        "col_names": ["a", "b"],
        "for": [[0, 2], [2, 0]],
        "against": [[0, 1], [1, 0]],
    }
    across = {
        "rows": "concern",
        "cols": "affordance",
        "row_names": ["a", "b"],
        "col_names": ["x"],
        "for": [[4], [0]],
        "against": [[0], [0]],
    }
    got = report._totals(SimpleNamespace(blocks=[inside, across]))
    assert got["concern"] == {"a": 7, "b": 3} and got["affordance"] == {"x": 4}


def test__a_view_of_the_statements_that_name_an_item_says_so_and_points_to_the_trace(make_vault):
    import asyncio

    from mcp.shared.memory import create_connected_server_and_client_session as connected

    from scat_tools.mcp_server import reader

    root = vault(make_vault)

    def ask(scope, **more):
        async def run():
            async with connected(reader.build(root)._mcp_server) as s:
                args = {"plot": "network", "scope": scope, "value": "quick-checkout"} | more
                return (await s.call_tool("plot", args)).content[0].text

        return asyncio.run(run())

    assert "statement view" not in ask("trace")
    only = ask("trace", statements_only=True)
    assert "statement view" in only and "call again without `statements_only`" in only
    for old in ("through", "branch"):  # a chat reaches the statement view only by asking for it
        assert f"`{old}` is not a scope of `plot`" in ask(old)
    assert "`statements_only` goes with the scope `trace`" in ask("whole", statements_only=True)
