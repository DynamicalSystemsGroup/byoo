# The supply chain: the crate relay

This is a phase 3 design test, not phase 5's examples (WP40, R-9): byoo's own ordering game in the beer game's genre, written against the contracts to see how a designer meets them. Its research is `spike.md`; its names, numbers and layout are the designer's (section 6 there), and no published version is copied. WP40 builds each game at three levels, the ACE's plan (`work-packages/WP40-scope-of-work.md`, amendment 1); this README has one section per level.

## Level 1: simplistic

`level1/crate_relay.py` is the whole game in one file, as `docs/guides/tool_library.py` is, bound by a `rig()` the same way. It fills the world model and the rules and nothing else, on the base alone (the null filling, no node). One case is one chain of four echelons, works, hub, depot and shop. In a week each echelon orders from its supplier, and then any player closes the week. The close's move update is one week of the laws of motion: shipments arrive, incoming orders are filled from stock or backlogged, and the week's orders enter the pipelines. An order spends 1 week in the mail, a shipment 2 weeks on the road, and the works' production takes 3 weeks. At level 1 an echelon that has not ordered orders nothing, a second order in a week replaces the first, and any card may order for any echelon (the designer's simplifications; level 2 adds the roles, the order guards, a metric and the hookups). The close keeps one guard, a MUST read on the posterior that no count goes negative: it makes the close's update run at the decision, so a malformed value from outside is refused, not crashed, and the rig binds one kit sensor over the stand-in world to read the facts back. The customers' demand changes from outside the game, in the stand-in world.

The command plays 30 weeks. Demand steps from 6 to 10 crates in week 4, and every echelon follows one policy, the designer's: order what the customer ordered plus half the gap to 18 crates, ignoring the supply line. This is the failure the genre's experiments find, and the run shows the amplification upstream. Each row is the week after its close, with stock net of backlog per echelon, and then how that week's moves went in the base's words: the decision, its first reason if any, and how the move ended (applied here). Run Fri 01 Jan 2027, 19:26:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/supply_chain/level1/crate_relay.py
```

```text
open the chain: admitted and applied
week demand | orders works hub depot shop | stock-backlog works hub depot shop
   1      6 |          6   6   6   6 |    18    18    18    18  admitted and applied
   2      6 |          6   6   6   6 |    18    18    18    18  admitted and applied
   3      6 |          6   6   6   6 |    18    18    18    18  admitted and applied
   4     10 |          6   6   6  10 |    18    18    18    14  admitted and applied
   5     10 |          6   6  10  12 |    18    18    14    10  admitted and applied
   6     10 |          6  10  14  14 |    18    14     8     6  admitted and applied
   7     10 |         10  16  19  16 |    14     6     0     6  admitted and applied
   8     10 |         18  25  25  16 |     4    -7    -6     8  admitted and applied
   9     10 |         32  38  28  15 |   -15   -22    -8    12  admitted and applied
  10     10 |         54  48  28  13 |   -43   -34   -11    12  admitted and applied
  11     10 |         78  54  28  13 |   -73   -52   -14    16  admitted and applied
  12     10 |        100  63  29  11 |   -95   -70   -11    18  admitted and applied
  13     10 |        120  73  26  10 |  -104   -81   -12    18  admitted and applied
  14     10 |        134  76  25  10 |   -99   -75   -12    24  admitted and applied
  15     10 |        134  72  25   7 |   -75   -46    -4    24  admitted and applied
  16     10 |        118  57  18   7 |   -27     7    21    24  admitted and applied
  17     10 |         80  24   6   7 |    50    89    68    32  admitted and applied
  18     10 |          8   0   0   3 |   160   203   132    33  admitted and applied
  19     10 |          0   0   0   2 |   278   287   147    30  admitted and applied
  20     10 |          0   0   0   4 |   358   311   151    27  admitted and applied
  21     10 |          0   0   0   6 |   366   311   147    20  admitted and applied
  22     10 |          0   0   0   9 |   366   311   141    12  admitted and applied
  23     10 |          0   0   0  13 |   366   311   132     6  admitted and applied
  24     10 |          0   0   0  16 |   366   311   119     2  admitted and applied
  25     10 |          0   0   0  18 |   366   311   103     1  admitted and applied
  26     10 |          0   0   0  18 |   366   311    85     4  admitted and applied
  27     10 |          0   0   0  17 |   366   311    67    10  admitted and applied
  28     10 |          0   0   0  14 |   366   311    50    18  admitted and applied
  29     10 |          0   0   0  10 |   366   311    36    26  admitted and applied
  30     10 |          0   0   1   6 |   366   311    26    33  admitted and applied
