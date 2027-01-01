"""One credential carrier for every game on ``GameApp``'s path: WP35-M7a's shape (WP35-C7).

It takes the place of C2's ``ActorApp``, C3b's ``CredentialApp``, C6's ``Carried`` and C5's
credential field, which each put the caller's credential in the request's transaction and identified
it in FinalizeBlock, so that the block kept it (G-R2, ``../../mitigations/credentials.md``):

- ``Entry`` stands before the node. It asks the game's own authority (its binding's ``identify``) for
  each request, drops the credential, and puts in the request what identification gave: the actor and
  the claims its roles come from (``actor``, ``roles``), or, where identification refused, its kinds and
  names (``refused``), so the request is refused at its index as ``spec/`` refuses it. A request that
  names no credential is identified as WP33's ``any``. Intake's form is left to CheckTx, as today;
- ``Carrier`` is ``GameApp`` with the game's ``identify`` read from the block: each request resolves as
  the actor and roles it carries, and no authority is asked, so a replay needs none.
"""

import dataclasses
import json

from functional import base as ex
from game_app import GameApp


class Entry:
    """Identification before the node, for one game: the credential in, the actor and roles out."""

    def __init__(self, game):
        self.identify = game.run().ev.binding.binds["identify"]

    def enter(self, tx):
        """A request's transaction with its credential dropped and its identification carried."""
        request = dict(json.loads(tx)["request"])
        credential = request.pop("credential", None) or "any"
        found = self.identify({"credential": credential, "after": ex.ALLOWED})
        who, verdict = found["actor"], found["verdict"]
        request |= {"actor": who and who.subject, "roles": list(who.claims) if who else []}
        if verdict.status != "allowed":
            request["refused"] = [list(verdict.kinds), list(verdict.names)]
        return json.dumps({"request": request}).encode()

    def __call__(self, plan):
        """Each call's ``(label, transactions)`` with its request, the last, through entry."""
        return [(label, [*txs[:-1], self.enter(txs[-1])]) for label, txs in plan]


class Carrier(GameApp):
    """``GameApp``, each request resolved as the actor and roles its transaction carries."""

    def __init__(self, game, close_at=None):
        self.carried = (None, [], None)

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
        actor, roles, refused = self.carried
        if refused:
            return {"actor": None, "verdict": ex.refused(list(zip(*refused, strict=True)))}
        return {"actor": ex.Who(actor, tuple(roles)), "verdict": ex.ALLOWED}

    def carry(self, value):
        """Take a request's carried identification for its resolution."""
        self.carried = (value.get("actor"), value.get("roles", []), value.get("refused"))

    def _finalize(self, kind, value):
        if kind == "request":
            self.carry(value)
        return super()._finalize(kind, value)
