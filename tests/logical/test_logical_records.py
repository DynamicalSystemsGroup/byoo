"""R-5 and R-6 on the records (WP14d-U20): LR-17, LR-18 and LR-19, and the clauses of LR-10, LR-14 and LR-15.

``boundaries.md`` states, for each boundary, what may never cross it (sections 2 to 5) and settles or lists every
row of the functional specification's logical hand-off (section 7). These tests read the record: every
"never crosses" statement is mapped to the test that encodes it, to a test written here, or to an inspection with
its reason; every row of spec 7.3 has exactly one disposition; and each envelope names the versions in force it
was given.
"""

from __future__ import annotations

import ast
import dataclasses
import re

from functional import byoo
from functional.base import Act, HeldState
from functional.evaluate import Evaluator
from functional.examples import letters as fl
from functional.examples import minimal as fm
from logical import board, components, oracles, resolution
from logical import requirements as rq
from logical.components import BASE
from logical.examples import letters as ll
from logical.examples import minimal as lm
from support.record import record

RESOLUTION = resolution.RESOLUTION
LOGICAL = rq.LOGICAL
SPEC = rq.ROOT / "notes" / "mission-2" / "functional" / "spec.md"
BOUNDARIES = LOGICAL / "boundaries.md"
CORE = "tests/logical/test_logical_core.py::"
INVARIANTS = "tests/logical/test_logical_fa1_invariants.py::"
EXPECTED = "tests/logical/test_logical_fa1_expected_metric.py::"
HERE = "tests/logical/test_logical_records.py::"
INSPECTED = "by inspection:"

# --- The record's text ----------------------------------------------------------------------------------


def text() -> str:
    return BOUNDARIES.read_text(encoding="utf-8")


def sections() -> dict[str, str]:
    """The record's numbered sections, by their number."""
    parts = re.split(r"^## (\d+)\. ", text(), flags=re.MULTILINE)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


BOUNDARY_OF = {"2": "players", "3": "world", "4": "command", "5": "custodian"}
PREFIX = {"players": "O", "world": "WB", "command": "C", "custodian": "K"}
COUNTS = {"O": 7, "WB": 6, "C": 6, "K": 6}


def statements() -> dict[str, tuple[str, str]]:
    """Each never-crosses statement: id to (boundary, text), read from the record's four sections."""
    out = {}
    for number, body in sections().items():
        if number not in BOUNDARY_OF:
            continue
        never = body.split("**What may never cross.**", 1)[1]
        for line in never.splitlines():
            if m := re.match(r"^- ([A-Z]+-\d+)\. (.+)$", line):
                out[m[1]] = (BOUNDARY_OF[number], m[2])
    return out


# --- LR-19: each never-crosses statement is tested, or inspected with its reason -------------------------

