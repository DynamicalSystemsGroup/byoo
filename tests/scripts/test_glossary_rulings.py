"""The approved glossary holds the chief engineer's rulings of 29 Dec to 1 Jan, and keeps holding them.

The checks are functions of a glossary text and of data written here from the rulings (never read from the
glossary or from the code that edits it). The real tests run them on this checkout's glossary. The planted tests
run them on a small glossary built here and show that each fault fails: a missing, extra or misplaced entry, an
eighth new entry, an entry without its four cells or with a gap word outside the glossary's set, a changed row
that still holds its old phrase, section 9's `step` row not naming resolution, a first column of section 8 or 9
that changed, and an entry for one of the ten words that have none. The unnumbered first section, *Start here*, is
read as section 0: an entry missing from it, doubled in it or left behind in its old section fails, and so does a
link of the designer's page (docs/guides/simple-game.md) to a section that does not hold the entry, or a header that
does not record the tiers and the line for *base* and *guard*.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GLOSSARY = ROOT / "docs" / "vocabulary" / "glossary.md"
GUIDE = ROOT / "docs" / "guides" / "simple-game.md"

# The unnumbered first section, the words a designer meets first, read as section 0: the tiers, the ACE's call
# (work-packages/MISSION-3-decisions.md, 1 Jan 2027, 15:11 and 15:30).
START = 0
START_HEADING = "## Start here"

GAP_WORDS = {"same", "narrower", "broader", "defined"}

# The seven new entries: word -> (section, gap), from the rulings of 29 Dec.
NEW_ENTRIES = {
    "binding": (6, "narrower"),
    "rig": (START, "narrower"),
    "adapter": (4, "narrower"),
    "plugin": (4, "narrower"),
    "resolution": (3, "defined"),
    "realisation": (3, "narrower"),
    "assessment": (5, "narrower"),
}

# The entry of 30 Dec 2026, 14:40 (his glossary ruling): the one new name, *play* the noun, apart from play the verb.
PLAY_ENTRY = {"play": (3, "narrower")}

# The two entries of his mapping of 31 Dec 2026, 08:28 (6.14): *signal* between the game and the world, *verdict* in playing.
SIGNAL_VERDICT = {"signal": (4, "narrower"), "verdict": (START, "narrower")}

# The two entries drafted in WP39-G1 for the words the designer's page uses without one; they land only on his ruling
# (MISSION-3-decisions, 1 Jan 2027, 15:30), whose date the header records.
BASE_GUARD = {"base": (START, "narrower"), "guard": (START, "narrower")}

# What the reworded and the new entries must say, from the rulings of 30 Dec (14:17, 3.1; 14:40): section, key, phrases.
HOLDS = [
    (
        3,
        "play",
        (
            "playbook",
            "state of play",
            "run of play",
            "cannot be determined",
            "A play may be implemented as a skill file",
        ),
    ),
    (3, "playbook", ("collection of plays", "guidance, not rules")),
    (4, "signal", ("reading", "receipt", "answer", "identification", "not a signal")),
    (
        START,
        "verdict",
        ("guard", "role check", "state check", "cannot be determined", "not verified"),
    ),
    # His ruling of 1 Jan 2027, 10:19, tuned at 10:20: the anchor concepts, not the exact phrasing.
    (
        1,
        "organisation",
        (
            "governance, game designer, custodian and players",
            "participants",
            "hookups",
            "never specifies it fully",
            "inside the game",
            "from outside",
        ),
    ),
]

# The names of every entry by section, as they are after the change: the approved glossary's, the seven, the four, and
# the two of 31 Dec (signal, verdict), and organisation (1 Jan). Start here holds the words the designer's page lists,
# moved from sections 1, 2, 3 and 6, with base and guard.
SNAPSHOT = {
    START: [
        "game",
        "world model",
        "rules",
        "case",
        "stage",
        "action",
        "move",
        "result",
        "player",
        "bare game",
        "rig",
        "governance",
        "rules of change",
        "revision",
        "custodian",
        "base",
        "verdict",
        "guard",
    ],
    1: [
        "participant",
        "organisation",
        "game designer",
        "identity",
        "agent",
        "principal",
        "assistant",
        "stakeholder",
    ],
    2: [
        "state of play",
        "laws of motion",
        "fieldsite",
        "world",
        "goals",
        "facilities",
    ],
    3: [
        "situation",
        "role",
        "session",
        "turn",
        "call",
        "listing",
        "query",
        "play",
        "playbook",
        "policy",
        "SOP",
        "machinery",
        "resolution",
        "realisation",
    ],
    4: [
        "hookup",
        "oracle",
        "reading",
        "observation",
        "outcome",
        "actuation",
        "receipt",
        "signal",
        "observability",
        "controllability",
        "adapter",
        "plugin",
    ],
    5: [
        "measure",
        "metric",
        "potential",
        "ledger",
        "bundle",
        "logs",
        "reporting",
        "assessment",
        "continuous analysis (CA)",
        "continuous publication (CP)",
    ],
    6: [
        "slot",
        "component",
        "coupling",
        "game profile",
        "permissionless",
        "unquantified",
        "memoryless",
        "full game",
        "deployment",
        "continuous integration (CI)",
        "continuous delivery (CD)",
        "integration",
        "calibration",
        "adjudication",
        "governance surface",
        "verification",
        "validation",
        "binding",
    ],
    7: [
        "envelope",
        "guarantee",
        "reach",
        "harm bound",
        "sensitivity",
        "hazard",
        "disturbance",
        "recovery",
        "pattern",
        "black box",
        "glass box",
        "white box",
        "legitimacy",
    ],
}

# The four entries the chief engineer approved on 30 Dec 2026: word -> (section, everyday, byoo's sense, gap). The CD row
# as amended by his ruling of 1 Jan 2027 at 11:55 (work-packages/MISSION-2-decisions.md).
APPROVED_ROWS = {
    "continuous analysis (CA)": (
        5,
        "(none)",
        "Governance's affordance for keeping the game fit for purpose: watching the game's realised behaviour, its realisation, as play runs, from whatever it keeps (its metrics and envelope, its ledger, its reporting), so that it is kept aligned with governance's goals rather than repaired after it drifts. Where continuous integration and delivery address the game's code, it addresses what the code does in play. Its specifics belong to the rig, not the base",
        "defined",
    ),
    "continuous publication (CP)": (
        5,
        "(none)",
        "Governance's affordance for keeping the game fit for purpose: making what continuous analysis finds in the realisation available to the stakeholders as it comes, as their common operating picture. It supports validation. Its specifics belong to the rig, not the base",
        "defined",
    ),
    "continuous integration (CI)": (
        6,
        "testing and building each change to code as it is made",
        "The same practice, as the custodian's affordance for keeping the game running: each revision of the game's code is tested and built. Not *integration* in byoo's sense, which connects a game to its fieldsite. Its specifics belong to the rig, not the base",
        "same",
    ),
    "continuous delivery (CD)": (
        6,
        "handing each tested change over ready for use",
        "The same practice, as the custodian's affordance for keeping the game running: each adopted version, tested by continuous integration, is handed to the custodian's deployment. Putting it into use is the custodian's, who may automate it, so that an adopted version goes into use once merged. Its specifics belong to the rig, not the base",
        "same",
    ),
}

# The first columns of sections 8 and 9: the approved glossary's, and the two rows section 9 gains.
SECTION_8 = [
    "cause, effect",
    "policy, for the rules or for governance's decisions",
    "ontology",
    "protocol",
    "control (on its own)",
    "institution",
    "operator",
    "socket, port",
    "measurement, for a sensor's output",
    "game form",
    "skill, skill file (except as the way a play is implemented)",
    "model (on its own)",
    "system (on its own)",
    "cooperative",
    "optimise, maximise",
    "win, score, gamify",
    "autonomous",
    "simulation mode, production mode",
]
SECTION_9 = [
    "`step`",
    "`land`",
    "`observe`",
    "answer, for a move's result",
    "`Outcome`, for a move's result",
    "domain ontology",
    "process ontology",
    "tracking",
    "event log",
    "oracle, for a metric's loss functions",
    "queries, for an oracle's inputs",
    "class, `ClassDecl`",
    "instance",
    "pairing",
    "`logging`, for the ledger slot",
    "loss, loss vector",
    "tolerance",
    "processor",
    "proposal",
    "permit",
    "finding",
    "plant",
    "seat",
    "knob",
    "surface, for the MCP and command-line adapter",
    "tier (for a guard's strength), waiver",
    "envelope, for a ledger event's wrapper; `Envelope`",
    "`Measurement`",
    "`fitting`",
]
ADDED_9 = ["`Measurement`", "`fitting`"]

# Words with no entry: put to the chief engineer as open items, and written nowhere as an entry.
NO_ENTRY = [
    "fault",
    "certainty",
    "mcp",
    "analysis",
    "mode",
    "emulated",
    "questions",
    "case_state",
]


@dataclass(frozen=True)
class Changed:
    """A row that changes: where it is, the cell, the phrase it must no longer hold, and the one it must."""

    section: int
    key: str  # the row's first cell, without emphasis or backticks, lower-case
    cell: int  # 2 is byoo's sense in sections 1 to 7; 1 is the right cell of section 9
    old: str
    new: str
    whole: bool = False  # the old phrase is the whole cell, since the new cell holds the old word


CHANGED = [
    Changed(
        4, "outcome", 2, "measurement pulls them back", "assessment pulls them back into the game"
    ),
    Changed(5, "ledger", 2, "trajectory of play", "The record of the realisation"),
    Changed(6, "memoryless", 2, "record of its trajectory", "a record of its realisation"),
    Changed(
        6,
        "deployment",
        2,
        "A game version running",
        "A rig running on the custodian's facilities, connected to its fieldsite",
    ),
    Changed(
        9,
        "instance",
        1,
        "deployment",
        "rig; a deployment where it runs on the facilities at its fieldsite",
        whole=True,
    ),
    Changed(3, "playbook", 2, "a markdown file", "collection of plays"),
    Changed(9, "step", 1, "resolving a move", "a resolution; resolving a move", whole=True),
]


def section_number(line: str) -> int | None:
    """The number of a section's heading line, START for *Start here*; None for any other line."""
    if line.rstrip() == START_HEADING:
        return START
    heading = re.match(r"## (\d+)\. ", line)
    return int(heading.group(1)) if heading else None


