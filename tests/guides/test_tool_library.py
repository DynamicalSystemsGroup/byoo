"""The designer's page's game (``docs/guides/tool_library.py``, loaded from its file) plays on the base alone,
and the page (``docs/guides/simple-game.md``) shows its code whole (WP28-G5)."""

import importlib.util
import re
from dataclasses import replace
from pathlib import Path

import pytest
from functional.model import NullPartError
from logical.components import oracle_calls
from logical.declarations import LogRule, Metric, Metrics

GUIDES = Path(__file__).resolve().parents[2] / "docs" / "guides"
GAME, PAGE = GUIDES / "tool_library.py", GUIDES / "simple-game.md"


@pytest.fixture
def tl():
    spec = importlib.util.spec_from_file_location("tool_library", GAME)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_member_borrows_a_tool_no_one_else_can_borrow_it_and_a_return_frees_it(tl):
    play = tl.rig()
    assert (
        play("tok-ana", "borrow", "drill", days=7) == "admitted and applied; the drill is on loan"
    )
    assert (
        play("tok-ben", "borrow", "drill", days=3) == "refused (not afforded); the drill is on loan"
    )
    assert play("tok-ana", "return", "drill") == "admitted and applied; the drill is on shelf"
    assert (
        play("tok-ben", "borrow", "drill", days=3) == "admitted and applied; the drill is on loan"
    )


def test_a_long_borrow_and_an_unknown_card_are_refused(tl):
    play = tl.rig()
    too_long = play("tok-ana", "borrow", "saw", days=tl.LOAN_DAYS + 1)
    assert too_long == "refused (not admissible); the saw is on shelf"
    assert (
        play("tok-zed", "borrow", "saw", days=1) == "refused (card not known); the saw is on shelf"
    )


def test_the_line_says_an_admitted_move_was_applied(tl):
    assert (
        tl.rig()("tok-ana", "borrow", "ladder", days=2)
        == "admitted and applied; the ladder is on loan"
    )


def test_a_tool_given_as_a_list_or_not_in_the_library_is_refused_not_a_crash(tl):
    play = tl.rig()
    assert play("tok-ana", "borrow", ["drill"], days=2) == "refused (malformed draft)"
    assert play("tok-ana", "borrow", "hammer", days=2) == "refused (case not held)"


def test_a_warning_is_said_and_a_move_with_no_result_says_the_decision_alone(tl, monkeypatch):
    def warns():  # the guide's game, with the borrow's guard a SHOULD: a long borrow is warned, not refused
        g = game()
        borrow = replace(g.actions[0], guards=(("SHOULD", "within_loan_length"),))
        return replace(g, actions=(borrow, *g.actions[1:]))

    game = tl.game
    monkeypatch.setattr(tl, "game", warns)
    long = tl.rig()("tok-ana", "borrow", "saw", days=tl.LOAN_DAYS + 1)
    assert long == "admitted with a warning (not met) and applied; the saw is on loan"

    class NoResult(tl.Evaluator):  # a base that reports no move result yet
        def resolve(self, state, inputs):
            state, seen = super().resolve(state, inputs)
            reply = seen["reply.result"]
            dropped = {
                "actuate.move_result": None,
                "reply.result": replace(reply, move_result=None),
            }
            return state, {**seen, **dropped}

    monkeypatch.setattr(tl, "game", game)
    monkeypatch.setattr(tl, "Evaluator", NoResult)
    assert tl.rig()("tok-ana", "borrow", "saw", days=2) == "admitted; the saw is on loan"


def test_a_refusal_with_no_reason_says_refused_not_a_crash(tl, monkeypatch):
    def unsure(request):  # a card reader that gives no verdict: refused, with no reason to say
        return {"actor": None, "verdict": tl.base.SKIPPED}

    monkeypatch.setattr(tl, "identify", unsure)
    assert tl.rig()("tok-ana", "borrow", "saw", days=2) == "refused; the saw is on shelf"


def test_the_page_shows_the_game_whole():
    blocks = re.findall(r"```python\n(.*?)```", PAGE.read_text(), flags=re.DOTALL)
    shown = [line for block in blocks for line in block.splitlines() if line.strip()]
    assert shown == [line for line in GAME.read_text().splitlines() if line.strip()]


def test_a_metric_or_a_ledger_binds_one_more_part_and_the_page_says_which(tl):
    def binds(g, custodian=None, **kw):  # bound as rig() binds the page's game
        actuator = tl.Actuator(g, tl.EmulatedWorld({}))
        tl.bind(g, [], actuator, custodian or tl.Custodian(tl.identify), **kw)

    metric = replace(tl.game(), metric=Metrics((Metric("on loan", ("σ",), eps=0.0),)))
    with pytest.raises(NullPartError, match="'oracle calls' is null, its owner 'metric' present"):
        binds(metric)
    on_loan = lambda cases: sum(bool(v["σ"]) and v["σ"].stage == "on loan" for v in cases.values())
    binds(metric, oracle_calls=oracle_calls((on_loan,)))
    ledger = replace(tl.game(), ledger=(LogRule("decided", "loans"),))
    with pytest.raises(ValueError, match="the custodian needs a pipeline"):
        binds(ledger)
    binds(ledger, tl.Custodian(tl.identify, lambda i: {}))
    skip = PAGE.read_text().split("## What a simple game can skip")[1].split("\n## ")[0]
    assert "oracle_calls=oracle_calls(MEASURES)" in skip and "Custodian(identify, pipeline)" in skip
