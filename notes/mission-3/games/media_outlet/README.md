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

The deploy record is [`level1/DEPLOY.md`](level1/DEPLOY.md): 1 file, 140 lines and 3 command lines, from an empty folder to a running game.

Run from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/media_outlet/level1/media_outlet.py
uv run --frozen pytest notes/mission-3/games/media_outlet/level1/tests -v
```

Its output, pasted whole (Fri 01 Jan 2027, 18:47 EST):

```text
tok-ed   propose  i1: admitted; i1 is proposed
tok-wri  draft    i1: admitted; i1 is drafted
tok-ed   send     i1: refused (not afforded); i1 is drafted
tok-ed   review   i1: refused (malformed draft); i1 is drafted
tok-ed   review   i1: admitted; i1 is reviewed
tok-ed   send     i1: admitted; i1 is sent
tok-mar  post     p1: admitted; p1 is posted
tok-ed   assess   i1: admitted; i1 is assessed
```

The tests, pasted whole, with the root shown as `$BYOO`:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0 -- $BYOO/.venv/bin/python
cachedir: .pytest_cache
rootdir: $BYOO
configfile: pyproject.toml
collecting ... collected 5 items

notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_editorial_move_takes_an_issue_through_its_stages_to_sent PASSED [ 20%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_marketing_move_posts PASSED [ 40%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_an_issue_is_sent_only_once_reviewed PASSED [ 60%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_an_issue_is_sent_once_and_a_repeat_under_its_identity_resolves_once PASSED [ 80%]
notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py::test_bad_inputs_are_refused_not_crashed PASSED [100%]

============================== 5 passed in 0.10s ===============================
```
