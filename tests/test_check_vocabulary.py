"""R-11 of WP18: the vocabulary check keeps its identifier machinery and its import rule.

The first mission's word lists (SCAT, ANT, agentic, glossary) and the reading of `packages/*` for them are
dropped, so the check runs on a tree without `src/`, `packages/` or `docs/`. What stays is shown here on
synthetic bases built in the test, by planted failures: a word of a term file is a hit in prose or in code,
an ordinary English word is a hit in code only, and an import of a world model and rules package is a hit. With no files to scan the
check passes and says so.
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
HANG = 30
"""Seconds a subprocess of these tests may run before it is taken as hung."""


def run(*args: str, base: Path | None = None, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPT), *args]
    if base is not None:
        cmd += ["--base", str(base)]
    return subprocess.run(cmd, check=False, capture_output=True, text=True, cwd=cwd, timeout=HANG)


def load_script():
    spec = importlib.util.spec_from_file_location("check_vocabulary", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def base(tmp_path) -> Path:
    """A small synthetic base with a clean process side and a clean domain side."""
    dest = tmp_path / "byoo"
    for name in ("process/stage.py", "process/guard.py", "process/port.py", "domain/conform.py"):
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        (dest / name).write_text('"""A module."""\n\nVALUE = 1\n')
    return dest


def plant(base: Path, text: str, name: str = "process/stage.py") -> None:
    with (base / name).open("a") as f:
        f.write("\n" + text + "\n")


def terms_file(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "terms.txt"
    path.write_text(text)
    return path


def run_terms(base: Path, tmp_path: Path, text: str) -> subprocess.CompletedProcess:
    return run("--terms", str(terms_file(tmp_path, text)), base=base)


def scan_text(mod, tmp_path: Path, text: str, terms: dict, ordinary=frozenset(), name="probe.py"):
    """Scan one file holding `text` with the given terms; the hits."""
    f = tmp_path / name
    f.write_text(text + "\n")
    return mod.scan_file(f, Path(name), terms, ordinary)


# ---- a tree without src/, packages/ or docs/ passes, and says so ----


def synthetic_tree(root: Path) -> Path:
    """A tree as the pruning leaves it: the script, the licence and nothing to scan."""
    (root / "scripts").mkdir(parents=True)
    shutil.copy(SCRIPT, root / "scripts" / "check_vocabulary.py")
    shutil.copy(ROOT / "LICENSE", root / "LICENSE")
    for absent in ("src", "packages", "docs"):
        assert not (root / absent).exists()
    return root


def test_a_tree_without_the_default_roots_fails_and_names_them(tmp_path):
    tree = synthetic_tree(tmp_path / "tree")
    got = subprocess.run(
        [sys.executable, str(tree / "scripts" / "check_vocabulary.py")],
        check=False,
        capture_output=True,
        text=True,
        cwd=tree,
        timeout=HANG,
    )
    assert got.returncode == 1, got.stdout + got.stderr
    assert "no files to scan in" in got.stderr and "spec" in got.stderr


@pytest.mark.parametrize("flag", [[], ["--words"]], ids=["default", "words"])
def test_a_base_that_is_absent_fails_and_names_it(tmp_path, flag):
    got = run(*flag, base=tmp_path / "no-such-base")
    assert got.returncode == 1, got.stdout + got.stderr
    assert "no files to scan in" in got.stderr and "no-such-base" in got.stderr


def test_a_base_with_no_file_fails_and_names_it(tmp_path):
    (tmp_path / "empty" / "process").mkdir(parents=True)
    got = run(base=tmp_path / "empty")
    assert got.returncode == 1, got.stdout + got.stderr
    assert "no files to scan in" in got.stderr and "empty" in got.stderr


def test_one_empty_root_among_full_ones_fails(base, tmp_path):
    got = subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(base), str(tmp_path / "none")],
        check=False, capture_output=True, text=True, timeout=HANG,
    )  # fmt: skip
    assert got.returncode == 1 and "none" in got.stderr


def test_a_planted_term_in_a_spec_docstring_fails(tmp_path):
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "m.py").write_text('"""A module that frobnicates."""\n')
    got = run("--terms", str(terms_file(tmp_path, "frobnicate\n")), base=spec)
    assert got.returncode == 0  # a different word: no hit
    (spec / "m.py").write_text('"""A module that must frobnicate."""\n')
    got = run("--terms", str(terms_file(tmp_path, "frobnicate\n")), base=spec)
    assert got.returncode == 1 and "m.py:1: 'frobnicate'" in got.stdout


def allow_file(tmp_path: Path, row: str) -> Path:
    path = tmp_path / "allow.txt"
    path.write_text(row + "\n")
    return path


def planted_spec(tmp_path: Path) -> Path:
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "m.py").write_text('"""A module that must frobnicate."""\n')
    return spec


def test_an_allow_row_with_no_reason_fails(tmp_path):
    spec = planted_spec(tmp_path)
    allow = allow_file(tmp_path, "spec/m.py|frobnicate|1|")
    got = run(
        "--terms", str(terms_file(tmp_path, "frobnicate\n")), "--allow", str(allow), base=spec
    )
    assert got.returncode != 0 and "want path|term|count|reason" in got.stderr


def test_an_allowed_hit_passes_and_a_stale_row_fails(tmp_path):
    spec = planted_spec(tmp_path)
    terms = str(terms_file(tmp_path, "frobnicate\n"))
    allow = allow_file(tmp_path, "spec/m.py|frobnicate|1|the sample is data")
    got = run("--terms", terms, "--allow", str(allow), base=spec)
    assert got.returncode == 0 and "1 allowed hits" in got.stdout, got.stdout + got.stderr
    (spec / "m.py").write_text('"""A clean module."""\n')
    got = run("--terms", terms, "--allow", str(allow), base=spec)
    assert got.returncode == 1 and "stale allow entry" in got.stdout


DEFAULT_ROOTS = (
    "spec",
    "tests",
    "src",
    "notes/mission-2/architecture/contracts",
    "notes/mission-3",
    "notes/directions",
)
"""The prose check's roots when no --base is given (WP28-U19 adds the current mission's and directions' notes, WP41
the base's `src/`)."""


