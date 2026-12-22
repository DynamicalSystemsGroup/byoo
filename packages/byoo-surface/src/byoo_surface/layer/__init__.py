"""The operations layer: the one layer of surface operations over the base's public API.

The adapters call it and nothing else. It calls the base's public API and the store protocol it defines
(`store`), and imports no pairing: an installed pairing reaches it as an object handed to the registry
lookup (`registry`). Its modules: `catalogue` (the operations derived from a pairing's declarations),
`registry` (installed pairings and the lookup), `bundle` (an entry's bundle turned into an installed pairing), `identity` (the binding of a claim to a role), `session`
(a bound identity on an instance), `operations` (set, read, trial and land, and the dispatcher), `admission`
(MX-8's routine for the acts no process declares), `trials` (the trial table), `refusals` (the outcomes and
their encoder), `store` (the store protocol), `memory` (the in-memory store), and `wiring` (every module's generic
operations joined, which the catalogue offers and the dispatcher runs).
"""
