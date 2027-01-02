"""The crate relay at level 1: its moves, played on the base alone (WP40-G2.1; R-4), each named by what it shows."""

from dataclasses import replace
from itertools import permutations

import crate_relay as g
import pytest

STEADY = dict.fromkeys(g.ECHELONS, 6)


def opened():
    play, world = g.rig()
    assert g.said(play("tok-works", "open_chain")) == "admitted and applied"
    return play, lambda: g.facts(world)


def week(play, orders: dict) -> list:
    """Each echelon orders its crates, in the order given, then the week closes; every reply, said."""
    out = [play(f"tok-{e}", f"order_{e}", crates=q) for e, q in orders.items()]
    return [g.said(r) for r in [*out, play("tok-shop", "close_week")]]


def test_the_chain_starts_in_flow_equilibrium_and_stays_there():
    play, facts = opened()
    for _ in range(3):
        assert set(week(play, STEADY)) == {"admitted and applied"}
    assert facts() == g.start() | {"week": 4}


def test_an_order_reaches_its_supplier_a_week_later_and_its_crates_two_weeks_after():
    """R-4's core: an order and its shipment, each resolved across its delay."""
    (play, facts), stock = opened(), []
    for w in range(1, 5):
        week(play, STEADY | {"shop": 9} if w == 1 else STEADY)
        stock.append(facts()["shop_stock"])
        if w == 1:
            assert facts()["depot_mail"] == (9,)  # in the mail to the depot
        if w == 2:
            assert facts()["shop_inbound"] == (6, 9)  # shipped, on the road
            assert facts()["depot_stock"] == 15
    assert stock == [18, 18, 18, 21]  # the 9 crates land at the close of week 4


def test_the_works_production_takes_three_weeks():
    (play, facts), stock = opened(), []
    for w in range(1, 5):
        week(play, STEADY | {"works": 9} if w == 1 else STEADY)
        stock.append(facts()["works_stock"])
    assert stock == [18, 18, 18, 21]


def test_a_supplier_out_of_stock_backlogs_and_the_lead_time_lengthens():
    """R-4's core: a shipment the supplier cannot fill waits in its backlog."""
    play, facts = opened()
    week(play, STEADY | {"shop": 40})
    week(play, STEADY)
    f = facts()
    assert (f["depot_stock"], f["depot_backlog"], f["shop_inbound"]) == (0, 16, (6, 24))
    week(play, STEADY)
    assert facts()["depot_backlog"] == 16  # its own orders of 6 only keep pace
    week(play, STEADY)
    assert facts()["shop_stock"] == 18 + 24 - 6  # 24 of the 40 came at the usual lead time


def test_a_weeks_orders_land_in_any_order_with_the_same_state():
    """R-4's core at level 1: one echelon's order changes nothing another reads that week, so the base suffices."""
    orders = {"works": 7, "hub": 5, "depot": 9, "shop": 4}
    seen = set()
    for order in permutations(g.ECHELONS):
        play, facts = opened()
        week(play, {e: orders[e] for e in order})
        seen.add(tuple(sorted(facts().items())))
    assert len(seen) == 1


def test_an_echelon_that_has_not_ordered_orders_nothing_that_week():
    play, facts = opened()
    week(play, {e: 6 for e in ("hub", "depot", "shop")})  # the works places no order
    assert facts()["works_inbound"] == (6, 6, 0) and facts()["works_order"] is None


def test_a_second_order_in_a_week_replaces_the_first():
    play, facts = opened()
    play("tok-shop", "order_shop", crates=6)
    assert g.said(play("tok-shop", "order_shop", crates=3)) == "admitted and applied"
    assert facts()["shop_order"] == 3


@pytest.mark.parametrize("crates", [-1, 2.5, True, "6", None])
def test_a_malformed_order_is_refused_not_crashed(crates):
    """The 09:55 rule: where a rejection belongs, a crash is a defect."""
    play, facts = opened()
    before = facts()
    assert g.said(play("tok-shop", "order_shop", crates=crates)).startswith("refused")
    assert g.said(play("tok-shop", "order_shop")).startswith("refused")  # no crates at all
    assert facts() == before


def test_an_unknown_card_an_unheld_chain_and_an_unopened_chain_are_refused():
    play, _ = g.rig()
    assert g.said(play("tok-works", "close_week")).startswith("refused")  # not yet opened
    play("tok-works", "open_chain")
    assert g.said(play("tok-nobody", "order_shop", crates=6)).startswith("refused")
    assert g.said(play("tok-shop", "order_shop", "elsewhere", crates=6)).startswith("refused")


@pytest.mark.parametrize("change", [{"demand": None}, {"demand": "10"}, {"shop_inbound": ()}])
def test_a_malformed_outside_change_refuses_the_close_not_crashed(change):
    """The 09:55 rule: the close's update runs at the decision, so a bad value from outside is refused there."""
    play, world = g.rig()
    play("tok-works", "open_chain")
    world.apply(g.Shock({(g.CHAIN, k): v for k, v in change.items()}))
    assert g.said(play("tok-shop", "close_week")).startswith("refused")


def test_the_line_says_how_the_move_ended_and_with_no_result_the_decision_alone():
    play, _ = g.rig()
    reply = play("tok-works", "open_chain")
    assert g.said(reply) == "admitted and applied"
    assert g.said(replace(reply, move_result=None)) == "admitted"  # a base that reports none yet


def test_a_refusal_with_no_reason_says_refused_not_a_crash(monkeypatch):
    monkeypatch.setattr(g, "identify", lambda request: {"actor": None, "verdict": g.base.SKIPPED})
    play, _ = g.rig()
    assert g.said(play("tok-works", "open_chain")) == "refused"
