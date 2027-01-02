"""The five operations over the node (WP36-E5; C-B5.1, C-B5.2, C-B5.5; S12).

Phase 3 proof, not the base (R-18 as 02:21 reads it).

``Operations`` is the one interface the two adapters reach the node through, and it names neither:
``seam.py`` (the MCP wire, the only file that imports the ``mcp`` SDK, C-B5.19) and ``command.py``
(the command line, Click) each call these five and nothing else (C-B5.1). Its public set is
``spec/``'s ``OPERATIONS``. Every call identifies the credential it carries first, at entry, with the
game's own authority (C-B4's stand-in, ``fishery/applied.py``); a credential not verified, or the
authority down, is refused with its own type and nothing further runs (C-B5.2). Nothing of a call is
kept here between calls.

An act goes through WP35's entry and the node as the fishery's runs send it; the four reads are
``abci_query`` calls, answered by ``OperationsApp`` from the last commit's state, taking no index
(C-B5.5, C-B5.37). Each reply is one body: a typed result, or ``refused`` with kinds and names.
"""

import base64
import contextlib
import http.client
import json
import os
import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "fishery")]

import applied as ap
from functional import base as ex
from tendermint.abci import types_pb2 as abci

carrier, compare, queries, d = ap.carrier, ap.compare, ap.queries, ap.d
UNREACHED = [{"kinds": ["code failure"], "names": ["node"]}]  # out of reach, or unreadable (C1)
UNKNOWN = [{"kinds": ["cannot be determined"], "names": ["node"]}]  # an act's reply lost (C-B5.25)
MAX_TX = 500_000
"""The most bytes an act's transaction may hold: the node's RPC carries it in hex in the request line,
two characters a byte, under CometBFT's ``max_header_bytes`` (1048576, its config as written)."""
LOST = (OSError, RuntimeError, ValueError, LookupError, TypeError, AttributeError)
LOST += (http.client.HTTPException,)  # a reply cut short, or not in a query's form


def drafted(name):
    return [{"kinds": ["malformed draft"], "names": [name]}]


def _pos(p):
    return None if p is None else {"stage": p.stage, "step": p.aicc_step, "status": p.status}


class OperationsApp(queries.ListingApp):
    """The listing's carrier with the three reads as queries: each from the last commit's state."""

    def __init__(self, game, key=None):
        super().__init__(game)
        self.key = key or self.key  # entry's key, where entry runs in another process

    def query(self, request):
        read = {"/declarations": self.declared, "/case": self.case, "/state": self.state}
        if request.path not in read:
            return super().query(request)  # the listing, or its refusal of an unknown path
        body = read[request.path](request.data.decode())
        return abci.ResponseQuery(value=json.dumps(body).encode(), height=self.height)

    def declared(self, _):
        decl = self.binding.decl
        actions = [
            {"action": a.name, "kind": a.kind, "params": sorted(a.params)} for a in decl.actions
        ]
        metrics = [m.name for m in decl.metric.metrics] if decl.metric else []
        said = {"game": decl.name, "cases": list(d.CASES), "actions": actions, "metrics": metrics}
        said |= {"roles": list(d.ROLES), "vector_version": d.VECTOR_VERSION}  # held beside (S4 F3)
        return said | {"plays": [p.text for p in decl.playbook]}

    def case(self, case):
        held = self.fixed["held"]
        if case not in held.sigma:
            return {"refused": [{"kinds": ["case not held"], "names": [case]}]}
        status = ex.status_of(held).get(case)  # unknown while an actuation awaits its receipt
        return {"case": case, "position": _pos(held.sigma[case]), "status": status}

    def state(self, _):
        held = self.fixed["held"]
        cases = {c: _pos(p) for c, p in held.sigma.items()}
        return {"cases": cases, "n": held.n, "vector_version": d.VECTOR_VERSION}

    def _finalize(self, kind, value):
        """A request's outcome with its decision's warnings last, each with its reason (C-B5.9)."""
        result = super()._finalize(kind, value)
        if kind == "request":
            dec = self.values["reply.result"].decision
            why = getattr(dec, "reasons", None) or {}
            said = [[k, n, why.get(n)] for k, n in getattr(dec, "warnings", ())]
            data = json.loads(result.data)
            result.data = json.dumps(data | {"outcome": [*data["outcome"], said]}).encode()
        return result


