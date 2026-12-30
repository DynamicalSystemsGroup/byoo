"""The logical core: the FA-1 resolution, the board's classification and the boundaries' assignment (WP14d-U6a).

R-4 (the resolution is the functional one plus FA-1's additions list, and nothing else), R-1 (each block
classified once, consistent with its tier), R-5 (each bound block, port and store at one boundary, and the
never-cross statements that are structure), R-12 (the resolution translates and passes gds-core).
"""

from __future__ import annotations

from collections import Counter

import pytest
from functional import byoo, influence
from functional.gds_bridge import build, verify
from functional.model import Role, Tier, UnfedInputError
from logical import board, resolution

RESOLUTION = resolution.RESOLUTION

# Mis-declarations (a port of the wrong type, a wire to a missing port, a tier that does not match) are caught
# at import by functional.model's validation of the blocks and the resolution, so the tests here pin which, not that.


def ends(w):
    return (w.source.name, w.source_port, w.target.name, w.target_port, w.coupling)


def ports(b):
    return [(p.name, p.type) for p in (*b.inputs, *b.outputs)]


def into(name):
    return [w for w in RESOLUTION.wires if w.target.name == name]


def out_of(name):
    return [w for w in (*RESOLUTION.wires, *RESOLUTION.cross) if w.source.name == name]


def holders(t):
    """The names of the blocks with a port whose type is ``t`` or a subtype."""
    return {b.name for b in RESOLUTION.blocks for _, p in ports(b) if issubclass(p, t)}


# R-4 and R-12: the resolution.


def test_the_resolution_has_exactly_the_functional_blocks():
    assert [(b.name, b.role, b.tier) for b in RESOLUTION.blocks] == [
        (b.name, b.role, b.tier) for b in byoo.RESOLUTION.blocks
    ]
    assert len(RESOLUTION.blocks) == 20


def test_the_wires_are_the_functional_ones_plus_w54_and_w55_and_w25_w26_uncoupled():
    old, new = {ends(w) for w in byoo.RESOLUTION.wires}, {ends(w) for w in RESOLUTION.wires}
    added = {k: ends(resolution.WIRES[k]) for k in ("W-54", "W-55")}
    freed = {k: ends(byoo.WIRES[k]) for k in resolution.EXECUTE_WIRES}
    assert new - old == {*added.values(), *(e[:4] + (None,) for e in freed.values())}
    assert old - new == set(freed.values())
    assert added["W-54"] == ("metric evaluation", "processed", "reply", "processed", None)
    assert added["W-55"] == ("metric evaluation", "processed", "raise events", "processed", None)
    assert freed["W-25"][:4] == ("observation", "positions", "measure inputs", "positions")
    assert freed["W-26"][:4] == ("observation", "observation", "measure inputs", "observation")
    assert [ends(w) for w in RESOLUTION.cross] == [ends(w) for w in byoo.RESOLUTION.cross]
    assert len(RESOLUTION.wires) == len(byoo.RESOLUTION.wires) + 2


def test_cl5_is_a_closed_loop_link_from_listing_evaluation_to_reply_at_the_same_index():
    cl5 = resolution.LINKS["CL-5"]
    assert (cl5.source, cl5.source_port, cl5.target, cl5.target_port) == (
        "listing evaluation",
        "listing",
        "reply",
        "listing",
    )
    assert cl5.type == "Listing" and cl5.lag == influence.SAME
    assert set(resolution.LINKS) - set(influence.WIRING) == {"W-54", "W-55", "CL-5"}
    assert cl5.source in influence.LOOP_BLOCKS and cl5.source not in {
        b.name for b in RESOLUTION.blocks
    }
    assert not into("reply") or all(w.target_port != "listing" for w in into("reply"))


def test_links_w54_w55_and_cl5_are_the_literal_wires_of_fa1():
    got = {
        k: (l.source, l.source_port, l.target, l.target_port, l.type, l.lag)
        for k, l in resolution.LINKS.items()
        if k in ("W-54", "W-55", "CL-5")
    }
    assert got == {
        "W-54": (
            "metric evaluation",
            "processed",
            "reply",
            "processed",
            "Processed",
            influence.SAME,
        ),
        "W-55": (
            "metric evaluation",
            "processed",
            "raise events",
            "processed",
            "Processed",
            influence.SAME,
        ),
        "CL-5": ("listing evaluation", "listing", "reply", "listing", "Listing", influence.SAME),
    }
    assert resolution.LINKS["W-54"].coupling is None and resolution.LINKS["W-55"].coupling is None


