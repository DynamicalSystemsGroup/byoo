"""R-2 (mission R-1): no SCAT or ANT word in the base, and R-11: the base imports no pairing.

Each check of `scripts/check_vocabulary.py` is shown by a planted failure in a copy of the base: a SCAT term
and an ANT term are planted and both are named; an ordinary English word is a hit in code and not in prose;
a planted import of a pairing is a hit.
"""

import importlib.util
import re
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


def test_the_ant_terms_come_from_the_entry():
    mod = load_script()
    terms = mod.ant_terms()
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


# ---- R-3 (WP6b-2 B1): the agentic process's words are read from the agentic entry (agentic_entry) ----

AGENTIC_DOC = ROOT / "docs" / "agentic" / "vocabulary.md"
HANG = 10
"""Seconds a subprocess of these tests may run before it is taken as hung."""

AGENTIC_RETIRED = (
    "adr", "adrs", "work package", "work packages", "work-package", "scope of work", "scopes of work",
    "driver log", "blast radius", "work breakdown", "work-execution", "work-acceptance", "ace", "pm",
    "chief engineer", "product owner", "product manager", "scrum master", "mandate", "milestone",
)  # fmt: skip
"""The `[distinctive]` words of the retired `scripts/agentic_terms.txt`, kept as a literal: the oracle."""

AGENTIC_RETIRED_ORDINARY = ("decision", "decisions", "supervisor", "supervisors", "acceptance")
"""The `[ordinary]` words of the retired file: scanned in code only, free in prose."""


def agentic_names() -> dict[str, list[str]]:
    """What the agentic entry declares, read here from the entry itself, not through the script."""
    from agentic_entry import process, vocabulary

    o = process.ONTOLOGY
    got = {
        "extra": list(vocabulary.EXTRAS),
        "role": [r.name for r in o.roles],
        "action": [a.name for a in o.actions],
        "attachment": [x.name for a in o.actions for x in a.attachments],
        "status": [v for s in o.status_schemes for v in s.values],
        "record type": [t for a in o.actions for t in a.writes],
        "tier": [t.name for t in process.TIERS.tiers],
    }
    assert tuple(got) == AGENTIC_KINDS
    return got


def agentic_collisions(mod, kind: str | None = None) -> set[str]:
    """The ruled agentic collisions, of one kind or of every kind."""
    return {w for w, k in mod.AGENTIC_COLLISIONS.items() if kind is None or k == kind}


def run_with(*args: str, base: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(base), *args],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=HANG,
    )


def test_the_agentic_term_file_is_retired_and_the_script_names_no_default_file():
    import inspect

    assert not (ROOT / "scripts" / "agentic_terms.txt").exists()
    assert "agentic_terms.txt" not in inspect.getsource(load_script())


def test_the_agentic_terms_come_from_the_entry_each_kind_with_its_source():
    terms = load_script().agentic_terms()
    assert terms["ace"] == terms["pm"] == "agentic role"
    assert terms["chief engineer"] == "agentic role"
    assert terms["acceptance"] == "agentic attachment" and "log entry" not in terms
    assert terms["revise entry"] == "agentic action"
    assert terms["adr"] == "agentic extra"


AGENTIC_KINDS = ("extra", "role", "action", "attachment", "status", "record type", "tier")
"""What the agentic entry declares: the names the script reads, by kind."""


@pytest.mark.parametrize("kind", AGENTIC_KINDS)
def test_every_name_the_agentic_entry_declares_is_a_term_or_a_ruled_collision(kind):
    mod = load_script()
    terms = mod.agentic_terms()
    assert agentic_names()[kind], kind
    for name in agentic_names()[kind]:
        word = name.lower() if kind == "extra" else words(name)
        assert word in terms or word in agentic_collisions(mod), (kind, name)


def missing_agentic(mod, tmp_path: Path) -> list[str]:
    """The retired agentic words the script would not catch as the retired file did: a distinctive word not
    caught in prose, or an ordinary word not caught in code or caught in prose, in any case."""
    terms, ordinary = mod.build_terms()
    out = []
    for word in (*AGENTIC_RETIRED, *AGENTIC_RETIRED_ORDINARY):
        for spelled in (word, word.upper(), word.title()):
            if word in AGENTIC_RETIRED_ORDINARY:
                caught = scan_text(mod, tmp_path, f'KIND = "{spelled}"', terms, ordinary)
                caught = caught and not scan_text(
                    mod, tmp_path, f"# the {spelled}", terms, ordinary
                )
            else:
                caught = scan_text(mod, tmp_path, f"# the {spelled} here", terms, ordinary)
            if not caught:
                out.append(word)
                break
    return out


def test_the_entry_terms_catch_every_word_of_the_retired_agentic_file(tmp_path):
    assert len(set(AGENTIC_RETIRED)) == len(AGENTIC_RETIRED)
    assert missing_agentic(load_script(), tmp_path) == []


@pytest.mark.parametrize("dropped", ["adr", "mandate", "driver log", "decision"])
def test_dropping_one_agentic_extra_turns_the_retired_words_pin_red(tmp_path, monkeypatch, dropped):
    from agentic_entry import vocabulary

    assert dropped in vocabulary.EXTRAS
    kept = {w: r for w, r in vocabulary.EXTRAS.items() if w != dropped}
    monkeypatch.setattr(vocabulary, "EXTRAS", kept)
    assert missing_agentic(load_script(), tmp_path) == [dropped]


