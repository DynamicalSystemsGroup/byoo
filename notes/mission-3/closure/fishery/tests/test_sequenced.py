"""WP36-E4b: the ledger's version 2, its pipeline and the null's machinery; each test names its clause.

One run of the cached CometBFT v0.38.17 on 127.0.0.1, its node started and stopped by its own PID
(WP33's ``compare.started``): E4's ledger sequence on the stamping carrier, the version raised at the
fifth item, and a pipeline that is down for the sixth entry and loses the outcome of the third. Two
tests need no node: a pipeline down for every entry, and the fields of version 2 under the hash.
WP36-K5 adds an outside change not finite, on five applications and, in a second run, the node's.
"""

import dataclasses
import json
import math
import time

import ledger as lg
import oracle as orc
import pytest
import sequenced as sq
from functional import base as ex

ap = lg.ap


def test_e4b_g1_version_2_is_covered_only_inside_the_block():
    """Version 2 in ``COVERED`` inside the block only; outside it ``spec/`` refuses one."""
    assert list(ex.COVERED) == [1]
    with pytest.raises(KeyError), sq.covering():
        raise KeyError("a failing block")
    assert list(ex.COVERED) == [1]
    with sq.covering():
        assert list(ex.COVERED) == [1, 2]
    assert list(ex.COVERED) == [1]
    with pytest.raises(ValueError, match="not a known version"):
        ex.entry(ex.Event("refusal", None, None, None, None, {}), schema=2)


@pytest.fixture(scope="module")
def run():
    pipe = sq.Pipe(down={5}, lost={2})
    with sq.covering():
        rows, lines, status, app = sq.on_node(pipe=pipe, raised=4)
        yield rows, lines, status, app.run, pipe


def test_c_b3_13_an_unreachable_pipeline_answers_cannot_be_determined_through_the_node(run):
    """The pipeline down for one entry and of unknown outcome for another: each answers cannot be
    determined, no call's result changes, and an entry lost and never resent shows at the next
    entry's link in what the pipeline holds."""
    _, lines, status, r, pipe = run
    assert status == 0, "\n".join(lines)
    cannot = [k for k, a in enumerate(r.answers) if a != "appended"]
    assert cannot == [2, 5] and set(r.answers) == {"appended", "cannot be determined"}
    assert lg.check_export(list(pipe.held.values()))[None] == ex.Chain(False, 0)


def test_c_b3_13_a_retry_resends_the_entry_as_written_and_forks_nothing(run):
    """After the head has moved, a retry resends the same bytes with the same id; the pipeline drops
    the repeat of what it had accepted, and then holds every entry once, each chain intact."""
    r, pipe = run[3], run[4]
    assert r.unsent == lg.exported([r.ledger[2], r.ledger[5]])
    assert r.retry() == ["appended", "appended"] and not r.unsent
    assert [pipe.held[z.env.id] for z in r.ledger] == lg.exported(r.ledger)  # as written
    assert len(pipe.held) == len(r.ledger)
    order = {z.env.id: k for k, z in enumerate(r.ledger)}
    held = sorted(pipe.held.values(), key=lambda x: order[json.loads(x)["id"]])
    assert lg.check_export(held) == lg.checked(r.ledger)


def test_c_b3_14_entries_of_two_versions_stay_intact_each_by_its_own_list_through_the_node(run):
    """The version raised at the fifth item: earlier entries are version 1, keep E4's hashes and are
    checked by version 1's list; later ones are version 2; each chain holds across the change, and
    the pipeline's lines name both versions."""
    r, pipe = run[3], run[4]
    plan = [t for _, t in ap.actors.calls(lg.GAME, lg.SEQUENCES["ledger"], ap.CREDENTIAL)]
    e4 = lg.Logged(lg.GAME, [].append)
    ap.carrier.in_process(e4, plan[:4])
    old = [z for z in r.ledger if z.env.schema == 1]
    assert [z.env.hash for z in old] == [z.env.hash for z in e4.run.ledger]
    assert all(type(z.env) is ex.Envelope for z in old)
    assert {z.env.schema for z in r.ledger} == {1, 2}
    assert all(v.ok for v in lg.checked(r.ledger).values())
    texts = [json.loads(json.loads(x)["text"])[1][0][1] for x in pipe.held.values()]
    assert {dict(p for _, p in t).get("schema", 1) for t in texts} == {1, 2}


