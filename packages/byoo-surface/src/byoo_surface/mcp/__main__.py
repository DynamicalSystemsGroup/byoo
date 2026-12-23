"""Start an MCP service over one instance of a surface, from the operator's references.

    python -m byoo_surface.mcp --surface MODULE:ATTRIBUTE --instance NAME [--entry NAME] [--actor NAME]
    python -m byoo_surface.mcp --surface MODULE:ATTRIBUTE --instance NAME --http --resource URL
        --issuer URL --token-hook MODULE:ATTRIBUTE [--host HOST] [--port PORT]

`--surface` names the operator's surface (a `Surface`, or a callable that returns one: its registry, store and
binding). Over stdio (the default, local form) the actor is `--actor`, then the environment variable
`BYOO_SURFACE_ACTOR`. With `--http` (the hosted form) each call's identity comes from its bearer token, which
the operator's `--token-hook` verifies; `--resource` is the service's own URL (the audience a token must name)
and `--issuer` the identity provider published in the resource metadata. In both forms the store's read limits
come from the variables `BYOO_SURFACE_FILE_BYTES` and `BYOO_SURFACE_EXPANDED_VALUES` when set (`store_limits`).
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys
from collections.abc import Mapping
from typing import Any

from byoo_surface import forms
from byoo_surface.layer.refusals import Stop
from byoo_surface.layer.session import Surface
from byoo_surface.layer.store import apply_limits, limits_from
from byoo_surface.mcp import sdk, server
from byoo_surface.mcp.identity import local_actor


def _named(reference: str) -> Any:
    module, _, attribute = reference.partition(":")
    if not module or not attribute:
        raise SystemExit(
            f"a reference is MODULE:ATTRIBUTE, not {forms.shown(reference, forms.NAME_SHOWN)}"
        )
    return getattr(importlib.import_module(module), attribute)


def _surface(reference: str) -> Surface:
    got = _named(reference)
    return got if isinstance(got, Surface) else got()


def store_limits(surface: Surface, environ: Mapping[str, str]) -> None:
    """Give the surface's store the read limits the environment sets; an invalid variable, or one set for a
    store that takes no limits, stops the entry point with one line naming the variable."""
    try:
        apply_limits(surface.store, limits_from(environ), "the surface's store")
    except Stop as stopped:
        raise SystemExit(
            f"{forms.bounded(stopped.error.found)} ({forms.bounded(stopped.error.where)})"
        ) from None


def parser() -> argparse.ArgumentParser:
    """The entry point's options; the host defaults to the local machine only."""
    p = argparse.ArgumentParser(prog="python -m byoo_surface.mcp")
    p.add_argument("--surface", required=True)
    p.add_argument("--instance", required=True)
    p.add_argument("--entry")
    p.add_argument("--actor")
    p.add_argument("--http", action="store_true")
    p.add_argument("--resource")
    p.add_argument("--issuer")
    p.add_argument("--token-hook")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    return p


def main(argv: list[str] | None = None) -> int:
    p = parser()
    a = p.parse_args(argv)
    surface = _surface(a.surface)
    store_limits(surface, os.environ)
    if not a.http:
        actor = local_actor(a.actor, os.environ)
        sdk.run_stdio(server.local(surface, a.instance, a.entry, actor).server())
        return 0
    if not (a.resource and a.issuer and a.token_hook):
        p.error("--http needs --resource, --issuer and --token-hook")
    service = server.Service(surface, a.instance, a.entry)
    app = server.hosted_app(service, _named(a.token_hook), a.resource, a.issuer)
    sdk.run_http(app, a.host, a.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
