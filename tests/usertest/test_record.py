"""Every run record is complete in the protocol's form, and the template is the protocol's own.

The run record is `docs/user-testing/protocol.md` section 6: the fields E-1 to E-10 (their ids read from the
template of section 6.2, their names and sources from the table of section 6.1), each identity of E-1 with one
of the three classes of section 3, the class carried by every operation of E-3 (section 3, rule 3), and E-9's
statement that no private content was used and the data are public or synthetic. A record that misses any of
these is not a valid run record. The fields filled before the run are those the binding records (section 5.1,
step 1). Every expected value here is read from the protocol, never from a record or the template.

The check reads every record under `work-packages/WP6e-runs/` (the template aside), and is also run on records
planted here: one complete, and broken ones made from it.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "docs" / "user-testing" / "protocol.md"
RUNS = ROOT / "work-packages" / "WP6e-runs"
TEMPLATE = RUNS / "TEMPLATE.md"

# ---- what the protocol says ---------------------------------------------------------------------------


def section(text: str, heading: str) -> str:
    """The body of the protocol's section whose heading line starts with `heading`."""
    match = re.search(
        rf"^#+ {re.escape(heading)}.*?$(.*?)(?=^#+ |\Z)", text, re.MULTILINE | re.DOTALL
    )
    assert match, f"the protocol has no section {heading!r}"
    return match.group(1)


def protocol_fields() -> list[str]:
    """The record's field ids, in order, as the template of section 6.2 lists them."""
    block = section(PROTOCOL.read_text(), "6.2 The template")
    ids = re.findall(r"^(E-\d+)\s", block.split("```text", 1)[1].split("```", 1)[0], re.MULTILINE)
    assert ids, "no field in the protocol's template"
    return ids


def protocol_sources() -> dict[str, tuple[str, str, str]]:
    """Each field's name, who fills it and where from, as the table of section 6.1 gives them."""
    rows = re.findall(
        r"^\| \*\*(E-\d+)\*\* ([^|]+?) \| [^|]+ \| ([^|]+?) \| ([^|]+?) \|$",
        section(PROTOCOL.read_text(), "6.1 Who fills each field"),
        re.MULTILINE,
    )
    return {f: (name, by, source) for f, name, by, source in rows}


def protocol_classes() -> list[str]:
    """The identity classes of section 3's table."""
    body = section(PROTOCOL.read_text(), "3. Identities")
    classes = re.findall(r"^\| \*\*([a-z ]+)\*\* \|", body, re.MULTILINE)
    assert classes, "no identity class in the protocol"
    return classes


def bound_before_the_run() -> set[str]:
    """The fields the binding records before the run (section 5.1, step 1)."""
    step = re.search(r"^1\. \*\*Bind\*\*.*$", section(PROTOCOL.read_text(), "5.1"), re.MULTILINE)
    assert step, "the protocol's step 1 of section 5.1 is not the binding"
    return set(re.findall(r"E-\d+", step.group(0)))


def data_kinds() -> tuple[str, ...]:
    """The kinds of data E-9 must state the run's data are, from its row in section 6.1 ("the data are public
    or synthetic")."""
    row = re.search(r"^\| \*\*E-9\*\*.*$", section(PROTOCOL.read_text(), "6.1"), re.MULTILINE)
    assert row, "the protocol's table has no E-9 row"
    form = re.search(r"the data are (\w+) or (\w+)", row.group(0))
    assert form, "the protocol's E-9 row does not say what the data are"
    return form.groups()


NEGATION = re.compile(r"\b(not|never|neither|nor|no longer)\b|n't\b", re.IGNORECASE)


def states_the_data_kind(statement: str) -> bool:
    """Whether `statement` says, in the protocol's form and with no negation in that clause, that the data are
    one of the protocol's kinds."""
    kinds = "|".join(map(re.escape, data_kinds()))
    form = re.compile(rf"\bdata (?:are|is) (?:{kinds})(?: or (?:{kinds}))?\b", re.IGNORECASE)
    return any(
        form.search(clause) and not NEGATION.search(clause)
        for clause in re.split(r"[.;:\n]", statement)
    )


PERSON_CLASSES = {"real person", "synthetic person"}

# ---- the check -----------------------------------------------------------------------------------------


def fields_of(text: str) -> dict[str, str]:
    """The record's sections by field id: each `## E-n` heading and the text up to the next heading."""
    parts = re.split(r"^## (E-\d+)\b.*$", text, flags=re.MULTILINE)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def table(body: str, *columns: str) -> list[dict[str, str]]:
    """The rows of the first Markdown table in `body` whose header holds every one of `columns`."""
    lines = [line.strip() for line in body.splitlines()]
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        header = [c.strip().lower() for c in line.strip("|").split("|")]
        if all(c in header for c in columns):
            rows = []
            for row in lines[i + 2 :]:
                if not row.startswith("|"):
                    break
                cells = [c.strip() for c in row.strip("|").split("|")]
                rows.append(dict(zip(header, cells, strict=False)))
            return rows
    return []