```

The tests, `uv run --frozen pytest notes/mission-3/games/supply_chain/level1/tests -v`, run of Fri 01 Jan 2027 19:26, after WP40-L1b; the header lines naming the platform and the local root folder are left out, and the test path is shortened to the file name:

```text
============================= test session starts ==============================
collecting ... collected 18 items

test_crate_relay_l1.py::test_the_chain_starts_in_flow_equilibrium_and_stays_there PASSED [  5%]
test_crate_relay_l1.py::test_an_order_reaches_its_supplier_a_week_later_and_its_crates_two_weeks_after PASSED [ 11%]
test_crate_relay_l1.py::test_the_works_production_takes_three_weeks PASSED [ 16%]
test_crate_relay_l1.py::test_a_supplier_out_of_stock_backlogs_and_the_lead_time_lengthens PASSED [ 22%]
test_crate_relay_l1.py::test_a_weeks_orders_land_in_any_order_with_the_same_state PASSED [ 27%]
test_crate_relay_l1.py::test_an_echelon_that_has_not_ordered_orders_nothing_that_week PASSED [ 33%]
test_crate_relay_l1.py::test_a_second_order_in_a_week_replaces_the_first PASSED [ 38%]
test_crate_relay_l1.py::test_a_malformed_order_is_refused_not_crashed[-1] PASSED [ 44%]
test_crate_relay_l1.py::test_a_malformed_order_is_refused_not_crashed[2.5] PASSED [ 50%]
test_crate_relay_l1.py::test_a_malformed_order_is_refused_not_crashed[True] PASSED [ 55%]
test_crate_relay_l1.py::test_a_malformed_order_is_refused_not_crashed[6] PASSED [ 61%]
test_crate_relay_l1.py::test_a_malformed_order_is_refused_not_crashed[None] PASSED [ 66%]
test_crate_relay_l1.py::test_an_unknown_card_an_unheld_chain_and_an_unopened_chain_are_refused PASSED [ 72%]
test_crate_relay_l1.py::test_a_malformed_outside_change_refuses_the_close_not_crashed[change0] PASSED [ 77%]
test_crate_relay_l1.py::test_a_malformed_outside_change_refuses_the_close_not_crashed[change1] PASSED [ 83%]
test_crate_relay_l1.py::test_a_malformed_outside_change_refuses_the_close_not_crashed[change2] PASSED [ 88%]
test_crate_relay_l1.py::test_the_line_says_how_the_move_ended_and_with_no_result_the_decision_alone PASSED [ 94%]
test_crate_relay_l1.py::test_a_refusal_with_no_reason_says_refused_not_a_crash PASSED [100%]

