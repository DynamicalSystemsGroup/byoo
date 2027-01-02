# The guild

This is a phase 3 design test of the contracts (WP40, D-2), not one of phase 5's examples. A guild keeps an open-source library on a hosted repository, and work is taken up from below: contributors claim it, the game checks the claim and credits the work. The research behind it is [`spike.md`](spike.md). The game is built at three levels, on the ACE's plan (WP40 amendment 1): level 1, simplistic, easy to build and deploy; level 2, pragmatic; level 3, exhaustive. Each level adds to the one below. Levels 2 and 3 will add their own sections here.

## Level 1: simplistic

[`level1/guild_level1.py`](level1/guild_level1.py) is the whole game, one file, written the way [`docs/guides/tool_library.py`](../../../../docs/guides/tool_library.py) is. An issue is a case, and it is either open or claimed. A claim names its claimant and is open only on an issue no one holds, so the first claim to arrive holds the issue and a second claim is refused as not afforded. A release reopens the issue. The game has a world model and rules only, on the base alone: no roles, metrics, ledger, hookups or sensors. Crediting the work from a credit reading, the claim limit and claim ageing are left for level 2, and the trace (`work-packages/WP40-G1.1-trace.md`) says why. The deploy record is [`level1/DEPLOY.md`](level1/DEPLOY.md).

The command, from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/guild/level1/guild_level1.py
```

Its output, run Fri 01 Jan 2027, 19:26, pasted whole. Each line says the base's decision, its first reason, and how the move ended (applied here), as the guide's `play()` does:

```text
alice claims i1:   admitted and applied; i1 is claimed
bob claims i1:     refused (not afforded); i1 is claimed
bob claims i2:     admitted and applied; i2 is claimed
alice releases i1: admitted and applied; i1 is open
bob claims i1:     admitted and applied; i1 is claimed
```

The tests, `uv run --frozen pytest notes/mission-3/games/guild/level1/tests -v`, run Fri 01 Jan 2027, 19:26, after WP40-L1b. This is the whole run from the collection line down, with each test's path prefix removed:

```text
collecting ... collected 16 items

test_a_claim_is_admitted_and_holds_the_issue PASSED [  6%]
test_a_claim_on_an_issue_already_claimed_is_refused_the_first_to_arrive_holds_it PASSED [ 12%]
test_a_release_reopens_the_issue_for_another_claim PASSED [ 18%]
test_any_contributor_may_release_a_claim_since_no_guard_sees_the_caller PASSED [ 25%]
test_a_release_of_an_issue_no_one_holds_is_refused PASSED [ 31%]
test_a_claim_naming_no_claimant_is_refused_not_crashed[params0] PASSED [ 37%]
test_a_claim_naming_no_claimant_is_refused_not_crashed[params1] PASSED [ 43%]
test_a_claim_naming_no_claimant_is_refused_not_crashed[params2] PASSED [ 50%]
test_an_unknown_card_issue_or_action_is_refused_not_crashed[request_0] PASSED [ 56%]
test_an_unknown_card_issue_or_action_is_refused_not_crashed[request_1] PASSED [ 62%]
test_an_unknown_card_issue_or_action_is_refused_not_crashed[request_2] PASSED [ 68%]
test_an_unknown_card_issue_or_action_is_refused_not_crashed[request_3] PASSED [ 75%]
test_the_line_says_how_the_move_ended_and_with_no_result_the_decision_alone PASSED [ 81%]
test_a_refusal_with_no_reason_says_refused_not_a_crash PASSED [ 87%]
test_an_issue_given_as_a_list_is_refused_with_no_stage_to_show PASSED [ 93%]
test_the_command_plays_the_game_and_prints_its_moves PASSED [100%]

============================== 16 passed in 0.18s ==============================
```

Level 1's core under R-4 is a claim admitted (the first test) and a claim refused because the issue is already held (the second). A claim refused past the claim limit is not in this model: the limit counts claims across issues by claimant, and this level keeps no claimant (friction note F-1 says what keeping one takes).

## Level 2: pragmatic

[`level2/guild_level2.py`](level2/guild_level2.py) is the game, one file, restored from WP40-G1's paused commit `10f0b8a33` as a change on top of level 1. It imports level 1 unedited (its issues, accounts, stage map and claim check) and adds what the spike's sketch needs for useful insight: the roles contributor, maintainer and curator with their grants; the claim limit, over the host's count of open assignments (a derived kind); claim ageing against a clock sensor; credit from the credit tool's reading through a sensor, where the credit move takes no amount and credits the reading's value; the credit weights as the game version, so a reweighting is a revision; and the registry ledger, whose entries name the reading they rest on. Its hookups are emulated, with no network call and no credential: the host's events (H1), the credit tool (H2), assignment (H4) and the accounts (H6). The moves are played in process on the base, with no node.

The command, from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/guild/level2/guild_level2.py
```

Its output, run Fri 01 Jan 2027, 21:00, pasted whole. Each line shows how the move ended, or every reason that refused it (C-P2.11 stacks them). Lines in brackets are events outside the game:

