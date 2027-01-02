"""WP36-E2: the estimate from the move's update, the coupling slot and the playbook slot; each test
names its clause or carried item.

Three runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``): the potential and the couplings on the carrier, the plays as queries.
Three tests need no node: ``spec/``'s estimate (G1) and the two slots' refusals at assembly.
"""

import dataclasses
from types import SimpleNamespace

import pytest
import slots as s
from functional import base as ex
from logical.declarations import Coupling, Play

ap, d = s.ap, s.d
REFUSED = [["improvement rule broken"]]


def outcomes(node):
    return [o for o, _, _ in node]


@pytest.fixture(scope="module")
def potential():
    return s.on_carrier(s.ESTIMATED, s.SEQUENCES["potential"], ap.GAME)


@pytest.fixture(scope="module")
def plays():
    return s.listed(s.PLAYED, s.SEQUENCES["plays"])


def test_g1_spec_s_estimate_gives_an_update_move_no_change():
    """The stand-in's reason (E1a-G1, C-K3.6): on ``spec/``'s estimate the harvest that takes the bay
    under the floor is admitted, and the restock that brings it back is refused by the fourth form."""
    zero = ap.actors.on_base(s.ZERO, s.SEQUENCES["potential"], ap.CREDENTIAL)
    assert zero[4][:3] == ["refused", [REFUSED + [["recovery"]]], None]
    assert zero[6][:3] == ["admitted", [], "applied"] and zero[6][4] == 12.0


def test_carried_item_1_a_directional_rule_refuses_an_update_move_raising_the_potential(potential):
    """Through the node, on the estimate from the move's update (C-K4.7, C-P3.5; WP36-T1's pick D):
    a directional rule admits a change of zero and a fall, and refuses a rise; the fourth form, judged
    on the same estimate, admits a fall past its bound and refuses one short of it."""
    base, node, lines = potential
    got = outcomes(node)
    assert got == ap.actors.on_base(s.ESTIMATED, s.SEQUENCES["potential"], ap.CREDENTIAL)
    assert ap.compare.differs(base, got) == [5, 6], "\n".join(lines)  # spec/ admits both
    assert got[2][:3] == ["admitted", [], "applied"]  # harvest 1 from 22: depletion unchanged
    assert got[4][:3] == ["admitted", [], "applied"]  # restock 5 from 12: depletion 8 to 3
    assert got[5][:3] == ["refused", [REFUSED + [["recovery"]]], None]  # 17 to 17.5: -0.5 > -1
    assert got[6][:3] == ["refused", [REFUSED + [["stock_guard"]]], None]  # 17 to 13: +4


def test_c_k7_couplings_answer_their_guards_through_the_node():
    """C-K7.2, C-K7.5, C-K7.6 through the node, beside ``spec/`` (0 differ): true; false under a SHOULD,
    a warning; a malformed answer under a MUST, refused naming the coupling; a code failure under a
    SHOULD, a warning naming it while the other coupling's answer admits the move; false under a MUST."""
    s.SEEN.clear()
    base, node, lines = s.on_carrier(s.COUPLED, s.SEQUENCES["coupled"])
    got = outcomes(node)
    assert s.SEEN and all(list(x) == ["stock"] for x in s.SEEN)  # its declared fact alone (C-K7.1)
    assert ap.compare.differs(base, got) == [], "\n".join(lines)
    assert got[2][:3] == ["admitted", [], "applied"]
    assert got[3][0] == "admitted with a warning" and got[3][4] == "25 not met:above_floor"
    assert got[4][:3] == ["refused", [[["malformed answer"], ["quota_watch"]]], None]
    assert got[5][0] == "admitted with a warning" and got[5][4] == "23 code failure:floor_watch"
    assert got[6][:3] == ["refused", [[["not admissible"], ["under_quota"]]], None]


def test_c_k7_1_and_c_k7_4_refused_at_assembly():
    """``spec/``'s assembly, in process (no node runs at assembly): a fact outside the condition's reads,
    a condition no guard names, and a fact with no schema, each refused naming the coupling."""
    wide = Coupling("wide", "above_floor", {"quota": s.real}, s.answer, s.floor_watch)
    with pytest.raises(ValueError, match="'wide' reads 'quota'"):
        s.couple(d.extended(), (wide,), (s.ABOVE_FLOOR,), {"harvest": (("SHOULD", "above_floor"),)})
    with pytest.raises(ValueError, match="a condition the rules do not name"):
        s.couple(d.extended(), (s.FLOOR_WATCH,), (s.ABOVE_FLOOR,))
    with pytest.raises(ValueError, match="has no schema"):
        Coupling("bare", "above_floor", {"stock": None}, s.answer, s.floor_watch)
    with pytest.raises(ValueError, match="its answer has no schema"):
        Coupling("mute", "above_floor", {"stock": s.real}, None, s.floor_watch)


