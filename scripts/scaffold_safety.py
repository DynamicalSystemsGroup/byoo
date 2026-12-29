"""What the scaffold's writing tools share: the interpreter floor and a write that is all or nothing.

scaffold: removed by the package's last unit with the tools that import it.

`require()` states the floor (Python 3.12 or later) at the start of a tool and exits 2 under an older interpreter,
before anything that older interpreters cannot parse is imported and before a file is read or written: under an
old interpreter the tools otherwise fail in the middle with a `SyntaxError` that names no floor, and a tool that
writes as it goes leaves a half-edited tree. `write_all(files)` writes a set of files so that either every one is
written or none is. This file itself uses only syntax every Python 3 parses.
"""

from __future__ import annotations

import os
import shutil
import sys

FLOOR = (3, 12)


def problem(version=None, floor=FLOOR):
    """The message for an interpreter below the floor, or None. `version` is a `sys.version_info`-like tuple."""
    version = tuple(sys.version_info[:3]) if version is None else tuple(version)
    if version[:2] >= tuple(floor):
        return None
    have = ".".join(str(n) for n in version[:3])
    need = ".".join(str(n) for n in floor)
    return f"this tool needs Python {need} or later (this is {have}); nothing was read or written: run it with `uv run`"


def require(version=None, floor=FLOOR):
    """Exit 2 with the message, before anything is read or written, if the interpreter is below the floor."""
    message = problem(version, floor)
    if message:
        print(message, file=sys.stderr)
        raise SystemExit(2)


def write_all(files):
    """Write `{path: bytes}` so that every file is written or none is; raise, tree as it was, otherwise.

    Each file goes to a temporary file beside it first (a read-only file or folder, a full disk or a bad name
    fails here, with nothing changed); only when all are written are they moved into place, and whatever stops
    that (an `OSError`, an interrupt) puts back the files already moved and is raised again.
    """
    temps = {}
    done = {}
    try:
        for path, data in files.items():
            if not os.access(path, os.W_OK):
                raise PermissionError(13, "not writable", str(path))
            temp = path.with_name(f".{path.name}.writing")
            temps[path] = temp
            temp.write_bytes(data)
            shutil.copymode(path, temp)
        for path, temp in temps.items():
            done[path] = path.read_bytes()
            os.replace(temp, path)
    except BaseException:  # an interrupt too: a half-written tree is the fault
        for path, before in done.items():
            path.write_bytes(before)
        raise
    finally:
        for temp in temps.values():
            temp.unlink(missing_ok=True)
