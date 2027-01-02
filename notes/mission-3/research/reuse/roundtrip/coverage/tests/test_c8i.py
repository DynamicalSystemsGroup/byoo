"""C8i's check: what an oracle raises short of its bound is a code failure, not a crash (O-28)."""

import c5
import pytest
from sequences import harbour
from test_c8e import ITEMS, OPEN, opened


@pytest.mark.parametrize("depth", ["x", 10**400])
def test_an_oracle_that_raises_is_a_code_failure_not_a_crash(depth):  # C-B2.5
    app, _ = opened(c5.C5App(harbour.GAME, clock=True, oracle=harbour.Oracle()), OPEN)
    app.oracle.asked[10**400] = 1  # warm: it raises OverflowError, not TimeoutError at the bound
    _, (*_, out) = opened(app, ITEMS[1][1] | {"params": {"depth": depth}})  # raised before C8i
    assert b"code failure" in out.data


def unreached(scoped):
    raise ConnectionError("the oracle cannot be reached")


def test_an_oracle_not_reached_cannot_say_not_a_code_failure():  # C-B2.5, C-K7.5
    app, _ = opened(c5.C5App(harbour.GAME, clock=True, oracle=unreached), OPEN)
    _, (*_, out) = opened(app, ITEMS[1][1])
    assert b"cannot be determined" in out.data
