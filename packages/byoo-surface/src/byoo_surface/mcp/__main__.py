"""Start an MCP service over one instance of a surface, from its settings (design 12.1)."""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence

from byoo_surface.mcp import sdk
from byoo_surface.mcp.settings import SettingsError, parser, settings

__all__ = ["main", "parser", "sdk"]

PROGRAM = "byoo_surface.mcp"

REFUSED = 2


async def _nothing(scope, receive, send) -> None:
    """An application that answers no request."""
    if scope["type"] == "http":
        await send({"type": "http.response.start", "status": 404, "headers": []})
        await send({"type": "http.response.body", "body": b"{}"})


def main(
    argv: Sequence[str] | None = None,
    environ: Mapping[str, str] | None = None,
    *,
    preflight: bool = False,
) -> int:
    """The settings, checked; then an application that answers nothing is served."""
    try:
        s = settings(argv, environ)
    except SettingsError as exc:
        print(f"{PROGRAM}: {exc}", file=sys.stderr)
        return REFUSED
    if s.http:
        sdk.run_http(_nothing, s.host, s.port)  # type: ignore[arg-type]
    return 0


if __name__ == "__main__":
    sys.exit(main(preflight=True))
