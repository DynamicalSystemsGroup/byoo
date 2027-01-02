"""The rules (WP42-W3, D-4): C-P2.2, C-P2.3, C-P2.4 and C-P2.9 on the base, with the assembly refusals of C-P2.1
and C-P2.10 (those clauses close in WP45) and base defect 24's guidance field.

Test support, named in the trace: the other parts' names C-P2.4 reads (roles, domain kinds and event kinds,
metrics, couplings) are built by hand as ``DeclaredNames`` until their units join the declaration; C-P2.3's cases
are hand-built positions, standing in for the cases WP45 holds.
"""

import dataclasses

import pytest
from base_minimal import WORLD

from byoo.assembly import assemble, check
from byoo.declared import AssemblyRefused, DeclaredNames
from byoo.game import Declaration
from byoo.rules import (
    STRENGTHS,
    Action,
    EventKind,
    Guidance,
    Lifecycle,
    Loop,
    Position,
    Rules,
    afforded,
    names_of,
    refusals_of,
)
from byoo.world import EventKind as WorldEventKind
from byoo.world import Kind, World

AICC = ("ask", "ingest", "conform", "confirm")
SEASON = Lifecycle("season", ("open", "closed"), Position("open", "ask", "waiting"))
START = Action(
    "start", (Position("open", "ask"), Position("closed")), (Guidance("MUST", "quota_left"),)
)
GOOD = Rules(
    blocks=(SEASON, Loop("open", AICC)),
    actions=(
        START,
        Action("harvest", (Position("open", "ingest"),), (Guidance("SHOULD", "stock_healthy"),)),
        Action("close", (Position("open"),), (Guidance("MAY", "weather_fair"),)),
    ),
    event_kinds=(EventKind("season_closed", ("by_place",)),),
    places=("close_early",),
)
NONE = DeclaredNames()
LISTED = "a collection is a tuple: rules (actions[0]."


def refused(rules, names=NONE):
    """The words of each refusal of `rules`, read against the other parts' `names`."""
    return [str(r) for r in refusals_of(rules, names)]


def declaring(rules, name="fishery"):
    """A declaration of `rules` with the least world model (the ACE: a game has both)."""
    return Declaration(name, world=WORLD, rules=rules)


def but(**changes):
    return dataclasses.replace(GOOD, **changes)


def test_the_rules_assemble_and_the_game_object_holds_them_with_their_names():
    game = assemble(declaring(GOOD))
    assert game.declaration.rules is GOOD
    assert game.names == DeclaredNames(
        stages=frozenset({"open", "closed"}),
        aicc=frozenset(AICC),
        actions=frozenset({"start", "harvest", "close"}),
        conditions=frozenset({"quota_left", "stock_healthy", "weather_fair"}),
        process_event_kinds=frozenset({"season_closed"}),
        places=frozenset({"close_early"}),
    )
    assert names_of(None) == {} and refused(None) == []
    assert hash(game) == hash(
        assemble(declaring(GOOD))
    )  # tuples only: the game holding the rules hashes


def test_c_p2_1_a_third_block_form_is_refused_at_assembly():
    with pytest.raises(AssemblyRefused) as caught:
        assemble(declaring(but(blocks=(*GOOD.blocks, ("tree", "of", "stages")))))
    assert [str(r) for r in caught.value.refusals] == [
        "a block is a lifecycle or an AICC loop (C-P2.1): rules (blocks[2])"
    ]


def test_c_p2_2_a_loop_outside_a_stage_and_a_lifecycle_inside_an_aicc_loop_are_each_refused_naming_it():
    outside = but(blocks=(SEASON, Loop("open", AICC), Loop("harbour", AICC)))
    assert refused(outside) == [
        "an AICC loop sits inside a lifecycle stage (C-P2.2): rules (harbour)"
    ]
    appeal = Lifecycle("appeal", ("filed", "heard"), Position("filed"))
    nested = but(blocks=(SEASON, Loop("open", ("ask", "ingest", appeal, "confirm"))))
    assert refused(nested) == [
        "no lifecycle sits inside a step: a nested procedure is two games (C-P2.2): rules (open, blocks[1].aicc[2])"
    ]
    a_stage = but(blocks=(SEASON, Loop("open", (*AICC, "closed"))))
    assert refused(a_stage) == ["an AICC step is not a stage (C-P2.2): rules (closed)"]


