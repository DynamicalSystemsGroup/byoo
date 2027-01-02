"""One credential carrier for every game on ``GameApp``'s path: WP35-M7a's shape (WP35-C7).

It takes the place of C2's ``ActorApp``, C3b's ``CredentialApp``, C6's ``Carried`` and C5's
credential field, which each put the caller's credential in the request's transaction and identified
it in FinalizeBlock, so that the block kept it (G-R2, ``../../mitigations/credentials.md``):

- ``Entry`` stands before the node. It asks the game's own authority (its binding's ``identify``) for
  each request and drops the credential. A verified request carries the actor and the claims its roles
  come from (``actor``, ``roles``) and entry's tag, an HMAC (SHA-256) under the custodian's key over the
  rest of the request, a fresh nonce included (M7a's, ``proofs/credentials_app.py``'s form; C-B5.2). A
  failed identification is refused at entry and takes no index (C-B5.29; WP35-C7b): entry writes M3's
  refusal record (``../../mitigations/refusals.md``, pick (b)) to the rig's file, flushed before it
  replies, and submits it tagged (WP35-C7c). A request that names no credential is identified as WP33's
  ``any``. Intake's form is left to CheckTx, which records its own refusals as M3's ``Recorded`` does;
- ``Carrier`` is ``GameApp`` with the game's ``identify`` read from the block: CheckTx refuses a
  request or record without a valid tag, past its instant, or with a nonce committed (``seen``, in
  the app hash, pruned past each instant; WP35-C7d), PrepareProposal proposes only tagged items,
  the records first, and ProcessProposal rejects a
  block holding another. A committed block is trusted, so FinalizeBlock does not check and a replay
  needs neither the key nor an authority (the ACE's revised call): each request resolves as the actor
  and roles it carries, and each record is linked in the chain of no case, where the ledger slot keeps it, with no index, through a
  refusal event of no case run through the game's ledger rule (C-B3.8), its head in the app hash.

The key is made for the run (``KEY``), never written in the source or a block.
"""

import base64
import dataclasses
import hashlib
import hmac
import json
import os
import secrets
import tempfile
import time
from pathlib import Path

import compare
import drive
from app import fishery_app as fa
from functional import base as ex
from game_app import GameApp
from logical import components
from tendermint.abci import types_pb2 as abci

KEY = secrets.token_bytes(32)
"""Entry's key, the custodian's: a test key made for the run."""
UNTAGGED, FORGED = 5, "not from intake"
"""CheckTx's code and log for a request without entry's valid tag (M7a's)."""
ENTRY = "entry"
"""Where a call refused at entry ended: its line's block."""
CHECKED = "CheckTx"
"""Where a call CheckTx refused ended: its line's block."""
KNOWN = "known spec/ gap (F-4)"
RESENT = "resent"
"""CheckTx's log, under code 5, for a tagged item whose nonce a block already holds."""
WINDOW, EXPIRED = 600 * 10**9, "expired"
"""The custodian's window, in ns, and the log, under code 5, of an item past its instant (WP35-C7d)."""
NO_CASE = "(no case)"
"""The end of a line's reading of its record: its entry in the chain of no case, or ``record <r>``
where the slot keeps no refusal."""
ITEMS, SIGNALS = ("refusal", "wake"), ("grow", "receipt", "wait")
RECORD = {"r": int, "check": str, "kinds": list, "names": list, "case": type(None), "arrived": int}
RECORD |= {"source": int, "nonce": str, "until": int, "tag": str}  # exact fields, types (WP35-C7e)
RECORDS = [RECORD | {"source": t} for t in (int, float, str)]  # the source instant as sent
FILES = Path(tempfile.mkdtemp(prefix="byoo-refusals-"))
"""The rig's files for the run, one for each entry and each application."""


