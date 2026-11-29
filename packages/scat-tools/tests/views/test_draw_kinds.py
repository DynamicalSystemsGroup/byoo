"""A drawing keeps every layer whatever a narrative's marks: no layer is dropped by `kind` (WP46-G3, R6); every
drawing labels the first column "stakeholder" (WP32)."""

import struct

from test_draw import columns, lines, said, texts
from viewutil import narrative, row

import scat_tools
from scat_tools import draw

ALL = [
    row("holds", "farmers", "water"),
    row("addressed-by", "water", "sensor"),
    row("provided-by", "sensor", "probe"),
]
FOUR = ["stakeholder", "concern", "affordance", "technology"]


def heads(svg: str) -> list[str]:
    return list(columns(svg))


def width(drawing) -> int:
    return struct.unpack(">II", drawing.png()[16:24])[0]


def test_an_architecture_shows_all_four_columns(vault):
    d = draw.fingerprint("wet", root=vault)
    assert heads(d.svg()) == FOUR
    assert width(d) == 1200


def test_a_scenario_shows_all_four_columns(vault):
    d = draw.fingerprint("dry", root=vault)
    assert heads(d.svg()) == FOUR
    assert width(d) == 1200


def test_a_narrative_with_no_kind_has_all_four_columns_and_no_note(make):
    v = make({"narrative/plain.md": narrative("Plain", "All four.", ALL, "draft")})
    d = draw.fingerprint("plain", root=v)
    assert heads(d.svg()) == FOUR
    assert "column" not in said(d.svg())
    assert width(d) == 1200


def test_the_drawing_of_a_narrative_does_not_change_with_its_marks(make):
    drawn = {}
    for label, (kind, claim) in {
        "bare": (None, None),
        "scenario": ("scenario", "actual"),
        "architecture": ("architecture", "hypothetical"),
    }.items():
        v = make({"narrative/plain.md": narrative("Plain", "x.", ALL, "draft", kind, claim)})
        drawn[label] = draw.fingerprint("plain", candidates=True, root=v).svg()
    assert len(set(drawn.values())) == 1


def test_every_edge_of_an_architecture_and_a_scenario_is_drawn(vault):
    for name in ("wet", "dry"):
        view = scat_tools.fingerprint(name, root=vault).to_dict()["narratives"][0]
        assert len(lines(draw.fingerprint(name, root=vault).svg())) == len(view["edges"])


def test_candidates_to_any_layer_are_drawn(make):
    # the account links the stakeholder `towns` and the concern `water`, but no row joins them: a candidate
    v = make(
        {
            "narrative/arch.md": narrative(
                "Arch",
                "The [[towns]] care about [[water]], met by [[alert]].",
                [row("addressed-by", "water", "alert")],
                "draft",
                "architecture",
            )
        }
    )
    view = scat_tools.fingerprint("arch", candidates=True, root=v).to_dict()["narratives"][0]
    assert any(c["from"] == "towns" for c in view["candidates"])
    svg = draw.fingerprint("arch", candidates=True, root=v).svg()
    assert sum(1 for *_, dashed in lines(svg) if dashed) == len(view["candidates"])


def test_no_footer_says_a_column_is_left_out(vault):
    for name in ("wet", "dry"):
        note = said(draw.fingerprint(name, root=vault).svg())
        assert "no stakeholder column" not in note and "no technology column" not in note
        assert "not drawn" not in note


def test_a_filtered_drawing_says_its_filter_and_what_it_left_out(vault):
    svg = draw.layered(claim_type="hypothetical", root=vault).svg()
    assert "filter: claim type hypothetical. left out: diamond, dry, empty, split, wet." in said(
        svg
    )
    assert heads(svg) == FOUR
    svg = draw.layered(kind="architecture", root=vault).svg()
    note = said(svg)
    assert "filter: kind architecture. left out: " in note
    assert "left out: diamond, dry, empty, split." in note
    assert heads(svg) == FOUR


def test_a_drawing_of_no_filter_has_no_filter_note(vault):
    assert "filter" not in said(draw.layered(root=vault).svg())
    assert "filter" not in said(draw.trace("water", root=vault).svg())


def test_all_three_drawings_label_the_first_column_stakeholder(vault):
    for d in (
        draw.layered(root=vault),
        draw.trace("water", root=vault),
        draw.fingerprint("dry", root=vault),
    ):
        said_ = [t for _, _, t in texts(d.svg())]
        assert said_.count("stakeholder") == 1
        assert heads(d.svg())[0] == "stakeholder"


def test_a_fingerprint_drawing_of_a_narrative_the_filter_leaves_out_says_so(vault):
    r = draw.fingerprint("wet", claim_type="actual", root=vault)
    assert not r.ok
    assert "the filter left this narrative out" in r.refused[0].why