def test_the_agentic_extras_have_a_reason_and_are_not_names_of_the_entry_already():
    from agentic_entry import vocabulary

    assert vocabulary.EXTRAS and all(r.strip() for r in vocabulary.EXTRAS.values())
    names = {words(n) for k, ns in agentic_names().items() if k != "extra" for n in ns}
    for word in vocabulary.EXTRAS:
        assert word == word.lower() == word.strip() and words(word) not in names, word
    assert set(vocabulary.ORDINARY) <= set(load_script().agentic_terms()) | names


def test_no_ordinary_agentic_word_weakens_a_distinctive_scat_or_ant_term():
    """A word distinctive for SCAT or ANT stays distinctive when the agentic entry also names it."""
    from agentic_entry import vocabulary
    from ant_entry import vocabulary as ant_vocabulary

    mod = load_script()
    _terms, ordinary = mod.build_terms()
    assert set(vocabulary.ORDINARY) <= ordinary
    ant_ordinary = set(ant_vocabulary.ORDINARY)
    for t in mod.scat_terms():
        assert t in mod.ORDINARY or t not in ordinary, t
    for t in mod.ant_terms():
        assert t in ant_ordinary or t.removesuffix("s") in ant_ordinary or t not in ordinary, t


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
        "# the revise_entry action runs",
        "# the chief-engineer accepts",
    ],
    ids=[
        "adr",
        "ace",
        "pm in a string",
        "work package",
        "work_package",
        "scope of work",
        "ace hyphen",
        "action",
        "role",
    ],
)
def test_a_planted_distinctive_agentic_word_is_caught_anywhere(copy, text):
    plant(copy, text)
    got = run_with(base=copy)
    assert got.returncode != 0, got.stdout
    assert "agentic" in got.stdout


def test_a_planted_agentic_word_in_a_docstring_or_a_name_is_caught(copy):
    plant(copy, 'def helper():\n    """The supervisor... the ACE signs."""\n    return 1')
    plant(copy, "class ScopeOfWork:\n    pass", "process/admissibility.py")
    got = run_with(base=copy)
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
    got = run_with(base=copy)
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
    got = run_with(base=copy)
    assert got.returncode == 0, got.stdout + got.stderr


def test_an_extra_agentic_file_adds_words_in_its_two_groups(copy, tmp_path):
    extra = tmp_path / "extra.txt"
    extra.write_text("frobnicator  # a test word\n[ordinary]\nfrobnicate  # a test word\n")
    plant(copy, "# the frobnicator turns; we frobnicate in prose")
    plant(copy, "def frobnicate():\n    return 1", "process/guard.py")
    assert run_with(base=copy).returncode == 0
    got = run_with("--agentic-terms", str(extra), base=copy)
    lines = [x for x in got.stdout.splitlines() if "frobnicat" in x]
    assert got.returncode != 0 and all("agentic" in x for x in lines)
    assert sorted(x.split("'")[1] for x in lines) == ["frobnicate", "frobnicator"]
    assert any("guard.py" in x and "declared name" in x for x in lines)


def test_a_missing_agentic_file_is_an_error_not_a_pass(tmp_path):
    got = run_with("--agentic-terms", str(tmp_path / "none.txt"), base=BASE)
    assert got.returncode == 2 and "none.txt" in got.stderr


def test_the_contract_terms_already_in_the_base_still_pass():
    """`decider` (PC-12), `StatusGate` and prose uses of `decision` are in the base and are no hit."""
    assert run("--words").returncode == 0
    terms = load_script().agentic_terms()
    for word in ("decider", "gate", "statusgate", "status_gate"):
        assert word not in terms, word
    base_text = "\n".join(p.read_text() for p in BASE.rglob("*.py"))
    assert "StatusGate" in base_text and "decider" in base_text.lower()


