"""WP5c R-16: the base's completeness checkers return what SCAT's code returns, over the corpus of SCAT's suite.

For each of SCAT's rules that WP5b's D-1 (`docs/domain-rules.md`) puts in a DC-11 family, either the base's
checker, run over records with the rule stated as data, equals SCAT's function over every vault of the corpus, or
the rule stays on its function with the reason listed here. `scat_completeness_differential.py` does the
replay in SCAT's environment (this one does not install SCAT). Findings are compared as a set of distinct keys
(rule, page, link name): SCAT merges findings of equal text on one line, so multiplicity is not compared. A rule
must fire in the corpus, or nothing is proved. Elements held: DC-11.
"""

import gzip
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "tests" / "domain" / "data" / "scat_corpus.json.gz"
SCRIPT = ROOT / "tests" / "domain" / "scat_completeness_differential.py"
RULES_MD = ROOT / "docs" / "domain-rules.md"

ON_BASE = ["SCAT-LINK-DANGLING-BODY", "SCAT-UNCODED"]
ON_FUNCTION = {
    "SCAT-NOEDGES": (
        "it exists only from `done` and is silent for facts of the reading of the narrative (a malformed table, "
        "a statement that links, a node the account links): its edges come from three sources that are no "
        "reference field of a record, so the base's connectivity has nothing to count without the pairing's code"
    ),
    "SCAT-LINK-NOTINTABLE": (
        "its subject is a link at a line and column, not a record, and the relation is between that link and "
        "the row ends and statements of the same narrative; its tier follows status (a threshold to an error), "
        "so it is a coupling with a per-link finding, which coverage between two record types does not state"
    ),
}


def run_script(tmp_path: Path, corpus: Path = CORPUS, count: int = 1) -> dict:
    uv = shutil.which("uv")
    assert uv, "uv is needed to run SCAT's environment"
    out = tmp_path / "completeness.json"
    done = subprocess.run(
        [uv, "run", "--frozen", "--package", "scat-tools", "python", str(SCRIPT)]
        + [str(corpus), str(out), str(count), "--scratch", str(tmp_path / "vaults")],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=900,
    )
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-4000:]
    return json.loads(out.read_text())


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    return run_script(tmp_path_factory.mktemp("completeness"))


def dc11_rules() -> set[str]:
    rows = re.findall(
        r"^\| `(SCAT-[A-Z-]+)` \|.*\| completeness: [a-z ]+ \|", RULES_MD.read_text(), re.MULTILINE
    )
    return set(rows)


def test_every_dc11_rule_is_on_the_base_or_on_its_function_with_a_reason():
    assert dc11_rules() == set(ON_BASE) | set(ON_FUNCTION)
    assert not set(ON_BASE) & set(ON_FUNCTION)
    assert all(len(reason) > 40 for reason in ON_FUNCTION.values())


def test_the_corpus_is_the_suites_inputs(result):
    assert result["calls"] >= 2000 and result["vaults"] >= 1000


@pytest.mark.parametrize("rule", ON_BASE)
def test_the_base_returns_what_the_check_returns(result, rule):
    r = result["rules"][rule]
    assert r["oracle"] > 0, f"{rule} never fires in the corpus: nothing is proved"
    assert r.get("mismatch_vaults", 0) == 0, r["mismatches"]
    assert r["oracle"] == r["base"]


def test_a_defect_in_the_declaration_is_caught(tmp_path):
    """Seeded defect: SCAT-UNCODED declared with count 2 instead of 1; a cut of the corpus (its first 1200 calls) must fail."""
    with gzip.open(CORPUS, "rt", encoding="utf-8") as f:
        corpus = json.load(f)
    corpus["calls"] = corpus["calls"][:1200]
    small = tmp_path / "small.json.gz"
    with gzip.open(small, "wt", encoding="utf-8") as f:
        json.dump(corpus, f)
    r = run_script(tmp_path, small, count=2)["rules"]["SCAT-UNCODED"]
    assert r.get("mismatch_vaults", 0) > 0
