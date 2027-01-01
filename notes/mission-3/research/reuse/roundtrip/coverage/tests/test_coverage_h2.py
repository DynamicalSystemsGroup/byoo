"""WP37-H2's check: a verdict difference is the known gap only if the node's is spec/'s first stage's."""

import pytest
import queries
from test_coverage_m7d import on_app

BASE = ["a_y", None, [[["x"], ["reports outstanding"]]], [], {}, [], {}, None, []]
NODE = ["a_y", None, "allowed", [], {}, [queries.UNEVALUATED], {}, None, []]


def test_an_unevaluated_row_whose_verdict_is_not_the_first_stages_is_not_known():
    assert not queries.known(BASE, NODE, BASE) and not queries.known(BASE, NODE)
    assert queries.known(BASE, NODE, [*BASE[:2], "allowed", *BASE[3:]])
    warned = [*NODE[:3], [["x", "above_band"]], *NODE[4:]]  # a warning the first stage lacks
    assert not queries.known(BASE, warned, [*BASE[:2], "allowed", *BASE[3:]])


@pytest.mark.parametrize("name", ["review_desk", "plays"])
def test_the_real_rows_that_differ_are_still_known(name):
    game, steps, credential = queries.load(name)
    lists, (_, _, got) = queries.on_base(game, *queries.split(steps), credential), on_app(name)
    pairs = [(b, x, y) for b, n in zip(lists, got) for x, y in zip(b["rows"], n["rows"]) if x != y]
    first = [next(r for r in b["first"] if r[:2] == x[:2]) for b, x, _ in pairs]
    assert any(x[2] != y[2] for _, x, y in pairs)  # a verdict differs
    assert all(queries.known(x, y, f) for (_, x, y), f in zip(pairs, first))
