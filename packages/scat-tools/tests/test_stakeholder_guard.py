"""The S layer is the stakeholder, and the old word stays out of the shipped files.

A file may use the old spellings only where it names the old shape on purpose: the migration, its refusal and the
pages that document them. Plain English "group" (a group of narratives, a regex group) is not the S layer and is not
matched by these patterns.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCANNED = (
    "src",
    "contracts",
    "ontology",
    "docs",
    "skills",
    "glossary.yml",
    "GLOSSARY.md",
    "README.md",
    "tests",
    "research/node-pages/vault",
    "research/range/koi/vault",
)
SUFFIXES = {".py", ".md", ".yml", ".ttl", ".json", ".toml", ".base", ".svg", ".txt", ".ipynb"}

# The S layer's old spellings: the class, the key as a quoted string or a `type:` value, the folder, the index file,
# the cap key, and the label forms.
OLD = [
    r"scat:Group\b",
    r"stakeholder_group_cap",
    r"index/group\b",
    r"type:\s*[\"']?group\b",
    r"(?<![\w.-])group/",
    r"[\"'`]group[\"'`]",
    r"\bstakeholder[- ]groups?\b",
    r"\bgroups? of stakeholders\b",
    r"\b(?:the|a|each|every|new|one) group (?:page|node|layer|cap|folder|key|type)s?\b",
    r"\bgroup (?:pages|nodes|cap)\b",
    r"\bctx\.groups\b",
]
PATTERN = re.compile("|".join(f"(?:{p})" for p in OLD))

# Where the old shape is named on purpose: the migration, its rule, their tests and the pages that document them.
ALLOWED = {
    "src/scat_tools/ops/migrate.py",
    "src/scat_tools/checks/vaultwide.py",
    "src/scat_tools/__init__.py",
    "src/scat_tools/cli.py",
    "tests/docs/test_terms.py",
    "tests/ops/test_ops_migrate_stakeholder.py",
    "tests/checks/test_old_shape.py",
    "tests/independent/test_seeded_defects.py",
    "tests/machine/test_fix_data_family1.py",
    "tests/test_stakeholder_guard.py",
    "contracts/rule-catalogue.md",
    "contracts/page-contracts.md",
    "docs/getting-started.md",
}
# The two reference pages list every command; the old word is allowed only in a paragraph or section about the migration.
BY_PARAGRAPH = {"docs/reference/cli.md", "docs/reference/api.md"}


def files():
    for name in SCANNED:
        base = ROOT / name
        for path in [base] if base.is_file() else sorted(base.rglob("*")):
            if path.is_file() and path.suffix in SUFFIXES and "__pycache__" not in path.parts:
                yield path


def test_no_folder_or_file_is_named_for_the_old_layer():
    names = [
        p.relative_to(ROOT).as_posix()
        for name in SCANNED
        for p in ([ROOT / name] if (ROOT / name).is_file() else (ROOT / name).rglob("*"))
        if p.name in {"group", "group.base"} or p.name.startswith("group.")
    ]
    assert names == []


@pytest.mark.parametrize("path", [p for p in files()], ids=lambda p: p.relative_to(ROOT).as_posix())
def test_the_old_word_does_not_name_the_s_layer(path):
    rel = path.relative_to(ROOT).as_posix()
    if rel in ALLOWED:
        pytest.skip("names the old shape on purpose")
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    hits = []
    for n, line in enumerate(lines, 1):
        if not PATTERN.search(line):
            continue
        if rel in BY_PARAGRAPH:
            start = n - 1
            while start > 0 and lines[start - 1].strip():
                start -= 1
            end = n
            while end < len(lines) and lines[end].strip():
                end += 1
            heading = next((x for x in reversed(lines[:n]) if x.startswith("#")), "")
            if re.search(r"migrat", "\n".join([heading, *lines[start:end]]), re.IGNORECASE):
                continue
        hits.append(f"{rel}:{n}: {line.strip()[:120]}")
    assert hits == []


def test_the_patterns_catch_the_old_spellings():
    for text in (
        "scat:Group a owl:Class",
        "stakeholder_group_cap = 3",
        "type: group",
        "see group/borrowers.md",
        "index/group.base",
        'key = "group"',
        "the stakeholder groups",
        "a group page",
    ):
        assert PATTERN.search(text), text
    for text in (
        "a group of narratives",
        "m.group(1)",
        "the narratives are grouped",
        "uv sync --group docs",
    ):
        assert not PATTERN.search(text), text
