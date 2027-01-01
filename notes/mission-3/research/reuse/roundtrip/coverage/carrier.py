"""One credential carrier for every game on ``GameApp``'s path: WP35-M7a's shape (WP35-C7).

It takes the place of C2's ``ActorApp``, C3b's ``CredentialApp``, C6's ``Carried`` and C5's
credential field, which each put the caller's credential in the request's transaction and identified
it in FinalizeBlock, so that the block kept it (G-R2, ``../../mitigations/credentials.md``):

- ``Entry`` stands before the node. It asks the game's own authority (its binding's ``identify``) for
  each request and drops the credential. A verified request carries the actor and the claims its roles
  come from (``actor``, ``roles``) and entry's tag, an HMAC (SHA-256) under the custodian's key over the
  rest of the request (M7a's, ``proofs/credentials_app.py``'s form; C-B5.2). A failed identification is
  refused at entry and takes no index (C-B5.29; WP35-C7b): the call's line is made beside the node, and
  where ``spec/`` gives that refusal an index the lines differ in n, tagged as F-4's known gap. A
  request that names no credential is identified as WP33's ``any``. Intake's form is left to CheckTx;
- ``Carrier`` is ``GameApp`` with the game's ``identify`` read from the block: CheckTx refuses a
  request without a valid tag, PrepareProposal proposes only tagged requests and ProcessProposal
  rejects a block holding another. A committed block is trusted, so FinalizeBlock does not check and a
  replay needs neither the key nor an authority (the ACE's revised call): each request resolves as the
  actor and roles it carries.

The key is made for the run (``KEY``), never written in the source or a block.
"""

import base64
import dataclasses
import hashlib
import hmac
import json
import re
import secrets

import compare
import drive
from app import fishery_app as fa
from functional import base as ex
from game_app import GameApp
from tendermint.abci import types_pb2 as abci

KEY = secrets.token_bytes(32)
"""Entry's key, the custodian's: a test key made for the run."""
UNTAGGED, FORGED = 5, "not from intake"
"""CheckTx's code and log for a request without entry's valid tag (M7a's)."""
ENTRY = "entry"
"""Where a call refused at entry ended: its line's block."""
KNOWN = "known spec/ gap (F-4)"


def _canonical(request):
    return json.dumps({k: v for k, v in request.items() if k != "tag"}, sort_keys=True).encode()


def attested(key, request):
    """Whether ``request`` carries entry's tag under ``key`` and no credential."""
    if "credential" in request or not isinstance(request.get("tag"), str):
        return False
    tag = hmac.new(key, _canonical(request), hashlib.sha256).hexdigest()
    return hmac.compare_digest(tag, request["tag"])


class Entry:
    """Identification before the node, for one game: the credential in, a tagged request or a refusal out."""

    def __init__(self, game, key=None):
        self.identify, self.key = game.run().ev.binding.binds["identify"], key or KEY

    def enter(self, tx):
        """The request with its credential dropped, the actor and roles carried and tagged; or, where
        identification refuses, the refusal (``refusal`` reads it), which never reaches the node."""
        request = dict(json.loads(tx)["request"])
        credential = request.pop("credential", None) or "any"
        found = self.identify({"credential": credential, "after": ex.ALLOWED})
        who, verdict = found["actor"], found["verdict"]
        if verdict.status != "allowed":
            refused = {"kinds": list(verdict.kinds), "names": list(verdict.names)}
            return json.dumps({"entry": refused}).encode()
        request |= {"actor": who.subject, "roles": list(who.claims)}
        request["tag"] = hmac.new(self.key, _canonical(request), hashlib.sha256).hexdigest()
        return json.dumps({"request": request}).encode()

    def __call__(self, plan):
        """Each call's ``(label, transactions)`` with its request, the last, through entry."""
        return [(label, [*txs[:-1], self.enter(txs[-1])]) for label, txs in plan]


def refusal(tx):
    """Entry's refusal of a call, ``[kinds, names]``, or None for a transaction to send."""
    found = json.loads(tx).get("entry")
    return found and [found["kinds"], found["names"]]


def at_entry(refused):
    """The line of a call refused before an index: its kinds and names, n shown as "-"."""
    return ["refused", [refused], None, "-", None]


def checked(log):
    """The line of a request CheckTx refused, from its log (F-15's form)."""
    r = json.loads(log)
    return at_entry([r["kinds"], r["names"]])


def on_node(port, txs_by_call):
    """``compare.on_node``, each call's ``(outcome, block, index)``: a call entry refused is a line of
    block ``ENTRY``, its other transactions sent; a request CheckTx refuses is a line of no block."""
    rows = []
    for txs in txs_by_call:
        for tx in txs:
            if (refused := refusal(tx)) is not None:
                rows.append((at_entry(refused), ENTRY, "-"))
                break
            result = compare.rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")
            if result["check_tx"]["code"] != 0 and "request" in json.loads(tx):
                rows.append((checked(result["check_tx"]["log"]), "-", "-"))
                break
            for phase in ("check_tx", "tx_result"):
                if result[phase]["code"] != 0:
                    raise RuntimeError(f"{tx!r} refused at {phase}: {result[phase]['log']}")
        else:
            data = json.loads(base64.b64decode(result["tx_result"]["data"]))
            rows.append((data["outcome"], int(result["height"]), data["seq"]))
    return rows


