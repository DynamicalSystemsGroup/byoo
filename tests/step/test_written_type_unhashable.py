"""WP6b-1 A6c: a record whose `type` cannot be held in a set (a list, a mapping) is refused, not raised on.

The step gathers the types of the records a trial wrote into a set, to ask whether the action lists them (PC-13).
A record of the state whose `type` is a list made that set raise `TypeError` out of `trial` and `land`. It is a
type the action does not list: the step refuses it as it refuses any other, by PC-25's `DECLARATION_UNMET` with
the cause `write-undeclared`, on both ports, and writes nothing.
"""

from __future__ import annotations

import pytest
from step_kit import make, put

from byoo.process import Refusal, RefusalKind

TYPES = {
    "a list": ["book"],
    "a mapping": {"k": "book"},
    "a set of lists inside a tuple": (["book"],),
    "a list of 100000 names": ["book"] * 100_000,
    "a list nested 10000 deep": [[[[["book"]]]]],
}


@pytest.mark.parametrize("how", ["trial", "land"])
@pytest.mark.parametrize("label", list(TYPES))
def test_a_record_type_that_cannot_be_held_is_refused_as_a_write_the_action_does_not_list(how, label):
    step, port = make()
    before = dict(port.records)
    request = put({"b3": {"type": TYPES[label], "title": "Three"}})
    got = getattr(step, how)(request)
    assert isinstance(got, Refusal), got
    assert got.kind is RefusalKind.DECLARATION_UNMET and got.cause == "write-undeclared"
    assert port.records == before  # nothing was written
    assert len(got.found) <= 4000 and len(got.where) <= 4000
