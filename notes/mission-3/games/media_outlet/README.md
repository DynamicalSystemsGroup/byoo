# The media outlet

This is a phase 3 design test of byoo's contracts (WP40, R-9), not one of phase 5's examples. It lives beside the spike it is built from, [`spike.md`](spike.md). The case is a small outlet with a paid newsletter and a social account. It has an editorial loop and a marketing loop, and it is the qualitative case of the five. Platforms appear only as kinds of system.

The game is built at three levels, the ACE's plan for WP40: simplistic, pragmatic and exhaustive. Each level lives in its own folder and imports the one below. Each level has its own section here.

## Level 1: simplistic

[`level1/media_outlet.py`](level1/media_outlet.py) is a bare game in one file: the world model and the rules on the base alone. It has no roles, metrics, ledger, hookups or sensors.

- **Cases and stages.** An issue moves *proposed*, *drafted*, *reviewed*, *sent*, *assessed*. A post is *posted*.
- **Rules.** Each action is open at one stage. The proposal carries a topic and its news values as free words. The review carries a judgement on each of the code's four principles, each with a reason in words, and a score is refused. The send names a segment: all, free or paid. The assessment carries a reader's reply, and the post carries its text. Proposing is open only for an issue's case, and posting only for a post's.
- **What the base checks, and what is left out.** The base checks that these words are well formed, then keeps them nowhere. Keeping them is the ledger's work, and reading the numbers beside them is the sensors' work; both come at level 2.
- **The core at level 1.** The editorial move (an issue through its stages to sent) and the marketing move (a post). A send repeated under its identity by the same card resolves once; the platform gives no once-only send (spike S17), and the base's move identity stands in for it.
- **Choices no source makes.** The case names and the cards are the designer's. So is collapsing the post's drafted and read stages into *posted*.

The deploy record is [`level1/DEPLOY.md`](level1/DEPLOY.md): 1 file, 145 lines and 3 command lines, from an empty folder to a running game.

Run from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/media_outlet/level1/media_outlet.py
uv run --frozen pytest notes/mission-3/games/media_outlet/level1/tests -v
```

Its output, pasted whole (Fri 01 Jan 2027, 19:26 EST, after WP40-L1b). Each line says the base's decision, its first reason if any, and how the move ended (applied here), then the case's stage:

```text
tok-ed   propose  i1: admitted and applied; i1 is proposed
tok-wri  draft    i1: admitted and applied; i1 is drafted
tok-ed   send     i1: refused (not afforded); i1 is drafted
tok-ed   review   i1: refused (malformed draft); i1 is drafted
tok-ed   review   i1: admitted and applied; i1 is reviewed
tok-ed   send     i1: admitted and applied; i1 is sent
tok-mar  post     p1: admitted and applied; p1 is posted
tok-ed   assess   i1: admitted and applied; i1 is assessed
```

The tests, pasted whole, with the root shown as `$BYOO`:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0 -- $BYOO/.venv/bin/python
cachedir: .pytest_cache
rootdir: $BYOO
configfile: pyproject.toml
collecting ... collected 8 items

notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_editorial_move_takes_an_issue_through_its_stages_to_sent PASSED [ 12%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_marketing_move_posts PASSED [ 25%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_an_issue_is_sent_only_once_reviewed PASSED [ 37%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_an_issue_is_sent_once_and_a_repeat_under_its_identity_resolves_once PASSED [ 50%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_bad_inputs_are_refused_not_crashed PASSED [ 62%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_the_line_says_how_the_move_ended_and_with_no_result_the_decision_alone PASSED [ 75%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_a_refusal_with_no_reason_says_refused_not_a_crash PASSED [ 87%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_a_case_given_as_a_list_is_refused_with_no_stage_to_show PASSED [100%]

============================== 8 passed in 0.06s ===============================
```

## Level 2: pragmatic

[`level2/media_outlet2.py`](level2/media_outlet2.py) is one file that imports level 1's game and edits none of it. It takes level 1's declaration and fills four more slots. What it adds was restored from the paused G3 commit `bc1fe16e1`:

