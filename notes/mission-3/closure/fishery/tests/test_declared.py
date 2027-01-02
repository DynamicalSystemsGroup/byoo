"""WP36-E1c: the two blocks, the kinds of fact, a deviation's record and identity-less repeats; each
test names its clause.

Three runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``): the blocks sequence on the carrier under E1b's ledger slot and under an
empty one, and two identity-less calls in one batch under a count rule. The refusals at assembly run in
process, as the closure's "working" bullet allows; here they stand beside the declaration.
"""

import dataclasses
import json

import declared as dc
import ledger as lg
import pytest

ap, d = dc.ap, dc.d


@pytest.fixture(scope="module")
def blocks():
    """The blocks sequence through the node under E1b's slot: base, node rows, lines, the app."""
    return dc.on_carrier(dc.SLOTTED, dc.SEQUENCE)


@pytest.fixture(scope="module")
def bare():
    """The same sequence under a ledger slot that names nothing."""
    return dc.on_carrier(dc.BARE, dc.SEQUENCE)


def outcomes(node):
    return [o for o, _, _ in node]


def test_c_p2_1_c_p2_10_starts_re_entry_and_a_repeated_loop_through_the_node(blocks):
    """A start action creates its case at the lifecycle's entry, and refused for the role creates
    none; on a held case it is an ordinary action, neither granted nor afforded while open, and on a
    closed case re-entering the open stage; the AICC loop's steps repeat, with no final stage; three
    cases end at three positions (C-P2.3). C-P2.1's three stages are not run: the season has two."""
    base, node, _, app = blocks
    got = outcomes(node)
    assert base == got
    assert got[0][2:] == ["applied", 0, "open/ask"]
    assert got[1][1] == [[["not permissible to the role"], ["open_season"]]] and got[1][4] is None
    steps = ["open/ingest", "open/conform", "open/confirm", "open/ask", "open/ingest"]
    assert [o[4] for o in got[3:8]] == steps
    assert got[8][1] == [
        [["not permissible to the role"], ["open_season"]],  # no grant at the open stage
        [["not afforded"], ["open_season"]],
    ]
    assert got[8][4] == "open/ingest"
    assert [o[4] for o in got[9:11]] == ["closed", "open/ask"]
    held = app.run.x["held"].sigma
    assert got[14][:3] == ["admitted", [], "applied"] and got[14][4] == "open/ask"
    assert {c: held[c] for c in d.CASES} == {
        "bay": dc.Pos("open", "ingest"),
        "cove": dc.Pos("closed"),
        "shoal": dc.Pos("open", "ask"),
    }


@pytest.mark.parametrize(
    ("planted", "says"),
    [
        ((*dc.BLOCKS, "statechart"), "a third block form"),
        ((dc.BLOCKS[0], dc.Loop(None, dc.STEPS)), "outside a stage"),
        ((dc.BLOCKS[0], dc.Loop("landing", dc.STEPS)), "outside a stage"),
        ((dataclasses.replace(dc.BLOCKS[0], inside="ask"), dc.BLOCKS[1]), "inside the step"),
        ((dc.BLOCKS[0], dc.Loop("open", ("ask", "closed"))), "is not a stage"),
        ((dataclasses.replace(dc.BLOCKS[0], stages=("open",)), dc.BLOCKS[1]), "in no lifecycle"),
        ((dataclasses.replace(dc.BLOCKS[0], entry="closed"), dc.BLOCKS[1]), "at the entry"),
        (None, "malformed"),
        ((dc.Lifecycle("season", "open", "open"),), "malformed"),
        ((dataclasses.replace(dc.BLOCKS[0], stages=()), dc.BLOCKS[1]), "no stages or steps"),
        ((dc.BLOCKS[0], dc.Loop("open", ())), "no stages or steps"),
    ],
)
def test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly(planted, says):
    """Stand-in beside the declaration (no block form in ``spec/``: S2 F2 (c))."""
    dc.check_blocks(dc.shaped(d.extended()))  # the fishery's two blocks assemble
    with pytest.raises(ValueError, match=says):
        dc.check_blocks(dc.shaped(d.extended()), planted)


