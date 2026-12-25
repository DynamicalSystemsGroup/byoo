"""Where an MCP call's identity comes from, in each form (F-13, R-11; design section 8).

The adapter never decides who a caller is from what the call says: the arguments of a call carry no identity,
and an argument naming one is an undeclared argument the layer refuses. The identity is the session's:

- **Hosted.** The transport carries a bearer token. The operator supplies a token hook, a callable
  that turns a token into a `Verified` claim or `None` (for a real service, the verification against the
  operator's identity provider; in a disposable environment, a test verifier). The SDK's resource-server
  middleware calls it before a request reaches the server, and refuses a missing or unverified token, or one
  issued for another resource, with the transport's own 401. A verified claim reaches the layer, which binds it
  to a role or refuses it with `surface:unbound`.
- **Local.** Over stdio, the actor comes from a flag, then from the environment variable
  `BYOO_SURFACE_ACTOR`, and is claimed under the issuer `local`. With neither, the call carries no identity,
  and the layer refuses it. The local form is one user's: nothing stops a local user typing another's name.

`Bearer` is the token as the transport hands it over, in plain fields; `claim_of` turns it back into the
layer's `Claim`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from byoo_surface.layer.identity import LOCAL, Claim

ACTOR_VARIABLE = "BYOO_SURFACE_ACTOR"
"""The environment variable that names the local actor when no flag does."""

TOKEN_VARIABLE = "BYOO_SURFACE_TOKEN"
"""The environment variable holding the bearer token a remote client presents when none is given."""

MARKER_CLAIM = "byoo-surface/test-identity"
"""The token claim that marks a test identity (design 8.3): set by a test provider, never by a hosted one."""


@dataclass(frozen=True)
class Verified:
    """What a token hook found in a token: the claim, the resource the token was issued for (its audience)
    and when it expires (seconds since the epoch, or None)."""

    claim: Claim
    audience: str | None
    expires: int | None = None


TokenHook = Callable[[str], Verified | None]
"""The operator's hook: a bearer token in, a verified claim out (None when the token is not good)."""


@dataclass(frozen=True)
class Bearer:
    """A verified token as the transport hands it to the server: issuer, subject, client and the marker."""

    issuer: str
    subject: str
    client: str | None
    marked: bool


def claim_of(bearer: Bearer | None) -> Claim | None:
    """The layer's claim for a verified token (None when the request carried none)."""
    if bearer is None:
        return None
    return Claim(bearer.issuer, bearer.subject, bearer.client, bearer.marked)


def local_actor(flag: str | None, environ: Mapping[str, str]) -> str | None:
    """The local actor: the flag, then the environment; None when neither names one."""
    return flag or environ.get(ACTOR_VARIABLE) or None


def local_claim(actor: str | None) -> Claim | None:
    """The claim of a local actor, under the issuer `local` (None when there is no actor)."""
    return None if actor is None else Claim(LOCAL, actor)
