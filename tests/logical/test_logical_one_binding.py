"""One binding (the carve's R-2, R-3 and R-5, and its D-3): no mode, no seal, no emulated world in the specification, no verbose setting.

A game's declarations are the same whatever it is bound to, so the specification holds no name that tells a
test from a fieldsite, and no module of it reaches into the tests' emulated world. This file is the check:

* :func:`scan` reads every file under ``spec/`` and ``tests/`` of a root and returns, per file, the retired
  names it uses (the table :data:`RETIRED`, with the places a name is allowed and the lines it is excluded at);
* the import graph: no module under ``spec/`` imports ``support`` or anything under ``tests/``;
* :data:`DEBT` lists the files that offend today, with their names, one entry per file. The test asserts the
  offences equal the debt exactly: it fails on a new offender, on a listed file that is already clean, and on a
  listed file whose names changed, so each later unit of the carve shrinks the set and none can leave it behind.

The check's own file holds the names it looks for, and is not scanned. The scan takes a root, so that the tests
plant small trees under ``tmp_path`` and show each rule failing on its fault.
"""

from __future__ import annotations

import ast
import inspect
import io
import re
import tokenize
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
OWN = "tests/logical/test_logical_one_binding.py"  # holds the table: not scanned
SUFFIXES = (".py", ".yaml", ".yml")


@dataclass(frozen=True)
class Retired:
    """A name the check looks for: its meaning, how it is found, and where it is allowed."""

    name: str
    meaning: str
    pattern: str | None = None  # a regular expression read over each line of a file, or
    defined: bool = False  # a class or function of this name defined (in a file's syntax tree)
    named: str | None = (
        None  # a regular expression read over each function's name and each id label
    )
    allowed: tuple[str, ...] = ()  # path prefixes or regular expressions where it is allowed


# A name or label that states the retired verbose switch: `verbose_on`, `verbose off`, `the verbose mode`,
# `verbose adds the rest`, `... or verbose`, `when_verbose`; not the block's own `verbose store`/`persistence`.
VERBOSE_SWITCH = (
    r"(?i)(?<![a-z])verbose[ _](?:on|off|mode|switch|setting|adds)(?![a-z])"
    r"|(?<![a-z])(?:or|and|when)[ _]verbose(?![a-z])(?![ _](?:store|persistence))"
)

# Any name that has the word verbose as a word of its own (`with_verbose`), but not the block's own names.
VERBOSE_NAME = r"(?i)(?<![a-z])verbose(?![a-z])(?![ _](?:store|persistence))"

_FSTRING_TEXT = tuple(
    getattr(tokenize, name) for name in ("FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END")
)
LABEL = 60  # the longest string read as a label (a case's key, a parametrised id) beside a function's name

SUPPORT = r"tests/support/"
EXAMPLES = r"spec/[^/]+/examples/"
_WORLD = (SUPPORT, EXAMPLES)  # where the emulated world may be defined

RETIRED: tuple[Retired, ...] = (
    # R-2: the mode, the seal, the real-source marker, the simulator assertion and the battery helper.
    Retired(
        "mode",
        "a binding's mode: a keyword or default, an attribute, or a parameter or field named so, annotated or not",
        r"\bmode\s*=(?!=)|\.mode\b|\bdef\b.*[(,]\s*mode\s*(?::|,|\))|^\s*mode\s*(?::|,|\)|$)",
    ),
    Retired("MODES", "the tuple of the two modes", r"\bMODES\b"),
    Retired("seal", "the seal on a simulator binding, as a field or in prose", r"\bseal(?:ed)?\b"),
    Retired("_SEAL", "the token that seals a simulator binding", r"\b_SEAL\b"),
    Retired("RealSource", "the marker class of real fillings", r"\bRealSource\b"),
    Retired("real_source", "the marker's keyword and field", r"\breal_source\b"),
    Retired(
        "assert_simulator", "the assertion that a binding is a simulator", r"\bassert_simulator\b"
    ),
    Retired(
        "simulator_bind",
        "the battery helper that binds and asserts a simulator",
        r"\bsimulator_bind\b",
    ),
    Retired("'simulator'", "a binding's mode value", r"""["']simulator["']"""),
    Retired("'flight'", "a binding's mode value", r"""["']flight["']"""),
    # R-2, R-3: the emulated world, defined only under tests/support/ and spec/*/examples/.
    Retired("EmulatedWorld", "the emulated world", defined=True, allowed=_WORLD),
    Retired("emulated_world", "the emulated world as a test has it", defined=True, allowed=_WORLD),
    Retired("Sensor", "the kit's sensor", defined=True, allowed=_WORLD),
    Retired("Actuator", "the kit's actuator", defined=True, allowed=_WORLD),
    Retired("Fault", "the protocol of a sensor's fault", defined=True, allowed=_WORLD),
    Retired("Stuck", "a fault: a reading that stays", defined=True, allowed=_WORLD),
    Retired("Bias", "a fault: a reading offset", defined=True, allowed=_WORLD),
    Retired("Dropout", "a fault: a reading missing", defined=True, allowed=_WORLD),
    Retired("Noise", "a fault: a reading with noise", defined=True, allowed=_WORLD),
    Retired("drifting", "the emulated world's seeded dynamics", defined=True, allowed=_WORLD),
    Retired(
        "departing", "the emulated world's seeded deviation of writes", defined=True, allowed=_WORLD
    ),
    # R-5: the verbose setting.
    Retired("verbose=", "the verbose argument", r"\bverbose\s*=(?!=)"),
    Retired(".verbose", "the verbose attribute of a deployment", r"\.verbose\b"),
    Retired(
        "verbose:",
        "the verbose parameter or field, annotated or not, or its name as a quoted key or keyword",
        r"\bverbose\s*:|\bdef\b.*[(,]\s*verbose\s*(?:,|\))|^\s*verbose\s*(?:,|\)|$)|[\"']verbose[\"']",
    ),
    Retired("chi", "chi as a deployment setting in analysis data", r"""["']chi["']"""),
    Retired(
        "verbose in a name",
        "a function's name or a parametrised id label that states the verbose switch or mode "
        "(the block's own names, `verbose store` and `verbose persistence`, are not it); in the two files "
        "whose subject is the retired words, also any code name (a Name, argument, keyword, attribute or "
        "alias) that is or contains the word as its own word",
        named=VERBOSE_SWITCH,
    ),
)
IMPORT_RULE = (
    "imports "  # an offence of the import graph reads "imports support", "imports tests", ...
)

