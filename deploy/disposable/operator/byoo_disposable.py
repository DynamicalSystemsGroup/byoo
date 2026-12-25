"""The operator's references for the disposable environment: its installed pairing and its test token hook.

`deploy/compose.yaml` starts the service from this folder (its working directory, so the module imports by
name), configured by environment alone, as the hosted form is:

    BYOO_SURFACE_INSTALLED=byoo_disposable:CRATES
    BYOO_SURFACE_TOKEN_HOOK=byoo_disposable:hook
    BYOO_SURFACE_BINDINGS=/opt/byoo-surface/operator/bindings.json
    BYOO_SURFACE_TEST_IDENTITIES=1

The entry point's own operator (`byoo_surface.mcp.operator`) builds the surface from those settings: the
registry of the installed pairings, the git store under the store root on the persistent volume, and the
binding file beside this module (the tests' three identities, two persons and one agent, each bound as a test
identity). This module supplies only what is code:

- `CRATES`: the synthetic pairing of the surface's tests (their kits, mounted read-only at `KITS`).
- `hook(presented)`: the test token hook. It accepts only the throwaway bearer values `up.sh` writes for one
  run (`VALUES`, in the runtime folder that git ignores), names the subject each was made for, stamps the
  audience `up.sh` wrote beside them, and marks every claim as a test identity, so every act lands under a
  `synthetic:` actor. The entry point accepts a marked claim only with `BYOO_SURFACE_TEST_IDENTITIES=1`, which
  it takes only on a resource whose host is reserved for tests. No provider, no account, nothing fetched.

Not for a hosted service: there the built-in verifier checks the identity provider's signed tokens (no token
hook is named), and the installed pairings and the binding are the operator's (docs/surface/readiness.md).
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path
from typing import Any

KITS = Path("/opt/byoo-surface/kits")
VALUES = Path("/run/byoo-surface/bearers.json")


def _kits(kits: Path) -> None:
    if str(kits) not in sys.path:
        sys.path.insert(0, str(kits))


_kits(KITS)

# The tests' kits are importable only once their mount is on the path, so this import follows `_kits`.
from surface_kit import CRATES

__all__ = ["CRATES", "hook", "hook_from"]


def hook_from(values: Path, kits: Path = KITS) -> Any:
    """The test token hook over the bearer values in `values`, read at each call."""
    _kits(kits)
    from byoo_surface.mcp.identity import Verified
    from surface_kit import ANA, BO, BOT

    claims = {c.subject: dataclasses.replace(c, marked=True) for c in (ANA, BO, BOT)}

    def hook(presented: str) -> Any:
        held = json.loads(values.read_text())
        claim = claims.get(held["bearers"].get(presented, ""))
        return None if claim is None else Verified(claim, held["audience"])

    return hook


def hook(presented: str) -> Any:
    """The service's token hook: the bearer values of this run."""
    return hook_from(VALUES)(presented)
