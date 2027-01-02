"""The crate relay at level 3: its moves, played on the base with the timekeeper, the books, the ledger, the window,
the coupling, the playbook and six hookups (WP40-G2.3; R-4), each named by what it shows."""

from dataclasses import replace
from itertools import permutations

import crate_relay as l1
import crate_relay_l3 as g
import pytest
from functional import base
from logical.declarations import A_Y
from support.faults import Dropout

STEADY = dict.fromkeys(g.ECHELONS, 6)


def opened(**kw) -> g.Run:
    run = g.Run(**kw)
    assert g.said(run.act("timekeeper", "open_chain")) == "admitted and applied"
    return run


def week(run: g.Run, orders: dict) -> list[str]:
    """Each echelon orders its crates, in the order given, then the timekeeper closes the week; every reply, said."""
    out = [run.act(e, f"order_{e}", {"crates": q}) for e, q in orders.items()]
    return [g.said(r) for r in [*out, run.act("timekeeper", "close_week")]]


def test_an_order_and_its_shipment_still_resolve_across_their_delays():
    """R-4's core at level 3, with every part in place: 9 crates in the mail a week, then two weeks on the road."""
    run, stock = opened(), []
    for w in range(1, 5):
        week(run, STEADY | {"shop": 9} if w == 1 else STEADY)
        stock.append(run.facts()["shop_stock"])
        assert w != 2 or run.facts()["shop_inbound"] == (6, 9)
    assert stock == [18, 18, 18, 21]


def test_the_week_advances_only_by_the_timekeepers_move():
    """The spike's open question 1: the close is a clock role's move; no echelon closes, the timekeeper orders not."""
    run = opened()
    for e, q in STEADY.items():
        run.act(e, f"order_{e}", {"crates": q})
    assert g.said(run.act("shop", "close_week")) == "refused (not permissible to the role)"
    assert g.said(run.act("timekeeper", "order_shop", {"crates": 6})).startswith(
        "refused (not perm"
    )
    assert g.said(run.act("timekeeper", "close_week")) == "admitted and applied"


def test_a_weeks_orders_land_in_any_order_with_the_same_state():
    """No sequencing rule is needed (default 2): with the coupling and the window, the orders still commute."""
    orders, seen = {"works": 7, "hub": 5, "depot": 9, "shop": 4}, set()
    for order in permutations(g.ECHELONS):
        run = opened()
        said = dict(zip([*order, "close"], week(run, {e: orders[e] for e in order}), strict=True))
        seen.add((tuple(sorted(run.facts().items())), tuple(sorted(said.items()))))
    assert len(seen) == 1


def test_each_echelon_sees_its_own_books_and_the_shared_demand_is_a_revision():
    """The information rule (C-B5.3): the hub sees its counts, its customer's orders and its own orders unfilled at
    the works, not the demand nor another's stock; the variant (after LPW-SMR and CDRS) adds the demand alone."""
    plain, shared = g.game(), g.game(shared_demand=True)
    hub = {f"hub_{k}" for k in ("stock", "backlog", "inbound", "order", "mail")}
    assert plain.listed_variables("hub", g.STAGE) == hub | {
        "works_mail",
        "works_backlog",
        "week",
        "y",
        "σ",
    }
    for e in g.ECHELONS:
        seen = plain.listed_variables(e, g.STAGE)
        assert not seen & {f"{o}_stock" for o in g.ECHELONS if o != e}
        assert ("demand" in seen) is (e == "shop")
        assert shared.listed_variables(e, g.STAGE) == seen | {"demand"}


def test_the_listing_gives_an_echelon_its_rows_its_books_and_the_plays():
    rows = opened().rows("hub").rows
    assert [r.action for r in rows] == ["order_hub", "books_hub", A_Y]
    assert (rows[1].rel["hub_stock"].value, rows[1].rel["works_mail"].value) == (18, (6,))
    assert rows[0].plays == rows[1].plays == g.PLAYS and rows[2].plays == ()


def test_the_playbook_is_guidance_and_changes_no_move():
    """C-P6.7: the same weeks with every play removed give the same replies and the same state."""
    runs = [opened(), opened(decl=replace(g.game(), playbook=()))]
    said = [[week(r, STEADY | {"shop": 30}), week(r, STEADY)] for r in runs]
    assert said[0] == said[1] and runs[0].facts() == runs[1].facts()


def test_each_echelon_keeps_an_account_that_drills_into_the_chain_cost():
    """The ledger (C-P4, C-K5, C-K6): an account per echelon, its orders and the counts each week opened with, as the
    close read them; a week's counts across the accounts give the cost the metric assessed."""
    run = opened()
    week(run, STEADY | {"shop": 40})
    week(run, STEADY)
    cost = run.assess().values[0]
    week(run, STEADY)
    shop = run.account("shop account")
    assert [k for k, _ in shop] == ["shop_ordered", "shop_counted"] * 3 and shop[0][1] == {
        "crates": 40
    }
    assert shop[1][1] == {"shop_stock": 18, "shop_backlog": 0, "week": 1}
    third = [p for e in g.ECHELONS for _, p in run.account(f"{e} account") if p.get("week") == 3]
    held = sum(g.HOLD * v for p in third for k, v in p.items() if k.endswith("_stock"))
    owed = sum(g.OWE * v for p in third for k, v in p.items() if k.endswith("_backlog"))
    assert held + owed == cost == 3 * 18 + 3 * 16
    assert {z.env.provenance for s, z in run.entries if s == "shop account"} == {"actuated"}


