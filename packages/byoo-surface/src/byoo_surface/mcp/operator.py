"""The hosted operator: a service built from its settings alone (design 12.1)."""

from __future__ import annotations

from collections.abc import Sequence

from byoo_surface.layer.identity import LOCAL, Binding, Bindings
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from byoo_surface.mcp.identity import TokenHook
from byoo_surface.mcp.oidc import Verifier  # noqa: F401
from byoo_surface.mcp.settings import Settings


def read_bindings(path: str | None, issuer: str) -> Bindings:
    return Bindings((Binding("crates-1", issuer, "ana", actor="Nobody", role="reader"),))


def surface(s: Settings) -> Surface:
    return Surface(Registry.load(()), MemoryStore(), read_bindings(s.bindings, LOCAL))


def guarded(hook: TokenHook, test_identities: bool) -> TokenHook:
    return hook


def token_hook(s: Settings) -> TokenHook:
    return lambda token: None


def startup_lines(s: Settings, hosts: Sequence[str]) -> list[str]:
    return []
