"""WP35-M7c's proof: a settled write's entries at its receipt's index, and entry's refusal named whole.

Four checks without a node, then one run through the cached CometBFT v0.38.17 on 127.0.0.1 with one
validator (``entries.md``, section 5). Each node is started and stopped by its own PID
(``compare.started``); the tests wait on the node's state, never a fixed sleep.
"""

import json

import entries_app as ea
from entries_app import c6, drive, game_app

BASE_REFUSALS = {"frob": ["intake", ["undeclared action"], ["frob"]]}
BASE_REFUSALS["bid bo"] = ["intake", ["malformed draft"], ["bid bo"]]


def test_the_base_itself_writes_no_entry_for_a_write_a_later_receipt_settles():
    """``spec/``'s hole: a bid left queued by an unreachable system of record, then settled done by the
    receipt the next resolution carries, is applied, and the ledger holds no ``bid by ana``."""
    game, _ = drive.load("gating.worker")
    run = game.run()

    def resolve(who, action, receipts=(), unreachable=False, **params):
        i = game_app.inputs(
            game.case, ea.ex.Act(action, game.case, params), receipts, {}, unreachable
        )
        i["request"]["credential"] = f"tok-{who}"
        run.x, v = run.ev.resolve(run.x, i)
        return v

    resolve("cy", "call")
    sent = resolve("ana", "bid ana", unreachable=True, amount=5)
    assert sent["reply.result"].move_state == "queued"
    (q,) = run.x["held"].queue[game.case]
    resolve("cy", "close", receipts=[(q.key, "done")])
    assert not run.x["held"].queue  # the receipt settled the bid, applied, before the checks
    assert "bid by ana" not in [z.env.kind for z in run.ledger]


def test_a_settled_write_writes_the_carried_paths_entries_at_its_receipts_index():
    game, steps = drive.load("gating.worker")
    plan = [t for _, t in c6.calls(game, steps)]
    carried = ea.carried_ledger(game, plan)
    assert [z.env.kind for z in carried] == ["bid by ana", "bid by bo"]
    before = ea.offline(c6.GameWorkerApp(game), plan)  # C6's finding, none written, fixed by C7
    assert before.run.ledger == carried
    after = ea.offline(ea.Entries(game), plan)
    assert after.run.ledger == carried  # the same entries, hashes and links
    assert after.sent == {}  # nothing is kept once its move has settled


def test_a_stale_settlement_raises_only_the_decision_marked_settled():
    game, steps = drive.load("gating.worker")
    app = ea.Entries(game)
    plan = [t for _, t in c6.calls(game, steps)]
    ea.offline(app, plan[:1])
    ea.offline(app, plan[1:2], says="mismatch")
    result = app.settled[-1]  # the bid's; the call's settled first
    assert [e.kind for e in result] == ["decision"]
    assert result[0].payload["settled"] and result[0].payload["move_result"].kind == "stale"
    assert app.run.ledger == []


def test_checktx_names_the_check_the_kinds_and_the_declared_names_as_the_base_does():
    game, steps = drive.load("gating.entry")
    app = ea.Named(game)
    plan = c6.calls(game, steps)
    replies = {label: app.check_tx(ea.abci.RequestCheckTx(tx=t[-1])) for label, t in plan}
    for label, action in (("cy: frob", "frob"), ("bo: bid bo 0", "bid bo")):
        r = replies[label]
        assert (r.code, r.codespace) == (ea.fa.ENTRY[BASE_REFUSALS[action][1][0]], "intake")
        assert ea.named(r) == BASE_REFUSALS[action]
        assert "0" not in r.log  # never the value (C-B5.6)
    assert replies["cy: close"].code == 0  # a case not held passes entry (C-B5.7)
    base = c6.on_base(game, steps)
    assert [list(r) for r in base[3][1]] == [BASE_REFUSALS["frob"][1:]]


def test_through_the_node_the_worker_writes_the_entries_and_checktx_names_the_refusal(capsys):
    lines, ok = ea.proof()
    print("\n".join(lines))
    assert ok, "\n".join(lines)
    out = capsys.readouterr().out
    assert "5 calls, 0 differ" in out and "ledger: same" in out
    assert json.dumps(BASE_REFUSALS["frob"]) in out
