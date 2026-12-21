"""Mission R-11, static (WP5c R-29; unit U12): the factors are independent in the source.

- `byoo.domain` imports nothing from `byoo.process`, and the reverse;
- no file of the base imports a pairing (`scat_tools`, any workspace member's package, `ant_rdf`);
- the registry's rule declarations carry no status. That clause needs WP5c-U4, which moves SCAT's status
  keys out of `rules.ini` into the pairing; until it merges, the clause is an explicit skip below, and
  what is true now is asserted: the test pairs' declarations carry none.
- the scan fails on a planted import (a scratch copy in `tmp_path`; the real base is never written), for
  each way an import can be written: absolute, `from` a package, relative, inside a function, and a string
  given to `importlib`. WP5a's `tests/process/test_independence.py` (a blocked-import run and a text scan)
  is a different check of the same rule and still holds; this one reads the syntax tree.
- three further forms the scan reads (WP5c-U15, the U12 review's follow-up F2), each shown red on a planted
  scratch module and green on the real tree: an attribute chain rooted at an imported module
  (`import byoo; byoo.process.X`, also through an alias or `__import__("byoo").process`); `from a import *`,
  resolved to the names `a` may bind (`from byoo import *` binds `domain` and `process`); and an
  `importlib.import_module(name)` whose argument is not a constant, which is a finding in either half
  unless the name is a string the file always gives it (a constant, or built only from constants).
  The real base has one non-constant call, the lazy facade `byoo/__init__.py`, outside both halves; the
  list of every such call in the base is pinned, so a new one anywhere fails.
- mutants of the scan: with one of these detections switched off in a scratch copy of the scan, the plants
  of that form go unseen, so the tests above would go red.
"""

import importlib.util
import re
import shutil
from pathlib import Path

import factors_static as fs
import pytest
from factors_pairs import GARDEN_RULES, SHELF_RULES
from factors_scratch import REAL_SRC, copy_base
from factors_static import import_violations, imports_of, pairing_packages

SCAT_RULES = (
    REAL_SRC.parent / "packages" / "scat-tools" / "src" / "scat_tools" / "checks" / "rules.ini"
)


def test_static_domain_imports_nothing_from_process_and_the_reverse():
    assert import_violations() == []


def test_static_no_file_of_the_base_imports_a_pairing():
    assert {"scat_tools", "ant_rdf"} <= pairing_packages()
    assert [v for v in import_violations() if "imports a pairing" in v] == []


def test_static_the_scan_reads_every_file_of_both_factors():
    """It is not passing for want of files: both packages hold modules and the scan finds their imports."""
    for side in ("domain", "process"):
        files = sorted((REAL_SRC / "byoo" / side).rglob("*.py"))
        assert len(files) >= 4, side
        found = {
            n for f in files for _, n in imports_of(f.read_text(encoding="utf-8"), f"byoo.{side}")
        }
        assert any(n.startswith(f"byoo.{side}") for n in found), side


def test_static_registry_declarations_of_the_test_pairs_carry_no_status():
    """True now: the pairs these checks run on declare no status behaviour."""
    for decl in (SHELF_RULES, GARDEN_RULES):
        assert not [rid for rid, r in decl["rules"].items() if "status" in r]


def _scat_declares_status() -> bool:
    return re.search(r"^status_", SCAT_RULES.read_text(encoding="utf-8"), re.MULTILINE) is not None


@pytest.mark.skipif(
    _scat_declares_status(),
    reason="WP5c-U4 has not merged: SCAT's rules.ini still declares status_* keys in the registry's rule "
    "declarations; this clause runs, with no edit, once U4 moves them to the pairing's coupling declaration",
)
def test_static_registry_declarations_carry_no_status_once_u4_has_moved_them():
    from byoo.domain import parse_declarations

    decl = parse_declarations(SCAT_RULES.read_text(encoding="utf-8"))
    assert [rid for rid, r in decl["rules"].items() if "status" in r] == []


# ---- the scan fails on a planted import ----

