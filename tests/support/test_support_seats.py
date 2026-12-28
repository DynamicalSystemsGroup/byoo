"""The seat views, generated from declarations (WP14d-U10; LR-33, LR-35 to LR-37; D-3 sections 7 and 9).

``support.seats.seat_view`` derives, from one ``GameDeclaration`` and nothing else, each role's knobs (with their
kind), live knobs, procedures, panel and executes at each position. The tables it renders equal the two tables
of ``notes/mission-2/logical/crew-stations.md`` section 7 for the five role-bearing examples; no seat sees a
variable outside the Rel_a of the actions it holds; and the view does not change with the deployment that fills
the slots. The figure per example is checked in ``test_support_seat_figures.py`` as well.
"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import replace
from pathlib import Path

from functional import base as fx
from functional.examples import game as game_fx
from functional.examples.letters import Office
from logical.declarations import A_Y, SIGMA, Action, GameDeclaration, Roles
from logical.examples import eligibility, game, letters, sensing, traceability

from support import seat_figures, seats
from support.hookup import drop

RECORD = Path(__file__).resolve().parents[2] / "notes/mission-2/logical/crew-stations.md"
EXAMPLES = {
    "letters": letters.letters,
    "eligibility": eligibility.eligibility,
    "traceability": traceability.trace,
    "game": game.work_queue,
    "sensing": sensing.watch,
}


def table_rows(head: str) -> list[str]:
    """The data rows of the record's table whose header starts with ``head``."""
    lines = RECORD.read_text(encoding="utf-8").splitlines()
    i = next(k for k, s in enumerate(lines) if s.startswith(head))
    rows = []
    for s in lines[i + 2 :]:
        if not s.startswith("|"):
            break
        rows.append(s)
    return rows


def table_head(head: str) -> str:
    """The whole header line of the record's table whose header starts with ``head``."""
    lines = RECORD.read_text(encoding="utf-8").splitlines()
    return next(s for s in lines if s.startswith(head))


def with_rel(decl: GameDeclaration, name: str, rel: frozenset[str] | None) -> GameDeclaration:
    return replace(
        decl, actions=tuple(replace(a, rel=rel) if a.name == name else a for a in decl.actions)
    )


# LR-33: generated equal to the record's tables


def test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples():
    """LR-33: the 25 seat rows and the 7 measurement rows of crew-stations.md section 7."""
    rows, measure = [], []
    for name, make in EXAMPLES.items():
        rows += seats.seat_lines(make(), name)
        measure += seats.measurement_lines(make(), name)
    assert rows == table_rows("| Example | Role | Position")
    assert measure == table_rows("| Example | Role | Measurement panel")
    assert (len(rows), len(measure)) == (25, 7)


def test_the_generated_tables_headers_equal_the_records_headers_cell_by_cell():
    """The header line of each table, every cell, is the record's: the data rows are not all that is compared."""
    assert table_head("| Example | Role | Position") == seats.SEAT_HEAD
    assert table_head("| Example | Role | Measurement panel") == seats.MEASURE_HEAD


def test_the_seat_table_is_markdown_with_a_header_and_is_deterministic():
    """LR-33: ``seat_table`` is the header, its rule and the rows, the same on every call."""
    text = seats.seat_table(letters.letters(), "letters")
    head, rule, *body = text.splitlines()
    assert head == seats.SEAT_HEAD and set(rule) <= set("|- ")
    assert body == seats.seat_lines(letters.letters(), "letters")
    assert text == seats.seat_table(letters.letters(), "letters")
    assert seats.seat_table(letters.letters()).splitlines()[2].startswith("| letters of support |")
    assert (
        seats.measurement_table(game.work_queue(), "game")
        .splitlines()[2]
        .endswith("| defects, σ |")
    )


