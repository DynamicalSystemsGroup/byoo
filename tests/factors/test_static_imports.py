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
"""

import re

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
