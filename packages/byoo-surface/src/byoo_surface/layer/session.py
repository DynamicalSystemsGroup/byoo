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

**After a write.** A service registers observers on the surface (`Surface.observe`, an `AfterWrite`). Every
write of the layer is made through a view the session opened, so when the outermost public operation of a
session returns, the session calls each observer once per version written (`Session.settle`) and the
operation's result carries what they report (`not_current`). The store is never wrapped for this.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import threading
from collections.abc import Callable, Iterator, Mapping
from datetime import UTC, datetime
from typing import Any

from byoo.process import RoleKind
from byoo.process.permission import Permissions, Permitted
from byoo.step import Request, Step
from byoo_surface import forms
from byoo_surface.layer.identity import Bindings, Bound, Claim
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    NO_INSTANCE,
    NOT_INSTALLED,
    Answered,
    NotCurrent,
    stop,
)
from byoo_surface.layer.registry import Entry, Registry
from byoo_surface.layer.store import Store, View

AfterWrite = Callable[["Session", str], NotCurrent | None]
"""An after-write observer: called as `observer(session, version)` after every successful write, once per
version written, with the session the write was made in and the version it made. It answers None when the
product it keeps is current, or a `NotCurrent`; if it raises, the write is reported as not current with what
it raised. It never undoes the write.

An observer that writes is not refused, with two limits. A write it makes through the session it is handed
is reported at that session's next operation, not in the result being settled. A write through a new
session is settled there and calls the observers again; that recursion stops at `OBSERVER_DEPTH` nested
calls, where the version is reported not current as `OBSERVER_RECURSION` and no observer is called."""

OBSERVER_DEPTH = 4
"""How many after-write calls may nest (observers writing through new sessions) before the hook stops."""

OBSERVER_RECURSION = "observer-recursion"
"""The observer named in the `NotCurrent` reported when the hook stops at `OBSERVER_DEPTH`."""

ENTRY = "entry"
MADE_UNDER = "made under"
CURRENT = "current"


def _now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


class MissingParameter(KeyError):
    """A member of a request's `params` that an operation of the pairing read and the request did not hold:
    the client's omission, answered by `operations.call` as a bad-arguments refusal, not as the pairing's
    code raising."""


class _Params(dict):
    """The `params` an operation of the pairing is handed: the request's, with a member read and not held
    raising `MissingParameter` (a `KeyError`, so an operation that catches the one catches this)."""

    def __missing__(self, key: Any) -> Any:
        raise MissingParameter(key)