def _canonical(kind, value):  # the kind, 0x00, the rest (WP35-C7e)
    rest = json.dumps({k: v for k, v in value.items() if k != "tag"}, sort_keys=True)
    return kind.encode() + b"\x00" + rest.encode()


def attested(key, kind, request):
    """Whether ``request`` carries entry's tag under ``key``, a nonce and no credential; False with
    no key."""
    if (
        key is None
        or "credential" in request
        or (kind == "refusal" and {k: type(v) for k, v in request.items()} not in RECORDS)
        or (kind == "refusal" and {*map(type, request["kinds"] + request["names"])} - {str})  # O-6
        or (kind == "request" and type(request.get("actor")) is not str)  # C8f, O-23 to O-25
        or (kind == "request" and type(request.get("roles")) is not list)
        or (kind == "request" and {*map(type, request["roles"])} - {str})
        or not all(isinstance(request.get(k), str) for k in ("tag", "nonce"))
        or not isinstance(request.get("until"), int)
    ):
        return False
    tag = hmac.new(key, _canonical(kind, request), hashlib.sha256).hexdigest()
    return hmac.compare_digest(tag, request["tag"])


def tagged_as(key, kind, value):
    """``value`` with a fresh nonce, its instant (now and the window) and entry's tag (C-B5.2; M1's)."""
    return signed(
        key, kind, value | {"nonce": secrets.token_hex(8), "until": time.time_ns() + WINDOW}
    )


def signed(key, kind, value):
    """``value`` with entry's tag under ``key``, over the rest of it (WP35-C7h)."""
    return value | {"tag": hmac.new(key, _canonical(kind, value), hashlib.sha256).hexdigest()}


def recorded(key, wal, check, kinds, names, source=None):
    """M3's refusal record, tagged: its number, check, kinds and names, its two instants, no case and
    no actor or credential; appended to the rig's file and flushed before the reply (C-B5.29)."""
    at, held = time.time_ns(), wal.read_text().splitlines() if wal.exists() else []
    record = {"r": len(held) + 1, "check": check, "kinds": kinds, "names": names, "case": None}
    record = tagged_as(key, "refusal", record | {"arrived": at, "source": source or at})
    with wal.open("a") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return record


def carried(record):
    """A record's transaction, the same bytes from entry and from the proposer."""
    return json.dumps({"refusal": record}, sort_keys=True).encode()


def item(tx):
    """A transaction's ``(kind, value)``: WP33's forms, a record or a wake; ``(None, None)`` else."""
    try:
        return fa.decode(tx)
    except (ValueError, TypeError):  # TypeError: an unhashable value where it reads one (C8f)
        try:
            (kind, value), *more = json.loads(tx).items()
        except (ValueError, AttributeError, UnicodeDecodeError):
            return None, None
        ok = kind == "wake" or (kind == "refusal" and isinstance(value, dict))
        return (kind, value) if ok and not more else (None, None)


class Entry:
    """Identification before the node, for one game: the credential in, a tagged request or a refusal out."""

    def __init__(self, game, key=None, wal=None):
        self.identify, self.key = game.run().ev.binding.binds["identify"], key or KEY
        self.wal = wal or FILES / f"entry-{secrets.token_hex(4)}.jsonl"

    def enter(self, tx):
        """The request with its credential dropped, the actor and roles carried and tagged; or, where
        identification refuses, its record, written to the rig's file and tagged (``refusal`` reads it)."""
        request = dict(json.loads(tx)["request"])
        credential = request.pop("credential", None) or "any"
        found = self.identify({"credential": credential, "after": ex.ALLOWED})
        who, verdict = found["actor"], found["verdict"]
        if verdict.status != "allowed":
            kinds, names, at = list(verdict.kinds), list(verdict.names), request.get("time")
            return carried(recorded(self.key, self.wal, "identify", kinds, names, at))
        request |= {"actor": who.subject, "roles": list(who.claims)}
        return json.dumps({"request": tagged_as(self.key, "request", request)}).encode()

    def __call__(self, plan):
        """Each call's ``(label, transactions)`` with its request, the last, through entry."""
        return [(label, [*txs[:-1], self.enter(txs[-1])]) for label, txs in plan]