def in_process(app, txs_by_call):
    """``on_node``'s rows with ``app`` called as the node calls it, a block per transaction."""
    rows = []
    for txs in txs_by_call:
        for tx in txs:
            if (refused := refusal(tx)) is not None:
                rows.append((at_entry(refused), ENTRY, "-"))
                break
            if (c := app.check_tx(abci.RequestCheckTx(tx=tx))).code:
                rows.append((checked(c.log), "-", "-"))
                break
            (r,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        else:
            rows.append((json.loads(r.data)["outcome"], "-", json.loads(r.data)["seq"]))
    return rows


def known(base, rows):
    """The lines of F-4's known gap: a call entry refused with the base's kinds, and a line differing
    from the base in n alone, by the count of calls entry refused before it (C-B5.29)."""
    out, shift = set(), 0
    for k, (b, (o, at, *_)) in enumerate(zip(base, rows, strict=True)):
        if at == ENTRY:
            same = b[0] == "refused" and [x for x, _ in b[1]] == [x for x, _ in o[1]]
            if same and (b[4] == o[4] or not recorded(b[4])):  # a base record: F-6, the node's
                out.add(k)
            shift += 1
        elif o and o != b and isinstance(o[3], int) and o[:3] + o[4:] == b[:3] + b[4:]:
            out |= {k} if b[3] - o[3] == shift else set()
    return out


def recorded(reading):
    """Whether a base reading is a ledger entry, ``<kind> <hash><<hash>``, not a state reading (the
    PM's default; C7c judges the node's reading against its own record instead). A proxy on the
    reading: a record the base links that a game's reading does not show is missed."""
    return bool(re.search(r"[0-9a-f]{6}<(?:[0-9a-f]{6}|-)(?:;|$)", str(reading or "")))


def tagged(lines, base, rows, status):
    """A report's lines with F-4's known lines tagged and left out of the exit status."""
    gap, where = known(base, rows), compare.differs(base, [r[0] for r in rows])
    if not gap:
        return lines, status
    lines = [line + f" {KNOWN}" * (k - 2 in gap) for k, line in enumerate(lines)]
    lines[-1] += f" ({len(gap)} the known spec/ gap, F-4)"
    return lines, 1 if set(where) - gap else 0


def report(labels, base, node):
    """``drive.report``, with F-4's known lines tagged."""
    lines, status = drive.report(labels, base, node)
    return tagged(lines, base, node, status)


class Carrier(GameApp):
    """``GameApp``, each request resolved as the actor and roles its transaction carries."""

    def __init__(self, game, close_at=None, key=None):
        self.carried, self.key = (None, []), key or KEY

        def run():
            fresh = game.run()
            b = fresh.ev.binding
            binds = {**b.binds, "identify": ex.with_actor(self._identify)}
            fresh.ev = dataclasses.replace(fresh.ev, binding=dataclasses.replace(b, binds=binds))
            return fresh

        super().__init__(dataclasses.replace(game, run=run), close_at)

    def _identify(self, i):
        """Identification at the index, from the block: the carried actor and roles, or refusal."""
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        actor, roles = self.carried
        return {"actor": ex.Who(actor, tuple(roles)), "verdict": ex.ALLOWED}

    def forged(self, kind, value):
        """Whether a transaction is a request without entry's valid tag."""
        return kind == "request" and not attested(self.key, value)

    def _forged_tx(self, tx):
        try:
            return self.forged(*fa.decode(tx))
        except ValueError:
            return False

    def check_tx(self, request):
        if self._forged_tx(request.tx):
            return abci.ResponseCheckTx(code=UNTAGGED, log=FORGED)
        return super().check_tx(request)

    def tagged_only(self, request):
        """PrepareProposal's request with every request lacking entry's valid tag left out."""
        out = abci.RequestPrepareProposal()
        out.CopyFrom(request)
        del out.txs[:]
        out.txs.extend(tx for tx in request.txs if not self._forged_tx(tx))
        return out

    def prepare_proposal(self, request):
        return super().prepare_proposal(self.tagged_only(request))

    def process_proposal(self, request):
        if any(self._forged_tx(tx) for tx in request.txs):
            return abci.ResponseProcessProposal(status=abci.ResponseProcessProposal.REJECT)
        return super().process_proposal(request)

    def carry(self, value):
        """Take a request's carried identification for its resolution."""
        self.carried = (value["actor"], value["roles"])

    def _finalize(self, kind, value):  # a committed block is trusted: no key on replay
        if kind == "request":
            self.carry(value)
        return super()._finalize(kind, value)
