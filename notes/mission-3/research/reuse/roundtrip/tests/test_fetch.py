"""The fetch script's refusals, with the download replaced: no test here touches the network (R-1)."""

import hashlib
import io
import tarfile

import pytest
from node import fetch

TAG = "v9.9.9"
PLATFORM = "darwin_arm64"
ASSET = f"cometbft_9.9.9_{PLATFORM}.tar.gz"
SUMS = "SHA256SUMS-9.9.9.txt"


def _archive(body=b"#!/bin/sh\necho cometbft\n"):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name, data in (("cometbft", body), ("README.md", b"readme")):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o755
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


class FakeRelease:
    """Serves one release's files by name and records every URL asked for."""

    def __init__(self, archive, published_sha=None):
        sha = published_sha or hashlib.sha256(archive).hexdigest()
        self.files = {ASSET: archive, SUMS: f"{sha}  {ASSET}\n".encode()}
        self.urls = []

    def __call__(self, url, dest):
        self.urls.append(url)
        dest.write_bytes(self.files[url.rsplit("/", 1)[1]])


@pytest.fixture
def cache(tmp_path):
    return tmp_path / "cache" / "byoo-cometbft"


def _files(root):
    return sorted(p for p in root.rglob("*") if p.is_file())


def test_the_cache_is_the_xdg_folder(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    assert fetch.cache_root() == tmp_path / "byoo-cometbft"
    monkeypatch.delenv("XDG_CACHE_HOME")
    monkeypatch.setenv("HOME", str(tmp_path))
    assert fetch.cache_root() == tmp_path / ".cache" / "byoo-cometbft"


def test_a_verified_archive_gives_the_binary_from_the_release_prefix_only(monkeypatch, cache):
    release = FakeRelease(_archive())
    monkeypatch.setattr(fetch, "download", release)
    binary = fetch.fetch(TAG, platform=PLATFORM, cache=cache)
    assert binary == cache / TAG / "cometbft"
    assert binary.read_bytes().startswith(b"#!/bin/sh")
    assert release.urls
    prefix = f"https://github.com/cometbft/cometbft/releases/download/{TAG}/"
    assert all(url.startswith(prefix) for url in release.urls)
    assert fetch.PREFIX == "https://github.com/cometbft/cometbft/releases/download/"


def test_it_writes_only_under_the_cache(monkeypatch, tmp_path, cache):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(fetch, "download", FakeRelease(_archive()))
    fetch.fetch(TAG, platform=PLATFORM, cache=cache)
    written = _files(tmp_path)
    assert written
    assert all(cache / TAG in p.parents for p in written)
    assert not (cache / TAG / "README.md").exists()


def test_a_wrong_checksum_is_refused_the_bytes_deleted_and_no_second_tag_tried(monkeypatch, cache):
    release = FakeRelease(_archive(), published_sha="0" * 64)
    monkeypatch.setattr(fetch, "download", release)
    with pytest.raises(fetch.ChecksumMismatch):
        fetch.fetch(TAG, platform=PLATFORM, cache=cache)
    assert [p.name for p in _files(cache)] == [SUMS]
    assert all(f"/download/{TAG}/" in url for url in release.urls)
    assert len(release.urls) == 2


def test_the_recorded_pin_must_agree_with_the_published_checksum(monkeypatch, cache):
    monkeypatch.setattr(fetch, "download", FakeRelease(_archive()))
    with pytest.raises(fetch.ChecksumMismatch):
        fetch.fetch(TAG, platform=PLATFORM, cache=cache, expected_sha="f" * 64)
    assert not (cache / TAG / "cometbft").exists()


def test_main_on_a_mismatch_exits_nonzero_and_says_the_writer_stops(monkeypatch, cache, capsys):
    release = FakeRelease(_archive(), published_sha="0" * 64)
    monkeypatch.setattr(fetch, "download", release)
    monkeypatch.setattr(fetch, "PIN", {"tag": TAG, "sha256": {PLATFORM: "0" * 64}})
    monkeypatch.setattr(fetch, "platform_key", lambda: PLATFORM)
    monkeypatch.setattr(fetch, "cache_root", lambda: cache)
    assert fetch.main() != 0
    err = capsys.readouterr().err
    assert "returns to the ACE" in err
    assert "no other tag is tried" in err
    assert all(f"/download/{TAG}/" in url for url in release.urls)


def test_a_cached_verified_binary_is_reused_without_a_download(monkeypatch, cache):
    monkeypatch.setattr(fetch, "download", FakeRelease(_archive()))
    first = fetch.fetch(TAG, platform=PLATFORM, cache=cache)
    again = FakeRelease(_archive())
    monkeypatch.setattr(fetch, "download", again)
    assert fetch.fetch(TAG, platform=PLATFORM, cache=cache) == first
    assert again.urls == []


def test_only_a_release_tag_names_a_url():
    with pytest.raises(ValueError):
        fetch.release_url("../v1.0.0", ASSET)
    with pytest.raises(ValueError):
        fetch.release_url(TAG, "../cometbft")
