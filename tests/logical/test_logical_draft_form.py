"""A draft of the wrong form is refused at intake, the same on every port of both bindings (C-B5.6, C-B5.29).

An action that is not text, or a case or an identity that is neither text nor none, is a malformed draft: the
refusal names the action only where it is text, and never the value. Each is sent as a move refused after intake
and as one admitted, on the traceability example, whose ledger logs every refusal.
"""

from __future__ import annotations

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, Refusal, Shock
from functional.evaluate import Evaluator
from functional.examples.traceability import Office, Req, Trace
from logical.components import BASE
from logical.examples import traceability as lx

X0 = {
    "world": {("c1", "requirements"): ({"R1": Req(0.9, 1)}, 1)},
    "held": HeldState({"c1": None, "c2": None}),
}
WRONG = [("identity", object()), ("identity", ["k"]), ("identity", float("nan"))]
WRONG += [("identity", 7), ("case", ["c"]), ("action", object()), ("action", ["open"])]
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