def default_roots_tree(tmp_path: Path, planted: str) -> subprocess.CompletedProcess:
    """A tree with a clean file in every default root and a term planted in `planted`; the run, no --base."""
    tree = synthetic_tree(tmp_path / "tree")
    for root in DEFAULT_ROOTS:
        (tree / root).mkdir(parents=True)
        (tree / root / "m.py").write_text('"""A clean module."""\n')
    (tree / planted / "m.py").write_text('"""A module that must frobnicate."""\n')
    terms = terms_file(tmp_path, "frobnicate\n")
    cmd = [sys.executable, str(tree / "scripts" / "check_vocabulary.py"), "--terms", str(terms)]
    return subprocess.run(cmd, check=False, capture_output=True, text=True, cwd=tree, timeout=HANG)


def test_a_planted_term_in_the_default_spec_root_fails_with_no_base(tmp_path):
    got = default_roots_tree(tmp_path, "spec")
    assert got.returncode == 1, got.stdout + got.stderr
    assert "spec/m.py:1: 'frobnicate'" in got.stdout


def test_the_current_missions_notes_and_the_directions_are_default_roots():
    mod = load_script()
    roots = {p.relative_to(mod.ROOT).as_posix() for p in mod.DEFAULT_BASES}
    assert {"notes/mission-3", "notes/directions"} <= roots, roots


@pytest.mark.parametrize("root", ["notes/mission-3", "notes/directions"])
def test_a_planted_term_in_a_notes_root_fails_with_no_base(tmp_path, root):
    got = default_roots_tree(tmp_path, root)
    assert got.returncode == 1, got.stdout + got.stderr
    assert f"{root}/m.py:1: 'frobnicate'" in got.stdout