# Each statement of boundaries.md sections 2 to 5 maps to the nodes that encode it, or to an inspection.
NEVER: dict[str, list[str]] = {
    "O-1": [
        CORE
        + "test_o1_k3_only_request_and_identify_have_a_credential_port_and_nothing_carries_one_out"
    ],
    "O-2": [CORE + "test_o2_the_role_check_reads_no_actor"],
    "O-3": [CORE + "test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify"],
    "O-4": [INVARIANTS + "test_logical_fa1_cl5_carries_the_listing_of_the_actor_processed"],
    "O-5": [
        CORE
        + "test_o5_reply_processed_is_fed_by_metric_evaluation_alone_and_decide_takes_no_processed"
    ],
    "O-6": [
        CORE
        + "test_o6_w4_k4_no_prediction_reaches_decide_actuate_or_advance_or_the_world_as_an_assessment",
        CORE
        + "test_w5_only_advance_outputs_the_held_state_and_observation_last_feeds_only_a_check",
    ],
    "O-7": [
        CORE
        + "test_c2_k1_k2_o7_the_ledger_pipeline_feeds_nothing_and_no_control_action_feeds_a_check",
        HERE
        + "test_o7_the_raw_log_the_players_see_is_the_resolutions_own_entries_and_nothing_takes_entries_in",
    ],
    "WB-1": [CORE + "test_w1_only_observation_and_actuate_have_a_world_port"],
    "WB-2": [CORE + "test_w2_the_disturbance_enters_actuate_alone"],
    "WB-3": [CORE + "test_w3_actuate_is_reached_by_a_decision_from_decide_alone"],
    "WB-4": [
        CORE
        + "test_o6_w4_k4_no_prediction_reaches_decide_actuate_or_advance_or_the_world_as_an_assessment"
    ],
    "WB-5": [
        CORE + "test_w5_only_advance_outputs_the_held_state_and_observation_last_feeds_only_a_check"
    ],
    "WB-6": [
        CORE + "test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify",
        HERE
        + "test_nothing_from_request_reaches_actuate_or_observation_and_identify_reaches_observation_by_its_verdict_alone",
    ],
    "C-1": [
        CORE + "test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify",
        HERE
        + "test_c1_c6_nothing_in_the_resolution_is_a_command_port_and_no_mandate_enters_a_resolution",
    ],
    "C-2": [
        CORE
        + "test_c2_k1_k2_o7_the_ledger_pipeline_feeds_nothing_and_no_control_action_feeds_a_check"
    ],
    "C-3": [
        HERE
        + "test_c1_c6_nothing_in_the_resolution_is_a_command_port_and_no_mandate_enters_a_resolution"
    ],
    "C-4": [
        CORE
        + "test_o1_k3_only_request_and_identify_have_a_credential_port_and_nothing_carries_one_out",
        HERE
        + "test_o7_the_raw_log_the_players_see_is_the_resolutions_own_entries_and_nothing_takes_entries_in",
    ],
    "C-5": [
        HERE
        + "test_c5_the_only_source_of_an_actor_is_identify_so_command_is_no_actor_but_by_a_role"
    ],
    "C-6": [
        (
            "by inspection: a version is the custodian's (K-5); the resolution holds no declaration to replace, "
            "and the test of the physical level is the custodian's refusal of an undeclared version"
        )
    ],
    "K-1": [CORE + "test_k1_decide_is_fed_by_the_checks_and_the_metrics_alone"],
    "K-2": [
        CORE
        + "test_c2_k1_k2_o7_the_ledger_pipeline_feeds_nothing_and_no_control_action_feeds_a_check"
    ],
    "K-3": [
        CORE
        + "test_o1_k3_only_request_and_identify_have_a_credential_port_and_nothing_carries_one_out",
        HERE + "test_k3_k5_k6_the_logical_modules_hold_no_store_of_credentials_or_rules_versions",
    ],
    "K-4": [
        CORE
        + "test_o6_w4_k4_no_prediction_reaches_decide_actuate_or_advance_or_the_world_as_an_assessment",
        EXPECTED
        + "test_logical_fa1_a_long_running_oracle_holds_its_job_and_a_later_execute_asks_it",
    ],
    "K-5": [
        HERE + "test_k3_k5_k6_the_logical_modules_hold_no_store_of_credentials_or_rules_versions",
        (
            "by inspection: refusing an undeclared rules version is the custodian's (physical level, "
            "boundaries.md section 7)"
        ),
    ],
    "K-6": [
        (
            "by inspection: a game declaration is refused at assembly only by the model's own checks of type, wire, tier, "
            "cycle and null filling (spec 4.7); the logical level adds no refusal of a game declaration for being a bad game"
        )
    ],
}


def test_every_never_crosses_statement_of_the_record_is_mapped_to_a_test_or_an_inspection():
    found = statements()
    assert {p: sum(k.startswith(p + "-") for k in found) for p in PREFIX.values()} == COUNTS
    assert set(found) == set(NEVER), set(found) ^ set(NEVER)
    nodes = rq.test_nodes()
    for sid, items in NEVER.items():
        assert items, sid
        for item in items:
            if item.startswith(INSPECTED):
                assert len(item.split(":", 1)[1].split()) >= 8, (
                    sid,
                    "an inspection gives its reason",
                )
            else:
                assert item in nodes, (sid, item)


