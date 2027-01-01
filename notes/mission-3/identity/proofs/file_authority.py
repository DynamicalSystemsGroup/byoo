"""The file authority, as PD-7 gives it, and the custodian's identify slot over any authority.

PD-7 (``notes/mission-2/physical/decisions/PD-7-role-policy-authority.md``) and ``spec/physical/component_map.py``
(``s-authority-state``) describe the stand-in: a read-only file of verified claim sets keyed by the credential's
digest, never the credential; an unknown credential is not verified; a missing or unreadable file is the
authority unreachable; the actor is ``<iss>#<sub>``. ``spec/`` describes it but builds no code for it (its unit
test, UT-15, is planned), so it is written here to that description. It is an assertion, not an authentication.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Protocol

from functional import base as ex

VERIFIED, NOT_VERIFIED, UNDETERMINED = "verified", "not verified", "cannot be determined"
"""The authority's three replies (C-B4.1)."""
REFUSAL = {NOT_VERIFIED: "credential not verified", UNDETERMINED: "authority unreachable"}
"""The refusal type each reply that ends the call gives (C-B4.2)."""


class Authority(Protocol):
    """An authority binding: ``verify(credential)`` gives one of the three replies, with a claim set when verified."""

    def verify(self, credential: str) -> tuple[str, Mapping | None]: ...


def digest(credential: str) -> str:
    """The SHA-256 digest of a credential, in hex: the file's key."""
    return hashlib.sha256(credential.encode()).hexdigest()


def write_claim_sets(path: Path, identities: Mapping[str, Mapping]) -> Path:
    """Write the file: each claim set (``iss``, ``sub``, ``claims``) under its credential's digest.

    Parameters
    ----------
    path
        The file to write; it is replaced whole.
    identities
        Claim sets by credential. The credentials themselves are not written.

    Returns
    -------
    Path
        ``path``.
    """
    table = {digest(c): dict(v) for c, v in identities.items()}
    path.write_text(json.dumps(table, sort_keys=True), encoding="utf-8")
    return path


class FileAuthority:
    """The stand-in: the file is read on every call and never written, so nothing is kept between calls (C-B4.4)."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    def verify(self, credential: str) -> tuple[str, Mapping | None]:
        """``("verified", claim set)``, ``("not verified", None)`` or ``("cannot be determined", None)``."""
        try:
            table = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return UNDETERMINED, None
        found = table.get(digest(credential))
        return (VERIFIED, found) if found else (NOT_VERIFIED, None)


def identify(authority: Authority) -> Callable[[Mapping], dict]:
    """The custodian's identify slot over ``authority``: the actor is issuer and subject together (C-B4.3).

    A reply of another shape, or a verified claim set lacking its issuer or subject or whose issuer holds ``#``
    (PD-7 splits the actor at the first), is a code failure of the binding (C-B4.1), raised as ``TypeError``.
    The credential is not kept: only the actor leaves the slot.
    """

    def fill(i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        reply, found = authority.verify(i["credential"])
        if reply == VERIFIED and isinstance(found, Mapping):
            iss, sub = str(found.get("iss") or ""), found.get("sub")
            if not iss or not sub or "#" in iss:
                lack = "no subject" if not sub else "no issuer" if not iss else "'#' in its issuer"
                raise TypeError(f"a verified claim set with {lack} is another shape (C-B4.1, PD-7)")
            who = ex.Who(f"{iss}#{sub}", tuple(found.get("claims", ())))
            return {"actor": who, "verdict": ex.ALLOWED}
        if reply not in REFUSAL:
            raise TypeError(f"an authority's reply is one of three (C-B4.1), not {reply!r}")
        return {"actor": None, "verdict": ex.refused([(REFUSAL[reply], "credential")])}

    return fill