def test_c_p2_2_two_games_joined_by_a_guard_on_the_other_games_state_each_assemble():
    """A nested procedure is two games: the season's close waits on the survey game's state, named by a condition
    (what it reads is C-K2's entry)."""
    survey = Rules(
        blocks=(Lifecycle("survey", ("planned", "done"), Position("planned")),),
        actions=(Action("plan", (Position("planned"),)), Action("report", (Position("planned"),))),
        event_kinds=(EventKind("survey_reported", ("stock_estimate",)),),
    )
    joined = Action("close", (Position("open"),), (Guidance("MUST", "survey_done"),))
    assert check(declaring(survey, "survey")) == ()
    assert check(declaring(but(actions=(*GOOD.actions[:2], joined)))) == ()


def test_c_p2_3_a_case_position_is_a_stage_its_aicc_place_and_status_and_no_per_record_status_is_declared():
    assert [f.name for f in dataclasses.fields(Position)] == ["stage", "aicc", "status"]

    @dataclasses.dataclass(frozen=True)
    class RecordPosition(Position):
        record: str = "order-1"

    per_record = "a position's status is one name, its step's: no per-record status (C-P2.3)"
    exact = "a position is exactly a stage, a step and a status (C-P2.3)"
    for position, wanted in [
        (Position("open", "ingest", {"order-1": "draft", "order-2": "secret"}), per_record),
        (Position("open", None, "draft"), per_record),
        (RecordPosition("open", "ingest"), exact),
    ]:
        got = refused(but(actions=(START, Action("harvest", (position,)))))
        assert got == [f"{wanted}: rules (actions[1].afforded[0])"] and "secret" not in got[0]


def test_c_p2_3_cases_at_different_positions_report_each():
    """Three hand-built positions, one per case (test support for the cases WP45 holds): the rules afford at each
    its own actions."""
    cases = {
        "cove": Position("open", "ask", "waiting"),
        "bay": Position("open", "ingest"),
        "reef": Position("closed"),
    }
    assert {c: afforded(GOOD, p) for c, p in cases.items()} == {
        "cove": ("start", "close"),
        "bay": ("harvest", "close"),
        "reef": ("start",),
    }


def test_a_position_names_a_declared_stage_and_a_name_in_its_stages_aicc_loop():
    bad = Action("harvest", (Position("harbour"), Position("closed", "ask"), Position("open", 7)))
    assert refused(but(actions=(START, bad))) == [
        "a position names a declared stage: rules (harbour)",
        "a position's step is in its stage's AICC loop (C-P2.2): rules (closed, ask)",
        "a position's step is in its stage's AICC loop (C-P2.2): rules (open, actions[1].afforded[2].aicc)",
    ]


STOCK = Action("close", (Position("open"),), (Guidance("MUST", "stock"),))


@pytest.mark.parametrize(
    ("other", "word", "name", "rules"),
    [
        ("roles", "role", "warden", but(places=("warden",))),
        (
            "kinds",
            "domain kind",
            "stock",
            but(actions=(START, Action("stock", (Position("open"),)))),
        ),
        ("world_event_kinds", "domain event kind", "stock", but(event_kinds=(EventKind("stock"),))),
        ("metrics", "metric", "stock", but(event_kinds=(EventKind("season_closed", ("stock",)),))),
        (
            "metric_rules",
            "metric rule",
            "stock",
            but(blocks=(SEASON, Loop("open", (*AICC, "stock")))),
        ),
        ("couplings", "coupling", "stock", but(actions=(START, STOCK))),
    ],
)
def test_c_p2_4_a_role_kind_metric_or_other_parts_name_in_the_rules_is_refused_naming_it(
    other, word, name, rules
):
    """C-P2.4: each other part's name declared in the rules, in turn; the first is a deviation place with a role's
    name."""
    names = DeclaredNames(**{other: frozenset({"stock", "warden"})})
    assert refused(rules, names) == [f"the rules name no {word} (C-P2.4): rules ({name})"]
    assert refused(GOOD, names) == []


def test_c_p2_4_the_rules_forms_have_no_field_for_a_role_kind_metric_trigger_or_other_part():
    forms = (Position, Lifecycle, Loop, Guidance, Action, EventKind, Rules)
    fields = {f.name for form in forms for f in dataclasses.fields(form)}
    wanted = "stage aicc status name stages entry strength condition afforded guidance payload blocks actions"
    assert fields == {*wanted.split(), "event_kinds", "places"}


TRIGGERED = dataclasses.make_dataclass("Triggered", ["name", "payload", "trigger"], frozen=True)
"""An event kind carrying a trigger (the ledger's, C-K5), in place of the rules' form."""