@pytest.mark.parametrize("tau", [lambda a, at, p: p["stage"], lambda a, at, p: 1 / 0])
def test_c_p2_10_a_start_action_whose_position_map_fails_is_refused_at_assembly(tau):
    """The 09:55 rule: a position map that reads a parameter or raises is refused, never a crash."""
    decl = dataclasses.replace(dc.shaped(d.extended()), tau=tau)
    with pytest.raises(ValueError, match="the start action 'open_season'"):
        dc.check_blocks(decl)


def kind(name, **changed):
    return dataclasses.replace(next(k for k in dc.WORLD.kinds if k.name == name), **changed)


def world(*kinds, **changed):
    names = {k.name for k in kinds}
    rest = tuple(k for k in dc.WORLD.kinds if k.name not in names)
    return dataclasses.replace(dc.WORLD, kinds=(*rest, *kinds), **changed)


@pytest.mark.parametrize(
    ("planted", "says"),
    [
        (world(kind("stock", authority=())), "'stock' names 0 authorities"),
        (world(kind("stock", authority=("registry", "sonar"))), "'stock' names 2 authorities"),
        (world(kind("catch", refused=None)), "'catch' declares no refused-confirm status"),
        (world(kind("catch", refused="dropped")), "'catch' declares no refused-confirm status"),
        (world(kind("headroom", derived_from=())), "derived with no inputs"),
        (world(kind("headroom", does="write", refused="deferred")), "derived but declared 'write'"),
        (world(kind("headroom", does="read")), "derived but declared 'read'"),
        (world(kind("headroom", derived_from=("tide",))), "undeclared"),
        (world(kind("stock", does="record")), "does 'record'"),
        (world(kind("stock"), kind("stock")), "two kinds named 'stock'"),
        (dataclasses.replace(dc.WORLD, kinds=dc.WORLD.kinds[1:]), "'stock' names no authority"),
        (world(version=None), "no comparable version"),
        (world(version="1"), "no comparable version"),
        (world(version=True), "no comparable version"),
        (world(version=()), "no comparable version"),
        (dataclasses.replace(dc.WORLD, kinds=None), "malformed"),
        (
            dataclasses.replace(dc.WORLD, kinds=iter(world(kind("stock", authority=())).kinds)),
            "0 auth",
        ),
    ],
)
def test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly(planted, says):
    """Stand-in beside the declaration (``GameDeclaration`` has no kinds of fact: S1 F2)."""
    with pytest.raises(ValueError, match=says):
        dc.check_world(planted, d.extended())


@pytest.mark.parametrize("status", dc.STATUSES)
def test_c_p1_3_c_p1_6_each_status_assembles_and_two_versions_report_each(status):
    """Each of the three statuses assembles; the world model at versions 1 and 2 reports each, and
    version 1 is the one E4's entries record through the node (``test_ledger.py``, WP37-N1)."""
    for v in (1, 2):
        assert dc.check_world(world(kind("catch", refused=status), version=v), d.extended()) == v
    assert lg.VERSIONS[dc.WORLD.name] == str(dc.WORLD.version)
    assert dc.check_world(dataclasses.replace(dc.WORLD, kinds=iter(dc.WORLD.kinds)), d.extended())


def test_c_p4_1_c_p2_7_a_declared_deviation_is_logged_whatever_the_slot_through_the_node(
    blocks, bare
):
    """A deviation at a declared place, with a rationale, by the granted role: admitted and logged as
    a base event, under E1b's slot, which names no trigger for it, and under an empty slot, which then
    logs nothing else (C-K5.6, C-B5.18). By a role not granted the place, or with no rationale:
    refused, and no deviation logged. Stand-in: no deviation in ``spec/`` (E1c-G1)."""
    for _, node, _, app in (blocks, bare):
        got = outcomes(node)
        assert got[11][1] == [[["not permissible to the role"], ["close_early"]]]
        assert got[12][1] == [[["not admissible"], ["close_early"]]]
        assert got[13][:3] == ["admitted", [], "applied"] and got[13][4] == "closed"
        (z,) = [z for z in app.run.ledger if z.env.kind == "deviation"]
        assert (z.env.case, z.env.provenance, z.env.actor.subject) == (
            "cove",
            "deviation",
            f"{ap.ISSUER}#warden",
        )
        assert z.payload == {"place": "close_early", "rationale": "storm warning"}
    kinds = {z.env.kind for z in blocks[3].run.ledger}
    assert kinds == {"landed", "refusal", "deviation"} and len(bare[3].run.ledger) == 1
    assert blocks[0] == outcomes(blocks[1]) and bare[0] == outcomes(bare[1])