def test_the_arcs_are_the_functional_ones_plus_fa1s_three_and_the_tables_agree():
    old, new = influence.ARCS, resolution.ARCS
    assert (len(old), len(new)) == (61, 63)

    def key(a):
        return (a.source, a.target)

    added = [a for a in new if key(a) not in {key(b) for b in old}]
    assert {key(a): [p.wires for p in a.paths] for a in added} == {
        ("N-15", "N-26"): [("W-54",)],
        ("N-5", "N-26"): [("CL-5",)],
    }
    assert all(a.lag == influence.SAME for a in added)
    old_by = {key(a): a for a in old}
    changed = {key(a) for a in new if key(a) in old_by and a != old_by[key(a)]}
    assert changed == {("N-15", "N-22")}
    arc = next(a for a in new if key(a) == ("N-15", "N-22"))
    assert [p.wires for p in arc.paths] == [("W-31",), ("W-55",)]
    assert resolution.NODES["N-15"].ports == (*influence.NODES["N-15"].ports, "processed")
    assert {k: v for k, v in resolution.NODES.items() if k != "N-15"} == {
        k: v for k, v in influence.NODES.items() if k != "N-15"
    }
    assert (
        influence.problems(nodes=resolution.NODES, arcs=resolution.ARCS, links=resolution.LINKS)
        == []
    )


def test_the_types_are_the_functional_ones_plus_the_new_and_the_widened():
    old = {t for b in byoo.RESOLUTION.blocks for _, t in ports(b)}
    new = {t for b in RESOLUTION.blocks for _, t in ports(b)}
    assert new - old == set(resolution.NEW_TYPES)
    assert old - new == set(resolution.WIDENED)
    for wide, narrow in resolution.WIDENED.items():
        assert issubclass(narrow, wide) and narrow.tier is wide.tier
    assert resolution.Processed.tier is Tier.ABSTRACT and resolution.Listing.tier is Tier.ABSTRACT
    assert resolution.OracleOutput.tier is Tier.CONCRETE
    assert set(resolution.TYPES) == new


def test_the_new_ports_are_those_of_fa1_and_no_others():
    def named(s):
        return {(b.name, p, t.__name__) for b in s.blocks for p, t in ports(b)}

    gained = named(RESOLUTION) - named(byoo.RESOLUTION)
    assert {(b, p) for b, p, _ in gained if p in ("processed", "listing")} == {
        ("metric evaluation", "processed"),
        ("raise events", "processed"),
        ("reply", "processed"),
        ("reply", "listing"),
    }
    assert {b for b, _, _ in gained} == {
        "measure inputs",
        "oracle calls",
        "metric evaluation",
        "raise events",
        "reply",
    }


def test_the_fa1_resolution_passes_gds_core():
    verdict = verify(*build(RESOLUTION))
    assert verdict.ok, verdict.failures
    assert [f.check_id for f in verdict.warnings] == list(byoo.EXPECTED_WARNINGS)


def test_the_full_game_reduces_to_the_resolution_and_reply_listing_is_loop_fed():
    reduced = resolution.full().reduce()
    assert {ends(w) for w in reduced.wires} == {ends(w) for w in RESOLUTION.wires}
    assert resolution.LOOP_FED == {("reply", "listing")}
    with pytest.raises(UnfedInputError):  # functional's reduction cannot null-fill it
        super(resolution.LoopBinding, resolution.full()).reduce()


def test_w25_and_w26_stay_with_an_execute_where_c_k3_and_c_k4_are_null_and_w54_w55_with_them():
    with_exec = {ends(w)[:4] for w in resolution.minimal(execute=True).reduce().wires}
    for k in ("W-25", "W-26", "W-54", "W-55"):
        assert ends(resolution.WIRES[k])[:4] in with_exec
    without = {ends(w)[:4] for w in resolution.minimal().reduce().wires}
    assert not {ends(resolution.WIRES[k])[:4] for k in ("W-25", "W-26", "W-54", "W-55")} & without
    assert resolution.minimal(execute=True).filling.folded == {
        "role assignment",
        "role check",
        "rule check",
    }


# R-1: the board.


def test_every_block_is_classified_exactly_once():
    assert len(board.ROWS) == len(set(board.ROWS)) == 20
    assert list(board.ROWS) == [b.name for b in RESOLUTION.blocks]
    assert {e.classification for e in board.BOARD.values()} <= set(board.CLASSIFICATIONS)
    assert {e.kind for e in board.BOARD.values()} <= {"none", *board.KINDS}