PLANTS = {
    "domain imports process (absolute)": (
        "byoo/domain/guidance.py",
        "from byoo.process.port import InMemoryPort\n",
        "byoo.domain imports byoo.process",
    ),
    "domain imports process (from the package)": (
        "byoo/domain/conform.py",
        "from byoo import process\n",
        "byoo.domain imports byoo.process",
    ),
    "domain imports process (relative)": (
        "byoo/domain/loader.py",
        "from ..process import refusal\n",
        "byoo.domain imports byoo.process",
    ),
    "process imports domain (absolute)": (
        "byoo/process/guard.py",
        "from byoo.domain import Record\n",
        "byoo.process imports byoo.domain",
    ),
    "process imports domain (inside a function)": (
        "byoo/process/detect.py",
        "\n\ndef _planted():\n    import byoo.domain.registry\n",
        "byoo.process imports byoo.domain",
    ),
    "process imports domain (string to importlib)": (
        "byoo/process/status.py",
        "\nimport importlib\n\nimportlib.import_module('byoo.domain.loader')\n",
        "byoo.process imports byoo.domain",
    ),
    # the forms the scan did not read before WP5c-U15
    "domain reaches process (attribute chain on `import byoo`)": (
        "byoo/domain/guidance.py",
        "\nimport byoo\n\n_PLANTED = byoo.process.Refusal\n",
        "byoo.domain imports byoo.process (`byoo.process.Refusal`)",
    ),
    "process reaches domain (attribute chain on `import byoo`)": (
        "byoo/process/stage.py",
        "\nimport byoo\n\n_PLANTED = byoo.domain.registry.run\n",
        "byoo.process imports byoo.domain (`byoo.domain.registry.run`)",
    ),
    "domain reaches process (attribute chain on an alias)": (
        "byoo/domain/loader.py",
        "\nimport byoo as _b\n\n_PLANTED = _b.process.port.InMemoryPort\n",
        "byoo.domain imports byoo.process (`byoo.process.port.InMemoryPort`)",
    ),
    "process reaches domain (attribute chain on `__import__`)": (
        "byoo/process/detect.py",
        "\n_PLANTED = __import__('byoo').domain.Record\n",
        "byoo.process imports byoo.domain (`byoo.domain.Record`)",
    ),
    "process reaches domain (attribute chain inside a function)": (
        "byoo/process/guard.py",
        "\nimport byoo\n\n\ndef _planted():\n    return byoo.domain.load_domain\n",
        "byoo.process imports byoo.domain (`byoo.domain.load_domain`)",
    ),
    "domain reaches process (from byoo import *)": (
        "byoo/domain/conform.py",
        "\nfrom byoo import *\n",
        "byoo.domain imports byoo.process (`byoo.process`)",
    ),
    "process reaches domain (from byoo import *)": (
        "byoo/process/status.py",
        "\nfrom byoo import *\n",
        "byoo.process imports byoo.domain (`byoo.domain`)",
    ),
    "domain reaches process (from .. import *)": (
        "byoo/domain/registry.py",
        "\nfrom .. import *\n",
        "byoo.domain imports byoo.process (`byoo.process`)",
    ),
    "domain imports a name given to import_module that is not constant": (
        "byoo/domain/guidance.py",
        "\nimport importlib\n\n\ndef _planted(name):\n    return importlib.import_module(name)\n",
        "is not constant",
    ),
    "process imports a name built by `__import__` from a call": (
        "byoo/process/port.py",
        "\n\ndef _planted(side):\n    return __import__('byoo.' + side.upper())\n",
        "is not constant",
    ),
    "domain imports an f-string name built from a variable": (
        "byoo/domain/loader.py",
        "\nfrom importlib import import_module\n\n\ndef _planted(x):\n    return import_module(f'byoo.{x}')\n",
        "is not constant",
    ),
    "domain imports process by a name held in a reassigned variable": (
        "byoo/domain/conform.py",
        "\nimport importlib\n\n_NAME = 'json'\n_NAME = 'byoo.process.port'\nimportlib.import_module(_NAME)\n",
        "is not constant",
    ),
    "domain imports process by a constant name": (
        "byoo/domain/guidance.py",
        "\nimport importlib\n\n_NAME = 'byoo.process.port'\nimportlib.import_module(_NAME)\n",
        "byoo.domain imports byoo.process (`byoo.process.port`)",
    ),
    "process imports domain by a name built from constants": (
        "byoo/process/guard.py",
        "\nimport importlib\n\n_SIDE = 'domain'\nimportlib.import_module('byoo.' + _SIDE + '.registry')\n",
        "byoo.process imports byoo.domain (`byoo.domain.registry`)",
    ),
    # follow-ups (the fresh review of WP5c-U15): keywords, an alias of the importer, a relative name, a rebinding
    "domain imports process (import_module with the name as a keyword)": (
        "byoo/domain/guidance.py",
        "\nimport importlib\n\nimportlib.import_module(name='byoo.process.port')\n",
        "byoo.domain imports byoo.process (`byoo.process.port`)",
    ),
    "process imports domain (__import__ with the name as a keyword)": (
        "byoo/process/stage.py",
        "\n__import__(name='byoo.domain.registry')\n",
        "byoo.process imports byoo.domain (`byoo.domain.registry`)",
    ),
    "domain imports process (a keyword name that is not constant)": (
        "byoo/domain/loader.py",
        "\nimport importlib\n\n\ndef _planted(n):\n    return importlib.import_module(name=n)\n",
        "is not constant",
    ),
    "domain imports process (from importlib import import_module as ...)": (
        "byoo/domain/guidance.py",
        "\nfrom importlib import import_module as _im\n\n_im('byoo.process.port')\n",
        "byoo.domain imports byoo.process (`byoo.process.port`)",
    ),
    "domain imports a name given to an alias of import_module that is not constant": (
        "byoo/domain/conform.py",
        "\nfrom importlib import import_module as _im\n\n\ndef _planted(n):\n    return _im(n)\n",
        "is not constant",
    ),
    "process imports domain (a name bound to importlib.import_module)": (
        "byoo/process/guard.py",
        "\nimport importlib\n\n_f = importlib.import_module\n_f('byoo.domain.registry')\n",
        "byoo.process imports byoo.domain (`byoo.domain.registry`)",
    ),
    "process imports domain (a name bound to __import__)": (
        "byoo/process/detect.py",
        "\n_g = __import__\n_g('byoo.domain')\n",
        "byoo.process imports byoo.domain (`byoo.domain`)",
    ),
    "process imports domain (a name bound to a name bound to __import__)": (
        "byoo/process/port.py",
        "\n_g = __import__\n_h = _g\n_h('byoo.domain')\n",
        "byoo.process imports byoo.domain (`byoo.domain`)",
    ),
    "domain imports process (a relative name and its package)": (
        "byoo/domain/guidance.py",
        "\nimport importlib\n\nimportlib.import_module('.process.port', 'byoo')\n",
        "byoo.domain imports byoo.process (`byoo.process.port`)",
    ),
    "process imports domain (a relative name, the package as a keyword)": (
        "byoo/process/stage.py",
        "\nimport importlib\n\nimportlib.import_module('.domain', package='byoo')\n",
        "byoo.process imports byoo.domain (`byoo.domain`)",
    ),
    "domain imports a relative name with no package": (
        "byoo/domain/loader.py",
        "\nimport importlib\n\nimportlib.import_module('.process')\n",
        "is not constant",
    ),
    "domain reaches process (a rebound module)": (
        "byoo/domain/guidance.py",
        "\nimport byoo\n\n_m = byoo\n_PLANTED = _m.process.Refusal\n",
        "byoo.domain imports byoo.process (`byoo.process.Refusal`)",
    ),
    "domain reaches process (a module rebound twice)": (
        "byoo/domain/loader.py",
        "\nimport byoo\n\n_a = byoo\n_b = _a\n_PLANTED = _b.process.Refusal\n",
        "byoo.domain imports byoo.process (`byoo.process.Refusal`)",
    ),
    "process reaches domain (a name bound to the result of import_module)": (
        "byoo/process/guard.py",
        "\nimport importlib\n\n_m = importlib.import_module('byoo')\n_PLANTED = _m.domain.Record\n",
        "byoo.process imports byoo.domain (`byoo.domain.Record`)",
    ),
    "domain imports a pairing": (
        "byoo/domain/registry.py",
        "\nimport scat_tools.process.instance\n",
        "the base imports a pairing, `scat_tools.process.instance`",
    ),
    "process imports a pairing (from)": (
        "byoo/process/stage.py",
        "\nfrom scat_tools import tbox\n",
        "the base imports a pairing, `scat_tools",
    ),
}