def test_each_never_crosses_statement_names_its_boundary_and_a_structural_fact():
    """Each statement sits in its boundary's section, under that boundary's prefix, and says what never crosses."""
    found = statements()
    for sid, (boundary, body) in found.items():
        assert sid.split("-")[0] == PREFIX[boundary], (sid, boundary)
        assert re.search(r"\b(?:no|never|only|nothing)\b", body, flags=re.IGNORECASE), sid
    structural = {
        sid for sid, items in NEVER.items() if any(not i.startswith(INSPECTED) for i in items)
    }
    assert set(found) - structural == {
        "C-6",
        "K-6",
    }  # the two that rest on inspection alone, with their reason


def resolution_types() -> set[type]:
    return {p.type for b in RESOLUTION.blocks for p in (*b.inputs, *b.outputs)}


def into(name):
    return [w for w in RESOLUTION.wires if w.target.name == name]


def out_of(name):
    return [w for w in (*RESOLUTION.wires, *RESOLUTION.cross) if w.source.name == name]


def test_nothing_from_request_reaches_actuate_or_observation_and_identify_reaches_observation_by_its_verdict_alone():
    """LR-10: request joins neither; identify joins observation only by the verdict, which orders and carries no value."""
    assert not [w for w in out_of("request") if w.target.name in {"actuate", "observation"}]
    assert not [w for w in out_of("identify") if w.target.name == "actuate"]
    (verdict,) = [w for w in out_of("identify") if w.target.name == "observation"]
    assert (verdict.source_port, verdict.target_port) == ("verdict", "after")
    assert issubclass(verdict.source_type, byoo.Verdict)
    assert not issubclass(verdict.source_type, (byoo.Actor, byoo.Credential))
    observation = next(b for b in RESOLUTION.blocks if b.name == "observation")
    assert {
        p.name for p in observation.inputs if issubclass(p.type, (byoo.Actor, byoo.Credential))
    } == set()


def test_c1_c6_nothing_in_the_resolution_is_a_command_port_and_no_mandate_enters_a_resolution():
    """LR-14: no block, port, store or type of the board names command; the resolution's only entries are request and the
    disturbance input, so no declaration is applied inside a resolution (C-3) and no view or mandate has a wire (C-1)."""
    names = [b.name for b in RESOLUTION.blocks]
    names += [f"{b.name}.{p.name}" for b in RESOLUTION.blocks for p in (*b.inputs, *b.outputs)]
    names += [i["item"] for i in board.ITEMS] + [t.__name__ for t in resolution_types()]
    assert [n for n in names if "command" in n.lower()] == []
    assert {i["boundary"] for i in board.ITEMS} == set(board.BOUNDARIES) - {"command"}
    assert {b.name for b in RESOLUTION.blocks if not b.inputs} == {
        "request",
        "disturbance input",
        "receipt input",
    }
    assert not [
        w
        for w in (*RESOLUTION.wires, *RESOLUTION.cross)
        if w.target.name in {"request", "disturbance input", "receipt input"}
    ]
    # a view of command (the log's entries, the positions, the series) has no port that takes it into the resolution
    assert not [b.name for b in RESOLUTION.blocks if any(p.type is byoo.Entries for p in b.inputs)]


def test_c5_the_only_source_of_an_actor_is_identify_so_command_is_no_actor_but_by_a_role():
    assert {
        b.name for b in RESOLUTION.blocks if any(issubclass(p.type, byoo.Actor) for p in b.outputs)
    } == {"identify"}
    assert {w.source.name for w in RESOLUTION.wires if issubclass(w.source_type, byoo.Actor)} == {
        "identify"
    }
    # the request enters through identify and the intake, and the role check reads roles, never the actor (O-2)
    assert {w.target.name for w in out_of("request")} == {"identify", "intake"}


