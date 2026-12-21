"""R-2 (mission R-1): no SCAT or ANT word in the base, and R-11: the base imports no pairing.

Each check of `scripts/check_vocabulary.py` is shown by a planted failure in a copy of the base: a SCAT term
and an ANT term are planted and both are named; an ordinary English word is a hit in code and not in prose;
a planted import of a pairing is a hit.
"""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "check_vocabulary.py"
BASE = ROOT / "src" / "byoo"


def run(*args: str, base: Path | None = None) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPT), *args]
    if base is not None:
        cmd += ["--base", str(base)]
    return subprocess.run(cmd, check=False, capture_output=True, text=True, cwd=ROOT)


@pytest.fixture
def copy(tmp_path) -> Path:
    dest = tmp_path / "byoo"
    shutil.copytree(BASE, dest, ignore=shutil.ignore_patterns("__pycache__"))
    return dest


def plant(base: Path, text: str, name: str = "process/stage.py") -> None:
    with (base / name).open("a") as f:
        f.write("\n" + text + "\n")


def load_script():
    spec = importlib.util.spec_from_file_location("check_vocabulary", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_base_as_it_stands_has_no_hit():
    got = run()
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_planted_scat_term_and_a_planted_ant_term_are_both_named(copy):
    plant(copy, "# the stakeholder reads the page")
    plant(copy, 'ETHNOGRAPHER_NOTE = "an ethnographer confirms"', "process/admissibility.py")
    got = run(base=copy)
    assert got.returncode != 0
    out = got.stdout + got.stderr
    assert "stakeholder" in out and "process/stage.py" in out
    assert "ethnographer" in out and "process/admissibility.py" in out


def test_each_hit_is_named_with_its_file_line_and_source(copy):
    plant(copy, "# coder", "process/stage.py")
    got = run(base=copy)
    lines = [line for line in (got.stdout + got.stderr).splitlines() if "coder" in line]
    assert len(lines) == 1 and "stage.py:" in lines[0] and "SCAT" in lines[0]


def test_a_planted_term_in_a_name_or_a_non_python_file_is_found(copy):
    plant(copy, "def organiser():\n    return 1")
    (copy / "NOTES.md").write_text("see the ant-rdf brief\n")
    got = run(base=copy)
    out = got.stdout + got.stderr
    assert "organiser" in out and "ant-rdf" in out and "NOTES.md" in out


def test_the_terms_are_read_from_scats_process_instance_so_they_cannot_drift():
    from scat_tools.process import instance, status

    terms = load_script().scat_terms()
    onto = instance.ontology()
    for word in (*onto.stages, *(r.name for r in onto.roles), *(a.name for a in onto.actions)):
        assert word in terms or word in load_script().BASE_WORDS, word
    for word in (*status.STATUS_SCHEME.values, *status.STATUS_SCHEME.record_types):
        assert word in terms, word


def test_the_ant_terms_come_from_the_listed_file():
    mod = load_script()
    terms = mod.ant_terms(ROOT / "scripts" / "ant_terms.txt")
    assert "ethnographer" in terms and "actant" in terms
    assert not any(t.startswith("#") for t in terms)


@pytest.mark.parametrize(
    "text",
    ['KIND = "done"', "draft = 1", "def plan():\n    return 1", "class Narrative:\n    pass"],
    ids=["string value", "module name", "function name", "class name"],
)
def test_an_ordinary_word_is_a_hit_in_code(copy, text):
    plant(copy, text)
    got = run(base=copy)
    assert got.returncode != 0, got.stdout
    assert "SCAT" in got.stdout


def test_an_ordinary_word_is_not_a_hit_in_prose(copy):
    plant(copy, "# the work is done and a draft stands")
    plant(
        copy, 'def helper():\n    """This is a plan: the report is done, a draft."""\n    return 1'
    )
    got = run(base=copy)
    assert got.returncode == 0, got.stdout + got.stderr


def test_an_ordinary_word_as_a_part_of_another_word_or_a_local_is_not_a_hit(copy):
    plant(copy, 'LABEL = "plan-without-person"\n\n\ndef f():\n    draft = 1\n    return draft')
    got = run(base=copy)
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_missing_term_file_is_an_error_not_a_pass(tmp_path):
    got = subprocess.run(
        [sys.executable, str(SCRIPT), "--ant-terms", str(tmp_path / "none.txt")],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert got.returncode == 2 and "none.txt" in got.stderr


def test_imports_the_base_as_it_stands_has_no_hit():
    got = run("--imports")
    assert got.returncode == 0, got.stdout + got.stderr


def test_imports_of_a_pairing_or_of_the_domain_from_the_process_are_hits(copy):
    plant(copy, "import scat_tools", "process/port.py")
    plant(copy, "from byoo.domain import conform", "process/guard.py")
    plant(copy, "from scat_tools.process import instance", "domain/conform.py")
    got = run("--imports", base=copy)
    assert got.returncode != 0
    out = got.stdout + got.stderr
    assert out.count("scat_tools") >= 2 and "process/port.py" in out
    assert "byoo.domain" in out and "process/guard.py" in out and "domain/conform.py" in out


def test_the_domain_may_import_the_domain(copy):
    plant(copy, "from byoo.domain import conform", "domain/registry.py")
    assert run("--imports", base=copy).returncode == 0


@pytest.mark.parametrize(
    "text",
    [
        "def run_draft_check():\n    return 1",
        "class DraftMaker:\n    pass",
        "def synthesise_report():\n    return 1",
        "FOLLOW_UP_INDEX = 1",
        "class Base:\n    def merge_all(self):\n        return 1",
    ],
    ids=["snake function", "camel class", "two words", "upper constant", "method"],
)
def test_an_ordinary_word_inside_a_compound_declared_name_is_a_hit(copy, text):
    plant(copy, text)
    got = run(base=copy)
    assert got.returncode != 0, got.stdout
    assert "declared name" in got.stdout


def test_an_ordinary_word_in_a_local_or_an_attribute_is_still_not_a_hit(copy):
    plant(copy, "def f(x):\n    draft_copy = x.merge_all\n    return draft_copy")
    got = run(base=copy)
    assert got.returncode == 0, got.stdout + got.stderr


# ---- WP5f R-15: the agentic process's words (scripts/agentic_terms.txt), scanned like ANT's ----

AGENTIC = ROOT / "scripts" / "agentic_terms.txt"


def test_the_agentic_terms_come_from_the_listed_file_in_two_groups():
    mod = load_script()
    terms, ordinary = mod.agentic_terms(AGENTIC)
    for word in ("adr", "ace", "pm", "work package", "scope of work"):
        assert word in terms and word not in ordinary, word
    for word in ("decision", "decisions", "supervisor", "acceptance"):
        assert word in terms and word in ordinary, word
    assert ordinary <= set(terms)
    assert not any(t.startswith(("#", "[")) for t in terms)


def test_every_agentic_word_is_justified_in_its_file():
    for raw in AGENTIC.read_text().splitlines():
        body = raw.split("#", 1)
        if body[0].strip() and not body[0].strip().startswith("["):
            assert len(body) == 2 and body[1].strip(), f"no reason given: {raw!r}"


@pytest.mark.parametrize(
    "text",
    [
        "# the ADR records it",
        "# sent to the ACE",
        'NOTE = "ask the PM"',
        "# one work package at a time",
        "# a work_package here",
        "# the scope of work is approved",
        "# see the ace-gate",
    ],
    ids=[
        "adr",
        "ace",
        "pm in a string",
        "work package",
        "work_package",
        "scope of work",
        "ace hyphen",
    ],
)
def test_a_planted_distinctive_agentic_word_is_caught_anywhere(copy, text):
    plant(copy, text)
    got = run(base=copy)
    assert got.returncode != 0, got.stdout
    assert "agentic" in got.stdout


def test_a_planted_agentic_word_in_a_docstring_or_a_name_is_caught(copy):
    plant(copy, 'def helper():\n    """The supervisor... the ACE signs."""\n    return 1')
    plant(copy, "class ScopeOfWork:\n    pass", "process/admissibility.py")
    got = run(base=copy)
    out = got.stdout
    assert got.returncode != 0
    assert "'ace'" in out and "stage.py" in out
    assert "'scope of work'" in out and "admissibility.py" in out


@pytest.mark.parametrize(
    "text",
    [
        'KIND = "decision"',
        "def decision():\n    return 1",
        "class Supervisor:\n    pass",
        "ACCEPTANCE_RULE = 1",
        "def record_decisions():\n    return 1",
    ],
    ids=["string", "function", "class", "constant", "compound name"],
)
def test_an_ordinary_agentic_word_is_a_hit_in_code(copy, text):
    plant(copy, text)
    got = run(base=copy)
    assert got.returncode != 0, got.stdout
    assert "agentic" in got.stdout


def test_an_ordinary_agentic_word_is_not_a_hit_in_prose_a_local_or_a_part_of_another_word(copy):
    plant(copy, "# the decision stands; the supervisor accepts; acceptance follows; a decider")
    plant(
        copy,
        'def helper():\n    """The decision is the supervisor\'s acceptance."""\n'
        "    decision = 1\n    return decision",
    )
    plant(copy, 'DECIDER = "decider"\nLABEL = "decision-less"')
    got = run(base=copy)
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_word_added_to_the_agentic_file_is_caught(copy, tmp_path):
    terms = tmp_path / "agentic_terms.txt"
    terms.write_text("frobnicator  # a test word\n" + AGENTIC.read_text())
    plant(copy, "# the frobnicator turns")
    assert run(base=copy).returncode == 0
    got = subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(copy), "--agentic-terms", str(terms)],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert got.returncode != 0 and "frobnicator" in got.stdout and "agentic" in got.stdout


def test_a_word_added_under_the_ordinary_heading_is_scanned_in_code_only(copy, tmp_path):
    terms = tmp_path / "agentic_terms.txt"
    terms.write_text(AGENTIC.read_text() + "\n[ordinary]\nfrobnicate  # a test word\n")
    plant(copy, "# we frobnicate in prose")
    plant(copy, "def frobnicate():\n    return 1", "process/guard.py")
    got = subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(copy), "--agentic-terms", str(terms)],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    lines = [x for x in got.stdout.splitlines() if "frobnicate" in x]
    assert len(lines) == 1 and "guard.py" in lines[0] and "declared name" in lines[0]


def test_a_missing_agentic_file_is_an_error_not_a_pass(tmp_path):
    got = subprocess.run(
        [sys.executable, str(SCRIPT), "--agentic-terms", str(tmp_path / "none.txt")],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert got.returncode == 2 and "none.txt" in got.stderr


def test_the_contract_terms_already_in_the_base_still_pass():
    """`decider` (PC-12), `StatusGate` and prose uses of `decision` are in the base and are no hit."""
    got = run("--words")
    assert got.returncode == 0, got.stdout + got.stderr
    terms, _ = load_script().agentic_terms(AGENTIC)
    for word in ("decider", "gate", "statusgate", "status_gate"):
        assert word not in terms, word
    base_text = "\n".join(p.read_text() for p in BASE.rglob("*.py"))
    assert "StatusGate" in base_text and "decider" in base_text.lower()
