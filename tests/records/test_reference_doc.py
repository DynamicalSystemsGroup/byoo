"""R-17 and the reference: `docs/records-store.md` names every subcommand the command has, and no other, and
its flag, actor-source and exit-code tables agree with the command. The subcommands and flags come from the
kind registry (`byoo.records.command`), so a kind added to the registry fails this test until the doc names it.
"""

from __future__ import annotations

import re
from pathlib import Path

from byoo.records import KINDS, KindRegistry, KindSpec
from byoo.records import command as cmd
from byoo.records.kinds import TEXT

DOC = Path(__file__).resolve().parents[2] / "docs" / "records-store.md"


def section(text: str, heading: str) -> str:
    """The body of the `###` (or `##`) section called `heading`, to the next heading of the same or higher rank."""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.lstrip("#").strip() == heading)
    rank = len(lines[start]) - len(lines[start].lstrip("#"))
    body = []
    for ln in lines[start + 1 :]:
        if ln.startswith("#") and len(ln) - len(ln.lstrip("#")) <= rank:
            break
        body.append(ln)
    return "\n".join(body)


def rows(table_text: str) -> list[list[str]]:
    """The cells of each body row of the first markdown table in the text."""
    out, seen_rule = [], False
    for ln in table_text.splitlines():
        if not ln.startswith("|"):
            if seen_rule:
                break
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            seen_rule = True
            continue
        if seen_rule:
            out.append(cells)
    return out


