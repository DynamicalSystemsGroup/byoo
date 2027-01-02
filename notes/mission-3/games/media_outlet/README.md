# The media outlet

This is a phase 3 design test of byoo's contracts (WP40, R-9), not one of phase 5's examples. It lives beside the spike it is built from, [`spike.md`](spike.md). The case is a small outlet with a paid newsletter and a social account. It has an editorial loop and a marketing loop, and it is the qualitative case of the five. Platforms appear only as kinds of system.

The game is built at three levels, the ACE's plan for WP40: simplistic, pragmatic and exhaustive. Each level lives in its own folder and imports the one below. Levels 2 and 3 will add their own sections here.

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