def test_o7_the_raw_log_the_players_see_is_the_resolutions_own_entries_and_nothing_takes_entries_in():
    """O-7: the ledger pipeline's only output is the resolution's own entries; no block takes Entries, Events or
    Payloads from a store, and reply's result carries none of them."""
    block = next(b for b in RESOLUTION.blocks if b.name == "ledger pipeline")
    assert [(p.name, p.type) for p in block.outputs] == [("entries", byoo.Entries)]
    assert not out_of("ledger pipeline")
    reply = next(b for b in RESOLUTION.blocks if b.name == "reply")
    assert not [p for p in reply.inputs if p.type in (byoo.Entries, byoo.Events, byoo.Payloads)]
    result = {f.name for f in dataclasses.fields(components.Replied)}
    assert not result & {"entries", "events", "payloads", "log", "store"}


def test_k3_k5_k6_the_logical_modules_hold_no_store_of_credentials_or_rules_versions():
    """The logical specification keeps no credential and no table of rules versions: the custodian's."""
    held = []
    for path in sorted((rq.ROOT / "spec" / "logical").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            stored = []
            if isinstance(node, ast.Assign):
                stored = node.targets
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
                stored = [node.target]
            elif isinstance(node, ast.ClassDef):
                held.append((path.name, node.name))
            for target in stored:
                for sub in ast.walk(target):
                    ident = getattr(sub, "id", None) or getattr(sub, "attr", None)
                    if ident:
                        held.append((path.name, ident))
    bad = [
        (f, n)
        for f, n in held
        if re.search(r"version|credential|token_store|registry", n, flags=re.IGNORECASE)
    ]
    assert bad == []


# --- LR-18: every row of spec 7.3 has exactly one disposition -----------------------------------------------


def spec_rows() -> list[str]:
    """The first cell of each row of the table of spec 7.3."""
    body = SPEC.read_text(encoding="utf-8").split("### 7.3 The logical architecture", 1)[1]
    table = [ln for ln in body.splitlines() if ln.startswith("|")][2:]
    rows = []
    for ln in table:
        if not ln.startswith("| "):
            break
        rows.append(ln.strip("|").split("|")[0].strip())
    return rows


def dispositions() -> list[tuple[int, str, str]]:
    """Each row of boundaries.md section 7's table: its number, the quoted brief and its disposition."""
    body = sections()["7"]
    out = []
    for line in body.splitlines():
        if m := re.match(r"^\| (\d+) \| \"(.+?)\" \| (.+) \|$", line):
            out.append((int(m[1]), m[2], m[3]))
    return out


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def test_every_hand_off_row_has_one_disposition_settled_or_physical_with_a_reason():
    rows, found = spec_rows(), dispositions()
    assert len(rows) == 14
    assert [n for n, _, _ in found] == list(range(1, 15))
    for n, (row, (_, brief, how)) in enumerate(zip(rows, found, strict=True), start=1):
        assert norm(brief)[:30] == norm(row)[:30], n  # the same row, in the same order
        starts = re.findall(r"^(settled here|physical level)", how)
        assert len(starts) == 1, (n, how)  # one disposition, named first
        assert len(re.sub(r"\*.*?\*", "", how).split()) >= 8, (n, "a reason or a default")
    kinds = [re.match(r"settled here|physical level", d).group() for _, _, d in found]
    settled, physical = kinds.count("settled here"), kinds.count("physical level")
    assert settled + physical == 14
    count = re.search(r"Count: fourteen rows .*", sections()["7"]).group()
    words = {"twelve": 12, "two": 2, "eleven": 11, "three": 3}
    claimed = {w: n for w, n in words.items() if w in count}
    assert settled in claimed.values() and physical in claimed.values(), count


def test_the_physical_rows_are_the_link_of_an_entry_and_the_schema_version_and_none_is_left_open():
    found = {n: how for n, _, how in dispositions()}
    assert found[4].startswith("physical level") and "no link field is kept" in found[4]
    assert found[5].startswith("physical level") and "declared, not exercised" in found[5]
    assert found[3].startswith("settled here") and "whole listing" in found[3]
    assert "open" not in " ".join(found.values()).lower().replace("opened", "")
    assert "none left open" in sections()["7"]


def test_the_logical_data_model_of_listing_rows_and_processed_answers_names_the_code_s_fields():
    """Row 9: the fields of a listing's rows and a processed result's answers are settled; the encoding is not."""
    body = sections()["7"]
    for cls in (components.Row, components.Rows, oracles.Answer, oracles.ProcessedResult):
        fields = [f.name for f in dataclasses.fields(cls)]
        line = next(ln for ln in body.splitlines() if ln.startswith(f"| `{cls.__name__}` |"))
        cell = line.strip("|").split("|")[-1]
        assert re.findall(r"`(\w+)`", cell) == fields, cls.__name__


# --- LR-17: each envelope names the versions in force it was given ------------------------------------------


def ask(who, action, case, params=None):
    from functional.base import Shock

    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": ()},
    }