def ledgered(steps, slot=(ap.LEDGER, ap.EVENTS)):
    """``steps`` in process on E1c's run under ``slot``: the outcomes and the run's ledger's kinds."""
    made = []
    game = dataclasses.replace(dc.SLOTTED, run=lambda: made.append(dc.run(slot)) or made[-1])
    rows = ap.actors.on_base(game, steps, ap.CREDENTIAL)
    return rows, [z.env.kind for z in made[0].ledger]


def test_c_p4_1_a_slot_naming_the_deviation_logs_it_once():
    """In process: a slot that names the base's deviation event directly (C-P4.2) logs it once."""
    slot = ((*ap.LEDGER, ap.LogRule("deviation", "ledger")), ap.EVENTS)
    assert ledgered(dc.SEQUENCE, slot)[1].count("deviation") == 1


def test_c_p2_7_c_b5_26_a_blank_rationale_is_refused_and_a_repeat_is_logged_once():
    """In process: a rationale of spaces is none (not admissible); a deviation repeated under its
    identity returns the first move's state and logs no second deviation."""
    said = {"case": "cove", "params": {"rationale": "storm warning"}, "identity": "d1"}
    steps = [("open_season", {"case": "cove"}), ("close_early", said), ("close_early", said)]
    blank = ("close_early", {"case": "cove", "params": {"rationale": "  "}})
    rows, kinds = ledgered([steps[0], blank, *steps[1:]])
    assert rows[1][1] == [[["not admissible"], ["close_early"]]]
    assert rows[2][:3] == rows[3][:3] == ["admitted", [], "applied"]
    assert kinds.count("deviation") == 1


@pytest.mark.parametrize(
    ("grants", "says"),
    [
        (frozenset(), "'close_early' has no role granted"),
        (None, "malformed"),
        (frozenset({("warden", "close_early")}), "malformed"),
    ],
)
def test_c_k1_6_a_deviation_place_with_no_grant_is_refused_at_assembly(grants, says):
    decl = dc.shaped(d.extended())
    dc.check_places(decl)
    bare = decl.roles.grants - {g for g in decl.roles.grants if g[1] == "close_early"}
    roles = dataclasses.replace(decl.roles, grants=bare if grants == frozenset() else grants)
    with pytest.raises(ValueError, match=says):
        dc.check_places(dataclasses.replace(decl, roles=roles))


def test_c_b5_26_two_identity_less_calls_sent_while_the_first_waits_are_two_moves_through_the_node():
    """Gap 5 with WP35's M1: two byte-identical harvests with no identity, sent in one group under a
    count of three, the first pooled while the second arrives: entry gives each its own nonce, so the
    node proposes both and resolves them as two moves, n 1 and n 2, as the base does (G-T2, F-2)."""
    base, node, late, groups = dc.repeated()
    (group,) = groups
    sent = [txs[-1] for _, txs in group]
    assert sent[1] != sent[2] and not late and group[1][0] == group[2][0]
    bare = [{k: v for k, v in json.loads(s)["request"].items() if k not in dc.STAMP} for s in sent]
    assert bare[1] == bare[2] and bare[1]["identity"] is None
    assert base == [o for o, _, _ in node]
    assert [o[2:4] for o, _, _ in node[1:]] == [["applied", 1], ["applied", 2]]
    assert len({h for _, h, _ in node}) == 1 and [s for _, _, s in node] == [0, 1, 2]