def doc_agentic_rows() -> dict[str, str]:
    """The rows of the collision table in docs/agentic/vocabulary.md: word -> kind."""
    rows: dict[str, str] = {}
    section = False
    for line in AGENTIC_DOC.read_text().splitlines():
        if line.startswith("## "):
            section = line.strip().lower() == "## the collisions"
            continue
        if section and line.startswith("| `"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            assert len(cells) >= 3 and cells[2], line
            rows[cells[0].strip("`")] = cells[1]
    return rows


def test_the_agentic_document_lists_the_script_collisions_with_a_ruling_each():
    assert doc_agentic_rows() == dict(load_script().AGENTIC_COLLISIONS)


SURFACE = ROOT / "packages" / "byoo-surface"
"""The surface's package, which the vocabulary check also scans (`tests/surface/test_vocabulary.py`)."""
RULED_IN = {"declared": BASE, "surface": SURFACE}
"""Each kind of agentic collision and the package whose own word it is."""


def test_each_agentic_collision_is_a_name_of_the_entry_and_a_word_of_the_package_it_names():
    """The list is as short as it can be: drop any word and the package whose word it is would hit."""
    mod = load_script()
    declared = {words(n) for k, ns in agentic_names().items() if k != "extra" for n in ns}
    assert set(mod.AGENTIC_COLLISIONS.values()) == set(RULED_IN)
    for word, kind in sorted(mod.AGENTIC_COLLISIONS.items()):
        assert word in declared, word
        assert mod.scan_vocabulary(RULED_IN[kind], {word: "agentic probe"}, frozenset()), word


@pytest.mark.parametrize("kind", sorted(RULED_IN))
def test_an_agentic_collision_unruled_would_be_a_hit(monkeypatch, kind):
    mod = load_script()
    for word in sorted(agentic_collisions(mod, kind)):
        monkeypatch.delitem(mod.AGENTIC_COLLISIONS, word)
        terms, ordinary = mod.build_terms()
        assert terms.get(word, "").startswith("agentic "), word
        hits = mod.scan_vocabulary(RULED_IN[kind], terms, ordinary)
        assert any(h.term == word for h in hits), word
        monkeypatch.undo()


def test_a_planted_agentic_word_not_ruled_is_still_caught_in_the_surface(tmp_path):
    copy = tmp_path / "byoo-surface"
    shutil.copytree(SURFACE, copy, ignore=shutil.ignore_patterns("__pycache__"))
    module = copy / "src" / "byoo_surface" / "forms.py"
    with module.open("a") as f:
        f.write("\n# the chief engineer signs\n\ndef revise_entry():\n    return 1\n")
    got = run_with(base=copy)
    assert got.returncode == 1, got.stdout
    assert "'chief engineer'" in got.stdout and "'revise entry'" in got.stdout


def test_the_base_imports_nothing_of_the_agentic_entry(copy):
    for path in BASE.rglob("*.py"):
        assert "agentic_entry" not in path.read_text(), path
    plant(copy, "import agentic_entry", "process/port.py")
    got = run_with("--imports", base=copy)
    assert got.returncode != 0 and "agentic_entry" in got.stdout


def test_an_agentic_entry_that_cannot_be_imported_is_an_error_not_a_pass(monkeypatch):
    mod = load_script()
    monkeypatch.setitem(sys.modules, "agentic_entry", None)
    for name in [m for m in sys.modules if m.startswith("agentic_entry.")]:
        monkeypatch.delitem(sys.modules, name)
    with pytest.raises(SystemExit) as err:
        mod.agentic_terms()
    assert "cannot read the agentic entry" in str(err.value)


# ---- R-13: ANT's terms are read from ANT's entry (ant_entry), not from a file ----

VOCABULARY_DOC = ROOT / "docs" / "ant" / "vocabulary.md"
ANT_CORE = (
    ROOT / "packages" / "ant-entry" / "src" / "ant_entry" / "cases" / "ontology"
    / "material-semiotics-core.ttl"
)  # fmt: skip
KINDS = (
    "record type", "field", "edge type", "value", "role", "action", "attachment", "tier", "extra"
)  # fmt: skip
"""What the entry declares: the names the script reads, by kind."""


def entry_names() -> dict[str, list[str]]:
    """The entry's names, read here from the entry itself, not from the script (an independent reading)."""
    from ant_entry import domain, process, vocabulary

    dom = domain.DOMAIN
    return {
        "extra": list(vocabulary.EXTRAS),
        "record type": list(dom.record_types),
        "field": [f.key for rt in dom.record_types.values() for f in rt.fields],
        "edge type": list(dom.edge_types),
        "value": [v.rsplit("#", 1)[-1] for vs in dom.value_sets().values() for v in vs],
        "role": [r.name for r in process.ONTOLOGY.roles],
        "action": [a.name for a in process.ONTOLOGY.actions],
        "attachment": [at.name for a in process.ONTOLOGY.actions for at in a.attachments],
        "tier": [t.name for t in process.TIERS.tiers],
    }


def words(name: str) -> str:
    """A name as lower-case words, split at capitals, hyphens and underscores (independent of the script)."""
    import re

    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name)
    return re.sub(r"[-_ ]+", " ", spaced).lower().strip()


def key(kind: str, name: str) -> str:
    """The term a name becomes: words for a declared name, the word as spelled for an extra."""
    return name.lower() if kind == "extra" else words(name)


def entry_ordinary() -> frozenset[str]:
    """The entry's words that are ordinary English, read from the entry (scanned in code only)."""
    from ant_entry import vocabulary

    return frozenset(vocabulary.ORDINARY)


def collisions(mod) -> set[str]:
    return {w for w, kind in mod.ANT_COLLISIONS.items() if kind == "declared"}


def scan_text(mod, tmp_path: Path, text: str, terms=None, ordinary=None, name="probe.py"):
    """Scan one file holding `text` with the script's own terms; the hits."""
    if terms is None:
        terms, ordinary = mod.build_terms()
    f = tmp_path / name
    f.write_text(text + "\n")
    return mod.scan_file(f, Path(name), terms, ordinary)


def test_the_ant_term_file_is_retired():
    assert not (ROOT / "scripts" / "ant_terms.txt").exists()


def test_the_script_names_no_term_file_default():
    import inspect

    assert "ant_terms.txt" not in inspect.getsource(load_script())


def test_the_ant_terms_come_from_the_entry_each_kind_with_its_source():
    terms = load_script().ant_terms()
    assert "ant record type" in terms["actant"].lower()
    assert "ant role" in terms["ethnographer"].lower() and "ant role" in terms["scribe"].lower()
    assert "ant action" in terms["ingest"].lower() and "ant action" in terms["upload"].lower()
    assert "ant attachment" in terms["confirmation"].lower()
    assert "ant tier" in terms["tier 1"].lower()
    assert (
        "ant edge type" in terms["speaks for"].lower() or "ant field" in terms["speaks for"].lower()
    )
    assert (
        "ant field" in terms["has moment"].lower() or "ant edge type" in terms["has moment"].lower()
    )
    assert "ant value" in terms["mediator"].lower()


@pytest.mark.parametrize("kind", KINDS)
def test_every_name_the_entry_declares_is_a_term_or_a_ruled_collision(kind):
    mod = load_script()
    terms = mod.ant_terms()
    names = entry_names()[kind]
    assert names, f"the entry declares no {kind}"
    for name in names:
        w = key(kind, name)
        assert w in terms or w in collisions(mod), (kind, name)


def test_no_term_is_blank_or_a_comment_and_the_names_of_ant_rdf_are_terms():
    terms = load_script().ant_terms()
    assert terms and all(t.strip() == t and t and not t.startswith("#") for t in terms)
    assert "ant-rdf" in terms and "ant_rdf" in terms