def ticked(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def subcommand_rows(text: str) -> dict[str, list[str]]:
    return {ticked(r[0])[0]: r for r in rows(section(text, "Subcommands"))}


def disagreements(text: str, registry: KindRegistry | None = None) -> list[str]:
    """Everything in the doc's subcommand table that the registry's command does not bear out, and back."""
    reg = registry if registry is not None else KINDS
    table = subcommand_rows(text)
    out = [f"{n} is not in the doc" for n in cmd.subcommand_names(reg) if n not in table]
    out += [
        f"{n} is in the doc and is no subcommand"
        for n in table
        if n not in cmd.subcommand_names(reg)
    ]
    for spec in reg:
        name = cmd.subcommand_name(spec.name)
        row = table.get(name)
        if row is None:
            continue
        if spec.name not in row[1]:
            out.append(f"{name}: the row does not name the kind {spec.name}")
        doc_flags = set(ticked(row[2]))
        flags = set(cmd.flags_of(spec.name, reg))
        out += [f"{name}: flag {f} is not in the doc" for f in sorted(flags - doc_flags)]
        out += [f"{name}: flag {f} in the doc is not a flag" for f in sorted(doc_flags - flags)]
        required = {f"--{n}" for n in spec.required}
        if set(ticked(row[3])) != required:
            out.append(f"{name}: the required flags in the doc are not {sorted(required)}")
    return out


def test_the_doc_names_every_subcommand_and_every_flag_of_the_registrys_kinds():
    assert disagreements(DOC.read_text(encoding="utf-8")) == []


def test_the_doc_names_init_and_check_with_their_flags():
    table = subcommand_rows(DOC.read_text(encoding="utf-8"))
    assert set(ticked(table["init"][2])) == {"--vault"}
    assert set(ticked(table["check"][2])) == {"--vault", "--since"}
    assert ticked(table["init"][3]) == ticked(table["check"][3]) == []


def test_a_kind_added_to_the_registry_fails_until_the_doc_names_it():
    extra = KindRegistry([*KINDS, KindSpec("Endorsement", required={"of": TEXT})])
    problems = disagreements(DOC.read_text(encoding="utf-8"), extra)
    assert problems == ["endorsement is not in the doc"]


def test_a_subcommand_in_the_doc_that_does_not_exist_fails():
    text = DOC.read_text(encoding="utf-8")
    row = "| `status-change` | StatusChange |"
    assert row in text
    doctored = text.replace(row, "| `bogus` | Bogus | `--vault` |\n" + row, 1)
    assert disagreements(doctored) == ["bogus is in the doc and is no subcommand"]


def test_a_required_flag_missing_from_the_docs_required_column_fails():
    text = DOC.read_text(encoding="utf-8")
    doctored = text.replace("| `--subject`, `--to` |", "| `--subject` |", 1)
    assert disagreements(doctored) == [
        "status-change: the required flags in the doc are not ['--subject', '--to']"
    ]


def test_a_flag_the_command_does_not_have_fails_and_a_flag_missing_from_the_doc_fails():
    text = DOC.read_text(encoding="utf-8")
    assert disagreements(text.replace("`--justification`", "`--why`", 1)) == [
        "waiver: flag --justification is not in the doc",
        "waiver: flag --why in the doc is not a flag",
    ]


def test_the_actor_sources_are_in_the_docs_order_with_the_names_the_command_uses():
    table = rows(section(DOC.read_text(encoding="utf-8"), "Actor and time"))
    sources = [ticked(r[0])[0] for r in table]
    assert tuple(sources[: len(cmd.ACTOR_SOURCES)]) == cmd.ACTOR_SOURCES
    text = section(DOC.read_text(encoding="utf-8"), "Actor and time")
    for word in ("BYOO_ACTOR", "BYOO_NOW", "user.name", "user.email", "+00:00", "below the second"):
        assert word in text, word


def test_the_exit_codes_in_the_doc_are_the_commands():
    table = rows(section(DOC.read_text(encoding="utf-8"), "Exit codes"))
    assert {int(r[0].strip("`")) for r in table} == {
        cmd.EXIT_OK,
        cmd.EXIT_FINDING,
        cmd.EXIT_USAGE,
        cmd.EXIT_REFUSED,
        cmd.EXIT_STORE,
        cmd.EXIT_NO_STORE,
        cmd.EXIT_SINCE,
    }


def test_the_doc_states_the_marker_and_what_check_prints_for_an_empty_store_and_for_no_store():
    text = section(DOC.read_text(encoding="utf-8"), "The empty store and no store")
    assert cmd.EMPTY_STORE_MARKER in text
    assert "ok: 0 records (empty store)" in text
    assert "no records store has been initialised in" in text
    assert re.search(r"no `\.byoo/records/` directory.*\| 5 \|", text)


def test_the_doc_names_every_cause_of_an_unusable_since():
    text = DOC.read_text(encoding="utf-8")
    for cause in (cmd.NO_SUCH_REF, cmd.NOT_A_REPOSITORY, cmd.GIT_UNAVAILABLE, cmd.GIT_FAILED):
        assert f"`{cause}`" in text, cause


def test_the_interface_in_brief_states_the_exit_statuses_the_no_store_and_since_behaviour_and_from():
    brief = section(DOC.read_text(encoding="utf-8"), "The interface in brief")
    top = max(
        cmd.EXIT_OK,
        cmd.EXIT_FINDING,
        cmd.EXIT_USAGE,
        cmd.EXIT_REFUSED,
        cmd.EXIT_STORE,
        cmd.EXIT_NO_STORE,
        cmd.EXIT_SINCE,
    )
    flat = " ".join(brief.split())
    assert f"**Exit statuses {cmd.EXIT_OK} to {top}**" in flat
    assert f"says so and exits {cmd.EXIT_NO_STORE}**" in flat
    assert f"its own status, {cmd.EXIT_SINCE}**" in flat
    assert "required except for a subject's first record" in flat
    assert "`init`" in flat and "`participation`" in flat and "--signoff" in flat
    assert f"(exit {cmd.EXIT_REFUSED}, nothing created)" in flat


def flat_section(heading: str) -> str:
    return " ".join(section(DOC.read_text(encoding="utf-8"), heading).split())


def test_the_doc_says_every_append_whatever_the_kind_verifies_the_store_first_and_stops_with_exit_4():
    text = flat_section("Exit codes")
    assert "Every append, whatever the kind, verifies the store first" in text
    assert (
        f"stops it with status {cmd.EXIT_STORE}, `store error: ...` on standard error, nothing written"
        in text
    )


def test_the_exit_table_row_for_a_store_error_says_every_append_verifies_the_store_first():
    rows_ = {int(r[0]): r[1] for r in rows(section(DOC.read_text(encoding="utf-8"), "Exit codes"))}
    assert "(every append verifies the store first)" in rows_[cmd.EXIT_STORE]


def test_the_interface_in_brief_says_a_refused_from_writes_nothing():
    flat = flat_section("The interface in brief")
    assert "each exit 3, nothing written" in flat
    assert "`from-missing`" in flat and "`from-not-head`" in flat