def test_c_p2_9_c_p2_4_a_duplicate_event_kind_and_a_trigger_field_are_each_refused_naming_the_rules():
    twice = but(event_kinds=(EventKind("season_closed"), EventKind("season_closed", ("x", "x"))))
    assert refused(twice) == [
        "a declared name is declared once: rules (season_closed)",
        "a declared name is declared once: rules (x)",
    ]
    with pytest.raises(AssemblyRefused) as caught:
        assemble(declaring(but(event_kinds=(TRIGGERED("season_closed", (), "close"),))))
    assert [str(r) for r in caught.value.refusals] == [
        "an event kind is a name and a payload shape, with no trigger (C-P2.9): rules (event_kinds[0])"
    ]


def test_c_p1_4_a_world_kind_named_for_a_stage_of_the_rules_is_refused_through_check_naming_the_world_model():
    """C-P1.4 end to end: the stage is the rules' own, declared in the same declaration."""
    world = World("fishery", 1, (Kind("open", ("registry",), "read"),))
    assert [str(r) for r in check(Declaration("fishery", world=world, rules=GOOD))] == [
        "the world model names no stage: world model (open)",
        "the rules name no domain kind (C-P2.4): rules (open)",
    ]


def test_c_p2_4_a_world_kind_and_event_kind_clashing_with_a_place_and_an_event_kind_are_refused_by_both_parts():
    """C-P2.4 end to end through ``check``: each clash is refused under C-P1.4 and under C-P2.4 (the ACE)."""
    world = World(
        "fishery", 1, (Kind("stock", ("registry",), "read"),), (WorldEventKind("harvested"),)
    )
    rules = but(places=("stock",), event_kinds=(EventKind("harvested"),))
    assert [str(r) for r in check(Declaration("fishery", world=world, rules=rules))] == [
        "the world model names no deviation place: world model (stock)",
        "the world model names no process event kind: world model (harvested)",
        "the rules name no domain kind (C-P2.4): rules (stock)",
        "the rules name no domain event kind (C-P2.4): rules (harvested)",
    ]


def test_c_p2_10_a_lifecycles_entry_is_one_of_its_stages_and_affords_a_start_action():
    """The assembly refusals of C-P2.10 (the clause closes in WP45): the start action is an ordinary action afforded
    at the entry, with no form of its own."""
    elsewhere = Lifecycle("season", ("open", "closed"), Position("ledger"))
    other = Lifecycle("survey", ("planned",), Position("open"))
    no_start = Lifecycle("season", ("open", "closed"), Position("closed"))
    rules = but(blocks=(elsewhere, Loop("open", AICC)), actions=GOOD.actions[1:])
    assert refused(rules) == ["a position names a declared stage: rules (ledger)"]
    assert refused(but(blocks=(SEASON, other, Loop("open", AICC)))) == [
        "a lifecycle's entry is one of its stages (C-P2.10): rules (survey, open)"
    ]
    assert refused(but(blocks=(no_start, Loop("open", AICC)), actions=GOOD.actions[1:])) == [
        "a lifecycle's entry affords a start action (C-P2.10): rules (season, closed)"
    ]


def test_defect_24_each_action_carries_its_guidance_with_a_strength_and_an_unknown_strength_is_refused():
    every = tuple(Guidance(s, "quota_left") for s in STRENGTHS)
    assert STRENGTHS == ("MUST", "MUST NOT", "SHOULD", "SHOULD NOT", "MAY", "MAY NOT")
    rules = but(actions=(dataclasses.replace(START, guidance=every), *GOOD.actions[1:]))
    assert assemble(declaring(rules)).declaration.rules.actions[0].guidance == every
    bad = (Guidance("SHALL", "quota_left"), Guidance("MUST", ""), ("MUST", "quota_left"))
    assert refused(but(actions=(dataclasses.replace(START, guidance=bad),))) == [
        f"a guidance's strength is {', '.join(STRENGTHS[:-1])} or MAY NOT (C-P2.5): rules (actions[0].guidance[0])",
        "a declared name is exact text: rules (actions[0].guidance[1].condition)",
        "guidance is a strength and the condition it names (C-P2.5): rules (actions[0].guidance[2])",
    ]


def test_c_p2_1_rules_with_no_lifecycle_are_refused_naming_the_part():
    assert refused(Rules(())) == ["the rules declare a lifecycle (C-P2.1): rules"]
    assert refused(Rules((), actions=list(GOOD.actions))) == [
        "the rules declare a lifecycle (C-P2.1): rules",
        "a collection is a tuple: rules (actions)",
    ]


def test_c_p2_10_an_entry_at_a_stage_holding_an_aicc_loop_names_a_place_in_it():
    entry = Lifecycle("season", ("open", "closed"), Position("open"))
    assert refused(but(blocks=(entry, Loop("open", AICC)))) == [
        "a lifecycle's entry names a step of its stage's AICC loop (C-P2.10): rules (season, open)"
    ]