def test_the_plurals_of_the_record_types_and_the_roles_are_terms():
    terms = load_script().ant_terms()
    for word in ("actants", "inscriptions", "ethnographers", "scribes"):
        assert word in terms, word


@pytest.mark.parametrize("kind", KINDS)
def test_each_name_of_the_entry_is_caught_in_prose_or_in_code_when_planted(kind, tmp_path):
    """Every name of the kind, spelled as the entry spells it, is a hit wherever the scan applies to it: in a
    comment for a distinctive word, in a string value and a declared name for an ordinary English one."""
    mod = load_script()
    terms, ordinary = mod.build_terms()
    skipped = collisions(mod)
    for name in entry_names()[kind]:
        w = key(kind, name)
        if w in skipped:
            continue
        assert w in terms, name
        if w in ordinary:
            got = scan_text(mod, tmp_path, f'KIND = "{name.lower()}"', terms, ordinary)
        else:
            got = scan_text(mod, tmp_path, f"# the {name}", terms, ordinary)
        assert any(words(h.term) == words(w) for h in got), (kind, name, [str(h) for h in got])


def test_a_case_difference_does_not_hide_a_planted_ant_term(tmp_path):
    mod = load_script()
    for name in entry_names()["role"] + entry_names()["record type"][:3]:
        for spelled in (name.upper(), name.title(), name.swapcase()):
            got = scan_text(mod, tmp_path, f"# {spelled}")
            ordinary = words(name) in mod.build_terms()[1]
            assert bool(got) != ordinary, (spelled, [str(h) for h in got])


@pytest.mark.parametrize("kind", ["record type", "role", "action", "attachment", "tier"])
def test_a_planted_ant_term_from_the_entry_in_a_scratch_base_is_caught_and_named(copy, kind):
    mod = load_script()
    _terms, ordinary = mod.build_terms()
    skipped = collisions(mod)
    name = next(
        n for n in entry_names()[kind] if words(n) not in skipped and words(n) not in ordinary
    )
    plant(copy, f"# the {name} confirms", "process/admissibility.py")
    got = run(base=copy)
    assert got.returncode != 0, got.stdout
    hit = [x for x in got.stdout.splitlines() if "admissibility.py" in x]
    assert len(hit) == 1 and f"ANT {kind}" in hit[0] and repr(words(name)) in hit[0], got.stdout


def test_a_planted_ant_term_in_code_not_only_in_a_comment_is_caught(copy):
    name = entry_names()["role"][0]
    plant(copy, f'ROLE_LABEL = "{name}"', "process/guard.py")
    plant(copy, f"def {name}_of():\n    return 1", "process/port.py")
    got = run(base=copy)
    assert got.returncode != 0
    assert "guard.py" in got.stdout and "port.py" in got.stdout


def test_an_ordinary_word_of_the_entry_is_a_hit_in_code_and_not_in_prose(copy, tmp_path):
    mod = load_script()
    terms, ordinary = mod.build_terms()
    ant = mod.ant_terms()
    word = next(
        w
        for w in sorted(ant)
        if w in ordinary and " " not in w and w.removesuffix("s") in entry_ordinary()
    )
    assert word in ant
    assert scan_text(mod, tmp_path, f"# a {word} in prose", terms, ordinary) == []
    plant(copy, f'KIND = "{word}"', "process/guard.py")
    got = run(base=copy)
    assert got.returncode != 0 and "guard.py" in got.stdout and "ANT" in got.stdout


def test_a_collision_word_is_not_scanned_and_the_real_base_has_no_hit(copy):
    mod = load_script()
    for word in collisions(mod):
        plant(copy, f"# the {word} stands")
    got = run(base=copy)
    assert got.returncode == 0, got.stdout + got.stderr


def test_the_base_with_every_term_has_no_hit_from_scat_ant_or_agentic_words():
    mod = load_script()
    terms, ordinary = mod.build_terms()
    assert any(s.startswith("ANT ") for s in terms.values())
    assert any(s.startswith("SCAT ") for s in terms.values())
    assert any(s.startswith("agentic ") for s in terms.values())
    assert mod.scan_vocabulary(BASE, terms, ordinary) == []


# ---- the collisions: listed with their ruling, and the script's list pinned to the document's ----


def doc_collision_rows() -> dict[str, str]:
    """The rows of the collision table in docs/ant/vocabulary.md: word -> kind (column 2)."""
    rows: dict[str, str] = {}
    section = False
    for line in VOCABULARY_DOC.read_text().splitlines():
        if line.startswith("## "):
            section = line.strip().lower() == "## the collisions"
            continue
        if section and line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[0].lower() != "word":
                rows[cells[0].strip("`")] = cells[1]
    return rows


def test_the_document_lists_the_script_collisions_with_a_ruling_each():
    mod = load_script()
    rows = doc_collision_rows()
    assert {w: k for w, k in rows.items()} == dict(mod.ANT_COLLISIONS)
    for line in VOCABULARY_DOC.read_text().splitlines():
        if line.startswith("| `"):
            assert len(line.strip("|").split("|")) >= 3 and line.strip("|").split("|")[2].strip()


def test_scope_is_listed_as_a_base_word_and_ant_scope_as_not_carried():
    mod = load_script()
    assert mod.ANT_COLLISIONS["scope"] == "not carried"
    assert "scope" not in mod.ant_terms()
    assert "scope" in ANT_CORE.read_text().lower().replace("ant:scope", "scope")
    assert "ant:Scope" in ANT_CORE.read_text()
    text = "\n".join(p.read_text(errors="replace") for p in BASE.rglob("*.py"))
    assert "scope" in text.lower()


