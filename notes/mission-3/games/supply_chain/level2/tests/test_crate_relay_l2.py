"""The crate relay at level 2: its moves, played on the base with roles, guards, a metric and the emulated hookups
(WP40-G2.2; R-4), each named by what it shows."""

from itertools import permutations

import crate_relay_l2 as g
import pytest
from support.faults import Dropout

STEADY = dict.fromkeys(g.ECHELONS, 6)


def opened(**kw) -> g.Run:
    run = g.Run(**kw)
    assert g.said(run.act("works", "open_chain")) == "admitted and applied"
    return run


def week(run: g.Run, orders: dict, closer: str = "shop") -> list[str]:
    """Each echelon orders its crates, in the order given, then the week closes; every reply, said."""
    out = [run.act(e, f"order_{e}", {"crates": q}) for e, q in orders.items()]
    return [g.said(r) for r in [*out, run.act(closer, "close_week")]]


def refused_by(reply) -> tuple:
    """A refusal's first kind and the name it concerns."""
    _, kinds, names = reply.decision.refusals[0]
    return kinds[0], names[0] if names else None


def test_an_order_reaches_its_supplier_a_week_later_and_its_crates_two_weeks_after():
    """R-4's core: an order and its shipment, each resolved across its delay, with every guard and role in place."""
    run, stock = opened(), []
    for w in range(1, 5):
        week(run, STEADY | {"shop": 9} if w == 1 else STEADY)
        stock.append(run.facts()["shop_stock"])
        if w == 1:
            assert run.facts()["depot_mail"] == (9,)  # in the mail to the depot
        if w == 2:
            assert run.facts()["shop_inbound"] == (6, 9)  # shipped, on the road
    assert stock == [18, 18, 18, 21]  # the 9 crates land at the close of week 4


def test_a_supplier_out_of_stock_backlogs_and_the_lead_time_lengthens():
    """R-4's core: a shipment the supplier cannot fill waits in its backlog."""
    run = opened()
    week(run, STEADY | {"shop": 40})
    week(run, STEADY)
    f = run.facts()
    assert (f["depot_stock"], f["depot_backlog"], f["shop_inbound"]) == (0, 16, (6, 24))


def test_a_weeks_orders_land_in_any_order_with_the_same_state():
    """The base filling still suffices at level 2 (default 2): the guards read nothing another order writes."""
    orders = {"works": 7, "hub": 5, "depot": 9, "shop": 4}
    seen = set()
    for order in permutations(g.ECHELONS):
        run = opened()
        week(run, {e: orders[e] for e in order}, closer=order[-1])
        seen.add(tuple(sorted(run.facts().items())))
    assert len(seen) == 1


def test_an_echelon_orders_only_from_its_own_supplier():
    """One role per echelon (C-P5, C-K1): the shop may not order for the works, nor a stranger for anyone."""
    run, role = opened(), ("role check", ("not permissible to the role",))
    assert run.act("shop", "order_works", {"crates": 6}).decision.refusals[0][:2] == role
    assert run.act("stranger", "order_shop", {"crates": 6}).decision.refusals[0][:2] == role
    assert run.facts()["works_order"] is None and run.facts()["shop_order"] is None
    assert g.said(run.act("stranger", "close_week")) == "refused (not permissible to the role)"
    assert g.said(run.assess("stranger")) == "refused (not permissible to the role)"


def test_any_echelon_may_open_close_and_assess_and_the_chain_stays_in_flow_equilibrium():
    run = g.Run()
    assert g.said(run.act("depot", "open_chain")) == "admitted and applied"
    for closer in ("hub", "works", "depot"):
        assert set(week(run, STEADY, closer)) == {"admitted and applied"}
    assert run.facts() == g.start() | {"week": 4} and run.assess("works").values == (72.0,)


def test_an_echelon_orders_once_a_week():
    run = opened()
    run.act("shop", "order_shop", {"crates": 6})
    again = run.act("shop", "order_shop", {"crates": 3})
    assert refused_by(again) == ("not admissible", "shop_unordered")
    assert run.facts()["shop_order"] == 6


def test_the_week_closes_only_when_every_echelon_has_ordered():
    run = opened()
    for e in ("works", "hub", "depot"):
        run.act(e, f"order_{e}", {"crates": 6})
    assert refused_by(run.act("shop", "close_week")) == ("not admissible", "all_ordered")
    assert run.facts()["week"] == 1 and run.facts()["depot_order"] == 6