============================== 18 passed in 0.14s ==============================
```

R-4's core at level 1 is shown by four of them: an order reaching its supplier a week later and its crates two weeks after, the works' three weeks of production, a supplier out of stock backlogging so that the lead time lengthens, and a week's orders landing in any order with the same state. The last is why the base filling suffices: an order takes a week to reach its supplier, so nothing one echelon orders changes what another reads that week. How the game was deployed from an empty folder is `level1/DEPLOY.md`.

## Level 2: pragmatic

`level2/crate_relay_l2.py` is level 2 in one file: it imports level 1's `crate_relay` and edits nothing in it (R-11). The facts, the laws of motion, the order updates and the starting chain stay level 1's; level 2 takes level 1's declaration and adds to it, by `dataclasses.replace`, what WP40-G2 wrote and level 1 cut (commit `0886f6a07`):

- **the roles**: one role per echelon, each granted only its own order action; any role opens the chain, closes the week and assesses;
- **the guards**: one order a week (a MUST); an order that lifts the echelon's inventory position past 60 crates warns, counting the supply line (a SHOULD read on the posterior); the week closes only when every echelon has ordered (a MUST); and after the close no count is negative and every pipeline keeps its declared length (a MUST on the posterior; the length check is new, the designer's, since G2's same-length check could never fail);
- **the metric**: the week's chain cost, 1 token a crate-week held and 3 owed, a fact the close writes, with 90 as its acceptable range;
- **the emulated hookups** of `spike.md` section 5: the kit actuator places the orders (H1), four kit sensors read the stand-in world as four sources of record (the order desk, the ship notices, the stock ledger and the point of sale; H2 to H7), and a stand-in authority gives each credential a verified actor whose claim maps to one echelon's role. No network call and no credential.

The command plays 20 weeks with level 1's policy and the same step in demand in week 4. Each row adds the week's chain cost (`!` past its range), the echelons whose orders warned, and how the close went. Run Fri 01 Jan 2027, 20:57:

```sh
PYTHONPATH=spec:tests:notes/mission-3/games/supply_chain/level1 uv run --frozen python notes/mission-3/games/supply_chain/level2/crate_relay_l2.py
```

```text
open the chain: admitted and applied
week demand | orders works hub depot shop | stock-backlog works hub depot shop | cost | warned | close
   1      6 |          6   6   6   6 |    18    18    18    18 |    72 | - | admitted and applied
   2      6 |          6   6   6   6 |    18    18    18    18 |    72 | - | admitted and applied
   3      6 |          6   6   6   6 |    18    18    18    18 |    72 | - | admitted and applied
   4     10 |          6   6   6  10 |    18    18    18    14 |    68 | - | admitted and applied
   5     10 |          6   6  10  12 |    18    18    14    10 |    60 | - | admitted and applied
   6     10 |          6  10  14  14 |    18    14     8     6 |    46 | - | admitted and applied
   7     10 |         10  16  19  16 |    14     6     0     6 |    26 | - | admitted and applied
   8     10 |         18  25  25  16 |     4    -7    -6     8 |    51 | hub depot shop | admitted and applied
   9     10 |         32  38  28  15 |   -15   -22    -8    12 |  147! | works hub depot shop | admitted and applied
  10     10 |         54  48  28  13 |   -43   -34   -11    12 |  276! | works hub depot shop | admitted and applied
  11     10 |         78  54  28  13 |   -73   -52   -14    16 |  433! | works hub depot shop | admitted and applied
  12     10 |        100  63  29  11 |   -95   -70   -11    18 |  546! | works hub depot shop | admitted and applied
  13     10 |        120  73  26  10 |  -104   -81   -12    18 |  609! | works hub depot shop | admitted and applied
  14     10 |        134  76  25  10 |   -99   -75   -12    24 |  582! | works hub depot shop | admitted and applied
  15     10 |        134  72  25   7 |   -75   -46    -4    24 |  399! | works hub depot shop | admitted and applied
  16     10 |        118  57  18   7 |   -27     7    21    24 |  133! | works hub depot shop | admitted and applied
  17     10 |         80  24   6   7 |    50    89    68    32 |  239! | works hub depot shop | admitted and applied
  18     10 |          8   0   0   3 |   160   203   132    33 |  528! | works hub depot | admitted and applied
  19     10 |          0   0   0   2 |   278   287   147    30 |  742! | works hub depot | admitted and applied
  20     10 |          0   0   0   4 |   358   311   151    27 |  847! | works hub depot | admitted and applied
```

The warnings start in week 8, when the orders placed while ignoring the supply line lift the positions downstream past 60, and they keep coming while the stock piles up upstream: an order of none still warns when the position is already past the target, since the guard reads the position after the order, not what the order itself adds (the designer's choice). The warnings never block, so the run is level 1's, week for week, and the cost shows the price of the amplification.

The tests, `uv run --frozen pytest notes/mission-3/games/supply_chain/level2/tests -v`, run of Fri 01 Jan 2027 21:09; the header lines naming the platform and the local root folder are left out, and the test path is shortened to the file name:

```text
============================= test session starts ==============================
collecting ... collected 23 items