def test_each_declared_collision_is_a_name_of_the_entry_and_a_word_of_the_base(tmp_path):
    """The list is as short as it can be: drop any word and the real base would hit."""
    mod = load_script()
    declared = {n for names in entry_names().values() for n in map(words, names)}
    for word in sorted(collisions(mod)):
        assert word in declared, word
        hits = mod.scan_vocabulary(BASE, {word: "ANT probe"}, frozenset())
        assert hits, f"the base does not use {word!r}: remove it from ANT_COLLISIONS"


def test_an_entry_name_equal_to_a_base_word_not_in_the_list_is_a_hit(tmp_path, monkeypatch):
    """The ruling is explicit: an entry name that the base uses and the list does not rule is caught."""
    mod = load_script()
    monkeypatch.setitem(mod.ANT_COLLISIONS, "label", "not carried")
    terms, ordinary = mod.build_terms()
    assert "label" in terms
    assert mod.scan_vocabulary(BASE, terms, ordinary)


def test_a_not_carried_word_is_not_an_entry_term_and_ant_rdf_has_it():
    mod = load_script()
    terms = mod.ant_terms()
    for word, kind in mod.ANT_COLLISIONS.items():
        if kind == "not carried":
            assert word not in terms
            assert f"ant:{word.title()}" in ANT_CORE.read_text()
        else:
            assert kind == "declared"


# ---- the entry is read by the script, never imported by the base ----


def test_the_base_imports_nothing_of_the_entry(copy):
    for path in BASE.rglob("*.py"):
        assert "ant_entry" not in path.read_text(), path
    plant(copy, "import ant_entry", "process/port.py")
    plant(copy, "from ant_entry.domain import DOMAIN", "domain/conform.py")
    got = run("--imports", base=copy)
    assert got.returncode != 0
    assert got.stdout.count("ant_entry") >= 2 and "process/port.py" in got.stdout


def test_an_extra_term_file_adds_words_and_a_missing_one_is_an_error(copy, tmp_path):
    extra = tmp_path / "extra.txt"
    extra.write_text("frobnicator  # a test word\n")
    plant(copy, "# the frobnicator turns")
    assert run(base=copy).returncode == 0
    got = subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(copy), "--ant-terms", str(extra)],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert got.returncode != 0 and "frobnicator" in got.stdout and "ANT" in got.stdout


def test_the_plural_of_an_ordinary_entry_word_is_an_ordinary_word_too(tmp_path):
    """`practices` is as ordinary as `practice`: a hit in a string value, none in prose."""
    mod = load_script()
    terms, ordinary = mod.build_terms()
    plurals = [w for w in mod.ant_terms() if w.endswith("s") and w[:-1] in entry_ordinary()]
    assert {"practices", "perspectives", "translations"} <= set(plurals)
    for word in plurals:
        assert word in ordinary, word
        assert scan_text(mod, tmp_path, f"# the {word} say", terms, ordinary) == [], word
        assert scan_text(mod, tmp_path, f'KIND = "{word}"', terms, ordinary), word


# ---- coverage does not shrink: the retired file's words, frozen here as the oracle ----

RETIRED = (
    "ant-rdf", "ant_rdf", "ethnographer", "ethnographers", "facilitator", "scribe", "actant", "actants",
    "inscription", "inscriptions", "characterization", "characterisation", "characterizations",
    "perspective", "practice", "translation", "invariance", "ingest", "proposed", "reviewed", "confirmed",
    "committed", "surfaced", "lapsed", "forming",
)  # fmt: skip
"""The words of the retired `scripts/ant_terms.txt` (as it stood before the entry supplied ANT's terms), kept as a literal."""


def missing_retired(mod, tmp_path: Path) -> list[str]:
    """The retired words the script would not catch: not a term, or not a hit when planted (code for an
    ordinary English word, prose for the others), in any case."""
    terms, ordinary = mod.build_terms()
    out = []
    for word in RETIRED:
        for spelled in (word, word.upper(), word.title()):
            text = f'KIND = "{spelled}"' if word in ordinary else f"# the {spelled}"
            if word not in terms or not scan_text(mod, tmp_path, text, terms, ordinary):
                out.append(word)
                break
    return out


def test_the_entry_terms_plus_its_extras_hold_every_word_of_the_retired_file(tmp_path):
    assert len(RETIRED) == 25 and len(set(RETIRED)) == 25
    assert missing_retired(load_script(), tmp_path) == []


@pytest.mark.parametrize(
    "dropped", ["facilitator", "invariance", "lapsed", "characterisation", "ant-rdf"]
)
def test_dropping_one_extra_word_turns_the_retired_words_pin_red(tmp_path, monkeypatch, dropped):
    from ant_entry import vocabulary

    assert dropped in vocabulary.EXTRAS
    monkeypatch.setattr(
        vocabulary, "EXTRAS", {w: r for w, r in vocabulary.EXTRAS.items() if w != dropped}
    )
    assert missing_retired(load_script(), tmp_path) == [dropped]


def test_the_extras_are_declared_by_the_entry_with_a_reason_and_are_not_derivable_from_names():
    from ant_entry import vocabulary

    mod = load_script()
    assert vocabulary.EXTRAS and all(r.strip() for r in vocabulary.EXTRAS.values())
    names = {words(n) for kind, ns in entry_names().items() if kind != "extra" for n in ns}
    plural = {n + "s" for k in ("record type", "role") for n in map(words, entry_names()[k])}
    for word in vocabulary.EXTRAS:
        assert word == word.lower() and word.strip() == word
        assert words(word) not in names | plural, f"{word!r} is a name of the entry already"
        assert word in mod.ant_terms()
    assert set(vocabulary.ORDINARY) <= set(mod.ant_terms())
    assert not {"ant-rdf", "ant_rdf"} - set(vocabulary.EXTRAS)


