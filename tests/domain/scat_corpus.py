"""WP5b U4: the corpus of the differential test, recorded from SCAT's own test suite.

Runs in SCAT's environment (it imports `scat_tools`). Loaded as a pytest plugin (`-p scat_corpus`) it wraps the one
function every check goes through (`scat_tools.checks.run._run`) and records each call: the files of the vault as
they stand at that moment (content-addressed, so a fixture shared by a thousand tests is stored once), and the
arguments (which pages, whole vault or not, the focus, the page judged as done, whether the vault rules run).

    cd packages/scat-tools && PYTHONPATH=../../tests/domain uv run --frozen --package scat-tools \\
        pytest -q -p no:cacheprovider -p scat_corpus --scat-corpus=/path/corpus.json.gz

writes the corpus. `scat_oracle.py` replays it.
"""

import gzip
import hashlib
import json
import os
from pathlib import Path

_calls: list[dict] = []
_blobs: dict[str, str] = {}
_seen: set[str] = set()


def _text(b: bytes) -> str:
    return b.decode("utf-8", "surrogateescape")


def _snapshot(root: Path) -> dict[str, str]:
    files = {}
    for dirpath, dirnames, names in os.walk(root):
        dirnames.sort()
        for n in sorted(names):
            p = Path(dirpath) / n
            rel = p.relative_to(root).as_posix()
            if p.is_symlink() or not p.is_file():
                continue
            b = p.read_bytes()
            h = hashlib.sha1(b).hexdigest()
            _blobs.setdefault(h, _text(b))
            files[rel] = h
    return files


def pytest_addoption(parser):
    parser.addoption("--scat-corpus", default=None, help="write the recorded corpus here")


def pytest_configure(config):
    from scat_tools.checks import run as checks_run

    real = checks_run._run

    def recording(vault, pages, whole, focus=None, as_done=None, vault_rules=None):
        files = _snapshot(Path(vault.root))
        call = {
            "files": files,
            "pages": [p.path for p in pages],
            "whole": whole,
            "focus": focus.path if focus is not None else None,
            "as_done": as_done.path if as_done is not None else None,
            "vault_rules": vault_rules,
        }
        key = hashlib.sha1(json.dumps(call, sort_keys=True).encode()).hexdigest()
        if key not in _seen:
            _seen.add(key)
            _calls.append(call)
        return real(vault, pages, whole, focus, as_done, vault_rules)

    checks_run._run = recording


def pytest_sessionfinish(session, exitstatus):
    out = session.config.getoption("--scat-corpus")
    if out:
        data = {"blobs": _blobs, "calls": _calls}
        with gzip.open(out, "wt", encoding="utf-8", compresslevel=9) as f:
            json.dump(data, f, separators=(",", ":"))