@pytest.mark.parametrize(("crates", "warned"), [(24, False), (25, True)])
def test_an_order_past_the_target_counting_the_supply_line_warns_and_is_not_blocked(crates, warned):
    """The SHOULD guard on the posterior: 18 on hand and 18 on order (12 on the road, 6 in the depot's mail), so an
    order of 25 lifts the position to 61, past 60, though the stock alone would not warn."""
    reply = opened().act("shop", "order_shop", {"crates": crates})
    assert g.said(reply).endswith("and applied")
    assert reply.decision.warnings == ((("not met", "shop_within_target"),) if warned else ())


def test_the_weeks_cost_is_a_metric_compared_with_its_range():
    run = opened()
    week(run, STEADY)
    steady = run.assess()
    assert steady.values == (72.0,) and steady.within == (True,)
    week(run, STEADY | {"shop": 40})
    week(run, STEADY)
    short = run.assess()  # the depot's backlog of 16 crates, at 3 tokens a crate-week
    assert short.values == (3 * 18 + 3 * 16,) and short.within == (False,)


def test_the_point_of_sale_changes_demand_from_outside_and_the_close_reads_it():
    """H7: the customers' demand steps from 6 to 10, and the shop fills it from stock."""
    run = opened()
    run.sell(10)
    week(run, STEADY)
    assert (run.facts()["shop_stock"], run.facts()["demand"]) == (14, 10)


def test_each_fact_is_read_through_one_hookup_with_its_procedure():
    """H2 to H7: four kit sensors over the stand-in world, one source of record per fact, each reading carrying
    its source and procedure (C-B1.5)."""
    run = opened()
    reads = {k: s.read((g.CHAIN, k), 0) for s in g.sensors(run.world) for k in s.claims}
    assert (
        sorted(reads) == sorted(g.FACTS) and {k: r.value for k, r in reads.items()} == run.facts()
    )
    assert {(r.source, r.procedure) for r in reads.values()} == {
        (n, p) for n, (p, *_) in g.SOURCES.items()
    }


def test_a_stock_ledger_gone_dark_stops_the_close_and_nothing_crashes():
    """H6 fails: with no reading of stock or backlog the target cannot be determined, so each order warns and is
    found stale at actuation (the check carried no token for the records the world holds), and the close is refused."""
    run = opened(faults={"stock ledger": Dropout()})
    *orders, close = week(run, STEADY)
    assert set(orders) == {"admitted with a warning (cannot be determined) and stale"}
    assert close.startswith("refused") and run.facts()["week"] == 1
    assert g.said(run.assess()) == "refused (cannot be determined)"


def test_a_pipeline_of_the_wrong_length_from_outside_refuses_the_close():
    """The books balance: a ship notice that has lost a shipment leaves the shop's road one week short."""
    run = opened()
    run.world.apply(g.Shock({(g.CHAIN, "shop_inbound"): (6,)}))
    for e, q in STEADY.items():
        run.act(e, f"order_{e}", {"crates": q})
    assert refused_by(run.act("shop", "close_week")) == ("not admissible", "books_balance")


@pytest.mark.parametrize("change", [{"demand": None}, {"shop_inbound": ()}])
def test_a_malformed_outside_change_refuses_the_close_not_crashed(change):
    """The 09:55 rule: the close's update runs at the decision, so a bad value from outside is refused there."""
    run = opened()
    run.world.apply(g.Shock({(g.CHAIN, k): v for k, v in change.items()}))
    assert week(run, STEADY)[-1].startswith("refused")


@pytest.mark.parametrize(
    "params", [{"crates": -1}, {"crates": 2.5}, {"crates": True}, {"crates": "6"}, {}, None]
)
def test_a_malformed_order_is_refused_not_crashed(params):
    """The 09:55 rule: where a rejection belongs, a crash is a defect."""
    run = opened()
    before = run.facts()
    assert g.said(run.act("shop", "order_shop", params)).startswith("refused")
    assert run.facts() == before


def test_what_the_supplier_owes_counts_in_the_supply_line():
    """18 on hand, 30 on the road, 6 in the depot's mail and 16 in its backlog: an order of none already warns."""
    run = opened()
    week(run, STEADY | {"shop": 40})
    week(run, STEADY)
    reply = run.act("shop", "order_shop", {"crates": 0})
    assert reply.decision.warnings == (("not met", "shop_within_target"),)
