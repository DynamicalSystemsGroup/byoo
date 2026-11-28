"""WP44-G5, R5: the review view lists every pair of same-type pages that shares a twin row or an adjacent node.

The list is ordered by the count of shared adjacent nodes, which is shown. There is no cut-off, no word-overlap
score and no re-read list; the view reads no `attributed_to`.
"""

import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator
from viewutil import narrative, page, write

import scat_tools
from scat_tools.cli import main

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "contracts" / "machine-interface.schema.json").read_text("utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)
SRC = ROOT / "src" / "scat_tools" / "review.py"

TYPES = {"g": "stakeholder", "c": "concern", "a": "affordance", "t": "technology"}
EDGE = {("g", "c"): "holds", ("c", "a"): "addressed-by", ("a", "t"): "provided-by"}


def build(tmp, narratives, descriptions=None, aliases=None):
    """A vault from `narratives`: {name: [(a, b), ...]}, each pair a row between nodes named by their first letter."""
    descriptions, aliases = descriptions or {}, aliases or {}
    files = {"scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 5\n"}
    for x in {x for rows in narratives.values() for pair in rows for x in pair}:
        extra = f'description: "{descriptions[x]}"\n' if x in descriptions else ""
        files[f"{TYPES[x[0]]}/{x}.md"] = page(TYPES[x[0]], x, "draft", extra, "")
    for name, rows in narratives.items():
        text = "Account: " + " ".join(
            f"[[{x}|{aliases[x]}]]" if x in aliases else f"[[{x}]]"
            for x in sorted({x for pair in rows for x in pair})
        )
        table = [f"| [[{a}]] | {EDGE[(a[0], b[0])]} | [[{b}]] | |" for a, b in rows]
        files[f"narrative/{name}.md"] = narrative(name, text, table, "draft", "scenario")
    return write(tmp / "built", files)


def doc(root):
    view = scat_tools.review(root=root)
    assert view.ok, str(view)
    d = view.to_dict()
    assert VALIDATOR.is_valid(d), list(VALIDATOR.iter_errors(d))[:3]
    return d


def names(d):
    return [tuple(p["name"] for p in x["pages"]) for x in d["pairs"]]


def test_a_pair_that_shares_one_adjacent_node_is_listed_with_its_count(tmp_path):
    d = doc(build(tmp_path, {"n1": [("c1", "a1")], "n2": [("c2", "a1"), ("c3", "a2")]}))
    assert names(d) == [("c1", "c2")]
    (pair,) = d["pairs"]
    assert pair["shared"] == 1 and [x["name"] for x in pair["shared_adjacent"]] == ["a1"]
    assert pair["twin_rows"] == []  # two narratives tell it: no one narrative tells both rows


def test_a_twin_row_is_one_narrative_telling_one_other_end_for_both(tmp_path):
    d = doc(build(tmp_path, {"n": [("c1", "a1"), ("c2", "a1")]}))
    (pair,) = d["pairs"]
    (twin,) = pair["twin_rows"]
    assert (
        twin["narrative"] == "n"
        and twin["other_end"] == "a1"
        and twin["edge_type"] == "addressed-by"
    )


def test_pairs_are_ordered_by_the_shared_count_then_by_name(tmp_path):
    d = doc(
        build(
            tmp_path,
            {"n": [("c1", "a1"), ("c2", "a1"), ("c3", "a1"), ("c3", "a2"), ("c1", "a2")]},
        )
    )
    counts = [(x["shared"], tuple(p["name"] for p in x["pages"])) for x in d["pairs"]]
    assert counts == [
        (2, ("a1", "a2")),
        (2, ("c1", "c3")),
        (1, ("c1", "c2")),
        (1, ("c2", "c3")),
    ]


def test_no_cut_off_hides_a_pair_whatever_the_description_says(tmp_path):
    root = build(
        tmp_path,
        {"n": [("c1", "a1"), ("c2", "a1")]},
        descriptions={"c1": "Entirely different words", "c2": "Nothing alike here"},
    )
    assert names(doc(root)) == [("c1", "c2")]


def test_pages_that_share_nothing_are_not_listed(tmp_path):
    assert doc(build(tmp_path, {"n": [("c1", "a1"), ("c2", "a2")]}))["pairs"] == []


def test_pairs_are_of_one_type(tmp_path):
    d = doc(build(tmp_path, {"n": [("g1", "c1"), ("g2", "c1"), ("c1", "a1")]}))
    assert names(d) == [("g1", "g2")] and d["pairs"][0]["type"] == "stakeholder"


def test_link_text_is_shown_and_never_scored(tmp_path):
    d = doc(build(tmp_path, {"n": [("c1", "a1"), ("c2", "a1")]}, aliases={"c1": "same words"}))
    (pair,) = d["pairs"]
    assert pair["pages"][0]["link_texts"] == ["same words"]


def test_the_document_has_no_reread_list_and_no_scores(tmp_path):
    d = doc(build(tmp_path, {"n": [("c1", "a1"), ("c2", "a1")]}))
    assert "reread" not in d and "proposals" not in d
    (pair,) = d["pairs"]
    assert not {"narrative_jaccard", "adjacent_jaccard", "description_cosine", "reason"} & set(pair)
    assert "re-read" not in str(scat_tools.review(root=tmp_path / "built"))


def test_the_text_shows_the_count(tmp_path):
    root = build(tmp_path, {"n": [("c1", "a1"), ("c2", "a1")]})
    text = str(scat_tools.review(root=root))
    assert "c1 ~ c2" in text and "1 shared adjacent node, 1 twin row" in text


def test_the_source_holds_no_numeric_cut_off():
    src = SRC.read_text(encoding="utf-8")
    assert not re.search(r"(?m)^[A-Z_]+ = [0-9.]+", src)  # no constant
    assert "attributed_to" not in src.replace("`attributed_to`", "")
    for word in ("jaccard", "cosine", "threshold"):
        assert word not in src.lower()


def test_the_cli_prints_the_same_document(tmp_path, capsys):
    root = build(tmp_path, {"n": [("c1", "a1"), ("c2", "a1")]})
    assert main(["review", "--root", str(root), "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == scat_tools.review(root=root).to_dict()