def test_each_classification_is_consistent_with_the_blocks_tier():
    for b in RESOLUTION.blocks:
        e = board.BOARD[b.name]
        assert e.tier == b.tier.value, b.name
        match b.tier:
            case Tier.ABSTRACT:
                assert (e.classification, e.kind) == ("soldered", "none"), b.name
            case Tier.BOUND:
                assert e.classification == "slot" and e.kind in board.KINDS, b.name
                assert e.kind != "function", b.name
            case Tier.CONCRETE:
                assert (e.classification, e.kind) in {
                    ("component", "none"),
                    ("slot", "function"),
                }, b.name


def test_the_kinds_are_the_boards_six():
    assert board.KINDS == ("function", "sensor", "actuator", "oracle", "custodian", "unassigned")
    assert Counter(e.classification for e in board.BOARD.values()) == {
        "slot": 11,
        "component": 7,
        "soldered": 2,
    }


# R-5: the boundaries.


def test_every_bound_block_port_and_store_is_at_exactly_one_boundary():
    assert len(board.ITEMS) == len({i["item"] for i in board.ITEMS})
    assert {i["boundary"] for i in board.ITEMS} <= set(board.BOUNDARIES)
    bound = [b for b in RESOLUTION.blocks if b.tier is Tier.BOUND]
    for b in bound:
        assert board.BOUNDARY[b.name]
        for name, _ in ports(b):
            assert board.BOUNDARY[f"{b.name}.{name}"], (b.name, name)
    items = {i["item"]: i["kind"] for i in board.ITEMS}
    listed = {
        k for k, v in items.items() if v == "port" and k.split(".")[0] in {b.name for b in bound}
    }
    assert listed == {f"{b.name}.{n}" for b in bound for n, _ in ports(b)}
    assert {k for k, v in items.items() if v == "block"} == {
        *(b.name for b in bound),
        "listing evaluation",
    }
    assert sum(v == "store" for v in items.values()) == 6
    assert {k for k in items if k.startswith("reply.")} == {"reply.processed", "reply.listing"}


BLOCK_BOUNDARY = {
    "request": "players",
    "disturbance input": "world",
    "observation": "world",
    "actuate": "world",
    "identify": "custodian",
    "oracle calls": "custodian",
    "verbose persistence": "custodian",
    "ledger pipeline": "custodian",
}
BOUND_KINDS = {
    "request": "unassigned",
    "disturbance input": "unassigned",
    "observation": "sensor",
    "actuate": "actuator",
    "oracle calls": "oracle",
    "identify": "custodian",
    "verbose persistence": "custodian",
    "ledger pipeline": "custodian",
}
FUNCTION_SLOTS = {"state check", "metric evaluation", "advance"}


def test_each_bound_block_and_port_is_at_its_own_boundary_and_listing_evaluation_at_players():
    assert BLOCK_BOUNDARY.keys() == {b.name for b in RESOLUTION.blocks if b.tier is Tier.BOUND}
    for b in RESOLUTION.blocks:
        if b.name in BLOCK_BOUNDARY:
            assert board.BOUNDARY[b.name] == BLOCK_BOUNDARY[b.name], b.name
            for n, _ in ports(b):
                assert board.BOUNDARY[f"{b.name}.{n}"] == BLOCK_BOUNDARY[b.name], (b.name, n)
    assert board.BOUNDARY["listing evaluation"] == "players"
    assert board.BOUNDARY["reply.processed"] == board.BOUNDARY["reply.listing"] == "players"


def test_the_boards_kinds_are_the_expected_ones_block_by_block():
    assert {n: board.BOARD[n].kind for n in BOUND_KINDS} == BOUND_KINDS
    assert {n for n, e in board.BOARD.items() if e.kind == "function"} == FUNCTION_SLOTS
    assert {n for n, e in board.BOARD.items() if e.kind == "none"} == {
        n for n, e in board.BOARD.items() if e.classification != "slot"
    }
    assert {n for n, e in board.BOARD.items() if e.classification == "slot"} == {
        *BOUND_KINDS,
        *FUNCTION_SLOTS,
    }


def test_no_item_of_a_concrete_or_abstract_block_has_a_boundary_but_the_two_reply_ports():
    inner = {b.name for b in RESOLUTION.blocks if b.tier is not Tier.BOUND}
    assert {k for k in board.BOUNDARY if k.split(".")[0] in inner} == {
        "reply.processed",
        "reply.listing",
    }


# The never-cross statements that are structure (boundaries.md sections 2 to 5).