test_crate_relay_l2.py::test_an_order_reaches_its_supplier_a_week_later_and_its_crates_two_weeks_after PASSED [  4%]
test_crate_relay_l2.py::test_a_supplier_out_of_stock_backlogs_and_the_lead_time_lengthens PASSED [  8%]
test_crate_relay_l2.py::test_a_weeks_orders_land_in_any_order_with_the_same_state PASSED [ 13%]
test_crate_relay_l2.py::test_an_echelon_orders_only_from_its_own_supplier PASSED [ 17%]
test_crate_relay_l2.py::test_any_echelon_may_open_close_and_assess_and_the_chain_stays_in_flow_equilibrium PASSED [ 21%]
test_crate_relay_l2.py::test_an_echelon_orders_once_a_week PASSED [ 26%]
test_crate_relay_l2.py::test_the_week_closes_only_when_every_echelon_has_ordered PASSED [ 30%]
test_crate_relay_l2.py::test_an_order_past_the_target_counting_the_supply_line_warns_and_is_not_blocked[24-False] PASSED [ 34%]
test_crate_relay_l2.py::test_an_order_past_the_target_counting_the_supply_line_warns_and_is_not_blocked[25-True] PASSED [ 39%]
test_crate_relay_l2.py::test_the_weeks_cost_is_a_metric_compared_with_its_range PASSED [ 43%]
test_crate_relay_l2.py::test_the_point_of_sale_changes_demand_from_outside_and_the_close_reads_it PASSED [ 47%]
test_crate_relay_l2.py::test_each_fact_is_read_through_one_hookup_with_its_procedure PASSED [ 52%]
test_crate_relay_l2.py::test_a_stock_ledger_gone_dark_stops_the_close_and_nothing_crashes PASSED [ 56%]
test_crate_relay_l2.py::test_a_pipeline_of_the_wrong_length_from_outside_refuses_the_close PASSED [ 60%]
test_crate_relay_l2.py::test_a_malformed_outside_change_refuses_the_close_not_crashed[change0] PASSED [ 65%]
test_crate_relay_l2.py::test_a_malformed_outside_change_refuses_the_close_not_crashed[change1] PASSED [ 69%]
test_crate_relay_l2.py::test_a_malformed_order_is_refused_not_crashed[params0] PASSED [ 73%]
test_crate_relay_l2.py::test_a_malformed_order_is_refused_not_crashed[params1] PASSED [ 78%]
test_crate_relay_l2.py::test_a_malformed_order_is_refused_not_crashed[params2] PASSED [ 82%]
test_crate_relay_l2.py::test_a_malformed_order_is_refused_not_crashed[params3] PASSED [ 86%]
test_crate_relay_l2.py::test_a_malformed_order_is_refused_not_crashed[params4] PASSED [ 91%]
test_crate_relay_l2.py::test_a_malformed_order_is_refused_not_crashed[None] PASSED [ 95%]
test_crate_relay_l2.py::test_what_the_supplier_owes_counts_in_the_supply_line PASSED [100%]

