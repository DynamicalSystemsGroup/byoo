"""One request to the hosted MCP entry, made from a child process that serves it; not a test module.

`post(tool, arguments_json)` is what the parent calls: it starts a child (`run_child`, the JSON on its stdin) that
imports this module's `_serve_and_post`, which serves the real hosted app (`mcp.server.hosted_app`: the HTTP transport,
the body limit, the dispatcher, a started instance in memory) on a free port, posts one `tools/call` with the given JSON
as its arguments, and prints what it saw: the HTTP status, the seconds the request took, the memory the process grew by,
and the start of the reply. The child is stopped above the one ceiling (a gigabyte), and a hung request by its time
limit.
"""

from __future__ import annotations

import json
import time
from typing import Any

from child import run_child
from support import budgets

CHILD = """
import json, sys
from surface_hosted import _serve_and_post
print(json.dumps(_serve_and_post(sys.argv[1], sys.stdin.read())))
"""


def post(tool: str, arguments: str, timeout: float = 120.0) -> dict[str, Any]:
    """The child's account of one request (`arguments` is the JSON text of the call's arguments)."""
    done = run_child(
        CHILD, args=[tool], input=arguments, timeout=timeout, ceiling=budgets.CHILD_CEILING
    )
    if done.outcome == "over the ceiling":
        return {"killed": True}
    assert done.outcome == "ok", done.stderr[-600:]
    return done.data


def _megabytes() -> float:
    from own_peak import own_peak_bytes  # tests/support is on the child's path too

    return own_peak_bytes() / 1e6


def _serve_and_post(tool: str, arguments: str) -> dict[str, Any]:
    import httpx
    import surface_layer
    from byoo_surface.mcp import sdk
    from byoo_surface.mcp.identity import Verified
    from byoo_surface.mcp.server import Service, hosted_app
    from surface_kit import ANA, ISSUER

    s = surface_layer.started_crates()
    port = sdk.free_port()
    url = f"http://127.0.0.1:{port}{sdk.PATH}"
    app = hosted_app(
        Service(s, surface_layer.INSTANCE), lambda token: Verified(ANA, url), url, ISSUER
    )
    head = (
        '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":'
        + json.dumps(tool)
        + ',"arguments":'
    )
    body = arguments if not tool else head + arguments + "}}"  # no tool: the body is given whole
    headers = {
        "Authorization": "Bearer t",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    with sdk.background_http(app, port):
        before, start = _megabytes(), time.perf_counter()
        r = httpx.post(url, content=body.encode(), headers=headers, timeout=120)
        took = time.perf_counter() - start
    return {
        "status": r.status_code,
        "seconds": took,
        "grew_mb": _megabytes() - before,
        "reply_bytes": len(r.content),
        "reply": r.text[:1500],
        "body_bytes": len(body),
    }