def test_the_entry_source_names_no_work_package_or_decision():
    import re

    from ant_entry import vocabulary

    text = Path(vocabulary.__file__).read_text()
    assert not re.search(r"\b(WP\d|OD\d|U\d|default \d|D-\d)", text)


def test_the_script_holds_no_list_of_ant_words():
    """The script only reads: no retired word stands as a literal in it, and no ANT constant is left."""
    import ast

    mod = load_script()
    assert not hasattr(mod, "ANT_PAIRING_NAMES")
    tree = ast.parse(SCRIPT.read_text())
    docstrings = {
        id(n.body[0].value)
        for n in ast.walk(tree)
        if isinstance(n, ast.Module | ast.FunctionDef | ast.ClassDef)
        and n.body
        and isinstance(n.body[0], ast.Expr)
    }
    literals = {
        n.value.lower()
        for n in ast.walk(tree)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docstrings
    }
    assert not literals & set(RETIRED), literals & set(RETIRED)
    assert not set(RETIRED) & set(mod.ORDINARY)


@pytest.mark.parametrize("kind", ["extra"])
def test_a_planted_extra_from_the_entry_in_a_scratch_base_is_caught_and_named(copy, kind):
    mod = load_script()
    _terms, ordinary = mod.build_terms()
    name = next(w for w in entry_names()[kind] if w not in ordinary and w not in collisions(mod))
    plant(copy, f"# the {name} confirms", "process/admissibility.py")
    got = run(base=copy)
    assert got.returncode != 0, got.stdout
    hit = [x for x in got.stdout.splitlines() if "admissibility.py" in x]
    twins = [w for w in entry_names()[kind] if words(w) == words(name)]
    assert len(hit) == len(twins) and all("ANT extra" in x for x in hit), got.stdout


def test_each_ordinary_word_the_entry_declares_is_a_term_scanned_in_code_only(tmp_path):
    mod = load_script()
    terms, ordinary = mod.build_terms()
    assert entry_ordinary()
    for word in sorted(entry_ordinary()):
        assert word in terms and word in ordinary, word
        assert scan_text(mod, tmp_path, f"# the {word} here", terms, ordinary) == [], word
        assert scan_text(mod, tmp_path, f'KIND = "{word}"', terms, ordinary), word


RETIRED_ORDINARY = (
    "practice", "perspective", "translation", "ingest", "proposed", "reviewed", "confirmed",
    "committed", "surfaced", "lapsed", "forming",
)  # fmt: skip
"""The words the script's own `ORDINARY` list held for ANT before the entry declared them: they stay free in prose."""


def test_the_ant_words_that_were_ordinary_are_still_scanned_in_code_only(tmp_path):
    mod = load_script()
    terms, ordinary = mod.build_terms()
    for word in RETIRED_ORDINARY:
        assert word in terms and word in ordinary, word
        assert scan_text(mod, tmp_path, f"# the {word} here", terms, ordinary) == [], word
        assert scan_text(mod, tmp_path, f'KIND = "{word}"', terms, ordinary), word


# ---- an entry that cannot be read is an error, never an empty term set or a pass ----

UNREADABLE = (
    "import runpy, sys\n"
    "sys.modules['ant_entry'] = None  # an import of ant_entry now raises ImportError\n"
    f"sys.argv = [{str(SCRIPT)!r}, *sys.argv[1:]]\n"
    f"runpy.run_path({str(SCRIPT)!r}, run_name='__main__')\n"
)