- **Roles.** The editor proposes, reviews, sends and assesses. The writer drafts. The marketer posts and reads the feed's counts. One card, `tok-solo`, holds all three roles (S8). The editor is granted the metrics but not the post counts, the designer's answer to open question 11.
- **Metrics.** Churn, the regularity shortfall and the revenue shortfall, each with its range. Regularity and revenue grow when things go well, so each is stated as a shortfall against a target (open question 9). Opens and the feed's counts are read and shown but are never metrics, and `MEASURES_ONLY` names them so that promoting one would show in a diff (open question 8).
- **The ledger.** The topic's news values, the review's judgement on the four principles, and a reader's reply reach the desk log as words a person reports. No metric, condition or guard reads them.
- **Hookups, all emulated.** The subscription list, the payment processor and the social feed share one emulated world. Each sensor names its system and its procedure. The send and the post get their receipts from the system they act on. A post past the feed's write budget is warned, not refused.
- **Shapes.** The list's counts and the budget have declared shapes (C-P1.13). A malformed reading from outside therefore leaves a guard or a metric undetermined, and nothing crashes.

All four parts of the core (R-4) are named tests here: the editorial move with its receipt, the marketing move with its URI and content id, the engagement reading through the feed's sensor, and the judgement carried in words beside the numbers.

**What level 2 leaves out, and why (R-11).** Each item would add machinery the insight here does not need, and each is level 3's.

