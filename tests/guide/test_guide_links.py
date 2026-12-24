"""R-4 (WP8, unit W-B2): the user's documents send the reader nowhere outside the user's set.

The user's set is `docs/guide/` and `docs/reference/`. Every link in them is checked:

- a relative link resolves to a file inside the set, and its anchor (if any) names a heading of that file;
- no link goes to source, tests, work-packages, the contracts, the registry or the builders' records: only to
  another document of the set, or to a public address (`http` or `https`, not fetched here);
- links in code spans and code blocks are text, not links.

The checker is exercised on scratch trees first, so that each rule is shown to catch its own fault, and then
runs over the committed documents.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SET = ("docs/guide", "docs/reference")
AUTHOR = {"docs/guide/author.md": ("docs/contracts",)}
"""The one document that may go beyond the set, and where: the author's guide is written from the contracts, so
it links to them and names their folder; no other document does, and nothing else is open to it."""

INLINE = re.compile(
    r"!?\[(?:[^\]\\]|\\.)*\]\(\s*(<[^>]*>|[^)\s]*)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
)
REFERENCE_USE = re.compile(r"!?\[(?:[^\]\\]|\\.)*\]\[([^\]]*)\]")
REFERENCE_DEF = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*(<[^>]*>|\S+)", re.MULTILINE)
AUTOLINK = re.compile(r"<((?:https?|ftp|mailto|file):[^>\s]*)>")
HTML_LINK = re.compile(
    r"""<(?:a|img)\b[^>]*?\b(?:href|src)\s*=\s*["']([^"']*)["']""", re.IGNORECASE
)
FENCE = re.compile(r"^ {0,3}(```+|~~~+)")
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1", re.DOTALL)


def prose(text: str) -> str:
    """The text with fenced code blocks and code spans blanked: what a reader sees as links is what is left."""
    out, fence = [], None
    for line in text.split("\n"):
        m = FENCE.match(line)
        if fence is None and m:
            fence = m.group(1)[0]
            out.append("")
        elif fence is not None:
            if m and m.group(1)[0] == fence:
                fence = None
            out.append("")
        else:
            out.append(line)
    return CODE_SPAN.sub(lambda m: " " * len(m.group(0)), "\n".join(out))


def slug(heading: str) -> str:
    """The anchor GitHub gives a heading: lower case, formatting marks and punctuation dropped, spaces to hyphens."""
    text = re.sub(r"\\(.)", r"\1", heading.strip().rstrip("#").strip())
    text = re.sub(r"[`*]", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[^\w\- ]", "", text.lower())
    return text.replace(" ", "-")


def anchors(text: str) -> set[str]:
    seen: dict[str, int] = {}
    found = set()
    for line in prose(text).split("\n"):
        m = re.match(r"^ {0,3}#{1,6}\s+(.*)$", line)
        if m:
            base = slug(m.group(1))
            n = seen.get(base, 0)
            seen[base] = n + 1
            found.add(base if n == 0 else f"{base}-{n}")
    return found


def targets(text: str) -> list[str]:
    """Every link target the document writes."""
    shown = prose(text)
    refs = {k.strip().lower(): v.strip("<>") for k, v in REFERENCE_DEF.findall(shown)}
    out = [t.strip("<>") for t in INLINE.findall(shown)]
    out += [
        refs.get(k.strip().lower(), "\0undefined:" + k)
        for k in REFERENCE_USE.findall(shown)
        if k.strip()
    ]
    out += AUTOLINK.findall(shown)
    out += HTML_LINK.findall(shown)
    return [t for t in out if t]


def problems(root: Path, folders: tuple[str, ...] = SET) -> list[str]:
    """Every fault in the links of the documents under `folders` of `root`, one line each."""
    base = root.resolve()
    inside = [(base / f).resolve() for f in folders]
    docs = sorted(p for f in inside if f.is_dir() for p in f.rglob("*.md"))
    faults = []
    for doc in docs:
        here = doc.relative_to(base).as_posix()
        reach = inside + [(base / f).resolve() for f in AUTHOR.get(here, ())]
        for target in targets(doc.read_text()):
            if target.startswith("\0undefined:"):
                faults.append(f"{here}: a reference link with no definition: [{target[11:]}]")
                continue
            if re.match(r"https?://", target, re.IGNORECASE) or target.lower().startswith(
                "mailto:"
            ):
                continue
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("//"):
                faults.append(f"{here}: {target}: only http and https addresses leave the set")
                continue
            path, _, anchor = target.partition("#")
            if "\\" in path or "%" in path:
                faults.append(f"{here}: {target}: a path with an escape is not followed")
                continue
            dest = doc if not path else (doc.parent / path).resolve()
            if not any(dest == f or f in dest.parents for f in reach):
                faults.append(f"{here}: {target}: leaves the user's set")
            elif not dest.is_file():
                faults.append(f"{here}: {target}: no such document")
            elif (
                anchor and dest.suffix == ".md" and anchor.lower() not in anchors(dest.read_text())
            ):
                faults.append(f"{here}: {target}: no such heading")
    return faults


# ---- the checker catches each fault (scratch trees)


def tree(tmp_path: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return tmp_path


def test_R4_a_good_tree_has_no_fault(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/README.md": "# Set\n\nSee [ref](../reference/README.md#the-reference) and [up](#set).\n"
            "Public: [site](https://example.org/a#b) and <https://example.org>.\n",
            "docs/reference/README.md": "# The reference\n\nBack to the [guide](../guide/README.md).\n",
        },
    )
    assert problems(root) == []


def test_R4_a_missing_file_is_caught(tmp_path):
    root = tree(tmp_path, {"docs/guide/README.md": "# A\n\n[x](gone.md)\n"})
    assert problems(root) == ["docs/guide/README.md: gone.md: no such document"]


def test_R4_a_missing_anchor_is_caught_in_this_file_and_in_another(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/README.md": "# A\n\n[x](#nowhere) [y](b.md#absent) [z](b.md#present-one)\n",
            "docs/guide/b.md": "# B\n\n## Present one\n",
        },
    )
    assert problems(root) == [
        "docs/guide/README.md: #nowhere: no such heading",
        "docs/guide/README.md: b.md#absent: no such heading",
    ]


def test_R4_a_link_to_source_tests_records_or_contents_is_caught(tmp_path):
    for target in (
        "../../src/byoo/__init__.py",
        "../../packages/byoo-surface/src/byoo_surface/__init__.py",
        "../../tests/guide/test_guide_links.py",
        "../../work-packages/WP8-scope-of-work.md",
        "../contracts/README.md",
        "../registry/readings.md",
        "../../README.md",
    ):
        root = tree(
            tmp_path / target.replace("/", "_"), {"docs/guide/README.md": f"# A\n\n[x]({target})\n"}
        )
        # make the target exist, so that only the rule (not a missing file) can be the fault
        dest = (root / "docs/guide" / target).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("# T\n")
        assert problems(root) == [f"docs/guide/README.md: {target}: leaves the user's set"], target


def test_R4_the_authors_guide_alone_may_link_to_the_contracts(tmp_path):
    """The author's guide is written from the contracts, so it may link to them; no other document may."""
    root = tree(
        tmp_path,
        {
            "docs/guide/author.md": "# A\n\n[c](../contracts/process-contract.md#one)\n",
            "docs/guide/user.md": "# U\n\n[c](../contracts/process-contract.md)\n",
            "docs/contracts/process-contract.md": "# P\n\n## One\n",
        },
    )
    assert problems(root) == [
        "docs/guide/user.md: ../contracts/process-contract.md: leaves the user's set"
    ]


