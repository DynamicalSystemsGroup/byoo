"""C4a's checks (WP35-C4): the coupled gate's and the potentials game's sequences, against their clauses.

Each expected row is read from the clauses (C-K7.1 to C-K7.8, C-B5.9, C-B5.10, C-K4.5, C-B2.4, C-B2.5),
as ``tests/contract_examples/test_contract_couplings.py`` and ``test_contract_potentials.py`` state them,
never from the code: the decision, the refusals' kinds and names, and the estimate where one runs.
"""

import copy
import hashlib
import json

import drive
import pytest
from app import fishery_app as fa
from game_app import GameApp
from tendermint.abci import types_pb2 as abci

NAMES = ["coupled_gate.slot", "potentials.estimates"]
OK = ("admitted", [], "applied")
PLAN = "cleared by the plan"


def no(kind, name):
    return ("refused", [[[kind], [name]]], None)


GATE = [
    OK,  # arrive
    OK,  # C-K7.2: the plan answers true; the guard reads it, not its condition's own function
    OK,
    no("not admissible", "cleared"),  # false under a MUST
    ("admitted with a warning", [], "applied"),  # false under a SHOULD warns and never blocks
    OK,
    no("cannot be determined", "cleared"),  # C-K7.2 and C-K7.3: none is never read as false
    OK,
    no("cannot be determined", "cleared"),  # cannot be determined with its reason
    OK,
    no("malformed answer", PLAN),  # C-K7.5: outside the schema, naming the coupling
    ("admitted with a warning", [], "applied"),  # and warning on a SHOULD with its type
    OK,
    no("code failure", PLAN),  # a fault in what answers
    ("admitted with a warning", [], "applied"),
    OK,
    no("cannot be determined", "cleared"),  # a timeout is never a fault (C-B2.6)
    OK,
    no("cannot be determined", "cleared"),  # nor is an unreachable service
    OK,
    no("cannot be determined", "cleared"),  # a fact of the wrong shape goes as cannot be determined
    no("cannot be determined", "level_ok"),  # C-P2.6: a posterior fact the update leaves unknown
    (
        "refused",
        [[["not admissible", "code failure", "cannot be determined"], ["c1", "second", "c3"]]],
        None,
    ),  # C-K7.6: the second's failure stops neither the first nor the third
]
ESTIMATES = [
    (no("not afforded", "move"), None),  # no estimate where the first stage refuses (C-B5.10)
    (OK, None),  # start
    (OK, None),  # C-K4.5: no rule binds set, so nothing is estimated
    (OK, "-1,0,0"),  # the estimate is the change the move asks for, and P falls
    (no("improvement rule broken", "move"), "0,2,0"),  # P rises by 2
    (no("malformed measure output", "m3"), None),  # C-B2.4: a negative measure
    (no("code failure", "m3"), None),  # C-B5.10: a fault in what measures
    (no("cannot be determined", "m3"), None),  # C-B2.5: a timeout is cannot be determined
    (("admitted with a warning", [], "applied"), None),  # inform only: the failure only warns
    (no("code failure", "m3"), None),  # the 66 now in the world fails the estimate's belief too
    (OK, None),
    (OK, "0,0,-1"),  # Q falls by 1
]


def played(name):
    game, steps = drive.load(name)
    return game, steps, drive.on_base(game, steps)


@pytest.mark.parametrize("name", NAMES)
def test_each_call_is_wp33s_transactions_its_request_last_naming_the_games_case(name):
    game, steps = drive.load(name)
    for _, txs in drive.calls(game, steps):
        kinds = [fa.decode(tx)[0] for tx in txs]
        assert kinds[-1] == "request" and "request" not in kinds[:-1]
        assert json.loads(txs[-1])["request"]["case"] == game.case


def test_the_coupled_gates_base_column_is_what_the_coupling_clauses_say():
    _, _, base = played("coupled_gate.slot")
    assert [tuple(row[:3]) for row in base] == GATE
    assert [row[3] for row in base] == list(range(len(GATE)))


def digest(reasons):
    return hashlib.sha256(json.dumps(reasons, sort_keys=True).encode()).hexdigest()[:4]


def test_a_reason_given_with_cannot_be_determined_reaches_the_guard_and_is_in_the_compared_column():
    _, _, base = played("coupled_gate.slot")
    assert base[8][4] == f"CD~{digest({'cleared': 'the plan is not filed'})}"  # C-K7.2
    assert base[-1][4].endswith(
        digest({"second": "what answers raised RuntimeError", "c3": "late"})
    )


def test_the_estimates_base_column_is_what_the_estimate_clauses_say():
    _, _, base = played("potentials.estimates")
    last = [(row[4] or "").split(" ")[-1] for row in base]
    got = [(tuple(row[:3]), e if "," in e else None) for row, e in zip(base, last, strict=True)]
    assert got == ESTIMATES


@pytest.mark.parametrize("name", NAMES)
def test_the_game_application_called_as_the_node_calls_it_gives_the_base_column(name):
    game, steps, base = played(name)
    app, rows = GameApp(game), []
    for _, txs in drive.calls(game, steps):
        for tx in txs:
            assert app.check_tx(abci.RequestCheckTx(tx=tx)).code == 0
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        rows.append(json.loads(result.data)["outcome"])
    assert rows == base


@pytest.mark.parametrize("name", NAMES)
def test_r1_altering_the_last_column_of_one_call_makes_that_line_alone_differ(name):
    game, steps, base = played(name)
    labels = [label for label, _ in drive.calls(game, steps)]
    node = [(row, k + 2, k) for k, row in enumerate(copy.deepcopy(base))]
    node[-1][0][4] = "altered"
    lines, status = drive.report(labels, base, node)
    assert [k for k, line in enumerate(lines[2:-2]) if "DIFFERS" in line] == [len(base) - 1]
    assert status == 1
