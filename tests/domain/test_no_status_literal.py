"""WP5b R-5: the base's domain modules hold no status literal: a status is a string the registry does not
interpret."""

import re
from pathlib import Path

DOMAIN = Path(__file__).resolve().parents[2] / "src" / "byoo" / "domain"
# SCAT's status values, and the field name every pairing here calls its status.
STATUS_WORDS = re.compile(r"\b(stub|draft|done)\b", re.IGNORECASE)


def hits(text: str) -> list[str]:
    return STATUS_WORDS.findall(text)


def test_no_status_literal_in_the_domain_modules():
    found = {
        str(p.relative_to(DOMAIN)): hits(p.read_text(encoding="utf-8"))
        for p in sorted(DOMAIN.rglob("*.py"))
    }
    assert {k: v for k, v in found.items() if v} == {}


def test_the_scan_catches_a_seeded_literal():
    assert hits('if status == "done":') == ["done"]
    assert hits("a stub page") == ["stub"]
    assert hits("abandoned") == []


def test_no_comparison_of_statuses_in_the_registry():
    src = (DOMAIN / "registry.py").read_text(encoding="utf-8")
    assert "from_status" not in src  # the registry stores no status at all (OD1(a))
    assert not re.search(r"\bstatus\w*\s*(<|>|<=|>=|==|!=)", src)
