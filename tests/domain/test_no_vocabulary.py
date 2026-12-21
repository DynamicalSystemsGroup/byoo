"""WP5b R-1: the base's domain modules hold no vocabulary of either pairing.

A minimal word list drawn from SCAT's glossary and instance data. The full mission R-1 script is
WP5a's; this test is replaced by it when it lands.
"""

import re
from pathlib import Path

DOMAIN = Path(__file__).resolve().parents[2] / "src" / "byoo" / "domain"

# Lower-case words that belong to a pairing (SCAT or ANT), never to the base.
FORBIDDEN = [
    "scat",
    "narrative",
    "ethnograph",
    "claim",
    "vault",
    "codebook",
    "coder",
    "interview",
    "ant-rdf",
    "ant_rdf",
]


def sources() -> list[Path]:
    return sorted(DOMAIN.rglob("*.py"))


def scan(text: str) -> list[str]:
    low = text.lower()
    return [w for w in FORBIDDEN if re.search(re.escape(w), low)]


def test_domain_package_exists():
    assert (DOMAIN / "__init__.py").is_file()


def test_no_pairing_vocabulary():
    hits = {str(p.relative_to(DOMAIN)): scan(p.read_text()) for p in sources()}
    assert {k: v for k, v in hits.items() if v} == {}


def test_scan_catches_a_seeded_term():
    assert scan("x = 'Narrative'") == ["narrative"]
    assert scan("import scat_tools") == ["scat"]