def label(number: int) -> str:
    """A section's name in a problem."""
    return "Start here" if number == START else f"section {number}"


def sections(text: str) -> dict[int, list[list[str]]]:
    """The data rows of the tables of Start here (START) and of each numbered section, as lists of cells.

    A heading that comes twice adds its rows to the first, so an entry it repeats is found doubled.
    """
    found: dict[int, list[list[str]]] = {}
    number: int | None = None
    for line in text.splitlines():
        heading = section_number(line)
        if heading is not None:
            number = heading
            found.setdefault(number, [])
        elif number is not None and line.startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells[0] in ("Word", "Code today") or set(line) <= set("|- "):
                continue
            found[number].append(cells)
    return found


def plain(cell: str) -> str:
    """A first cell without emphasis marks, for the entry's name (backticks stay: they mark a code name)."""
    return cell.strip("*")


def gap_word(cell: str) -> str:
    """The gap word of a gap cell: its first word (an entry may add a remark after it, as *player* does)."""
    found = re.match(r"\w+", cell)
    return found.group(0) if found else ""


def entry_names(text: str) -> dict[int, list[str]]:
    rows = sections(text)
    return {n: [plain(cells[0]) for cells in rows.get(n, [])] for n in range(START, 8)}


def check_snapshot(text: str, snapshot: dict[int, list[str]]) -> list[str]:
    """A missing, extra or misplaced entry name, by section."""
    problems: list[str] = []
    have = entry_names(text)
    for number, want in snapshot.items():
        got = have.get(number, [])
        for name in sorted((Counter(want) - Counter(got)).elements()):
            problems.append(f"{label(number)}: missing entry {name!r}")
        for name in sorted((Counter(got) - Counter(want)).elements()):
            problems.append(f"{label(number)}: extra or misplaced entry {name!r}")
    return problems


