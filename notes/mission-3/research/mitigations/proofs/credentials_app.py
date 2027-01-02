"""The chosen option of ``../credentials.md`` on WP33's harness: identification at entry, beside the node.

- ``Authority`` stands in for the upstream authority as ``spec/physical`` describes its file stand-in:
  verified claim sets keyed by the credential's digest, giving one of three replies (C-B4.1);
- ``Intake`` is entry beside the node (C-B5.29): it asks the authority for each call, refuses with the
  authority's own type (C-B4.2), drops the credential, and submits a request holding the actor (issuer
  and subject, C-B4.3), the roles the declared mapping gives (C-B4.5) and intake's tag over the rest;
- ``Verified`` extends WP33's fishery application (imported and not edited): ``CheckTx`` and
  ``ProcessProposal`` refuse a request intake did not tag; ``FinalizeBlock`` resolves each request with
  the actor and roles the block carries and calls no authority, so a replay needs neither the authority
  nor the key.

The tag is an HMAC over the request under a key intake and the node share, one validator beside one
intake; with several validators a public-key signature takes its place (the page, section 4).
"""

import dataclasses
import hashlib
import hmac
import json
import sys
from pathlib import Path

ROUNDTRIP = Path(__file__).resolve().parents[2] / "reuse" / "roundtrip"
if str(ROUNDTRIP) not in sys.path:
    sys.path.insert(0, str(ROUNDTRIP))

import compare
from app import fishery_app as fa
from functional import base as ex
from functional.evaluate import Evaluator
from logical.components import BASE
from node import configure
from tendermint.abci import types_pb2 as abci

__all__ = ["UNTAGGED", "Authority", "Intake", "Verified", "abci", "attested", "compare"]
__all__ += ["configure", "fa", "holding"]
UNTAGGED = 5
"""CheckTx's code for a request intake did not tag (WP33's codes are 1 to 4)."""


def _canonical(request):  # its kind, 0x00, the rest: the carrier's form (WP35-C7e)
    rest = json.dumps({k: v for k, v in request.items() if k != "tag"}, sort_keys=True)
    return b"request\x00" + rest.encode()


def attested(key, request):
    """Whether ``request`` carries intake's tag under ``key`` and no credential; False with no key."""
    if key is None or "credential" in request or not isinstance(request.get("tag"), str):
        return False
    tag = hmac.new(key, _canonical(request), hashlib.sha256).hexdigest()
    return hmac.compare_digest(tag, request["tag"])


class Authority:
    """Verified claim sets keyed by the credential's digest; ``reachable`` False stands for one down."""

    def __init__(self, identities):
        self.known = {hashlib.sha256(c.encode()).hexdigest(): v for c, v in identities.items()}
        self.reachable = True

    def verify(self, credential):
        """``("verified", identity)``, ``("not verified", None)`` or ``("cannot be determined", None)``."""
        if not self.reachable:
            return "cannot be determined", None
        found = self.known.get(hashlib.sha256(credential.encode()).hexdigest())
        return ("verified", found) if found else ("not verified", None)


REFUSED = {
    "not verified": "credential not verified",
    "cannot be determined": "authority unreachable",
}
"""Each reply of the authority that ends the call, and the refusal type entry gives it (C-B4.2)."""


class Intake:
    """Entry beside the node: identify, drop the credential, tag what is submitted."""

    def __init__(self, authority, mapping, key):
        self.authority, self.mapping, self.key = authority, mapping, key

    def enter(self, call):
        """``(transaction, None)`` for a verified caller, or ``(None, refusal type)``; nothing is kept."""
        call = dict(call)
        reply, who = self.authority.verify(call.pop("credential"))
        if reply != "verified":
            return None, REFUSED[reply]
        roles = sorted({self.mapping[c] for c in who["claims"] if c in self.mapping})
        request = {**call, "actor": f"{who['issuer']}#{who['subject']}", "roles": roles}
        request["tag"] = hmac.new(self.key, _canonical(request), hashlib.sha256).hexdigest()
        return json.dumps({"request": request}, sort_keys=True).encode(), None


class Verified(fa.FisheryApp):
    """The fishery, taking only requests intake tagged and resolving each as the actor it carries."""

    def __init__(self, key, close_at=None):
        super().__init__(close_at)
        self.key, self.carried, self.identified = key, None, []
        binds = {**self.run.binding.binds, "identify": ex.with_actor(self._identify)}
        self.run.binding = dataclasses.replace(self.run.binding, binds=binds)
        self.run.ev = Evaluator(self.run.binding, **BASE)

    def _identify(self, i):
        """Identification at resolution: the actor and roles entry verified, from the block; no authority."""
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        actor, roles = self.carried
        self.identified.append(actor)
        return {"actor": ex.Who(actor, tuple(roles)), "verdict": ex.ALLOWED}

    def _untagged(self, tx):
        try:
            kind, value = fa.decode(tx)
        except ValueError:
            return False
        return kind == "request" and not attested(self.key, value)

    def check_tx(self, request):
        if self._untagged(request.tx):
            return abci.ResponseCheckTx(code=UNTAGGED, log="not from intake")
        return super().check_tx(request)

    def process_proposal(self, request):
        if any(self._untagged(tx) for tx in request.txs):
            return abci.ResponseProcessProposal(status=abci.ResponseProcessProposal.REJECT)
        return super().process_proposal(request)

    def _finalize(self, kind, value):
        if kind == "request":
            self.carried = (value["actor"], value["roles"])
        return super()._finalize(kind, value)


def holding(home, needle):
    """The files under a node's home, relative and sorted, whose bytes hold ``needle`` as it is or in hex."""
    home, raw = Path(home), needle.encode()
    forms = (raw, raw.hex().encode(), raw.hex().upper().encode())
    files = [p for p in home.rglob("*") if p.is_file()]
    return sorted(
        str(p.relative_to(home)) for p in files if any(f in p.read_bytes() for f in forms)
    )