def test_the_view_is_per_role_and_position_with_knob_kinds_live_procedures_and_the_panel():
    """LR-33: the pieces of a seat, read off the game."""
    view = seats.seat_view(traceability.trace())
    s = view.of("engineer", "attest")
    assert s.knobs == (("attest", "write"), ("reopen", "write"))
    assert s.live == ("attest", "reopen") and s.considering == ()
    by = {p.action: p for p in s.procedures}
    assert by["attest"].interlocks == (("MUST", "all_evidenced"), ("MUST NOT", "outdated"))
    assert by["attest"].writes == ("attestation",) and by["attest"].leads_to == "closed"
    assert by["reopen"].leads_to == "analyse"
    assert s.panel == ("attestation", "evidence", "requirements", SIGMA)
    # a knob granted and not afforded is a knob and not live
    assert view.of("engineer", "analyse").names() == ("record", "reopen", "submit")
    assert view.of("engineer", "review").live == ()
    assert view.of("reviewer", "analyse") is None  # no knob there, no seat
    assert [m.role for m in view.measuring] == ["engineer", "reviewer"]


def test_a_status_keyed_position_is_a_seat_of_its_own_under_the_stage_grants():
    """A knob afforded at ``(stage, status)``: the seat at that key holds it live, the stage alone does not."""
    decl = letters.letters()
    look = Action(
        "look", frozenset(), (("drafting", "held"),), kind="read", rel=frozenset({"draft"})
    )
    odd = replace(
        decl,
        actions=(*decl.actions, look),
        roles=Roles(decl.roles.mu, decl.roles.grants | {("drafter", "look", "drafting")}),
    )
    view = seats.seat_view(odd)
    held = view.of("drafter", ("drafting", "held"))  # the grant is by stage; the affordance by key
    assert held is not None and "look" in held.live and ("look", "read") in held.knobs
    assert seats.label(held.position) == "drafting/held"
    assert (
        "look" not in view.of("drafter", "drafting").live
    )  # granted there, not afforded at status open
    assert ("look", "read") in view.of("drafter", "drafting").knobs
    assert ("drafter", ("drafting", "held")) in {(s.role, s.position) for s in view.seats}


def test_the_null_and_empty_role_policies_have_the_one_seat_none():
    """LR-33 (D-3 section 9, 16): one seat ``none`` holding every action, whatever the position."""
    bare = replace(letters.letters(), roles=None)
    view = seats.seat_view(bare)
    assert {s.role for s in view.seats} == {"none"}
    assert {s.position for s in view.seats} == set(seats.positions(bare))
    for s in view.seats:
        assert s.names() == tuple(sorted(a.name for a in bare.actions))
    assert [m.role for m in view.measuring] == ["none"]
    elig = seats.seat_view(eligibility.eligibility())
    assert {s.role for s in elig.seats} == {"none"}
    assert (
        len({s.panel for s in elig.seats}) == 1
    )  # a seat's panel does not narrow with the position


def test_the_view_reads_the_game_alone():
    """LR-33: no example-specific code, no deployment: the module names no example and imports no binding."""
    source = Path(seats.__file__).read_text(encoding="utf-8")
    for word in EXAMPLES:
        assert f"examples.{word}" not in source and f"import {word}" not in source
    assert "components" not in source.split('"""', 2)[2]  # no board, no deployment


# LR-35: the closed set


def declared_names(decl: GameDeclaration) -> set[str]:
    """K: what the game's conditions, scopes, parameters and metrics name."""
    k = {v for c in decl.conditions for v in c.reads} | {v for s in decl.scope.values() for v in s}
    k |= {p for a in decl.actions for p in a.params if p != "candidates"}
    k |= {v for a in decl.actions for v in decl.phi_reads(a)}
    return k | (set(decl.metric.variables) if decl.metric else set())


def test_every_panel_lies_in_the_closed_set_and_the_diagnostics_never_refuse():
    """LR-35: panels lie in the declared variables, σ and y; a seat sees nothing a held action does not name."""
    for name, make in EXAMPLES.items():
        decl = make()
        k = declared_names(decl)
        for s in seats.seat_view(decl).seats:
            assert set(s.panel) <= k | {SIGMA, "y"}, (name, s.role, s.position)
            held = {n for n, _ in s.knobs}
            assert held <= {a.name for a in decl.actions} | {A_Y}
            assert set(s.panel) == set().union(*(decl.rel(n) for n in held))
            assert not {"log", "store", "credential", "stores"} & set(s.panel)
    # mutation: a variable named in one action's Rel_a reaches exactly the seats that hold that action
    decl = traceability.trace()
    mutated = seats.seat_view(with_rel(decl, "pass", decl.rel("pass") | {"ghost"}))
    for s in mutated.seats:
        assert ("ghost" in s.panel) == ("pass" in s.names()), (s.role, s.position)
    assert mutated.of("reviewer", "review").panel == ("ghost", SIGMA)
    assert "ghost" not in seats.seat_table(decl)
    # grants: a grant that is dropped removes the knob and its variables, for that role and stage alone
    grants = decl.roles.grants - {("reviewer", "pass", "review")}
    thin = seats.seat_view(replace(decl, roles=Roles(decl.roles.mu, grants)))
    assert thin.of("reviewer", "review").names() == ("redirect",)
    assert thin.of("engineer", "attest") == seats.seat_view(decl).of("engineer", "attest")