============================== 23 passed in 0.21s ==============================
```

R-4's core is all shown at level 2, with every role and guard in place: an order and its shipment resolved across their delays, and a supplier out of stock backlogging; one role per echelon (an echelon orders only from its own supplier, and any echelon opens, closes and assesses); the guards (once a week, the close only after every order, the target's warning, and the books balancing against a pipeline cut short from outside); and the hookups (the point of sale, each fact read through one source, and a stock ledger gone dark). Level 1's 18 tests still pass unchanged.

**What level 2 leaves out, and why (R-11).** It models what the genre's insight needs, the delays, the roles, the order rules and the cost, and leaves these for level 3:

- *The ledger* (C-P4): the cost is a fact and a metric; an account per echelon, the genre's cost per team, adds accounting no level 2 question asks.
- *The amplification measure*, the ratio of order spreads over a window of weeks: the metric part has no window form (friction note 6), and the run's table shows the amplification already.
- *What each role may see*: every fact is read by every role here, where the genre shows each player only its own. Limiting it needs the listing's and the sensors' reads per role, a larger change than level 2's question.
- *The finer hookups*: the supplier's acknowledgment with partial fills and slipping dates (H2), carrier scans per shipment (H4) and visibility events (H5) are folded into one ship-notice reading of each pipeline.
- *Random or seasonal demand, capacity limits, lost sales, order and transport costs, and a wall-clock cut-off for the week's orders* (which would need a sequencing rule, friction note 3); and the couplings, potentials, playbooks and response paths of level 3.

**The level's change.** Three new files, 450 lines (the game 258, its tests 183, their `conftest.py` 9), and this section; no line of level 1 edited (`git diff --stat` against level 1, in the trace). The level 2 command puts level 1's folder on the path, because the level 2 file imports it by name.

## Level 3: exhaustive

`level3/crate_relay_l3.py` is level 3 in one file: it imports level 2's `crate_relay_l2`, and through it level 1, and edits no line of either (R-11). It takes level 2's declaration and adds to it by `dataclasses.replace`:

- **the timekeeper**: the spike's open question 1 is answered by a clock role's move. Only the timekeeper opens the chain and closes the week, and it orders nothing. Every order spends a week in the mail, so a week's orders still commute and the base filling suffices: no sequencing rule is declared and no node runs (default 2);
- **what each role may see** (the spike's information rules): each echelon is granted a read of its books, and its order's relevant information is narrowed to them: its counts and order, what its customer asks (the shop: the demand), and its supply line. The supplier's mail and backlog hold this echelon's orders alone, so they count as its own record. No echelon sees another's stock. `game(shared_demand=True)` is the variant after LPW-SMR and CDRS, a revision that shows every echelon the demand;
- **the ledger**: an account per echelon, holding its orders and the counts each close read, and the chain's record of the base's own refusals and assessments. The custodian's pipeline links each entry to its chain's last. An account gives the echelon's cost week by week without reading the game back;
- **the amplification measure**: over a window of 8 weeks of demand and orders, which the close keeps as a fact, the largest ratio of an echelon's order spread to its customer's (after CDKS, p. 8), with 2.0 as its acceptable range. A customer's spread under one crate counts as one, so a flat demand gives a finite ratio (the designer's);
- **the order-up-to coupling**: the cost-minimising rule of CDKS (p. 9) answers a new SHOULD guard on each order: is the order within 4 crates of what the customer asks plus the gap between the desired position and the position, supply line counted? It warns and never blocks;
- **the playbook**: two plays for every echelon, count the supply line and do not over-react, after the two rules Senge drew from the game (MM-24, pp. 17 and 18), in byoo's words;
- **the potential**: the week's chain cost, a function of the metric vector the game provides (C-P3.8). No improvement rule binds it, since no action's estimate moves it within the week: an order's effect arrives weeks later, and the close is the law of motion;
- **six hookups**: the order desk (H1's record), the supplier's acknowledgments (H2: accepted, filled in part, backordered), carrier scans of shipments on the road (H4), the works' production steps as visibility events (H5), the stock ledger (H6) and the point of sale (H7). No network call and no credential.

The command plays level 2's 20 weeks with level 1's policy. Each row adds the amplification (`!` past a range) and the echelons whose orders strayed from the order-up-to rule. After the weeks, each account is drawn from the ledger: its entries, the crates it ordered, and the cost of the weeks it counted. Run Fri 01 Jan 2027, 22:28:

```sh
PYTHONPATH=spec:tests:notes/mission-3/games/supply_chain/level1:notes/mission-3/games/supply_chain/level2 uv run --frozen python notes/mission-3/games/supply_chain/level3/crate_relay_l3.py
```

```text
open the chain: admitted and applied
week demand | orders works hub depot shop | net works hub depot shop | cost amp | off the rule
   1      6 |          6   6   6   6 |    18    18    18    18 |   72   0.00  | -
   2      6 |          6   6   6   6 |    18    18    18    18 |   72   0.00  | -
   3      6 |          6   6   6   6 |    18    18    18    18 |   72   0.00  | -
   4     10 |          6   6   6  10 |    18    18    18    14 |   68   1.00  | shop
   5     10 |          6   6  10  12 |    18    18    14    10 |   60   1.28  | depot shop
   6     10 |          6  10  14  14 |    18    14     8     6 |   46   1.59  | hub depot shop
   7     10 |         10  16  19  16 |    14     6     0     6 |   26   1.92  | works hub depot
   8     10 |         18  25  25  16 |     4    -7    -6     8 |   51   2.13! | works hub depot shop
   9     10 |         32  38  28  15 |   -15   -22    -8    12 |  147!  2.24! | works hub shop
  10     10 |         54  48  28  13 |   -43   -34   -11    12 |  276!  2.74! | works hub depot shop
  11     10 |         78  54  28  13 |   -73   -52   -14    16 |  433!  4.29! | works depot shop
  12     10 |        100  63  29  11 |   -95   -70   -11    18 |  546!  4.02! | works hub depot shop
  13     10 |        120  73  26  10 |  -104   -81   -12    18 |  609!  4.23! | works hub depot shop
  14     10 |        134  76  25  10 |   -99   -75   -12    24 |  582!  6.78! | works hub depot shop
  15     10 |        134  72  25   7 |   -75   -46    -4    24 |  399! 10.97! | works hub depot shop
  16     10 |        118  57  18   7 |   -27     7    21    24 |  133!  3.79! | works hub depot shop
  17     10 |         80  24   6   7 |    50    89    68    32 |  239!  3.03! | works hub depot shop
  18     10 |          8   0   0   3 |   160   203   132    33 |  528!  3.49! | works
  19     10 |          0   0   0   2 |   278   287   147    30 |  742!  3.74! | shop
  20     10 |          0   0   0   4 |   358   311   151    27 |  847!  4.04! | shop