def test_static_control_unplanted_scratch_copy_is_clean(tmp_path):
    assert import_violations(copy_base(tmp_path)) == []


@pytest.mark.parametrize("label", PLANTS)
def test_static_the_scan_fails_on_a_planted_import(tmp_path, label):
    rel, line, expect = PLANTS[label]
    root = copy_base(tmp_path)
    path = root / rel
    path.write_text(path.read_text(encoding="utf-8") + line, encoding="utf-8")
    got = import_violations(root)
    assert got, f"planted `{line.strip()}` in {rel} and the scan found nothing"
    assert any(expect in v and v.startswith(rel) for v in got), got
    assert (REAL_SRC / rel).read_text(encoding="utf-8") == path.read_text(
        encoding="utf-8"
    ).removesuffix(line)


def test_static_a_planted_import_in_a_docstring_or_comment_is_not_an_import(tmp_path):
    """The scan reads syntax, so it is not fooled the other way either (no false alarm on a word)."""
    root = copy_base(tmp_path)
    path = root / "byoo/domain/guidance.py"
    path.write_text(
        path.read_text(encoding="utf-8")
        + '\n# from byoo.process import port\nX = "import scat_tools"\n',
        encoding="utf-8",
    )
    assert import_violations(root) == []


@pytest.mark.parametrize("label", PLANTS)
def test_static_a_planted_import_taken_out_again_is_clean(tmp_path, label):
    rel, line, _ = PLANTS[label]
    root = copy_base(tmp_path)
    path = root / rel
    path.write_text(path.read_text(encoding="utf-8") + line, encoding="utf-8")
    assert import_violations(root), "red with it"
    shutil.copyfile(REAL_SRC / rel, path)
    assert import_violations(root) == [], "green once it is taken out"


