"""The seat views, generated from declarations (WP14d-U10; LR-26, LR-27, LR-33 to LR-37; D-3 sections 7 and 9).

``logical.seats.seat_view`` derives, from one ``ClassDecl`` and nothing else, each role's knobs (with their
kind), live knobs, procedures, panel and executes at each position. The tables it renders equal the two tables
of ``notes/mission-2/logical/crew-stations.md`` section 7 for the five role-bearing examples; a declared Rel_a
replaces the default whole; no seat sees a variable outside the Rel_a of the actions it holds; a granted read
returns the values of its Rel_a; reads and executes are refused like any action; and the view does not change
with the instance that fills the slots. The figure per example is checked in ``test_logical_figures.py`` as well.
"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import replace
from pathlib import Path

from functional import base as fx
from functional.base import Act, HeldState, Permit, Refusal, Shock
from functional.evaluate import Evaluator
from functional.examples import game as game_fx
from functional.examples.letters import Office
from logical import listing, processors
from logical.components import BASE
from logical.declarations import A_Y, SIGMA, Action, ClassDecl, Roles
from logical.examples import eligibility, game, letters, sensing, traceability
from support import seat_figures, seats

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


def with_rel(decl: ClassDecl, name: str, rel: frozenset[str] | None) -> ClassDecl:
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
    """LR-33: the pieces of a seat, read off the class."""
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


def test_the_view_reads_the_class_alone():
    """LR-33: no example-specific code, no instance: the module names no example and imports no binding."""
    source = Path(seats.__file__).read_text(encoding="utf-8")
    for word in EXAMPLES:
        assert f"examples.{word}" not in source and f"import {word}" not in source
    assert "components" not in source.split('"""', 2)[2]  # no board, no instance


# LR-34: the override replaces the default whole


def test_a_declared_rel_replaces_the_default_whole_on_one_action_of_each_of_two_examples():
    """LR-34: change one declaration in a copy, and the generated panel is exactly the union with it."""
    base = letters.letters()
    before = seats.seat_view(base)
    assert before.of("requester", "intake").panel == (SIGMA,)
    over = seats.seat_view(with_rel(base, "submit", frozenset({"request"})))
    assert over.of("requester", "intake").panel == ("request",)  # replaced whole: no σ unless named
    for s in before.seats:  # no other seat changes
        if (s.role, s.position) != ("requester", "intake"):
            assert over.of(s.role, s.position) == s
    # the drafter at drafting: write is overridden, finish keeps its default
    d = seats.seat_view(with_rel(base, "write", frozenset({"request"}))).of("drafter", "drafting")
    assert d.panel == ("draft", "request", SIGMA)  # write: request; finish: draft, σ
    # a second example: the game's take
    q = game.work_queue()
    assert seats.seat_view(q).of("worker", "queued").panel == (SIGMA,)
    swapped = seats.seat_view(with_rel(q, "take", frozenset({"defects"})))
    assert swapped.of("worker", "queued").panel == ("defects",)
    assert swapped.of("worker", "doing") == seats.seat_view(q).of("worker", "doing")
    assert "defects" in seats.seat_table(with_rel(q, "take", frozenset({"defects"})))
    # clearing the override restores the default
    assert seats.seat_view(
        with_rel(with_rel(q, "take", frozenset({"defects"})), "take", None)
    ) == seats.seat_view(q)


# LR-35: the closed set


def declared_names(decl: ClassDecl) -> set[str]:
    """K: what the class's conditions, scopes, parameters and losses name."""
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
    """LR-35 (D-3 section 9, 17): diagnostics of the class, never refusals; the class builds and runs."""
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


# LR-27 and LR-26: reads and executes through the step

STAGES = ("intake", "drafting", "signing", "sent")
FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}


def reading(at: tuple[str, ...] = STAGES) -> ClassDecl:
    """Letters with ``view``, a read of the draft and the request, granted to the drafter and the signer."""
    grants = letters.GRANTS | {("drafter", "view", "*"), ("signer", "view", "*")}
    base = letters.letters(grants=grants)
    view = Action("view", frozenset(), at, kind="read", rel=frozenset({"draft", "request"}))
    return replace(base, actions=(*base.actions, view))


def ask(who, action, case, params=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": Shock()},
    }


def played(moves, decl):
    ev = Evaluator(letters.board(Office(), decl), **BASE)
    x = {"world": {}, "held": HeldState({"c1": None})}
    for who, action, case, *rest in moves:
        x, _ = ev.step(x, ask(who, action, case, *rest))
    return x


DRAFTING = [
    ("rae", "open", "c1", {"request": "A letter"}),
    ("rae", "submit", "c1"),
    ("dov", "write", "c1", {"draft": FULL}),
]