def check_entry_form(text: str, gaps: set[str]) -> list[str]:
    """Each entry of Start here and sections 1 to 7 has four cells, a nonempty one each, and a gap word of the set."""
    problems: list[str] = []
    for number, rows in sections(text).items():
        if number > 7:
            continue
        for cells in rows:
            name = plain(cells[0])
            if len(cells) != 4 or not all(cells):
                problems.append(f"{label(number)}: {name!r} is not four filled cells")
            elif gap_word(cells[3]) not in gaps:
                problems.append(f"{label(number)}: {name!r} has the gap word {cells[3]!r}")
    return problems


def check_new_entries(text: str, new: dict[str, tuple[int, str]]) -> list[str]:
    """The new entries are each once, in their section, with their gap word, and there are no more of them."""
    problems: list[str] = []
    rows = sections(text)
    for name, (number, gap) in new.items():
        hits = [(n, c) for n, rs in rows.items() if n <= 7 for c in rs if plain(c[0]) == name]
        if len(hits) != 1:
            problems.append(f"{name!r} is an entry {len(hits)} times")
            continue
        found, cells = hits[0]
        if found != number:
            problems.append(f"{name!r} is in {label(found)}, not {label(number)}")
        if len(cells) == 4 and gap_word(cells[3]) != gap:
            problems.append(f"{name!r} has the gap {cells[3]!r}, not {gap!r}")
    return problems


def check_changed_rows(text: str, changed: list[Changed]) -> list[str]:
    """Each changed row reads its new phrase and holds no more of its old one."""
    problems: list[str] = []
    rows = sections(text)
    for change in changed:
        keyed = [
            c for c in rows.get(change.section, []) if plain(c[0]).strip("`").lower() == change.key
        ]
        if len(keyed) != 1:
            problems.append(f"section {change.section}: {change.key!r} is {len(keyed)} rows")
            continue
        cells = keyed[0]
        cell = cells[change.cell] if len(cells) > change.cell else ""
        if (cell == change.old) if change.whole else (change.old in cell):
            problems.append(f"{change.key!r} still holds {change.old!r}")
        if change.new not in cell:
            problems.append(f"{change.key!r} does not hold {change.new!r}")
    return problems


def check_first_columns(text: str, section_8: list[str], section_9: list[str]) -> list[str]:
    """The first columns of sections 8 and 9 are the base's, with the rows the text adds, and no other change."""
    problems: list[str] = []
    rows = sections(text)
    for number, want in ((8, section_8), (9, section_9)):
        got = [plain(cells[0]) for cells in rows.get(number, [])]
        if got != want:
            for name in sorted(set(want) - set(got)):
                problems.append(f"section {number}: first column lost {name!r}")
            for name in sorted(set(got) - set(want)):
                problems.append(f"section {number}: first column gained {name!r}")
            if not set(want) ^ set(got):
                problems.append(f"section {number}: first column is reordered or repeated")
    return problems