# ---- the new forms on the real base, and the helpers ----


def test_static_the_real_base_has_no_attribute_reach_star_import_or_non_constant_import_in_a_half():
    """Green on the real tree: nothing of the three forms reaches the other factor, and neither half calls
    `import_module` or `__import__` with an argument that is not constant."""
    assert import_violations() == []
    for side in ("domain", "process"):
        for f in sorted((REAL_SRC / "byoo" / side).rglob("*.py")):
            assert fs.non_literal_imports(f.read_text(encoding="utf-8")) == [], f


def test_static_the_only_non_constant_import_in_the_base_is_the_lazy_facade():
    """Outside the halves a non-constant import is not a violation of R-11, but a new one is a change to look
    at: the whole list is pinned. `byoo/__init__.py` reaches each half by name on first use (`byoo.process`)."""
    assert fs.non_literal_sites() == ["byoo/__init__.py:17"]


EXPECTED_HALVES = ("domain", "process", "records")


def test_static_the_facade_imports_only_the_names_of_its_closed_halves_tuple():
    """The one non-constant import (`byoo/__init__.py:17`) imports `byoo.<name>` for a name in `_HALVES` only,
    so the tuple is pinned: widening the facade to reach another module fails here."""
    import byoo

    assert byoo._HALVES == EXPECTED_HALVES
    with pytest.raises(AttributeError):
        byoo.__getattr__("coupling")  # a name outside the tuple is refused, not imported


