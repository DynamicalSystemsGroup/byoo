"""Identity at the surface (F-13, R-11; MX-2, PH-13): a verified claim, bound to one role by the operator.

A call carries a `Claim`: who the transport verified it to be (issuer and subject), the client it came
through, and whether the issuer marked it as a test identity. The binding is operator configuration, read at
service start: per instance, one `Binding` per issuer and subject, naming the actor to record, the role in
the pairing's process, the clients the subject may use, the capabilities it holds and whether it is a test
identity. `Bindings.bind` turns a claim into a `Bound` identity or refuses it with `surface:unbound`: a call
with no claim, a subject with no entry, a client the entry does not allow (one identity presenting another's
client), or a marked claim for an entry that is not a test identity. A test identity's actor is recorded as
`synthetic:<actor>`, so every act it makes carries the mark into the trajectory.

The role a binding gives goes into every request; what that role may do is the base's to decide. Nothing here
reads a process's permissions, so the surface neither pre-empts nor softens a base refusal.

The capabilities are the operator's grant of the acts no process declares (starting an instance, a snapshot, a
return, a migration). An entry that lists none holds the defaults: every bound identity may take a snapshot,
and only an identity bound in a person role may start, return or migrate, because those change the shared
product for everyone. The operator may grant otherwise.

The local form may hold a `LocalDefault` in place of a binding file: every local claim is then bound on any
instance, in a person role of the pairing the instance runs under (placed by the surface, which knows the
pairing; see `Surface.place`), with the grant the default names. The hosted form never holds one.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from byoo.process import ProcessOntology, RoleKind
from byoo_surface import forms
from byoo_surface.layer.refusals import UNBOUND, stop

LOCAL = "local"
"""The issuer of a claim made in the local form, where the actor comes from a flag or the environment."""

SYNTHETIC = "synthetic:"
"""The mark a test identity's actor carries in every record it makes."""

ANY_BOUND = frozenset({"snapshot"})
"""The acts every bound identity may make by default."""

PERSON_BOUND = frozenset({"start", "return", "migrate"})
"""The acts only an identity bound in a person role may make by default."""


@dataclass(frozen=True)
class Claim:
    """Who a call says it is, as verified at the transport (or, locally, as given)."""

    issuer: str
    subject: str
    client: str | None = None
    marked: bool = False


@dataclass(frozen=True)
class Binding:
    """One entry of the operator's binding: for an instance, an issuer's subject bound to an actor and a role.

    `clients` empty means no client is named (the local form). `capabilities` None means the defaults."""

    instance: str
    issuer: str
    subject: str
    actor: str
    role: str
    clients: frozenset[str] = frozenset()
    capabilities: frozenset[str] | None = None
    test: bool = False


@dataclass(frozen=True)
class LocalDefault:
    """What the local form holds when no binding file is given: any local claim, on any instance, is bound as
    itself in the person roles of the pairing, with the grant `capabilities` (never the hosted form's)."""

    capabilities: frozenset[str]


@dataclass(frozen=True)
class Bound:
    """A claim bound to an instance: the actor as recorded, the role and the grant.

    `roles` is set only for a local default binding: the person roles of the pairing in declaration order, of
    which `role` is the first; the role of an act is the first of them its permissions allow
    (`Session.role_for`)."""

    claim: Claim
    instance: str
    actor: str
    role: str
    capabilities: frozenset[str] | None
    test: bool
    roles: tuple[str, ...] = ()
    by_default: bool = False

    def may(self, act: str, process: ProcessOntology) -> bool:
        """Whether the operator's grant lets this identity make `act` on its instance."""
        if self.capabilities is not None:
            return act in self.capabilities
        if act in ANY_BOUND:
            return True
        kinds = {r.name: r.kind for r in process.roles}
        return act in PERSON_BOUND and kinds.get(self.role) is RoleKind.PERSON


class Bindings:
    """The operator's binding of claims to roles, per instance."""

    def __init__(self, entries: Iterable[Binding], local_default: LocalDefault | None = None):
        self.local_default = local_default
        self._entries: dict[tuple[str, str, str], Binding] = {}
        for b in entries:
            key = (b.instance, b.issuer, b.subject)
            if key in self._entries:
                raise ValueError(
                    "two binding entries for instance "
                    f"{forms.shown(b.instance, forms.NAME_SHOWN)} of issuer "
                    f"{forms.shown(b.issuer, forms.NAME_SHOWN)} and subject "
                    f"{forms.shown(b.subject, forms.NAME_SHOWN)}"
                )
            self._entries[key] = b

    def bind(self, claim: Claim | None, instance: str) -> Bound:
        """The bound identity of `claim` on `instance`, or `surface:unbound`."""
        where = f"instance {forms.shown(instance, forms.NAME_SHOWN)}"
        required = "a verified identity that the operator has bound to a role on this instance"
        if claim is None:
            raise stop(UNBOUND, "a call with no identity", where, required)
        entry = self._entries.get((instance, claim.issuer, claim.subject))
        if entry is None and self.local_default is not None and claim.issuer == LOCAL:
            return Bound(
                claim,
                instance,
                claim.subject,
                "",
                self.local_default.capabilities,
                False,
                by_default=True,
            )
        who = f"subject {forms.shown(claim.subject, forms.NAME_SHOWN)} of issuer {forms.shown(claim.issuer, forms.NAME_SHOWN)}"
        if entry is None:
            raise stop(UNBOUND, f"{who} has no binding entry", where, required)
        if entry.clients and claim.client not in entry.clients:
            raise stop(
                UNBOUND,
                f"{who} came through client {forms.shown(claim.client, forms.NAME_SHOWN)}, which its entry does not allow",
                where,
                "the identity's own client: one identity cannot act as another",
            )
        if claim.marked and not entry.test:
            raise stop(
                UNBOUND,
                f"{who} carries the test marker and its entry is not a test identity",
                where,
                "a marked claim only for an entry bound as a test identity",
            )
        actor = SYNTHETIC + entry.actor if entry.test else entry.actor
        return Bound(claim, instance, actor, entry.role, entry.capabilities, entry.test)