X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}


def resolutions_of(ev, moves):
    """Every resolution's values over the moves."""
    x, out = X0, []
    for move in moves:
        x, v = ev.resolve(x, ask(*move))
        out.append(v)
    return out


MINIMAL = [
    ("ana", "write", "c1", {"text": "A first draft"}),
    ("ana", "write", "c1", {"text": "A first draft", "submit": True}),
    ("ben", "decide", "c1", {"verdict": "accept", "note": "Fine"}),
]
FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}
LETTERS = [
    ("rae", "open", "c1", {"request": "A letter for a grant"}),
    ("rae", "submit", "c1"),
    ("dov", "write", "c1", {"draft": FULL}),
]


def test_each_envelope_names_the_versions_in_force_it_was_given_the_games_version_map_minimal():
    desk = fm.Desk(lm.review())
    entries = record(desk, resolutions_of(Evaluator(lm.board(desk), **BASE), MINIMAL))
    assert entries
    assert {z.env.versions["document review"] for z in entries} == {fm.VERSION}
    assert all(z.env.versions == {"document review": fm.VERSION} for z in entries)
    assert fm.VERSION == "1"


def test_each_envelope_names_the_versions_in_force_it_was_given_the_games_version_map_letters():
    office = fl.Office()
    runs = resolutions_of(Evaluator(ll.board(office, ll.letters()), **BASE), LETTERS)
    entries = [z for v in runs for z in v["ledger pipeline.entries"]]
    assert entries
    assert all(z.env.versions == {} for z in entries)  # letters declares no version map


def test_the_envelope_carries_what_it_is_given_and_not_a_version_of_its_own():
    from functional import base as ex

    e = ex.Event("actuation", "c1", 0, None, None, {}, False)
    assert ex.entry(e, versions={"p": "2"}).env.versions == {"p": "2"}
    assert ex.entry(e).env.versions == {}


# --- The records' own consistency (WP14d-U30) -----------------------------------------------------------

FA1_MD = LOGICAL / "FA-1.md"
BOARD_MD = LOGICAL / "board.md"
README_MD = LOGICAL / "README.md"
MARK = re.compile(r"\((?:resolved|ruled|open)\b")


def flagged_items(path, heading_pattern):
    """The bullets of a record's Flagged section: id to the bold title of the bullet."""
    body = re.split(heading_pattern, path.read_text(encoding="utf-8"), flags=re.MULTILINE)[1]
    body = re.split(r"^## ", body, flags=re.MULTILINE)[0]
    return {
        m[1]: m[2] for m in re.finditer(r"^- \*\*(F-\d+)\. (.+?)\*\*", body, flags=re.MULTILINE)
    }


def test_each_flagged_item_of_fa1_and_of_the_board_carries_a_mark_of_its_state():
    for path, pattern, last in (
        (FA1_MD, r"^## 6\. Flagged\n", 11),
        (BOARD_MD, r"^## 6\. Flagged\n", 8),
    ):
        items = flagged_items(path, pattern)
        assert list(items) == [f"F-{n}" for n in range(1, last + 1)], path.name
        unmarked = [i for i, title in items.items() if not MARK.search(title)]
        assert unmarked == [], (path.name, unmarked)


def headings(path):
    """The section numbers a record's headings carry, such as 2, 2.4 or 7."""
    return set(
        re.findall(
            r"^#{2,4} (\d+(?:\.\d+)?)\.? ", path.read_text(encoding="utf-8"), flags=re.MULTILINE
        )
    )


