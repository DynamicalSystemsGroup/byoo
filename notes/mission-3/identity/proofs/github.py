"""A GitHub authority adapter, over a transport the custodian supplies (``cases.md``, 4.1).

GitHub signs a person in with OAuth, and the app reads who the person is with the access token over REST (S-3):
``GET /user`` gives the durable numeric ``id``, the subject, and the ``login``, a claim, since a login given up can
be taken by another (S-1, S-2); ``GET /user/memberships/orgs`` gives each organisation membership with its state
and role, a claim only when active (S-4); ``GET /user/teams`` gives each team's organisation and slug (S-5).

The transport is ``transport(path, token) -> (status, headers, body)``, with header names in lower case, and
raises ``OSError`` when GitHub cannot be reached. No transport is shipped here: the proofs bind a stub, and no
network call is made (WP38 R-8). List answers are read as one page; a real adapter follows the ``link`` header.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from file_authority import NOT_VERIFIED, UNDETERMINED, VERIFIED

ISSUER = "https://github.com"
"""The issuer the adapter declares for GitHub's subjects (C-B4.3)."""

Transport = Callable[[str, str], tuple[int, Mapping[str, str], object]]


class Ended(Exception):
    """A REST answer that ends verification, with the reply it gives."""

    def __init__(self, reply: str) -> None:
        super().__init__(reply)
        self.reply = reply


def rate_limited(status: int, headers: Mapping[str, str], body: object = None) -> bool:
    """Whether an answer is a rate limit, per GitHub's rate-limit page (S-6).

    A primary limit is a 403 or 429 with ``x-ratelimit-remaining`` at ``0``; a secondary limit is a 403 or 429
    whose error message says a secondary rate limit was exceeded, with ``retry-after`` only where GitHub gives it.
    A 429 is always a limit; a 403 with neither header and no rate-limit message is a refusal.
    """
    message = str(body.get("message", "")).lower() if isinstance(body, Mapping) else ""
    limit = headers.get("x-ratelimit-remaining") == "0" or "retry-after" in headers
    return status == 429 or (status == 403 and (limit or "rate limit" in message))


class GitHubAuthority:
    """The authority binding for GitHub: each call reads GitHub anew, and nothing is kept (C-B4.4)."""

    def __init__(self, transport: Transport, issuer: str = ISSUER) -> None:
        self.transport, self.issuer = transport, issuer

    def _get(self, path: str, token: str) -> object:
        try:
            status, headers, body = self.transport(path, token)
        except OSError:
            raise Ended(UNDETERMINED) from None
        if status == 200:
            return body
        if rate_limited(status, headers, body) or status not in (401, 403):
            raise Ended(UNDETERMINED)  # a busy or failing authority is no refusal (C-B4.2)
        raise Ended(NOT_VERIFIED)

    def verify(self, token: str) -> tuple[str, Mapping | None]:
        """One of the three replies (C-B4.1); verified with the numeric id as subject and the claims named by kind."""
        try:
            user = self._get("/user", token)
            orgs = self._get("/user/memberships/orgs", token)
            teams = self._get("/user/teams", token)
        except Ended as end:
            return end.reply, None
        active = [m for m in orgs if m["state"] == "active"]  # type: ignore[union-attr]
        claims = [f"login:{user['login']}"]  # type: ignore[index]
        for m in active:
            claims.append(f"org:{m['organization']['login']}")
            claims += [f"org:{m['organization']['login']}:admin"] if m["role"] == "admin" else []
        claims += [f"team:{t['organization']['login']}/{t['slug']}" for t in teams]  # type: ignore[union-attr]
        return VERIFIED, {"iss": self.issuer, "sub": str(user["id"]), "claims": claims}  # type: ignore[index]