def test_R4_the_authors_guide_may_not_link_to_anything_else_outside_the_set(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/author.md": "# A\n\n[c](../../src/byoo/__init__.py) [d](../contracts/gone.md)\n",
            "docs/contracts/process-contract.md": "# P\n",
            "src/byoo/__init__.py": "",
        },
    )
    assert problems(root) == [
        "docs/guide/author.md: ../../src/byoo/__init__.py: leaves the user's set",
        "docs/guide/author.md: ../contracts/gone.md: no such document",
    ]


def test_R4_other_schemes_and_escapes_are_caught(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/README.md": "# A\n\n[x](file:///etc/hosts) [y](ftp://h/x) [z](//h/x) [w](a%2e%2e/b.md)\n"
        },
    )
    assert len(problems(root)) == 4


def test_R4_a_reference_style_and_an_html_link_are_checked_too(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/README.md": "# A\n\n[x][one] [y][two] [z][three]\n\n[one]: gone.md\n[two]: b.md\n"
            '\n<a href="gone2.md">q</a> <img src="gone3.png">\n',
            "docs/guide/b.md": "# B\n",
        },
    )
    got = problems(root)
    assert any("gone.md" in f for f in got)
    assert any("no definition" in f and "three" in f for f in got)
    assert any("gone2.md" in f for f in got)
    assert any("gone3.png" in f for f in got)
    assert not any("b.md" in f for f in got)


