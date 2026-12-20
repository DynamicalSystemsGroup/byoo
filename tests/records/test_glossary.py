"""WP5d R-21: the five records terms are in glossary.yaml, once each, each with a sense.

The terms are page, vault, store, telling and process record (WP5d scope, "Terms", added by U0).
"""

import re
from pathlib import Path

GLOSSARY = Path(__file__).resolve().parents[2] / "glossary.yaml"
TERMS = ["page", "vault", "store", "telling", "process record"]


def sense_of(text: str, term: str) -> str | None:
    """The value of a top-level key, with its indented continuation lines, or None if absent."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.fullmatch(rf"{re.escape(term)}:(.*)", line):
            body = [line.split(":", 1)[1].strip()]
            for follow in lines[i + 1 :]:
                if follow.startswith(" ") and follow.strip():
                    body.append(follow.strip())
                else:
                    break
            return " ".join(part for part in body if part and part not in (">-", "|"))
    return None


def test_each_records_term_is_a_top_level_key_once():
    text = GLOSSARY.read_text(encoding="utf-8")
    for term in TERMS:
        count = len(re.findall(rf"^{re.escape(term)}:", text, re.MULTILINE))
        assert count == 1, f"{term!r} appears {count} times in glossary.yaml"


def test_each_records_term_has_a_sense():
    text = GLOSSARY.read_text(encoding="utf-8")
    for term in TERMS:
        sense = sense_of(text, term)
        assert sense, f"{term!r} has no sense in glossary.yaml"