class Operations:
    """The five operations (C-B5.1) over the node whose RPC listens on 127.0.0.1 at ``rpc``."""

    def __init__(self, rpc, game=ap.APPLIED, key=None):
        self.rpc, self.game = rpc, game
        self.entry = carrier.Entry(game, key)  # the authority and entry's key (the custodian's)

    def _identified(self, credential):
        """C-B5.2: the refusal if identification refuses, else None."""
        found = self.entry.identify({"credential": credential or "any", "after": ex.ALLOWED})
        v = found["verdict"]
        return None if v.status == "allowed" else [{"kinds": list(v.kinds), "names": list(v.names)}]

    def _query(self, operation, path, credential, data=""):
        if refused := self._identified(credential):
            return {"operation": operation, "refused": refused}
        try:
            hexed = data.encode().hex()
        except (AttributeError, UnicodeEncodeError):  # not text, or not UTF-8 (a lone surrogate)
            return {"operation": operation, "refused": drafted(operation)}
        ask = f"abci_query?path={urllib.parse.quote(json.dumps(path))}&data=0x{hexed}"
        try:
            body = json.loads(base64.b64decode(compare.rpc(self.rpc, ask)["response"]["value"]))
            refused = body.pop("refused", [])
            if not isinstance(refused, list) or not all(isinstance(r, dict) for r in refused):
                raise ValueError(refused)  # not the form a refusal takes: the node's reply unread
        except LOST:
            return {"operation": operation, "refused": UNREACHED}
        return {"operation": operation, "refused": refused, "result": body}

    def declarations(self, credential):
        return self._query("declarations", "/declarations", credential)

    def listing(self, credential):
        return self._query("listing", queries.PATH, credential, credential)

    def case(self, credential, case):
        return self._query("case", "/case", credential, case)

    def state(self, credential):
        return self._query("state", "/state", credential)

    def act(self, credential, action, case=None, params=None, identity=None):
        request = {"action": action, "case": case, "params": params or {}, "identity": identity}
        tx = self.entry.enter(
            json.dumps({"request": request | {"credential": credential}}).encode()
        )
        unsent = {"operation": "act", "move": None, "n": "-", "block": "-", "index": "-"}
        unsent |= {"warnings": []}
        if len(tx) > MAX_TX:  # too big to carry: intake's refusal, recorded at entry (C-B5.29)
            said = [self.entry.key, self.entry.wal, "intake", ["malformed draft"], [action]]
            tx = carrier.carried(carrier.recorded(*said))
        try:
            ((o, block, index),) = carrier.on_node(self.rpc, [[tx]])
        except LOST as err:  # a reply that refuses or garbles byoo's own item is byoo's fault (C1)
            ours = not isinstance(err, OSError | RuntimeError | http.client.HTTPException)
            ours = ours or str(err).startswith(repr(tx))  # the carrier's refusal of the item sent
            lost = {"decision": None, "refused": UNREACHED if ours else UNKNOWN}
            return unsent | lost  # else lost, or the RPC's error: the move may be taken (C-B5.25)
        refused = [{"kinds": k, "names": n} for k, n in o[1]] if o[0] == "refused" else []
        warned = [{"kinds": [k], "names": [n], "reason": r} for k, n, r in [*o, []][5]]
        return {
            "operation": "act",
            "decision": o[0],
            "refused": refused,
            "move": o[2],
            "n": o[3],
            "warnings": warned,
        } | {
            "block": block,
            "index": index,
        }


def entry_key():
    """Entry's key from ``BYOO_ENTRY_KEY``, in hex, or None; a ValueError naming it if not hex."""
    said = os.environ.get("BYOO_ENTRY_KEY")
    try:
        return said and bytes.fromhex(said)
    except ValueError:
        raise ValueError("BYOO_ENTRY_KEY is not hex") from None


@contextlib.contextmanager
def from_env(game=ap.APPLIED):
    """``Operations`` on the node at ``BYOO_NODE_RPC``; with none set, a node started here beside the
    game's application and stopped with it, by its own PID (C-B5.23's one process that starts and
    stops them together). ``BYOO_ENTRY_KEY``, in hex, is entry's key where the node's carrier runs in
    another process."""
    key = entry_key()
    if rpc := os.environ.get("BYOO_NODE_RPC"):
        yield Operations(int(rpc), game, key)
        return
    with compare.serving(OperationsApp(game, key=key)) as home:
        yield Operations(home.rpc, game, key)