def refusal(tx):
    """The kinds and names of entry's record of a call it refused, ``[kinds, names]``, or None."""
    kind, value = item(tx)
    return [value["kinds"], value["names"]] if kind == "refusal" else None


def at_entry(refused, reading=None):
    """The line of a call refused before an index: its kinds and names, n shown as "-", and its
    record: its entry in the chain of no case, where the slot keeps one."""
    return ["refused", [refused], None, "-", reading]


def checked(log, reading=None):
    """The line of a request CheckTx refused, from its log (F-15's form)."""
    r = json.loads(log)
    return at_entry([r["kinds"], r["names"]], reading)


def _reading(results):
    """The last record's reading among a block's results' data."""
    found = [json.loads(d) for d in results if d]
    return next((d["reading"] for d in reversed(found) if "refusal" in d), None)


def linked(port, tx):
    """Entry's record sent to the node and committed: its entry's reading."""
    result = compare.rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")
    if result["check_tx"]["code"] or result["tx_result"]["code"]:
        raise RuntimeError(f"{tx!r} refused: {result['check_tx']['log']}")
    return _reading([base64.b64decode(result["tx_result"]["data"])])


def woken(port):
    """The wake (M3's), a block for CheckTx's record when nothing is pooled: the record's reading."""
    tx = json.dumps({"wake": secrets.token_hex(8)}).encode()
    height = compare.rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")["height"]
    done = compare.rpc(port, f"block_results?height={height}")["txs_results"]
    return _reading([base64.b64decode(r["data"]) for r in done if r.get("data")])


