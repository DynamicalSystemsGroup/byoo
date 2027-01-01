"""WP35-C2's checks: the dock gate's and the review desk's sequences, and calls naming a credential."""

import json

import actors
import carrier
import pytest
from app import fishery_app as fa


def on_app(game, plan):
    """Each call's row from the carrier called as the node calls it, a block per transaction; a call
    entry refused is its line (``carrier.in_process``)."""
    return carrier.in_process(carrier.Carrier(game), [txs for _, txs in plan])


@pytest.mark.parametrize("name", ["dock_gate.calls", "dock_gate.lost", "dock_gate.status"])
def test_calls_are_wp33s_transactions_and_the_application_gives_the_base_column(name):
    game, steps, credential = actors.load(name)
    plan = actors.calls(game, steps, credential)
    for args, (_, txs) in zip(actors.requests(steps), plan, strict=True):
        if carrier.refusal(txs[-1]) is not None:  # refused at entry (C-B5.29)
            continue
        kinds = [fa.decode(tx)[0] for tx in txs]
        assert kinds.index("request") == len(kinds) - 1
        request = json.loads(txs[-1])["request"]
        assert request["case"] == args.get("case", game.case) and "credential" not in request
    labels, base = [label for label, _ in plan], actors.on_base(game, steps, credential)
    again = carrier.without(lambda s: actors.on_base(game, s, credential), steps)
    lines, _ = carrier.report(labels, base, on_app(game, plan), again)
    assert untagged(lines) == []  # dock_gate.calls 0: its record in the chain of no case (C7c)


def untagged(lines):
    """A report's differing lines that are not F-4's known gap."""
    return [
        k for k, line in enumerate(lines[2:-2]) if "DIFFERS" in line and carrier.KNOWN not in line
    ]


def test_r1_the_desks_credential_reaches_identification_on_the_node_and_alters_that_line_alone():
    game, steps, credential = actors.load("review_desk.desk")
    plan, base = actors.calls(game, steps, credential), actors.on_base(game, steps, credential)
    again = carrier.without(lambda s: actors.on_base(game, s, credential), steps)
    assert carrier.report([label for label, _ in plan], base, on_app(game, plan), again)[1] == 0
    label, txs = plan[5]  # the editor's decide on m1, refused as cannot be determined
    request = json.loads(txs[-1])
    request["request"]["credential"] = "tok-nobody"  # through entry again, as another caller
    plan[5] = (label, [*txs[:-1], carrier.Entry(game).enter(json.dumps(request).encode())])
    node = on_app(game, plan)  # refused at entry now: the lines after it differ in n alone
    lines, status = carrier.report([label for label, _ in plan], base, node, again)
    assert untagged(lines)[0] == 5 and status == 1  # another kind: the call stays in the
    assert untagged(lines) == [
        *range(5, 20)
    ]  # contract base, so n counts (C7c, F1); 20: its record
    assert node[5][0][1] == [[["credential not verified"], ["x"]]]


def test_the_base_columns_are_what_the_contract_examples_pin():
    gate = [o[:3] + o[4:] for o in actors.on_base(*actors.load("dock_gate.calls"))]
    assert [o[:3] for o in gate[:5]] == [
        ["refused", [[["credential not verified"], ["credential"]]], None],
        ["admitted", [], "queued"],  # the records unreachable: no receipt yet
        ["admitted", [], "queued"],  # a repeat of m1: the first move's state, nothing sent
        ["refused", [[["not admissible"], ["berth_free"]]], None],  # b1 applied first
        ["admitted", [], "applied"],  # the repeat after the receipt: the first move's state now
    ]
    assert [o[3] for o in gate[5:7]] == ["in/- logged"] * 2  # an unknown key; a settled move
    assert actors.on_base(*actors.load("dock_gate.status"))[1][1][0][1] == ["berth_clear"]
    desk = actors.on_base(*actors.load("review_desk.desk"))
    assert desk[1][1] == desk[5][1] == [[["cannot be determined"], ["reports_settled"]]]  # F1
    assert desk[8][1] == [[["not admissible"], ["reports_settled"]]]
    assert [desk[k][0] for k in (2, 6, 9, 11)] == ["admitted with a warning"] * 3 + ["admitted"]
    assert desk[1][4].endswith("not been read") and desk[5][4].endswith("outstanding")  # Q8
    assert [desk[k][4] for k in (4, 12)] == ["y=3", "y=2"]
    assert desk[16][1] == [[["not permissible to the role"], ["report"]]]  # F2, at revision