def check_approved_rows(text: str, approved: dict[str, tuple[int, str, str, str]]) -> list[str]:
    """Each approved row is in the glossary once, in its section, with its four cells exactly as approved."""
    problems: list[str] = []
    rows = sections(text)
    for name, (number, *cells) in approved.items():
        hits = [(n, c) for n, rs in rows.items() if n <= 7 for c in rs if plain(c[0]) == name]
        if len(hits) != 1:
            problems.append(f"{name!r} is an entry {len(hits)} times")
            continue
        found, got = hits[0]
        if found != number:
            problems.append(f"{name!r} is in section {found}, not {number}")
        if got[1:] != cells:
            problems.append(f"{name!r} departs from the approved text")
    return problems


def check_no_entry(text: str, words: list[str]) -> list[str]:
    """No entry of sections 1 to 7 is one of the words that have none."""
    named = {n.lower() for names in entry_names(text).values() for n in names}
    problems: list[str] = []
    for word in words:
        if word.lower() in named:
            problems.append(f"{word!r} has an entry")
    return problems


def check_holds(text: str, holds: list[tuple[int, str, tuple[str, ...]]]) -> list[str]:
    """Each entry named holds each phrase in its byoo's-sense cell."""
    problems: list[str] = []
    rows = sections(text)
    for number, key, phrases in holds:
        keyed = [c for c in rows.get(number, []) if plain(c[0]).lower() == key]
        if len(keyed) != 1 or len(keyed[0]) < 3:
            problems.append(f"{label(number)}: {key!r} is {len(keyed)} rows")
            continue
        problems += [f"{key!r} does not say {p!r}" for p in phrases if p not in keyed[0][2]]
    return problems


SKILL = re.compile(r"\bskills?\b", re.IGNORECASE)
SKILL_FILE = re.compile(r"\bskill files?\b", re.IGNORECASE)
IMPLEMENTS = re.compile(
    r"\b(?:a|each|every) plays? (?:is|are|may be) implemented as (?:a )?skill files?\b"
    r"|\bskill files? (?:is|are|can be|may be) how a play is implemented\b",
    re.IGNORECASE,
)


def check_skill_words(text: str) -> list[str]:
    """Outside section 8, *skill* is flagged, and so is each *skill file* that is not inside a phrase saying it is how a play is implemented."""
    body = re.sub(r"## 8\. Words to avoid.*?(?=\n## |\Z)", "", text, flags=re.DOTALL)
    problems: list[str] = []
    for sentence in re.split(r"(?<=[.|])\s+|\n", body):
        rest = IMPLEMENTS.sub(" ", sentence)  # each allowed phrase covers its own skill file only
        for hit in SKILL.finditer(rest):
            if SKILL_FILE.match(rest, hit.start()):
                problems.append(f"skill file, not as a play's implementation: {sentence.strip()!r}")
            else:
                problems.append(f"skill: {sentence.strip()!r}")
    return problems


# The header's record of the tiers, and its line for base and guard, whose date is filled when he rules.
TIERS_RECORD = (
    "Start here",
    "the ACE's call",
    "work-packages/MISSION-3-decisions.md",
    "15:11",
    "15:30",
)
BASE_GUARD_LINE = re.compile(
    r"[Tt]he entries \*base\* and \*guard\*: his ruling of "
    r"(?:<date, filled at merge>|\d{1,2} [A-Z][a-z]{2} \d{4}(?:,? at \d{2}:\d{2})?)"
)


def check_header(text: str) -> list[str]:
    """The header, before the first section, records the tiers as the ACE's call and the line for base and guard."""
    head = text.split("\n## ", 1)[0]
    problems = [f"the header does not say {p!r}" for p in TIERS_RECORD if p not in head]
    if not BASE_GUARD_LINE.search(head):
        problems.append("the header has no line for *base* and *guard* with his ruling's date")
    return problems


def slug(heading: str) -> str:
    """A heading's anchor, as the documentation site makes it."""
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", heading.lower()).strip())


GUIDE_ITEM = re.compile(
    r"^- (?:\[\*\*(?P<linked>[^*]+)\*\*\]\(\.\./vocabulary/glossary\.md#(?P<anchor>[^)]+)\)"
    r"|\*\*(?P<bare>[^*]+)\*\*)"
)


def guide_words(guide: str) -> list[tuple[str, str | None]]:
    """The words of the page's list of the words it uses, each with its link's anchor, or None when it has none."""
    body = guide.split("## The words you need", 1)[-1].split("\n## ", 1)[0]
    found = [GUIDE_ITEM.match(line) for line in body.splitlines()]
    return [(m["linked"] or m["bare"], m["anchor"]) for m in found if m]


def check_guide(guide: str, glossary: str) -> list[str]:
    """Each word the page lists links to the section of the glossary that holds its entry."""
    where = {
        slug(line[3:]): number
        for line in glossary.splitlines()
        if (number := section_number(line)) is not None
    }
    names = entry_names(glossary)
    problems: list[str] = []
    for word, anchor in guide_words(guide):
        if anchor is None:
            problems.append(f"{word!r} has no link to the glossary")
        elif anchor not in where:
            problems.append(f"{word!r} links to {anchor!r}, which is no section")
        elif word not in names.get(where[anchor], []):
            problems.append(f"{word!r} links to {label(where[anchor])}, which does not hold it")
    return problems


