"""The vocabulary check on identifiers: it fails on a retired code name of any kind and passes the checkout.

The extractor reads the syntax tree of every `.py` file and the keys of every `.yaml` file under the scanned
roots, and the names of the files and folders; the terms file names the code names retired in every sense; the
allow table lists, per file and term, how many hits are allowed and why. These tests plant small trees and show
each kind of name read, each fault found, and each way the allow table fails; then they run the check on this
checkout, where the transitional entries that the renaming units remove are the only ones that may remain.

The planted sources are strings: the check does not read string values, so the retired words in them are data.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
from terms_from_list import TERM_KINDS, pin_problems, table_terms

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check_vocabulary.py"
TERMS = ROOT / "scripts" / "vocabulary-terms.txt"
ALLOW = ROOT / "scripts" / "vocabulary-allow.txt"
RENAME_LIST = ROOT / "work-packages" / "WP20-rename-list.md"
HANG = 60
PLANTED_TERMS = (
    "step\nclass decl\nverbose\nattribute: logging\n[allowed]\nverbose store\nverbose persistence\n"
)


def load_script():
    spec = importlib.util.spec_from_file_location("check_vocabulary", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MOD = load_script()


def write_tree(tmp_path: Path, files: dict[str, str]) -> Path:
    tree = tmp_path / "tree"
    for name, text in files.items():
        (tree / name).parent.mkdir(parents=True, exist_ok=True)
        (tree / name).write_text(text)
    return tree


def check(tmp_path, files, allow=None, terms=PLANTED_TERMS, *extra):
    """Run the CLI check on a planted tree; its allow table is written when given."""
    tree = write_tree(tmp_path, files)
    terms_file = tmp_path / "terms.txt"
    terms_file.write_text(terms)
    cmd = [sys.executable, str(SCRIPT), "--identifiers", "--terms", str(terms_file)]
    cmd += ["--roots", str(tree), "--relative-to", str(tree), *extra]
    if allow is not None:
        (tmp_path / "allow.txt").write_text(allow)
        cmd += ["--allow", str(tmp_path / "allow.txt")]
    return subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=HANG)


def read(source: str) -> set[tuple[str, str]]:
    return {(kind, name) for _, kind, name in MOD.python_identifiers(source)}


# (a) the extractor yields each kind of name

KINDS = [
    ("def alpha(): pass", "function", "alpha"),
    ("async def alpha(): pass", "function", "alpha"),
    ("class Beta: pass", "class", "Beta"),
    ("def f(gamma): pass", "parameter", "gamma"),
    ("def f(a, /, b, *, delta): pass", "parameter", "delta"),
    ("def f(*epsilon): pass", "parameter", "epsilon"),
    ("def f(**zeta): pass", "parameter", "zeta"),
    ("g = lambda eta: eta", "parameter", "eta"),
    ("x.theta", "attribute", "theta"),
    ("f(iota=1)", "keyword argument", "iota"),
    ("from m import kappa", "imported name", "kappa"),
    ("import lam.mu", "imported name", "lam.mu"),
    ("import m as nu", "import alias", "nu"),
    ("from m import q as xi", "import alias", "xi"),
    ("from omicron.pi import q", "import module", "omicron.pi"),
    ("class A:\n    rho: int = 1", "field", "rho"),
    ("SIGMA = 1", "name", "SIGMA"),
    ("def f():\n    global tau", "global name", "tau"),
    ("def f():\n    def g():\n        nonlocal upsilon", "global name", "upsilon"),
    ("match x:\n    case [1, *phi]: pass", "match capture", "phi"),
    ("match x:\n    case {'k': 1, **chi}: pass", "match capture", "chi"),
    ("match x:\n    case psi: pass", "match capture", "psi"),
    ("match x:\n    case [1] as omega: pass", "match capture", "omega"),
    ("def f[Alef](): pass", "type parameter", "Alef"),
    ("try:\n    pass\nexcept E as bet: pass", "name", "bet"),
    ("def test_gimel(): pass", "test name", "test_gimel"),
    ("@m.parametrize('x', [1], ids=['dalet', 'he vav'])\ndef t(x): pass", "test id", "dalet"),
    ("@m.parametrize('x', [1], ids=('he vav',))\ndef t(x): pass", "test id", "he vav"),
    ("p = pytest.param(1, id='zayin')", "test id", "zayin"),
]


@pytest.mark.parametrize(("source", "kind", "name"), KINDS, ids=[f"{k}-{n}" for _, k, n in KINDS])
def test_the_extractor_yields_each_kind_of_name(source, kind, name):
    assert (kind, name) in read(source)


def test_the_extractor_gives_the_line_of_a_name():
    assert MOD.python_identifiers("x = 1\n\n\ndef het(): pass\n").count((4, "function", "het")) == 1


def test_the_extractor_reads_no_string_docstring_comment_or_f_string():
    source = '"""tet."""\nx = "yod"  # kaf\ny = f"lamed {1}"\n\n\ndef f():\n    """mem"""\n'
    names = {name for _, _, name in MOD.python_identifiers(source)}
    assert names == {"x", "y", "f"}


def test_the_extractor_yields_yaml_keys_at_any_depth_and_none_of_the_values():
    text = "nun:\n  samekh: [ayin, {pe: 1}]\n---\ntsadi: qof\n"
    assert {(k, n) for _, k, n in MOD.yaml_keys(text)} == {
        ("yaml key", "nun"),
        ("yaml key", "samekh"),
        ("yaml key", "pe"),
        ("yaml key", "tsadi"),
    }
    assert (2, "yaml key", "samekh") in MOD.yaml_keys(text)


def test_the_extractor_yields_the_names_of_files_and_folders(tmp_path):
    tree = write_tree(
        tmp_path, {"spec/rosh/test_shin.py": "", "spec/tav.yaml": "", "spec/n.txt": ""}
    )

    def of(rel: str) -> list[tuple[int, str, str]]:
        return MOD.file_identifiers(tree / rel, Path(rel))

    assert of("spec/rosh/test_shin.py") == [(0, "module name", "test_shin")]
    assert of("spec/tav.yaml") == [(0, "file name", "tav")]
    assert of("spec/n.txt") == [(0, "file name", "n")]
    got = MOD.scan_identifiers([tree / "spec"], tree, ["rosh"], ())
    assert [(h.path, h.line, h.kind) for h in got] == [(Path("spec/rosh"), 0, "directory name")]


@pytest.mark.parametrize(
    ("name", "words"),
    [
        ("ClassDecl", ["class", "decl"]),
        ("land_step", ["land", "step"]),
        ("HTTPServer", ["http", "server"]),
        ("step2go", ["step", "2", "go"]),
        ("the step case", ["the", "step", "case"]),
        ("a.b.c", ["a", "b", "c"]),
    ],
)
def test_a_name_is_split_into_words_at_underscores_capitals_digits_and_the_rest(name, words):
    assert MOD.name_words(name) == words


# (b) the check fails on a planted retired identifier of each kind, and passes what it should

# case: (file, its text, the path and line the hit is reported at, the term)
PLANTED = {
    "function": ("spec/a.py", "x = 1\ndef run_step(): pass\n", "spec/a.py", 2, "step"),
    "class": ("spec/a.py", "class ClassDecl: pass\n", "spec/a.py", 1, "class decl"),
    "parameter": ("spec/a.py", "def f(a, step=1): pass\n", "spec/a.py", 1, "step"),
    "attribute": ("spec/a.py", "x = 1\nx.step\n", "spec/a.py", 2, "step"),
    "keyword argument": ("spec/a.py", "f(step=1)\n", "spec/a.py", 1, "step"),
    "import alias": ("spec/a.py", "import m as step\n", "spec/a.py", 1, "step"),
    "imported name": ("spec/a.py", "from m import step\n", "spec/a.py", 1, "step"),
    "module name": ("spec/step.py", "x = 1\n", "spec/step.py", 0, "step"),
    "directory name": ("spec/step/a.py", "x = 1\n", "spec/step", 0, "step"),
    "test name": ("tests/test_a.py", "def test_step_runs(): pass\n", "tests/test_a.py", 1, "step"),
    "yaml key": ("spec/a.yaml", "ok: 1\nland_step: 2\n", "spec/a.yaml", 2, "step"),
    "field": ("spec/a.py", "class A:\n    step: int = 1\n", "spec/a.py", 2, "step"),
    "name": ("spec/a.py", "with_verbose = 1\n", "spec/a.py", 1, "verbose"),
    "test id": (
        "tests/test_a.py",
        "@pytest.mark.parametrize('x', [1], ids=['the verbose case'])\ndef test_a(x): pass\n",
        "tests/test_a.py",
        1,
        "verbose",
    ),
}


@pytest.mark.parametrize("kind", PLANTED, ids=list(PLANTED))
def test_a_planted_retired_identifier_of_each_kind_fails_the_check(tmp_path, kind):
    path, text, reported, line, term = PLANTED[kind]
    got = check(tmp_path, {path: text})
    assert got.returncode == 1, got.stdout + got.stderr
    wanted = f"{reported}:{line}: '{term}' (identifier) in {kind}:"
    assert any(x.startswith(wanted) for x in got.stdout.splitlines()), got.stdout


def test_a_term_with_a_kind_is_a_hit_in_that_kind_only(tmp_path):
    got = check(tmp_path, {"spec/a.py": "x = 1\nx.logging\nx.logging_pipeline\n"})
    assert got.returncode == 1, got.stdout + got.stderr
    lines = got.stdout.splitlines()
    assert "spec/a.py:2: 'attribute: logging' (identifier) in attribute: logging" in lines
    assert "spec/a.py:3: 'attribute: logging' (identifier) in attribute: logging_pipeline" in lines


@pytest.mark.parametrize(
    "text",
    [
        "def logging_slot(): pass",
        "import logging",
        "import logging\nlogging.getLogger('a')",
        "f(logging=None)",
        "class A:\n    logging: int = 1",
    ],
    ids=["a function", "an import", "the library's use", "a keyword argument", "a field"],
)
def test_a_term_with_a_kind_is_not_a_hit_in_another_kind(tmp_path, text):
    got = check(tmp_path, {"spec/a.py": text + "\n"})
    assert got.returncode == 0, got.stdout + got.stderr


WORDS = "step\nland\nobserve\nprocessor\npairing\nevent log\nclass decl\ndomain ontology\n"


@pytest.mark.parametrize(
    "name",
    [
        "landscape",
        "steppe",
        "Stepford",
        "stepwise",
        "landlord",
        "events_log",
        "classdecl",
        "DOMAINONTOLOGY",
    ],
)
def test_a_name_that_only_holds_a_term_inside_a_longer_word_is_not_a_hit(tmp_path, name):
    got = check(tmp_path, {"spec/a.py": f"{name} = 1\n"}, None, WORDS)
    assert got.returncode == 0, got.stdout + got.stderr


@pytest.mark.parametrize(
    ("name", "term"),
    [
        ("step_count", "step"),
        ("StepCount", "step"),
        ("STEP", "step"),
        ("steps", "step"),
        ("CANDIDATE_STEPS", "step"),
        ("processors", "processor"),
        ("landed", "land"),
        ("landing", "land"),
        ("lands", "land"),
        ("observed", "observe"),
        ("observing", "observe"),
        ("pairings", "pairing"),
        ("event_logs", "event log"),
    ],
)
def test_a_term_hits_a_whole_word_of_a_name_and_its_inflections(tmp_path, name, term):
    got = check(tmp_path, {"spec/a.py": f"{name} = 1\n"}, None, WORDS)
    assert got.returncode == 1, got.stdout + got.stderr
    assert f"'{term}' (identifier) in name: {name}" in got.stdout


DOUBLED = [
    ("permitted", "permit"),
    ("permitting", "permit"),
    ("stepped", "step"),
    ("stepping", "step"),
    ("planned", "plan"),
    ("planning", "plan"),
    ("shipped", "ship"),
    ("logged", "log"),
    ("logging", "log"),
    ("upped", "up"),
    ("upping", "up"),
]
# a word whose last vowel is single and whose end is a consonant that is not w, x or y may double it before
# `ed` or `ing`; spelling alone cannot tell the stress, so the undoubled spelling is a form too (accepted: the
# quirk `openned` and `visitted` shares with `lossed`), and the doubled one of `open` and `visit` is accepted
# the same way
UNDOUBLED = [
    ("opened", "open"),
    ("opening", "open"),
    ("visited", "visit"),
    ("visiting", "visit"),
    ("heated", "heat"),
    ("heating", "heat"),
    ("parked", "park"),
    ("parking", "park"),
    ("lasted", "last"),
    ("lasting", "last"),
    ("showed", "show"),
    ("relaxed", "relax"),
    ("relaxing", "relax"),
    ("played", "play"),
    ("playing", "play"),
    ("permited", "permit"),
    ("steping", "step"),
    ("landed", "land"),
    ("observed", "observe"),
    ("observing", "observe"),
]
ACCEPTED_QUIRKS = [
    ("openned", "open"),
    ("openning", "open"),
    ("visitted", "visit"),
    ("lossed", "loss"),
]
# a base that ends in a consonant and `y` takes `ies` and `ied` (`carry` -> `carries`); the plain `s` stays a
# form (accepted: `carrys` is no word, and the rule never lost it); a base with a vowel before the `y` (`play`)
# and a base that does not end in `y` never take `ies`
Y_FORMS = [
    ("carries", "carry"),
    ("carried", "carry"),
    ("carry", "carry"),
    ("carrying", "carry"),
    ("studies", "study"),
    ("studied", "study"),
    ("studying", "study"),
    ("carrys", "carry"),
]
NOT_Y_FORMS = [
    ("caries", "carry"),
    ("carriess", "carry"),
    ("carryies", "carry"),
    ("carriing", "carry"),
    ("carrey", "carry"),
    ("carrier", "carry"),
    ("carriage", "carry"),
    ("playies", "play"),
    ("plaied", "play"),
    ("tabies", "tab"),
    ("tabied", "tab"),
    ("ies", "y"),
    ("ied", "y"),
    ("keies", "key"),
]
NOT_FORMS = [
    ("showwed", "show"),
    ("showwing", "show"),
    ("relaxxed", "relax"),
    ("playyed", "play"),
    ("playying", "play"),
    ("heatted", "heat"),
    ("heatting", "heat"),
    ("parkked", "park"),
    ("lastted", "last"),
    ("lastting", "last"),
    ("steppe", "step"),
    ("steppes", "step"),
    ("stepper", "step"),
    ("stepwise", "step"),
    ("permitts", "permit"),
    ("permittted", "permit"),
    ("worldded", "world"),
    ("worldding", "world"),
    ("firstted", "first"),
    ("firstting", "first"),
    ("gotted", "go"),
    ("bb", "b"),
]


@pytest.mark.parametrize(("word", "base"), DOUBLED + UNDOUBLED + ACCEPTED_QUIRKS)
def test_a_form_of_a_term_is_the_term_with_s_es_ed_or_ing_the_final_e_dropped_or_the_final_consonant_doubled(
    word, base
):
    assert MOD._inflects(word, base)


@pytest.mark.parametrize(("word", "base"), Y_FORMS)
def test_a_term_that_ends_in_a_consonant_and_y_takes_ies_and_ied_and_keeps_s_and_ing(word, base):
    assert MOD._inflects(word, base)


@pytest.mark.parametrize(("word", "base"), NOT_Y_FORMS)
def test_ies_and_ied_are_no_form_of_a_term_with_a_vowel_before_y_or_without_a_final_y(word, base):
    assert not MOD._inflects(word, base)


@pytest.mark.parametrize("base", ["b", "a", "up", "go", "x", "e", "2", "42", "y", "ay", "by"])
def test_a_term_of_one_or_two_letters_or_digits_is_read_without_error(base):
    assert MOD._inflects(base, base)
    assert MOD._inflects(base + "s", base)
    assert not MOD._inflects("zzzz", base)


@pytest.mark.parametrize(("word", "base"), NOT_FORMS)
def test_a_word_that_doubles_where_the_rule_does_not_or_only_begins_with_the_term_is_no_form(
    word, base
):
    assert not MOD._inflects(word, base)


@pytest.mark.parametrize(
    ("name", "term"),
    [("carries", "carry"), ("role_carries", "carry"), ("Carries", "carry"), ("CARRIES", "carry")],
)
def test_a_term_hits_a_name_that_holds_it_as_ies(tmp_path, name, term):
    got = check(tmp_path, {"spec/a.py": f"{name} = 1\n"}, None, f"{term}\n")
    assert got.returncode == 1, got.stdout + got.stderr
    assert f"'{term}' (identifier) in name: {name}" in got.stdout


@pytest.mark.parametrize(
    ("name", "term"), [("caries", "carry"), ("playies", "play"), ("carrier", "carry")]
)
def test_a_word_that_only_looks_like_the_ies_form_is_no_hit(tmp_path, name, term):
    got = check(tmp_path, {"spec/a.py": f"{name} = 1\n"}, None, f"{term}\n")
    assert got.returncode == 0, got.stdout + got.stderr


@pytest.mark.parametrize(("name", "term"), [*DOUBLED, ("get_permitted_ids", "permit")])
def test_a_term_hits_a_name_that_holds_it_with_the_final_consonant_doubled(tmp_path, name, term):
    got = check(tmp_path, {"spec/a.py": f"{name} = 1\n"}, None, f"{term}\n")
    assert got.returncode == 1, got.stdout + got.stderr
    assert f"'{term}' (identifier) in name: {name}" in got.stdout


@pytest.mark.parametrize(
    ("name", "term"), [("opened", "open"), ("visiting", "visit"), ("heated", "heat")]
)
def test_a_term_still_hits_an_undoubled_form(tmp_path, name, term):
    got = check(tmp_path, {"spec/a.py": f"{name} = 1\n"}, None, f"{term}\n")
    assert got.returncode == 1, got.stdout + got.stderr
    assert f"'{term}' (identifier) in name: {name}" in got.stdout


@pytest.mark.parametrize(
    ("name", "term"), [("heatted", "heat"), ("parkked", "park"), ("showwed", "show")]
)
def test_a_doubled_non_form_is_no_hit(tmp_path, name, term):
    got = check(tmp_path, {"spec/a.py": f"{name} = 1\n"}, None, f"{term}\n")
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_clean_planted_tree_passes(tmp_path):
    got = check(tmp_path, {"spec/a.py": "def run(): pass\n", "spec/a.yaml": "ok: 1\n"})
    assert got.returncode == 0, got.stdout + got.stderr


@pytest.mark.parametrize(
    "source",
    ["def verbose_store(): pass", "x.verbose_persistence", "class VerbosePersistence: pass"],
)
def test_the_allowed_names_that_hold_a_term_are_not_hits(tmp_path, source):
    got = check(tmp_path, {"spec/a.py": source + "\n"})
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_name_that_holds_an_allowed_name_and_the_bare_term_is_still_a_hit(tmp_path):
    got = check(tmp_path, {"spec/a.py": "def verbose_store_verbose(): pass\n"})
    assert got.returncode == 1 and "'verbose'" in got.stdout


def test_a_retired_word_in_a_string_a_docstring_or_a_comment_is_data_not_a_hit(tmp_path):
    text = '"""A step."""\nx = "the step and the verbose mode"  # a step\n'
    got = check(tmp_path, {"spec/a.py": text, "spec/a.yaml": "ok: the step\n"})
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_file_that_does_not_parse_is_a_setup_error_not_a_pass(tmp_path):
    got = check(tmp_path, {"spec/a.py": "def (:\n"})
    assert got.returncode == 2 and "spec/a.py" in got.stderr and "Traceback" not in got.stderr


def test_the_check_passes_this_checkout():
    got = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--identifiers",
            "--terms",
            str(TERMS),
            "--allow",
            str(ALLOW),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=HANG,
    )
    assert got.returncode == 0, got.stdout[-3000:] + got.stderr


# the code names of section 9: the real terms file retires them in spec/ and tests/

SECTION_9_TREE = {
    "spec/a.py": "class Measurement:\n    pass\n",
    "spec/b.py": "def f(fitting, measurement_case=1):\n    return fitting\n",
    "tests/test_c.py": "FITTINGS = {1}\n\n\ndef test_a_fitting():\n    pass\n",
}


def test_the_real_terms_file_fails_a_section_9_code_name_left_in_spec_or_tests(tmp_path):
    got = check(tmp_path, SECTION_9_TREE, None, TERMS.read_text())
    assert got.returncode == 1, got.stdout + got.stderr
    for term, where in (
        ("measurement", "spec/a.py"),
        ("fitting", "spec/b.py"),
        ("fitting", "tests/test_c.py"),
    ):
        assert f"{where}" in got.stdout and f"'{term}'" in got.stdout, got.stdout


def test_the_new_names_pass_the_real_terms_file(tmp_path):
    tree = {
        "spec/a.py": "class Assessment:\n    pass\n",
        "spec/b.py": "def f(plugin, adapter): pass\n",
    }
    got = check(tmp_path, tree, None, TERMS.read_text())
    assert got.returncode == 0, got.stdout + got.stderr


# (c) the allow table's semantics

PLANTED_TREE = {"spec/a.py": "def one_step(): pass\nx.step\n", "spec/b.py": "y = 1\n"}


def test_an_allow_entry_of_the_right_count_lets_its_hits_pass(tmp_path):
    got = check(tmp_path, PLANTED_TREE, "spec/a.py|step|2|transitional: rename of step\n")
    assert got.returncode == 0, got.stdout + got.stderr


def test_a_hit_that_no_entry_covers_fails_with_file_line_term_and_kind(tmp_path):
    got = check(tmp_path, PLANTED_TREE, "# nothing is allowed\n")
    lines = [x for x in got.stdout.splitlines() if x.startswith("spec/a.py:")]
    assert got.returncode == 1
    assert any(":1:" in x and "'step'" in x and "in function:" in x for x in lines), lines
    assert any(":2:" in x and "'step'" in x and "in attribute:" in x for x in lines), lines


def test_a_count_in_the_tree_over_the_entrys_count_fails(tmp_path):
    got = check(tmp_path, PLANTED_TREE, "spec/a.py|step|1|transitional: rename of step\n")
    assert got.returncode == 1
    assert "spec/a.py" in got.stdout and "'step'" in got.stdout and "caps" in got.stdout


@pytest.mark.parametrize(
    "table",
    [
        "spec/a.py|step|3|x\n",
        "spec/a.py|step|2|x\nspec/b.py|step|1|x\n",
        "spec/a.py|step|2|x\nspec/a.py|verbose|1|x\n",
    ],
    ids=["over-counted", "file without a hit", "term without a hit"],
)
def test_a_stale_entry_fails_the_check(tmp_path, table):
    got = check(tmp_path, PLANTED_TREE, table)
    assert got.returncode == 1 and "stale" in got.stdout


@pytest.mark.parametrize(
    "row",
    ["spec/a.py|step|two|x", "spec/a.py|step|2", "spec/a.py|step|2|", "|step|2|x"],
    ids=["count not a number", "three cells", "no reason", "no path"],
)
def test_a_malformed_allow_row_is_a_setup_error(tmp_path, row):
    got = check(tmp_path, PLANTED_TREE, row + "\n")
    assert got.returncode == 2 and "allow" in got.stderr and "Traceback" not in got.stderr


def test_the_same_file_and_term_twice_in_the_allow_table_is_a_setup_error(tmp_path):
    row = "spec/a.py|step|1|x\n"
    got = check(tmp_path, PLANTED_TREE, row + row)
    assert got.returncode == 2 and "twice" in got.stderr


def test_the_seeded_allow_table_of_a_tree_is_accepted_by_the_check_on_that_tree(tmp_path):
    seeded = check(tmp_path, PLANTED_TREE, None, PLANTED_TERMS, "--seed-allow")
    assert seeded.returncode == 0
    rows = [x for x in seeded.stdout.splitlines() if not x.startswith("#")]
    assert rows == ["spec/a.py|step|2|transitional: rename of step"]
    got = check(tmp_path, PLANTED_TREE, seeded.stdout)
    assert got.returncode == 0, got.stdout + got.stderr


# (d) no transitional entry remains at the end of the package


def transitional(text: str) -> list[str]:
    """The rows of an allow table whose reason says the renaming has not been done yet."""
    return [
        row
        for row in text.splitlines()
        if row.strip()
        and not row.startswith("#")
        and row.split("|", 3)[-1].startswith("transitional")
    ]


def test_a_transitional_row_is_found_and_a_kept_one_is_not():
    text = "# c\nf|a|1|transitional: rename of a\nf|b|1|kept sense: x\n"
    assert transitional(text) == ["f|a|1|transitional: rename of a"]


def test_no_transitional_entry_remains_when_the_renaming_is_done():
    assert transitional(ALLOW.read_text()) == []


# the terms file


# What a decision adds to the terms the rename table names: a term of one kind of name only, and two words that
# the table retires in one sense but that no name of the tree holds and no sense of code keeps.
DECIDED_TERMS = {
    "attribute: logging": "the ledger slot's attribute, a hit in names of that kind only",
    "loss": "retired in one sense, held by no name of the tree, kept by no sense of code",
    "permit": "retired in one sense, held by no name of the tree, kept by no sense of code",
    "measurement": "a code name of the glossary's section 9, renamed to Assessment (the event kind stays a string)",
    "fitting": "a code name of the glossary's section 9, renamed to plugin or adapter by sense",
}


def test_the_terms_file_is_what_the_rename_table_and_the_decisions_say():
    terms, allowed = MOD.read_identifier_terms(TERMS)
    table = table_terms(RENAME_LIST.read_text(encoding="utf-8"))
    assert pin_problems(terms, table, DECIDED_TERMS) == []
    assert allowed == ["verbose store", "verbose persistence", "planted", "planting"]
    assert "port" not in terms and "tier" not in terms and "answer" not in terms
    assert "logging" not in terms  # the standard library's own name is not a hit


def test_a_term_deleted_from_the_file_is_found_for_every_term_of_the_file():
    terms, _ = MOD.read_identifier_terms(TERMS)
    table = table_terms(RENAME_LIST.read_text(encoding="utf-8"))
    assert len(terms) == len(set(terms)) > len(DECIDED_TERMS)
    for term in terms:
        problems = pin_problems([t for t in terms if t != term], table, DECIDED_TERMS)
        assert problems == [
            f"{term}: named by the rename table or a decision, not in the terms file"
        ]


def test_a_term_in_the_file_that_no_row_and_no_decision_names_is_found():
    terms, _ = MOD.read_identifier_terms(TERMS)
    table = table_terms(RENAME_LIST.read_text(encoding="utf-8"))
    problems = pin_problems([*terms, "zeta"], table, DECIDED_TERMS)
    assert problems == ["zeta: in the terms file, and no row and no decision names it"]
    problems = pin_problems([*terms, terms[0]], table, DECIDED_TERMS)
    assert problems == [f"{terms[0]}: in the terms file twice"]
    for term in DECIDED_TERMS:  # a decision taken away leaves its term unnamed
        left = {k: v for k, v in DECIDED_TERMS.items() if k != term}
        assert pin_problems(terms, table, left) == [
            f"{term}: in the terms file, and no row and no decision names it"
        ]


def test_a_row_deleted_from_the_rename_table_leaves_its_term_unnamed_unless_another_row_names_it():
    terms, _ = MOD.read_identifier_terms(TERMS)
    text = RENAME_LIST.read_text(encoding="utf-8")
    rows = [
        line
        for line in text.split("## Rename table")[1].split("\n## ")[0].splitlines()
        if line.startswith("| `") and line.split("|")[4].strip() in TERM_KINDS
    ]
    assert len(rows) == 21
    table = table_terms(text)
    twins = []
    for row in rows:
        left = table_terms(text.replace(row + "\n", "", 1))
        problems = pin_problems(terms, left, DECIDED_TERMS)
        if left == table:  # the same word spelt in the other case is still a row
            twins.append(row.split("|")[1].strip())
            assert problems == []
        else:
            assert len(problems) == 1
            assert "in the terms file, and no row and no decision names it" in problems[0]
    assert sorted(twins) == ["`Plant`", "`plant`"]


def test_the_terms_of_a_small_table_are_read_by_the_words_of_the_old_names():
    text = (
        "## Rename table\n\n| Old | New | Glossary row | Kind | Kept senses | Call |\n|---|---|---|---|---|---|\n"
        "| `ClassDecl` | `x` | r | every sense | - | - |\n| `Plant` | `x` | r | every sense | - | - |\n"
        "| `plant` | `x` | r | every sense | - | - |\n| `seat` | `x` | r | picture | - | - |\n"
        "| `verbose` | retired | r | verbose | - | - |\n| `answer` | `x` | r | one sense | - | - |\n"
        "| `port` | `x` | r | avoid | - | - |\n"
    )
    assert table_terms(text) == {"class decl", "plant", "seat", "verbose"}
