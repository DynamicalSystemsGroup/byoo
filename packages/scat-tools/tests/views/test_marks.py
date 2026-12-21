"""WP46: `claim_type` and `kind` are filters on the analysis views, asked for and never applied on their own.

R1/R2 (the default and the value set), R5 (the filter on each view says what it applied and left out), R6 (no
filter: the same output for two vaults that differ only in the marks), R7 (no code branches on a mark but the value
check and the filter).
"""

import re
from pathlib import Path

import pytest
from viewutil import base_files, write

import scat_tools
from scat_tools.graph import load
from scat_tools.marks import CLAIM_TYPES, KINDS

CLAIMS = {"dry": "actual", "wet": "hypothetical", "diamond": "actual", "empty": "unclassified"}
VIEWS = {  # name -> call without the marks
    "fingerprint": lambda **k: scat_tools.fingerprint(**k),
    "fingerprint-one": lambda **k: scat_tools.fingerprint("dry", candidates=True, **k),
    "edges": lambda **k: scat_tools.edge_table("holds", **k),
    "layered": lambda **k: scat_tools.layered(candidates=True, **k),
    "trace": lambda **k: scat_tools.trace("water", **k),
    "evidence": lambda **k: scat_tools.evidence("water", **k),
    "recurrence": lambda **k: scat_tools.recurrence(**k),
}


def marked_files() -> dict[str, str]:
    files = base_files()
    for name, claim in CLAIMS.items():
        path = f"narrative/{name}.md"
        files[path] = files[path].replace("---\n", f"---\nclaim_type: {claim}\n", 1)
    return files


def bare_files() -> dict[str, str]:
    """The same vault with no mark on any narrative (a comment where each was, so no line moves)."""
    return {
        p: re.sub(r"(?m)^(kind|claim_type): .*$", "#", t) if p.startswith("narrative/") else t
        for p, t in marked_files().items()
    }


@pytest.fixture
def marked(tmp_path):
    return write(tmp_path / "marked", marked_files())


@pytest.fixture
def bare(tmp_path):
    return write(tmp_path / "bare", bare_files())


def test_the_marks_are_the_values_the_tbox_holds():
    assert CLAIM_TYPES == ("actual", "hypothetical", "unclassified")
    assert KINDS == ("scenario", "architecture")


def test_a_narrative_without_the_field_counts_as_unclassified(marked, bare):
    assert load(bare).narrative("dry").claim_type is None
    assert load(marked).narrative("dry").claim_type == "actual"
    view = scat_tools.layered(claim_type="unclassified", root=bare).to_dict()
    assert view["narratives"] == ["diamond", "dry", "empty", "split", "wet"]
    assert view["filter"] == {"claim_type": ["unclassified"]}
    assert view["left_out"] == []


@pytest.mark.parametrize("name", VIEWS)
def test_without_a_filter_two_vaults_that_differ_only_in_the_marks_give_the_same_output(
    name, marked, bare
):
    a, b = VIEWS[name](root=marked), VIEWS[name](root=bare)
    assert a.to_dict() == b.to_dict()
    assert str(a) == str(b)
    assert "filter" not in a.to_dict() and "left_out" not in a.to_dict()


def test_a_fingerprint_of_an_architecture_shows_all_four_layers(tmp_path):
    files = base_files()
    files["narrative/wet.md"] = files["narrative/wet.md"].replace(
        "| [[farmers]] | holds | [[water]] | |\n",
        "| [[farmers]] | holds | [[water]] | |\n| [[sensor]] | provided-by | [[probe]] | |\n",
    )
    root = write(tmp_path / "v", files)
    nodes = scat_tools.fingerprint("wet", root=root).to_dict()["narratives"][0]["nodes"]
    assert {n["type"] for n in nodes} == {"stakeholder", "concern", "affordance", "technology"}


def test_a_claim_type_filter_keeps_the_narratives_with_that_value_and_names_the_rest(marked):
    d = scat_tools.layered(claim_type="actual", root=marked).to_dict()
    assert d["narratives"] == ["diamond", "dry"]
    assert d["filter"] == {"claim_type": ["actual"]}
    assert d["left_out"] == ["empty", "split", "wet"]
    assert "wet" not in {n["name"] for ns in d["nodes"].values() for n in ns} | set()
    assert "alert" not in {n["name"] for n in d["nodes"]["affordance"]}


def test_the_filter_takes_several_values(marked):
    d = scat_tools.layered(claim_type=["actual", "hypothetical"], root=marked).to_dict()
    assert d["narratives"] == ["diamond", "dry", "wet"]
    assert d["left_out"] == ["empty", "split"]
    assert d["filter"] == {"claim_type": ["actual", "hypothetical"]}


def test_a_kind_filter_leaves_out_a_narrative_with_no_kind(marked):
    d = scat_tools.layered(kind="scenario", root=marked).to_dict()
    assert d["narratives"] == ["diamond", "dry", "split"]
    assert d["left_out"] == ["empty", "wet"]
    d = scat_tools.layered(kind=["architecture"], root=marked).to_dict()
    assert d["narratives"] == ["wet"] and d["filter"] == {"kind": ["architecture"]}


def test_both_marks_filter_together(marked):
    d = scat_tools.layered(claim_type="actual", kind="scenario", root=marked).to_dict()
    assert d["narratives"] == ["diamond", "dry"]
    assert d["filter"] == {"claim_type": ["actual"], "kind": ["scenario"]}


