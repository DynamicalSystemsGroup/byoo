"""The surface and a caller's session: one bound identity on one instance.

`Surface` holds what a service is made of: the registry lookup, the store, the operator's binding and a clock.
A store that keeps X_D in each pairing's own form (`use_forms`) is handed the registry's forms, so it writes
an instance's X_D with the form part of the installed pairing the instance runs under.
`Surface.session(claim, instance)` binds the claim (`surface:unbound` otherwise) and returns a `Session`.
Each surface operation that may change state builds, from the session: a fresh view of the store; the base's
step over that view, from the instance's installed pairing (`ConcreteTool.step` with its operations, guards,
deciders, judge and the surface's clock); and the base's `Request`, whose actor and role come from the bound
identity and from nothing the caller sends. A fresh step per operation keeps one caller's view out of
another's.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any

from byoo.step import Request, Step
from byoo_surface.layer.identity import Bindings, Bound, Claim
from byoo_surface.layer.refusals import NO_INSTANCE, NOT_INSTALLED, stop
from byoo_surface.layer.registry import Entry, Registry
from byoo_surface.layer.store import Store, View

ENTRY = "entry"
MADE_UNDER = "made under"
CURRENT = "current"


def _now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


class Surface:
    """A service's parts: the registry, the store, the binding and the clock."""

    def __init__(
        self,
        registry: Registry,
        store: Store,
        bindings: Bindings,
        *,
        clock: Callable[[], datetime] | None = None,
    ):
        self.registry = registry
        self.store = store
        self.bindings = bindings
        self.clock = clock or _now
        use_forms = getattr(store, "use_forms", None)
        if callable(use_forms):
            use_forms(registry.form_of)

    def now(self) -> str:
        """The time recorded, as the step records it."""
        return self.clock().astimezone(UTC).replace(microsecond=0).isoformat()

    def session(self, claim: Claim | None, instance: str) -> Session:
        """A session of `claim` on `instance`; `surface:unbound` when the claim is not bound there."""
        return Session(self, self.bindings.bind(claim, instance))


class Session:
    """One bound identity on one instance."""

    def __init__(self, surface: Surface, bound: Bound):
        self.surface = surface
        self.bound = bound

    @property
    def instance(self) -> str:
        return self.bound.instance

    def settings(self) -> Mapping[str, Any]:
        """The instance's settings; `surface:unknown-instance` when it was never started."""
        got = self.surface.store.settings(self.instance)
        if got is None:
            raise stop(
                NO_INSTANCE,
                f"instance `{self.instance}` was never started",
                f"instance `{self.instance}`",
                "an instance started from an installed pairing",
            )
        return got

    def entry(self) -> Entry:
        """The installed pairing the instance runs under, when it is still offered."""
        name = self.settings()[ENTRY]
        entry = self.surface.registry.lookup(name)
        if not entry.accepted:
            raise stop(
                NOT_INSTALLED,
                f"instance `{self.instance}` runs under `{name}`, which is no longer offered",
                f"instance `{self.instance}`",
                "the installed pairing the instance was started from",
            )
        return entry

    def view(self) -> View:
        return self.surface.store.open(self.instance)

    def step(self, view: View, entry: Entry) -> Step:
        """The base's step over `view`, from the installed pairing of `entry`."""
        inst = entry.installed
        assert entry.tool is not None
        return entry.tool.step(
            view,
            inst.operations,
            guards=inst.guards,
            enforce_deciders=inst.enforce_deciders,
            judge=inst.judge,
            clock=self.surface.clock,
        )

    def request(
        self, action: str, attachments: Mapping[str, Any], params: Mapping[str, Any]
    ) -> Request:
        """The base's request for `action`, as the bound identity in its bound role."""
        return Request(action, self.bound.actor, self.bound.role, dict(attachments), dict(params))
