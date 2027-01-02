"""Fetch the pinned tag's ABCI message definitions into the per-user cache (WP33, R-2).

Each file comes from the tag's source only, under ``PREFIX``, into
``${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/proto/``, never into the repository, and
must match the SHA-256 ``size.md`` records for it: on a mismatch its bytes are deleted and the script
exits nonzero. A cached file that matches is reused. Standard library only. Run from the repository's
root: ``uv run --frozen python notes/mission-3/research/reuse/roundtrip/node/definitions.py``.
"""

import hashlib
import re
import sys
import urllib.request
from pathlib import Path

try:
    from node.fetch import PIN, ChecksumMismatch, cache_root
except ImportError:  # run as a script, from its own folder
    from fetch import PIN, ChecksumMismatch, cache_root

TAG = PIN["tag"]
PREFIX = f"https://raw.githubusercontent.com/cometbft/cometbft/{TAG}/"
SIZE = Path(__file__).resolve().parents[1] / "size.md"

# proto/tendermint/abci/types.proto and, transitively, every file of the tag it imports.
FILES = (
    "proto/tendermint/abci/types.proto",
    "proto/tendermint/crypto/keys.proto",
    "proto/tendermint/crypto/proof.proto",
    "proto/tendermint/types/params.proto",
    "proto/tendermint/types/validator.proto",
)
_ROW = re.compile(r"^\| `(proto/[\w/]+\.proto)` \| `([0-9a-f]{64})` \|", re.MULTILINE)


def recorded(size=SIZE):
    """Return ``{path in the tag: SHA-256}`` from the table in ``size.md``."""
    return dict(_ROW.findall(Path(size).read_text()))


def cache_folder(cache=None):
    """Return the definitions' folder in the cache, the import root the compiler reads."""
    return Path(cache or cache_root()) / TAG / "proto"


def download(url, dest):
    """Write the file at ``url``, which must lie under ``PREFIX``, to ``dest``."""
    if not url.startswith(PREFIX):
        raise ValueError(f"refusing a source outside the tag's definitions: {url}")
    with urllib.request.urlopen(url, timeout=60) as response:
        Path(dest).write_bytes(response.read())


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch_definitions(cache=None, pins=None):
    """Return the definitions' folder, fetching each pinned file that is missing or differs.

    Parameters
    ----------
    cache : pathlib.Path, optional
        The cache folder; ``cache_root()`` by default.
    pins : dict, optional
        ``{path in the tag: SHA-256}``; ``recorded()`` by default.

    Raises
    ------
    ChecksumMismatch
        If a fetched file is not the recorded one (its bytes are deleted first).
    """
    root = cache_folder(cache)
    for path, sha in (pins or recorded()).items():
        dest = root / path.removeprefix("proto/")
        if dest.is_file() and _sha256(dest) == sha:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        download(PREFIX + path, part)
        actual = _sha256(part)
        if actual != sha:
            part.unlink()
            dest.unlink(missing_ok=True)
            raise ChecksumMismatch(f"{path}: SHA-256 {actual}; size.md records {sha}")
        part.replace(dest)
    return root


def main():
    """Fetch the definitions; print their folder, or why the writer stops."""
    try:
        print(fetch_definitions())
    except ChecksumMismatch as err:
        print(
            f"definition mismatch, {err}. The writer stops and returns to the ACE.", file=sys.stderr
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
