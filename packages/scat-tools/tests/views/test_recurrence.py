"""WP44-G6, R6, R7: the recurrence view counts the narratives and the stakeholders that reach each node and edge."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator
from viewutil import narrative, page, write

import scat_tools
from scat_tools.cli import main

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "contracts" / "machine-interface.schema.json").read_text("utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)
TYPES = {"g": "stakeholder", "c": "concern", "a": "affordance", "t": "technology"}
EDGE = {("g", "c"): "holds", ("c", "a"): "addressed-by", ("a", "t"): "provided-by"}

#   n1: g1 holds c1, c1 addressed a1       n2: g2 holds c1, c1 addressed a1, a1 provided t1
#   an orphan node page c9 and an uncoded narrative
NARRATIVES = {
    "n1": [("g1", "c1"), ("c1", "a1")],
    "n2": [("g2", "c1"), ("c1", "a1"), ("a1", "t1")],
}


def build(tmp, extra=None):
    files = {"scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 5\n"}
    nodes = {x for rows in NARRATIVES.values() for pair in rows for x in pair} | {"c9"}
    for x in nodes:
        files[f"{TYPES[x[0]]}/{x}.md"] = page(TYPES[x[0]], x, "draft", "", "")
    for name, rows in NARRATIVES.items():
        text = "Account: " + " ".join(f"[[{x}]]" for x in sorted({x for p in rows for x in p}))
        table = [f"| [[{a}]] | {EDGE[(a[0], b[0])]} | [[{b}]] | |" for a, b in rows]
        files[f"narrative/{name}.md"] = narrative(name, text, table, "draft", "scenario")
    files["narrative/uncoded.md"] = narrative("Uncoded", "No links here.", None, "draft")
    files.update(extra or {})
    return write(tmp / "built", files)


def doc(root):
    view = scat_tools.recurrence(root=root)
    assert view.ok, str(view)
    d = view.to_dict()
    assert d["operation"] == "recurrence" and VALIDATOR.is_valid(d), list(VALIDATOR.iter_errors(d))[
        :3
    ]
    return d


def node(d, name):
    return next(n for n in d["nodes"] if n["name"] == name)


def edge(d, a, b):
    return next(e for e in d["edges"] if (e["from"], e["to"]) == (a, b))


def test_a_node_counts_the_narratives_whose_rows_end_at_it(tmp_path):
    d = doc(build(tmp_path))
    assert [node(d, x)["narrative_count"] for x in ("c1", "a1", "t1", "g1", "c9")] == [
        2,
        2,
        1,
        1,
        0,
    ]


def test_a_node_counts_the_stakeholders_that_reach_it_and_a_stakeholder_counts_itself(tmp_path):
    d = doc(build(tmp_path))
    assert [node(d, x)["stakeholder_count"] for x in ("c1", "a1", "t1", "g1", "g2", "c9")] == [
        2,
        2,
        2,
        1,
        1,
        0,
    ]


def test_an_edge_counts_the_narratives_that_tell_it_and_the_stakeholders_that_reach_it(tmp_path):
    d = doc(build(tmp_path))
    e = edge(d, "c1", "a1")
    assert (e["narrative_count"], e["stakeholder_count"]) == (2, 2)
    e = edge(d, "g1", "c1")
    assert (e["narrative_count"], e["stakeholder_count"]) == (1, 1)


def test_each_zero_or_one_count_is_marked_a_singleton(tmp_path):
    d = doc(build(tmp_path))
    for n in d["nodes"]:
        assert n["narrative_singleton"] == (n["narrative_count"] <= 1)
        assert n["stakeholder_singleton"] == (n["stakeholder_count"] <= 1)
    assert node(d, "c9")["narrative_singleton"] and node(d, "c9")["stakeholder_singleton"]
    assert not node(d, "c1")["narrative_singleton"]
    text = str(scat_tools.recurrence(root=tmp_path / "built"))
    assert "c9 [draft]: narratives 0 (singleton), stakeholders 0 (singleton)" in text
    assert "c1 [draft]: narratives 2, stakeholders 2" in text


def test_an_uncoded_narrative_is_left_out_and_listed_as_excluded(tmp_path):
    d = doc(build(tmp_path))
    assert [x["name"] for x in d["excluded"]] == ["uncoded"]
    assert "excluded" in str(scat_tools.recurrence(root=tmp_path / "built"))


def test_it_writes_nothing_and_the_cli_prints_the_document(tmp_path, capsys):
    root = build(tmp_path)
    before = sorted((p, p.read_bytes()) for p in root.rglob("*") if p.is_file())
    assert main(["recurrence", "--root", str(root), "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == scat_tools.recurrence(root=root).to_dict()
    assert before == sorted((p, p.read_bytes()) for p in root.rglob("*") if p.is_file())


def test_a_vault_with_an_error_in_a_page_it_draws_is_refused(tmp_path):
    root = build(tmp_path, {"concern/c1.md": "---\ntype: concern\nstatus: nope\n---\n"})
    r = scat_tools.recurrence(root=root)
    assert not r.ok


def test_a_mention_in_the_account_alone_is_not_a_row_end(tmp_path):
    extra = {
        "narrative/n3.md": narrative(
            "N3",
            "Account mentions [[c1]] only in passing; the row is about [[g1]] and [[c9]].",
            ["| [[g1]] | holds | [[c9]] | |"],
            "draft",
            "scenario",
        )
    }
    d = doc(build(tmp_path, extra))
    assert node(d, "c1")["narrative_count"] == 2  # n1 and n2: n3 links it but no row ends at it
    assert node(d, "c9")["narrative_count"] == 1
