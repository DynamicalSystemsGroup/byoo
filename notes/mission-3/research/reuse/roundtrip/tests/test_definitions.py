"""The tag's message definitions: fetched from the tag only, into the cache only, checked against size.md (R-2)."""

import hashlib

import pytest
from node import definitions, fetch

PATH = "proto/tendermint/crypto/keys.proto"
BODY = b'syntax = "proto3";\n'


class FakeTag:
    """Serves the tag's files by path and records every URL asked for."""

    def __init__(self, files):
        self.files, self.urls = files, []

    def __call__(self, url, dest):
        self.urls.append(url)
        dest.write_bytes(self.files[url.removeprefix(definitions.PREFIX)])


def _files(root):
    return sorted(p for p in root.rglob("*") if p.is_file())


def test_size_md_records_each_file_the_bindings_use():
    recorded = definitions.recorded()
    assert sorted(recorded) == sorted(definitions.FILES)
    assert all(len(sha) == 64 for sha in recorded.values())


def test_a_recorded_file_lands_under_the_cache_from_the_tag_only(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    tag = FakeTag({PATH: BODY})
    monkeypatch.setattr(definitions, "download", tag)
    pins = {PATH: hashlib.sha256(BODY).hexdigest()}
    root = definitions.fetch_definitions(tmp_path / "cache", pins)
    assert root == tmp_path / "cache" / "v0.38.17" / "proto"
    assert (root / "tendermint/crypto/keys.proto").read_bytes() == BODY
    assert tag.urls == [definitions.PREFIX + PATH]
    assert definitions.PREFIX == "https://raw.githubusercontent.com/cometbft/cometbft/v0.38.17/"
    assert all(tmp_path / "cache" in p.parents for p in _files(tmp_path))


def test_a_file_that_differs_from_its_record_is_refused_and_deleted(monkeypatch, tmp_path):
    monkeypatch.setattr(definitions, "download", FakeTag({PATH: BODY + b"// changed\n"}))
    with pytest.raises(fetch.ChecksumMismatch):
        definitions.fetch_definitions(tmp_path, {PATH: hashlib.sha256(BODY).hexdigest()})
    assert _files(tmp_path) == []


def test_a_cached_file_that_matches_is_reused_without_a_download(monkeypatch, tmp_path):
    monkeypatch.setattr(definitions, "download", FakeTag({PATH: BODY}))
    pins = {PATH: hashlib.sha256(BODY).hexdigest()}
    definitions.fetch_definitions(tmp_path, pins)
    again = FakeTag({PATH: BODY})
    monkeypatch.setattr(definitions, "download", again)
    definitions.fetch_definitions(tmp_path, pins)
    assert again.urls == []


def test_the_cached_definitions_equal_size_md():
    root = definitions.cache_folder()
    if not all((root / p.removeprefix("proto/")).is_file() for p in definitions.FILES):
        pytest.skip("the definitions are not fetched: run node/definitions.py (run.sh does) first")
    for path, sha in definitions.recorded().items():
        data = (root / path.removeprefix("proto/")).read_bytes()
        assert hashlib.sha256(data).hexdigest() == sha, path