def test_o1_k3_only_request_and_identify_have_a_credential_port_and_nothing_carries_one_out():
    cred = byoo.Credential
    assert holders(cred) == {"request", "identify"}
    assert [ends(w)[:4] for w in RESOLUTION.wires if issubclass(w.source_type, cred)] == [
        ("request", "credential", "identify", "credential")
    ]
    for t in (
        byoo.Result,
        byoo.Events,
        byoo.Payloads,
        byoo.Entries,
        resolution.ReplyResult,
        resolution.Processed,
    ):
        assert not issubclass(t, cred) and not issubclass(cred, t)


def test_o2_the_role_check_reads_no_actor():
    rc = next(b for b in RESOLUTION.blocks if b.name == "role check")
    assert {p.name for p in rc.inputs} == {"move", "roles", "positions"}
    assert not any(issubclass(p.type, byoo.Actor) for p in rc.inputs)


def test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify():
    assert {w.target.name for w in out_of("request")} == {"identify", "intake"}
    assert not into("request") and not [w for w in RESOLUTION.cross if w.target.name == "request"]
    assert not [
        w
        for w in RESOLUTION.wires
        if w.source.name in {"request", "identify"} and w.target.name == "actuate"
    ]
    world_ports = {
        (w.target.name, w.target_port) for w in RESOLUTION.cross if w.target.name != "intake"
    }
    assert ("observation", "world") in world_ports and not [
        w
        for w in (*RESOLUTION.wires, *RESOLUTION.cross)
        if w.source.name == "request" and w.target_port == "world"
    ]


def test_o5_reply_processed_is_fed_by_metric_evaluation_alone_and_decide_takes_no_processed():
    fed = [ends(w)[:4] for w in into("reply") if w.target_port == "processed"]
    assert fed == [("metric evaluation", "processed", "reply", "processed")]
    assert "decide" not in holders(resolution.Processed)
    assert holders(resolution.Processed) == {"metric evaluation", "raise events", "reply"}


def test_o6_w4_k4_no_prediction_reaches_decide_actuate_or_advance_or_the_world_as_an_assessment():
    for w in RESOLUTION.wires:
        if issubclass(w.source_type, (byoo.Estimate, resolution.Processed)):
            assert w.target.name not in {"decide", "actuate", "advance", "observation"}, ends(w)
    assert not [
        w
        for w in RESOLUTION.wires
        if w.source.name in {"metric evaluation", "oracle calls"}
        and w.target.name in {"observation", "actuate"}
    ]
    assert {w.target.name for w in out_of("metric evaluation")} == {
        "rule check",
        "decide",
        "raise events",
        "reply",
    }


def test_w1_only_observation_and_actuate_have_a_world_port():
    assert holders(byoo.World) == {"observation", "actuate"}


def test_w2_the_disturbance_enters_actuate_alone():
    assert [ends(w)[:4] for w in out_of("disturbance input")] == [
        ("disturbance input", "disturbance", "actuate", "disturbance")
    ]


def test_w3_actuate_is_reached_by_a_decision_from_decide_alone():
    assert [
        (w.source.name, w.source_port) for w in into("actuate") if w.target_port == "decision"
    ] == [("decide", "decision")]
    assert [
        b.name
        for b in RESOLUTION.blocks
        if any(issubclass(t, byoo.Decision) for n, t in [(p.name, p.type) for p in b.outputs])
    ] == ["decide"]


def test_w5_only_advance_outputs_the_held_state_and_observation_last_feeds_only_a_check():
    assert {
        b.name for b in RESOLUTION.blocks for p in b.outputs if issubclass(p.type, byoo.Held)
    } == {"advance"}
    assert {w.target.name for w in out_of("observation") if w.source_port == "last"} == {
        "state check"
    }


def test_c2_k1_k2_o7_the_persisting_blocks_feed_nothing_and_no_control_action_feeds_a_check():
    for name in ("verbose persistence", "ledger pipeline"):
        assert not out_of(name)
    roles = {b.name: b.role for b in RESOLUTION.blocks}
    for w in (*RESOLUTION.wires, *RESOLUTION.cross):
        if roles[w.source.name] is Role.CONTROL:
            assert roles[w.target.name] is Role.CONTROL, ends(w)
    assert {w.source.name for w in into("reply")} == {"decide", "actuate", "metric evaluation"}
    for b in RESOLUTION.blocks:
        assert not any(p.type is byoo.Entries for p in b.inputs)


def test_k1_decide_is_fed_by_the_checks_and_the_metrics_alone():
    assert {w.source.name for w in into("decide")} == {
        "intake",
        "identify",
        "role check",
        "state check",
        "rule check",
        "metric evaluation",
    }