def check_all(text: str) -> list[str]:
    return [
        *check_header(text),
        *check_new_entries(text, PLAY_ENTRY),
        *check_new_entries(text, SIGNAL_VERDICT),
        *check_new_entries(text, BASE_GUARD),
        *check_holds(text, HOLDS),
        *check_skill_words(text),
        *check_snapshot(text, SNAPSHOT),
        *check_entry_form(text, GAP_WORDS),
        *check_new_entries(text, NEW_ENTRIES),
        *check_changed_rows(text, CHANGED),
        *check_first_columns(text, SECTION_8, SECTION_9),
        *check_approved_rows(text, APPROVED_ROWS),
        *check_no_entry(text, NO_ENTRY),
    ]


# The real glossary.


def test_the_glossary_holds_the_rulings():
    assert check_all(GLOSSARY.read_text(encoding="utf-8")) == []


def test_the_snapshot_holds_the_seven_new_entries_once_and_no_other_word_twice():
    names = [n for section in SNAPSHOT.values() for n in section]
    assert len(names) == len(set(names))
    assert {n for n in NEW_ENTRIES} <= set(names)
    assert len(NEW_ENTRIES) == 7
    assert SECTION_9[-2:] == ADDED_9


def test_the_four_approved_entries_are_in_the_glossary_as_approved():
    assert check_approved_rows(GLOSSARY.read_text(encoding="utf-8"), APPROVED_ROWS) == []
    assert len(APPROVED_ROWS) == 4


def test_the_contracts_use_skill_file_only_as_a_plays_implementation():
    folder = ROOT / "notes" / "mission-2" / "architecture" / "contracts"
    for path in sorted(folder.glob("*.md")):
        assert check_skill_words(path.read_text(encoding="utf-8")) == [], path.name


def test_the_snapshot_holds_exactly_signal_and_verdict_as_the_entries_of_31_dec():
    assert SIGNAL_VERDICT == {"signal": (4, "narrower"), "verdict": (START, "narrower")}
    for name, (number, _) in SIGNAL_VERDICT.items():
        assert SNAPSHOT[number].count(name) == 1
    assert sum(len(names) for names in SNAPSHOT.values()) == 99


def test_a_missing_signal_or_verdict_entry_is_found():
    for name, (number, _) in SIGNAL_VERDICT.items():
        text = small(drop=(name,))
        assert check_new_entries(text, SIGNAL_VERDICT) == [f"{name!r} is an entry 0 times"]
        assert check_snapshot(text, SNAPSHOT) == [f"{label(number)}: missing entry {name!r}"]


def test_the_snapshot_holds_play_once_in_section_3():
    assert SNAPSHOT[3].count("play") == 1
    assert PLAY_ENTRY == {"play": (3, "narrower")}


def test_the_glossary_header_names_where_the_rulings_are_recorded():
    head = GLOSSARY.read_text(encoding="utf-8").split("## What byoo does", 1)[0]
    assert "work-packages/MISSION-3-decisions.md" in head
    assert "29 Dec" in head
    assert check_header(GLOSSARY.read_text(encoding="utf-8")) == []


def test_start_here_holds_the_words_the_designers_page_lists_with_base_and_guard_and_no_others():
    words = [word for word, _ in guide_words(GUIDE.read_text(encoding="utf-8"))]
    assert sorted(words) == sorted(SNAPSHOT[START])
    assert {"base", "guard"} <= set(words) and len(words) == len(set(words)) == 18


def test_the_designers_page_links_each_word_to_the_section_that_holds_it():
    guide, glossary = GUIDE.read_text(encoding="utf-8"), GLOSSARY.read_text(encoding="utf-8")
    assert check_guide(guide, glossary) == []
    assert {anchor for _, anchor in guide_words(guide)} == {"start-here"}


# Planted cases: a small glossary, and each fault.


def small(
    *,
    drop: tuple[str, ...] = (),
    extra: tuple[tuple[int, str], ...] = (),
    gap: dict[str, str] | None = None,
    text: dict[str, str] | None = None,
    s8: list[str] | None = None,
    s9: list[str] | None = None,
) -> str:
    """A glossary of the snapshot's names, each a row of four cells; sections 8 and 9 as given."""
    gap = gap or {}
    text = text or {}
    out = ["# small glossary", ""]
    for number, names in SNAPSHOT.items():
        out += [
            START_HEADING if number == START else f"## {number}. Section {number}",
            "",
            "| Word | Everyday sense | byoo's sense | Gap |",
            "|---|---|---|---|",
        ]
        rows = [(n, number) for n in names if n not in drop]
        rows += [(name, number) for sect, name in extra if sect == number]
        for name, _ in rows:
            if name in APPROVED_ROWS:
                _, everyday, sense, gap_cell = APPROVED_ROWS[name]
                sense = text.get(name, sense)
                out.append(f"| **{name}** | {everyday} | {sense} | {gap.get(name, gap_cell)} |")
                continue
            sense = "x"
            fixed = NEW_ENTRIES.get(name, (0, "narrower"))[1]
            out.append(f"| **{name}** | y | {sense} | {gap.get(name, fixed)} |")
        out.append("")
    out += ["## 8. Words to avoid", "", "| Word | Why | Say instead |", "|---|---|---|"]
    out += [f"| {w} | z | z |" for w in (SECTION_8 if s8 is None else s8)]
    out += ["", "## 9. Code names", "", "| Code today | Glossary word |", "|---|---|"]
    out += [f"| {w} | z |" for w in (SECTION_9 if s9 is None else s9)]
    return "\n".join(out) + "\n"


