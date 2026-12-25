"""One request to the hosted MCP entry, made from a child process that serves it; not a test module.

`post(tool, arguments_json)` is what the parent calls: it starts this file as a child, which serves the real
hosted app (`mcp.server.hosted_app`: the HTTP transport, the body limit, the dispatcher, a started instance in
memory) on a free port, posts one `tools/call` with the given JSON as its arguments, and prints what it saw:
the HTTP status, the seconds the request took, the memory the process grew by, and the start of the reply. The
child stops itself above a gigabyte; a hung request is stopped by the parent's timeout.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
KILLED = 97


def post(tool: str, arguments: str, timeout: float = 120.0) -> dict[str, Any]:
    """The child's account of one request (`arguments` is the JSON text of the call's arguments)."""
    done = subprocess.run(
        [sys.executable, str(Path(__file__)), tool],
        input=arguments,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    if done.returncode == KILLED:
        return {"killed": True}
    assert done.returncode == 0, done.stderr[-600:]
    return json.loads(done.stdout.splitlines()[-1])


def _megabytes() -> float:
    from own_peak import own_peak_bytes  # tests/support is on the path of the child (see below)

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


def _watch() -> None:
    from budgets import CHILD_CEILING  # tests/support is on the path of the child (below)

    while _megabytes() * 1e6 < CHILD_CEILING:
        time.sleep(0.05)
    os._exit(KILLED)


if __name__ == "__main__":
    for folder in (HERE, HERE.parent / "shown", HERE.parent / "step", HERE.parent / "support"):
        sys.path.insert(0, str(folder))
    threading.Thread(target=_watch, daemon=True).start()
    print(json.dumps(_serve_and_post(sys.argv[1], sys.stdin.read())))
