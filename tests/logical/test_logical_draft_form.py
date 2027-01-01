"""A draft of the wrong form is refused at intake, the same on every port of both bindings (C-B5.6, C-B5.29).

An action that is not text, a case or an identity that is neither text nor none, or parameters that are not a
mapping keyed by text, is a malformed draft: the refusal names the action only where it is text, and never the
value. Each is sent as a move refused after intake and as one admitted, on the traceability example, whose ledger
logs every refusal.
"""

from __future__ import annotations

from collections.abc import Mapping

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, Refusal, Ruling, Shock
from functional.evaluate import Evaluator
from functional.examples import eligibility, game, letters, minimal, sensing
from functional.examples.traceability import Office, Req, Trace
from logical import components, oracles
from logical.components import BASE
from logical.examples import eligibility as le
from logical.examples import game as lg
from logical.examples import letters as ll
from logical.examples import minimal as lm
from logical.examples import placement, tank, tuning
from logical.examples import sensing as ls
from logical.examples import traceability as lx

X0 = {
    "world": {("c1", "requirements"): ({"R1": Req(0.9, 1)}, 1)},
    "held": HeldState({"c1": None, "c2": None}),
}
WRONG = [("identity", object()), ("identity", ["k"]), ("identity", float("nan"))]
WRONG += [("identity", 7), ("case", ["c"]), ("action", object()), ("action", ["open"])]
WRONG += [("params", None), ("params", ["evidence"]), ("params", "evidence")]
# a move refused after intake, and one admitted
MOVES = {"submit before open": ("ash", "submit"), "open": ("ash", "open")}


@pytest.mark.parametrize("move", MOVES)
@pytest.mark.parametrize(("field", "value"), WRONG)
def test_a_draft_of_the_wrong_form_is_a_malformed_draft_on_every_port(field, value, move):
    who, action = MOVES[move]
    draft = {"action": action, "case": "c1", "params": {}, "identity": None, field: value}
    request = {
        "request": {"credential": f"tok-{who}", "draft": Act(**draft)},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": ()},
    }
    old, new = Office(Trace()), Office(Trace())
    x, vx = Evaluator(old.binding(), **BASE_OLD).resolve(X0, request)
    y, vy = Evaluator(lx.board(new, None), **BASE).resolve(X0, request)
    assert x == y and {k: vy[k] for k in vx} == vx
    names = () if field == "action" else (action,)  # a name that is not text is not shown
    assert isinstance(vx["decide.decision"], Refusal)
    assert vx["decide.decision"].refusals == (("intake", ("malformed draft",), names),)
    assert new.stores == old.stores and new.seen == old.seen
    assert x["held"].spent == {}  # a refusal spends no identity


GAMES = (minimal.Review(), game.WorkQueue(), letters.Letters(), eligibility.Eligibility(), Trace())
INTAKES = {f"{type(m).__name__} functional": m.intake for m in (*GAMES, sensing.Watch())}
DECLS = (lm.review(), lg.work_queue(), ll.letters(), le.eligibility(), lx.trace(), ls.watch())
DECLS += (tank.tank(), tuning.tuning(), placement.concerns())
INTAKES |= {f"{d.name} logical": components.intake(d) for d in DECLS}


# a mapping whose one key is a list, which no set can hold
LISTED = type(
    "Listed",
    (Mapping,),
    {"__getitem__": len, "__len__": lambda s: 1, "__iter__": lambda s: iter([["k"]])},
)


@pytest.mark.parametrize("params", [None, ["evidence"], "evidence", LISTED()])
@pytest.mark.parametrize("intake", INTAKES)
def test_parameters_that_are_not_a_mapping_are_a_malformed_draft_at_every_intake(intake, params):
    out = INTAKES[intake]({"held": HeldState({"c1": None}), "draft": Act("open", "c1", params)})
    assert out == {"move": None, "verdict": Ruling("refused", ("malformed draft",), ("open",))}


DEEP = 0  # nested 3000 deep
for _ in range(3000):
    DEEP = [DEEP]


@pytest.mark.parametrize("params", [{"outflow": float("inf")}, {"deadline": DEEP}])
def test_a_tank_draft_that_log_cannot_hash_is_a_malformed_draft(params):
    """Tank's ledger logs the move, so intake refuses a value Log cannot hash rather than let it raise."""
    draft = Act("open_valve" if "outflow" in params else "start", "c1", params)
    out = components.intake(tank.tank())({"held": HeldState({"c1": None}), "draft": draft})
    assert out["verdict"] == Ruling("refused", ("malformed draft",), (draft.action,))


@pytest.mark.parametrize("field", [{"params": LISTED()}, {"identity": object()}])
def test_a_candidate_of_the_wrong_form_is_a_malformed_draft_as_at_intake(field):
    candidate = Act(**{"action": "take", "case": "c1", **field})
    name = "candidate" if "identity" in field else "take"  # as for a case that is not text
    assert oracles._unfit(lg.work_queue(), {"c1": None}, candidate) == ("malformed draft", name)


def test_a_candidate_log_cannot_hash_in_a_game_that_logs_its_moves_is_a_malformed_draft():
    candidate = Act("record", "c1", {"evidence": float("nan")})
    assert oracles._unfit(lx.trace(), {"c1": None}, candidate) == ("malformed draft", "record")