def good_small() -> str:
    """The small glossary with its header and every changed row at its new phrase."""
    text = small().replace("\n\n", "\n\n" + HEADER.format(date="<date, filled at merge>"), 1)
    for change in CHANGED:
        if change.section <= 7:
            text = re.sub(
                rf"(\| \*\*{re.escape(change.key)}\*\* \| y \| )x",
                lambda m, c=change: m.group(1) + c.new,
                text,
            )
        else:
            text = re.sub(
                rf"(\| `?{re.escape(change.key)}`? \| )z \|",
                lambda m, c=change: m.group(1) + c.new + " |",
                text,
            )
    for number, key, phrases in HOLDS:
        text = re.sub(
            rf"(\| \*\*{re.escape(key)}\*\* \| y \| )([^|]*)",
            lambda m, p=phrases: (
                m.group(1)
                + m.group(2).replace("x", "").strip()
                + " "
                + " ".join(w for w in p if w not in m.group(2))
                + " "
            ),
            text,
        )
    return text


def test_the_small_glossary_passes_every_check():
    assert check_all(good_small()) == []


def test_a_missing_entry_is_found():
    problems = check_snapshot(small(drop=("binding",)), SNAPSHOT)
    assert problems == ["section 6: missing entry 'binding'"]


def test_an_extra_entry_is_found():
    problems = check_snapshot(small(extra=((4, "mode"),)), SNAPSHOT)
    assert problems == ["section 4: extra or misplaced entry 'mode'"]


def test_an_eighth_new_entry_is_found():
    problems = check_snapshot(small(extra=((6, "fitting"),)), SNAPSHOT)
    assert problems == ["section 6: extra or misplaced entry 'fitting'"]


def test_a_misplaced_entry_is_found_in_both_sections():
    text = small(drop=("assessment",), extra=((6, "assessment"),))
    assert check_snapshot(text, SNAPSHOT) == [
        "section 5: missing entry 'assessment'",
        "section 6: extra or misplaced entry 'assessment'",
    ]
    assert check_new_entries(text, NEW_ENTRIES) == ["'assessment' is in section 6, not section 5"]


def test_a_new_entry_of_the_wrong_gap_is_found():
    text = small(gap={"plugin": "same"})
    assert check_new_entries(text, NEW_ENTRIES) == ["'plugin' has the gap 'same', not 'narrower'"]


def test_an_entry_with_a_gap_word_outside_the_set_is_found():
    problems = check_entry_form(small(gap={"slot": "similar"}), GAP_WORDS)
    assert problems == ["section 6: 'slot' has the gap word 'similar'"]


def test_a_remark_after_the_gap_word_is_allowed():
    text = small().replace(
        "| **slot** | y | x | narrower |", "| **slot** | y | x | narrower. Say it once |"
    )
    assert check_entry_form(text, GAP_WORDS) == []


def test_an_entry_without_four_cells_is_found():
    text = small().replace("| **binding** | y | x | narrower |", "| **binding** | y | narrower |")
    assert check_entry_form(text, GAP_WORDS) == ["section 6: 'binding' is not four filled cells"]
    empty = small().replace(
        "| **binding** | y | x | narrower |", "| **binding** | y |  | narrower |"
    )
    assert check_entry_form(empty, GAP_WORDS) == ["section 6: 'binding' is not four filled cells"]


def test_each_changed_row_that_keeps_its_old_phrase_is_found():
    for change in CHANGED:
        text = good_small()
        if change.section <= 7:
            text = text.replace(change.new, change.old, 1)
        else:
            text = text.replace(f"| {change.new} |", f"| {change.old} |", 1)
        problems = check_changed_rows(text, [change])
        assert any("still holds" in p for p in problems), change
        assert any("does not hold" in p for p in problems), change


def test_each_changed_row_that_holds_both_phrases_is_found_for_its_old_one():
    for change in [c for c in CHANGED if not c.whole]:
        text = good_small().replace(change.new, f"{change.new} and {change.old}", 1)
        assert check_changed_rows(text, [change]) == [f"{change.key!r} still holds {change.old!r}"]


def test_a_section_9_row_that_does_not_name_resolution_is_found():
    text = good_small().replace("| a resolution; resolving a move |", "| resolving a move |")
    assert check_changed_rows(text, [c for c in CHANGED if c.key == "step"]) == [
        "'step' still holds 'resolving a move'",
        "'step' does not hold 'a resolution; resolving a move'",
    ]