def test_R4_a_link_written_in_code_is_text_not_a_link(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/README.md": "# A\n\nWrite `[x](gone.md)` like this.\n\n```\n[y](gone.md)\n```\n"
        },
    )
    assert problems(root) == []


def test_R4_a_duplicate_heading_gets_a_numbered_anchor(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/README.md": "# A\n\n## Step\n\n## Step\n\n[a](#step) [b](#step-1) [c](#step-2)\n"
        },
    )
    assert problems(root) == ["docs/guide/README.md: #step-2: no such heading"]


def test_R4_the_slug_follows_the_platform_for_the_headings_the_reference_uses():
    assert slug("act.create\\_record") == "actcreate_record"
    assert slug("Who acts, agents or people") == "who-acts-agents-or-people"
    assert slug("`code` and *plain*") == "code-and-plain"


# ---- the committed documents


def test_R4_every_link_in_the_committed_documents_resolves_inside_the_users_set():
    assert (ROOT / "docs/guide/README.md").is_file()
    assert problems(ROOT) == []


def test_R4_the_set_names_no_internals_in_its_prose():
    """No document points the reader at source, tests or the builders' records, even without a link."""
    markers = (
        "packages/",
        "src/byoo",
        "tests/",
        "work-packages/",
        "docs/contracts",
        "docs/registry",
    )
    hits = []
    for folder in SET:
        for doc in sorted((ROOT / folder).rglob("*.md")):
            here = doc.relative_to(ROOT).as_posix()
            allowed = AUTHOR.get(here, ())
            for n, line in enumerate(doc.read_text().split("\n"), 1):
                hits += [f"{here}:{n}: {m}" for m in markers if m in line and m not in allowed]
    assert hits == []


PRIVATE = ("dsg-ant-private", "/Users/", "/home/")


def private_hits(root: Path) -> list[str]:
    """R-9: private repository names and home-directory paths; ant-rdf, where cited with a commit, off `d71b34e`."""
    hits = []
    for folder in SET:
        for doc in sorted((root / folder).rglob("*.md")):
            text = doc.read_text()
            here = doc.relative_to(root)
            hits += [f"{here}: {m}" for m in PRIVATE if m in text]
            for cited in re.findall(r"ant-rdf[^\n]{0,40}?\b([0-9a-f]{7,40})\b", text):
                if not cited.startswith("d71b34e"):
                    hits.append(f"{here}: ant-rdf cited at {cited}")
    return hits


def test_R9_the_scan_finds_a_private_name_a_home_path_and_a_wrong_commit(tmp_path):
    root = tree(
        tmp_path,
        {
            "docs/guide/a.md": "# A\n\nfrom dsg-ant-private and /Users/x/y\n",
            "docs/reference/b.md": "# B\n\nant-rdf at 1234567abc and ant-rdf at d71b34e\n",
        },
    )
    assert private_hits(root) == [
        "docs/guide/a.md: dsg-ant-private",
        "docs/guide/a.md: /Users/",
        "docs/reference/b.md: ant-rdf cited at 1234567abc",
    ]


def test_R9_the_committed_set_holds_nothing_private():
    assert private_hits(ROOT) == []