def not_recorded(body: str) -> bool:
    return body.strip().lower().startswith("not recorded")


def problems(text: str) -> list[str]:
    """Why `text` is not a valid run record by the protocol; empty when it is."""
    found = []
    fields = fields_of(text)
    for f in protocol_fields():
        if f not in fields:
            found.append(f"{f} is missing")
        elif not fields[f].strip():
            found.append(f"{f} is empty (a field not recorded says so)")
    classes = set(protocol_classes())
    identities: dict[str, tuple[str, str]] = {}
    e1 = fields.get("E-1", "")
    rows = table(e1, "id", "role", "class")
    if not rows:
        found.append("E-1 has no identity table (id, kind, role, class, client)")
    for row in rows:
        if row.get("class", "").lower() not in classes:
            found.append(f"E-1: identity {row.get('id')!r} has no class of {sorted(classes)}")
        identities[row.get("id", "")] = (row.get("role", ""), row.get("class", "").lower())
    kind = re.search(r"Real or synthetic run:\s*(real|synthetic)\b", e1, re.IGNORECASE)
    if not kind:
        found.append("E-1 does not state whether the run is real or synthetic")
    elif kind.group(1).lower() == "synthetic":
        for who, (_role, cls) in identities.items():
            if cls == "real person":
                found.append(f"E-1: a synthetic run holds a real person's identity {who!r}")
    e3 = fields.get("E-3", "")
    if e3.strip() and not not_recorded(e3):
        operations = table(e3, "identity", "role", "class")
        if not operations:
            found.append("E-3 has no operation table (identity, role, class)")
        for row in operations:
            who, cls = row.get("identity", ""), row.get("class", "").lower()
            role, bound = row.get("role", ""), identities.get(row.get("identity", ""))
            person_role = bound is not None and bound[1] in PERSON_CLASSES and bound[0] == role
            if cls not in classes:
                act = "a person-role act" if person_role else "an operation"
                found.append(f"E-3: {act} of {who!r} carries no identity class")
            elif bound is None or bound != (role, cls):
                found.append(f"E-3: {who!r} acts as ({role}, {cls}), not as E-1 binds it")
    e9 = fields.get("E-9", "")
    if not re.search(r"no private content", e9, re.IGNORECASE):
        found.append("E-9 does not state that no private content was used")
    if not states_the_data_kind(e9):
        found.append("E-9 does not state that the data are public or synthetic")
    if not re.search(r"data source:\s*[^\s<]", e9, re.IGNORECASE):
        found.append("E-9 does not name the data source")
    return found


# ---- planted records -----------------------------------------------------------------------------------

COMPLETE = """# Run record

## E-1 Identity of the run

- Run: persona P1, scenario SC-3.1 (versions abc1234), pass 1, date 2026-12-26
- Pairing: process agentic 0.1.0 / 0.1.0; domain glossary 0.1.0 / 0.1.0
- Surface: operating surface
- Form: hosted (as recorded by the instance)
- Real or synthetic run: synthetic

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | chief-engineer | synthetic person | ana-client |
| bot | agent | ace | machine | bot-client |

## E-2 What the user read

- docs/guide/agentic.md (abc1234)

## E-3 The operation log

| actor | n | time | identity | role | class | path | request | result or refusal | records touched | state version produced |
|---|---|---|---|---|---|---|---|---|---|---|
| user | 1 | 10:00 | ana | chief-engineer | synthetic person | MCP | start | result | none | v1 |
| assistant | 2 | 10:01 | bot | ace | machine | MCP | act | result | term: draft | v2 |

Evaluator's coordination and probes: none.

## E-4 Hashes

state v0 v2; trajectory t0 t2

## E-5 Exported product(s)

product.ttl, states state version v2

## E-6 Findings

none

## E-7 Verdicts

| criterion | verdict | evidence entries | note |
|---|---|---|---|
| UC-1a | pass | E-10 s1 | |

## E-8 Measures

M-1 2; M-2 1; M-3 0; M-4 2 min; M-5 0; M-6 none

## E-9 No private content

No private content used: the data are synthetic. Data source: the scenario's seed.

## E-10 Statements

| id | time | by | kind | text |
|---|---|---|---|---|
| s1 | 10:00 | ana | reason for a choice | The agentic kind fits a decision log. |
"""


def without_field(text: str, field: str) -> str:
    sections = re.split(r"(?=^## E-\d+\b)", text, flags=re.MULTILINE)
    return "".join(s for s in sections if not s.startswith(f"## {field} "))


def test_a_complete_record_passes():
    assert problems(COMPLETE) == []


@pytest.mark.parametrize("field", protocol_fields())
def test_a_record_missing_a_field_fails(field):
    assert f"{field} is missing" in problems(without_field(COMPLETE, field))


