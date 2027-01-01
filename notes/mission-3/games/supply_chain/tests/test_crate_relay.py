"""The crate relay's moves, played in process on the base filling (WP40-G2; R-4), each test named by what it shows."""

from itertools import permutations

import declaration as d
import hookups as h
import pytest

STEADY = dict.fromkeys(d.ECHELONS, 6)


def opened() -> h.Run:
    run = h.Run()
    assert h.said(run.act("works", "open_chain")) == ("admitted", "applied")
    return run


def week(run: h.Run, orders: dict, closer: str = "shop") -> list:
    """Each echelon orders its crates, in the order given, then the week closes; every reply."""
    return [run.act(e, f"order_{e}", {"crates": q}) for e, q in orders.items()] + [
        run.act(closer, "close_week")
    ]


def test_the_chain_starts_in_flow_equilibrium_and_stays_there():
    run = opened()
    for _ in range(3):
        assert {h.said(r) for r in week(run, STEADY)} == {("admitted", "applied")}
    assert run.facts() == d.start() | {"week": 4, "week_cost": 72}


def test_an_order_reaches_its_supplier_a_week_later_and_its_crates_two_weeks_after():
    """R-4's core: an order and its shipment, each resolved across its delay."""
    run, stock = opened(), []
    for w in range(1, 5):
        week(run, STEADY | {"shop": 9} if w == 1 else STEADY)
        stock.append(run.facts()["shop_stock"])
        if w == 1:
            assert run.facts()["depot_mail"] == (9,)  # in the mail to the depot
        if w == 2:
            assert run.facts()["shop_inbound"] == (6, 9)  # shipped, on the road
            assert run.facts()["depot_stock"] == 15
    assert stock == [18, 18, 18, 21]  # the 9 crates land at the close of week 4


def test_the_works_production_takes_three_weeks():
    run, stock = opened(), []
    for w in range(1, 5):
        week(run, STEADY | {"works": 9} if w == 1 else STEADY)
        stock.append(run.facts()["works_stock"])
    assert stock == [18, 18, 18, 21]


def test_a_supplier_out_of_stock_backlogs_and_the_lead_time_lengthens():
    """R-4's core: a shipment the supplier cannot fill waits in its backlog."""
    run = opened()
    week(run, STEADY | {"shop": 40})
    week(run, STEADY)
    f = run.facts()
    assert (f["depot_stock"], f["depot_backlog"], f["shop_inbound"]) == (0, 16, (6, 24))
    week(run, STEADY)
    assert run.facts()["depot_backlog"] == 16  # its own orders of 6 only keep pace
    week(run, STEADY)
    assert run.facts()["shop_stock"] == 18 + 24 - 6  # 24 of the 40 came at the usual lead time


def test_a_weeks_orders_land_in_any_order_with_the_same_state():
    """The base filling suffices (default 2): one echelon's order changes nothing another reads that week."""
    orders = {"works": 7, "hub": 5, "depot": 9, "shop": 4}
    seen = set()
    for order in permutations(d.ECHELONS):
        run = opened()
        week(run, {e: orders[e] for e in order}, closer=order[-1])
        seen.add(tuple(sorted(run.facts().items())))
    assert len(seen) == 1


def test_the_week_closes_only_when_every_echelon_has_ordered():
    run = opened()
    for e in ("works", "hub", "depot"):
        run.act(e, f"order_{e}", {"crates": 6})
    assert h.said(run.act("shop", "close_week")) == ("refused", "not admissible", "all_ordered")
    assert run.facts()["week"] == 1 and run.facts()["depot_order"] == 6


def test_an_echelon_orders_once_a_week():
    run = opened()
    run.act("shop", "order_shop", {"crates": 6})
    again = run.act("shop", "order_shop", {"crates": 3})
    assert h.said(again) == ("refused", "not admissible", "shop_unordered")
    assert run.facts()["shop_order"] == 6


def test_an_echelon_orders_only_from_its_own_supplier():
    run = opened()
    assert h.said(run.act("shop", "order_works", {"crates": 6}))[0] == "refused"
    assert h.said(run.act("stranger", "order_shop", {"crates": 6}))[0] == "refused"
    assert run.facts()["works_order"] is None and run.facts()["shop_order"] is None


@pytest.mark.parametrize(
    "params", [{"crates": -1}, {"crates": 2.5}, {"crates": True}, {"crates": "6"}, {}, None]
)
def test_a_malformed_order_is_refused_not_crashed(params):
    """The 09:55 rule: where a rejection belongs, a crash is a defect."""
    run = opened()
    before = run.facts()
    assert h.said(run.act("shop", "order_shop", params))[0] == "refused"
    assert run.facts() == before


def test_an_order_for_an_unheld_chain_is_refused():
    run = opened()
    assert h.said(run.act("shop", "order_shop", {"crates": 6}, case="elsewhere"))[0] == "refused"


def test_over_ordering_is_admitted_with_a_warning():
    """The SHOULD guard: an order that lifts the inventory position above the target warns and never blocks."""
    run = opened()
    reply = run.act("shop", "order_shop", {"crates": 30})
    assert h.said(reply) == ("admitted with a warning", "applied")
    assert reply.decision.warnings == (("not met", "shop_within_target"),)


def test_the_weeks_cost_is_a_metric_compared_with_its_range():
    run = opened()
    week(run, STEADY)
    steady = run.assess()
    assert steady.values == (72.0,) and steady.within == (True,)
    week(run, STEADY | {"shop": 40})
    week(run, STEADY)
    short = run.assess()  # the depot's backlog of 16 crates, at 3 tokens a crate-week
    assert short.values == (3 * 18 + 3 * 16,) and short.within == (False,)
