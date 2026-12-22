"""Remote mode: the command line as a client of a hosted service (F-14; design default U3-10).

A `Remote` answers two things, both as plain data: the operations the service offers (the catalogue, as
`describe` gives it, one mapping per operation with its name, description, parameters and returns), and the
encoded outcome of one operation called with its arguments (the layer's encoding: a result, the base's
refusal whole, or a surface error). The client signs in by the transport's own authorisation flow, so the
command line sends no actor and no role: the hosted service binds the identity.

`connect(url)` returns the client of the MCP adapter (`byoo_surface.mcp.sdk`), imported only when remote mode
is used, so the command line imports and runs locally without it. Tests inject their own `Remote`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any, Protocol


class Remote(Protocol):
    """A hosted service, as the command line uses it."""

    def operations(self) -> Sequence[Mapping[str, Any]]:
        """The operations the service offers, as data."""
        ...

    def call(self, name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        """The encoded outcome of the operation `name` called with `arguments`."""
        ...


Connect = Callable[[str], Remote]


def connect(url: str) -> Remote:
    """The MCP adapter's client of the service at `url`; ImportError when this build has none."""
    from byoo_surface.mcp import sdk

    return sdk.client(url)