def test_c_b3_18_each_sequenced_event_carries_its_index_batch_place_and_instants_through_the_node(
    run,
):
    """Under version 2 each sequenced entry carries its item's index, batch, place and two instants,
    in the order written; under the null each request is its batch's only item, so its batch's
    number is its index; the refusal at entry's entry carries its record's two instants and no
    index, batch or place."""
    r = run[3]
    new = [z.env for z in r.ledger if z.env.schema == 2]
    at = [e for e in new if e.sequence is not None]
    seqs = [e.sequence for e in at]
    assert seqs == sorted(seqs) and set(seqs) <= set(range(4, 8)) and len(set(seqs)) > 1
    assert all(e.batch == e.sequence and e.place == 0 and e.arrived == e.source > 0 for e in at)
    arrived = list({e.sequence: e.arrived for e in at}.values())  # a later block at each index
    assert arrived == sorted(set(arrived)) and arrived[0] > time.time_ns() - 120 * 10**9
    (entry,) = [e for e in new if e.sequence is None]
    assert entry.kind == "refusal" and entry.case is None and entry.batch is entry.place is None
    assert entry.n == 4  # the last resolution's index (E4b-G2)
    assert isinstance(entry.arrived, int) and isinstance(entry.source, int)


def test_c_b3_18_under_version_2_the_index_alone_moves_the_hash(run):
    """C-B3.4 under version 2: each sequence field is covered, so changing one alone leaves the
    entry not intact; the schema version is covered too."""
    z = next(z for z in run[3].ledger if z.env.schema == 2 and z.env.sequence is not None)
    for f in (*sq.SEQUENCE, "schema"):
        bent = dataclasses.replace(z.env, **{f: getattr(z.env, f) + 1})
        assert not ex.intact(ex.Entry(bent, z.payload)), f


def test_c_p4_7_the_null_each_request_its_own_batch_in_arrival_order_through_the_node(run):
    """With no sequencing rule declared: each request closes a batch of its own, the batches and the
    indices in arrival order, and a refusal at entry takes no index (C-B5.29)."""
    rows, r = run[0], run[3]
    seqs = [s for _, _, s in rows if s != "-"]
    assert seqs == list(range(len(seqs))) and [b for _, b, s in rows if s == "-"] == ["entry"]
    at = [
        (z.env.batch, z.env.sequence)
        for z in r.ledger
        if getattr(z.env, "sequence", None) is not None
    ]
    assert [b for b, _ in at] == sorted(b for b, _ in at)
    assert len({b for b, _ in at}) == len({s for _, s in at}) == len(set(at))  # one to one


def test_c_p4_13_under_the_null_each_request_reads_the_state_the_previous_index_left(run):
    """What a batch's requests read, the null: each admitted request's n is the index before it,
    and each line is the base's (status 0, F-4's known lines apart)."""
    rows, _, status = run[0], run[1], run[2]
    assert status == 0
    ns = [o[3] for o, _, s in rows if s != "-"]
    assert ns == list(range(len(ns)))


def test_c_b3_13_c_b3_14_a_pipeline_down_throughout_changes_no_result():
    """In process, as the node calls the application: a pipeline down for every entry answers
    cannot be determined each time and changes no call's result, and swapping the pipeline changes
    no entry's schema or id."""
    plan = [t for _, t in ap.actors.calls(lg.GAME, lg.SEQUENCES["ledger"], ap.CREDENTIAL)]
    up, down = sq.Stamped(sq.GAME, [].append, sq.Pipe()), sq.Stamped(sq.GAME, [].append)
    down.run.pipe = sq.Pipe(down=range(100))
    with sq.covering():
        assert ap.carrier.in_process(down, plan) == ap.carrier.in_process(up, plan)
    assert set(down.run.answers) == {"cannot be determined"} and set(up.run.answers) == {"appended"}
    ids = [(z.env.schema, z.env.id) for z in down.run.ledger]
    assert ids == [(z.env.schema, z.env.id) for z in up.run.ledger]


