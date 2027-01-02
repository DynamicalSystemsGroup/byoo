"""C6's checks: identity gating, the refusal kinds, the worker across games and replay (WP35-C6; R-1)."""

import json

import c6
import carrier
import compare
import drive
from app import fishery_app as fa
from app import worker_app
from tendermint.abci import types_pb2 as abci

KINDS = [
    None,
    None,
    None,
    "not permissible to the role",  # another issuer's repeat of b1: spec/'s 6.3 reading
    "not permissible to the role",
    "not permissible to the role",  # a claim mapped to no role (C-B4.6)
    "credential not verified",
    "authority unreachable",
    "case not held",
    None,  # two roles, one granted (C-B4.5)
    None,
    "not permissible to the role",
    None,
]


def loaded(name):
    game, steps = drive.load(name)
    return game, steps, c6.calls(game, steps), c6.on_base(game, steps)


def finalized(app, plan):
    rows = []
    for _, txs in plan:
        for tx in txs:
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        rows.append(json.loads(result.data)["outcome"])
    return rows


def test_the_base_identifies_each_request_by_its_credential_and_refuses_each_kind():
    *_, base = loaded("gating.index")
    assert [(b[1][0][0][0] if b[1] else None) for b in base] == KINDS
    assert [b[3] for b in base] == list(range(13))


def test_on_wp33s_path_each_request_carries_its_actor_and_the_node_gives_the_base():
    game, _, plan, base = loaded("gating.index")
    assert [json.loads(t[-1])["request"]["actor"] for _, t in plan[:2]] == [
        "https://id.test#cy",
        "https://id.test#ana",
    ]
    assert plan[1][0] == "ana: bid ana 5 b1" and plan[3][0].startswith("ana2: ")
    app, txs = c6.Carried(game), [t for _, t in plan]
    rows = carrier.in_process(app, txs)  # 7 and 8 refused at entry: F-4's known lines after them
    again = carrier.without(lambda s: c6.on_base(game, s), drive.load("gating.index")[1])
    assert set(compare.differs(base, [o for o, *_ in rows])) == carrier.known(base, rows, again)
    assert len(app.log) == 13  # 11 requests and 2 records (WP35-C7c)
    again = c6.Carried(game)  # the same blocks to a fresh application: the same log and hash
    carrier.in_process(again, txs)
    assert (again.log, again.run.ledger, again.app_hash()) == (
        app.log,
        app.run.ledger,
        app.app_hash(),
    )


def test_a_sequence_with_no_credentials_is_wp33s_as_drive_plays_it_identified_as_any():
    game, steps, plan, base = loaded("fishery.fixed")
    assert c6.named(game, steps) == drive.calls(game, steps) and base == drive.on_base(game, steps)
    assert [label for label, _ in plan] == [label for label, _ in drive.calls(game, steps)]


def test_entry_refuses_identification_before_the_node_and_the_node_refuses_the_form():
    game, steps = drive.load("gating.entry")
    plan = c6.named(game, steps)
    gate, app = c6.entry_gate("gating"), c6.EntryApp(game)
    entered = [c6.entered(gate, t[-1]) for _, t in plan]
    assert [r for _, r in entered][1:3] == ["credential not verified", "authority unreachable"]
    checks = [app.check_tx(abci.RequestCheckTx(tx=t)) for t, r in entered if r is None]
    assert [(c.code, json.loads(c.log)["kinds"]) for c in checks[1:3]] == [
        (3, ["undeclared action"]),
        (2, ["malformed draft"]),
    ]
    assert checks[0].code == checks[3].code == checks[4].code == 0  # a case not held passes (G-R1)
    assert b"tok-" not in b"".join(t for t, r in entered if r is None)  # dropped at entry (C-B4.4)
    plain = plan[0][1][-1]  # WP33's form, with its credential: not from intake
    assert app.check_tx(abci.RequestCheckTx(tx=plain)).code == c6.ca.UNTAGGED


def test_the_entry_application_resolves_as_the_actor_its_request_carries():
    game, steps, _, base = loaded("gating.index")
    plan, gate, app = c6.named(game, steps), c6.entry_gate("gating"), c6.EntryApp(game)
    tagged = [(label, [c6.entered(gate, t[-1])[0]]) for label, t in plan[:6]]
    assert finalized(app, tagged) == base[:6]


def test_the_worker_application_sends_each_write_queued_and_settles_it_on_the_games_case():
    game, _, plan, base = loaded("gating.worker")
    app = c6.GameWorkerApp(game)
    assert isinstance(app, worker_app.WorkerApp) and isinstance(app, c6.Carried)
    for (_, txs), b in zip(plan[:2], base, strict=False):  # each a write: the call moves the case
        reply = app._finalize(*fa.decode(txs[-1]))
        outcome = json.loads(reply.data)["outcome"]
        assert outcome[2] == "queued" and outcome[:2] + outcome[3:] == b[:2] + b[3:]
        (event,) = [e for e in reply.events if e.type == worker_app.ACTUATION]
        key = {a.key: a.value for a in event.attributes}["key"]
        settled = app._finalize("receipt", {"key": key, "says": "done"})
        assert json.loads(settled.data)["move"] == b[2] == "applied"
        assert settled.events[0].type == "decision"  # raised at the receipt (F-14, C7)


def test_r1_an_entry_refusal_is_marked_and_one_altered_line_alone_differs():
    labels, base = ["a", "b"], [["admitted", [], "applied", 0, None]] * 2
    node = [(base[0], "block 2 seq 0"), (["refused", [], None, "-", None], "at entry: x")]
    lines, status = c6.report(labels, base, node)
    assert "| same    block 2 seq 0" in lines[2] and lines[3].endswith("DIFFERS at entry: x")
    assert (status, lines[-1]) == (1, "2 calls, 1 differ")
