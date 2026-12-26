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
- `hook(presented)`: the test token hook. It accepts only the throwaway bearer values `up.sh` made for one
  run, of which `VALUES` (in the runtime folder that git ignores) holds only each value's sha256, compared in
  constant time over every digest; it names the subject each was made for, stamps the audience `up.sh` wrote
  beside them, and marks every claim as a test identity, so every act lands under a `synthetic:` actor. The
  entry point accepts a marked claim only with `BYOO_SURFACE_TEST_IDENTITIES=1`, which it takes only on a
  resource whose host is reserved for tests. No provider, no account, nothing fetched.
- The user-test runs' identities (`bindings-usertest.json`, each a test identity), named by the hook only for
  a bearer file `up.sh` wrote under the run harness's flag `BYOO_DISPOSABLE_USERTEST=1` (`"usertest": true`),
  each marked like the three, through its row's client. Without the flag the hook is the one shipped.
- One walker: a real person acting under their own identity for one walk (protocol section 3 forbids a
  `synthetic:` actor for a real participant). `walker.sh NAME ROLE INSTANCE` writes, in the same runtime
  folder, the person's row and the sha256 of a throwaway bearer (`walker.json`; the value itself is printed
  once and never written); `up.sh` then writes the run's binding file beside it (`bindings.json`: the form's
  committed rows, each a test identity, the user-test rows under the flag, and the person's one row, which is
  not) and lays `compose.walker.yaml` over the form, which points the service at it. The hook gives the
  walker's bearer an unmarked claim, so the acts land under the person's own actor; it never unmarks a test
  identity of either file, whatever the walker file names.
- `startup(environ)`, run when the service imports this module (to name its hook): it refuses to start when
  the binding file holds two or more rows that are not test identities, or holds one in a committed file
  (beside this module), naming them; with exactly one, it writes one line naming that actor, and none
  otherwise.

Not for a hosted service: there the built-in verifier checks the identity provider's signed tokens (no token
hook is named), and the installed pairings and the binding are the operator's (docs/surface/readiness.md).
"""

from __future__ import annotations

import dataclasses
import hashlib
import hmac
import json
import os
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any, TextIO

from byoo_surface.mcp.lines import one_line
from byoo_surface.mcp.settings import BINDINGS_VARIABLE, SettingsError

KITS = Path("/opt/byoo-surface/kits")
VALUES = Path("/run/byoo-surface/bearers.json")
HERE = Path(__file__).resolve().parent
USERTEST = HERE / "bindings-usertest.json"


def _kits(kits: Path) -> None:
    if str(kits) not in sys.path:
        sys.path.insert(0, str(kits))


_kits(KITS)

# The tests' kits are importable only once their mount is on the path, so this import follows `_kits`.
from surface_kit import CRATES

__all__ = ["CRATES", "hook", "hook_from", "startup"]


def hook_from(values: Path, kits: Path = KITS) -> Any:
    """The test token hook over the bearer digests in `values` and the walker file beside it, read at each
    call: a test identity's claim marked, the walker's not. The presented value's sha256 is compared with
    every digest held, in constant time, so a refusal does not show which digest failed."""
    _kits(kits)
    from byoo_surface.layer.identity import Claim
    from byoo_surface.mcp.identity import Verified
    from surface_kit import ANA, BO, BOT

    claims = {c.subject: dataclasses.replace(c, marked=True) for c in (ANA, BO, BOT)}
    runs = {**claims}  # the user-test runs' identities, each marked, through its row's first client
    for row in json.loads(USERTEST.read_text())["bindings"] if USERTEST.is_file() else ():
        if row.get("test") is True and row["subject"] not in runs:
            runs[row["subject"]] = Claim(ANA.issuer, row["subject"], row["clients"][0], marked=True)
    walker = values.with_name("walker.json")

    def hook(presented: str) -> Any:
        held = json.loads(values.read_text())
        named = runs if held.get("usertest") is True else claims
        given = hashlib.sha256(presented.encode()).hexdigest().encode()
        subject = ""
        for digest, who in held["bearers"].items():  # no early exit
            if hmac.compare_digest(given, str(digest).encode()):
                subject = who
        claim = named.get(subject)
        if walker.is_file():
            person = json.loads(walker.read_text())
            same = hmac.compare_digest(given, str(person.get("bearer_sha256", "")).encode())
            if claim is None and same and person["subject"] not in runs:
                claim = Claim(ANA.issuer, person["subject"], person["client"], marked=False)
        return None if claim is None else Verified(claim, held["audience"])

    return hook


def hook(presented: str) -> Any:
    """The service's token hook: the bearer digests of this run."""
    return hook_from(VALUES)(presented)


def _named(rows: list[dict]) -> str:
    return "; ".join(
        f"actor {r.get('actor')!r} (subject {r.get('subject')!r} on instance {r.get('instance')!r})"
        for r in rows
    )


def startup(
    environ: Mapping[str, str] = os.environ, out: TextIO = sys.stderr, committed: Path = HERE
) -> dict | None:
    """The form's check of the binding file `environ` names: its one row that is not a test identity (read as
    the service reads `test`), named in one line on `out`, or None. Two or more such rows, or one in a file
    under `committed`, refuse the start."""
    path = environ.get(BINDINGS_VARIABLE)
    if not path:
        return None
    try:
        rows = json.loads(Path(path).read_text())["bindings"]
        unmarked = [r for r in rows if not bool(r.get("test", False))]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None  # the service's own reading of the file refuses it, naming the variable
    if len(unmarked) > 1:
        raise SettingsError(
            one_line(
                "the disposable form takes at most one binding row that is not a test identity "
                f"(one real person), and {path} holds {len(unmarked)}: {_named(unmarked)}",
                600,
            )
        )
    if unmarked and Path(path).resolve().is_relative_to(committed.resolve()):
        raise SettingsError(
            one_line(
                f"a binding row that is not a test identity comes from the runtime folder (walker.sh), "
                f"never from a committed file such as {path}: {_named(unmarked)}",
                600,
            )
        )
    if not unmarked:
        return None
    print(
        one_line(
            f"byoo_disposable: one binding row is not a test identity: {_named(unmarked)}, a real "
            "person, whose acts are recorded under that actor; every other row is a test identity",
            400,
        ),
        file=out,
        flush=True,
    )
    return unmarked[0]


startup()
