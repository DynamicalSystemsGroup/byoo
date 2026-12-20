"""R-14 (second half) and R-15 (base side): the tier modules write no file and import no storage."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TIERS = ROOT / "src" / "byoo" / "tiers"

FORBIDDEN_IMPORTS = {
    "scat_tools",
    "rdflib",
    "pyshacl",
    "io",
    "os",
    "shutil",
    "sqlite3",
    "pickle",
    "tempfile",
    "socket",
    "subprocess",
    "datetime.now",
}
FORBIDDEN_CALLS = {"open", "write_text", "write_bytes", "mkdir", "unlink", "now", "today", "time"}
FORBIDDEN_WORDS = ("vault", "rdf", "scat")


def sources():
    return sorted(TIERS.rglob("*.py"))


def violations(text: str) -> list[str]:
    tree = ast.parse(text)
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out += [
                f"import {a.name}" for a in node.names if a.name.split(".")[0] in FORBIDDEN_IMPORTS
            ]
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module.split(".")[0] in FORBIDDEN_IMPORTS:
                out.append(f"from {node.module}")
        elif isinstance(node, ast.Call):
            f = node.func
            name = (
                f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            )
            if name in FORBIDDEN_CALLS:
                out.append(f"call {name}")
    low = text.lower()
    out += [f"word {w}" for w in FORBIDDEN_WORDS if w in low]
    return out


def test_tiers_package_exists():
    assert (TIERS / "__init__.py").is_file()
    assert {p.name for p in sources()} >= {"tierset.py", "waiver.py", "ledger.py", "memory.py"}


def test_no_tier_module_writes_a_file_or_imports_storage_or_reads_a_clock():
    hits = {p.name: violations(p.read_text()) for p in sources()}
    assert {k: v for k, v in hits.items() if v} == {}


def test_the_scan_catches_seeded_violations():
    assert "import scat_tools.vault" in violations("import scat_tools.vault")
    assert "from rdflib" in violations("from rdflib import Graph")
    assert "call open" in violations("open('x', 'w')")
    assert "call now" in violations("import datetime\ndatetime.datetime.now()")
    assert violations("# the vault") == ["word vault"]


def test_machine_schema_is_untouched_by_the_tiers_package():
    # R-15 base side: the tiers package adds nothing to SCAT's machine interface.
    assert not any("machine-interface" in p.read_text() for p in sources())