@pytest.mark.parametrize("sent", [float("nan"), float("inf"), 1.5, "noon"])
def test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none(sent):
    """The 09:55 rule: a refusal at entry whose source instant was sent as no integer carries none,
    never a crash in FinalizeBlock; its arrival, entry's own, stays."""
    steps, out = lg.SEQUENCES["ledger"], []
    for (label, txs), args in zip(ap.actors.drive.calls(lg.GAME, steps), ap.actors.requests(steps)):
        r = json.loads(txs[-1])
        r["request"]["credential"] = who = args.get("credential", ap.CREDENTIAL)
        r["request"] |= {"time": sent} if who == "tok-stranger" else {}
        out.append((label, [*txs[:-1], json.dumps(r).encode()]))
    app = sq.Stamped(sq.GAME, [].append, sq.Pipe())
    with sq.covering():
        ap.carrier.in_process(app, [t for _, t in ap.carrier.Entry(lg.GAME)(out)])
    (z,) = [z for z in app.run.ledger if z.env.kind == "refusal" and z.env.case is None]
    assert z.env.source is None and type(z.env.arrived) is int


class Said(sq.Pipe):
    def append(self, line):
        super().append(line)
        return self.said


@pytest.mark.parametrize("said", ["declined", False, 0, {"ok": True}])
def test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined(said):
    """Any answer but none, as a failure, is not known appended: kept for a retry, never dropped."""
    v, pipe = sq.Versioned(), Said()
    v.pipe, pipe.said = pipe, said
    assert v.hand('{"id": "z-1"}') == "cannot be determined" and v.unsent == ['{"id": "z-1"}']


def test_c_b3_13_another_line_under_a_held_id_is_refused():
    """The pipeline keeps the first line under an id; another body under it is refused, not kept."""
    v, pipe = sq.Versioned(), sq.Pipe()
    v.pipe = pipe
    assert v.hand('{"id": "z-1", "t": 1}') == "appended"
    assert v.hand('{"id": "z-1", "t": 1}') == "appended"
    assert v.hand('{"id": "z-1", "t": 2}') == "cannot be determined"
    assert pipe.held == {"z-1": '{"id": "z-1", "t": 1}'}


LOGGING = (("logged", lg.Logged), ("stamped", sq.Stamped))
APPS = {"fishery": lambda _: ap.carrier.fa.FisheryApp(), "worker": ap.c8.rg.c6.GameWorkerApp}
APPS |= {"c5": orc.c5.C5App} | {k: lambda g, a=a: a(g, [].append) for k, a in LOGGING}
NOT_FINITE = [{"stock": math.nan}, {"stock": math.inf}, {"bay": {"stock": -math.inf}}]


@pytest.mark.parametrize("change", NOT_FINITE)
@pytest.mark.parametrize("app", APPS)
def test_k5_an_outside_change_not_finite_is_refused_and_never_hashed(app, change):
    """Refused at CheckTx, left out, rejected, and given code 1 in a faulty proposer's block (WP36-K5)."""
    app, tx, abci = APPS[app](sq.GAME), json.dumps({"outside": change}).encode(), ap.c8.abci
    assert app.check_tx(abci.RequestCheckTx(tx=tx)).code == 1
    assert not app.prepare_proposal(abci.RequestPrepareProposal(txs=[tx], max_tx_bytes=99)).txs
    reject = abci.ResponseProcessProposal.REJECT
    assert app.process_proposal(abci.RequestProcessProposal(txs=[tx])).status == reject
    (done,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
    assert done.code == 1


def test_k5_a_nan_outside_change_is_refused_and_the_node_commits_the_blocks_after_it():
    nan = json.dumps({"outside": {"stock": math.nan}}).encode()  # held, it raised a call or more on
    plan = ap.actors.calls(lg.GAME, lg.SEQUENCES["ledger"], ap.CREDENTIAL)
    with ap.compare.serving(lg.Logged(lg.GAME, [].append)) as home:
        sent = ap.compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{nan.hex()}")
        rows = ap.carrier.on_node(home.rpc, [t for _, t in plan])  # each call committed after it
    assert sent["code"] == 1 and len(rows) == len(plan)
