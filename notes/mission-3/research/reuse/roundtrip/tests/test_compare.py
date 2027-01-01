"""The comparison's own check: it fails when one outcome is altered (R-4)."""

import copy

import compare


def test_the_comparison_fails_when_one_outcome_is_altered():
    base = compare.on_base()
    labels = [label for label, _ in compare.calls()]
    node = [(row, k + 2, k) for k, row in enumerate(copy.deepcopy(base))]
    assert compare.differs(base, [n for n, _, _ in node]) == []
    assert all("| same" in line for line in compare.table(labels, base, node)[2:])
    assert compare.status(base, [n for n, _, _ in node]) == 0
    node[4][0][2] = "applied"  # the stale harvest's move state, altered
    assert compare.differs(base, [n for n, _, _ in node]) == [4]
    lines = compare.table(labels, base, node)[2:]
    assert [k for k, line in enumerate(lines) if "DIFFERS" in line] == [4]
    assert compare.status(base, [n for n, _, _ in node]) == 1


def test_the_fixed_sequence_is_proofs_section_one():
    calls = compare.calls()
    assert len(calls) == 10
    assert [label for label, _ in calls][1:4] == [
        "harvest 4 h1 unreachable",
        "harvest 4 h1 +deferred(h1)",
        "harvest 3 h2 +mismatch(h1)",
    ]
    assert compare.on_base()[4][:4] == ["admitted", [], "stale", 4]