def test_c_p2_9_an_event_kind_is_named_apart_from_every_other_name_of_the_rules():
    kinds = (
        EventKind("harvest"),
        EventKind("open"),
        EventKind("quota_left"),
        EventKind("close_early"),
        EventKind("season"),
        EventKind("ask"),
    )
    assert refused(but(event_kinds=kinds)) == [
        "a declared name is declared once: rules (harvest)",
        "a declared name is declared once: rules (open)",
        "a declared name is declared once: rules (quota_left)",
        "a declared name is declared once: rules (close_early)",
        "a declared name is declared once: rules (season)",
        "a declared name is declared once: rules (ask)",
    ]


def test_c_p2_1_an_empty_block_is_refused():
    assert refused(but(blocks=(*GOOD.blocks, Loop("open", ())))) == [
        "a block has stages or steps (C-P2.1): rules (blocks[2])"
    ]
    assert refused(
        but(blocks=(SEASON, Lifecycle("harbour", (), Position("open")), GOOD.blocks[1]))
    ) == [
        "a block has stages or steps (C-P2.1): rules (blocks[1])",
        "a lifecycle's entry is one of its stages (C-P2.10): rules (harbour, open)",
    ]


def test_a_stage_an_aicc_name_or_a_lifecycle_name_declared_twice_or_a_lifecycle_named_for_a_role_is_refused():
    again = Lifecycle("season", ("closed", "survey"), Position("survey"))
    rules = but(blocks=(SEASON, again, Loop("open", AICC), Loop("open", ("ask",))))
    assert refused(rules) == [
        "a declared name is declared once: rules (season)",
        "a declared name is declared once: rules (closed)",
        "a declared name is declared once: rules (ask)",
        "a lifecycle's entry affords a start action (C-P2.10): rules (season, survey)",
    ]
    roles = DeclaredNames(roles=frozenset({"season"}))
    assert refused(GOOD, roles) == ["the rules name no role (C-P2.4): rules (season)"]


@pytest.mark.parametrize(
    ("rules", "wanted"),
    [
        ("rules", "the rules are declared in the rules' form: rules"),
        (Rules(blocks="season"), "a collection is a tuple: rules (blocks)"),
        (but(places=["close_early"]), "names are a tuple: rules (places)"),
        (Rules(list(GOOD.blocks)), "a collection is a tuple: rules (blocks)"),
        (but(event_kinds=list(GOOD.event_kinds)), "a collection is a tuple: rules (event_kinds)"),
        (
            but(actions=(Action("start", list(START.afforded)), *GOOD.actions[1:])),
            LISTED + "afforded)",
        ),
        (
            but(actions=(Action("start", START.afforded, [*START.guidance]), *GOOD.actions[1:])),
            LISTED + "guidance)",
        ),
        (
            type("Subrules", (Rules,), {})(GOOD.blocks),
            "the rules are declared in the rules' form: rules",
        ),
        (
            but(actions=(*GOOD.actions, "close")),
            "an action is declared in the rules' form: rules (actions[3])",
        ),
        (
            but(event_kinds=(EventKind(10**400),)),
            "a declared name is exact text: rules (event_kinds[0].name)",
        ),
    ],
)
def test_a_malformed_part_of_the_rules_is_refused_never_raised_nor_shown(rules, wanted):
    assert [str(r) for r in check(declaring(rules))] == [wanted]


def test_every_refusal_of_the_rules_is_reported_at_once_and_no_value_is_shown():
    rules = Rules(
        blocks=(
            Lifecycle("season", ("open", "open"), Position("open")),
            ["secret"],
            Loop(["secret"], ("ask",)),
        ),
        actions=(
            Action("harvest", (Position("open"), Position("open", None, "secret"))),
            Action("harvest"),
        ),
        places=(10**400,),
    )
    got = [str(r) for r in refusals_of(rules, NONE)]
    assert got == [
        "a block is a lifecycle or an AICC loop (C-P2.1): rules (blocks[1])",
        "a declared name is declared once: rules (open)",
        "an AICC loop sits inside a lifecycle stage (C-P2.2): rules (blocks[2].stage)",
        "a position's status is one name, its step's: no per-record status (C-P2.3): rules (actions[0].afforded[1])",
        "a declared name is declared once: rules (harvest)",
        "a declared name is exact text: rules (places[0])",
    ]
    assert "secret" not in "\n".join(got) and "1000" not in "".join(got)