def test_a_changed_first_column_of_section_9_or_8_is_found():
    lost = small(s9=[w for w in SECTION_9 if w != "plant"])
    assert check_first_columns(lost, SECTION_8, SECTION_9) == [
        "section 9: first column lost 'plant'"
    ]
    gained = small(s8=[*SECTION_8, "assessment"])
    assert check_first_columns(gained, SECTION_8, SECTION_9) == [
        "section 8: first column gained 'assessment'"
    ]
    renamed = small(s9=[w.replace("tolerance", "range") for w in SECTION_9])
    assert check_first_columns(renamed, SECTION_8, SECTION_9) == [
        "section 9: first column lost 'tolerance'",
        "section 9: first column gained 'range'",
    ]


def test_a_tier_row_with_its_first_cell_not_narrowed_is_found():
    text = small(
        s9=[w.replace("tier (for a guard's strength), waiver", "tier, waiver") for w in SECTION_9]
    )
    assert check_first_columns(text, SECTION_8, SECTION_9) == [
        'section 9: first column lost "tier (for a guard\'s strength), waiver"',
        "section 9: first column gained 'tier, waiver'",
    ]


def test_a_section_9_without_the_two_added_rows_is_found():
    text = small(s9=SECTION_9[:-2])
    assert check_first_columns(text, SECTION_8, SECTION_9) == [
        "section 9: first column lost '`Measurement`'",
        "section 9: first column lost '`fitting`'",
    ]


def test_an_entry_for_each_of_the_ten_words_is_found():
    for word in NO_ENTRY:
        text = small(extra=((5, word),))
        assert check_no_entry(text, NO_ENTRY) == [f"{word!r} has an entry"], word
    assert check_no_entry(small(), NO_ENTRY) == []


def test_a_missing_approved_entry_is_found():
    for name in APPROVED_ROWS:
        text = small(drop=(name,))
        number = APPROVED_ROWS[name][0]
        assert check_snapshot(text, SNAPSHOT) == [f"section {number}: missing entry {name!r}"]
        assert check_approved_rows(text, APPROVED_ROWS) == [f"{name!r} is an entry 0 times"]


def test_a_misplaced_approved_entry_is_found():
    for name, (number, *_) in APPROVED_ROWS.items():
        other = 11 - number
        text = small(drop=(name,), extra=((other, name),))
        missing = f"section {number}: missing entry {name!r}"
        extra = f"section {other}: extra or misplaced entry {name!r}"
        assert check_snapshot(text, SNAPSHOT) == sorted([missing, extra])
        assert check_approved_rows(text, APPROVED_ROWS) == [
            f"{name!r} is in section {other}, not {number}"
        ]


def test_an_approved_entry_whose_text_departs_is_found():
    for name in APPROVED_ROWS:
        text = small(text={name: "Something else"})
        assert check_approved_rows(text, APPROVED_ROWS) == [
            f"{name!r} departs from the approved text"
        ]
    gap = small(gap={"continuous delivery (CD)": "narrower"})
    assert check_approved_rows(gap, APPROVED_ROWS) == [
        "'continuous delivery (CD)' departs from the approved text"
    ]


# Planted cases: the words skill and skill file, and the play entry.


def test_skill_file_as_a_plays_implementation_passes():
    assert check_skill_words("A play is implemented as a skill file.") == []
    assert check_skill_words("A skill file can be how a play is implemented, for an agent.") == []


def test_skill_file_in_another_use_is_flagged():
    problems = check_skill_words("A playbook is a skill file.\nThe skill file lists the rules.")
    assert len(problems) == 2
    assert all(p.startswith("skill file, not as") for p in problems)


def test_skill_file_in_a_sentence_that_only_mentions_playing_or_implementing_is_flagged():
    for sentence in (
        "Each skill file is how we play the game, an implementation of our style.",
        "Players play it; the skill file is implemented by the vendor.",
    ):
        assert len(check_skill_words(sentence)) == 1, sentence


def test_a_negated_or_second_skill_file_beside_a_plays_implementation_is_flagged():
    for sentence in (
        "No play is implemented as a skill file here.",
        "A skill file is not how a play is implemented, it is a vendor product.",
        "A play may be implemented as a skill file; every skill file is also how the vendor sells our style.",
        "Each play is implemented as a skill file, and the skill file is a product the vendor licenses.",
    ):
        assert len(check_skill_words(sentence)) == 1, sentence


def test_the_play_entry_and_c_p6_say_whether_it_worked_in_those_words():
    glossary = GLOSSARY.read_text(encoding="utf-8")
    entry = next(c for c in sections(glossary)[3] if plain(c[0]) == "play")
    assert "outcome" not in " ".join(entry).lower()
    parts = (ROOT / "notes/mission-2/architecture/contracts/parts.md").read_text(encoding="utf-8")
    c_p6 = parts.split("## C-P6 ", 1)[1]
    assert "outcome" not in c_p6.lower()
    assert "whether it worked" in c_p6 and "whether a play worked" in c_p6


def test_skill_alone_is_flagged_even_beside_a_plays_implementation():
    assert len(check_skill_words("The agent's skill reads the playbook.")) == 1
    assert len(check_skill_words("A play is implemented as a skill file, a skill.")) == 1


