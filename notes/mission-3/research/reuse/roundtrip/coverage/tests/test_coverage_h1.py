"""WP37-H1's check: a listing cell shows the verdict and then the warnings, neither replacing the other."""

import pytest
import queries

NUMBER = {"play one": 1}
REFUSED = [[["guard"], ["running"]]]
WARNED = [["guard", "above_band"]]


def row(verdict, warnings):
    """A listing row in ``shown``'s shape: action, case, verdict, warnings, reasons, unevaluated,
    values, estimate, plays."""
    return ["harvest", "c1", verdict, warnings, {}, [], {}, None, ["play one"]]


@pytest.mark.parametrize(
    ("verdict", "warnings", "said"),
    [
        ("allowed", [], "allowed"),
        (REFUSED, [], "refused running"),
        ("allowed", WARNED, "allowed, warned above_band"),
        (REFUSED, WARNED, "refused running, warned above_band"),
    ],
)
def test_a_cell_prints_the_verdict_then_the_warnings(verdict, warnings, said):
    want = f"{'harvest':<16} {'c1':<3} {said:<24} {'P1':<11}"  # a longer verdict overflows its 24
    assert queries.cell(row(verdict, warnings), NUMBER) == want