def test_the_base_is_a_default_root_of_both_checks():
    """WP41, default 17: the prose and identifier checks read `src/` with no root given."""
    mod = load_script()
    assert "src" in {p.relative_to(mod.ROOT).as_posix() for p in mod.DEFAULT_BASES}
    assert "src" in mod.SCANNED


def test_a_planted_term_in_the_base_fails_with_no_base(tmp_path):
    got = default_roots_tree(tmp_path, "src")
    assert got.returncode == 1, got.stdout + got.stderr
    assert "src/m.py:1: 'frobnicate'" in got.stdout


def test_a_planted_retired_name_in_the_base_fails_the_identifier_check_with_no_root(tmp_path):
    tree = synthetic_tree(tmp_path / "tree")
    for root in ("spec", "tests", "src"):
        (tree / root).mkdir()
        (tree / root / "m.py").write_text('"""A clean module."""\n')
    (tree / "src" / "m.py").write_text("frobnicate = 1\n")
    terms = terms_file(tmp_path, "frobnicate\n")
    cmd = [
        sys.executable,
        str(tree / "scripts" / "check_vocabulary.py"),
        "--identifiers",
        "--terms",
    ]
    got = subprocess.run(
        [*cmd, str(terms)], check=False, capture_output=True, text=True, cwd=tree, timeout=HANG
    )
    assert got.returncode == 1, got.stdout + got.stderr
    assert "src/m.py" in got.stdout and "frobnicate" in got.stdout


def test_the_prose_check_passes_this_checkout_with_its_terms_and_allow_table():
    got = run(
        "--terms", str(ROOT / "scripts" / "vocabulary-prose-terms.txt"),
        "--allow", str(ROOT / "scripts" / "vocabulary-prose-allow.txt"),
    )  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr


def test_the_prose_terms_flag_answer_for_a_guards_or_the_adapters_reply(base):
    """6.14: *answer* is kept for an oracle's reply, so a guard's or the adapter's reply called so is a hit."""
    plant(base, "# a guard's answer is true, false or cannot be determined")
    plant(base, "# the reply is an adapter's answer, not a move's kind", "process/guard.py")
    plant(base, "# cannot be determined is an answer of an adapter", "process/port.py")
    plant(base, "# an oracle's answer is kept, and so is its answer", "domain/conform.py")
    got = run("--terms", str(ROOT / "scripts" / "vocabulary-prose-terms.txt"), base=base)
    assert got.returncode == 1, got.stdout + got.stderr
    hits = [line for line in got.stdout.splitlines() if "answer" in line]
    for name, term in (
        ("stage.py", "guard's answer"),
        ("guard.py", "adapter's answer"),
        ("port.py", "answer of an adapter"),
    ):
        assert any(name in line and term in line for line in hits), (name, term)
    assert not any("conform.py" in line for line in hits)


def test_the_import_rule_is_gone():
    got = run("--imports")
    assert got.returncode == 2 and "unrecognized arguments" in got.stderr


def test_the_tree_as_it_stands_has_no_hit():
    got = run()
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_base_with_files_and_no_word_list_passes_and_names_no_term(base):
    got = run(base=base)
    assert got.returncode == 0, got.stdout + got.stderr
    assert "vocabulary: no listed word in" in got.stdout and "(0 terms" in got.stdout


def test_the_script_holds_no_first_mission_word_list_and_reads_no_package():
    mod = load_script()
    for name in (
        "scat_terms", "ant_terms", "agentic_terms", "glossary_terms", "ant_entry_names",
        "agentic_entry_names", "glossary_entry_names", "ORDINARY", "BASE_WORDS", "BASE_NAMES",
        "ANT_COLLISIONS", "AGENTIC_COLLISIONS", "GLOSSARY_COLLISIONS",
    ):  # fmt: skip
        assert not hasattr(mod, name), name
    source = SCRIPT.read_text()
    assert '"packages"' not in source and "src/byoo" in source  # no path into packages/ is built
    assert "sys.path" not in source and "uv run --all-packages" not in source


