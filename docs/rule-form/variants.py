"""The variants of the eight rules (WP5e-U2, R-2): one row per way the rule's code can produce a finding.

`emit` is the line of SCAT's check code that holds the rule id; `site` is the line that decides the variant, with
a marker its text must hold. `classify.py` fails when either line has moved. Paths are under
`packages/scat-tools/src/scat_tools/`.

`judged` and `total` are read from the code at `site`: of the conditions the code tests to make this finding
(`total`), how many a shape judges once the loader has stated its facts (`judged`); the rest are decided by the
loader and reach the shape only as a verdict. `judged = 0` is a relay: the shape says "no problem was reported".
`facts` names the loader facts the shape reads beyond L1 to L6 (the proposals of `classification.md`).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Variant:
    key: str  # SCAT-X/n
    name: str
    emit: tuple[str, int]  # (file, line) holding the rule id
    site: tuple[str, int, str]  # (file, line, marker the line holds)
    judged: int
    total: int
    facts: tuple[str, ...] = ()
    relay_only: bool = False  # the loader's parse is the finding, and no raw fact can replace it

    @property
    def rule(self) -> str:
        return self.key.split("/")[0]


FM, VW, GR, ST, SS, VT = (
    "checks/frontmatter.py",
    "checks/vaultwide.py",
    "graph.py",
    "checks/statement.py",
    "statements.py",
    "vault.py",
)
TB = "checks/table.py"

VARIANTS = (
    Variant(
        "SCAT-FM-PARSE/1",
        "front matter does not parse (closing line missing, YAML error, not a mapping)",
        (FM, 43),
        (VT, 204, "yaml.safe_load"),
        0,
        1,
        ("L7",),
        True,
    ),
    Variant(
        "SCAT-FM-SHAPE/1",
        "a one-line field (type, status, title, description, claim_type, kind) is not text",
        (FM, 315),
        (FM, 302, "isinstance(v, str)"),
        2,
        2,
    ),
    Variant(
        "SCAT-FM-SHAPE/2",
        "the link-list field (attributed_to) is not a list of text, in a mode that allows it",
        (FM, 370),
        (FM, 336, "attribution.entries(page) is not None"),
        3,
        3,
    ),
    Variant(
        "SCAT-OLD-SHAPE/1",
        "a narrative has the old key timeframe",
        (FM, 248),
        (FM, 234, "OLD_KEY not in page.fields"),
        1,
        1,
    ),
    Variant(
        "SCAT-OLD-SHAPE/2",
        "a page has type group",
        (VW, 160),
        (VW, 141, 'p.type == "group"'),
        0,
        1,
        ("L13",),
    ),
    Variant(
        "SCAT-OLD-SHAPE/3",
        "the vault has a folder group/",
        (VW, 160),
        (VW, 139, '"group").is_dir()'),
        0,
        1,
        ("L13",),
    ),
    Variant(
        "SCAT-OLD-SHAPE/4",
        "the vault has the index file index/group.base",
        (VW, 160),
        (VW, 143, "group.base"),
        0,
        1,
        ("L13",),
    ),
    Variant(
        "SCAT-OLD-SHAPE/5",
        "scat.toml has the key stakeholder_group_cap",
        (VW, 160),
        (VW, 145, "_old_cap_key"),
        0,
        1,
        ("L13",),
    ),
    Variant(
        "SCAT-CAP-CONFIG/1",
        "scat.toml is missing",
        (VW, 98),
        (VT, 348, '"missing"'),
        1,
        1,
        ("L8",),
    ),
    Variant(
        "SCAT-CAP-CONFIG/2",
        "scat.toml is not valid TOML",
        (VW, 98),
        (VT, 352, '"invalid-toml"'),
        0,
        1,
        ("L9",),
        True,
    ),
    Variant(
        "SCAT-CAP-CONFIG/3",
        "caps is not a table",
        (VW, 98),
        (VT, 374, '"bad-value"'),
        1,
        1,
        ("L9",),
    ),
    Variant(
        "SCAT-CAP-CONFIG/4",
        "a cap is not an integer of 1 or more",
        (VW, 98),
        (VT, 384, "bad[layer]"),
        2,
        2,
        ("L9",),
    ),
    Variant(
        "SCAT-TABLE-HEADER/1",
        "the header has the wrong names",
        (TB, 276),
        (GR, 334, '"names"'),
        1,
        1,
        ("L10",),
    ),
    Variant(
        "SCAT-TABLE-HEADER/2",
        "the header has the right names in the wrong order",
        (TB, 276),
        (GR, 334, '"order"'),
        1,
        1,
        ("L10",),
    ),
    Variant(
        "SCAT-TABLE-HEADER/3",
        "no separator row follows the header (alone, or a row follows, or the line is not a separator)",
        (TB, 276),
        (GR, 335, "_is_separator"),
        1,
        1,
        ("L10",),
    ),
    Variant(
        "SCAT-TABLE-ROW/1",
        "a row of four cells does not end with a bar (unclosed)",
        (TB, 276),
        (GR, 241, '"unclosed"'),
        2,
        2,
        ("L10",),
    ),
    Variant(
        "SCAT-TABLE-ROW/2",
        "a row has more than four cells (extra-cells)",
        (TB, 276),
        (GR, 239, '"extra-cells"'),
        2,
        2,
        ("L10",),
    ),
    Variant(
        "SCAT-TABLE-ROW/3",
        "a closed row has three cells (missing-note)",
        (TB, 276),
        (GR, 243, '"missing-note"'),
        2,
        2,
        ("L10",),
    ),
    Variant(
        "SCAT-TABLE-ROW/4",
        "an unclosed row has three cells (missing-note-unclosed)",
        (TB, 276),
        (GR, 243, '"missing-note-unclosed"'),
        2,
        2,
        ("L10",),
    ),
    Variant(
        "SCAT-TABLE-ROW/5",
        "a row has fewer than three cells (too-few)",
        (TB, 276),
        (GR, 245, '"too-few"'),
        2,
        2,
        ("L10",),
    ),
    Variant(
        "SCAT-STATEMENT/1",
        "an item names fewer than two links",
        (ST, 14),
        (SS, 259, "at least two nodes"),
        1,
        1,
        ("L11",),
    ),
    Variant(
        "SCAT-STATEMENT/2",
        "an item has text before its first link or after its last",
        (ST, 14),
        (SS, 264, "begins and ends with a page link"),
        1,
        1,
        ("L11",),
    ),
    Variant(
        "SCAT-STATEMENT/3",
        "a link of the item is not exactly one node page",
        (ST, 14),
        (SS, 274, "is not a node page"),
        1,
        1,
        ("L11",),
    ),
    Variant(
        "SCAT-STATEMENT/4",
        "the words between two links are not an edge type's verb",
        (ST, 14),
        (SS, 283, "is not an edge type"),
        1,
        1,
        ("L11",),
    ),
    Variant(
        "SCAT-STATEMENT/5",
        "a hop joins node types its verb does not join (a layer jump among them)",
        (ST, 14),
        (SS, 294, "a layer jump"),
        1,
        1,
        ("L11",),
    ),
    Variant(
        "SCAT-STATEMENT/6",
        "a hop joins a page to itself",
        (ST, 14),
        (SS, 306, "a hop joins two different pages"),
        1,
        1,
        ("L11",),
    ),
    Variant(
        "SCAT-STATEMENT/7",
        "one statement tells a pair both in favour and against",
        (ST, 14),
        (SS, 317, "both in favour and against"),
        1,
        1,
        ("L11",),
    ),
    Variant(
        "SCAT-NARRATIVE-PARTS/1",
        "the statements of a narrative make more than one connected part",
        (ST, 47),
        (ST, 39, "statements.components"),
        1,
        1,
        ("L12",),
    ),
)
