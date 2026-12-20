"""WP5b R-14: the base writes no file and opens no store.

Nothing under src/byoo/domain imports a storage or file-reading module, and no call opens a file.
"""

import ast
from pathlib import Path

DOMAIN = Path(__file__).resolve().parents[2] / "src" / "byoo" / "domain"

FORBIDDEN_MODULES = {
    "vault",
    "rdf",
    "export",
    "scat_tools",
    "sqlite3",
    "shelve",
    "dbm",
    "pickle",
    "shutil",
    "tempfile",
    "glob",
    "os",
}
FORBIDDEN_CALLS = {"open", "read_text", "read_bytes", "write_text", "write_bytes"}


def violations(source: str) -> list[str]:
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""] + [a.name for a in node.names]
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
            if name in FORBIDDEN_CALLS:
                found.append(f"call {name}")
            continue
        else:
            continue
        for n in names:
            if any(part in FORBIDDEN_MODULES for part in n.split(".")):
                found.append(f"import {n}")
    return found


def test_domain_package_exists():
    assert (DOMAIN / "__init__.py").is_file()


def test_domain_has_no_storage():
    bad = {}
    for p in sorted(DOMAIN.rglob("*.py")):
        v = violations(p.read_text())
        if v:
            bad[str(p.relative_to(DOMAIN))] = v
    assert bad == {}


def test_check_catches_seeded_violations():
    assert violations("import sqlite3") == ["import sqlite3"]
    assert violations("from scat_tools import vault") != []
    assert violations("open('f').read()") == ["call open"]
    assert violations("from pathlib import Path\nPath('a').read_text()") == ["call read_text"]