# ---- the word scan: terms come from a term file; every hit is named with its file and line ----


def test_each_hit_is_named_with_its_file_line_and_source(base, tmp_path):
    plant(base, "# a stakeholder reads")
    got = run_terms(base, tmp_path, "stakeholder  # a test word\n")
    assert got.returncode == 1
    lines = [l for l in got.stdout.splitlines() if "stakeholder" in l]
    assert len(lines) == 1
    assert "stage.py:" in lines[0] and "term file" in lines[0] and "'stakeholder'" in lines[0]
    assert "1 problem(s)" in got.stderr


def test_a_planted_term_in_prose_a_name_or_a_non_python_file_is_found(base, tmp_path):
    plant(base, "def organiser():\n    return 1")
    plant(base, 'def helper():\n    """The stakeholder signs."""\n    return 1', "process/guard.py")
    (base / "NOTES.md").write_text("see the frob-brief\n")
    got = run_terms(base, tmp_path, "organiser\nstakeholder\nfrob-brief\n")
    out = got.stdout
    assert got.returncode == 1
    assert "organiser" in out and "stage.py" in out
    assert "stakeholder" in out and "guard.py" in out
    assert "frob-brief" in out and "NOTES.md" in out


def test_a_term_is_matched_whatever_its_case_and_as_a_whole_word_only(base, tmp_path):
    plant(base, "# STAKEHOLDER and Stakeholder, but stakeholders and astakeholder are other words")
    got = run_terms(base, tmp_path, "stakeholder\n")
    assert got.returncode == 1
    assert len([l for l in got.stdout.splitlines() if "stakeholder" in l and "stage.py" in l]) == 1


def test_a_clean_base_passes_with_the_term_count(base, tmp_path):
    got = run_terms(base, tmp_path, "stakeholder\n[ordinary]\ndraft\n")
    assert got.returncode == 0, got.stdout + got.stderr
    assert "(2 terms," in got.stdout


@pytest.mark.parametrize(
    "text",
    ['KIND = "draft"', "draft = 1", "def draft():\n    return 1", "class Draft:\n    pass"],
    ids=["string value", "module name", "function name", "class name"],
)
def test_an_ordinary_word_is_a_hit_in_code(base, tmp_path, text):
    plant(base, text)
    got = run_terms(base, tmp_path, "[ordinary]\ndraft\n")
    assert got.returncode != 0, got.stdout
    assert "term file" in got.stdout


def test_an_ordinary_word_is_not_a_hit_in_prose(base, tmp_path):
    plant(base, "# the work is done and a draft stands")
    plant(base, 'def helper():\n    """This is a draft: the report is done."""\n    return 1')
    got = run_terms(base, tmp_path, "[ordinary]\ndraft\ndone\n")
    assert got.returncode == 0, got.stdout + got.stderr


def test_an_ordinary_word_as_a_part_of_another_word_or_a_local_is_not_a_hit(base, tmp_path):
    plant(base, 'LABEL = "draft-copy"\n\n\ndef f():\n    draft = 1\n    return draft')
    got = run_terms(base, tmp_path, "[ordinary]\ndraft\n")
    assert got.returncode == 0, got.stdout + got.stderr


@pytest.mark.parametrize(
    "text",
    [
        "def run_draft_check():\n    return 1",
        "class DraftMaker:\n    pass",
        "def synthesise_draft():\n    return 1",
        "FOLLOW_UP_DRAFT = 1",
        "class Base:\n    def draft_all(self):\n        return 1",
    ],
    ids=["snake function", "camel class", "two words", "upper constant", "method"],
)
def test_an_ordinary_word_inside_a_compound_declared_name_is_a_hit(base, tmp_path, text):
    plant(base, text)
    got = run_terms(base, tmp_path, "[ordinary]\ndraft\n")
    assert got.returncode != 0, got.stdout
    assert "declared name" in got.stdout