def test_an_edge_keeps_only_the_kept_narratives_that_tell_it_and_its_status_follows(marked):
    full = {
        (e["from"], e["to"]): e
        for e in scat_tools.edge_table("holds", root=marked).to_dict()["rows"]
    }
    assert full[("farmers", "water")]["narratives"] == ["dry", "wet"]
    d = scat_tools.edge_table("holds", claim_type="actual", root=marked).to_dict()
    rows = {(e["from"], e["to"]): e for e in d["rows"]}
    assert rows[("farmers", "water")]["narratives"] == ["dry"]
    assert rows[("farmers", "water")]["status"] == "draft"  # wet is a stub; only dry tells it now
    assert ("towns", "cost") not in rows  # told only by split, which has no mark
    assert d["left_out"] == ["empty", "split", "wet"]


def test_the_edge_table_text_says_the_filter_and_what_it_left_out(marked):
    text = str(scat_tools.edge_table("holds", claim_type="actual", root=marked))
    assert text.splitlines()[:2] == [
        "filter: claim type actual",
        "left out by the filter (3): empty, split, wet",
    ]
    assert str(
        scat_tools.edge_table("holds", claim_type="actual", kind="scenario", root=marked)
    ).startswith("filter: claim type actual; kind scenario\n")


def test_a_trace_walks_only_the_edges_the_kept_narratives_tell(marked):
    d = scat_tools.trace("water", "both", claim_type="hypothetical", root=marked).to_dict()
    assert [n["name"] for n in d["down"]] == [
        "alert"
    ]  # wet tells water -> alert; dry's sensor is left out
    assert d["left_out"] == ["diamond", "dry", "empty", "split"]


def test_evidence_keeps_the_kept_narratives_and_their_edges(marked):
    d = scat_tools.evidence("water", claim_type="actual", root=marked).to_dict()
    assert [n["name"] for n in d["narratives"]] == ["dry"]
    assert {e["to"] for e in d["edges"] if e["from"] == "water"} == {"sensor"}
    assert d["filter"] == {"claim_type": ["actual"]}


def test_recurrence_counts_only_the_kept_narratives(marked):
    plain = {
        n["name"]: n["narrative_count"]
        for n in scat_tools.recurrence(root=marked).to_dict()["nodes"]
    }
    d = scat_tools.recurrence(claim_type="actual", root=marked).to_dict()
    kept = {n["name"]: n["narrative_count"] for n in d["nodes"]}
    assert plain["water"] == 2 and kept["water"] == 1
    assert d["left_out"] == ["empty", "split", "wet"]


def test_a_named_narrative_the_filter_leaves_out_is_reported_not_unknown(marked):
    d = scat_tools.fingerprint("wet", claim_type="actual", root=marked).to_dict()
    assert d["narratives"] == [] and "wet" in d["left_out"]
    d = scat_tools.layered(["wet", "dry"], claim_type="actual", root=marked).to_dict()
    assert d["narratives"] == ["dry"] and "wet" in d["left_out"]


def test_orphans_are_the_vaults_whatever_the_filter(marked):
    plain = scat_tools.layered(root=marked).to_dict().get("orphans")
    filtered = scat_tools.layered(claim_type="actual", root=marked).to_dict().get("orphans")
    assert plain == filtered


@pytest.mark.parametrize("name", [n for n in VIEWS if n != "fingerprint-one"])
def test_a_value_outside_the_set_is_refused_with_the_values(name, marked):
    r = VIEWS[name](claim_type="past", root=marked)
    assert not r.ok
    (ref,) = r.refused
    assert "`past` is not a claim type" in ref.why
    assert all(v in ref.fix for v in CLAIM_TYPES)
    r = VIEWS[name](kind="story", root=marked)
    assert not r.ok and "`story` is not a kind" in r.refused[0].why


def test_a_value_that_is_not_text_is_refused(marked):
    assert not scat_tools.layered(claim_type=3, root=marked).ok
    assert not scat_tools.layered(kind=[], root=marked).ok
    assert not scat_tools.layered(kind=["scenario", 1], root=marked).ok


def test_the_cli_takes_each_filter_and_repeats_it(marked, capsys):
    from scat_tools import cli

    code = cli.main(
        ["layered", "--root", str(marked), "--claim-type", "actual", "--claim-type", "hypothetical"]
    )
    out = capsys.readouterr().out
    assert code == 0
    assert out.splitlines()[0] == "filter: claim type actual or hypothetical"
    code = cli.main(["recurrence", "--root", str(marked), "--kind", "scenario", "--json"])
    assert code == 0 and '"kind": [\n      "scenario"' in capsys.readouterr().out
    assert cli.main(["trace", "water", "--root", str(marked), "--claim-type", "past"]) == 1


def test_no_code_branches_on_a_mark_but_the_value_check_and_the_filter():
    """R7: a narrative's mark is read in the graph (to hold it), checked against its value set (frontmatter), listed
    as an index column and compared in the filter (marks.py), and printed as a label beside a narrative's name in
    one plot (plots.py); nowhere else is it read."""
    src = Path(scat_tools.__file__).parent
    allowed = {
        "marks.py",
        "graph.py",
        "frontmatter.py",
        "index.py",
        "plots.py",
    }  # the cli only passes the option on
    reads = re.compile(
        r"(?<!args)\.claim_type\b|\b(?:nar|narr|narrative|n|x|item|entry|t)\.kind\b|fields\.get\([\"'](?:kind|claim_type)"
    )
    found = {
        f.name
        for f in src.rglob("*.py")
        if f.name not in allowed and any(reads.search(line) for line in f.read_text().splitlines())
    }
    assert found == set()
