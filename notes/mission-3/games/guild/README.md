# The guild

This is a phase 3 design test of the contracts (WP40, D-2), not one of phase 5's examples. A guild keeps an open-source library on a hosted repository, and work is taken up from below: contributors claim it, the game checks the claim and credits the work. The research behind it is [`spike.md`](spike.md). The game is built at three levels, on the ACE's plan (WP40 amendment 1): level 1, simplistic, easy to build and deploy; level 2, pragmatic; level 3, exhaustive. Each level adds to the one below. Levels 2 and 3 will add their own sections here.

## Level 1: simplistic

[`level1/guild_level1.py`](level1/guild_level1.py) is the whole game, one file, written the way [`docs/guides/tool_library.py`](../../../../docs/guides/tool_library.py) is. An issue is a case, and it is either open or claimed. A claim names its claimant and is open only on an issue no one holds, so the first claim to arrive holds the issue and a second claim is refused as not afforded. A release reopens the issue. The game has a world model and rules only, on the base alone: no roles, metrics, ledger, hookups or sensors. Crediting the work from a credit reading, the claim limit and claim ageing are left for level 2, and the trace (`work-packages/WP40-G1.1-trace.md`) says why. The deploy record is [`level1/DEPLOY.md`](level1/DEPLOY.md).

The command, from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/guild/level1/guild_level1.py
```

Its output, run Fri 01 Jan 2027, 18:36, pasted whole:

```text
alice claims i1:   admitted; i1 is claimed
bob claims i1:     refused (not afforded); i1 is claimed
bob claims i2:     admitted; i2 is claimed
alice releases i1: admitted; i1 is open
bob claims i1:     admitted; i1 is claimed
```

The tests, `uv run --frozen pytest notes/mission-3/games/guild/level1/tests -v`, run Fri 01 Jan 2027, 18:37. This is the whole run from the collection line down, with each test's path prefix removed:

```text
collecting ... collected 12 items

test_a_claim_is_admitted_and_holds_the_issue PASSED [  8%]
test_a_claim_on_an_issue_already_claimed_is_refused_the_first_to_arrive_holds_it PASSED [ 16%]
test_a_release_reopens_the_issue_for_another_claim PASSED [ 25%]
test_any_contributor_may_release_a_claim_since_the_game_keeps_no_claimant PASSED [ 33%]
test_a_release_of_an_issue_no_one_holds_is_refused PASSED [ 41%]
test_a_claim_naming_no_claimant_is_refused_not_crashed[params0] PASSED [ 50%]
test_a_claim_naming_no_claimant_is_refused_not_crashed[params1] PASSED [ 58%]
test_a_claim_naming_no_claimant_is_refused_not_crashed[params2] PASSED [ 66%]
test_an_unknown_card_issue_or_action_is_refused_not_crashed[request_0] PASSED [ 75%]
test_an_unknown_card_issue_or_action_is_refused_not_crashed[request_1] PASSED [ 83%]
test_an_unknown_card_issue_or_action_is_refused_not_crashed[request_2] PASSED [ 91%]
test_the_command_plays_the_game_and_prints_its_moves PASSED [100%]

============================== 12 passed in 0.16s ==============================
```

Level 1's core under R-4 is a claim admitted (the first test) and a claim refused because the issue is already held (the second). A claim refused past the claim limit is not in this model: the limit counts claims across issues by claimant, and this level keeps no claimant that a guard could read.