def _watching(operation: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(operation)
    def run(copy: Any, params: Mapping[str, Any]) -> Any:
        return operation(copy, _Params(params))

    return run


TERM_FORMS = (
    'an RDF term as one of {"@value": text}, {"@value": text, "@language": tag}, '
    '{"@value": text, "@type": IRI} or {"@id": IRI}'
)
"""What a request's value must be where it is refused for its kind or its terms."""


def refuse_kinds(given: Mapping[str, Any], what: str, where: str) -> None:
    """Refuse a value that holds a list, tuple, dict or mapping that is a subclass of one, by its kind: only the
    exact containers are read, and no method of a subclass runs."""
    problem = forms.terms_problem(given, kinds_only=True)
    if problem is not None:
        raise stop(
            BAD_ARGUMENTS, f"{what} {forms.bounded(problem)}", forms.bounded(where), TERM_FORMS
        )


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
        self.observers: list[AfterWrite] = []
        # The exporter attached (`Exporter.attach`), for `export` and `product`; None when no folder is set.
        self.products: Any = None
        self._calling = threading.local()
        use_forms = getattr(store, "use_forms", None)
        if callable(use_forms):
            use_forms(registry.form_of, [e.name for e in registry.entries()])

    def observe(self, observer: AfterWrite) -> AfterWrite:
        """Register `observer` to be called after every successful write (see `AfterWrite`)."""
        self.observers.append(observer)
        return observer

    def after_write(self, session: Session, version: str) -> tuple[NotCurrent, ...]:
        """Call every observer for `version`; what they report, in order of registration. Nested deeper than
        `OBSERVER_DEPTH` (observers writing through new sessions), no observer is called and the version is
        reported not current as `OBSERVER_RECURSION`."""
        depth = getattr(self._calling, "depth", 0)
        if depth >= OBSERVER_DEPTH:
            why = (
                f"observer recursion: after-write calls nested {depth} deep; no observer was called"
            )
            return (NotCurrent(version, OBSERVER_RECURSION, why, {"depth": depth}),)
        self._calling.depth = depth + 1
        try:
            out = []
            for observer in self.observers:
                name = getattr(observer, "__qualname__", None) or type(observer).__name__
                try:
                    got = observer(session, version)
                except Exception as exc:  # noqa: BLE001 (an observer's failure is reported, never raised)
                    got = NotCurrent(
                        version,
                        name,
                        f"{type(exc).__name__}: {forms.bounded(str(exc))}",
                        type(exc).__name__,
                    )
                if got is not None:
                    out.append(got)
            return tuple(out)
        finally:
            self._calling.depth = depth

    def now(self) -> str:
        """The time recorded, as the step records it."""
        return self.clock().astimezone(UTC).replace(microsecond=0).isoformat()

    def session(self, claim: Claim | None, instance: str) -> Session:
        """A session of `claim` on `instance`; `surface:unbound` when the claim is not bound there."""
        bound = self.bindings.bind(claim, instance)
        return Session(
            self, self.place(bound, self._started(instance)) if bound.by_default else bound
        )

    def _started(self, instance: str) -> str | None:
        """The installed pairing `instance` runs under; None when it was never started (or is not named)."""
        got = self.store.settings(instance) if instance else None
        return None if got is None else got.get(ENTRY)

    def place(self, bound: Bound, entry: str | None) -> Bound:
        """`bound` with the roles of the pairing `entry`, when it is the local default binding (any other is
        returned as it is): the person roles of the pairing's process in declaration order, the first the
        role. With no `entry` named, the one accepted installed pairing, if there is just one; else no role
        until `start` names it."""
        if not bound.by_default:
            return bound
        found = [e for e in self.registry.entries() if e.accepted]
        chosen = (
            next((e for e in found if e.name == entry), None)
            if entry
            else (found[0] if len(found) == 1 else None)
        )
        roles = (
            tuple(
                r.name for r in chosen.installed.pairing.process.roles if r.kind is RoleKind.PERSON
            )
            if chosen is not None
            else ()
        )
        return dataclasses.replace(bound, role=roles[0] if roles else "", roles=roles)


class Session:
    """One bound identity on one instance."""

    def __init__(self, surface: Surface, bound: Bound):
        self.surface = surface
        self.bound = bound
        self._local = threading.local()

    def _opened(self) -> list[View]:
        if not hasattr(self._local, "opened"):
            self._local.opened, self._local.depth = [], 0
        return self._local.opened

    @contextlib.contextmanager
    def answering(self) -> Iterator[bool]:
        """Inside one public operation of this session; yields whether it is the outermost one."""
        self._opened()
        self._local.depth += 1
        try:
            yield self._local.depth == 1
        finally:
            self._local.depth -= 1

    def settle(self, result: Any) -> Any:
        """Report each version written under the views this session opened to the surface's observers,
        once, and put their reports into `result`."""
        opened = self._opened()
        written = [v.written for v in opened if getattr(v, "written", None)]
        opened.clear()
        reports: list[NotCurrent] = []
        for version in dict.fromkeys(written):
            reports.extend(self.surface.after_write(self, version))
        if not reports:
            return result
        if dataclasses.is_dataclass(result) and any(
            f.name == "not_current" for f in dataclasses.fields(result)
        ):
            return dataclasses.replace(result, not_current=(*result.not_current, *reports))
        return Answered(result, tuple(reports))

    @property
    def instance(self) -> str:
        return self.bound.instance

    def settings(self) -> Mapping[str, Any]:
        """The instance's settings; `surface:unknown-instance` when it was never started."""
        got = self.surface.store.settings(self.instance)
        if got is None:
            raise stop(
                NO_INSTANCE,
                f"instance {forms.shown(self.instance, forms.NAME_SHOWN)} was never started",
                f"instance {forms.shown(self.instance, forms.NAME_SHOWN)}",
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
                f"instance {forms.shown(self.instance, forms.NAME_SHOWN)} runs under {forms.shown(name, forms.NAME_SHOWN)}, which is no longer offered",
                f"instance {forms.shown(self.instance, forms.NAME_SHOWN)}",
                "the installed pairing the instance was started from",
            )
        return entry

    def view(self) -> View:
        """A fresh view of the store (the store's own, never wrapped), noted so that a write made through
        it is reported to the observers when the operation returns."""
        view = self.surface.store.open(self.instance)
        self._opened().append(view)
        return view

    def step(self, view: View, entry: Entry) -> Step:
        """The base's step over `view`, from the installed pairing of `entry`."""
        inst = entry.installed
        assert entry.tool is not None
        return entry.tool.step(
            view,
            {name: _watching(op) for name, op in inst.operations.items()},
            guards=inst.guards,
            enforce_deciders=inst.enforce_deciders,
            judge=inst.judge,
            clock=self.surface.clock,
        )

    def request(
        self, action: str, attachments: Mapping[str, Any], params: Mapping[str, Any]
    ) -> Request:
        """The base's request for `action`, as the bound identity in its bound role. A request whose attachments
        or parameters share parts so that their copy would hold too many values is refused."""
        return self._request(action, attachments, params, {})

    def _request(
        self,
        action: str,
        attachments: Mapping[str, Any],
        params: Mapping[str, Any],
        sound: Mapping[str, Any],
    ) -> Request:
        """The request as `request` makes it, but a part that is the very object `sound` holds under its name
        (`attachment`, `parameter`) is not walked again. Only the layer's action (`operations.act`) calls it,
        with the parts it has itself just walked and found to share no part and to hold no kind refused; every
        other caller goes through `request`, which walks every part."""
        for given, what in ((attachments, "attachment"), (params, "parameter")):
            if what in sound and sound[what] is given:
                continue
            problem = forms.sharing_problem(given)
            if problem is not None:
                raise stop(
                    BAD_ARGUMENTS,
                    f"{what} {problem}",
                    f"action {forms.shown(action, forms.NAME_SHOWN)}",
                    "a value that holds no part in so many places",
                )
            refuse_kinds(given, what, f"action {forms.shown(action, forms.NAME_SHOWN)}")
        return Request(
            action, self.bound.actor, self.role_for(action), dict(attachments), dict(params)
        )

    def role_for(self, action: str) -> str:
        """The role `action` is made in: the bound one; for the local default binding, the first of the
        pairing's person roles that its permissions let take the action (the base decides the rest)."""
        roles = self.bound.roles
        if len(roles) < 2:
            return self.bound.role
        permissions = Permissions(self.entry().installed.pairing.process)
        return next(
            (r for r in roles if isinstance(permissions.check(r, action), Permitted)), roles[0]
        )