```text
guild, weights w1; claim limit 2, age limit 30 days
  tok-alice claim   i1 claimant=alice -> admitted and applied
  tok-bob   claim   i1 claimant=bob   -> refused (claim, claimed_at, not admissible, not afforded, not permissible to the role)
  tok-alice claim   i2 claimant=alice -> admitted and applied
  tok-alice claim   i3 claimant=alice -> refused (not admissible, under_claim_limit)
  [host: alice's pull request closes i1; the credit tool runs under w1: i1 5.0]
  tok-cy    credit  i1 amount=100.0   -> refused (credit, malformed draft)
  tok-alice credit  i1                -> refused (credit, not permissible to the role)
  tok-cy    credit  i1                -> admitted and applied
  [clock: 30 days on]
  tok-mia   expire  i2                -> admitted and applied
  tok-bob   claim   i2 claimant=bob   -> admitted and applied
  [host: bob's pull request closes i2; the credit tool runs under w1: i2 4.5]
  [revision: weights w2 in force; the tool still on w1]
  tok-cy    credit  i2                -> refused (credit_read, not admissible)
  [the credit tool reruns under w2: i1 3.0, i2 4.0]
  tok-cy    credit  i2                -> admitted and applied
registry:
  claimed  i1 by alice {'claimant': 'alice'} {'guild': 'w1'}
  claimed  i2 by alice {'claimant': 'alice'} {'guild': 'w1'}
  credited i1 by cy    {'cred': 5.0, 'merged_by': 'alice', 'claimant': 'alice', 'reading': ('contribution credit', 'credit run, weights w1')} {'guild': 'w1'}
  claimed  i2 by bob   {'claimant': 'bob'} {'guild': 'w1'}
  credited i2 by cy    {'cred': 4.0, 'merged_by': 'bob', 'claimant': 'bob', 'reading': ('contribution credit', 'credit run, weights w2')} {'guild': 'w2'}
```

The tests, `uv run --frozen pytest notes/mission-3/games/guild/level2/tests -v`, run Fri 01 Jan 2027, 21:11, after the review's round A. This is the whole run from the collection line down, with each test's path prefix removed:

```text
collecting ... collected 14 items

test_a_claim_is_admitted_and_credited_from_a_credit_reading_through_a_sensor PASSED [  7%]
test_a_claim_on_an_issue_already_claimed_is_refused_the_first_to_arrive_holds_it PASSED [ 14%]
test_a_claim_past_the_claim_limit_is_refused_until_a_release_or_a_merge_frees_one PASSED [ 21%]
test_a_claim_on_an_issue_not_labelled_help_wanted_is_refused PASSED [ 28%]
test_credit_waits_for_the_claimants_merge_and_a_credit_reading_both_read PASSED [ 35%]
test_a_credit_reading_that_is_not_a_number_of_credit_is_refused PASSED [ 42%]
test_credit_takes_no_amount_and_only_a_curator_credits_only_a_contributor_claims PASSED [ 50%]
test_a_maintainer_expires_a_claim_only_past_the_age_limit_and_the_issue_reopens PASSED [ 57%]
test_a_reweighting_is_a_revision_and_a_reading_under_the_old_weights_is_refused PASSED [ 64%]
test_bad_inputs_are_refused_not_crashed PASSED [ 71%]
test_any_contributor_may_claim_in_anothers_name_and_release_anothers_claim_f18 PASSED [ 78%]
test_an_assignee_that_is_not_text_on_the_host_is_not_counted_not_crashed PASSED [ 85%]
test_level_2_extends_level_1_its_issues_accounts_and_claim_check PASSED [ 92%]
test_the_command_plays_a_season_and_prints_its_moves_and_the_registry PASSED [100%]

============================== 14 passed in 0.21s ==============================
```

R-4's core is shown by the first three tests: a claim admitted and credited from a reading through a sensor; a claim refused because the issue is held; and a claim refused past the limit. The other core items have their own tests: roles, claim ageing, credit from readings only, and weights as revisions.

**Left out at level 2, and why (R-11):**

- **The steward and `distribute` (H5, payouts):** allocating from the registry needs a rule of S04's or S15's kind, which the spike leaves open; the registry already records what such a rule would read.
- **The metrics** (credit concentration, stale claims, time to first response): they are measured across contributors and over intervals, while facts are held per issue (F-5, F-8), so each needs more derived kinds and an estimate. The level's insight does not rest on them; level 3.
- **The submitted stage:** a reading cannot move a stage (F-7), so the merge is a guard on the credit move.
- **H3 (standards readings), H7, the playbook and the fake-account review:** level 3's, with couplings and potentials.
- **Retroactive re-credit** (S03's retroactive weights): a credited issue is closed, so a rerun under new weights does not change a credit already entered.
- **"Only the claimant releases":** no guard sees the caller in `spec/` yet (F-4; base defect 18), so any contributor may release a claim.

**The level's change (R-11).** Two new files: the game, 316 lines, and its tests, 185 lines. This README gains this section. No line of level 1 was edited: `git diff --stat` against dev shows `level1/` unchanged.