# (file, line) -> (name, reason): a line where a retired name has another sense.
_FILE_MODE = "a file's permission bits (`chmod`), the parameter of a test of unreadable folders: no binding's mode"
EXCLUDED: dict[tuple[str, int], tuple[str, str]] = {
    ("tests/scripts/test_count_core.py", 310): ("mode", _FILE_MODE),
    ("tests/scripts/test_count_core.py", 319): ("mode", _FILE_MODE),
    ("tests/scripts/test_count_core.py", 341): ("mode", _FILE_MODE),
    ("spec/physical/component_map.py", 475): (
        "mode",
        "SQLite's read-only connection mode, `mode=ro`, in a row's reason: no binding's mode",
    ),
}

# file -> reason: the files whose subject is the retired words. They name them to enforce them, in strings and
# comments, which are not read; their code (every name, parameter, keyword and attribute) is read like any file's.
# Every entry still names a retired word in a string or comment: one that holds none is stale.
SUBJECT: dict[str, str] = {
    "tests/scripts/test_rename_list.py": "the rename list's checker names the retired words it enforces",
    "tests/scripts/rename_list_checks.py": "the rename list's checker names the retired words it enforces",
    "tests/scripts/test_vocabulary_identifiers.py": "the identifier check's tests plant the retired words it enforces",
}

# file -> its names: the files that offend today (none now: each unit of the carve shrank it).
DEBT: dict[str, frozenset[str]] = {}


def files(root: Path):
    """Every file the check reads, as (path relative to the root, path): under spec/ and tests/, but for itself."""
    for base in ("spec", "tests"):
        for path in sorted((root / base).rglob("*")):
            if path.suffix not in SUFFIXES or "__pycache__" in path.parts or not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            if relative != OWN:
                yield relative, path


