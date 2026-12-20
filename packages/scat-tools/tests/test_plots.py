"""The single-question plots draw on a coded vault, at a tier and as coded."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from test_matrices import ITEMS, vault

from scat_tools import plots, views


def test__every_plot_draws(make_vault):
    root = vault(make_vault)
    for fig in (
        plots.heatmap("stakeholder", tier=None, root=root),
        plots.heatmap("concern", tier=1, root=root),
        plots.balance("concern", tier=None, root=root),
        plots.within("concern", tier=None, root=root),
        plots.within("technology", tier=None, root=root),
        plots.shapes(root=root),
        plots.coverage(root=root),
    ):
        assert fig.axes


def test__recurrence_counts_the_narratives_that_tell_a_node_in_a_statement(make_vault):
    from test_statements import vault as plain

    got = views.recurrence(root=plain(make_vault, *ITEMS))
    text = str(got)
    assert "quick-checkout" in text, text[:900]
    line = next(ln for ln in text.split("\n") if "quick-checkout" in ln and "->" not in ln)
    assert "narratives 2" in line, (
        line
    )  # the desk narrative, by a statement, and the fixture's other narrative
