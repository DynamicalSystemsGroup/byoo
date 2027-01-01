"""C4b's checks (WP35-C4): the rules over two potentials, and fourth-form rules on WP35-M6's application.

Each expected row is read from the clauses (C-P3.5, C-K4.6, C-K4.7, C-P3.8, C-B5.35, C-P4.13) and from
``tests/contract_examples/test_contract_potentials.py``'s tables, never from the code. The fourth form's
rows are M6's proof's numbers (``mitigations/fourth-form.md``, section 5): a coefficient of 0.5 and a
scale of 2.0, so a move is admitted when its weighted change is at most -1.0.
"""

import json

import drive
import fourth_run as fr
import pytest
from game_app import GameApp
from tendermint.abci import types_pb2 as abci

OK, IR = ("admitted", [], "applied"), "improvement rule broken"


def no(name):
    return ("refused", [[[IR], [name]]], None)


RULES = [  # (decision, the estimate's change in m1 to m3)
    (OK, None),  # start
    (OK, "-1,0,0"),  # rule (i) under P: -1 admitted
    (OK, "1,-1,0"),  # a change of zero in P admitted (C-P3.5)
    (no("move"), "0,1,0"),  # +1 in P refused, naming the action (C-K4.7)
    (no("move_q"), "0,0,1"),  # +1 in Q refused
    (OK, "0,0,-1"),  # -1 in Q admitted
    (OK, None),  # set, no rule
    (no("move"), "0,1,-2"),  # P rises by 1 ...
    (OK, "0,1,-2"),  # ... and Q is unchanged: the rule is the action's (C-K4.6)
    (OK, "1,1,1"),  # inform only shows a rising estimate and never refuses (C-K4.7)
]
BOTH = [  # the potentials as the metrics, under the elementwise form (the test's BOTH table)
    (OK, None),
    (OK, "-1,0"),
    (OK, None),
    (OK, "-2,-2"),
    (OK, None),
    (no("move"), "1,0"),
    (no("move"), "-1,1"),
]


def last(row):
    e = (row[4] or "").split(" ")[-1]
    return e if "," in e else None


@pytest.mark.parametrize(
    ("name", "want"), [("potentials.rules", RULES), ("two_potentials.both", BOTH)]
)
def test_each_rules_base_column_is_what_the_clauses_say_and_the_application_agrees(name, want):
    game, steps = drive.load(name)
    base = drive.on_base(game, steps)
    assert [(tuple(row[:3]), last(row)) for row in base] == want
    app, rows = GameApp(game), []
    for _, txs in drive.calls(game, steps):
        for tx in txs:
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        rows.append(json.loads(result.data)["outcome"])
    assert rows == base


FOURTH = {
    "batch": ["a sent, b waiting", "a applied, b stale; change -1"],
    "batch_both": ["a sent, b waiting", "a applied, b sent", "a applied, b applied; change -2.5"],
    "batch_settle_off": [
        "a sent, b sent",
        "a applied, b sent",
        "a applied, b applied; change -1.5",
    ],
    "null": ["a sent", "a sent, b sent", "a applied, b sent", "a applied, b applied; change -1.5"],
    "zero": ["a sent", "a applied; change -1", "a applied, b refused; change -1"],
    "inside": ["a sent", "a applied; change -1", "a applied, b refused; change -1"],
}


@pytest.mark.parametrize("name", list(FOURTH))
def test_each_fourth_form_run_gives_m6s_states_in_the_application_called_as_the_node_calls_it(name):
    assert fr.in_process(name) == FOURTH[name]


def test_the_fourth_forms_lines_mark_the_base_side_cannot_run_and_any_other_state_differs():
    lines, status = fr.report("zero", FOURTH["zero"])
    assert status == 0 and all("cannot run (G-N2)" in line for line in lines[2:-2])
    lines, status = fr.report("zero", [*FOURTH["zero"][:2], "a applied, b sent; change -1"])
    assert status == 1 and [k for k, line in enumerate(lines[2:-2]) if "DIFFERS" in line] == [2]