def section_body(path, number):
    text = path.read_text(encoding="utf-8")
    m = re.search(
        rf"^#{{2,4}} {re.escape(number)}\.? .*?(?=^#{{2,4}} \d|\Z)", text, re.MULTILINE | re.DOTALL
    )
    return m[0] if m else ""


def readme_rows():
    for line in README_MD.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if re.fullmatch(r"\d\d:\d\d.*", cells[0]) and len(cells) >= 3:
            yield cells[0], cells[1], cells[2]


def cited_sections(stated):
    """(file, section number) for each 'file.md section(s) a, b to c' in a Stated cell."""
    for m in re.finditer(
        r"`([\w-]+\.md)` sections? ([\d., a-z]+?)(?= \(|;|$|,? and \w+\.md|\))", stated
    ):
        for n in re.findall(r"\d+(?:\.\d+)?", m[2]):
            yield m[1], n


def test_each_section_the_readme_stated_column_cites_exists_in_the_cited_record():
    cites = [(t, f, n) for t, _, st in readme_rows() for f, n in cited_sections(st)]
    assert len(cites) > 45, len(cites)
    missing = [
        (t, f, n)
        for t, f, n in cites
        if (LOGICAL / f).is_file() and n not in headings(LOGICAL / f) and f != "spec.md"
    ]
    assert missing == []


def test_the_readme_rows_on_time_cite_sections_that_speak_of_a_clock_or_of_time():
    rows = [(t, d, st) for t, d, st in readme_rows() if re.match(r"19:(2[3-9]|31)", t)]
    assert len(rows) == 6, [t for t, _, _ in rows]
    for t, _, st in rows:
        cited = [(f, n) for f, n in cited_sections(st) if (LOGICAL / f).is_file()]
        if t == "19:26":  # cites the scope and the tank example, no record's section
            continue
        assert cited, t
        for f, n in cited:
            assert re.search(r"clock|time|temporal", section_body(LOGICAL / f, n), re.IGNORECASE), (
                t,
                f,
                n,
            )
        assert {f for f, _ in cited} == set(re.findall(r"`([\w-]+\.md)`", st)), (
            t,
            "a file with no section",
        )


def test_the_physical_level_items_are_listed_by_id_in_section_7_and_flagged_in_section_8():
    secs = sections()
    listed = dict(re.findall(r"^- \*\*(P-\d+)\.\s*(.+?)\*\*", secs["7"], flags=re.MULTILINE))
    assert list(listed) == ["P-1", "P-2", "P-3", "P-4"], listed
    body = secs["7"]
    clock = re.search(r"^- \*\*P-1\..*", body, flags=re.MULTILINE).group()
    assert re.search(r"clock", clock) and "stale test" in clock and "past_deadline" in clock
    assert "check_up_due" in clock and "re-check" in clock and "staleness bound" in clock
    tol = re.search(r"^- \*\*P-2\..*", body, flags=re.MULTILINE).group()
    assert "acceptable range" in tol and "inform-only" in tol and "crew-stations.md" in tol
    assert "unguessable" in re.search(r"^- \*\*P-4\..*", body, flags=re.MULTILINE).group()
    assert "per row" in re.search(r"^- \*\*P-3\..*", body, flags=re.MULTILINE).group()
    flagged = secs["8"]
    for pid in ("P-1", "P-2", "P-3"):
        assert pid in flagged, pid


def test_the_rule_is_not_evaluated_for_a_parameterised_write_row_and_the_records_say_so():
    said = "the rule is not evaluated"
    row9 = next(d for n, _, d in dispositions() if n == 9)
    assert said in norm_text(row9) and said in norm_text(components.Row.__doc__)
    assert "unevaluated" in norm_text(components.Row.__doc__)
    assert "`unevaluated`" in sections()[
        "7"
    ] and "the grant, the identity and the guards" in norm_text(sections()["7"])
    assert said in norm_text(__import__("logical.listing", fromlist=["x"]).__doc__)


def norm_text(s: str) -> str:
    return " ".join(s.split()).replace("`", "")