def test_the_chain_record_holds_the_bases_own_refusals_and_assessments_linked_in_order():
    run = opened()
    week(run, STEADY)
    run.act("shop", "close_week")
    run.assess()
    assert [k for k, _ in run.account("chain record")] == ["refusal", "measurement"]
    assert run.account("chain record")[1][1]["y"][0] == (72.0, 0.0)
    chain = [z for _, z in run.entries if z.env.case == g.CHAIN]
    assert len(chain) > 1 and base.check_chain(chain, None).ok


def test_the_amplification_over_a_window_the_close_keeps_is_a_metric_with_its_range():
    """Note 6 at level 3: the window is a fact the close writes, and the measure reads it (after CDKS, p. 8)."""
    run = opened()
    week(run, {"works": 7, "hub": 5, "depot": 9, "shop": 4})
    window = run.facts()["order_window"]
    assert len(window) == g.WINDOW and window[-1] == (6, 4, 9, 5, 7) and window[0] == (6,) * 5
    run, values = opened(), []
    for w in range(1, 16):
        if w == 4:
            run.sell(10)
        week(run, {e: l1.policy(run.facts(), e) for e in g.ECHELONS})
        values.append(run.assess())
    assert values[2].values == (72.0, 0.0) and values[2].within == (True, True)
    assert values[7].values[1] > g.AMP_RANGE and values[7].within[1] is False
    assert [round(values[w].values[1], 2) for w in (7, 14)] == [
        2.13,
        10.97,
    ]  # the run's weeks 8, 15
    assert all(g.potential(y.values) == y.values[0] >= 0 for y in values)  # C-P3.8


@pytest.mark.parametrize(("crates", "warned"), [(2, False), (10, False), (1, True), (11, True)])
def test_the_order_up_to_coupling_warns_an_order_far_from_the_rule(crates, warned):
    """C-K7: the rule orders what the customer asks, 6, when the position, 18 on hand and 18 on order, covers three
    weeks of lead-time demand and 18 more; an order more than 4 crates away is warned, never blocked."""
    reply = opened().act("shop", "order_shop", {"crates": crates})
    assert g.said(reply).endswith("and applied")
    assert (("not met", "shop_near_rule") in reply.decision.warnings) is warned


def test_carrier_scans_gone_dark_leave_the_coupling_undetermined_and_the_refusal_logged():
    """H4 fails: the orders that read a road cannot be judged by the rule and go stale; the works, whose production
    is read through its own events (H5), orders; the close is refused, and the refusal is in the chain record."""
    run = opened(faults={"carrier scans": Dropout()})
    *orders, close = week(run, STEADY)
    assert orders[0] == "admitted and applied"
    shop = run.act("shop", "order_shop", {"crates": 6}).decision.warnings
    assert ("cannot be determined", "shop_near_rule") in shop
    assert close.startswith("refused") and run.facts()["week"] == 1
    assert [k for k, _ in run.account("chain record")] == ["refusal"]


def test_each_fact_is_read_through_one_of_six_hookups_with_its_procedure():
    run = opened()
    reads = {k: s.read((g.CHAIN, k), 0) for s in g.sensors(run.world) for k in s.claims}
    assert sorted(reads) == sorted(g.FACTS)
    assert {k: r.value for k, r in reads.items()} == run.facts()
    sources = {(r.source, r.procedure) for r in reads.values()}
    assert sources == {(n, p) for n, (p, _) in g.SOURCES.items()}


def test_the_amplification_is_the_works_spread_when_only_the_works_varies():
    window = ((6,) * 5,) * 7 + ((6, 6, 6, 6, 14),)  # the works' orders: seven 6s and a 14
    run = opened(chains={g.CHAIN: g.start() | {"order_window": window}})
    assert run.assess().values[1] == pytest.approx(7**0.5)


STEADY_ROWS = ((6,) * 5,) * 7


@pytest.mark.parametrize(
    ("window", "close_refused"),
    [("x", True), (((1, 2),), True), (None, True), (((6,) * 4,) * 8, True)]
    + [(STEADY_ROWS + ((6, 6, 6, 6, "x"),), True), (STEADY_ROWS, False)]
    + [(STEADY_ROWS + ((10**400, 6, 6, 6, 6),), False)],
)
def test_a_malformed_window_from_outside_is_refused_not_crashed(window, close_refused):
    """The 09:55 rule: a window of the wrong form, or too large to measure, cannot be assessed; the close keeping a
    malformed one is refused (a short window or a huge count it makes whole, or carries as whole numbers)."""
    run = opened()
    run.world.apply(base.Shock({(g.CHAIN, "order_window"): window}))
    assert g.said(run.assess()) == "refused (cannot be determined)"
    assert not close_refused or week(run, STEADY)[-1].startswith("refused")


@pytest.mark.parametrize(("fact", "value"), [("hub_mail", ()), ("hub_inbound", (6, "x"))])
def test_a_malformed_fact_leaves_the_coupling_undetermined_not_failed(fact, value):
    run = opened()
    run.world.apply(base.Shock({(g.CHAIN, fact): value}))
    warned = run.act("hub", "order_hub", {"crates": 6}).decision.warnings
    assert ("cannot be determined", "hub_near_rule") in warned


def test_the_coupling_counts_what_the_supplier_owes():
    """With 4 crates owed by the depot the position is 40, so the rule orders 2: an order of 7 strays by 5."""
    run = opened(chains={g.CHAIN: g.start() | {"depot_backlog": 4}})
    assert ("not met", "shop_near_rule") in run.act(
        "shop", "order_shop", {"crates": 7}
    ).decision.warnings


@pytest.mark.parametrize("params", [{"crates": -1}, {"crates": "6"}, None])
def test_a_malformed_order_is_refused_before_the_coupling_not_crashed(params):
    run = opened()
    assert g.said(run.act("shop", "order_shop", params)).startswith("refused")
    assert run.facts()["shop_order"] is None
