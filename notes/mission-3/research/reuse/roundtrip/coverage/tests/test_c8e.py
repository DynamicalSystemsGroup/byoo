"""C8e's property: a malformed item, from a client or a second validator, is refused or dropped."""

import json
import random
import secrets
import signal

import c5
import c8
import carrier
from sequences import harbour
from tendermint.abci import types_pb2 as abci
from test_c7f import at

SEED, CASES, NOW, P = 35, 500, 2**61, abci.ResponseProcessProposal
ROUTE, SIGNED = c8.actors.load("route_choice.rules")[0], ("request", "refusal")
LEAVES = [None, True, 0, -1, 2**62, 10**400, 1.5, float("nan"), float("-inf"), "", "x"]
ITEMS = json.loads(  # each form's valid item; a request and a record are signed as drawn
    '[["request", {"action": "harvest", "case": "bay", "params": {"haul": 4}, "roles": [], "actor":'
    ' "a", "identity": null}], ["request", {"action": "survey", "case": "bay", "params": {"depth": 3},'
    ' "roles": [], "actor": "a"}], ["refusal", {"r": 1, "check": "i", "kinds": [], "names": [], "case":'
    ' null, "arrived": 1, "source": 1}], ["receipt", {"key": 0, "says": "done", "case": "bay"}],'
    ' ["outside", {"bay": {"stock": 1}}], ["unreachable", true], ["regrowth", true], ["wake", "w"],'
    ' ["clock", {"at": 1, "answers": {}}]]'
)
APPS = [lambda: c5.C5App(harbour.GAME), lambda: c8.Worked(ROUTE, ROUTE.run().world)]
APPS += [lambda: c5.C5App(harbour.GAME, clock=True, oracle=harbour.Oracle(), source=lambda: 1.0)]
STOCK = c8.actors.load("stock_gauging.readings")[0]
OPEN = ITEMS[0][1] | {"action": "open_season", "params": {}}
RIG = '[1]\n"x"\n' + json.dumps(dict(ITEMS)["refusal"] | {"nonce": "h", "until": 2**62}) + "\n"
for g in ("route_choice.rules", "stock_gauging.readings"):  # declared moves; a record, a harvest
    ITEMS += [json.loads(t[-1]).popitem() for _, t in c8.actors.calls(*c8.actors.load(g))]


def opened(app, value):
    """``app`` after a block of the request ``value``, signed: its game opened, so game code runs on."""
    v = carrier.signed(carrier.KEY, "request", value | {"nonce": value["action"], "until": 2**62})
    tx = json.dumps({"request": v}).encode()
    txs = app.prepare_proposal(at("PrepareProposal", [tx], NOW)).txs
    return app, app.finalize_block(at("FinalizeBlock", txs, NOW)).tx_results


def rig():
    """The carrier on a file it reads at its start: two lines not records, then a record held."""
    (wal := carrier.FILES / f"rig-{secrets.token_hex(4)}.jsonl").write_text(RIG)
    return carrier.Carrier(harbour.GAME, wal=wal)


APPS += [lambda: c8.Worked(STOCK, STOCK.run().world)]
APPS = [lambda make=make: opened(make(), OPEN)[0] for make in APPS] + [rig]  # its record held


def mutated(rng, v, depth=2):
    """``v`` with one place made junk (wrong type, NaN, inf, huge int, nesting), dropped or added."""
    if isinstance(v, dict | list) and v and rng.random() < 0.8:
        v = json.loads(json.dumps(v))
        k = rng.choice([*v] if isinstance(v, dict) else range(len(v)))
        v[k if isinstance(v, list) or rng.random() < 0.9 else "x"] = mutated(rng, v[k])
        return v if isinstance(v, list) or rng.random() < 0.9 else {j: v[j] for j in v if j != k}
    k = rng.randrange(len(LEAVES) + 2 * (depth > 0))
    if k < len(LEAVES):
        return LEAVES[k]
    nest = [mutated(rng, None, depth - 1) for _ in range(rng.randrange(3))]
    return nest if k == len(LEAVES) else {"bay": nest, "at": nest}


def block(rng):
    """Items, some malformed, signed so the tag holds, a request after its attachment, some reordered."""
    txs = []
    for _ in range(rng.randrange(1, 4)):
        kind, v = rng.choice(ITEMS)
        v = v | {"nonce": f"n{rng.random()}", "until": 2**62} if kind in SIGNED else v
        item = mutated(rng, {kind: v}) if rng.random() < 0.7 else {kind: v}
        if kind in SIGNED and isinstance(item, dict) and isinstance(item.get(kind), dict):
            item[kind] = carrier.signed(carrier.KEY, kind, item[kind])
        a = json.loads(c8.rg.attachment(tx := json.dumps(item).encode(), 0, {}))
        a = mutated(rng, a) if rng.random() < 0.5 else a
        txs += [json.dumps(a).encode()] * (kind == "request") + [tx]
    txs = rng.sample(txs, len(txs)) if rng.random() < 0.2 else txs
    clock = {"clock": {"at": 2, "answers": {c5.digest(t): rng.choice([6.0, *LEAVES]) for t in txs}}}
    return [json.dumps(clock).encode()] * (rng.random() < 0.3) + txs  # a clock item answering them


def test_every_malformed_item_is_refused_or_dropped_never_raised():
    rng, failed = random.Random(SEED), []
    alarm = signal.signal(signal.SIGALRM, signal.default_int_handler)
    for n in range(CASES):
        make, txs = rng.choice(APPS), block(rng)
        try:  # a client's items as CheckTx admits them and the proposer proposes; a validator's
            signal.alarm(5)  # a case still running at 5 s halts: KeyboardInterrupt, with its seed
            app = make()
            pool = [t for t in txs if not app.check_tx(abci.RequestCheckTx(tx=t)).code]
            for b in (app.prepare_proposal(at("PrepareProposal", pool, NOW)).txs, txs):
                ok = (app := make()).process_proposal(at("ProcessProposal", b, NOW)).status
                if ok == P.ACCEPT:
                    app.finalize_block(at("FinalizeBlock", b, NOW))
        except (Exception, KeyboardInterrupt) as e:  # noqa: BLE001  each one, with the seed
            failed.append(f"seed {SEED}, case {n}: {type(e).__name__} {e} on {txs!r}"[:300])
        finally:
            signal.alarm(0)
    signal.signal(signal.SIGALRM, alarm)
    assert not failed, "\n".join(failed)