def test_an_ordinary_word_in_a_local_or_an_attribute_is_still_not_a_hit(base, tmp_path):
    plant(base, "def f(x):\n    draft_copy = x.draft_all\n    return draft_copy")
    got = run_terms(base, tmp_path, "[ordinary]\ndraft\n")
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_term_file_holds_two_groups_and_comments(base, tmp_path):
    plant(base, "# the frobnicator turns; we frobnicate in prose")
    plant(base, "def frobnicate():\n    return 1", "process/guard.py")
    got = run_terms(
        base,
        tmp_path,
        "frobnicator  # a test word\n\n[ordinary]\nfrobnicate  # a test word\n[distinctive]\nzzz\n",
    )
    lines = [x for x in got.stdout.splitlines() if "frobnicat" in x]
    assert got.returncode != 0
    assert sorted(x.split("'")[1] for x in lines) == ["frobnicate", "frobnicator"]
    assert any("guard.py" in x and "declared name" in x for x in lines)
    assert any("stage.py" in x and "frobnicator" in x for x in lines)


def test_a_term_of_several_words_matches_a_hyphen_an_underscore_or_a_space(base, tmp_path):
    plant(base, "# the work package, the work_package and the work-package")
    got = run_terms(base, tmp_path, "work package\n")
    assert got.returncode == 1
    assert len([l for l in got.stdout.splitlines() if "'work package'" in l]) == 1


def test_a_missing_term_file_is_an_error_not_a_pass(base, tmp_path):
    got = run("--terms", str(tmp_path / "none.txt"), base=base)
    assert got.returncode == 2 and "none.txt" in got.stderr


def test_an_unknown_group_in_a_term_file_is_an_error(base, tmp_path):
    got = run_terms(base, tmp_path, "[weird]\nfrob\n")
    assert got.returncode != 0 and "unknown group" in got.stderr
    assert "Traceback" not in got.stderr


def test_the_old_entry_options_are_gone(base, tmp_path):
    for option in ("--ant-terms", "--agentic-terms"):
        got = run(option, str(terms_file(tmp_path, "frob\n")), base=base)
        assert got.returncode == 2 and "unrecognized arguments" in got.stderr, option


# ---- every term compiles to a pattern that matches its own spellings, and only those ----

SYNTHETIC_TERMS = ("stakeholder", "work package", "work-execution", "done_check", "tier 1")


def spellings(term: str) -> list[str]:
    """The spellings a term accepts: a hyphen or an underscore in it is either, a space in it is either or a
    space. Each is a whole-word match of the same words; nothing else is."""
    seps = ("-", "_", " ") if " " in term else ("-", "_")
    out = {term}
    for sep in seps:
        out.add(re.sub(r"[-_ ]", sep, term))
    return sorted(out)


@pytest.mark.parametrize("term", SYNTHETIC_TERMS)
def test_a_term_matches_each_of_its_spellings_and_only_those(term):
    mod = load_script()
    pattern = mod._word(term)
    for spelled in spellings(term):
        for text in (spelled, spelled.upper(), spelled.title()):
            assert pattern.search(mod._snake(f"see {text} here")), (term, text)
        assert not pattern.search(f"x{spelled}"), (term, "joined to a letter before")
        assert not pattern.search(f"{spelled}x"), (term, "joined to a letter after")
        assert not pattern.search(f"{spelled}9"), (term, "joined to a digit after")
    for other in re.findall(r"[-_ ]", term)[:1]:
        assert not pattern.search(term.replace(other, ".", 1)), (term, "another separator")
    if " " not in term and re.search(r"[-_]", term):
        assert not pattern.search(re.sub(r"[-_]", " ", term)), (term, "a space is not a hyphen")


@pytest.mark.parametrize("term", ["stakeholder", "draft"])
def test_an_ordinary_term_matches_itself_as_a_whole_word(term):
    pattern = load_script()._ordinary_word(term)
    assert pattern.search(f'"{term}"')
    assert not pattern.search(f"{term}s") and not pattern.search(f"x{term}")


