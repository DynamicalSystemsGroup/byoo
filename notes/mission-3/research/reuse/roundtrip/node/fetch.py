"""Fetch the pinned CometBFT release binary into the per-user cache (WP33, R-1 and R-2).

The archive comes only from the CometBFT project's GitHub releases, under ``PREFIX``, and is kept in
``${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/<tag>/`` and nowhere else. It is checked against the
checksum file the same release publishes, and against the SHA-256 recorded in ``TAG.md`` (``PIN``),
before anything is unpacked. On a mismatch the archive's bytes are deleted, the script exits
nonzero, and no other tag is tried: the writer stops and returns to the ACE. A cached archive is
checked again on every run and its binary reused. Standard library only.

Run from the repository's root: ``uv run --frozen python notes/mission-3/research/reuse/roundtrip/node/fetch.py``;
it prints the binary's path.
"""

import hashlib
import os
import platform
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

PREFIX = "https://github.com/cometbft/cometbft/releases/download/"

# The tag and the SHA-256 of each archive used, as TAG.md records them (the ACE's ruling, WP33-decisions,
# Fri 01 Jan 2027, 00:36). Each is matched against the release's SHA256SUMS-0.38.17.txt at fetch time.
PIN: dict = {
    "tag": "v0.38.17",
    "sha256": {
        "darwin_arm64": "0809221df1ed6b1471b266a8bbdc673331c7ac45f26c20af91bb383e3e6457a5",
        "linux_amd64": "ca4d7ca0df296e092462edc92a3f07a4cd1e6c0366516e382a0726b522806f38",
    },
}

_TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class ChecksumMismatch(Exception):
    """The archive's SHA-256 is not the one its release publishes, or not the recorded pin."""


def cache_root():
    """Return the cache folder, ``${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft``."""
    base = os.environ.get("XDG_CACHE_HOME") or str(Path(os.environ["HOME"]) / ".cache")
    return Path(base) / "byoo-cometbft"


def platform_key():
    """Return this machine's asset suffix, such as ``darwin_arm64`` or ``linux_amd64``."""
    arch = {"x86_64": "amd64", "amd64": "amd64", "arm64": "arm64", "aarch64": "arm64"}
    return f"{sys.platform.removesuffix('2')}_{arch[platform.machine().lower()]}"


def release_url(tag, name):
    """Return the URL of one file of the release ``tag``; refuse anything but a tag and a file name."""
    if not _TAG.fullmatch(tag) or not _NAME.fullmatch(name):
        raise ValueError(f"not a release tag and file name: {tag!r}, {name!r}")
    return f"{PREFIX}{tag}/{name}"


def download(url, dest):
    """Write the file at ``url``, which must lie under ``PREFIX``, to ``dest``."""
    if not url.startswith(PREFIX):
        raise ValueError(f"refusing a source outside the CometBFT releases: {url}")
    with urllib.request.urlopen(url, timeout=120) as response, open(dest, "wb") as out:
        while chunk := response.read(1 << 20):
            out.write(chunk)


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _published(sums, name):
    for line in sums.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == name:
            return parts[0].lower()
    raise ChecksumMismatch(f"the release's checksum file lists no {name}")


def _member(archive):
    with tarfile.open(archive, mode="r:gz") as tar:
        info = tar.getmember("cometbft")
        if not info.isfile():
            raise ChecksumMismatch("the archive's cometbft is not a regular file")
        return tar.extractfile(info).read()


def fetch(tag, platform=None, cache=None, expected_sha=None):
    """Return the path of the verified ``cometbft`` binary of ``tag``, fetching it if need be.

    Parameters
    ----------
    tag : str
        The release tag, such as ``v0.38.17``.
    platform : str, optional
        The asset suffix; this machine's by default.
    cache : pathlib.Path, optional
        The cache folder; ``cache_root()`` by default.
    expected_sha : str, optional
        The recorded SHA-256 of the archive, which must agree with the published one.

    Raises
    ------
    ChecksumMismatch
        If the archive is not the one the release publishes (its bytes are deleted first).
    """
    folder = Path(cache or cache_root()) / tag
    version = tag.removeprefix("v")
    asset = f"cometbft_{version}_{platform or platform_key()}.tar.gz"
    sums_name = f"SHA256SUMS-{version}.txt"
    archive, sums, binary = folder / asset, folder / sums_name, folder / "cometbft"
    folder.mkdir(parents=True, exist_ok=True)
    if not sums.exists():
        download(release_url(tag, sums_name), sums)
    published = _published(sums.read_text(), asset)
    if not archive.exists():
        part = folder / (asset + ".part")
        download(release_url(tag, asset), part)
        part.replace(archive)
    actual = _sha256(archive.read_bytes())
    if actual != published or (expected_sha and expected_sha.lower() != published):
        archive.unlink()
        binary.unlink(missing_ok=True)
        raise ChecksumMismatch(
            f"{asset}: SHA-256 {actual}; the release publishes {published}"
            + (f", the pin is {expected_sha}" if expected_sha else "")
        )
    body = _member(archive)
    if not binary.exists() or _sha256(binary.read_bytes()) != _sha256(body):
        binary.write_bytes(body)
        binary.chmod(0o755)
    return binary


def main():
    """Fetch the pinned tag; print the binary's path, or why the writer stops."""
    key = platform_key()
    if key not in PIN["sha256"]:
        print(f"no SHA-256 is recorded for {key} (TAG.md): nothing fetched", file=sys.stderr)
        return 2
    try:
        binary = fetch(PIN["tag"], key, cache_root(), PIN["sha256"][key])
    except ChecksumMismatch as err:
        print(
            f"checksum mismatch, {err}. The archive was deleted and no other tag is tried: "
            "the writer stops and returns to the ACE.",
            file=sys.stderr,
        )
        return 1
    print(binary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
