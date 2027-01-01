"""The approved glossary holds the chief engineer's rulings of 29 Dec to 1 Jan, and keeps holding them.

The checks are functions of a glossary text and of data written here from the rulings (never read from the
glossary or from the code that edits it). The real tests run them on this checkout's glossary. The planted tests
run them on a small glossary built here and show that each fault fails: a missing, extra or misplaced entry, an
eighth new entry, an entry without its four cells or with a gap word outside the glossary's set, a changed row
that still holds its old phrase, section 9's `step` row not naming resolution, a first column of section 8 or 9
that changed, and an entry for one of the ten words that have none.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GLOSSARY = ROOT / "docs" / "vocabulary" / "glossary.md"

GAP_WORDS = {"same", "narrower", "broader", "defined"}

# The seven new entries: word -> (section, gap), from the rulings of 29 Dec.
NEW_ENTRIES = {
    "binding": (6, "narrower"),
    "rig": (6, "narrower"),
    "adapter": (4, "narrower"),
    "plugin": (4, "narrower"),
    "resolution": (3, "defined"),
    "realisation": (3, "narrower"),
    "assessment": (5, "narrower"),
}

# The entry of 30 Dec 2026, 14:40 (his glossary ruling): the one new name, *play* the noun, apart from play the verb.
PLAY_ENTRY = {"play": (3, "narrower")}

# The two entries of his mapping of 31 Dec 2026, 08:28 (6.14): *signal* between the game and the world, *verdict* in playing.
SIGNAL_VERDICT = {"signal": (4, "narrower"), "verdict": (3, "narrower")}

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
    (3, "verdict", ("guard", "role check", "state check", "cannot be determined", "not verified")),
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
# the two of 31 Dec (signal, verdict), and organisation (1 Jan).
SNAPSHOT = {
    1: [
        "participant",
        "organisation",
        "governance",
        "game designer",
        "custodian",
        "player",
        "identity",
        "agent",
        "principal",
        "assistant",
        "stakeholder",
    ],
    2: [
        "game",
        "world model",
        "state of play",
        "laws of motion",
        "fieldsite",
        "world",
        "goals",
        "facilities",
    ],
    3: [
        "situation",
        "action",
        "move",
        "result",
        "case",
        "stage",
        "rules",
        "role",
        "verdict",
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
        "bare game",
        "full game",
        "deployment",
        "continuous integration (CI)",
        "continuous delivery (CD)",
        "integration",
        "calibration",
        "rules of change",
        "adjudication",
        "governance surface",
        "revision",
        "verification",
        "validation",
        "binding",
        "rig",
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
        "The same practice, as the custodian's affordance for keeping the game running: each adopted version, tested by continuous integration, is handed to the custodian's deployment. Putting it into use is the custodian's, and can be automatic: with delivery in place, an adopted change goes into use when it is merged. Its specifics belong to the rig, not the base",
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


def sections(text: str) -> dict[int, list[list[str]]]:
    """The data rows of each numbered section's tables, as lists of cells."""
    found: dict[int, list[list[str]]] = {}
    number = 0
    for line in text.splitlines():
        heading = re.match(r"## (\d+)\. ", line)
        if heading:
            number = int(heading.group(1))
            found[number] = []
        elif number and line.startswith("|"):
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
    return {n: [plain(cells[0]) for cells in rows.get(n, [])] for n in range(1, 8)}


def check_snapshot(text: str, snapshot: dict[int, list[str]]) -> list[str]:
    """A missing, extra or misplaced entry name, by section."""
    problems: list[str] = []
    have = entry_names(text)
    for number, want in snapshot.items():
        got = have.get(number, [])
        for name in sorted((Counter(want) - Counter(got)).elements()):
            problems.append(f"section {number}: missing entry {name!r}")
        for name in sorted((Counter(got) - Counter(want)).elements()):
            problems.append(f"section {number}: extra or misplaced entry {name!r}")
    return problems


def check_entry_form(text: str, gaps: set[str]) -> list[str]:
    """Each entry of sections 1 to 7 has four cells, a nonempty one each, and a gap word of the set."""
    problems: list[str] = []
    for number, rows in sections(text).items():
        if number > 7:
            continue
        for cells in rows:
            name = plain(cells[0])
            if len(cells) != 4 or not all(cells):
                problems.append(f"section {number}: {name!r} is not four filled cells")
            elif gap_word(cells[3]) not in gaps:
                problems.append(f"section {number}: {name!r} has the gap word {cells[3]!r}")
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
            problems.append(f"{name!r} is in section {found}, not {number}")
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
            problems.append(f"section {number}: {key!r} is {len(keyed)} rows")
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


def check_all(text: str) -> list[str]:
    return [
        *check_new_entries(text, PLAY_ENTRY),
        *check_new_entries(text, SIGNAL_VERDICT),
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
    assert SIGNAL_VERDICT == {"signal": (4, "narrower"), "verdict": (3, "narrower")}
    for name, (number, _) in SIGNAL_VERDICT.items():
        assert SNAPSHOT[number].count(name) == 1
    assert sum(len(names) for names in SNAPSHOT.values()) == 97


def test_a_missing_signal_or_verdict_entry_is_found():
    for name, (number, _) in SIGNAL_VERDICT.items():
        text = small(drop=(name,))
        assert check_new_entries(text, SIGNAL_VERDICT) == [f"{name!r} is an entry 0 times"]
        assert check_snapshot(text, SNAPSHOT) == [f"section {number}: missing entry {name!r}"]


def test_the_snapshot_holds_play_once_in_section_3():
    assert SNAPSHOT[3].count("play") == 1
    assert PLAY_ENTRY == {"play": (3, "narrower")}


def test_the_glossary_header_names_where_the_rulings_are_recorded():
    head = GLOSSARY.read_text(encoding="utf-8").split("## What byoo does", 1)[0]
    assert "work-packages/MISSION-3-decisions.md" in head
    assert "29 Dec" in head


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
            f"## {number}. Section {number}",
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
    """The small glossary with every changed row at its new phrase."""
    text = small()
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
    problems = check_snapshot(small(drop=("rig",)), SNAPSHOT)
    assert problems == ["section 6: missing entry 'rig'"]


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
    assert check_new_entries(text, NEW_ENTRIES) == ["'assessment' is in section 6, not 5"]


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
    text = small().replace("| **rig** | y | x | narrower |", "| **rig** | y | narrower |")
    assert check_entry_form(text, GAP_WORDS) == ["section 6: 'rig' is not four filled cells"]
    empty = small().replace("| **rig** | y | x | narrower |", "| **rig** | y |  | narrower |")
    assert check_entry_form(empty, GAP_WORDS) == ["section 6: 'rig' is not four filled cells"]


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