def run_without_the_entry(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-c", UNREADABLE, *args],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


def test_an_entry_that_cannot_be_imported_is_an_error_with_a_message_not_a_pass():
    got = run_without_the_entry("--words")
    assert got.returncode == 1, got.stdout + got.stderr
    assert "cannot read ANT's entry" in got.stderr and "uv run --all-packages" in got.stderr
    assert "no SCAT, ANT or agentic word" not in got.stdout


def test_the_loader_raises_when_the_entry_cannot_be_imported_and_never_returns_no_terms(
    monkeypatch,
):
    mod = load_script()
    monkeypatch.setitem(sys.modules, "ant_entry", None)
    for name in [m for m in sys.modules if m.startswith("ant_entry.")]:
        monkeypatch.delitem(sys.modules, name)
    with pytest.raises(SystemExit) as err:
        mod.ant_terms()
    assert "cannot read ANT's entry" in str(err.value)
    with pytest.raises(SystemExit):
        mod.build_terms()


def test_the_import_rule_alone_does_not_need_the_entry():
    got = run_without_the_entry("--imports")
    assert got.returncode == 0, got.stdout + got.stderr


# ---- every term compiles to a pattern that matches its own spellings, and only those ----


def spellings(term: str) -> list[str]:
    """The spellings a term accepts: a hyphen or an underscore in it is either, a space in it is either or a
    space. Each is a whole-word match of the same words; nothing else is."""
    seps = ("-", "_", " ") if " " in term else ("-", "_")
    out = {term}
    for sep in seps:
        out.add(re.sub(r"[-_ ]", sep, term))
    return sorted(out)


def test_every_term_of_the_real_list_matches_each_of_its_spellings_and_only_those():
    mod = load_script()
    terms, ordinary = mod.build_terms()
    assert len(terms) >= 173
    for term in terms:
        if term in ordinary:
            continue
        pattern = mod._word(term)
        for spelled in spellings(term):
            for text in (spelled, spelled.upper(), spelled.title()):
                norm = mod._snake(f"see {text} here")
                assert pattern.search(norm), (term, text)
            assert not pattern.search(f"x{spelled}"), (term, "joined to a letter before")
            assert not pattern.search(f"{spelled}x"), (term, "joined to a letter after")
            assert not pattern.search(f"{spelled}9"), (term, "joined to a digit after")
        for other in re.findall(r"[-_ ]", term)[:1]:
            wrong = term.replace(other, ".", 1)
            assert not pattern.search(wrong), (term, "another separator", wrong)
        if " " not in term and re.search(r"[-_]", term):
            assert not pattern.search(re.sub(r"[-_]", " ", term)), (term, "a space is not a hyphen")


def test_every_ordinary_term_of_the_real_list_matches_itself_as_a_whole_word():
    mod = load_script()
    terms, ordinary = mod.build_terms()
    for term in terms:
        if term in ordinary:
            pattern = mod._ordinary_word(term)
            assert pattern.search(f'"{term}"'), term
            assert not pattern.search(f"{term}s") and not pattern.search(f"x{term}"), term


def hyphenated_without_a_twin(terms) -> list[str]:
    """Hyphenated terms whose underscore and space forms are no term: only a correct pattern catches them."""
    return sorted(
        t
        for t in terms
        if "-" in t and t.replace("-", "_") not in terms and t.replace("-", " ") not in terms
    )


def test_there_are_hyphenated_terms_with_no_twin_to_catch_them_by_accident():
    terms, _ = load_script().build_terms()
    twinless = hyphenated_without_a_twin(terms)
    assert {"work-execution", "work-acceptance", "done-check"} <= set(twinless), twinless


def test_a_planted_hyphenated_term_with_no_twin_is_caught_in_code_and_in_prose(tmp_path):
    mod = load_script()
    terms, ordinary = mod.build_terms()
    for term in hyphenated_without_a_twin(terms):
        assert term not in ordinary
        for form in (term, term.replace("-", "_")):
            for text in (form, form.upper()):
                for plant_text in (f"# the {text} here", f'NOTE = "{text}"', f"{text} = 1"):
                    got = scan_text(mod, tmp_path, plant_text, terms, ordinary)
                    assert any(h.term == term for h in got), (term, plant_text)


def test_a_synthetic_hyphenated_term_from_the_extra_file_is_caught_in_a_scratch_base(
    copy, tmp_path
):
    extra = tmp_path / "extra.txt"
    extra.write_text("frob-nicate  # a test word with no underscore twin\n")
    plant(copy, "# the frob-nicate turns")
    plant(copy, 'LABEL = "FROB-NICATE"', "process/guard.py")
    got = subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(copy), "--ant-terms", str(extra)],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    lines = [x for x in got.stdout.splitlines() if "frob-nicate" in x and "'" in x]
    assert got.returncode != 0 and len(lines) == 2, got.stdout
    assert any("stage.py" in x for x in lines) and any("guard.py" in x for x in lines)


@pytest.mark.parametrize("term", ["frob.nicate", "c++", "a(b)", "x[1]", "f?o|o"])
def test_a_term_with_a_regex_special_character_matches_only_itself(tmp_path, term):
    """A character of the pattern language in a term is a plain character: the pattern compiles, finds the
    term as written, and finds nothing the character would stand for as a pattern (`.` for any letter)."""
    mod = load_script()
    pattern = mod._word(term)
    assert pattern.search(f"see {term} here")
    assert pattern.search(term.upper().lower())
    for other in ("frobxnicate", "c+", "cc", "a(c)", "x1", "fo", "f?o", "ooo", "oo"):
        if other != term:
            assert not pattern.search(other), (term, other)
    got = scan_text(mod, tmp_path, f"# the {term} turns", {term: "ANT probe"}, frozenset())
    assert [h.term for h in got] == [term]
    assert (
        scan_text(
            mod, tmp_path, "# the frobxnicate turns", {"frob.nicate": "ANT probe"}, frozenset()
        )
        == []
    )


# ---- the repository's licence text (WP8 W-A, ACE ruling): skipped only as a byte-identical copy --------

LICENCE = ROOT / "LICENSE"


def test_a_byte_identical_copy_of_the_root_licence_is_not_scanned(copy):
    assert "contributor" in LICENCE.read_text().lower()  # the text holds a SCAT word
    (copy / "LICENSE").write_bytes(LICENCE.read_bytes())
    got = run(base=copy)
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_licence_copy_with_one_byte_changed_is_scanned_and_its_hits_fire(copy):
    text = LICENCE.read_bytes()
    edited = text.replace(b"Apache License", b"Apache Licensf", 1)
    assert len(edited) == len(text) and sum(a != b for a, b in zip(text, edited)) == 1
    (copy / "LICENSE").write_bytes(edited)
    got = run(base=copy)
    out = got.stdout + got.stderr
    assert got.returncode != 0 and "LICENSE:" in out and "contributor" in out


def test_beside_a_skipped_licence_other_files_are_still_scanned(copy):
    (copy / "LICENSE").write_bytes(LICENCE.read_bytes())
    plant(copy, "# the stakeholder reads the page")
    (copy / "LICENSE-EXTRA").write_text("the stakeholder signs\n")
    (copy / "NOTICE").write_text("the stakeholder is named\n")
    got = run(base=copy)
    out = got.stdout + got.stderr
    assert got.returncode != 0
    for name in ("process/stage.py:", "LICENSE-EXTRA:", "NOTICE:"):
        assert any(name in line and "stakeholder" in line for line in out.splitlines()), name
    assert "/LICENSE:" not in out


def test_a_licence_copy_with_text_appended_is_scanned_and_its_hits_fire(copy):
    (copy / "LICENSE").write_bytes(LICENCE.read_bytes() + b"\nthe stakeholder signs\n")
    got = run(base=copy)
    out = got.stdout + got.stderr
    assert got.returncode != 0
    assert any("/LICENSE:" in line and "stakeholder" in line for line in out.splitlines())