def on_node(port, txs_by_call):
    """``compare.on_node``, each call's ``(outcome, block, index)``: a call entry refused is a line of
    block ``ENTRY``, its other transactions and its record sent; a request CheckTx refuses is a line
    of block ``CHECKED``, its record carried by the wake's block."""
    rows = []
    for txs in txs_by_call:
        for tx in txs:
            if (refused := refusal(tx)) is not None:
                rows.append((at_entry(refused, linked(port, tx)), ENTRY, "-"))
                break
            result = compare.rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")
            if result["check_tx"]["code"] != 0 and "request" in json.loads(tx):
                rows.append((checked(result["check_tx"]["log"], woken(port)), CHECKED, "-"))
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

    def block(txs):  # a block as the node proposes it: the results' data
        txs = app.prepare_proposal(abci.RequestPrepareProposal(txs=txs, max_tx_bytes=1 << 20)).txs
        return [r.data for r in app.finalize_block(abci.RequestFinalizeBlock(txs=txs)).tx_results]

    for txs in txs_by_call:
        for tx in txs:
            c = app.check_tx(abci.RequestCheckTx(tx=tx))
            if (refused := refusal(tx)) is not None:
                rows.append((at_entry(refused, _reading(block([tx]))), ENTRY, "-"))
                break
            if c.code:
                rows.append((checked(c.log, _reading(block([]))), CHECKED, "-"))
                break
            (r,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        else:
            rows.append((json.loads(r.data)["outcome"], "-", json.loads(r.data)["seq"]))
    return rows


def without(base_of, steps):
    """The contract base's maker: ``base_of`` (``spec/``'s rows for some steps) run over ``steps``
    with the calls a set names left out, those calls' rows None (WP35-C7c)."""

    def again(refused):
        kept, k = [], -1
        for step in steps:
            k += step[0] not in SIGNALS
            kept += [step] if step[0] in SIGNALS or k not in refused else []
        made = iter(base_of(kept))
        return [None if j in refused else next(made) for j in range(k + 1)]

    return again


def known(base, rows, again=None):
    """The lines of F-4's known gap, judged against the contract base (``again``, ``spec/`` with the
    calls refused at entry with the base's kinds left out): a line not so refused whose row is the
    contract base's;
    a line refused at entry, by entry or CheckTx, with the base's kinds and its own record as its
    reading (its entry in the chain of no case, where the slot keeps one) (C-B5.29, C-B3.8), whatever the base's reading. With no
    contract base, no line but one refused at entry is known."""
    refused = {k for k, (_, at, *_) in enumerate(rows) if at in (ENTRY, CHECKED)}
    alike = {  # refused at entry as spec/ refuses it: only these leave the contract base
        k
        for k in refused
        if base[k][0] == "refused" and [x for x, _ in base[k][1]] == [x for x, _ in rows[k][0][1]]
    }
    contract, out = again(alike) if again else [None] * len(rows), set()
    for k, (b, (o, *_)) in enumerate(zip(base, rows, strict=True)):
        if k in refused:
            out |= {k} if k in alike and str(o[4]).endswith(NO_CASE) else set()
        elif o is not None and o != b and o == contract[k]:
            out.add(k)
    return out


def tagged(lines, base, rows, status, again=None):
    """A report's lines with F-4's known lines tagged and left out of the exit status."""
    gap, where = known(base, rows, again), compare.differs(base, [r[0] for r in rows])
    if not gap:
        return lines, status
    lines = [line + f" {KNOWN}" * (k - 2 in gap) for k, line in enumerate(lines)]
    lines[-1] += f" ({len(gap)} the known spec/ gap, F-4)"
    return lines, 1 if set(where) - gap else 0


def report(labels, base, node, again=None):
    """``drive.report``, with F-4's known lines tagged against the contract base ``again``."""
    lines, status = drive.report(labels, base, node)
    return tagged(lines, base, node, status, again)


class Carrier(GameApp):
    """``GameApp``, each request resolved as the actor and roles its transaction carries."""

    def __init__(self, game, close_at=None, key=None, wal=None):
        self.carried, self.key, self.seen, self.no_case = (None, []), key or KEY, {}, ""
        self.wal = wal or FILES / f"app-{secrets.token_hex(4)}.jsonl"
        lines = self.wal.read_text().splitlines() if self.wal.exists() else []
        self.held = [r for r in map(json.loads, lines) if type(r) is dict]  # pending (O-27)

        def run():
            fresh = game.run()
            b = fresh.ev.binding
            pipe, d = b.binds.get("ledger pipeline"), fresh.decl
            self.rules = components.ledger_rules(d) if d.ledger else None
            self.pipeline = pipe and self._headed(pipe)
            binds = {**b.binds, "identify": ex.with_actor(self._identify)}
            binds |= {"ledger pipeline": self.pipeline} if pipe else {}
            fresh.ev = dataclasses.replace(fresh.ev, binding=dataclasses.replace(b, binds=binds))
            return fresh

        super().__init__(dataclasses.replace(game, run=run), close_at)
        self.game = game  # a copy from the caller's game wraps afresh, never re-pointing this app

    def _identify(self, i):
        """Identification at the index, from the block: the carried actor and roles, or refusal."""
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        actor, roles = self.carried
        return {"actor": ex.Who(actor, tuple(roles)), "verdict": ex.ALLOWED}

    def _headed(self, pipe):
        """The game's pipeline, the head of its chain of no case kept as it moves (``no_case``)."""

        def fill(i):
            out = pipe(i)
            for z in out["entries"]:
                self.no_case = z.env.hash if z.env.case is None else self.no_case
            return out

        return fill

    @staticmethod
    def _nonce(tx):
        kind, value = item(tx)
        return value.get("nonce") if kind in ("request", "refusal") else None

    @staticmethod
    def _past(tx, now):
        """Whether ``tx`` is a request or record whose instant is before ``now``, ns (WP35-C7f)."""
        kind, value = item(tx)
        return kind in ("request", "refusal") and value.get("until", now) < now

    def _once(self, txs):
        """The tagged items of ``txs``, each nonce's first alone (F3)."""
        out, nonces = [], set()
        for t in txs:
            if not self._forged_tx(t) and (n := self._nonce(t)) not in nonces:
                out.append(t)
                nonces |= {n} - {None}
        return out

    def forged(self, kind, value):
        """Whether a transaction is a request or record without entry's valid tag, or resent."""
        tagged = kind in ("request", "refusal")
        return tagged and not (attested(self.key, kind, value) and value["nonce"] not in self.seen)

    def _forged_tx(self, tx):  # a case not text or none: intake's at CheckTx, rejected in a block
        kind, value = item(tx)
        plain = kind != "request" or type(value.get("case")) in (str, type(None))  # C8f, O-26
        return self.forged(kind, value) or not plain

    def check_tx(self, request):
        kind, value = item(request.tx)
        if self.forged(kind, value):
            nonce = value.get("nonce")  # a malformed item's may not be hashable (WP35-C7e)
            log = RESENT if isinstance(nonce, str) and nonce in self.seen else FORGED
            return abci.ResponseCheckTx(code=UNTAGGED, log=log)
        if kind in ("request", "refusal") and value["until"] < time.time_ns():  # the wall clock's
            return abci.ResponseCheckTx(code=UNTAGGED, log=EXPIRED)
        if kind in ITEMS:
            return abci.ResponseCheckTx(code=0)
        try:
            out = super().check_tx(request)
        except TypeError:  # no form WP33's decode reads: an unhashable value (C8f)
            return abci.ResponseCheckTx(code=1, log="no transaction of a known form")
        if out.codespace == fa.CHECK and request.type == abci.CheckTxType.NEW:  # M3's Recorded
            r, at = json.loads(out.log), value.get("time")
            self.held.append(recorded(self.key, self.wal, r["check"], r["kinds"], r["names"], at))
        return out

    def tagged_only(self, request, now=None):
        """PrepareProposal's request with every untagged, resent or past item (by ``now`` or its time;
        WP35-C7f), and every record and wake, left out: ``carrying`` puts those first."""
        out, now = abci.RequestPrepareProposal(), now or request.time.ToNanoseconds()
        out.CopyFrom(request)
        del out.txs[:]
        kept = [t for t in request.txs if item(t)[0] not in (*ITEMS, None)]  # a form (C8f)
        kept = (t for t in kept if not self._forged_tx(t))
        out.txs.extend(self._once(t for t in kept if not self._past(t, now)))  # tag first (C8c)
        return out

    def carrying(self, txs, now):
        """The items a proposal puts first: CheckTx's records not yet linked, each tagged again with
        its nonce and an instant the window past ``now``, then the pool's, then wakes."""
        pool = [
            t
            for t in txs
            if item(t)[0] == "refusal" and not (self._forged_tx(t) or self._past(t, now))
        ]
        mine = [
            carried(signed(self.key, "refusal", r | {"until": now + WINDOW})) for r in self.held
        ]
        return [*self._once([*mine, *pool]), *(t for t in txs if item(t)[0] == "wake")]

    def prepare_proposal(self, request):
        proposed = super().prepare_proposal(self.tagged_only(request)).txs
        now = request.time.ToNanoseconds()  # the header's instant (WP35-C7d)
        return abci.ResponsePrepareProposal(txs=[*self.carrying(request.txs, now), *proposed])

    def peeled(self, txs, now):
        """The transactions after the leading items, or None where an item is out of place."""
        kinds = [item(t)[0] for t in txs]
        k = next((j for j, kind in enumerate(kinds) if kind not in ITEMS), len(kinds))
        ok = kinds[:k] == sorted(kinds[:k]) and not {*ITEMS, None} & set(kinds[k:])  # junk too
        bad = any(self._forged_tx(t) or self._past(t, now) for t in txs)  # or past (WP35-C7f)
        nonces = [n for n in map(self._nonce, txs) if n]  # strings, where nothing is forged
        ok = ok and not bad and len(nonces) == len(set(nonces))  # no nonce twice in a block
        return txs[k:] if ok else None

    def process_proposal(self, request):
        if (rest := self.peeled(list(request.txs), request.time.ToNanoseconds())) is None:
            return abci.ResponseProcessProposal(status=abci.ResponseProcessProposal.REJECT)
        return super().process_proposal(abci.RequestProcessProposal(txs=rest))

    def finalize_block(self, request):
        now = request.time.ToNanoseconds()  # the header's instant, ns (WP35-C7d)
        expired = abci.ExecTxResult(code=UNTAGGED, log=EXPIRED)  # passed over (WP35-C7f)
        # `_past` is safe here: a committed block passed ProcessProposal's `peeled`, which rejects a
        # forged item (an `until` not an int) before `_past` (WP35-C8c); a replay re-runs those blocks
        # `in_process` skips ProcessProposal; its items came through CheckTx or PrepareProposal
        results = [expired if self._past(t, now) else self._finalize(*item(t)) for t in request.txs]
        return self.pruned(now, results)

    def pruned(self, now, results):
        """The block's response, the nonces past ``now``, ns, pruned first (WP35-C7g; C5App's too)."""
        self.seen = {n: until for n, until in self.seen.items() if until >= now}  # pruned
        self.record(results)
        return abci.ResponseFinalizeBlock(tx_results=results, app_hash=self.app_hash())

    def carry(self, value):
        """Take a request's carried identification for its resolution, and spend its nonce."""
        self.carried, self.seen[value["nonce"]] = (value["actor"], value["roles"]), value["until"]

    def _finalize(self, kind, value):  # a committed block is trusted: no key on replay
        if kind == "wake":
            return abci.ExecTxResult()
        if kind == "refusal":  # linked: no longer held
            self.seen[value["nonce"]] = value["until"]
            self.held = [r for r in self.held if r.get("nonce") != value["nonce"]]
            return self._link(value)
        if kind == "request":
            self.carry(value)
        return super()._finalize(kind, value)

    def _link(self, record):
        """A record linked in the chain of no case: a refusal event of no case, index or actor, with
        its two instants, through the game's ledger rule to its pipeline, from the pipeline's own head
        of no case; where the slot keeps no refusal, nothing is linked and the head stays (C-B3.8,
        C-B5.29, C-P4.1). No sequence index."""
        check = (record["check"], tuple(record["kinds"]), tuple(record["names"]))
        payload = {"decision": ex.Refusal(None, (check,)), "move_result": None}
        instants = {k: record[k] for k in ("arrived", "source")}
        n = self.run.x["held"].n  # resolutions so far: the last one's index is n - 1 (C-B3.18)
        e = ex.Event("refusal", None, n - 1 if n else None, None, None, payload | instants)
        rules = (
            self.rules({"events": (e,), "positions": {}, "observation": {}}) if self.rules else {}
        )
        found = rules.get("payloads") and self.pipeline
        entries = self.pipeline({"payloads": rules["payloads"]})["entries"] if found else ()
        shown = [f"{z.env.kind} {z.env.hash[:6]}<{(z.env.predecessor or '-')[:6]}" for z in entries]
        reading = f"{'; '.join(shown) or f'record {record["r"]}'} {NO_CASE}"
        return abci.ExecTxResult(
            data=json.dumps({"refusal": record["r"], "reading": reading}).encode()
        )

    def app_hash(self):
        """WP33's hash, with the head of the game pipeline's chain of no case, as any entry of no case
        moves it, and the nonces the blocks hold."""
        spent = json.dumps(sorted(self.seen.items())).encode()
        return hashlib.sha256(super().app_hash() + self.no_case.encode() + spent).digest()