def test_static_a_non_constant_import_outside_the_halves_changes_the_pinned_list(tmp_path):
    root = copy_base(tmp_path)
    path = root / "byoo/coupling/evaluate.py"
    path.write_text(
        path.read_text(encoding="utf-8")
        + "\nimport importlib\n\n\ndef _planted(n):\n    return importlib.import_module(n)\n",
        encoding="utf-8",
    )
    assert import_violations(root) == []  # not in a half: not a finding of R-11
    assert fs.non_literal_sites(root) != ["byoo/__init__.py:17"]
    assert any(s.startswith("byoo/coupling/evaluate.py:") for s in fs.non_literal_sites(root))


@pytest.mark.parametrize(
    ("source", "lines"),
    [
        ("import importlib\nimportlib.import_module('byoo.x')\n", []),
        ("import importlib\nimportlib.import_module('byoo.' + 'x')\n", []),
        ("import importlib\nN = 'byoo'\nimportlib.import_module(f'{N}.x')\n", []),
        ("import importlib\nN = 'byoo'\nimportlib.import_module(N + '.x')\n", []),
        ("import importlib\nimportlib.import_module(name)\n", [2]),
        ("import importlib\nN = 'a'\nN = 'b'\nimportlib.import_module(N)\n", [4]),
        ("import importlib\nN = 'a'\nN += 'b'\nimportlib.import_module(N)\n", [4]),
        ("import importlib\ndef f(N='a'):\n    importlib.import_module(N)\n", [3]),
        ("import importlib\nfor N in ('a', 'b'):\n    importlib.import_module(N)\n", [3]),
        ("__import__(input())\n", [1]),
        ("import importlib\nimportlib.import_module(f'a.{x}')\n", [2]),
        ("import importlib\nimportlib.import_module(f'a.{x!r}')\n", [2]),
    ],
)
def test_static_a_constant_is_resolved_and_anything_else_is_non_constant(source, lines):
    assert fs.non_literal_imports(source) == lines


def test_static_star_names_read_all_when_literal_else_every_public_name_and_submodule(tmp_path):
    pkg = tmp_path / "pkg"
    (pkg / "sub").mkdir(parents=True)
    (pkg / "sub" / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "mod.py").write_text("", encoding="utf-8")
    (pkg / "_private.py").write_text("", encoding="utf-8")
    (pkg / "__init__.py").write_text(
        "from os import path as p\nA = 1\n_B = 2\n\n\ndef f(): ...\n\n\nclass C: ...\n",
        encoding="utf-8",
    )
    assert fs.star_names(tmp_path, "pkg") == ["A", "C", "f", "mod", "p", "sub"]
    (pkg / "__init__.py").write_text("__all__ = ['A', 'mod']\nA = 1\n", encoding="utf-8")
    assert fs.star_names(tmp_path, "pkg") == ["A", "mod"]
    (pkg / "__init__.py").write_text("__all__ = ['A'] + ['mod']\nA = 1\n", encoding="utf-8")
    assert fs.star_names(tmp_path, "pkg") == ["A", "mod", "sub"], (
        "a computed __all__ is read as everything"
    )
    assert fs.star_names(tmp_path, "rdflib") == [], (
        "a library is not the base's: no names to resolve"
    )
    assert fs.star_names(tmp_path, "pkg.mod") == []