each account, from the ledger: entries, crates ordered, cost of the weeks it counted
  works   40   922   2225
  hub     40   586   1875
  depot   40   305    714
  shop    40   188    359
the chain record: 20 entries
```

The order-up-to rule flags the shop in week 4, the first week of the higher demand. The rule would rebuild the supply line for 10 crates a week at once, and the policy adds only the step. The amplification passes its range in week 8, a week before the cost does, and peaks in week 15, when the works orders 134 crates against a shop ordering 7. The four accounts' costs sum to 5,173 tokens, the sum of the week costs from the start through week 19: each close logs the counts its week opened with.

The tests, `uv run --frozen pytest notes/mission-3/games/supply_chain/level3/tests -v`, run of Fri 01 Jan 2027 22:41. The header lines naming the platform and the local root folder are left out, and the test path is shortened to the file name:

```text
============================= test session starts ==============================

test_crate_relay_l3.py::test_an_order_and_its_shipment_still_resolve_across_their_delays PASSED [  3%]
test_crate_relay_l3.py::test_the_week_advances_only_by_the_timekeepers_move PASSED [  6%]
test_crate_relay_l3.py::test_a_weeks_orders_land_in_any_order_with_the_same_state PASSED [ 10%]
test_crate_relay_l3.py::test_each_echelon_sees_its_own_books_and_the_shared_demand_is_a_revision PASSED [ 13%]
test_crate_relay_l3.py::test_the_listing_gives_an_echelon_its_rows_its_books_and_the_plays PASSED [ 17%]
test_crate_relay_l3.py::test_the_playbook_is_guidance_and_changes_no_move PASSED [ 20%]
test_crate_relay_l3.py::test_each_echelon_keeps_an_account_that_drills_into_the_chain_cost PASSED [ 24%]
test_crate_relay_l3.py::test_the_chain_record_holds_the_bases_own_refusals_and_assessments_linked_in_order PASSED [ 27%]
test_crate_relay_l3.py::test_the_amplification_over_a_window_the_close_keeps_is_a_metric_with_its_range PASSED [ 31%]
test_crate_relay_l3.py::test_the_order_up_to_coupling_warns_an_order_far_from_the_rule[2-False] PASSED [ 34%]
test_crate_relay_l3.py::test_the_order_up_to_coupling_warns_an_order_far_from_the_rule[10-False] PASSED [ 37%]
test_crate_relay_l3.py::test_the_order_up_to_coupling_warns_an_order_far_from_the_rule[1-True] PASSED [ 41%]
test_crate_relay_l3.py::test_the_order_up_to_coupling_warns_an_order_far_from_the_rule[11-True] PASSED [ 44%]
test_crate_relay_l3.py::test_carrier_scans_gone_dark_leave_the_coupling_undetermined_and_the_refusal_logged PASSED [ 48%]
test_crate_relay_l3.py::test_each_fact_is_read_through_one_of_six_hookups_with_its_procedure PASSED [ 51%]
test_crate_relay_l3.py::test_the_amplification_is_the_works_spread_when_only_the_works_varies PASSED [ 55%]
test_crate_relay_l3.py::test_a_malformed_window_from_outside_is_refused_not_crashed[x-True] PASSED [ 58%]
test_crate_relay_l3.py::test_a_malformed_window_from_outside_is_refused_not_crashed[window1-True] PASSED [ 62%]
test_crate_relay_l3.py::test_a_malformed_window_from_outside_is_refused_not_crashed[None-True] PASSED [ 65%]
test_crate_relay_l3.py::test_a_malformed_window_from_outside_is_refused_not_crashed[window3-True] PASSED [ 68%]
test_crate_relay_l3.py::test_a_malformed_window_from_outside_is_refused_not_crashed[window4-True] PASSED [ 72%]
test_crate_relay_l3.py::test_a_malformed_window_from_outside_is_refused_not_crashed[window5-False] PASSED [ 75%]
test_crate_relay_l3.py::test_a_malformed_window_from_outside_is_refused_not_crashed[window6-False] PASSED [ 79%]
test_crate_relay_l3.py::test_a_malformed_fact_leaves_the_coupling_undetermined_not_failed[hub_mail-value0] PASSED [ 82%]
test_crate_relay_l3.py::test_a_malformed_fact_leaves_the_coupling_undetermined_not_failed[hub_inbound-value1] PASSED [ 86%]
test_crate_relay_l3.py::test_the_coupling_counts_what_the_supplier_owes PASSED [ 89%]
test_crate_relay_l3.py::test_a_malformed_order_is_refused_before_the_coupling_not_crashed[params0] PASSED [ 93%]
test_crate_relay_l3.py::test_a_malformed_order_is_refused_before_the_coupling_not_crashed[params1] PASSED [ 96%]
test_crate_relay_l3.py::test_a_malformed_order_is_refused_before_the_coupling_not_crashed[None] PASSED [100%]

