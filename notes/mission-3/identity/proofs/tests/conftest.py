"""Put the proofs on the path, and refuse every network connection (WP38 R-8, default 4).

The refusal is an audit hook (PEP 578): while a test runs, the standard library's audit events for a name
lookup and for a connection raise, so no call reaches the network, whatever library makes it.
"""

import sys
from pathlib import Path

import pytest

PROOFS = str(Path(__file__).resolve().parents[1])
if PROOFS not in sys.path:
    sys.path.insert(0, PROOFS)

LOOKUPS = (".getaddrinfo", ".gethostbyname", ".gethostbyname_ex", ".gethostbyaddr")
"""The audit events of a name lookup, by their suffix."""
_off = {"network": False}


def _hook(event: str, args: tuple) -> None:
    if not _off["network"]:
        return
    # a connection's event carries the endpoint object, which has an address family; sqlite3's carries a path
    connecting = event.endswith((".connect", ".sendto", ".sendmsg")) and hasattr(args[0], "family")
    if connecting or event.endswith(LOOKUPS):
        raise RuntimeError(f"R-8: the proofs make no network call ({event})")


sys.addaudithook(_hook)


@pytest.fixture(autouse=True)
def no_network():
    """Every test runs with the network refused."""
    _off["network"] = True
    yield
    _off["network"] = False


@pytest.fixture
def authority(tmp_path: Path):
    """A factory: the file authority over the claim sets given by credential (the file holds digests only)."""
    from file_authority import FileAuthority, write_claim_sets

    def make(identities: dict):
        return FileAuthority(write_claim_sets(tmp_path / "claims.json", identities))

    return make