def test_c_p6_plays_listed_by_role_and_stage_through_the_node(plays):
    """C-P6.1, C-P6.5, C-P6.6, C-B5.3 through the node, beside ``spec/``'s listing: each row carries the
    plays its actor's roles and its case's stage meet, in declared order, two at one address."""
    lines, status, _, listings = plays
    assert status == 0, "\n".join(lines)
    texts = [p.text for p in s.PLAYS]

    def offered(k):
        return {tuple(texts.index(t) + 1 for t in r[-1]) for r in listings[k][0]["rows"]}

    assert offered(0) == {(1, 2, 4)}  # a skipper at the open bay
    assert offered(1) == {(1, 3, 4), (1,)}  # the warden; at no stage (a case not opened, a_y) P1
    assert offered(2) == {(1, 4), (1,)}  # an assessor at the open stage: no play of its own
    assert offered(3) == {(1, 5, 6), (1,)}  # after the close, both assessor plays in order
    assert listings[4][0]["rows"] == []  # a claim the roles map to nothing: no rows, no plays


def test_c_p6_7_a_play_changes_no_move_s_result_through_the_node(plays):
    """C-P6.3, C-P6.7: the calls through the node with the playbook give, line by line, what ``spec/``
    gives with no playbook."""
    _, _, node, _ = plays
    calls, _ = ap.queries.split(s.SEQUENCES["plays"])
    assert outcomes(node) == ap.actors.on_base(ap.GAME, calls, ap.CREDENTIAL)


def test_c_p6_2_c_p6_4_c_p6_5_c_p6_8_refused_at_assembly():
    """``spec/``'s assembly, in process: an empty text, a fourth value of whether a play worked, an
    undeclared role and an undeclared stage, and another part's name in the address, each refused
    naming the playbook's play; the ledger and event kinds hold no field for whether one worked."""
    for bad in (
        Play(""),
        Play("x", worked="maybe"),
        Play("x", role="harbourmaster"),
        Play("x", stage="spawning"),
        Play("x", role="harvest"),  # an action, a metric and a condition planted (C-P6.8)
        Play("x", stage="overcatch"),
        Play("x", role="under_quota"),
    ):
        with pytest.raises(ValueError, match="play 0"):
            s.with_plays(d.extended(), (bad,))
    assert s.with_plays(d.extended(), (Play("x", role="warden"),)).playbook  # a role only (C-P6.5)
    fields = [f for x in (*ap.LEDGER, *ap.EVENTS) for f in x.fields]
    assert fields and "worked" not in fields  # C-P6.4


def test_c_p6_3_reworded_plays_list_alike_through_the_node(plays):
    """C-P6.3's listing half: every text reworded, the listings through the node equal but for it."""
    reword = {p.text: p.text.upper() for p in s.PLAYS}
    plays_again = [Play(reword[p.text], p.role, p.stage, p.worked) for p in s.PLAYS]
    again = s.game(lambda decl: s.with_plays(decl, plays_again))
    _, status, _, listings = s.listed(again, s.SEQUENCES["plays"])
    back = {v: k for k, v in reword.items()}
    undo = [[*r[:-1], [back[t] for t in r[-1]]] for x, _ in listings for r in x["rows"]]
    assert status == 0 and undo == [r for x, _ in plays[3] for r in x["rows"]]


def test_from_update_an_update_over_an_unknown_fact_is_not_called():
    """C-P2.6 as T1's proposed C-K3.6 text reads: each fact the move writes takes the unknown mark."""
    mark = ex.UnknownFact("no record of 'stock'")
    q = ex.Questions(None, ({"bay": {"stock": 12.0}, "cove": {"stock": 70.0}},), {})
    fill = s.from_update(d.extended(), lambda i: {"questions": q})
    obs = {("bay", "stock"): SimpleNamespace(value=mark, time=0)}
    got = fill({"move": ex.Act("restock", "bay", {"amount": 5.0}, None), "observation": obs})
    assert got["questions"].as_if == ({"bay": {"stock": mark}, "cove": {"stock": 70.0}},)


def test_a_warned_line_read_as_the_unknown_mark_shows_it_as_the_base_does(monkeypatch):
    """WP37-H3: the census gives the mark; a warned line shows it with its reason, the node as the base."""
    mark, kit = ex.UnknownFact("an unknown fact: the census is out"), ap.Sensor

    def sensor(name, world, reads, **how):
        made = kit(name, world, reads, **how)
        look = lambda w, k: (got := w.record(k)) and (mark, got[1])
        return dataclasses.replace(made, view=look) if name == "census" else made

    monkeypatch.setattr(ap, "Sensor", sensor)  # a TypeError in slots.reading before
    steps, c = s.SEQUENCES["coupled"], ap.carrier
    plan = [t for _, t in ap.actors.calls(s.COUPLED, steps, ap.CREDENTIAL)]
    node = [o for o, *_ in c.in_process(c.Carrier(s.COUPLED), plan)]
    assert node == ap.actors.on_base(s.COUPLED, steps, ap.CREDENTIAL)
    assert any(str(o[4]).startswith(f"unknown: {mark.reason} ") for o in node)