- The monthly forecast of paid readers (the sketch's law of motion): no check asks for one yet.
- Readings per member, and the two systems of record that both hold a paid status (open question 2): the list is read as counts.
- Payment events as pushed signals that arrive out of order or twice (open question 3): churn is read as one count for the month.
- The post's *read* stage: it is folded into the marketer's read of the counts.
- The send that fails and is retried, and the feed's refusal past its budget (HTTP 429): every emulated system here succeeds.
- Offers and prices, and governance's slower loop.
- Three clocks at once (open question 6): nothing here needs a sequencing rule, so the game stays on the base filling (default 2).

**The level's change.** 3 files and 463 lines added, all under `level2/`, and 0 lines of level 1 edited. This is `git diff --stat bb8134bab -- level1 level2`, run in this folder, against level 1 as it stands on dev:

```text
.../games/media_outlet/level2/media_outlet2.py     | 302 +++++++++++++++++++++
.../games/media_outlet/level2/tests/conftest.py    |   8 +
.../level2/tests/test_media_outlet_level2.py       | 153 +++++++++++
3 files changed, 463 insertions(+)
```

Run from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/media_outlet/level2/media_outlet2.py
uv run --frozen pytest notes/mission-3/games/media_outlet/level2/tests -v
```

Its output, pasted whole (Fri 01 Jan 2027, 20:57 EST). It is level 1's script, with two reads of the post's counts and the metrics' assessment added. The indented lines are what the hookups gave and what the ledger holds:

```text
tok-ed   propose  i1: admitted and applied; i1 is proposed
tok-wri  draft    i1: admitted and applied; i1 is drafted
tok-ed   send     i1: refused (not permissible to the role); i1 is drafted
tok-ed   review   i1: refused (malformed draft); i1 is drafted
tok-ed   review   i1: admitted and applied; i1 is reviewed
tok-ed   send     i1: admitted and applied; i1 is sent
    receipt from the system of record: {'delivered': 180, 'email_status': 'sent'}
tok-mar  post     p1: admitted and applied; p1 is posted
    receipt from the system of record: {'cid': '98db43d3e97d', 'uri': 'feed://outlet/post/p1'}
tok-ed   counts   p1: refused (not permissible to the role); p1 is posted
tok-mar  counts   p1: admitted and applied; p1 is posted
    reading likes=41 from the social feed
    reading reposts=6 from the social feed
    reading views=900 from the social feed
tok-ed   assess   i1: admitted and applied; i1 is assessed
    reading opened=131 from the subscription list
tok-ed   a_y      -: admitted and applied
    metric churn = 0.037 (range 0.05) within
    metric regularity shortfall = 0.150 (range 0.1) outside
    metric revenue shortfall = 200.000 (range 200.0) within
beside the numbers, in the desk log (no metric reads them):
    proposed i1 by ed, reported: {'topic': 'harbour vote', 'news_values': 'relevance, conflict'}
    judged i1 by ed, reported: {'judgement': {'seek truth': 'checked, with reasons', 'minimise harm': 'checked, with reasons', 'act independently': 'checked, with reasons', 'be accountable': 'checked, with reasons'}}
    reply entered i1 by ed, reported: {'reply': 'a reader queried the date; checked, it was right'}
```

The tests, pasted whole, with the root shown as `$BYOO`:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0 -- $BYOO/.venv/bin/python
cachedir: .pytest_cache
rootdir: $BYOO
configfile: pyproject.toml
collecting ... collected 10 items

notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_editorial_move_sends_a_reviewed_issue_and_the_list_supplies_its_receipt PASSED [ 10%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_marketing_move_posts_and_the_feed_supplies_its_uri_and_content_id PASSED [ 20%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_engagement_reaches_the_game_only_as_a_reading_through_the_feed_sensor PASSED [ 30%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_the_judgement_is_carried_in_words_in_the_ledger_beside_the_metrics PASSED [ 40%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_roles_split_the_moves_and_one_person_may_hold_all_three PASSED [ 50%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_metrics_that_grow_are_stated_as_shortfalls_and_assessed_against_their_ranges PASSED [ 60%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_a_post_past_the_write_budget_warns_and_is_not_refused PASSED [ 70%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_a_send_repeated_under_its_identity_actuates_once PASSED [ 80%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_bad_inputs_are_refused_not_crashed PASSED [ 90%]
notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py::test_malformed_readings_from_outside_are_refused_or_warned_not_crashed PASSED [100%]

============================== 10 passed in 0.09s ==============================
```

## Level 3: exhaustive

[`level3/media_outlet3.py`](level3/media_outlet3.py) imports level 2's game and edits neither lower level. From level 2's list of what it left out, it adds:

- **Members and two systems of record** (open question 2). Each member is read apart: the list holds its status and where it came from, the processor its subscription's status. Revoking access is a move under a MUST guard, answered by a coupling that reconciles the two records. Where the records share no known status, the guard cannot be determined.
- **Payment events** (open question 3). They arrive out of order and once twice (S19). The endpoint takes each id once and none older than the member's last, and counts each lapse once. The game sees the result only through the processor's sensor.
- **The send that fails, and late receipts** (S17). A failed send waits queued with no receipt. A repeat under its identity is not sent again, and a send under another identity is refused while the first is in flight. The platform's retry comes back as a late receipt, which settles the send first at the next resolution. Level 2's delivered count of 0, its stand-in for a count the list did not hold, is gone: that send now waits queued too.
- **The feed** (S14, S20). Past its write budget the feed refuses the post (HTTP 429), so the post waits until the window refills. A post that asks for likes and shares is demoted. It gets the same receipt as any post, and only a later reading of its views shows the demotion. The post's *read* stage keeps the marketer's note in words.
- **The price and the forecast** (S4, S5, S7). A publisher, governance's role, sets the price, and its terms go to the ledger as words. The monthly forecast of paid readers, from churn and conversion, with lifetime value, runs only for the price move's SHOULD NOT guard against a rise while paid readers are forecast to fall. The revenue metric reads the price.
- **Deliverability's response path** (S12). The send has a band on the reported spam rate: a warning past 0.10% and a refusal past 0.30%. A play says what to do.
- **The playbook, and governance's loop.** There are seven plays, by role and stage, and the listing returns them. Governance revises the metrics' ranges and the send's segments as a new version of the game, and play goes on.

**Sequencing.** The spike names no sequencing rule, and the model needs none: no guard reads a clock, a late receipt settles first on the base filling, and the order of payment events is the endpoint's. The three clocks (weekly issues, hourly posts, monthly renewals) are played in process (default 2).

**What level 3 still leaves out, and why (R-11).** A potential: the spike configures none and no source gives one. The payment events as signals with their own sequence index (C-B1.16): that is the node's machinery, and the outcome here is the same without it. Sourcing, contributors, the copy desk and the audience editor: the spike leaves these to the world. Aggregate counts that follow each member's change: the members are a sample the designer chose. The payment events' signature checks and their retries for up to three days (S19, H3): the endpoint is given events already checked and delivered. The sender's authentication and one-click unsubscribe (S12, H2): the spam band stands in for the mailbox providers' filtering.

**The level's change.** 3 files and 654 lines added, all under `level3/`, with 0 lines of levels 1 and 2 edited. Level 3 restates about 40 lines of level 2 that it could not reach by import: the binding, the authority's cards, the log's word kinds and the sensors' lists. This is `git diff --stat dev -- level1 level2 level3`, run in this folder:

```text
 .../games/media_outlet/level3/media_outlet3.py     | 413 +++++++++++++++++++++
 .../games/media_outlet/level3/tests/conftest.py    |   8 +
 .../level3/tests/test_media_outlet_level3.py       | 233 ++++++++++++
 3 files changed, 654 insertions(+)
```

Run from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/media_outlet/level3/media_outlet3.py
uv run --frozen pytest notes/mission-3/games/media_outlet/level3/tests -v
```

Its output, pasted whole (Fri 01 Jan 2027, 22:49 EST). A line in parentheses is what happens outside play before the next move:

```text
tok-ed   propose  i1: admitted and applied; i1 is proposed
tok-wri  draft    i1: admitted and applied; i1 is drafted
tok-ed   send     i1: refused (not permissible to the role); i1 is drafted
tok-ed   review   i1: refused (malformed draft); i1 is drafted
tok-ed   review   i1: admitted and applied; i1 is reviewed
  (the list's sends fail (S17))
tok-ed   send     i1: admitted and queued; i1 is reviewed
tok-ed   send     i1: admitted and queued; i1 is reviewed
tok-ed   send     i1: refused (not admissible); i1 is reviewed
  (the list retries i1)
tok-mar  post     p1: admitted and applied; p1 is posted
    late receipt, done, for i1: i1 is sent
  (readers reach p1)
tok-mar  counts   p1: admitted and applied; p1 is posted
    reading views=90 from the social feed
tok-mar  note     p1: admitted and applied; p1 is read
  (the feed's budget is 2)
tok-mar  post     p2: admitted with a warning (not met) and queued; p2 is not begun
  (an hour on, p2 is retried)
  (m1's payment events, out of order, one twice)
tok-mar  member   m1: admitted and applied
    late receipt, done, for p2: p2 is posted
    reading attribution=referral from the subscription list
    reading status=paid from the subscription list
    reading sub=canceled from the payment processor
tok-mar  revoke   m1: admitted and applied
tok-mar  revoke   m2: refused (not admissible)
tok-ed   assess   i1: admitted and applied; i1 is assessed
tok-pub  price    list: admitted and applied
    forecast over 3 months: paid 200.5, lifetime value $235
tok-pub  a_y      -: admitted and applied
    metric churn = 0.043 (range 0.05) within
    metric regularity shortfall = 0.150 (range 0.1) outside
    metric revenue shortfall = 0.000 (range 200.0) within
  (governance narrows churn's range)
tok-pub  a_y      -: admitted and applied
    metric churn = 0.043 (range 0.03) outside
    metric regularity shortfall = 0.150 (range 0.1) outside
    metric revenue shortfall = 0.000 (range 200.0) within
beside the numbers, in the desk log (no metric reads them):
    noted p1 by mar, reported: {'note': 'a tenth of the views: likely demoted; no receipt says'}
    offered list by pub, reported: {'price': 12.0, 'terms': 'annual at $120; referral: a month'}
```

The tests, pasted whole, with the root shown as `$BYOO`:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0 -- $BYOO/.venv/bin/python
rootdir: $BYOO
configfile: pyproject.toml
collecting ... collected 12 items

notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_a_failed_send_waits_queued_and_the_platforms_retry_settles_it_by_a_late_receipt PASSED [  8%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_no_receipt_is_invented_a_failed_retry_stays_queued_and_a_stray_receipt_changes_nothing PASSED [ 16%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_the_feed_refuses_a_post_past_its_budget_and_the_post_waits_for_the_window PASSED [ 25%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_a_demoted_post_gets_the_same_receipt_and_shows_only_in_later_readings PASSED [ 33%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_payment_events_out_of_order_and_twice_settle_to_the_latest_status_and_count_once PASSED [ 41%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_each_member_is_read_through_both_systems_and_a_coupling_reconciles_them_to_revoke PASSED [ 50%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_the_spam_band_warns_past_target_and_refuses_past_the_limit PASSED [ 58%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_the_forecast_runs_only_for_the_price_and_warns_of_a_rise_into_falling_paid_readers PASSED [ 66%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_a_price_note_or_terms_not_well_formed_is_a_malformed_draft PASSED [ 75%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_a_spam_rate_or_a_price_held_out_of_range_cannot_be_determined PASSED [ 83%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_the_playbook_is_listed_by_role_and_stage_and_moves_no_result PASSED [ 91%]
notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py::test_governance_rescopes_ranges_and_segments_as_a_new_version PASSED [100%]

============================== 12 passed in 0.14s ==============================
```