def test_diagnostics_list_a_panel_without_a_read_and_a_knob_never_afforded_and_build_anyway():
    """LR-35 (D-3 section 9, 17): diagnostics of the game, never refusals; the game builds and runs."""
    decl = letters.letters()
    notes = seats.diagnostics(decl)
    assert any("drafter" in n and "no read grant" in n for n in notes)
    idle = Action("idle", frozenset(), ())  # afforded at no position
    granted = decl.roles.grants | {("drafter", "idle", "drafting")}
    odd = replace(decl, actions=(*decl.actions, idle), roles=Roles(decl.roles.mu, granted))
    assert any("idle" in n and "never afforded" in n for n in seats.diagnostics(odd))
    assert not any("never afforded" in n for n in seats.diagnostics(decl))
    assert seats.seat_view(odd).of("drafter", "drafting").live == ("finish", "write")
    letters.board(Office(), odd)  # it still builds
    with_read = replace(
        decl,
        actions=(*decl.actions, Action("view", frozenset(), ("drafting",), kind="read")),
        roles=Roles(decl.roles.mu, decl.roles.grants | {("drafter", "view", "drafting")}),
    )
    assert not any("drafter" in n and "no read grant" in n for n in seats.diagnostics(with_read))


# LR-36: a function of the game


def test_a_seats_view_is_identical_under_a_second_emulated_source():
    """LR-36: the view is the same whichever deployment fills the slots (determinism, and two sources).

    The second source here is a second office with no persisting hookup bound; the example's full second
    binding (sensors and actuators rebound) is the binding unit U9's, and this test is to be extended there.
    """
    decl = letters.letters()
    first = letters.board(Office(), decl)
    second = drop(letters.board(Office(), decl))
    assert first is not second
    assert seats.seat_view(first.decl) == seats.seat_view(second.decl) == seats.seat_view(decl)
    for make in EXAMPLES.values():
        assert seats.seat_table(make()) == seats.seat_table(make())
    code = (
        "import support.seats as s, logical.examples.game as g; print(s.seat_table(g.work_queue()))"
    )
    out = {
        subprocess.run(
            [sys.executable, "-c", code],
            env={"PYTHONHASHSEED": seed, "PYTHONPATH": ":".join(sys.path)},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2", "3")
    }
    assert len(out) == 1


# LR-37: the figures


def test_the_seat_figure_per_role_bearing_example_regenerates_unchanged():
    """LR-37: one ``seat-view-<example>.mmd`` per role-bearing example, generated and checked."""
    shown = seat_figures.render()
    for name in EXAMPLES:
        assert f"seat-view-{name}.mmd" in shown
    assert "seat-view-minimal.mmd" not in shown  # minimal declares no roles
    assert seat_figures.main(["--check"]) == 0
    for name, make in EXAMPLES.items():  # every figure names each of its roles
        text = shown[f"seat-view-{name}.mmd"]
        for s in seats.seat_view(make()).seats:
            assert s.role in text


def test_the_record_keeps_its_script_and_names_the_test_as_the_check():
    """LR-33: crew-stations.md's section 7.4 script stays, and the note names this file as the check."""
    text = RECORD.read_text(encoding="utf-8")
    assert "tests/support/test_support_seats.py" in text.split("### 7.4")[1].split("## 8.")[0]
    assert "from functional.examples import eligibility, game, letters" in text
    assert fx and game_fx  # the functional modules the record's script reads exist