def test_static_a_star_import_reaches_what_the_package_exports(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("__all__ = ['other']\n", encoding="utf-8")
    got = imports_of("from pkg import *\n", "x", tmp_path)
    assert got == [(1, "pkg"), (1, "pkg.other")]


def test_static_an_attribute_chain_is_read_through_every_way_a_module_is_bound():
    src = (
        "import byoo\nimport byoo.process as bp\nimport byoo as b\nfrom byoo import domain as d\n"
        "byoo.a\nbp.b\nb.c\nd.e\n__import__('byoo').f\nunrelated.g\n"
    )
    found = {name for _, name in imports_of(src, "x")}
    assert {"byoo.a", "byoo.process.b", "byoo.c", "byoo.domain.e", "byoo.f"} <= found
    assert not any(n.endswith(".g") for n in found)


# ---- mutants of the scan: switch one detection off in a scratch copy, its plants go unseen ----


def _mutant_scan(tmp_path: Path, old: str, new: str):
    """A copy of `factors_static.py` with one edit applied, loaded as a module of its own."""
    src = (Path(__file__).with_name("factors_static.py")).read_text(encoding="utf-8")
    assert src.count(old) == 1, f"the mutant's text is not found exactly once: {old!r}"
    path = tmp_path / "factors_static_mutant.py"
    path.write_text(src.replace(old, new), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("factors_static_mutant", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _plant(tmp_path, label):
    rel, line, _ = PLANTS[label]
    root = copy_base(tmp_path / "base")
    path = root / rel
    path.write_text(path.read_text(encoding="utf-8") + line, encoding="utf-8")
    return root


ATTRIBUTE = [
    "domain reaches process (attribute chain on `import byoo`)",
    "process reaches domain (attribute chain on `import byoo`)",
    "domain reaches process (attribute chain on an alias)",
    "process reaches domain (attribute chain on `__import__`)",
    "process reaches domain (attribute chain inside a function)",
]
STAR = [
    "domain reaches process (from byoo import *)",
    "process reaches domain (from byoo import *)",
    "domain reaches process (from .. import *)",
]
NON_CONSTANT = [
    "domain imports a name given to import_module that is not constant",
    "process imports a name built by `__import__` from a call",
    "domain imports an f-string name built from a variable",
    "domain imports process by a name held in a reassigned variable",
]


@pytest.mark.parametrize(
    ("what", "labels", "old", "new"),
    [
        ("attribute scan off", ATTRIBUTE, "elif isinstance(node, ast.Attribute):", "elif False:"),
        ("star resolution off", STAR, 'if any(a.name == "*" for a in node.names):', "if False:"),
        (
            "non-constant check off",
            NON_CONSTANT,
            "for line in non_literal_imports(source) if halves(module) else ():",
            "for line in ():",
        ),
        (
            "non-constant check on the halves narrowed to one",
            NON_CONSTANT[:1],
            'return _within(module, "byoo.domain") or _within(module, "byoo.process")',
            'return _within(module, "byoo.process")',
        ),
    ],
)
def test_static_mutant_scan_with_one_detection_off_misses_its_plants(
    tmp_path, what, labels, old, new
):
    scan = _mutant_scan(tmp_path, old, new)
    for i, label in enumerate(labels):
        root = _plant(tmp_path / str(i), label)
        got = scan.import_violations(root, frozenset(fs.NAMED_PAIRINGS))
        expected = PLANTS[label][2]
        assert not any(expected in v for v in got), (
            f"{what}: the mutant still sees `{label}`: {got}"
        )
        assert any(expected in v for v in import_violations(root)), "the real scan sees it"


def test_static_mutant_scan_that_never_resolves_a_constant_flags_a_harmless_one(tmp_path):
    """The constant rule is two-sided: switched off, a name held in a constant is called non-constant."""
    harmless = "import importlib\n_M = 'json'\nimportlib.import_module(_M)\n"
    assert fs.non_literal_imports(harmless) == []
    scan = _mutant_scan(
        tmp_path,
        "        if isinstance(only, ast.Constant) and isinstance(only.value, str):\n            out[name] = only.value",
        "        if False:\n            out[name] = ''",
    )
    assert scan.non_literal_imports(harmless) == [3]
    constant = (
        "byoo/domain/guidance.py",
        "\nimport importlib\n\n_NAME = 'byoo.process.port'\nimportlib.import_module(_NAME)\n",
    )
    root = copy_base(tmp_path / "base")
    path = root / constant[0]
    path.write_text(path.read_text(encoding="utf-8") + constant[1], encoding="utf-8")
    got = scan.import_violations(root, frozenset(fs.NAMED_PAIRINGS))
    assert not any("byoo.domain imports byoo.process (`byoo.process.port`)" in v for v in got)


# ---- the follow-ups of the fresh review: keywords, an alias of the importer, a relative name, a rebinding ----

KEYWORD = [
    "domain imports process (import_module with the name as a keyword)",
    "process imports domain (__import__ with the name as a keyword)",
]
IMPORTER_ALIAS = [
    "domain imports process (from importlib import import_module as ...)",
]
IMPORTER_BOUND = [
    "process imports domain (a name bound to importlib.import_module)",
    "process imports domain (a name bound to __import__)",
    "process imports domain (a name bound to a name bound to __import__)",
]
RELATIVE = [
    "domain imports process (a relative name and its package)",
    "process imports domain (a relative name, the package as a keyword)",
]
REBOUND = [
    "domain reaches process (a rebound module)",
    "domain reaches process (a module rebound twice)",
    "process reaches domain (a name bound to the result of import_module)",
]


@pytest.mark.parametrize(
    ("what", "labels", "old", "new"),
    [
        (
            "the keyword `name` not read",
            KEYWORD,
            'return called and (bool(node.args) or any(k.arg == "name" for k in node.keywords))',
            "return called and bool(node.args)",
        ),
        (
            "an `import ... as` alias of the importer not followed",
            IMPORTER_ALIAS,
            "names |= {a.asname for a in node.names if a.asname and a.name in IMPORTERS}",
            "pass",
        ),
        (
            "a name bound to the importer not followed",
            IMPORTER_BOUND,
            "if name not in names and callee(value):",
            "if False:",
        ),
        (
            "a relative name not resolved against its package",
            RELATIVE,
            "return importlib.util.resolve_name(text, base) if base else None",
            "return None",
        ),
        (
            "a rebinding of a module not followed",
            REBOUND,
            "            if reached:",
            "            if False:",
        ),
    ],
)
def test_static_mutant_scan_without_one_followed_form_misses_its_plants(
    tmp_path, what, labels, old, new
):
    scan = _mutant_scan(tmp_path, old, new)
    for i, label in enumerate(labels):
        root = _plant(tmp_path / str(i), label)
        got = scan.import_violations(root, frozenset(fs.NAMED_PAIRINGS))
        expected = PLANTS[label][2]
        assert not any(expected in v for v in got), (
            f"{what}: the mutant still sees `{label}`: {got}"
        )
        assert any(expected in v for v in import_violations(root)), "the real scan sees it"


@pytest.mark.parametrize(
    ("source", "reaches"),
    [
        ("import importlib\nimportlib.import_module(name='byoo.process')\n", ["byoo.process"]),
        ("import importlib\nimportlib.import_module('.process', 'byoo')\n", ["byoo.process"]),
        ("import importlib\nimportlib.import_module('..x.y', 'a.b.c')\n", ["a.b.x.y"]),
        ("from importlib import import_module as im\nim('p.q')\n", ["p.q"]),
        ("import importlib\nf = importlib.import_module\ng = f\ng('p.q')\n", ["p.q"]),
        ("import byoo\nm = byoo\nn = m\nn.process.X\n", ["byoo.process.X", "byoo.process"]),
        ("import byoo\nm = byoo.process\nm.X\n", ["byoo.process", "byoo.process.X"]),
    ],
)
def test_static_what_a_followed_form_reaches(source, reaches):
    got = {name for _, name in imports_of(source, "x")}
    assert set(reaches) <= got, got


@pytest.mark.parametrize(
    ("source", "lines"),
    [
        ("import importlib\nimportlib.import_module('.x')\n", [2]),
        ("import importlib\nimportlib.import_module('.x', pkg)\n", [2]),
        ("import importlib\nimportlib.import_module('..x', 'a')\n", [2]),
        ("import importlib\nimportlib.import_module(name=n)\n", [2]),
        ("from importlib import import_module as im\nim(n)\n", [2]),
        ("import importlib\nf = importlib.import_module\nf(n)\n", [3]),
        ("import importlib\nimportlib.import_module(*a)\n", [2]),
        ("import byoo\nm = byoo\nm.process\nunrelated(name=1)\n", []),
    ],
)
def test_static_what_a_followed_form_cannot_name_is_non_constant(source, lines):
    assert fs.non_literal_imports(source) == lines
