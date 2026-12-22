"""The operator's references for the disposable environment: its surface and its test token hook.

`deploy/compose.yaml` starts the service from this folder (its working directory, so the module imports by
name) as

    python -m byoo_surface.mcp --surface byoo_disposable:surface --token-hook byoo_disposable:hook ...

- `surface()`: the synthetic pairing of the surface's tests (their kits, mounted read-only at `KITS`),
  installed; the instance kept by the git store on the persistent volume (`STORE`); the tests' three
  identities (two persons and one agent) bound on `INSTANCE` in their roles, each as a test identity.
- `hook(presented)`: the test token hook. It accepts only the throwaway bearer values `up.sh` writes for one run
  (`VALUES`, in the runtime folder that git ignores), names the subject each was made for, stamps the
  audience `up.sh` wrote beside them, and marks every claim as a test identity, so every act lands under a
  `synthetic:` actor. No provider, no account, nothing fetched.

Not for a hosted service: there the hook verifies the identity provider's signed tokens (issuer, audience,
expiry, client), and the binding is the operator's (docs/surface/readiness.md).
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path
from typing import Any

STORE = Path("/var/lib/byoo-surface/store")
KITS = Path("/opt/byoo-surface/kits")
VALUES = Path("/run/byoo-surface/bearers.json")
INSTANCE = "crates-1"


def _kits(kits: Path) -> None:
    if str(kits) not in sys.path:
        sys.path.insert(0, str(kits))


def surface(root: Path = STORE, kits: Path = KITS) -> Any:
    """The disposable surface: the synthetic pairing, the git store under `root`, test identities bound."""
    _kits(kits)
    from byoo_surface.layer.identity import Bindings
    from byoo_surface.layer.registry import Registry
    from byoo_surface.layer.session import Surface
    from byoo_surface.stores.git import GitStore
    from surface_kit import CRATES, bindings_for

    marked = [dataclasses.replace(b, test=True) for b in bindings_for("crates", INSTANCE)]
    return Surface(Registry([CRATES]), GitStore(root), Bindings(marked))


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