def test_a_planted_hyphenated_term_with_no_twin_is_caught_in_code_and_in_prose(tmp_path):
    mod = load_script()
    term = "frob-nicate"
    for form in (term, term.replace("-", "_")):
        for text in (form, form.upper()):
            for plant_text in (f"# the {text} here", f'NOTE = "{text}"', f"{text} = 1"):
                got = scan_text(mod, tmp_path, plant_text, {term: "probe"})
                assert any(h.term == term for h in got), (term, plant_text)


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
    got = scan_text(mod, tmp_path, f"# the {term} turns", {term: "probe"})
    assert [h.term for h in got] == [term]
    assert scan_text(mod, tmp_path, "# the frobxnicate turns", {"frob.nicate": "probe"}) == []


def test_a_name_is_split_at_capitals_and_underscores(tmp_path):
    mod = load_script()
    assert mod._snake("StakeholderGate") == "stakeholder_gate"
    assert mod._snake("hasMoment") == "has_moment"
    got = scan_text(mod, tmp_path, "def hasMoment():\n    return 1", {"has moment": "probe"})
    assert [h.term for h in got] == ["has moment"]


# ---- the repository's licence text: skipped only as a byte-identical copy ----

LICENCE = ROOT / "LICENSE"


def test_a_byte_identical_copy_of_the_root_licence_is_not_scanned(base, tmp_path):
    assert "contributor" in LICENCE.read_text().lower()  # the text holds a listed word below
    (base / "LICENSE").write_bytes(LICENCE.read_bytes())
    got = run_terms(base, tmp_path, "contributor\n")
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_licence_copy_with_one_byte_changed_is_scanned_and_its_hits_fire(base, tmp_path):
    text = LICENCE.read_bytes()
    edited = text.replace(b"Apache License", b"Apache Licensf", 1)
    assert len(edited) == len(text) and sum(a != b for a, b in zip(text, edited)) == 1
    (base / "LICENSE").write_bytes(edited)
    got = run_terms(base, tmp_path, "contributor\n")
    out = got.stdout + got.stderr
    assert got.returncode != 0 and "LICENSE:" in out and "contributor" in out


def test_beside_a_skipped_licence_other_files_are_still_scanned(base, tmp_path):
    (base / "LICENSE").write_bytes(LICENCE.read_bytes())
    plant(base, "# the stakeholder reads the page")
    (base / "LICENSE-EXTRA").write_text("the stakeholder signs\n")
    (base / "NOTICE").write_text("the stakeholder is named\n")
    got = run_terms(base, tmp_path, "stakeholder\ncontributor\n")
    out = got.stdout + got.stderr
    assert got.returncode != 0
    for name in ("process/stage.py:", "LICENSE-EXTRA:", "NOTICE:"):
        assert any(name in line and "stakeholder" in line for line in out.splitlines()), name
    assert "/LICENSE:" not in out


def test_a_licence_copy_with_text_appended_is_scanned_and_its_hits_fire(base, tmp_path):
    (base / "LICENSE").write_bytes(LICENCE.read_bytes() + b"\nthe stakeholder signs\n")
    got = run_terms(base, tmp_path, "stakeholder\n")
    out = got.stdout + got.stderr
    assert got.returncode != 0
    assert any("/LICENSE:" in line and "stakeholder" in line for line in out.splitlines())


def test_a_licence_copy_with_other_line_endings_is_scanned_and_its_hits_fire(base, tmp_path):
    crlf = LICENCE.read_bytes().replace(b"\n", b"\r\n")
    assert crlf != LICENCE.read_bytes()
    (base / "LICENSE").write_bytes(crlf)
    got = run_terms(base, tmp_path, "contributor\n")
    out = got.stdout + got.stderr
    assert got.returncode != 0 and "/LICENSE:" in out and "contributor" in out
