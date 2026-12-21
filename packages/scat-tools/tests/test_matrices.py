"""The graph as seven blocks of signed path counts: a multigraph, so a pair may be told both ways."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "checks"))
from helpers import DESK, base, doc, narrative

from scat_tools import matrices
from scat_tools.graph import load

ACCOUNT = (
    "[[staff|Staff]] and [[borrowers]] disagree; [[safe-handling]] costs [[quick-checkout]]. "
    "The [[booking-app|booking app]] gives [[self-checkout]].\n"
)
ITEMS = (
    "[[borrowers]] holds [[quick-checkout]] is addressed by [[self-checkout]] is provided by [[booking-app]]",
    "[[staff]] holds [[quick-checkout]] is addressed by [[self-checkout]]",
    "[[staff]] holds [[safe-handling]] is raised by [[self-checkout]] is undermined by [[booking-app]]",
    "[[staff]] threatens [[quick-checkout]]",
    "[[safe-handling]] pulls against [[quick-checkout]]",
    "[[quick-checkout]] reinforces [[safe-handling]]",
)


def vault(make_vault, extra=None):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\nedges = 'statements'\n"
    files.update(extra or {})
    files[DESK] = narrative(
        account=ACCOUNT + "\n## Statements\n\n" + "\n".join(f"- {i}" for i in ITEMS) + "\n",
        section="",
    )
    return make_vault(files)


def entry(found, a, b):
    return next(
        (x["for"], x["against"]) for x in matrices.entries(found) if {x["from"], x["to"]} == {a, b}
    )


def test__seven_blocks_count_the_paths_through_each_signed_edge(make_vault):
    root = vault(make_vault)
    found = matrices.blocks(root=root)
    assert [(b["rows"], b["cols"]) for b in found] == [
        ("stakeholder", "stakeholder"),
        ("stakeholder", "concern"),
        ("concern", "concern"),
        ("concern", "affordance"),
        ("affordance", "affordance"),
        ("affordance", "technology"),
        ("technology", "technology"),
    ]
    assert (found[1]["for_verb"], found[1]["against_verb"]) == ("holds", "threatens")
    assert (found[2]["for_verb"], found[2]["against_verb"]) == ("reinforces", "pulls against")
    assert entry(found, "quick-checkout", "self-checkout") == (2, 0)  # two paths pass through it
    assert entry(found, "staff", "quick-checkout") == (1, 1)  # told both ways: contested
    assert entry(found, "self-checkout", "booking-app") == (1, 1)
    assert entry(found, "safe-handling", "quick-checkout") == (1, 1)
    square = found[2]
    i, j = square["row_names"].index("safe-handling"), square["row_names"].index("quick-checkout")
    assert square["against"][i][j] == square["against"][j][i] == 1 and square["for"][i][i] == 0
    edge = next(
        e for e in load(root).edges if (e.type, e.to_node) == ("addressed-by", "self-checkout")
    )
    assert len(edge.tellings) == 2 and edge.narratives == ("desk-day",)


def test__a_roll_up_adds_the_counts_and_may_be_mixed(make_vault):
    extra = {
        "concern/handling.md": doc("concern", "Handling"),
        "concern/safe-handling.md": doc(
            "concern", "Safe handling", extra='broader: "[[handling]]"'
        ),
        "concern/quick-checkout.md": doc(
            "concern", "Quick checkout", extra='broader: "[[handling]]"'
        ),
    }
    found = matrices.blocks(root=vault(make_vault, extra), tier=1)
    assert entry(found, "staff", "handling") == (2, 1)
    assert entry(found, "handling", "self-checkout") == (2, 1)
