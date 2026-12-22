"""The hosted token hook: an OpenID Connect provider's signed access tokens (design 8.1). Not yet built."""

from __future__ import annotations

import http.client
from collections.abc import Callable, Mapping
from typing import Any

from byoo_surface.mcp.identity import Verified

ALGORITHMS = ("RS256", "ES256")
LEEWAY = 30
MAX_TOKEN = 16 * 1024
KEY_SET_TTL = 600
KEY_GRACE = 900
REFETCH_GAP = 60
FETCH_DEADLINE = 5
MAX_DOCUMENT = 1024 * 1024
DISCOVERY = "/.well-known/openid-configuration"

Fetch = Callable[[str], Mapping[str, Any]]


def fetch_json(url: str, deadline: float = FETCH_DEADLINE) -> Mapping[str, Any]:
    raise ValueError("not built")


def url_host(url: str) -> str | None:
    return None


def loopback(host: str | None) -> bool:
    return False


def secure_url(url: str) -> bool:
    return False


def _keys_of(document: Mapping[str, Any]) -> dict[str, Any]:
    return {}


class KeySet:
    def __init__(
        self,
        issuer: str,
        jwks_url: str | None = None,
        *,
        fetch: Fetch = fetch_json,
        clock: Callable[[], float] = lambda: 0.0,
        grace: int = KEY_GRACE,
    ):
        self.issuer = issuer
        self.jwks_url = jwks_url
        self.grace = grace

    def key(self, kid: str) -> Any:
        return None

    def settle(self, timeout: float | None = None) -> None:
        return None


class Verifier:
    def __init__(
        self,
        issuer: str,
        audience: str,
        jwks_url: str | None = None,
        *,
        fetch: Fetch = fetch_json,
        clock: Callable[[], float] = lambda: 0.0,
        grace: int = KEY_GRACE,
    ):
        self.issuer = issuer
        self.audience = audience
        self.keys = KeySet(issuer, jwks_url, fetch=fetch, clock=clock, grace=grace)

    def __call__(self, token: str) -> Verified | None:
        return None


_ = http.client
