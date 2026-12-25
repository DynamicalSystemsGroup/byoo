"""The MCP adapter over the operations layer (R-5, R-6, F-12 to F-14; design 5.4).

A `Service` is one instance of a surface offered over MCP. Its two answers are the only handlers the SDK's
low-level server holds (`sdk.server`):

- `offered()` answers `tools/list`: the layer's catalogue for the instance's installed pairing, rendered as
  tools (`tools.tool`), computed from the declarations at each call. Nothing is listed by hand: an action
  renamed, added or removed in the pairing changes the tools with no change here, and an operation the
  catalogue gains is offered as soon as the catalogue offers it.
- `answer(name, arguments, bearer)` answers `tools/call`: the call goes to the layer's one dispatcher
  (`operations.call`) with the session's identity, and whatever the layer returns is rendered whole
  (`tools.result`). The identity comes from the session (the verified token, or the local actor), never from
  the arguments; binding it to a role, refusing an unbound or borrowed identity, and every refusal of the base
  are the layer's and the base's, passed through unchanged.

The instance's installed pairing is fixed while the service runs (an operator installs it): the one the instance was started
from, or, before it is started, the one the operator names.

`ready()` is the readiness probe of the hosted form (`sdk.READY_PATH`): it reads the instance's settings
from the store and writes nothing. It holds when the store answers (a surface error from the store, such as
an outside change, is still an answer) and, for an instance that was started when the service started, the
instance is still there; and, for a store kept under a root directory, the root is a directory the service
can read and write. A store that raises, a missing volume or a vanished instance is not ready. So is a store
that says it is busy (another process holds a ref lock of the instance's repository, still held when the
store's wait on it ends: the store is asked directly, `held_lock`, as well as for the settings) or that the service cannot read its own repository: neither is an answer for the
instance, and the log says which, naming the lock file. The service holds no lock of its own while it serves:
a lock its own landing holds is let go in a moment, so the store's wait ends before it is busy.
"""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from byoo_surface import forms
from byoo_surface.layer import catalogue, operations
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import BUSY, RAISED, Stop
from byoo_surface.layer.registry import Entry
from byoo_surface.layer.session import ENTRY, Surface
from byoo_surface.mcp import sdk, tools
from byoo_surface.mcp.identity import Bearer, TokenHook, claim_of, local_claim

Identity = Callable[[Bearer | None], Claim | None]
"""How a service finds the identity of a call from what the transport verified."""


logger = logging.getLogger("byoo_surface.mcp")

LOCK_LOOK = 0.025
"""Seconds between two looks at a lock the store says is held."""

NOT_READY = frozenset({BUSY, RAISED})
"""The surface errors of a store that mean it does not answer for the instance: a lock another process
holds past the wait, a repository the service cannot read. Every other error of the store is an answer."""


class Service:
    """One instance of `surface` offered over MCP."""

    def __init__(
        self,
        surface: Surface,
        instance: str,
        entry: str | None = None,
        *,
        identity: Identity = claim_of,
    ):
        settings = surface.store.settings(instance)
        if settings is not None:
            started = settings[ENTRY]
            if entry is not None and entry != started:
                raise ValueError(
                    f"instance {forms.shown(instance, forms.NAME_SHOWN)} runs under {forms.shown(started, forms.NAME_SHOWN)}, not {forms.shown(entry, forms.NAME_SHOWN)}"
                )
            entry = started
        if entry is None:
            raise ValueError(
                f"instance {forms.shown(instance, forms.NAME_SHOWN)} is not started: name its installed pairing"
            )
        self.surface = surface
        self.instance = instance
        self.entry = entry
        self.identity = identity
        self._started = settings is not None
        self._found()

    def _found(self) -> Entry:
        try:
            return self.surface.registry.accepted(self.entry)
        except Stop as stopped:
            raise ValueError(
                f"{stopped.error.kind}: {stopped.error.found}"
            ) from None  # shown by its producer

    def offered(self) -> list[dict[str, Any]]:
        """The tools: the catalogue of the instance's installed pairing, rendered."""
        installed = self._found().installed
        return tools.tools(catalogue.catalogue(installed.pairing, installed.params))

    def answer(self, name: str, arguments: dict[str, Any], bearer: Bearer | None) -> tools.Rendered:
        """One call, as the layer's dispatcher runs it under the session's identity."""
        claim = self.identity(bearer)
        return tools.result(operations.call(self.surface, claim, self.instance, name, arguments))

    @staticmethod
    def _answered(stopped: Stop) -> bool:
        """Whether a store's surface error is still an answer; one that is not is logged, naming the lock
        file or folder the store names (the log only: the probe's own answer says nothing)."""
        error = stopped.error
        if error.kind not in NOT_READY:
            return True
        detail = error.detail if isinstance(error.detail, dict) else {}
        named = detail.get("lock") or detail.get("folder")
        logger.warning(
            "the store does not answer the readiness probe (%s)%s: not ready",
            error.kind,
            "" if named is None else f": {named}",
        )
        return False

    def server(self):
        """The SDK's low-level server over this service."""
        return sdk.server(self.offered, self.answer)

    def ready(self) -> bool:
        """Whether the store answers for the instance, read only (see the module)."""
        store = self.surface.store
        root = getattr(store, "root", None)
        if isinstance(root, (str, Path)) and not (
            Path(root).is_dir() and os.access(root, os.R_OK | os.W_OK | os.X_OK)
        ):
            return False
        try:
            settings = store.settings(self.instance)
            held = self._held(store)
        except Stop as stopped:
            return self._answered(stopped)
        except Exception:
            logger.debug("the store did not answer the readiness probe", exc_info=True)
            return False
        if held is not None:
            logger.warning(
                "the store does not answer the readiness probe (%s): %s: not ready", BUSY, held
            )
            return False
        return settings is not None or not self._started

    def _held(self, store: Any) -> Any:
        """A ref lock the store says is held and still is after the store's own wait on one
        (`lock_wait`), or None: a lock the service's own landing holds is gone in a moment, one that is not
        is another process's (or a stale file: a lock has no owner, so the two are not told apart). A store
        that does not say (`held_lock`) has none. The first look is the store's scan; while the file it found is
        there each look is a stat of that file alone, and the scan is made again once it is gone."""
        look = getattr(store, "held_lock", None)
        if look is None:
            return None
        wait = getattr(store, "lock_wait", 0)
        deadline = time.monotonic() + (wait if isinstance(wait, int | float) else 0)
        lock = look(self.instance)
        while lock is not None and time.monotonic() < deadline:
            time.sleep(LOCK_LOOK)
            if not os.path.lexists(lock):
                lock = look(self.instance)
        return lock


def local(surface: Surface, instance: str, entry: str | None, actor: str | None) -> Service:
    """The local form: every call is the local actor's (none when no actor is named)."""
    claim = local_claim(actor)
    return Service(surface, instance, entry, identity=lambda _bearer: claim)


def hosted_app(
    service: Service,
    hook: TokenHook,
    resource: str,
    issuer: str,
    *,
    allowed_hosts: Sequence[str] | None = None,
    allowed_origins: Sequence[str] | None = None,
):
    """The hosted form of `service`: streamable HTTP, each call's identity from its verified token; only
    the allowed hosts and origins answered (unset, the resource URL's own); `service.ready` as readiness."""
    if service.identity is not claim_of:
        raise ValueError("a hosted service takes each call's identity from its verified token")
    return sdk.http_app(
        service.server(),
        hook,
        resource,
        issuer,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
        ready=service.ready,
    )
