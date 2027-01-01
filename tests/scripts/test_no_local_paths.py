"""No tracked text file carries a local absolute path (WP31-O5).

Records name paths relative to the repository root; a sibling of the checkout is
``../<name>``. This check refuses, in every tracked text file, a user's home folder
and a session or per-user temporary folder. A placeholder in angle brackets passes,
and so does a bare system folder named in prose. The patterns are built from
fragments so that this file does not match itself.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

_NAME = "[A-Za-z0-9._-]+"
_SEP = "/"
_BS = "\\"
PATTERNS = [
    re.compile(_SEP + "Us" + "ers" + _SEP + _NAME + _SEP),
    re.compile(_SEP + "ho" + "me" + _SEP + _NAME + _SEP),
    re.compile("C:" + re.escape(_BS) + "Us" + "ers" + re.escape(_BS) + _NAME + re.escape(_BS)),
    re.compile(_SEP + "t" + "mp" + _SEP + "cl" + "aude-[0-9]"),
    re.compile(_SEP + "private" + _SEP + "t" + "mp" + _SEP + "cl" + "aude-[0-9]"),
    re.compile(_SEP + "v" + "ar" + _SEP + "fol" + "ders" + _SEP + r"[\w.-]"),
    re.compile(_SEP + "private" + _SEP + "v" + "ar" + _SEP + "fol" + "ders" + _SEP + r"[\w.-]"),
]


def _tracked():
    out = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        timeout=30,
    ).stdout
    return [p for p in out.decode().split("\0") if p]


def _hits():
    found = []
    for rel in _tracked():
        path = ROOT / rel
        if not path.is_file():
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if any(p.search(line) for p in PATTERNS):
                found.append(f"{rel}:{n}")
    return found


def test_no_local_absolute_paths_in_tracked_files():
    found = _hits()
    assert not found, f"{len(found)} lines carry a local path:\n" + "\n".join(found)


def test_patterns_pass_placeholders_and_bare_system_folders():
    ok = [
        _SEP + "Us" + "ers" + _SEP + "<name>" + _SEP + "x",
        "in " + _SEP + "private" + _SEP + "t" + "mp" + " only",
        _SEP + "t" + "mp" + _SEP + "x",
    ]
    bad = [
        _SEP + "Us" + "ers" + _SEP + "someone" + _SEP + "x",
        _SEP + "ho" + "me" + _SEP + "u" + _SEP + "x",
        _SEP + "private" + _SEP + "t" + "mp" + _SEP + "cl" + "aude-501" + _SEP + "s",
        _SEP + "private" + _SEP + "v" + "ar" + _SEP + "fol" + "ders" + _SEP + "ab",
        "C:" + _BS + "Us" + "ers" + _BS + "u" + _BS + "x",
    ]
    assert not [s for s in ok if any(p.search(s) for p in PATTERNS)]
    assert all(any(p.search(s) for p in PATTERNS) for s in bad)