def test_a_granted_read_returns_the_values_of_rel_with_token_source_and_time():
    """LR-27: the listing's row for a read holds the values of its Rel_a, inside the seat's panel."""
    decl = reading()
    x = played(DRAFTING, decl)
    binding = letters.board(Office(), decl)
    _, v = listing.run_read(binding, x, "tok-dov", "view", "c1")
    assert isinstance(v["decide.decision"], Permit)
    rows = v["reply.result"].listing.rows
    row = next(r for r in rows if r.action == "view")
    assert set(row.rel) == {"draft", "request"} == set(decl.rel("view"))
    seen = row.rel["draft"]
    assert seen.value == FULL and seen.token == x["world"][("c1", "draft")][1]
    assert seen.source and seen.time == x["held"].n  # token, source and time travel with the value
    assert row.rel["request"].value == "A letter"
    panel = set(seats.seat_view(decl).of("drafter", "drafting").panel)
    for r in rows:  # every row's values lie in the seat's panel (the measurement's included)
        assert set(r.rel) <= panel | {"y"}, r.action
    assert {"draft", "request"} <= panel
    assert {r.action for r in rows} >= {"view", "write", "finish"}


def test_a_read_or_execute_not_granted_or_not_afforded_is_refused_like_any_action():
    """LR-26: the refusal kinds of a read and of an execute are the role check's and the state check's."""
    decl = reading()
    x = played(DRAFTING, decl)
    binding = letters.board(Office(), decl)
    kinds = {}
    for name, (who, action, case) in {
        "read not granted": ("rae", "view", "c1"),  # the requester holds no view
        "write not granted": ("rae", "write", "c1"),
    }.items():
        _, v = listing.run_read(binding, x, f"tok-{who}", action, case)
        refusal = v["decide.decision"]
        assert isinstance(refusal, Refusal), name
        assert getattr(v["reply.result"], "listing", None) is None, (
            name
        )  # a refusal returns no listing
        kinds[name] = refusal.refusals[0][0]
    assert kinds["read not granted"] == kinds["write not granted"] == "role check"
    late = letters.board(Office(), reading(("signing", "sent")))  # a read afforded from signing on
    _, v = listing.run_read(late, x, "tok-dov", "view", "c1")
    assert (
        v["decide.decision"].refusals[0][0] == "state check"
    )  # granted at "*", not afforded at drafting
    assert getattr(v["reply.result"], "listing", None) is None
    _, v = listing.run_read(binding, x, "tok-dov", "view", "c9")  # a case the state does not hold
    assert isinstance(v["decide.decision"], Refusal)
    assert isinstance(
        listing.run_read(binding, x, "tok-dov", "view", "c1")[1]["decide.decision"], Permit
    )


def machine(consider_at, grants):
    base = game.work_queue(grants=frozenset(game_fx.GRANTS) | grants)
    decl = replace(base, actions=(*base.actions, processors.consider(at=consider_at)))
    floor = game_fx.Floor(verbose=False)
    floor.effect = lambda u: {} if u.action == "consider" else game_fx.Floor.effect(floor, u)
    return decl, Evaluator(game.board(floor, decl), **BASE)


def refusal_of(ev, x, who):
    _, v = ev.step(x, game_fx.ask(who, Act("consider", None, {"candidates": (Act("take", "c1"),)})))
    d = v["decide.decision"]
    return d.refusals[0][0] if isinstance(d, Refusal) else "permit"


def test_an_execute_not_granted_or_not_afforded_is_refused_like_any_action():
    """LR-26: considering is a knob; granted to the worker alone it is the reviewer's role check that refuses."""
    decl, ev = machine((None,), frozenset({("worker", "consider", "*")}))
    x = game_fx.x0({"c1": 0})
    assert refusal_of(ev, x, "ana") == "permit"
    assert refusal_of(ev, x, "cy") == "role check"  # not granted
    afforded_nowhere, ev2 = machine(("review",), frozenset({("worker", "consider", "*")}))
    assert refusal_of(ev2, x, "ana") == "state check"  # not afforded at no case
    # the seat view says the same: a knob of kind execute, live where the class affords it
    s = seats.seat_view(decl).of("worker", "queued")
    assert ("consider", "execute") in s.knobs and s.considering == ("consider",)
    assert seats.seat_view(decl).of("reviewer", "review").considering == ()
    assert seats.seat_view(afforded_nowhere).of("worker", "queued").considering_live == ()


# LR-36: a function of the class


def test_a_seats_view_is_identical_under_a_second_emulated_source():
    """LR-36: the view is the same whichever instance fills the slots (determinism, and two sources).

    The second source here is a second office with the other persistence mode; the example's full second
    binding (sensors and actuators rebound) is the binding unit U9's, and this test is to be extended there.
    """
    decl = letters.letters()
    first = letters.board(Office(verbose=True), decl)
    second = letters.board(Office(verbose=False), decl)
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
    assert "tests/logical/test_logical_seats.py" in text.split("### 7.4")[1].split("## 8.")[0]
    assert "from functional.examples import eligibility, game, letters" in text
    assert fx and game_fx  # the functional modules the record's script reads exist