def test_a_licence_copy_with_other_line_endings_is_scanned_and_its_hits_fire(copy):
    crlf = LICENCE.read_bytes().replace(b"\n", b"\r\n")
    assert crlf != LICENCE.read_bytes()
    (copy / "LICENSE").write_bytes(crlf)
    got = run(base=copy)
    out = got.stdout + got.stderr
    assert got.returncode != 0 and "/LICENSE:" in out and "contributor" in out


# ---- WP6b-2 R-3 (B2): the glossary's terms are read from the glossary entry, each collision ruled ----

GLOSSARY_DOC = ROOT / "docs" / "glossary" / "alignment.md"
GLOSSARY_KINDS = ("extra", "record type", "field", "value", "tier")


def glossary_names() -> dict[str, list[str]]:
    """What the glossary entry declares, read here from the entry itself, not through the script."""
    from glossary_entry import domain, vocabulary

    dom = domain.DOMAIN
    return {
        "extra": list(vocabulary.EXTRAS),
        "record type": list(dom.record_types),
        "field": [f.key for rt in dom.record_types.values() for f in rt.fields],
        "value": [v for vs in dom.value_sets().values() for v in vs],
        "tier": list(domain.TIERS),
    }


def doc_glossary_rows() -> dict[str, str]:
    """The rows of the collision table in docs/glossary/alignment.md: word -> kind."""
    rows: dict[str, str] = {}
    section = False
    for line in GLOSSARY_DOC.read_text().splitlines():
        if line.startswith("## "):
            section = line.strip() == "## Vocabulary collisions"
            continue
        if section and line.startswith("| `"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            assert len(cells) >= 3 and cells[2], line
            rows[cells[0].strip("`")] = cells[1]
    return rows


def test_the_glossary_terms_come_from_the_entry_each_kind_with_its_source():
    terms = load_script().glossary_terms()
    assert terms["canonical definition"] == terms["canonical definitions"] == "glossary record type"
    assert terms["trusts"] == "glossary record type"
    assert terms["signed off by"] == terms["definition text"] == "glossary field"
    assert terms["inferred"] == "glossary value"
    assert terms["knowledge complex"] == "glossary extra"


@pytest.mark.parametrize("kind", GLOSSARY_KINDS)
def test_every_name_the_glossary_entry_declares_is_a_term_or_a_ruled_collision(kind):
    mod = load_script()
    terms = mod.glossary_terms()
    declared = {w for w, k in mod.GLOSSARY_COLLISIONS.items() if k == "declared"}
    assert glossary_names()[kind], kind
    for name in glossary_names()[kind]:
        assert key(kind, name) in terms or key(kind, name) in declared, (kind, name)


def test_the_glossary_document_lists_the_script_collisions_with_a_ruling_each():
    assert doc_glossary_rows() == dict(load_script().GLOSSARY_COLLISIONS)


def test_each_glossary_collision_is_a_word_of_the_base_or_the_surface_and_a_declared_one_a_name():
    """The list is as short as it can be: drop any word and the base or the surface would hit."""
    mod = load_script()
    names = {key(k, n) for k, ns in glossary_names().items() if k != "extra" for n in ns}
    for word, kind in mod.GLOSSARY_COLLISIONS.items():
        assert (word in names) == (kind == "declared"), word
        probe = {word: "glossary probe"}
        hits = mod.scan_vocabulary(BASE, probe, frozenset()) + mod.scan_vocabulary(
            SURFACE, probe, frozenset()
        )
        assert hits, f"neither the base nor the surface uses {word!r}"


def test_a_glossary_collision_unruled_would_be_a_hit(monkeypatch):
    mod = load_script()
    monkeypatch.delitem(mod.GLOSSARY_COLLISIONS, "term")
    terms, ordinary = mod.build_terms()
    assert terms.get("term") == "glossary record type"
    assert mod.scan_vocabulary(BASE, terms, ordinary)


@pytest.mark.parametrize(
    "text, word",
    [
        ("# the canonical definitions", "canonical definitions"),
        ("# a canonical definition here", "canonical definition"),
        ('KIND = "signedOffBy"', "signed off by"),
        ('ROUTE = "inferred"', "inferred"),
        ("# kcg holds it", "kcg"),
    ],
)
def test_a_planted_glossary_word_is_caught(tmp_path, text, word):
    hits = scan_text(load_script(), tmp_path, text)
    assert word in {h.term for h in hits}, hits


def test_an_ordinary_glossary_word_is_a_hit_in_code_and_not_in_prose(tmp_path):
    mod = load_script()
    assert "inferred" in _import_ordinary()
    assert scan_text(mod, tmp_path, 'X = "inferred"') and not scan_text(mod, tmp_path, "# inferred")


def _import_ordinary() -> frozenset[str]:
    from glossary_entry import vocabulary

    return vocabulary.ORDINARY


def test_the_base_imports_nothing_of_the_glossary_entry(copy):
    mod = load_script()
    for path in BASE.rglob("*.py"):
        assert "glossary_entry" not in path.read_text(), path
    plant(copy, "import glossary_entry", "process/port.py")
    assert any("glossary_entry" in p for p in mod.scan_imports(copy))


def test_the_base_imports_nothing_of_the_registry(copy):
    mod = load_script()
    for path in BASE.rglob("*.py"):
        assert "byoo_registry" not in path.read_text(), path
    plant(copy, "from byoo_registry import pairing", "process/port.py")
    assert any("byoo_registry" in p for p in mod.scan_imports(copy))