def test_section_8_may_name_the_words():
    text = (
        "## 8. Words to avoid\n\n| skill, skill file | x | y |\n\n## 9. Code names\n\n| a | b |\n"
    )
    assert check_skill_words(text) == []


def test_a_play_entry_without_its_phrases_is_found():
    assert check_holds(small(), HOLDS) == [
        f"{key!r} does not say {p!r}" for _, key, phrases in HOLDS for p in phrases
    ]


def test_a_missing_play_entry_is_found():
    assert check_new_entries(small(drop=("play",)), PLAY_ENTRY) == ["'play' is an entry 0 times"]
    assert check_snapshot(small(drop=("play",)), SNAPSHOT) == ["section 3: missing entry 'play'"]


def test_an_old_section_8_row_is_found():
    text = small(s8=["skill, skill file" if w.startswith("skill") else w for w in SECTION_8])
    assert check_first_columns(text, SECTION_8, SECTION_9) == [
        "section 8: first column lost 'skill, skill file (except as the way a play is implemented)'",
        "section 8: first column gained 'skill, skill file'",
    ]


# Planted cases: Start here, the header and the designer's page.

HEADER = (
    "Rulings of 29 Dec in `work-packages/MISSION-3-decisions.md`. The tiers, Start here first, "
    "are the ACE's call (15:11 and 15:30). The entries *base* and *guard*: his ruling of {date}.\n\n"
)


def test_the_small_glossary_reads_start_here_as_its_first_section():
    rows = sections(small())
    assert min(rows) == START
    assert [plain(c[0]) for c in rows[START]] == SNAPSHOT[START]


def test_a_missing_start_here_heading_loses_its_entries():
    text = small().replace(START_HEADING + "\n", "## Start\n")
    assert check_snapshot(text, SNAPSHOT) == [
        f"Start here: missing entry {name!r}" for name in sorted(SNAPSHOT[START])
    ]


def test_an_entry_missing_from_start_here_is_found():
    for name in ("base", "guard", "rules"):
        assert check_snapshot(small(drop=(name,)), SNAPSHOT) == [
            f"Start here: missing entry {name!r}"
        ]
    assert check_new_entries(small(drop=("guard",)), BASE_GUARD) == ["'guard' is an entry 0 times"]


def test_an_entry_doubled_in_start_here_is_found():
    text = small(extra=((START, "guard"),))
    assert check_snapshot(text, SNAPSHOT) == ["Start here: extra or misplaced entry 'guard'"]
    assert check_new_entries(text, BASE_GUARD) == ["'guard' is an entry 2 times"]
    again = small().replace(
        "## 1. Section 1", f"{START_HEADING}\n\n| **base** | y | x | narrower |\n\n## 1. Section 1"
    )
    assert check_snapshot(again, SNAPSHOT) == ["Start here: extra or misplaced entry 'base'"]


def test_an_entry_copied_rather_than_moved_is_found():
    text = small(extra=((3, "rules"),))
    assert check_snapshot(text, SNAPSHOT) == ["section 3: extra or misplaced entry 'rules'"]
    left = small(drop=("verdict",), extra=((3, "verdict"),))
    assert check_new_entries(left, SIGNAL_VERDICT) == ["'verdict' is in section 3, not Start here"]


def test_the_header_line_for_base_and_guard_passes_with_the_placeholder_or_a_date():
    for date in ("<date, filled at merge>", "2 Jan 2027", "2 Jan 2027 at 09:14"):
        assert check_header(HEADER.format(date=date) + small()) == [], date


def test_a_header_without_the_line_or_its_date_or_the_tiers_is_found():
    line = "the header has no line for *base* and *guard* with his ruling's date"
    assert check_header(HEADER.format(date="soon") + small()) == [line]
    plain_head = HEADER.format(date="2 Jan 2027").replace("the ACE's call", "decided")
    assert check_header(plain_head + small()) == ['the header does not say "the ACE\'s call"']
    assert len(check_header(small())) == len(TIERS_RECORD) + 1


GUIDE_SMALL = (
    "# page\n\n## The words you need\n\n"
    "- [**rules**](../vocabulary/glossary.md#start-here): what a player may do.\n"
    "- [**slot**](../vocabulary/glossary.md#6-section-6): a part with a job.\n"
    "- **guard**: a check an action must pass.\n\n## Next\n\n- **other**: not a word of the list.\n"
)


def test_the_page_words_are_read_with_their_anchors():
    assert guide_words(GUIDE_SMALL) == [
        ("rules", "start-here"),
        ("slot", "6-section-6"),
        ("guard", None),
    ]


def test_a_page_link_to_a_section_that_does_not_hold_the_word_or_no_link_is_found():
    assert check_guide(GUIDE_SMALL, small()) == ["'guard' has no link to the glossary"]
    moved = GUIDE_SMALL.replace("#start-here", "#3-section-3")
    assert check_guide(moved, small()) == [
        "'rules' links to section 3, which does not hold it",
        "'guard' has no link to the glossary",
    ]
    gone = GUIDE_SMALL.replace("#start-here", "#3-playing")
    assert check_guide(gone, small())[0] == "'rules' links to '3-playing', which is no section"