def test_a_record_whose_identity_table_lacks_a_class_fails():
    broken = COMPLETE.replace("| bot | agent | ace | machine |", "| bot | agent | ace |  |")
    assert any("E-1: identity 'bot' has no class" in p for p in problems(broken))


def test_a_person_role_act_carrying_no_identity_class_fails():
    broken = COMPLETE.replace(
        "| ana | chief-engineer | synthetic person | MCP |", "| ana | chief-engineer |  | MCP |"
    )
    assert "E-3: a person-role act of 'ana' carries no identity class" in problems(broken)


def test_an_operation_whose_class_differs_from_its_binding_fails():
    broken = COMPLETE.replace(
        "| ana | chief-engineer | synthetic person | MCP |",
        "| ana | chief-engineer | machine | MCP |",
    )
    assert any(p.startswith("E-3: 'ana' acts as") for p in problems(broken))


def test_a_synthetic_run_holding_a_real_person_s_identity_fails():
    broken = COMPLETE.replace("| synthetic person | ana-client |", "| real person | ana-client |")
    assert any("holds a real person's identity 'ana'" in p for p in problems(broken))


def test_a_record_whose_E9_does_not_state_public_or_synthetic_data_fails():
    broken = COMPLETE.replace(
        "No private content used: the data are synthetic.", "No private content used."
    )
    assert "E-9 does not state that the data are public or synthetic" in problems(broken)


def test_a_record_whose_E9_states_nothing_fails():
    gone = problems(without_field(COMPLETE, "E-9") + "\n## E-9 No private content\n\n-\n")
    assert "E-9 does not state that no private content was used" in gone


# ---- the template and the real records -----------------------------------------------------------------


def test_the_template_has_every_field_of_the_protocol_in_order_with_its_sources():
    assert TEMPLATE.is_file(), f"{TEMPLATE.relative_to(ROOT)} is missing"
    text = TEMPLATE.read_text()
    headings = re.findall(r"^## (E-\d+)\b(.*)$", text, re.MULTILINE)
    assert [f for f, _ in headings] == protocol_fields()
    sources = protocol_sources()
    assert set(sources) == set(protocol_fields())
    for f, rest in headings:
        name, by, source = sources[f]
        assert name.strip() in rest, (f, rest)
        row = re.search(rf"^\| {f} \|(.*)$", text, re.MULTILINE)
        assert row and by in row.group(1) and source in row.group(1), (f, by, source)


def test_the_template_marks_exactly_the_bound_fields_as_filled_before_the_run():
    assert TEMPLATE.is_file(), f"{TEMPLATE.relative_to(ROOT)} is missing"
    marked = {
        f
        for f, rest in re.findall(r"^## (E-\d+)\b(.*)$", TEMPLATE.read_text(), re.MULTILINE)
        if "filled before the run" in rest
    }
    assert marked == bound_before_the_run() == {"E-1", "E-2", "E-4"}


def test_every_record_under_the_runs_directory_is_complete():
    assert RUNS.is_dir() and TEMPLATE.is_file(), f"{RUNS.relative_to(ROOT)} holds no template"
    records = [p for p in sorted(RUNS.rglob("*.md")) if p != TEMPLATE]
    bad = {str(p.relative_to(ROOT)): problems(p.read_text()) for p in records}
    assert {p: why for p, why in bad.items() if why} == {}


def test_an_operation_log_with_no_class_column_fails():
    broken = re.sub(r"\| class \| path \|", "| path |", COMPLETE)
    broken = broken.replace("| synthetic person | MCP |", "| MCP |").replace(
        "| machine | MCP |", "| MCP |"
    )
    assert "| class | path |" not in broken
    assert "E-3 has no operation table (identity, role, class)" in problems(broken)


def test_an_operation_log_written_as_prose_fails():
    prose = "ana started the instance at 10:00; bot acted at 10:01.\n"
    broken = without_field(COMPLETE, "E-3") + "\n## E-3 The operation log\n\n" + prose
    assert "E-3 has no operation table (identity, role, class)" in problems(broken)


def test_an_identity_table_with_no_class_column_fails():
    broken = COMPLETE.replace(
        "| id | kind | role | class | client |", "| id | kind | role | client |"
    )
    broken = broken.replace("| synthetic person | ana-client |", "| ana-client |")
    broken = broken.replace("| machine | bot-client |", "| bot-client |")
    assert "E-1 has no identity table (id, kind, role, class, client)" in problems(broken)


@pytest.mark.parametrize(
    "statement",
    [
        "No private content used: the data are not public or synthetic.",
        "No private content used: the data are neither public nor synthetic.",
        "No private content used, though the data aren't synthetic.",
    ],
)
def test_a_record_whose_E9_denies_public_or_synthetic_data_fails(statement):
    broken = COMPLETE.replace("No private content used: the data are synthetic.", statement)
    assert statement in broken
    assert "E-9 does not state that the data are public or synthetic" in problems(broken)
