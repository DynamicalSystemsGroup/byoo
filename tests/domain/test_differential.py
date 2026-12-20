"""WP5b R-7: the shapes return what SCAT's check functions return, on every input of SCAT's own suite.

The corpus (`data/scat_corpus.json.gz`) is every call of the checks that SCAT's suite makes: the vault as its
files stood and the pages checked (recorded by `scat_corpus.py`, a pytest plugin, from a full run of the suite;
see the docstring there to record it again). `scat_differential.py` replays it in SCAT's environment (this
environment does not install SCAT), once through the check functions and once through the shapes over the graph
of the vault's records, by the conformance adapter, and writes for each rule how many findings each side made and
where they differ. A finding is its rule id, file, location (the `where` text, line and column the problem
names) and severity; two findings with all of these alike are one. Only the rules the shapes file states are
compared. The check functions stay where they are: nothing here switches SCAT to the engine.

Limit, stated plainly: findings are compared as a SET of distinct keys, so multiplicity is hidden. "The same
findings" means the same distinct findings, not the same counts (a function may report three findings at one
key where the shape reports one; SCAT's own `repeat` merges only identical messages). Message text is not compared.

Each rule is one test, and a rule must fire somewhere in the corpus: a rule that never fires proves nothing.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "tests" / "domain" / "data" / "scat_corpus.json.gz"
SHAPES = ROOT / "packages" / "scat-tools" / "ontology" / "rules.shacl"
DIFFERENTIAL = ROOT / "tests" / "domain" / "scat_differential.py"
RULES_INI = ROOT / "packages" / "scat-tools" / "src" / "scat_tools" / "checks" / "rules.ini"


def shape_rules(text: str) -> list[str]:
    return sorted(set(re.findall(r'conform:rule "([^"]+)"', text)))


RULES = shape_rules(SHAPES.read_text())


def replay(tmp_path: Path, corpus: Path = CORPUS, shapes: Path = SHAPES) -> dict:
    uv = shutil.which("uv")
    assert uv, "uv is needed to run SCAT's environment"
    out = tmp_path / "differential.json"
    done = subprocess.run(
        [uv, "run", "--frozen", "--package", "scat-tools", "python", str(DIFFERENTIAL)]
        + [str(corpus), str(shapes), str(out)],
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
    return replay(tmp_path_factory.mktemp("differential"))


def test_the_shapes_state_the_rules_of_the_registry_only(result):
    declared = set(re.findall(r"^\[(SCAT-[A-Z-]+)\]", RULES_INI.read_text(), re.MULTILINE))
    assert RULES and set(RULES) <= declared


def test_the_corpus_is_the_suites_inputs(result):
    assert result["calls"] >= 2000 and result["vaults"] >= 1000


@pytest.mark.parametrize("rule", RULES)
def test_the_shape_returns_what_the_check_returns(result, rule):
    r = result["rules"][rule]
    assert r["oracle"] > 0, f"{rule} never fires in the corpus: nothing is proved"
    assert r["oracle_dups"] <= r["oracle"]
    assert r.get("mismatch_calls", 0) == 0, r["mismatches"]
    assert r["oracle"] == r["shape"]


def test_a_defect_in_a_shape_is_caught(tmp_path):
    """Seeded defect: a status value left out of the value set. The same corpus (cut to its first calls) must fail."""
    import gzip

    with gzip.open(CORPUS, "rt", encoding="utf-8") as f:
        corpus = json.load(f)
    corpus["calls"] = corpus["calls"][:300]
    small = tmp_path / "small.json.gz"
    with gzip.open(small, "wt", encoding="utf-8") as f:
        json.dump(corpus, f)
    broken = tmp_path / "broken.shacl"
    text = SHAPES.read_text()
    assert 'sh:in ( "stub" "draft" "done" )' in text
    broken.write_text(text.replace('sh:in ( "stub" "draft" "done" )', 'sh:in ( "stub" "done" )'))
    r = replay(tmp_path, small, broken)["rules"]["SCAT-FM-STATUS"]
    assert r.get("mismatch_calls", 0) > 0
