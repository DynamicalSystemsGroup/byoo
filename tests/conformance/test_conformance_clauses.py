"""One placeholder per clause that no test shows yet against its subject (WP41, D-5; default 7).

``test_clause[<id>]`` is made at collection from ``registry.yaml`` by ``tests/conformance/conftest.py``: for a failing
clause with no test written, strict-xfail with the package that closes it, so the run counts it and its passing would
turn the run red; for a clause not runnable here, skipped naming the phase that runs it. This file carries no status
of its own. A package that writes a clause's test names it in the clause's entry, and the placeholder goes.
"""


def test_clause(clause):
    raise AssertionError(f"{clause}: no test shows this clause's test form yet")
