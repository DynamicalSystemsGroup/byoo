"""C8e's property: a malformed item, from a client or a second validator, is refused or dropped."""

import json
import random

import c5
import c8
import carrier
import pytest
from sequences import harbour
from tendermint.abci import types_pb2 as abci
from test_c7f import at

SEED, CASES, NOW, P = 35, 500, 2**61, abci.ResponseProcessProposal
ROUTE, SIGNED = c8.actors.load("route_choice.rules")[0], ("request", "refusal")
LEAVES = [None, True, 0, -1, 2**62, 10**400, -(10**400), 1.5, float("nan"), float("-inf"), "", "x"]
ITEMS = json.loads(  # each form's valid item; a request and a record are signed as drawn
    '[["request", {"action": "harvest", "case": "bay", "params": {"haul": 4}, "roles": [], "actor":'
    ' "a", "identity": null}], ["refusal", {"r": 1, "check": "i", "kinds": [], "names": [], "case":'
    ' null, "arrived": 1, "source": 1}], ["receipt", {"key": 0, "says": "done"}], ["outside", {"bay":'
    ' {"stock": 1}}], ["unreachable", true], ["regrowth", true], ["wake", "w"], ["clock", {"at": 1,'
    ' "answers": {}}]]'
)
APPS = [lambda: c5.C5App(harbour.GAME), lambda: c8.Worked(ROUTE, ROUTE.run().world)]
APPS += [lambda: c5.C5App(harbour.GAME, clock=True, oracle=harbour.Oracle())]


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
    return rng.sample(txs, len(txs)) if rng.random() < 0.2 else txs


@pytest.mark.xfail(strict=True, reason="the crashes matrix-c8e.md lists, fixed in C8f")
def test_every_malformed_item_is_refused_or_dropped_never_raised():
    rng, failed = random.Random(SEED), []
    for n in range(CASES):
        make, txs = rng.choice(APPS), block(rng)
        try:  # a client's items as CheckTx admits them and the proposer proposes; a validator's
            app = make()
            pool = [t for t in txs if not app.check_tx(abci.RequestCheckTx(tx=t)).code]
            for b in (app.prepare_proposal(at("PrepareProposal", pool, NOW)).txs, txs):
                ok = (app := make()).process_proposal(at("ProcessProposal", b, NOW)).status
                if ok == P.ACCEPT:
                    app.finalize_block(at("FinalizeBlock", b, NOW))
        except Exception as e:  # noqa: BLE001  each one, with the seed
            failed.append(f"seed {SEED}, case {n}: {type(e).__name__} {e} on {txs!r}"[:300])
    assert not failed, "\n".join(failed)
