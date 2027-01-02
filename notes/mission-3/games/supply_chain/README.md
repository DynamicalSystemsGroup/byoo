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