============================== 29 passed in 0.55s ==============================
```

R-4's core holds at level 3 with every part in place, and the situation of the spike's section 4 is shown, save what the list below leaves out. Its participants and positions are the four echelons and the timekeeper. Its actions are the orders, granted per echelon. Its information is each echelon's books, with the shared-demand variant. Its control is the laws of motion, with the coupling judging each order. Its outcomes and payoffs are the metrics, the potential and the accounts. Levels 1 and 2's 18 and 23 tests still pass unchanged, and the three levels' 70 tests pass in one process.

**What level 3 still leaves out, and why (R-11).**

- *A wall-clock cut-off for the week's orders*: late orders would need a batch closed by time under a sequencing rule, and so the node (spike, open question 1). The genre has no late order, since every stage orders every week (CDKS, p. 6), so the timekeeper's move answers it.
- *Random or seasonal demand, capacity limits, lost sales, and order and transport costs*: the genre's standard game has none of them (ST-WEB; CDKS, p. 6). Each is a change of the world model the sources do not ask for.
- *The other variants* (shared stock after CD-06, known constant demand after CDKS): each is a revision of the reads or of the world like the one shown, and adds no new kind of saying.
- *Response paths*: no source of the genre gives one beyond the plays, and the fishery's paths are WP36's.
- *The ship notice* (H3), a source at level 2: what left is the first reading of the road, so level 3 gives the road to the carrier scans, and two sources may not claim one fact (`bind`).
- *Each order as a case* (placed, acknowledged, shipped, received), and so *the ledger's entries for acknowledgment, shipment and receipt*: an order here is a count in a pipeline, moved by the close's laws of motion. A case per order would make the delays queued moves settled by later readings, the fieldsite's form (spike, open question 2), not the genre's.
- *Readings that disagree with the facts* (DR-08): the stand-in world holds one record per fact, so a reading is the fact. A disagreement needs a second record beside it, the game's own count, and a rule for which stands (spike, open question 4).
- *Section 2.2's other measures*: phase lag, the rule's alpha and beta as diagnostics, and the orders' deviation from equilibrium. Each is another measure over the same window and adds no new kind of saying; alpha and beta also need a fit over a player's orders, an estimator outside the game.
- *Order batching, price swings and shortage gaming* (LPW-SMR's other sources): each needs what the genre's game lacks, an ordering cycle longer than a week, prices, or rationing and cancelled orders (the designer's reading).

**The level's change.** Three new files, the game (323 lines), its tests (220) and their `conftest.py` (9), and this section. No line of levels 1 or 2 is edited (`git diff --stat` in the trace). The command puts the folders of levels 1 and 2 on the path.
