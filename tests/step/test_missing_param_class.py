"""A status change or a stage move proposed with a parameter left out raises `MissingParam`: a `ValueError`
whose message is the one it always had, carrying the name of the parameter that is missing (`param`) and the
action (`action`), so that a caller can tell a client's omission from the pairing's code raising.

An operation that is not an omission (a status change whose `record` is not a text) raises the same message as
a plain `ValueError`.
"""

from __future__ import annotations

import pytest
from test_step_bounded_texts import both, caught, noop, ontology, step_of

from byoo.process import Effect
from byoo.step import MissingParam, Request

NAME = "seal"


def _ask(**params):
    return Request(NAME, "Kim", "keeper", {}, params)


STATUS = f"a status change `{NAME}` needs params `record` and `to`"
STAGE = f"a stage move `{NAME}` needs the param `to`"


@pytest.mark.parametrize(
    ("effect", "params", "message", "param"),
    [
        (Effect.STATUS, {}, STATUS, "record"),
        (Effect.STATUS, {"to": "done"}, STATUS, "record"),
        (Effect.STATUS, {"record": "r"}, STATUS, "to"),
        (Effect.STAGE, {}, STAGE, "to"),
    ],
    ids=["status-none", "status-no-record", "status-no-to", "stage-no-to"],
)
def test_an_omitted_parameter_raises_missing_param_with_the_message_it_always_had(
    effect, params, message, param
):
    step = step_of(ontology(NAME, effect), {NAME: noop})
    for entry, act in both(step):
        err = caught(act, _ask(**params))
        assert isinstance(err, ValueError), (entry, repr(err)[:200])
        assert type(err) is MissingParam, (entry, repr(err)[:200])
        assert str(err) == message
        assert err.param == param and err.action == NAME


def test_a_record_that_is_no_text_is_not_an_omission():
    step = step_of(ontology(NAME, Effect.STATUS), {NAME: noop})
    for entry, act in both(step):
        err = caught(act, _ask(record=5, to="done"))
        assert isinstance(err, ValueError), (entry, repr(err)[:200])
        assert not isinstance(err, MissingParam), (entry, repr(err)[:200])
        assert str(err) == STATUS