def labels_of(tree: ast.AST):
    """The labels a tree gives its tests: each string of an ``ids=`` list, each ``id=``, and any short string
    (a case's key in a table of cases, a label compared with it): at most :data:`LABEL` characters, one line."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if len(node.value) <= LABEL and "\n" not in node.value:
                yield node.lineno, node.value
        elif isinstance(node, ast.Call):
            for keyword in node.keywords:
                if keyword.arg == "id":
                    values = [keyword.value]
                elif keyword.arg == "ids" and isinstance(keyword.value, ast.List | ast.Tuple):
                    values = keyword.value.elts
                else:
                    continue
                for value in values:
                    if isinstance(value, ast.Constant) and isinstance(value.value, str):
                        yield value.lineno, value.value


def tree_of(path: Path) -> ast.AST | None:
    if path.suffix != ".py":
        return None
    try:
        return ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return None


def imported(tree: ast.AST) -> set[str]:
    """The top-level names a module imports, statically or by a constant name (the import graph's scan)."""
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        elif (
            isinstance(node, ast.Call)
            and (
                (isinstance(node.func, ast.Name) and node.func.id == "__import__")
                or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
            )
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            names = [node.args[0].value]
        else:
            continue
        found |= {n.split(".")[0] for n in names}
    return found


def modules_of_the_tests(root: Path) -> set[str]:
    """What a module of spec/ must not import: support, tests, and every module of the tests' folders."""
    stems = {
        path.stem
        for path in (root / "tests").rglob("*.py")
        if "__pycache__" not in path.parts
        and not path.relative_to(root).as_posix().startswith(SUPPORT)
    }
    return {"support", "tests"} | stems


def code_view(text: str) -> str:
    """The text with its string literals and comments blanked (positions kept): what is left is the code."""
    lines = text.split("\n")  # as the tokenizer counts rows: only \n ends one
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type not in (tokenize.STRING, tokenize.COMMENT, *_FSTRING_TEXT):
                continue
            (first, start), (last, end) = token.start, token.end
            for row in range(first, last + 1):
                a, b = (start if row == first else 0), (end if row == last else len(lines[row - 1]))
                lines[row - 1] = lines[row - 1][:a] + " " * (b - a) + lines[row - 1][b:]
    except (tokenize.TokenError, IndentationError):
        return text
    return "\n".join(lines)


def code_names(tree: ast.AST):
    """Each name the code of a tree gives or uses, with its line."""
    for node in ast.walk(tree):
        for field in ("id", "arg", "attr", "name", "asname", "rest"):
            if isinstance(name := getattr(node, field, None), str):
                yield node.lineno, name


def hits(
    root: Path,
    excluded: Mapping[tuple[str, int], tuple[str, str]] = EXCLUDED,
    subject: Mapping[str, str] = SUBJECT,
):
    """Every use of a retired name: ``(file, line, name)``; the line is 0 for a name found in a syntax tree."""
    text_rows = [r for r in RETIRED if r.pattern]
    world = {r.name: r for r in RETIRED if r.defined}
    named = [r for r in RETIRED if r.named]
    forbidden = modules_of_the_tests(root)
    found: list[tuple[str, int, str]] = []
    for relative, path in files(root):
        text = path.read_text(encoding="utf-8")
        listed = relative in subject
        for number, line in enumerate((code_view(text) if listed else text).splitlines(), 1):
            for row in text_rows:
                if (
                    re.search(row.pattern, line)
                    and excluded.get((relative, number), ("",))[0] != row.name
                ):
                    found.append((relative, number, row.name))
        if (tree := tree_of(path)) is None:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
                row = world.get(node.name)
                if row and not any(re.match(place, relative) for place in row.allowed):
                    found.append((relative, node.lineno, row.name))
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                found += [
                    (relative, node.lineno, row.name)
                    for row in named
                    if re.search(row.named, node.name)
                ]
        found += [
            (relative, number, row.name)
            for number, label in sorted(set(labels_of(tree)))
            for row in named
            if re.search(row.named, label) and not listed
        ]
        if listed:
            found += [
                (relative, number, "verbose in a name")
                for number, name in sorted(set(code_names(tree)))
                if re.search(VERBOSE_NAME, name)
            ]
        if relative.startswith("spec/"):
            found += [
                (relative, 0, IMPORT_RULE + top) for top in sorted(imported(tree) & forbidden)
            ]
    return found


def stale_entries(root: Path, subject: Mapping[str, str]) -> list[str]:
    """The entries whose file is gone or names no retired word, even in a string or a comment."""
    read = {relative for relative, _, _ in hits(root, {}, {})}
    return sorted(relative for relative in subject if relative not in read)


def scan(
    root: Path,
    excluded: Mapping[tuple[str, int], tuple[str, str]] = EXCLUDED,
    subject: Mapping[str, str] = SUBJECT,
) -> dict[str, set[str]]:
    """The retired names each file of spec/ and tests/ uses, by path relative to the root."""
    out: dict[str, set[str]] = {}
    for relative, _, name in hits(root, excluded, subject):
        out.setdefault(relative, set()).add(name)
    return out


def problems(
    root: Path, debt: Mapping[str, frozenset[str]], excluded=EXCLUDED, subject=SUBJECT
) -> list[str]:
    """The scan against the debt: a new offender, a listed file that is clean, a listed file with other names."""
    found = scan(root, excluded, subject)
    out = [
        f"{f}: a new offender, it uses {sorted(found[f])}"
        for f in sorted(found.keys() - debt.keys())
    ]
    out += [
        f"{f}: listed in the debt but clean (or gone): remove it"
        for f in sorted(debt.keys() - found.keys())
    ]
    out += [
        f"{f}: uses {sorted(found[f])}, the debt lists {sorted(debt[f])}"
        for f in sorted(found.keys() & debt.keys())
        if found[f] != set(debt[f])
    ]
    return out


def write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_a_clean_tree_has_no_offence(tmp_path):
    write(tmp_path, "spec/logical/a.py", "def f():\n    return 1\n")
    write(tmp_path, "tests/logical/test_a.py", "def test_a():\n    assert True\n")
    assert scan(tmp_path, {}) == {}
    assert problems(tmp_path, {}, {}) == []


def test_a_planted_mode_flag_is_found(tmp_path):
    write(tmp_path, "spec/logical/b.py", 'def bind(decl, mode="flight"):\n    return mode\n')
    assert scan(tmp_path, {}) == {"spec/logical/b.py": {"mode", "'flight'"}}
    assert any("spec/logical/b.py" in text for text in problems(tmp_path, {}, {}))


@pytest.mark.parametrize(
    "source",
    [
        'def bind(decl, mode: Literal["a", "b"] = "a"):\n    return decl\n',
        "def bind(decl, mode: int):\n    return decl\n",
        "def bind(decl, mode):\n    return decl\n",
        "def bind(mode, decl):\n    return decl\n",
        "def bind(\n    decl,\n    mode,\n):\n    return decl\n",
        'class Bound:\n    mode: Literal["a", "b"] = "a"\n',
        "class Bound:\n    mode: str\n",
        "bound = bind(decl, mode=kind)\n",
        "bound.mode\n",
    ],
    ids=[
        "literal annotation",
        "plain annotation",
        "bare last parameter",
        "bare first parameter",
        "bare parameter on its own line",
        "annotated field",
        "field with a plain annotation",
        "keyword",
        "attribute",
    ],
)
def test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none(
    tmp_path, source
):
    write(tmp_path, "spec/logical/m.py", source)
    assert scan(tmp_path, {}) == {"spec/logical/m.py": {"mode"}}


@pytest.mark.parametrize(
    ("source", "found"),
    [
        ("def f(x, verbose):\n    return x\n", {"verbose:"}),
        ("def f(verbose, x):\n    return x\n", {"verbose:"}),
        ("def f(\n    x,\n    verbose,\n):\n    return x\n", {"verbose:"}),
        ("def f(x, verbose: bool):\n    return x\n", {"verbose:"}),
        ("def f(x, verbose: bool = True):\n    return x\n", {"verbose:"}),
        ("class Floor:\n    verbose: bool = True\n", {"verbose:"}),
        ("class Floor:\n    verbose: bool\n", {"verbose:"}),
        ("verbose = True\n", {"verbose="}),
        ("def f(x, verbose=True):\n    return x\n", {"verbose="}),
        ("on = lambda verbose: verbose\n", {"verbose:"}),
        ("kw.pop('verbose', True)\n", {"verbose:"}),
        ("table = {'quiet': {'verbose': False}}\n", {"verbose:"}),
        ("@pytest.mark.parametrize('verbose', [True, False])\n", {"verbose:"}),
        ("office.verbose\n", {".verbose"}),
    ],
    ids=[
        "bare last parameter",
        "bare first parameter",
        "bare parameter on its own line",
        "annotated parameter",
        "annotated parameter with a default",
        "annotated field with a default",
        "annotated field",
        "assignment",
        "keyword default",
        "lambda parameter",
        "quoted keyword name",
        "quoted key",
        "quoted parameter name",
        "attribute",
    ],
)
def test_a_planted_parameter_or_field_named_verbose_is_found_with_any_annotation_or_none(
    tmp_path, source, found
):
    write(tmp_path, "spec/logical/v.py", source)
    assert scan(tmp_path, {}) == {"spec/logical/v.py": found}


def test_a_planted_emulated_world_class_in_the_specification_is_found(tmp_path):
    write(tmp_path, "spec/logical/w.py", "class EmulatedWorld:\n    pass\n")
    assert scan(tmp_path, {}) == {"spec/logical/w.py": {"EmulatedWorld"}}
    assert any("spec/logical/w.py" in text for text in problems(tmp_path, {}, {}))


def test_a_planted_import_of_support_from_the_specification_is_found(tmp_path):
    write(tmp_path, "spec/logical/i.py", "from support import world\n")
    assert scan(tmp_path, {}) == {"spec/logical/i.py": {"imports support"}}
    assert any("spec/logical/i.py" in text for text in problems(tmp_path, {}, {}))


def test_a_listed_file_made_clean_fails_the_debt_check(tmp_path):
    write(tmp_path, "spec/logical/a.py", "def f():\n    return 1\n")
    debt = {"spec/logical/a.py": frozenset({"mode"})}
    assert any("clean" in text for text in problems(tmp_path, debt, {}))


# One sample line of code for each row of the table: planted in spec/logical/, the scan names the row.
SAMPLES = {
    "mode": 'def bind(mode="simulator"):\n    return 1\n',
    "MODES": "MODES = ()\n",
    "seal": "bound.seal = 1\n",
    "_SEAL": "_SEAL = object()\n",
    "RealSource": "x = RealSource('tank')\n",
    "real_source": "def f(real_source=None):\n    return real_source\n",
    "assert_simulator": "assert_simulator(binding)\n",
    "simulator_bind": "def test_a(simulator_bind):\n    pass\n",
    "'simulator'": "kind = 'simulator'\n",
    "'flight'": 'kind = "flight"\n',
    "EmulatedWorld": "class EmulatedWorld:\n    pass\n",
    "emulated_world": "def emulated_world():\n    return 1\n",
    "Sensor": "class Sensor:\n    pass\n",
    "Actuator": "class Actuator:\n    pass\n",
    "Fault": "class Fault:\n    pass\n",
    "Stuck": "class Stuck:\n    pass\n",
    "Bias": "class Bias:\n    pass\n",
    "Dropout": "class Dropout:\n    pass\n",
    "Noise": "class Noise:\n    pass\n",
    "drifting": "def drifting():\n    return 1\n",
    "departing": "def departing():\n    return 1\n",
    "verbose=": "minimal(verbose=False)\n",
    ".verbose": "on = office.verbose\n",
    "verbose:": "def f(verbose: bool = True):\n    return verbose\n",
    "chi": 'data = {"chi": True}\n',
    "verbose in a name": "def test_with_verbose_on_every_actuation():\n    pass\n",
}


def test_the_table_has_a_sample_for_each_row_and_no_other():
    assert set(SAMPLES) == {row.name for row in RETIRED}
    assert len({row.name for row in RETIRED}) == len(RETIRED)
    for row in RETIRED:
        assert [bool(row.pattern), row.defined, bool(row.named)].count(True) == 1, (
            f"{row.name}: found by a pattern, by a definition or by a name"
        )


@pytest.mark.parametrize("name", sorted(SAMPLES))
def test_each_retired_name_is_found_in_the_specification_and_in_a_test(tmp_path, name):
    write(tmp_path, "spec/logical/s.py", SAMPLES[name])
    write(tmp_path, "tests/logical/test_s.py", SAMPLES[name])
    assert name in scan(tmp_path, {}).get("spec/logical/s.py", set())
    assert name in scan(tmp_path, {}).get("tests/logical/test_s.py", set())


@pytest.mark.parametrize(
    "source",
    [
        "x = 'simulation'\nmodel = 1\nsmode = 2\nsealing = 3\n",
        "mode_of = 1\nif x == mode:\n    pass\n",
        "import os\nos.chmod(path, mode)\n",
        "def f(modes, model, submode=None):\n    return modes\n",
        "class Sensors:\n    pass\n\nclass Planter:\n    pass\n",
        "def verbosity(verbose_level=1):\n    return 1\n",
        "def test_the_verbose_store_holds_every_event():\n    pass\n",
        "def test_verbose_persistence_is_droppable():\n    pass\n",
        "def test_a_planted_parameter_named_verbose_is_found():\n    pass\n",
        "def test_with_a_persisting_hookup_bound_every_event_is_persisted():\n    pass\n",
        "CASES = {'hookup bound': {}, 'minimal, hookup unbound': {}}\n",
        "@pytest.mark.parametrize('x', [1, 2], ids=['hookup bound', 'verbose persistence'])\ndef f(x):\n    pass\n",
        "d = {'chic': 1}\nchi_squared = 2\n",
    ],
)
def test_a_word_of_another_form_is_not_a_hit(tmp_path, source):
    write(tmp_path, "spec/logical/o.py", source)
    assert scan(tmp_path, {}) == {}


@pytest.mark.parametrize(
    "name",
    [
        "test_with_verbose_on_every_event_and_every_actuation_is_persisted",
        "test_with_verbose_off_and_no_rules_nothing_is_persisted_and_the_writes_are_the_record",
        "test_logging_rules_persist_attestations_refusals_and_reruns_with_verbose_off",
        "test_logging_rules_persist_exactly_the_kinds_they_name_and_verbose_adds_the_rest",
        "test_logical_fa1_a_read_is_not_recorded_when_no_rule_names_its_kind_and_the_verbose_mode_is_off",
        "test_logical_fa1_the_verbose_mode_records_a_reads_actuation_whether_or_not_a_rule_names_it",
        "test_logical_fa1_w55_records_the_processed_result_when_named_or_verbose",
        "test_the_verbose_switch_is_read_once",
        "test_the_verbose_setting_reaches_the_log",
        "test_the_log_is_written_when_verbose",
    ],
)
def test_a_planted_test_name_that_states_the_verbose_switch_is_found(tmp_path, name):
    write(tmp_path, "tests/logical/test_n.py", f"def {name}():\n    pass\n")
    write(
        tmp_path,
        "tests/logical/test_a.py",
        f"class T:\n    async def {name}(self):\n        pass\n",
    )
    assert scan(tmp_path, {}) == {
        "tests/logical/test_n.py": {"verbose in a name"},
        "tests/logical/test_a.py": {"verbose in a name"},
    }


@pytest.mark.parametrize(
    "source",
    [
        "@pytest.mark.parametrize('x', [1, 2], ids=['verbose on', 'minimal, verbose off'])\ndef f(x):\n    pass\n",
        "@pytest.mark.parametrize('x', [1], ids=('the verbose mode',))\ndef f(x):\n    pass\n",
        "cases = [pytest.param(1, id='verbose_off')]\n",
        "cases = [pytest.param(1, id='when verbose')]\n",
        "CASES = {'verbose on': {}, 'verbose off': {'x': 1}}\n",
        "CASES = {'minimal, verbose off': {}}\n",
        "assert variant not in ('verbose off', 'inform only, quiet')\n",
    ],
    ids=[
        "ids list",
        "ids tuple",
        "param id with an underscore",
        "param id with a conjunction",
        "keys of a table of cases",
        "a key with a prefix",
        "a label compared with the key",
    ],
)
def test_a_planted_label_that_states_the_verbose_switch_is_found(tmp_path, source):
    write(tmp_path, "tests/logical/test_l.py", source)
    assert scan(tmp_path, {}) == {"tests/logical/test_l.py": {"verbose in a name"}}


def test_the_emulated_world_may_be_defined_under_support_and_in_the_examples_only(tmp_path):
    write(
        tmp_path,
        "tests/support/world.py",
        "class EmulatedWorld:\n    pass\n\ndef drifting():\n    pass\n",
    )
    write(tmp_path, "spec/logical/examples/own.py", "class Sensor:\n    pass\n")
    write(tmp_path, "spec/functional/examples/own.py", "class Fault:\n    pass\n")
    assert scan(tmp_path, {}) == {}
    write(tmp_path, "tests/logical/test_w.py", "class EmulatedWorld:\n    pass\n")
    write(tmp_path, "spec/logical/faults.py", "def drifting():\n    pass\n")
    write(tmp_path, "tests/physical/phys_kit.py", "class Actuator:\n    pass\n")
    assert scan(tmp_path, {}) == {
        "tests/logical/test_w.py": {"EmulatedWorld"},
        "spec/logical/faults.py": {"drifting"},
        "tests/physical/phys_kit.py": {"Actuator"},
    }


def test_a_class_named_emulated_world_is_no_offence_under_support_and_an_offence_in_the_specification(
    tmp_path,
):
    write(tmp_path, "tests/support/world.py", "class EmulatedWorld:\n    pass\n")
    assert scan(tmp_path, {}) == {}
    write(tmp_path, "spec/logical/world.py", "class EmulatedWorld:\n    pass\n")
    assert scan(tmp_path, {}) == {"spec/logical/world.py": {"EmulatedWorld"}}
    assert any("spec/logical/world.py" in text for text in problems(tmp_path, {}, {}))


def test_a_nested_definition_and_an_async_one_are_found_too(tmp_path):
    write(tmp_path, "spec/logical/n.py", "def f():\n    class Bias:\n        pass\n")
    write(tmp_path, "spec/logical/m.py", "async def departing():\n    pass\n")
    assert scan(tmp_path, {}) == {"spec/logical/n.py": {"Bias"}, "spec/logical/m.py": {"departing"}}


@pytest.mark.parametrize(
    ("source", "top"),
    [
        ("from support import world\n", "support"),
        ("import support.world as w\n", "support"),
        ("from support.faults import Stuck\n", "support"),
        ("from tests.logical import conftest\n", "tests"),
        ("def f():\n    import support\n", "support"),
        ("import importlib\nimportlib.import_module('support.world')\n", "support"),
        ("__import__('tests')\n", "tests"),
        ("from phys_kit import Run\n", "phys_kit"),
        ("import logical_listing_helpers\n", "logical_listing_helpers"),
    ],
)
def test_every_form_of_an_import_of_support_or_the_tests_from_the_specification_is_found(
    tmp_path, source, top
):
    write(tmp_path, "tests/support/world.py", "x = 1\n")
    write(tmp_path, "tests/physical/phys_kit.py", "x = 1\n")
    write(tmp_path, "tests/logical/logical_listing_helpers.py", "x = 1\n")
    write(tmp_path, "spec/logical/i.py", source)
    assert scan(tmp_path, {}) == {"spec/logical/i.py": {f"imports {top}"}}


def test_the_specification_may_import_itself_and_the_tests_may_import_support(tmp_path):
    write(tmp_path, "tests/support/world.py", "x = 1\n")
    write(
        tmp_path,
        "spec/logical/ok.py",
        "from functional import base\nfrom logical import components\nfrom . import sibling\nimport yaml\n",
    )
    write(
        tmp_path,
        "tests/logical/test_ok.py",
        "from support import world\nfrom logical import binding\n",
    )
    assert scan(tmp_path, {}) == {}


def test_a_line_that_is_excluded_is_not_a_hit_and_the_same_text_on_another_line_is(tmp_path):
    write(tmp_path, "spec/physical/c.py", 'x = 1\nreason = "the reader `mode=ro`"\n')
    excluded = {("spec/physical/c.py", 2): ("mode", "SQLite's read-only mode")}
    assert scan(tmp_path, excluded) == {}
    write(tmp_path, "spec/physical/c.py", 'x = 1\ny = 2\nreason = "the reader `mode=ro`"\n')
    assert scan(tmp_path, excluded) == {"spec/physical/c.py": {"mode"}}
    other_name = {("spec/physical/c.py", 3): ("seal", "not this name")}
    assert scan(tmp_path, other_name) == {"spec/physical/c.py": {"mode"}}


def test_a_new_offender_a_clean_listed_file_and_a_changed_set_of_names_are_each_found(tmp_path):
    write(tmp_path, "spec/logical/a.py", 'kind = "flight"\n')
    write(tmp_path, "spec/logical/b.py", "x = 1\n")
    debt = {"spec/logical/a.py": frozenset({"'flight'"})}
    assert problems(tmp_path, debt, {}) == []
    assert problems(tmp_path, {}, {}) == [
        "spec/logical/a.py: a new offender, it uses [\"'flight'\"]"
    ]
    both = {**debt, "spec/logical/b.py": frozenset({"mode"})}
    assert problems(tmp_path, both, {}) == [
        "spec/logical/b.py: listed in the debt but clean (or gone): remove it"
    ]
    more = {"spec/logical/a.py": frozenset({"'flight'", "mode"})}
    assert problems(tmp_path, more, {}) == [
        "spec/logical/a.py: uses [\"'flight'\"], the debt lists [\"'flight'\", 'mode']"
    ]


def test_the_check_does_not_read_itself_nor_a_cache_nor_a_file_of_another_kind(tmp_path):
    write(tmp_path, OWN, 'x = "flight"\n')
    write(tmp_path, "spec/logical/__pycache__/a.py", 'x = "flight"\n')
    write(tmp_path, "spec/logical/notes.md", 'x = "flight"\n')
    write(tmp_path, "spec/physical/r.yaml", "verbose: true\n")
    assert scan(tmp_path, {}) == {"spec/physical/r.yaml": {"verbose:"}}


# The real tree.


def test_no_deployment_has_a_verbose_field_and_no_game_constructor_a_verbose_argument():
    """The persisting hookup is bound or not (``with_persisting_hookup``): no setting names it, in any example."""
    from dataclasses import fields

    from functional import byoo
    from functional.examples import eligibility, game, letters, minimal, sensing, traceability
    from logical import resolution

    deployments = (minimal.Desk, letters.Office, eligibility.Board, game.Floor)
    deployments += (sensing.Post, traceability.Office)
    for cls in deployments:
        assert "verbose" not in {f.name for f in fields(cls)}, cls
    for constructor in (byoo.minimal, resolution.minimal):
        assert "verbose" not in inspect.signature(constructor).parameters, constructor


def test_a_file_whose_subject_is_the_retired_words_is_not_read_only_when_it_is_listed(tmp_path):
    quoted = 'KINDS = ("verbose",)\n'
    write(tmp_path, "tests/scripts/checker.py", quoted)
    write(tmp_path, "tests/scripts/other.py", quoted)
    listed = {"tests/scripts/checker.py": "the checker names the retired words it enforces"}
    assert scan(tmp_path, {}, {}) == {
        "tests/scripts/checker.py": {"verbose:"},
        "tests/scripts/other.py": {"verbose:"},
    }
    assert scan(tmp_path, {}, listed) == {"tests/scripts/other.py": {"verbose:"}}


def test_the_files_whose_subject_is_the_retired_words_are_listed_with_their_reason():
    both = {
        "tests/scripts/test_rename_list.py",
        "tests/scripts/rename_list_checks.py",
        "tests/scripts/test_vocabulary_identifiers.py",
    }
    assert set(SUBJECT) == both


def test_every_file_of_the_subject_table_exists_and_names_a_retired_word_even_in_a_string():
    assert stale_entries(ROOT, SUBJECT) == []
    assert all((ROOT / relative).is_file() for relative in SUBJECT)


def test_an_entry_whose_file_holds_no_retired_word_even_in_a_string_is_stale(tmp_path):
    write(tmp_path, "tests/scripts/quoting.py", 'KINDS = ("verbose",)\n')
    write(tmp_path, "tests/scripts/clean.py", "def f():\n    return 1\n")
    reason = {
        "tests/scripts/quoting.py": "r",
        "tests/scripts/clean.py": "r",
        "tests/scripts/gone.py": "r",
    }
    assert stale_entries(tmp_path, reason) == ["tests/scripts/clean.py", "tests/scripts/gone.py"]


PLANTED = {
    "tests/scripts/rename_list_checks.py": [
        ('def zz(verbose=True, mode="simulator"):\n    return 1\n', {"verbose=", "mode"}),
        ("f(verbose=True)\n", {"verbose="}),
        ("x.verbose\n", {".verbose"}),
        ("import os as verbose\n", {"verbose in a name"}),
        ("from os import path as verbose\n", {"verbose in a name"}),
        ("match 1:\n    case {**verbose}:\n        pass\n", {"verbose in a name"}),
    ],
    "tests/scripts/test_rename_list.py": [
        ("def with_verbose():\n    return 1\n", {"verbose in a name"}),
        ("f(verbose=True)\n", {"verbose="}),
        ("x.mode\n", {"mode"}),
    ],
}


@pytest.mark.parametrize(
    ("relative", "planted", "names"),
    [(r, code, names) for r, cases in PLANTED.items() for code, names in cases],
)
def test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments(
    tmp_path, relative, planted, names
):
    real = (ROOT / relative).read_text(encoding="utf-8")
    write(tmp_path, relative, real)
    assert (
        scan(tmp_path, {}, SUBJECT) == {}
    )  # the real file: its words are in strings and comments only
    write(tmp_path, relative, real + "\n\n" + planted)
    assert names <= scan(tmp_path, {}, SUBJECT).get(relative, set())


def test_the_comments_and_strings_of_a_listed_file_are_not_read_and_its_code_is(tmp_path):
    source = '# a comment: verbose=True\nKEY = "verbose"\ntext = f"mode={KEY}"\nblock = """\nverbose=1\n"""\n'
    write(tmp_path, "tests/scripts/a.py", source)
    assert scan(tmp_path, {}, {"tests/scripts/a.py": "r"}) == {}
    write(tmp_path, "tests/scripts/a.py", source + "run(verbose=KEY)\n")
    assert scan(tmp_path, {}, {"tests/scripts/a.py": "r"}) == {
        "tests/scripts/a.py": {"verbose=", "verbose in a name"}
    }


def test_a_line_break_inside_a_string_or_comment_does_not_move_the_blanking(tmp_path):
    listed = {"tests/scripts/a.py": "r"}
    for odd in ("\u2028", "\x0c", "\x1c", "\x85"):
        write(tmp_path, "tests/scripts/a.py", f'x = "a{odd}b"  # c{odd}d\nrun(verbose=1)\n')
        assert scan(tmp_path, {}, listed) == {
            "tests/scripts/a.py": {"verbose=", "verbose in a name"}
        }, repr(odd)
        write(tmp_path, "tests/scripts/a.py", f'x = "a{odd}verbose=1"  # c{odd}d\nrun(1)\n')
        assert scan(tmp_path, {}, listed) == {}, repr(odd)


def test_the_scan_reads_the_real_tree():
    read = [relative for relative, _ in files(ROOT)]
    assert len(read) > 100
    assert "spec/logical/binding.py" in read and "tests/logical/conftest.py" in read
    assert OWN not in read


def test_the_offences_of_the_real_tree_are_the_debt_exactly():
    assert problems(ROOT, DEBT) == []


def test_every_name_of_the_debt_is_a_name_of_the_table():
    named = {row.name for row in RETIRED}
    for relative, names in DEBT.items():
        assert names <= named, (relative, sorted(names - named))
        assert names, relative


def test_the_import_graph_has_no_debt_and_the_specification_imports_nothing_of_the_tests():
    assert not any(name.startswith(IMPORT_RULE) for names in DEBT.values() for name in names)
    assert not [hit for hit in hits(ROOT) if hit[2].startswith(IMPORT_RULE)]


def test_every_excluded_line_is_still_a_hit_of_its_name():
    unexcluded = {(relative, number, name) for relative, number, name in hits(ROOT, {})}
    for (relative, number), (name, reason) in EXCLUDED.items():
        assert (relative, number, name) in unexcluded, f"{relative}:{number} no longer has {name!r}"
        assert reason


def test_the_specification_has_no_function_that_binds_the_hookup_and_the_test_support_has_it():
    """Unbinding is one entry of the binding: the helper is a test aid, and no module of spec/ defines it."""
    from functional import byoo
    from support import hookup

    defined = [
        relative
        for relative, path in files(ROOT)
        if relative.startswith("spec/")
        and (tree := tree_of(path)) is not None
        and any(
            isinstance(node, ast.FunctionDef) and node.name == "with_persisting_hookup"
            for node in ast.walk(tree)
        )
    ]
    assert defined == []
    assert not hasattr(byoo, "with_persisting_hookup")
    assert callable(hookup.with_persisting_hookup)
